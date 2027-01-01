//! The Porcelain Hills. A spring under the glazed slope fills seven basins, one
//! below the other. Minerals in the water build each lip, and the lowest basin
//! drains through the clay. Rim and face are wide enough for the two metre survey.
use super::{Sample, Vec2, Vec3, lerp, mjuk, vec2, vec3};

/// The spring eye. The water runs along `DOWN`.
pub const EYE: Vec2 = vec2(1496., 2280.);
const DOWN: Vec2 = vec2(0.38268343, -0.92387953);
/// Downhill, sideways, radius and level of every basin.
const POOLS: [[f32; 4]; 7] = [
    [4., 0., 6., 49.2], [15.5, 4., 7., 47.4], [29., -3., 7.5, 45.3], [42.5, 5., 7.5, 43.2],
    [57.5, -2., 8.5, 40.9], [72.5, 6., 8., 38.5], [89., 0., 10., 35.9],
];
// The diagonal of a two metre cell. A narrower lip can fall between its corners.
const RIM: f32 = 2.83;
const LIP: f32 = 0.5;
const DEEP: f32 = 1.0;

fn local(p: Vec2) -> Option<Vec2> {
    let v = p - EYE;
    let q = vec2(v.dot(DOWN), v.dot(DOWN.perp()));
    (q.x > -24. && q.x < 122. && q.y.abs() < 38.).then_some(q)
}
/// How far inside the edge of basin `i` a point lies. Negative outside.
fn inside(i: usize, q: Vec2) -> f32 {
    let [x, y, r, _] = POOLS[i];
    let v = q - vec2(x, y);
    let a = v.y.atan2(v.x);
    r * (1. + 0.09 * (3. * a + i as f32).sin() + 0.05 * (5. * a + 2. * i as f32).sin()) - v.length()
}
/// Where the lip of basin `i` is worn down: how far past its edge, how far off the middle.
fn notch(i: usize, q: Vec2) -> Option<(f32, f32)> {
    let next = POOLS.get(i + 1)?;
    let at = vec2(POOLS[i][0], POOLS[i][1]);
    let way = (vec2(next[0], next[1]) - at).normalize();
    let side = (q - at).perp_dot(way).abs();
    let past = -inside(i, q);
    (side < 2.6 && past > -1. && past < RIM + 2.5 && (q - at).dot(way) > 0.).then_some((past, side))
}
/// The sheet of water in the notch, from one level to the next.
fn sheet(i: usize, past: f32) -> f32 { lerp(POOLS[i][3], POOLS[i + 1][3], mjuk(RIM - 0.4, RIM + 2., past)) }

pub fn near_tile(origin: Vec2, size: f32) -> bool {
    let mid = EYE + DOWN * 49.;
    mid.distance(mid.clamp(origin, origin + Vec2::splat(size))) < 82.
}
/// Glazed stone lies round every basin and on the faces between them.
pub fn glazed(p: Vec2) -> bool {
    local(p).is_some_and(|q| (0..POOLS.len()).any(|i| inside(i, q) > -11. + 3. * (q.x * 0.5 + q.y * 0.37).sin()))
}
/// The level of the nearest basin, as the client draws it. The falls between them are `ribbons`.
pub fn still(p: Vec2) -> Option<f32> { local(p).and_then(basin).map(|(level, _)| level) }

// Well outside a basin the level sinks faster than its face does, so a dry
// corner of the drawn sheet stays under the ground.
fn basin(q: Vec2) -> Option<(f32, f32)> {
    (0..POOLS.len()).filter_map(|i| {
        let e = inside(i, q);
        (e > -4.5).then_some((POOLS[i][3] + ((e + 1.) * 1.7).min(0.), e))
    }).max_by(|a, b| a.0.total_cmp(&b.0))
}

/// The six sheets of falling water. Rows run down the fall, each with a place and a velocity.
pub fn ribbons() -> impl Iterator<Item = Vec<[(Vec3, Vec2); 5]>> {
    (0..POOLS.len() - 1).map(|i| {
        let (a, b) = (vec2(POOLS[i][0], POOLS[i][1]), vec2(POOLS[i + 1][0], POOLS[i + 1][1]));
        let way = (b - a).normalize();
        let edge = (0..400).map(|s| s as f32 * 0.05).find(|&s| inside(i, a + way * s) < 0.).unwrap();
        (0..=12).map(|k| {
            let past = -0.8 + k as f32 * 0.42;
            std::array::from_fn(|j| {
                let across = (j as f32 - 2.) * 0.5;
                let q = a + way * (edge + past) + way.perp() * across * (1.15 + 0.07 * k as f32);
                let p = EYE + DOWN * q.x + DOWN.perp() * q.y;
                let round = 0.10 - 0.05 * across * across;
                let way = DOWN * way.x + DOWN.perp() * way.y;
                (vec3(p.x, sheet(i, past) + round, p.y), way * 1.6)
            })
        }).collect()
    })
}

