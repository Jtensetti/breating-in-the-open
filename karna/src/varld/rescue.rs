//! Three pieces of a rescue line. Discovery belongs to the reader, even
//! when somebody else has already passed through the same settlement.
use super::{OAR, green_lid, hojd, o_relief, wards};
use crate::uppdrag::{Journal, Spar};
use glam::{Vec2, Vec3, vec2, vec3};
use std::sync::OnceLock;

pub struct Site {
    pub pos: Vec3,
    pub approach: Vec3,
    pub event: Spar,
    pub name: &'static str,
    pub key: &'static str,
    pub radius: f32,
    pub height: f32,
}

impl Site {
    pub fn facing(&self) -> Vec3 {
        (self.approach - self.pos).with_y(0.).normalize()
    }
}

// Keep the order and journal slots stable across restorations. The old
// workshop, river and saddle records all retain their original numbers.
pub fn sites() -> &'static [Site; 3] {
    static SITES: OnceLock<[Site; 3]> = OnceLock::new();
    SITES.get_or_init(|| {
        let (stable, road) = wards::home(2);
        let verge = stable + road * 40. + road.perp() * 3.4;
        let surface = |q: Vec2| vec3(q.x, hojd(q.x, q.y), q.y);
        // The Salt Run bends south of the keeper. Measure the path side
        // from the snapped foot so a diagonal cannot grow to 2.83 m.
        let reel = green_lid::pen_floor(vec2(389., 44.));
        let path = green_lid::position(vec2(393., 44.));
        let q = vec2(reel.x, reel.z);
        let step = q + (path - q).normalize() * 1.8;
        let (x, z, y, _) = OAR[177];
        let shoulder = |q: Vec2| vec3(x + q.x, y + o_relief(177, q), z + q.y);
        [
            Site {
                pos: surface(verge),
                approach: surface(verge - road.perp() * 1.7),
                event: Spar::Worksite(144),
                name: "Splintered runner",
                key: "wool_runner",
                radius: 0.26,
                height: 1.7,
            },
            Site {
                pos: shoulder(vec2(81.9, -83.)),
                approach: shoulder(vec2(83.6, -83.)),
                event: Spar::Worksite(145),
                name: "Shepherd’s fork",
                key: "wool_fork",
                radius: 0.18,
                height: 2.2,
            },
            Site {
                pos: reel,
                approach: vec3(step.x, super::hojd_under(step.x, step.y), step.y),
                event: Spar::Worksite(146),
                name: "Salt reel",
                key: "wool_reel",
                radius: 0.43,
                height: 1.5,
            },
        ]
    })
}

pub fn mask(journal: &Journal) -> u8 {
    sites().iter().enumerate().fold(0, |bits, (i, site)| {
        bits | (u8::from(journal.minnen.contains(&site.event)) << i)
    })
}

/// Check the visible face of the post, stopping just short of its own
/// collision body. Both the local prompt and the host use the same test.
pub fn readable(p: Vec3, clear: impl Fn(Vec3, Vec3) -> bool) -> Option<&'static Site> {
    sites().iter().find(|site| {
        let delta = p - site.pos;
        if delta.y.abs() > 0.95 || delta.length_squared() > 2.65 * 2.65 {
            return false;
        }
        let near = delta.with_y(0.).normalize_or_zero() * (site.radius + 0.06);
        clear(p + Vec3::Y * 1.4, site.pos + Vec3::Y * 1.2 + near)
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_reading_needs_reach_and_a_clear_view_on_the_right_layer() {
        for site in sites() {
            let p = site.approach;
            assert_eq!(readable(p, |_, _| true).unwrap().event, site.event);
            assert!(readable(p, |_, _| false).is_none());
            assert!(readable(p + Vec3::Y * 1.5, |_, _| true).is_none());
            assert!(readable(p + site.facing() * 2., |_, _| true).is_none());
        }
    }

    #[test]
    fn every_subset_survives_a_journal_round_trip_in_reverse_order() {
        for bits in 0..8 {
            let mut j = Journal::default();
            j.minnen.extend([Spar::Worksite(2), Spar::Worksite(143)]);
            for (i, site) in sites().iter().enumerate().rev() {
                if bits & (1 << i) != 0 {
                    j.minnen.push(site.event);
                }
            }
            let save = postcard::to_allocvec(&j).unwrap();
            assert_eq!(mask(&postcard::from_bytes(&save).unwrap()), bits);
        }
    }
}
