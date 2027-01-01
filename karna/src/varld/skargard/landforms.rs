//! Cut the chain along each flight corridor. The cap and the sheer
//! underside share a rim, so changes to the crown are measured in
//! island radii and never move the surveyed centre or the vents.
use super::{OAR, Vec2, mjuk, vec2};
use std::sync::OnceLock;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Belt {
    Inner,
    Moraine,
    Horns,
    Cirque,
    Mesa,
    Cuesta,
    Steps,
    Caldera,
    Fissure,
    Bowl,
    Folds,
    Comb,
    Spur,
}

struct Cut {
    belt: Belt,
    axis: Vec2,
    shear: f32,
    spread: f32,
}

fn cut(i: usize) -> &'static Cut {
    static CUTS: OnceLock<[Cut; OAR.len()]> = OnceLock::new();
    &CUTS.get_or_init(|| {
        std::array::from_fn(|j| {
            use Belt::*;
            // Bearings follow the rock strike on each branch, in world XZ.
            let (belt, strike) = match j {
                47..=58 => (Moraine, vec2(0.1, -1.)),   // Sailmaker's Loft
                59..=67 => (Horns, vec2(-1., -0.5)),    // Snow Sieve
                68..=78 => (Cirque, vec2(1., -0.5)),    // Fern Basket
                79..=90 => (Mesa, vec2(1., 0.1)),       // Rain Jar
                91..=101 => (Cuesta, vec2(0.4, -1.)),   // Bowstring
                102..=111 => (Steps, vec2(0.5, 1.)),    // Stone Kite
                112..=123 => (Caldera, vec2(-0.2, 1.)), // Soot Garden
                124..=132 => (Fissure, vec2(1., 0.55)), // Painted Lip
                133..=143 => (Bowl, vec2(-1., 0.5)),    // Cistern Nine
                144..=155 => (Folds, vec2(-1., -0.14)), // Upper House
                156..=165 => (Comb, vec2(-0.6, 1.)),    // Wicker Ark
                166..=175 => (Spur, vec2(-0.45, -1.)),  // Sun Lens
                _ => (Inner, vec2(OAR[j].0, OAR[j].1)),
            };
            // Deflect around the broad bends of the chain. Sample once per
            // island, never once per vertex or from the generator's RNG.
            let (x, z, _, _) = OAR[j];
            let shear = crate::brus::brus(x / 175., z / 175.) * 2. - 1.;
            let spread = crate::brus::brus(z / 118., -x / 118.) * 2. - 1.;
            let axis = (strike + strike.perp() * shear * 0.65).normalize_or(Vec2::X);
            Cut {
                belt,
                axis,
                shear,
                spread,
            }
        })
    })[i]
}

/// First two harmonics describe the long axis and headlands, the last
/// cuts scallops between them. Dot products avoid an angular wrap seam.
pub(super) fn coast(i: usize, a: Vec2) -> f32 {
    use Belt::*;
    let c = cut(i);
    let u = a.dot(c.axis);
    let v = a.dot(c.axis.perp());
    let oval = 2. * u * u - 1.;
    let fork = u * (4. * u * u - 3.);
    let cove = v * (4. * v * v - 3.);
    let bays = 2. * oval * oval - 1.;
    let shape = match c.belt {
        Inner => 0.065 * oval + 0.055 * cove,
        Moraine => 0.108 * oval - 0.025 * fork,
        Horns => 0.063 * oval - 0.086 * fork,
        Cirque => -0.045 * oval + 0.078 * fork,
        Mesa => 0.033 * oval - 0.074 * bays,
        Cuesta => 0.084 * oval + 0.041 * fork,
        Steps => 0.052 * oval - 0.054 * cove,
        Caldera => 0.036 * bays + 0.063 * cove,
        Fissure => 0.082 * oval - 0.058 * bays,
        Bowl => -0.034 * oval - 0.074 * fork,
        Folds => 0.057 * oval + 0.071 * cove,
        Comb => 0.03 * oval + 0.073 * bays,
        Spur => 0.069 * oval + 0.071 * fork,
    };
    let shore = 0.862 + shape + 0.028 * c.shear * v + 0.042 * c.spread * u;
    // Leave room for the southern launch grate and its 2.65 m apron.
    let apron = mjuk(0.78, 0.98, a.dot(vec2(0.18, 0.9836)));
    shore.clamp(0.711 + 0.093 * apron, 1.)
}