pub(in crate::varld) fn carve(p: Vec2, old: f32) -> f32 {
    let Some(q) = local(p) else { return old };
    let (mut cut, mut built, mut bowl) = (old, f32::NEG_INFINITY, None);
    for (i, pool) in POOLS.iter().enumerate() {
        let (e, level) = (inside(i, q), pool[3]);
        if e < -30. { continue; }
        // Uphill the slope is cut back, downhill the lip stands on a steep face.
        cut = cut.min(level + LIP + (-e - RIM).max(0.) * 1.1);
        if e > 0. && bowl.is_none() {
            bowl = Some(level + LIP - (LIP + DEEP) * mjuk(0., 2.6, e));
        } else if bowl.is_none() {
            built = built.max(level + LIP - (-e - RIM).max(0.) * 2.4);
        }
    }
    let mut h = bowl.unwrap_or(cut).max(built);
    for i in 0..POOLS.len() - 1 {
        if let Some((past, side)) = notch(i, q) { h = h.min(sheet(i, past) - 0.35 + 1.2 * (side - 1.2).max(0.)); }
    }
    h
}

pub(super) fn sample(p: Vec2) -> Option<Sample> {
    let q = local(p)?;
    let (mut level, mut best) = basin(q).unwrap_or((f32::NEG_INFINITY, 0.));
    let mut current = Vec2::ZERO;
    for i in 0..POOLS.len() - 1 {
        if let Some((past, side)) = notch(i, q) && side < 2.2 && sheet(i, past) > level - 0.01 {
            let way = vec2(POOLS[i + 1][0] - POOLS[i][0], POOLS[i + 1][1] - POOLS[i][1]).normalize();
            (level, best) = (sheet(i, past), 0.);
            current = (DOWN * way.x + DOWN.perp() * way.y) * 1.3 * mjuk(2.2, 0.8, side);
        }
    }
    (level > f32::NEG_INFINITY).then_some(Sample {
        level, current, channel_speed_squared: current.length_squared(), distance: (-best).max(0.),
        width: 3., bank: 9., lip: LIP, apron: 0., shelf: 0., shoal: 0.,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{DT, instans::Rum, kropp::{Indata, Kropp, MANNISKA, Omgivning, steg}, varld::{Mark, Varld}};

    fn world_at(q: Vec2) -> Vec2 { EYE + DOWN * q.x + DOWN.perp() * q.y }

    #[test]
    fn every_basin_holds_water_and_spills_into_the_next() {
        let world = Varld::ny();
        let env = Omgivning { varld: &world, rum: &Rum::Varld, tid: 28., extra: &[], falt: &|_, _| None, borta: &|_| false };
        for (i, pool) in POOLS.iter().enumerate() {
            let c = world_at(vec2(pool[0], pool[1]));
            let at = vec3(c.x, pool[3], c.y);
            assert_eq!(env.marktyp(at), Mark::Vatten, "basin {i}");
            assert!(env.vatten(at) >= pool[3] && env.mark(at) < pool[3] - 0.7, "basin {i}");
            // Walk the whole lip. Only the notch and the face of the basin above let water by.
            for k in 0..48 {
                let out = Vec2::from_angle(k as f32 * std::f32::consts::TAU / 48.);
                let q = (0..400).map(|s| vec2(pool[0], pool[1]) + out * (s as f32 * 0.05)).find(|&q| inside(i, q) < -1.4).unwrap();
                // The survey has a point every two metres, so a notch wears the lip that far to each side.
                let open = (0..POOLS.len()).any(|j| j != i && inside(j, q) > -RIM
                    || (0..8).any(|k| notch(j, q + Vec2::from_angle(k as f32 * 0.785) * 2.).is_some()));
                let p = world_at(q);
                assert!(open || world.hojd(p.x, p.y, false) > pool[3] + 0.1, "basin {i} leaks at {q:?}");
            }
            if let Some(next) = POOLS.get(i + 1) {
                assert!(pool[3] - next[3] > 1.5);
                let way = (vec2(next[0], next[1]) - vec2(pool[0], pool[1])).normalize();
                let wet = (0..60).map(|s| world_at(vec2(pool[0], pool[1]) + way * (pool[2] + s as f32 * 0.08)))
                    .filter(|&p| sample(p).is_some_and(|s| s.level > world.hojd(p.x, p.y, false))).count();
                assert!(wet > 10, "the fall below basin {i} is dry");
            }
        }
    }

    #[test]
    fn nobody_is_trapped_in_a_basin() {
        let world = Varld::ny();
        let env = Omgivning { varld: &world, rum: &Rum::Varld, tid: 28., extra: &[], falt: &|_, _| None, borta: &|_| false };
        for pool in POOLS {
            let c = world_at(vec2(pool[0], pool[1]));
            let mut k = Kropp { pos: vec3(c.x, world.hojd(c.x, c.y, false), c.y), ork: 100., ..Default::default() };
            let side = DOWN.perp() * if pool[1] > 0. { 1. } else { -1. };
            for _ in 0..(14. / DT) as usize { steg(&mut k, &MANNISKA, &Indata { dir: side, ..Default::default() }, &env, false, DT); }
            let q = local(vec2(k.pos.x, k.pos.z));
            assert!(q.is_none_or(|q| (0..POOLS.len()).all(|i| inside(i, q) < 0.)), "stuck at {:?}", k.pos);
        }
    }
}
