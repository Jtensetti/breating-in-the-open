//! The substrate records what was deposited here. A rain shower or a
//! tool may change its surface without replacing the underlying bed.
use super::{Mark, Vec2, brus, expanse, inkwell, rivers};
use Mark::*;

/// Follow the rock strike across the home lands and the workings below.
/// Shifting the cross-strike sample with height exposes narrow mineral
/// bands on a cut face, without a separate grid of ore locations.
pub(super) fn vein(p: Vec2, elevation: f32) -> bool {
    let along = (0.8 * p.x + 0.6 * p.y) / 88.;
    let across = (0.8 * p.y - 0.6 * p.x) / 23.;
    (brus(along, across + elevation / 15.) - 0.51).abs() < 0.033
}

/// Bars of coarse shingle form in the fast reaches. The flatter banks
/// of the Bobbin and Little Vote hold fine sediment above the waterline.
pub(super) fn alluvium(s: rivers::Sample, h: f32, ny: f32) -> Option<Mark> {
    let rise = h - s.level;
    if rise > 2.4 {
        return None;
    }
    Some(if ny < 0.82 {
        Sten
    } else if ny < 0.94 || s.channel_speed_squared > 0.87 * 0.87 {
        Grus
    } else if rise < 1.05 {
        Lera
    } else {
        Jord
    })
}

/// Pool edges collect wet fines. Slightly higher hummocks retain the
/// decomposed mat. Keep a dry moss cap on the exposed ridges.
pub(super) fn fen(p: Vec2, height: f32, ny: f32) -> Option<Mark> {
    if height > 7. || ny < 0.91 {
        return None;
    }
    let sedge = brus(p.x * 0.016 + 24., p.y * 0.013);
    if height < 0.42 + 0.76 * sedge {
        Some(Lera)
    } else if height < 1.35 + 5.3 * sedge && sedge > 0.30 {
        Some(Torv)
    } else {
        None
    }
}

