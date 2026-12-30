//! Working paths start where the first fold opens. The ledges already exist
//! in the height field. Short loads can change hands on a single shelf,
//! through loads drop off on one side and turn back on the other.
use super::{HOLLOW, passes};
use glam::{Vec2, vec2};
use std::sync::OnceLock;

// First shelf (0 across the shadow, 1 above the low way), sideways bow
// on the approach and, where needed, the loaded turn towards the second.
// Distances use the scale of the formation so the route survives a change
// to the bearing of a pass. No prop is implied by these use patterns.
const RUNS: [(usize, f32, Option<(f32, f32)>); 20] = [
    (0, 0.13, Some((2.21, 0.08))), // Candlewick. Drop the anchors before bringing the shells back.
    (1, -0.07, None),              // Pelican. Carry the day's seed up out of the spray.
    (0, 0.09, Some((2.04, -0.08))), // Ovenbird. Bring the iron up cold and test it on the hot side.
    (1, 0.13, Some((2.23, -0.03))), // Split Quay. Drag long beams around the toe.
    (0, 0.07, None),               // Singing Floes. Listen to the ice from the sheltered face.
    (1, -0.11, Some((2.13, 0.15))), // Leeward Sail. Unroll the cloth in the lee.
    (1, 0.04, None),               // Coal Petrel. Keep watch on the open rim.
    (0, 0.16, None),               // Lantern Reef. Tend the light above the ebb line.
    (0, 0.14, Some((2.25, 0.04))), // Harp Spine. Change bearers without turning the stretcher.
    (1, 0.17, Some((2.24, -0.09))), // Copper Basin. Sweep a loaded cart onto the dry pan.
    (0, 0.05, None),               // Ember Bowl. Read the fracture before the wind shifts.
    (1, 0.12, Some((2.20, 0.09))), // Larkwood. Skid logs lengthways to the sorting shelf.
    (1, -0.05, None),              // Winter Stair. A lee stop between exposed steps.
    (0, 0.18, Some((2.17, -0.07))), // Salt Ledge. Weigh on the crust, pack in the shade.
    (1, 0.09, None),               // Sootveil. A single inspector above the ash basin.
    (0, 0.15, Some((2.24, 0.16))), // Wispwater. Keep the reed loads on the dry lip.
    (0, 0.11, None),               // Cold Anvil. Pass up the winter rescue line.
    (1, -0.04, Some((2.05, 0.10))), // Sunken Crown. Transfer brine between the exposed cuts.
    (0, 0.08, Some((2.14, 0.05))), // Cinder Hooks. Check both ends of a broken rim.
    (1, 0.07, None),               // Last Orchard. Take baskets up to the airy shelf.
];

pub fn work_path(index: usize) -> &'static [Vec2] {
    static PATHS: OnceLock<[Vec<Vec2>; RUNS.len()]> = OnceLock::new();
    &PATHS.get_or_init(|| {
        std::array::from_fn(|i| {
            let pass = &passes()[i];
            let (first, bow, turn) = RUNS[i];
            let stop = pass.shelves()[first];
            let bend = HOLLOW.lerp(stop, 0.46) + vec2(bow, 0.);
            let mut path = vec![pass.point(HOLLOW), pass.point(bend), pass.point(stop)];
            if let Some((x, y)) = turn {
                path.push(pass.point(vec2(x, y)));
                path.push(pass.point(pass.shelves()[1 - first]));
            }
            path
        })
    })[index]
}

pub fn near_tile(lo: Vec2, width: f32) -> bool {
    let edge = Vec2::splat(6.);
    let hi = lo + Vec2::splat(width);
    passes().iter().enumerate().any(|(i, pass)| {
        if pass.start.distance_squared(pass.start.clamp(lo, hi)) > (2.55 * pass.run + 8.).powi(2) {
            return false;
        }
        pass.trail()
            .windows(2)
            .chain(work_path(i).windows(2))
            .any(|w| w[0].min(w[1]).cmple(hi + edge).all() && w[0].max(w[1]).cmpge(lo - edge).all())
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{
        Varld,
        expanse::{prospect, reach, traverse::travel},
        surface_floor, vag_avst,
    };
    use crate::{data::Sort, kropp::MANNISKA, proto::JagLage, strid::fysik};
    #[test]
    fn carry_a_load_from_each_approach_to_the_last_shelf_and_back() {
        let world = Varld::ny();
        let mounted = |sort| {
            fysik(&JagLage {
                rider: Some(sort),
                maxork: MANNISKA.maxork,
                orkfaktor: 1.,
                ..Default::default()
            })
        };
        let copperjaw = mounted(Sort::Stenbagge);
        let bellowram = mounted(Sort::Jattebock);
        let mut metres = 0.;
        let mut failed = vec![];
        for (i, &(name, _)) in reach::SIGHTS.iter().enumerate() {
            let path = work_path(i);
            let mut steps = prospect::trail(i).to_vec();
            assert_eq!(steps[6], path[0]);
            steps.extend_from_slice(&path[1..]);
            for ab in path.windows(2) {
                let d = ab[0].distance(ab[1]);
                metres += d;
                let n = (d * 2.).ceil();
                for k in 0..=n as usize {
                    let p = ab[0].lerp(ab[1], k as f32 / n);
                    assert!(
                        surface_floor(p.x, p.y) > 0.4 && vag_avst(p) < 0.1,
                        "{name} at {p:?}"
                    );
                    assert!(near_tile((p / 128.).floor() * 128., 128.));
                }
            }
            steps.extend_from_within(..steps.len() - 1);
            let half = steps.len() / 2 + 1;
            steps[half..].reverse();
            for (who, f) in [
                ("walker", &MANNISKA),
                ("Copperjaw", &copperjaw),
                ("Bellowram", &bellowram),
            ] {
                if travel(&world, &steps, |p| surface_floor(p.x, p.y), f) != Some(false) {
                    failed.push((name, who));
                }
            }
        }
        println!("Shelf approaches {metres:.1} m");
        assert!(failed.is_empty(), "{failed:?}");
    }
}
