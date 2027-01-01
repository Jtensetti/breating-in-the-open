//! Fixed load-bearing bodies on Kite's End. One map gives the client's
//! placement, the camera's obstacles and the floors on the server.
use crate::{Vec2, Vec3, back, varld::Hinder};

/// Modell, fotpunkt X/Z, riktning runt Y, skala.
pub const PLATS: &[(&str, f32, f32, f32, f32)] = &[
    ("orchard", 122.2, 319.2, -0.4, 1.05),
    ("orchard", 98.3, 296.6, 0.6, 1.15),
    ("orchard", 125.8, 301.7, 2.7, 1.0),
    ("orchard", 138., 292., 3.5, 1.5),
    ("orchard", 131.5, 281.5, 1.2, 1.3),
    ("orchard", 107., 323.2, 0.1, 1.2),
    ("orchard", 136., 317., 0.4, 1.12),
    ("orchard", 120., 326., 1.7, 1.17),
    ("orchard", 93., 302., -1., 1.1),
    ("orchard", 97.5, 280.5, 0.4, 1.25),
    ("orchard", 146., 306., 2.8, 0.92),
    ("orchard", 100., 286., 2.7, 0.82),
    ("mill", 103., 312.9, 1.25, 1.0),
    ("mill", 101., 322., 1.9, 0.86),
    ("mill", 101.3, 290., 0.65, 1.2),
    ("mill", 131., 293., -0.8, 1.18),
    ("mill", 136., 312., -1.6, 1.0),
    ("mill", 140.5, 301.8, -1.35, 1.26),
    ("market", 107.9, 314., 1.57, 1.09),
    ("market", 108.1, 319., 1.57, 1.0),
    ("market", 130., 308.95, -1.57, 0.95),
    ("sail", 127.5, 287., 0.54, 1.35),
    ("sail", 135., 284., 1.2, 1.2),
    ("sail", 108.2, 287.6, -0.35, 2.3),
    // Around the pool, then at the foot of the brow.
    ("boulder", 114.4, 314.1, 0.4, 0.95),
    ("boulder", 117.2, 315.3, 1.9, 0.72),
    ("boulder", 122., 315.2, 2.8, 1.1),
    ("boulder", 124.6, 314.4, 0.9, 0.9),
    ("boulder", 126., 311.9, 2.2, 1.35),
    ("boulder", 110.9, 296.2, 1.1, 1.3),
    ("boulder", 111.6, 293.4, 2.5, 0.9),
    ("boulder", 119.5, 299.7, 0.2, 1.45),
    ("boulder", 121.1, 298.4, 1.5, 0.8),
];

/// The paved walks, as bends to pass through and a width in slabs.
const PATHS: &[(&[(f32, f32)], i32)] = &[
    (&[(112., 330.), (111.2, 324.), (112., 318.), (110.5, 313.), (109.9, 308.7)], 4),
    (&[(110., 305.3), (110.3, 303.4), (112.5, 301.4), (114.5, 299.4), (115., 297.), (115.4, 294.4)], 4),
    (&[(115.4, 294.4), (117.3, 290.5), (117.9, 285.), (120., 278.)], 3),
    (&[(116., 294.3), (121., 295.8), (127., 295.)], 3),
    (&[(112.2, 317.6), (117., 317.2), (123., 317.1), (128.6, 315.4), (131.6, 311.9)], 2),
    (&[(125.4, 295.4), (128., 299.5), (128.6, 304.6)], 2),
];

/// Each walk as a row of points, one slab apart, on a smooth curve.
pub fn paths() -> &'static [(Vec<Vec2>, i32)] {
    static ROWS: std::sync::OnceLock<Vec<(Vec<Vec2>, i32)>> = std::sync::OnceLock::new();
    ROWS.get_or_init(|| {
        PATHS.iter().map(|&(bends, width)| {
            let at = |i: usize| Vec2::from(bends[i]);
            let mut row = vec![at(0)];
            for i in 0..bends.len() - 1 {
                let (a, b) = (at(i), at(i + 1));
                let (before, after) = (at(i.saturating_sub(1)), at((i + 2).min(bends.len() - 1)));
                for k in 1..=64 {
                    let t = k as f32 / 64.;
                    let p = ((b - before) * t + (before * 2. - a * 5. + b * 4. - after) * t * t
                        + (a * 3. - before - b * 3. + after) * t * t * t) * 0.5 + a;
                    if p.distance(row[row.len() - 1]) >= 0.62 { row.push(p); }
                }
            }
            (row, width)
        }).collect()
    })
}

