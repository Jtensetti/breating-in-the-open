//! Underfold colonies follow the silt and cracks of the collision bed.
//! Fallen props and packing timber are confined to shafts and hoists.
use super::{Kind, Plant};
use crate::{
    brus::{brus, hash},
    kemi::Mark,
    varld::{
        Bit, HALF_WORLD, LOCAL_HALF, expanse::deep, hojd_under, passages, segavst, under_floor,
    },
};
use glam::{Vec2, Vec3Swizzles, vec2, vec3};

pub(super) fn swept(q: Vec2, hall: Option<usize>) -> bool {
    let edge = Vec2::splat(1.7);
    if deep::roads().iter().any(|r| r.overlaps(q - edge, q + edge)) {
        return true;
    }
    let Some(i) = hall else { return false };
    let path = &deep::trails()[i].path;
    let delta = q - path[0];
    let axis = deep::chamber_bearing(i);
    // Keep both approaches and the view from the bend to BOTH hidden
    // shelves clear, including the shallow route outside the worn track.
    delta.length_squared() < 24. * 24.
        || ((-5.0..225.).contains(&delta.dot(axis)) && delta.dot(axis.perp()).abs() < 60.)
        || path.windows(2).any(|s| segavst(q, s[0], s[1]) < 9.)
        || q.distance_squared(path[4]) < 16. * 16.
        || q.distance_squared(path[2]) < 14. * 14.
        || passages::cuts().iter().any(|c| {
            c.lower
                .iter()
                .any(|a| a.xz().distance_squared(q) < 10. * 10.)
        })
}

fn timber(q: Vec2, hall: Option<usize>) -> bool {
    match hall {
        Some(1 | 4 | 6) => passages::cuts()
            .iter()
            .any(|c| c.bottom().xz().distance_squared(q) < 49. * 49.),
        // The Pith's orchard hoist, at the edge of the swept turning yard.
        Some(15) => q.distance_squared(deep::SIGHTS[15].1) < 44. * 44.,
        _ => false,
    }
}

// Read the same four vertices once for the material cell and the actual
// triangle supporting the root. No tile generation inside the scatter pass.
pub(super) fn bed(q: Vec2) -> (f32, f32, Mark) {
    let base = (q * 0.5).floor() * 2.;
    let uv = (q - base) * 0.5;
    let h = [
        base,
        base + Vec2::X * 2.,
        base + Vec2::Y * 2.,
        base + Vec2::splat(2.),
    ]
    .map(|p| hojd_under(p.x, p.y));
    let ny = Bit::normal_y(h);
    let centre = Bit::triangle(h, 0.5, 0.5);
    let mark = deep::ground(base + Vec2::ONE, centre, ny).0;
    (Bit::triangle(h, uv.x, uv.y), ny, mark)
}

