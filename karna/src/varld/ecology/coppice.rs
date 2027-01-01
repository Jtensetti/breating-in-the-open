//! One record per cut, never one per potential tree. The 25+25 horizontal
//! bits distinguish 3.125 cm at either rim. Keep elevation separate so a
//! tree, a landing above it and a mushroom below it cannot share a timer.
use super::{Kind::*, Plant};
use crate::{data::Sak, varld::Varld};
use glam::{Vec3, vec3};
use std::collections::HashSet;

const MASK: u64 = (1 << 25) - 1;

pub fn location(id: u64) -> Vec3 {
    let horizontal = |v: u64| (((v & MASK) as i32 - (1 << 24)) as f32) / 32.;
    vec3(
        horizontal(id),
        ((id >> 50) as i32 - 8192) as f32 / 8.,
        horizontal(id >> 25),
    )
}

impl Plant {
    pub fn key(self) -> u64 {
        let horizontal = |v: f32| ((v * 32.).round() as i32 + (1 << 24)) as u64;
        let y = ((self.pos.y * 8.).round() as i32 + 8192) as u64;
        horizontal(self.pos.x) | (horizontal(self.pos.z) << 25) | (y << 50)
    }

    pub fn yield_item(self) -> Option<Sak> {
        match self.kind {
            Oak | Fig | Birch | Fir | Pine | Alder | Palm | Snag | Log | Cap => Some(Sak::Tra),
            _ => None,
        }
    }

    /// The new crop on a damp bed is ready before replacement hardwood.
    pub fn regrowth_seconds(self) -> f32 {
        match self.kind {
            Cap => 180.,
            Alder | Birch => 240.,
            Fir | Pine | Palm => 300.,
            Oak | Fig => 420.,
            Snag | Log => 360.,
            _ => 0.,
        }
    }
}

impl Varld {
    pub fn cut_down(&self, id: u64) -> bool {
        self.cuts.borrow().contains(&id)
    }
    pub fn cut(&self, id: u64, removed: bool) {
        let mut cuts = self.cuts.borrow_mut();
        let changed = if removed {
            cuts.insert(id)
        } else {
            cuts.remove(&id)
        };
        if changed {
            self.cut_revision
                .set(self.cut_revision.get().wrapping_add(1));
        }
    }
    pub fn reset_cuts(&self) {
        if self.cuts.borrow().is_empty() {
            return;
        }
        self.cuts.borrow_mut().clear();
        self.cut_revision
            .set(self.cut_revision.get().wrapping_add(1));
    }
    pub fn cut_revision(&self) -> u64 {
        self.cut_revision.get()
    }
    pub fn active_cuts(&self) -> HashSet<u64> {
        self.cuts.borrow().clone()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{ecology, expanse::reach};
    #[test]
    fn travellers_share_the_same_chunk_but_different_cut_windows() {
        let w = Varld::ny();
        let other = w.traveller_view();
        assert!(std::rc::Rc::ptr_eq(
            &w.bit(false, 520, -1),
            &other.bit(false, 520, -1)
        ));
        w.cut(11, true);
        other.cut(13, true);
        other.reset_cuts();
        assert!(w.cut_down(11) && !w.cut_down(13));
        assert!(other.active_cuts().is_empty());
    }

    #[test]
    fn a_cut_has_one_address_across_the_rim_and_all_three_layers() {
        let mut seen = HashSet::new();
        for x in [-399999.97, -4000., 1234.125, 399999.97] {
            for z in [399999.97, -6.125, -399999.97] {
                for y in [-607.21, 0.125, 439.01] {
                    let p = Plant {
                        kind: Oak,
                        pos: vec3(x, y, z),
                        scale: 1.,
                        yaw: 0.,
                    };
                    assert!(seen.insert(p.key()));
                    let e = (location(p.key()) - p.pos).abs();
                    assert!(e.x <= 0.016 && e.z <= 0.016 && e.y <= 0.063);
                }
            }
        }
        let world = Varld::ny();
        for &(_, centre) in reach::SIGHTS {
            let at = (centre / 32.).floor().as_ivec2();
            for x in -2..=2 {
                for z in -2..=2 {
                    for under in [false, true] {
                        ecology::scatter(under, at.x + x, at.y + z, |p| {
                            if p.yield_item().is_none() {
                                return;
                            }
                            assert!(seen.insert(p.key()), "overlapping harvestable {p:?}");
                            assert!(location(p.key()).distance(p.pos) < 0.067);
                            world.cut(p.key(), true);
                            assert!(world.cut_down(p.key()));
                        });
                    }
                }
            }
        }
        assert!(world.active_cuts().len() > 500);
        world.reset_cuts();
        assert!(world.active_cuts().is_empty());
    }
}