pub(super) fn crown(i: usize, q: Vec2) -> f32 {
    use Belt::*;
    let c = cut(i);
    let u = q.dot(c.axis) * (1. + 0.13 * c.spread);
    let v = q.dot(c.axis.perp()) + 0.32 * c.shear * u * u;
    let ridge = |d: f32, w| mjuk(w, 0., d.abs());
    let bump = |x, y, w| ridge(vec2(u - x, v - y).length(), w);
    let radius = vec2(u, v).length();
    let h = match c.belt {
        Inner => {
            bump(0.47, 0.18, 0.50)
                + 0.72 * bump(-0.37, -0.35, 0.47)
                + 0.46 * bump(-0.44, 0.28, 0.38)
        }
        // Parallel moraines, split horns, then a glacial amphitheatre.
        Moraine => (ridge(v - 0.39, 0.32) + 0.68 * ridge(v + 0.43, 0.35)) * mjuk(1., 0.1, u.abs()),
        Horns => {
            1.18 * bump(0.39, -0.36, 0.38)
                + 0.96 * bump(0.42, 0.28, 0.39)
                + 0.53 * ridge(v + 0.27 * u, 0.40) * mjuk(0., -0.45, u)
        }
        Cirque => {
            ridge(radius - 0.54, 0.30) * mjuk(-0.46, 0.17, u) + 0.44 * bump(-0.38, 0.36, 0.37)
        }
        // The level table breaks into a long dip slope and two benches.
        Mesa => {
            0.64 * mjuk(-0.18, 0.21, u - 0.45 * v * v)
                + 0.32 * ridge(v - 0.22, 0.41) * mjuk(-0.05, -0.42, u)
        }
        Cuesta => mjuk(-0.77, 0.45, v) * mjuk(0.64, 0.33, v - 0.13 * u),
        Steps => {
            0.41 * mjuk(-0.21, 0.09, u)
                + 0.45 * mjuk(0.27, 0.55, u - 0.14 * v)
                + 0.27 * bump(-0.52, -0.12, 0.45)
        }
        // A breached vent rim, a rift with one upthrown flank, a hollow.
        Caldera => {
            ridge(radius - 0.56, 0.275) * (0.78 - 0.38 * v) + 0.31 * bump(-0.38, -0.43, 0.37)
        }
        Fissure => (ridge(v - 0.32, 0.28) + 0.62 * ridge(v + 0.3, 0.35)) * (0.92 - 0.32 * u),
        Bowl => mjuk(0.24, 0.66, radius) * (0.62 - 0.45 * u),
        // Lower, folded western shelves, a scalloped crest, a long nose.
        Folds => {
            0.62 * ridge(v - 0.41 + 0.91 * u * u, 0.44)
                + 0.46 * ridge(v + 0.48 - 0.36 * u * u, 0.39)
        }
        Comb => {
            0.46 * ridge(u - 0.42, 0.41)
                + 0.54 * bump(0.15, 0.54, 0.35)
                + 0.53 * bump(0.22, -0.48, 0.36)
                + 0.47 * bump(-0.48, 0.14, 0.48)
        }
        Spur => ridge(v + 0.14, 0.34) * mjuk(-0.41, 0.52, u) + 0.51 * bump(-0.3, 0.4, 0.49),
    };
    // Tiny stops have little ground left between the landing pad and
    // the cliff. Grade those shoulders down to a walkable shelf.
    let r = OAR[i].3;
    (r * 0.207).min(12.5) * h * (0.18 + 0.82 * mjuk(15., 26., r))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{FLYGLEDER, bryggbrunn, o_hojd, o_relief, strandradie, vindbrunn};
    use std::collections::BTreeSet;

    #[test]
    fn each_shore_closes_and_the_southern_approach_stays_open() {
        let mut shores = BTreeSet::new();
        for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
            for vent in [vindbrunn(i), bryggbrunn(i)].into_iter().flatten() {
                let ground = o_hojd(vent).unwrap();
                assert!((ground - y).abs() < 0.05, "vent {i}: {ground} vs {y}");
            }
            // Sample both sides of the wrap and all 64 cliff segments.
            let mut profile = [0u8; 64];
            let mut summit = 0_f32;
            for k in 0..=64 {
                let a = Vec2::from_angle(std::f32::consts::TAU * k as f32 / 64.);
                let edge = strandradie(i, a);
                assert!(edge > 0. && edge <= r + 0.001);
                assert!(o_relief(i, a * edge).abs() < 0.001, "rim {i}/{k}");
                if k == 64 {
                    assert!((edge - strandradie(i, Vec2::X)).abs() < 0.001);
                    continue;
                }
                profile[k] = (edge / r * 100.).round() as u8;
                for n in 1..16 {
                    let h = o_relief(i, a * edge * (n as f32 / 16.));
                    // Only the pool on Kite's End lies below its island's lawn.
                    let pool = i == 0 && crate::back::pool_bank(a * edge * (n as f32 / 16.)) < 0.4;
                    assert!(h.is_finite() && h >= if pool { -1.1 } else { -0.001 }, "height {i}/{k}: {h}");
                    summit = summit.max(h);
                }
            }
            if !(14..=175).contains(&i) {
                continue;
            }
            assert!(shores.insert(profile), "repeated outline {i}");
            if r >= 23. {
                assert!(summit > 0.03 * r, "flat island {i}: {summit}");
            }
            if let Some(vent) = bryggbrunn(i) {
                let at = vec2(vent.x - x, vent.z - z);
                assert!(strandradie(i, at) - at.length() > 2.65);
                for n in 0..=40 {
                    let h = o_relief(i, at * (n as f32 / 40.));
                    assert!(h.abs() < 0.08, "launch lane {i}/{n}: {h}");
                }
            }
        }
        let mut chains = vec![];
        for route in &FLYGLEDER[..12] {
            let last = *route.last().unwrap();
            let belt = cut(last).belt;
            assert!(!chains.contains(&belt), "duplicate harbour geology {last}");
            chains.push(belt);
        }
    }
}
