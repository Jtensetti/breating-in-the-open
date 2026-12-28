//! Forecast work inside the normal visible circle. Never move the centre
//! that owns the actual residency limit or the authoritative simulation.
use crate::terrang::RUTA;
use karna::{Vec2, Vec3, vec2};

pub const JOBS: usize = 12;
pub const INSTALLS: usize = 3;
pub const INSTALL_BUDGET_US: u128 = 2_000;

#[derive(Clone, Copy)]
pub struct Horizon {
    centre: Vec2,
    motion: Vec2,
    fine: f32,
}
impl Horizon {
    pub fn new(p: Vec3, velocity: Vec3, fine: f32) -> Self {
        let v = vec2(velocity.x, velocity.z);
        // Keep slow turns in town stable. Give a diving wing just over
        // two seconds of preparation without speculating past one tile.
        let motion = if v.is_finite() && v.length_squared() > 4. * 4. {
            (v * 2.4).clamp_length_max(RUTA)
        } else {
            Vec2::ZERO
        };
        Self {
            centre: vec2(p.x, p.z),
            motion,
            fine,
        }
    }
    pub fn request(&self, x: i32, z: i32, current: Option<u8>, radius: f32) -> Option<(u8, f32)> {
        let offset = vec2(x as f32 + 0.5, z as f32 + 0.5) * RUTA - self.centre;
        let here = offset.length();
        if here > radius + 90. {
            return None;
        }
        let ahead = (offset - self.motion).length().min(here);
        let fine_if = self.fine
            + if current == Some(0) && self.fine > 0. {
                40.
            } else {
                0.
            };
        let mid_if = if matches!(current, Some(0 | 1)) {
            660.
        } else {
            620.
        };
        let target = if ahead < fine_if {
            0
        } else if ahead < mid_if {
            1
        } else {
            2
        };
        // Complete the ring around the body first even if the player
        // veers or reverses while old requests are still in flight.
        let distance = 0.3 * here + 0.7 * ahead;
        let priority = if current.is_none() && here < RUTA * 1.5 {
            here - 1000.
        } else if current.is_none() {
            distance - 400.
        } else if current.is_some_and(|c| c < target) {
            distance + 400.
        } else {
            distance
        };
        Some((target, priority))
    }
}

// One queued job per tile. The first mesh is useful even if the player
// turned. A late reply cannot replace a visible tile with the wrong LOD.
pub fn install(wanted: Option<u8>, built: u8, resident: Option<u8>) -> bool {
    wanted.is_some_and(|lod| resident.is_none() || (built == lod && resident != Some(built)))
}

// Keep the last authoritative set while terrain requests cross the network tick.
// Two removals can swap places without changing the number of hidden props.
use std::collections::HashSet;

#[derive(Default)]
pub struct Removed(HashSet<u32>);
impl Removed {
    pub fn update(&mut self, current: &HashSet<u32>) -> Option<HashSet<u32>> {
        if &self.0 == current {
            return None;
        }
        let changed = self.0.symmetric_difference(current).copied().collect();
        self.0.clone_from(current);
        Some(changed)
    }
    pub fn contains(&self, id: u32) -> bool {
        self.0.contains(&id)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::vec3;
    #[test]
    fn harvesting_while_a_tile_is_queued_and_regrowing_on_another_tile() {
        let mut hidden = Removed::default();
        let initial = HashSet::from([3, 5]);
        assert_eq!(hidden.update(&initial), Some(initial.clone()));
        assert!(hidden.update(&initial).is_none());
        let next = HashSet::from([3, 7]);
        assert_eq!(hidden.update(&next), Some(HashSet::from([5, 7])));
        assert!(install(Some(0), 1, None));
        assert!(hidden.contains(3) && hidden.contains(7) && !hidden.contains(5));
        assert_eq!(hidden.update(&HashSet::new()), Some(next));
        assert!(!hidden.contains(7));
    }

    #[test]
    fn fast_flight_advances_detail_without_expanding_residency() {
        let p = vec3(64., 10., 64.);
        let rest = Horizon::new(p, Vec3::ZERO, 200.);
        let dive = Horizon::new(p, Vec3::X * 53.14, 200.);
        let turn = Horizon::new(p, -Vec3::X * 53.14, 200.);
        for x in -18..=18 {
            for z in -18..=18 {
                let at = |h: Horizon| h.request(x, z, None, 1280.);
                assert_eq!(at(rest).is_some(), at(dive).is_some());
                assert_eq!(at(rest).is_some(), at(turn).is_some());
            }
        }
        let req = |h: Horizon, x| h.request(x, 0, None, 1280.).unwrap();
        assert_eq!((req(rest, 2).0, req(dive, 2).0, req(turn, 2).0), (1, 0, 1));
        assert_eq!((req(rest, 5).0, req(dive, 5).0), (2, 1));
        assert!(req(dive, 2).1 < req(dive, -2).1);
        assert!(req(turn, -2).1 < req(turn, 2).1);
        assert!(req(dive, -1).1 < req(dive, 2).1);
        assert_eq!(req(rest, 2), req(Horizon::new(p, Vec3::Z * 2.5, 200.), 2));
    }

    #[test]
    fn reversing_or_leaving_does_not_restore_stale_detail() {
        assert!(!install(None, 0, None));
        assert!(!install(Some(0), 2, Some(1)));
        assert!(!install(Some(0), 0, Some(0)));
        assert!(install(Some(0), 2, None));
        assert!(install(Some(0), 0, Some(1)));
        assert!(install(Some(2), 2, Some(0)));
        let v = Horizon::new(vec3(64., 12., 64.), Vec3::ZERO, 230.);
        assert_eq!(v.request(2, 0, Some(0), 1280.).unwrap().0, 0);
        assert_eq!(v.request(2, 0, Some(1), 1280.).unwrap().0, 1);
    }
}