/// The local Underfold. Use the actual floor at the cell's diagonal
/// when testing the water plane, as the swimmer and survey do.
pub fn under_mark(p: Vec2, h: f32, ny: f32) -> Mark {
    if let Some(mark) = expanse::deep::approach_mark(p) {
        return mark;
    }
    let water = inkwell::plane(p);
    if water.is_some_and(|level| h < level) {
        return Vatten;
    }
    if ny < 0.72 {
        return Sten;
    }
    if let Some(level) = water {
        if ny > 0.94 && h - level < 1.25 {
            return Lera;
        }
        if h - level < 2.6 {
            return Grus;
        }
    }
    let grains = brus(p.x * 0.03, p.y * 0.03);
    // Preserve the bare outer seam where the low galleries reach the chart.
    if p.length_squared() < (super::VARLD_R - 20.).powi(2) {
        if vein(p, h - super::UNDER) {
            return Mineral;
        }
        if ny < 0.86 {
            return Grus;
        }
        if grains > 0.65 && h < super::UNDER - 23. && ny > 0.97 {
            return Lera;
        }
    }
    if grains > 0.5 { Moss } else { Aska }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::{
            OAR, Varld,
            expanse::{deep, reach, sky},
            island_spring, o_relief,
        },
        vec2, vec3,
    };

    fn scene(world: &Varld) -> Omgivning<'_> {
        Omgivning {
            varld: world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        }
    }

    #[test]
    fn walk_across_eight_distinct_home_beds() {
        let w = Varld::ny();
        let env = scene(&w);
        // Flat, clear sites on the Common, Merrowen tidal bank, the hill
        // over Brindlewick, Skeld moraine, Tavara vein and low Fenmarket hummock.
        for (x, z, material) in [
            (21., -19., Sten),
            (27., -25., Gras),
            (-641., -69., Sand),
            (-637., -73., Lera),
            (-587., 89., Jord),
            (105., -645., Grus),
            (1047., -41., Mineral),
            (-2061., -71., Torv),
        ] {
            let at = vec3(x, w.hojd(x, z, false), z);
            assert!(
                env.normal(at).y > 0.92 && env.vatten(at) <= at.y,
                "{material:?}"
            );
            let mut body = Kropp {
                pos: at,
                ork: MANNISKA.maxork,
                ..Default::default()
            };
            let input = Indata {
                dir: Vec2::X,
                ..Default::default()
            };
            for _ in 0..24 {
                assert_eq!(env.marktyp(body.pos), material, "{:?}", body.pos);
                steg(&mut body, &MANNISKA, &input, &env, false, crate::DT);
            }
            assert!(
                body.pos.x > at.x + 1. && body.lage == Lage::Mark,
                "{material:?} {:?}",
                body.pos
            );
        }
    }

    #[test]
    fn the_same_address_samples_separate_rock_and_soil_on_each_level() {
        let w = Varld::ny();
        let env = scene(&w);
        // Sample actual collision cells up to 72 m away from the quays.
        // Cell centres fall on the same two-metre lattice at all distances.
        let mut beds = [0u32; 3];
        for &(_, centre) in reach::SIGHTS.iter().take(4) {
            let sky = sky::all()
                .iter()
                .find(|isle| isle.centre == centre)
                .unwrap();
            for j in -9..=9 {
                for k in -9..=9 {
                    let p = centre + vec2(1. + k as f32 * 8., 1. + j as f32 * 8.);
                    let Some((deck, _)) = sky.deck(p - centre) else {
                        continue;
                    };
                    for (layer, level) in [w.hojd(p.x, p.y, false), w.hojd(p.x, p.y, true), deck]
                        .into_iter()
                        .enumerate()
                    {
                        let at = vec3(p.x, level, p.y);
                        if env.normal(at).y < 0.81 || level < env.vatten(at) {
                            continue;
                        }
                        assert!((env.mark(at) - level).abs() < 0.1);
                        let m = env.marktyp(at);
                        if layer == 2 {
                            assert_eq!(sky::footing(at), Some(m));
                        }
                        beds[layer] |= 1 << (m as u8);
                    }
                }
            }
        }
        let at = deep::SIGHTS[11].1 - vec2(71., 71.);
        let level = w.hojd(at.x, at.y, true);
        assert_eq!(env.marktyp(vec3(at.x, level, at.y)), Lera);
        for (i, found) in beds.into_iter().enumerate() {
            for m in [Sten, Sand, Grus, Jord, Torv, Mineral] {
                assert_ne!(found & (1 << (m as u8)), 0, "Missing {m:?} on layer {i}");
            }
            if i != 1 {
                assert_ne!(found & (1 << (Gras as u8)), 0);
            }
        }
    }

    #[test]
    fn springs_leave_shingle_above_and_mud_below_the_bridge() {
        let w = Varld::ny();
        let env = scene(&w);
        for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
            let Some(s) = island_spring(i) else { continue };
            for (j, t) in [-0.70, 0.70].into_iter().enumerate() {
                let deposit = [Grus, Lera][j];
                let found = [-1., 1.].into_iter().any(|side| {
                    let q = s.line(t) + vec2(side * (s.width(t) + 0.4), 0.);
                    let at = vec3(x + q.x, y + o_relief(i, q), z + q.y);
                    env.marktyp(at) == deposit
                });
                assert!(found, "Island {i} lost {deposit:?} near its spring");
            }
        }
    }

    #[test]
    fn wet_beds_follow_the_collision_diagonal_at_river_and_ocean_edges() {
        let w = Varld::ny();
        let verify = |p: Vec2, level: f32, name: &str| {
            let floor = w.hojd(p.x, p.y, false);
            let material = w.mark(p.x, p.y, false);
            assert_eq!(
                material == Vatten,
                floor < level,
                "{name} at {p:?} has {material:?} on floor {floor} with water at {level}"
            );
        };
        // Both cells straddle sea level along the western shore.
        for p in [vec2(-354999., 22501.), vec2(-264999., 267501.)] {
            verify(p, 0., "Western shore");
        }
        // Sample actual two-metre cells, including steep diagonal cuts.
        for river in rivers::all() {
            for pair in river.nodes.windows(2) {
                let d = pair[1] - pair[0];
                let across = vec2(d.x, d.z).normalize().perp();
                for j in 0..15 {
                    let q = pair[0] + d * (j as f32 / 15.);
                    for i in -10..=10 {
                        let p = vec2(q.x, q.z) + across * (2. * i as f32);
                        let centre = (p * 0.5).floor() * 2. + Vec2::ONE;
                        if let Some(s) = rivers::sample(centre) {
                            verify(centre, s.level, river.name);
                        }
                    }
                }
            }
        }
    }

    #[test]
    fn a_single_cell_can_have_both_a_dry_lip_and_a_submerged_foot() {
        let w = Varld::ny();
        let env = scene(&w);
        // Keep both probes inside the same two-metre contact cell. These
        // are the sea shore, the Bobbin, Milk Run and the flooded pump yard.
        for (x, z, below) in [
            (-355000., 22500., false),
            (1926., -2482., false),
            (3000., 1080., false),
            (-1370., 2138., true),
        ] {
            let mut wet = 0;
            for i in 0..8 {
                for j in 0..8 {
                    let x = x + 0.25 * i as f32;
                    let z = z + 0.25 * j as f32;
                    let at = vec3(x, w.hojd(x, z, below), z);
                    let under_water = at.y < env.vatten(at);
                    wet += usize::from(under_water);
                    assert_eq!(env.marktyp(at) == Vatten, under_water, "{at:?}");
                }
            }
            assert!((1..64).contains(&wet), "no shoreline at {x} {z}");
        }
    }

    #[test]
    fn fast_rivers_have_more_shingle_than_mud_on_walkable_banks() {
        let w = Varld::ny();
        let env = scene(&w);
        for r in rivers::all() {
            let (mut mud, mut gravel, mut peak) = (0, 0, 0f32);
            for pair in r.nodes.windows(2) {
                let d = pair[1] - pair[0];
                let across = vec2(d.x, d.z).normalize().perp();
                for k in 0..4 {
                    let c = pair[0] + d * (k as f32 * 0.25);
                    let axis = vec2(c.x, c.z);
                    peak = peak.max(rivers::sample(axis).unwrap().current.length());
                    for step in -12..=12 {
                        let p = axis + across * step as f32;
                        let at = vec3(p.x, w.hojd(p.x, p.y, false), p.y);
                        if at.y <= env.vatten(at) || env.normal(at).y <= 0.9 {
                            continue;
                        }
                        match env.marktyp(at) {
                            Lera => mud += 1,
                            Grus => gravel += 1,
                            _ => {}
                        }
                    }
                }
            }
            assert!(mud > 0 && gravel > 0, "{} lacks a bank transition", r.name);
            let fast = peak > 0.87;
            assert_eq!(
                fast,
                gravel > mud,
                "{} at {peak} m/s has {mud} mud and {gravel} shingle samples",
                r.name
            );
        }
    }
}
