//! Kite's End. Both sheets leave the island horizontally. The impact
//! scours a deep pocket in the gravel, with a shallower apron downwind.
use super::{Sample, Vec2, lerp, mjuk, vec2};
use crate::{kropp::G, varld::OAR};

const Z: f32 = 307.;
const REACH: f32 = 16.;
const LEVELS: [f32; 2] = [11.3, 13.5];

fn centre(index: usize) -> Vec2 {
    let (x, z, y, radius) = OAR[0];
    let edge = (radius * radius - (Z - z).powi(2)).sqrt();
    let flight = (2. * (y + 0.12 - LEVELS[index]) / G).sqrt();
    let side = if index == 0 { -1. } else { 1. };
    vec2(x + side * (edge + 1.15 * flight), Z)
}

pub fn near_tile(origin: Vec2, size: f32) -> bool {
    let end = origin + Vec2::splat(size);
    (0..2).any(|i| {
        let c = centre(i);
        c.distance_squared(c.clamp(origin, end)) <= REACH * REACH
    })
}

fn pocket(p: Vec2) -> Option<(Vec2, f32, f32)> {
    if (p.y - Z).abs() > REACH {
        return None;
    }
    let i = usize::from(p.x > OAR[0].0);
    let offset = p - centre(i);
    if offset.length_squared() > REACH * REACH {
        return None;
    }
    // A longer tongue follows each hollow's natural grade. Retain the
    // old dry ground beyond the bank, including the cart roads.
    let side = if i == 0 { -1. } else { 1. };
    let d =
        vec2(offset.x + side * 0.1 * offset.y, offset.y * 0.93).length() - side * 0.06 * offset.y;
    Some((offset, LEVELS[i], d))
}

pub(in crate::varld) fn carve(p: Vec2, old: f32) -> f32 {
    let Some((_, level, d)) = pocket(p) else {
        return old;
    };
    if d >= 11. {
        return old;
    }
    let bed = level - 3.6 + 0.45 * mjuk(0., 4., d);
    let rim = lerp(level + 0.8, old, mjuk(9., 11., d));
    lerp(bed, rim, mjuk(3., 9., d))
}

pub(super) fn sample(p: Vec2) -> Option<Sample> {
    let (offset, level, distance) = pocket(p)?;
    // The falling jet fans out on contact. Its horizontal push dies
    // before shore, so waders can climb out against the current.
    let current =
        offset.normalize_or_zero() * 0.78 * mjuk(0., 1.5, distance) * mjuk(7., 2., distance);
    Some(Sample {
        level,
        current,
        channel_speed_squared: current.length_squared(),
        distance,
        width: 3.,
        bank: 9.,
        lip: 0.8,
        apron: 0.,
        shelf: 0.,
        shoal: 0.,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::kropp::ground;
    use crate::{
        DT, back,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::{Mark, Varld},
    };
    use glam::vec3;

    #[test]
    fn both_curtains_land_in_swimmable_water_even_in_crosswinds() {
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let (x, z, y, radius) = OAR[0];
        for (i, level) in LEVELS.into_iter().enumerate() {
            // The pools swell with the rain like every other water.
            let at = centre(i);
            let level = ground::lifted(level, ground::high_water(vec3(at.x, level, at.y), env.tid));
            let side = if i == 0 { -1. } else { 1. };
            let c = centre(i);
            assert!(near_tile((c / 64.).floor() * 64., 64.));
            for j in -12..=12 {
                let row = Z + j as f32 / 8.;
                let lip = (radius * radius - (row - z).powi(2)).sqrt();
                let start = vec3(x + side * (lip - 0.001), y, row);
                let speed = back::brook_current(start).x;
                let flight = (2. * (env.vatten(start) - level) / G).sqrt();
                for sway in [-0.09, 0.09] {
                    let landing = vec2(start.x + (speed + sway) * flight, row);
                    for wind in [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y] {
                        let p = landing + wind * (0.06 * flight * flight);
                        let q = vec3(p.x, level, p.y);
                        assert_eq!(env.vatten(q), ground::lifted(LEVELS[i], ground::high_water(q, env.tid)));
                        assert_eq!(env.marktyp(q), Mark::Vatten);
                        assert!(env.mark(q) < level - 2., "{q:?}");
                    }
                }
            }
            let mut k = Kropp {
                pos: vec3(c.x + 1.5, level - 0.9, c.y),
                ork: 100.,
                ..Default::default()
            };
            for _ in 0..30 {
                steg(&mut k, &MANNISKA, &Indata::default(), &env, false, DT);
            }
            assert_eq!(k.lage, Lage::Sim);
            assert!(k.pos.x > c.x + 1.65);
            let swim = Indata {
                dir: Vec2::X,
                ..Default::default()
            };
            for _ in 0..(5. / DT) as usize {
                steg(&mut k, &MANNISKA, &swim, &env, false, DT);
                if k.pos.x > c.x + 10. {
                    break;
                }
            }
            assert!(k.pos.x > c.x + 10., "trapped on bank at {:?}", k.pos);
            assert_eq!(k.lage, Lage::Mark);

            for j in 0..64 {
                let rim = c + Vec2::from_angle(j as f32 * std::f32::consts::TAU / 64.) * 11.;
                let q = vec3(rim.x, level, rim.y);
                assert!(env.mark(q) > level);
                assert_ne!(env.marktyp(q), Mark::Vatten);
            }
        }
    }
}
