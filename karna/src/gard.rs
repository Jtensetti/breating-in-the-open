//! Fixed load-bearing bodies on Kite's End. One map gives the client's
//! placement, the camera's obstacles and the floors on the server.
use crate::{Vec3, varld::Hinder};

/// Modell, fotpunkt X/Z, riktning runt Y, skala.
pub const PLATS: &[(&str, f32, f32, f32, f32)] = &[
    ("orchard", 121.3, 315.7, -0.4, 1.05),
    ("orchard", 98.3, 296.6, 0.6, 1.15),
    ("orchard", 125.8, 301.7, 2.7, 1.0),
    ("orchard", 138., 292., 3.5, 1.5),
    ("orchard", 119., 281., 1.2, 1.4),
    ("orchard", 98., 317., 0.1, 0.85),
    ("orchard", 136., 317., 0.4, 1.12),
    ("orchard", 120., 326., 1.7, 1.17),
    ("orchard", 93., 302., -1., 1.1),
    ("orchard", 128., 277., 0.4, 1.3),
    ("orchard", 146., 306., 2.8, 0.92),
    ("orchard", 100., 286., 2.7, 0.82),
    ("mill", 103., 312.9, 1.25, 1.0),
    ("mill", 101., 322., 1.9, 0.86),
    ("mill", 101.3, 290., 0.65, 1.2),
    ("mill", 131., 293., -0.8, 1.18),
    ("mill", 136., 312., -1.6, 1.0),
    ("mill", 124., 274., 0.3, 1.26),
    ("market", 107.9, 314., 1.57, 1.09),
    ("market", 108.1, 319., 1.57, 1.0),
    ("market", 130., 308.95, -1.57, 0.95),
    ("sail", 122., 293., 0.54, 1.65),
    ("sail", 135., 284., 1.2, 1.2),
    ("sail", 103., 301., -0.65, 1.3),
];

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
            _ => unreachable!(),
        }
    }
    for side in [-1., 1.] {
        add(Hinder::cyl(115. + side * 2., 297., 0.43, 329.9, 333.));
        add(Hinder::cyl(115. + side * 1.52, 297., 0.31, 333., 335.6));
    }
    add(Hinder::cyl(115., 297., 0.84, 331.58, 333.75));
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
        assert!(blocked(113., 297., 331.));
        assert!(!blocked(115., 297., 331.));
        assert!(!blocked(115., 297., 11.));
        assert!(!blocked(126., 296., 331.));
    }
}