pub(super) fn scatter(lo: Vec2, size: f32, emit: &mut impl FnMut(Plant)) {
    let hi = lo + Vec2::splat(size);
    let centre = (lo + hi) * 0.5;
    let nearby = deep::SIGHTS
        .iter()
        .position(|&(_, p)| p.distance_squared(centre) < (2100. + size).powi(2));
    // Far inside the salt field no fuel bed or exposed mineral vein can
    // survive. Brine and the salt chambers themselves are exceptions.
    let salt = nearby.is_none() && centre.x > centre.y.abs() + 57_000. + size;
    let start = (lo / 8.).floor().as_ivec2();
    let end = (hi / 8.).ceil().as_ivec2();
    for z in start.y..end.y {
        for x in start.x..end.x {
            let q = vec2(x as f32, z as f32) * 8.
                + Vec2::splat(2.)
                + vec2(hash(x, z), hash(z, x ^ 1307)) * 4.;
            if q.cmplt(lo).any()
                || q.cmpge(hi).any()
                || q.abs().max_element() <= LOCAL_HALF
                || q.abs().max_element() >= HALF_WORLD - 500.
            {
                continue;
            }
            let water = deep::waters::sample(q);
            if water.is_some_and(|s| s.hot || s.lava) || (salt && water.is_none()) {
                continue;
            }
            let hall = nearby.filter(|&i| q.distance_squared(deep::SIGHTS[i].1) < 850. * 850.);
            let wood = timber(q, hall);
            let density = brus(q.dot(vec2(0.8, 0.6)) / 66., q.dot(vec2(-0.6, 0.8)) / 21.);
            // Coherent colonies along the strike of the fold. Thin cracks
            // give way to a continuous fringe where the water table rises.
            if !wood && water.is_none() && hash(x ^ 811, z) > density * 1.35 - 0.38 {
                continue;
            }
            if swept(q, hall) {
                continue;
            }
            let (y, ny, mark) = bed(q);
            let pos = vec3(q.x, y, q.y);
            if ny < 0.82
                || water.is_some_and(|s| y < s.level + 0.2)
                || matches!(mark, Mark::Vatten | Mark::Lava)
                || passages::sheltered(pos)
            {
                continue;
            }
            let roll = hash(z ^ 39, x);
            let mut scale = 0.64 + hash(x, z ^ 101) * 0.52;
            let mut yaw = hash(x ^ 929, z) * std::f32::consts::TAU;
            let fruiting = if hall == Some(7) { 0.50 } else { 0.22 };
            let kind = if wood && water.is_none() && roll < 0.055 && ny > 0.97 {
                scale *= 0.7;
                let axis = vec2(yaw.cos(), -yaw.sin()) * (2.45 * scale);
                if [q - axis, q + axis]
                    .iter()
                    .any(|p| (under_floor(p.x, p.y) - y).abs() > 0.19)
                {
                    continue;
                }
                Kind::Log
            } else if water.is_some() {
                // Keep both banks passable. Salt stars are sparse, cold
                // gravel carries filaments, Lantern Pool glows at its lip.
                match mark {
                    Mark::Sand if roll < 0.21 => Kind::Glow,
                    Mark::Grus | Mark::Lera => Kind::Glow,
                    Mark::Torv | Mark::Moss | Mark::Jord if hall == Some(11) || roll < 0.33 => {
                        Kind::Glow
                    }
                    Mark::Torv | Mark::Moss | Mark::Jord => Kind::Moss,
                    _ => continue,
                }
            } else {
                match mark {
                    Mark::Mineral => {
                        yaw = 0.8_f32.atan2(0.6);
                        scale *= 0.65;
                        Kind::Glow
                    }
                    // Tall fruiting bodies at Larkwood's Roots; briefer
                    // flushes in other pockets of the same deep silt.
                    Mark::Moss | Mark::Torv if ny > 0.95 && roll < fruiting => Kind::Cap,
                    Mark::Moss | Mark::Torv if roll > 0.74 => Kind::Glow,
                    Mark::Moss | Mark::Torv | Mark::Lera | Mark::Jord => Kind::Moss,
                    _ => continue,
                }
            };
            emit(Plant {
                kind,
                pos,
                scale,
                yaw,
            });
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::BTreeSet;

    fn patch(centre: Vec2, n: i32) -> Vec<Plant> {
        let origin = (centre / 32.).floor() * 32.;
        let mut plants = vec![];
        for z in -n..=n {
            for x in -n..=n {
                let lo = origin + vec2(x as f32, z as f32) * 32.;
                scatter(lo, 32., &mut |p| {
                    let q = p.pos.xz();
                    assert!(q.cmpge(lo).all() && q.cmplt(lo + Vec2::splat(32.)).all());
                    assert_eq!(p.pos.y, under_floor(q.x, q.y));
                    assert!(!deep::packed(q) && !passages::sheltered(p.pos));
                    if let Some(s) = deep::waters::sample(q) {
                        assert!(!s.lava && !s.hot && p.pos.y > s.level);
                        assert!(p.obstacle().is_none());
                    }
                    plants.push(p);
                });
            }
        }
        plants
    }

    #[test]
    fn lower_banks_respect_their_source_and_chamber() {
        let mut found = BTreeSet::new();
        for (i, c) in deep::waters::courses()[..16].iter().enumerate() {
            let plants = patch(c.at(0.5), 1);
            let edge: Vec<_> = plants
                .iter()
                .filter(|p| deep::waters::sample(p.pos.xz()).is_some())
                .collect();
            if i == 7 {
                assert!(plants.iter().any(|p| p.kind == Kind::Cap));
            }
            if c.hot || c.lava {
                assert!(edge.is_empty());
            } else {
                assert!(!edge.is_empty(), "{}", deep::SIGHTS[i].0);
            }
            if i == 11 {
                assert!(edge.iter().all(|p| p.kind == Kind::Glow));
            }
            found.extend(plants.iter().map(|p| p.kind));
        }
        assert_eq!(found, BTreeSet::from([Kind::Glow, Kind::Moss, Kind::Cap]));
    }

    #[test]
    fn shaft_timbers_leave_the_ladder_and_winding_gallery_clear() {
        let orchard = patch(deep::SIGHTS[15].1, 2);
        assert!(orchard.iter().any(|p| p.kind == Kind::Log));
        for cut in passages::cuts() {
            let plants = patch(cut.bottom().xz(), 2);
            assert!(plants.iter().any(|p| p.kind == Kind::Log), "{}", cut.name);
            for p in plants {
                for step in &cut.lower {
                    assert!(p.pos.xz().distance(step.xz()) >= 10.);
                }
            }
        }
    }

    #[test]
    fn chambers_and_haul_roads_keep_both_approaches_clear() {
        for (i, t) in deep::trails().iter().enumerate() {
            let at = t.path[0];
            let axis = deep::chamber_bearing(i);
            for p in patch(at + axis * 70., 1) {
                let v = p.pos.xz() - at;
                assert!(!(0.0..140.).contains(&v.dot(axis)) || v.dot(axis.perp()).abs() >= 55.);
            }
        }
        for r in deep::roads() {
            let at = r.point(0.5);
            for p in patch(at, 0) {
                assert_eq!(r.wear(p.pos.xz()), 0.);
            }
        }
    }

    #[test]
    fn mineral_filaments_are_low_and_dry_salt_stays_bare() {
        let mut veins = 0;
        for i in [0, 2, 4, 6, 8, 10, 12, 14] {
            let at = deep::SIGHTS[i].1 + deep::chamber_bearing(i) * 1140.;
            for p in patch(at, 1) {
                if bed(p.pos.xz()).2 == Mark::Mineral {
                    assert_eq!(p.kind, Kind::Glow);
                    assert!(p.scale < 0.8);
                    veins += 1;
                }
            }
        }
        assert!(veins > 0);
        assert!(patch(vec2(246_000., 14_000.), 1).is_empty());
    }

    #[test]
    fn colonies_have_a_single_owner_across_negative_cell_boundaries() {
        let lo = (deep::waters::courses()[7].at(0.5) / 32.).floor() * 32.;
        let mut full = vec![];
        scatter(lo, 64., &mut |p| full.push(p));
        let mut pieces = vec![];
        for y in 0..4 {
            for x in 0..4 {
                scatter(lo + vec2(x as f32, y as f32) * 16., 16., &mut |p| {
                    pieces.push(p)
                });
            }
        }
        assert!(!full.is_empty());
        let by_pos = |p: &Plant| (p.pos.x.to_bits(), p.pos.z.to_bits());
        full.sort_by_key(by_pos);
        pieces.sort_by_key(by_pos);
        assert!(pieces.windows(2).all(|p| by_pos(&p[0]) != by_pos(&p[1])));
        assert_eq!(full, pieces);
    }
}