pub fn hinder(p: Vec3, r: f32, ut: &mut Vec<Hinder>) {
    if !(328.0..342.0).contains(&p.y) || (p.x - 120.).abs() > 38. || (p.z - 300.).abs() > 38. {
        return;
    }
    let mut add = |h: Hinder| {
        if h.avst(p.x, p.z).0 < r {
            ut.push(h)
        }
    };
    for &(typ, x, z, a, s) in PLATS {
        if (p.x - x).abs() > 4. + r || (p.z - z).abs() > 4. + r {
            continue;
        }
        let cylinder = |rad: f32, top: f32| Hinder::cyl(x, z, rad * s, 329.8, 330. + top * s);
        match typ {
            "mill" => mill(x, z, a, s, &mut add),
            "orchard" => add(cylinder(0.42, 3.8)),
            "market" => add(Hinder::lada(x, z, 1.24 * s, 0.62 * s, a, 329.8, 330. + s)),
            "sail" => add(cylinder(0.1, 3.4)),
            "boulder" => {
                let foot = back::floor(x, z);
                add(Hinder::cyl(x, z, 0.92 * s, foot - 0.6, foot + 0.48 * s));
            }
            _ => unreachable!(),
        }
    }
    let brow = 330. + back::BROW;
    for side in [-1., 1.] {
        add(Hinder::cyl(115. + side * 3., 297., 0.65, brow - 0.1, brow + 4.5));
        add(Hinder::cyl(115. + side * 2.28, 297., 0.47, brow + 4.5, brow + 8.4));
    }
    add(Hinder::cyl(115., 297., 1.26, brow + 2.37, brow + 5.62));
    add(Hinder::lada(110., 307., 1.27, 2.1, 0., 329.98, 330.32));
    for i in 0..4 {
        add(Hinder::cyl(
            117. + 0.21 * (i % 2) as f32,
            305.8 + i as f32 * 0.8,
            0.5,
            329.95,
            330.24,
        ));
    }
}

pub(crate) const MILL_CEILING: f32 = 3.12;

/// Keep Kite's End's original round tile roofs, mill positions and headings.
/// The script uses Basis(UP, angle) directly. +Z points towards the street.
fn mill(x: f32, z: f32, angle: f32, scale: f32, add: &mut impl FnMut(Hinder)) {
    let up = |height| 330. + height * scale;
    let floor = up(crate::varld::sky_houses::FLOOR);
    add(Hinder::cyl(x, z, 2.45 * scale, 329.8, floor));
    add(Hinder::cyl(x, z, 2.42 * scale, up(MILL_CEILING), up(3.8)));
    add(Hinder::cyl(x, z, 1.48 * scale, up(3.8), up(5.25)));
    let mut panel = |yaw: f32, dx, dz, hx, hz, low, high| {
        let (s, c) = (angle + yaw).sin_cos();
        add(Hinder::lada(
            x + (dx * c + dz * s) * scale,
            z + (dz * c - dx * s) * scale,
            hx * scale,
            hz * scale,
            -angle - yaw,
            low,
            high,
        ));
    };
    // The three omitted facets leave the entry open. The rear counter
    // and both jambs stay outside the walking lane.
    for i in 2..=18 {
        panel(
            i as f32 * std::f32::consts::TAU / 20.,
            0.,
            2.30,
            0.38,
            0.12,
            floor,
            up(MILL_CEILING),
        );
    }
    for side in [-1., 1.] {
        panel(0., 1.05 * side, 2.26, 0.12, 0.24, floor, up(MILL_CEILING));
    }
    panel(0., 0., 2.26, 0.93, 0.24, up(2.54), up(MILL_CEILING));
    panel(0., 0., -1.60, 0.95, 0.38, floor, up(0.98));
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn stigen_och_bron() {
        let blocked = |x, z, y| {
            let mut h = vec![];
            hinder(Vec3::new(x, y, z), 0.32, &mut h);
            h.iter().any(|b| b.y0 < y && b.y1 > y)
        };
        assert!(!blocked(112., 318., 331.));
        assert!(blocked(110., 307., 330.1));
        assert!(blocked(112., 297., 332.));
        assert!(!blocked(115., 297., 332.));
        assert!(!blocked(115., 297., 11.));
        assert!(!blocked(126., 296., 331.));
        // Every walk is open, apart from the stones of the ford and the bridge deck.
        for (row, _) in paths() {
            for p in row { assert!(!blocked(p.x, p.y, back::floor(p.x, p.y) + 0.9), "{p}"); }
        }
    }
}
