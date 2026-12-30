//! ES-15. Pair each working object with a trace of how this shore used to work.
//! +Z faces the road. Keep paint local even when the mesh is instanced.
use crate::bygg::{B, M4, Nat};
use karna::{Vec3, vec3};
use std::f32::consts::FRAC_PI_2;

const OAK: u32 = 0x78492d;
const PINE: u32 = 0xc98d53;
const IRON: u32 = 0x38434b;
const HEMP: u32 = 0xd5ab68;
const CANVAS: u32 = 0xffe6b5;

pub(super) fn work(port: usize, old: bool) -> Nat {
    let mut b = B::ny();
    match port {
        0 => candlewick(&mut b, old),
        1 => pelican(&mut b, old),
        2 => ovenbird(&mut b, old),
        3 => quay(&mut b, old),
        _ => return Nat::default(),
    }
    b.nat
}

fn candlewick(b: &mut B, old: bool) {
    // The same salvageable bell with a fresh coat or a scoured waterline.
    let paint = if old { 0x935443 } else { 0xdb4424 };
    let stripe = if old { 0x9caea8 } else { CANVAS };
    let buoy = |b: &mut B| {
        b.f(IRON).kon(Vec3::ZERO, 0.22, 0.51, 0.33, 10);
        b.f(paint).kon(vec3(0., 0.33, 0.), 0.51, 0.55, 0.34, 10);
        b.f(stripe).kon(vec3(0., 0.67, 0.), 0.55, 0.51, 0.19, 10);
        b.f(paint).kon(vec3(0., 0.86, 0.), 0.51, 0.23, 0.36, 10);
        b.f(IRON).kon(vec3(0., 1.22, 0.), 0.13, 0.08, 0.71, 7);
        b.f(paint).kon(vec3(0., 1.48, 0.), 0.27, 0.21, 0.19, 8);
        b.f(IRON).hjul(vec3(0., 2.06, 0.), 0.23, 0.069, 0.06, 10);
    };
    if old {
        b.vid(vec3(1.12, 0.55, 0.), |b| {
            b.med(M4::rz(FRAC_PI_2), buoy);
        });
        // Ice closes over one flank and the foot of the spar.
        b.f(0x9ac4ce)
            .tapp(vec3(-0.2, -0.1, 0.), (1.18, 0.63), (0.96, 0.5), 0.29);
        for (x, z, h) in [(0.56, 0.43, 0.53), (0.84, -0.43, 0.7), (-0.65, 0.28, 0.47)] {
            b.f(0xd2e9e9)
                .tapp(vec3(x, -0.08, z), (0.49, 0.35), (0.26, 0.14), h);
        }
    } else {
        for z in [-0.39, 0.39] {
            b.f(OAK).lada(vec3(0., 0.06, z), 0.94, 0.1, 0.11);
            for s in [-1., 1.] {
                b.f(PINE).ror(
                    vec3(0.76 * s, 0.1, z),
                    vec3(0.41 * s, 0.78, z),
                    0.12,
                    0.09,
                    4,
                );
            }
        }
        b.f(OAK).lada(vec3(0., 0.09, 0.), 0.23, 0.07, 0.7);
        b.vid(vec3(0., 0.16, 0.), buoy);
        // Riveted brass plate over the split on the road-facing stave.
        b.f(0xe9a039).lada(vec3(0., 0.66, 0.52), 0.15, 0.115, 0.035);
        for x in [-0.105, 0.105] {
            b.f(IRON).lada(vec3(x, 0.66, 0.555), 0.021, 0.027, 0.014);
        }
    }
}

// The cloth is curved. Split each face along the same diagonal on both sides.
fn panel(b: &mut B, a: Vec3, c: Vec3, d: Vec3, e: Vec3) {
    b.fyr(a, c, d, e);
    b.fyr(a, e, d, c);
}

fn pelican(b: &mut B, old: bool) {
    const HEM: u32 = 0x16877c;
    if old {
        b.f(PINE).ror(
            vec3(-1.79, 0.12, -0.37),
            vec3(1.79, 0.085, -0.37),
            0.13,
            0.09,
            8,
        );
        b.f(CANVAS).ror(
            vec3(-1.29, 0.39, 0.17),
            vec3(1.29, 0.39, 0.17),
            0.36,
            0.39,
            8,
        );
        b.f(HEM).lada(vec3(0., 0.49, 0.51), 1.26, 0.09, 0.033);
        for x in [-0.82, 0.82] {
            b.f(OAK).ror(
                vec3(x - 0.045, 0.4, 0.17),
                vec3(x + 0.045, 0.4, 0.17),
                0.4,
                0.4,
                8,
            );
        }
        return;
    }
    // A long luff, a low clew and a crease bowed towards the catch.
    for (x, h) in [(-1.74, 3.12), (1.74, 0.94)] {
        b.f(PINE).kon(vec3(x, -0.08, 0.), 0.087, 0.06, h + 0.08, 7);
        b.f(HEMP).kon(vec3(x, h - 0.21, 0.), 0.092, 0.092, 0.13, 7);
    }
    b.f(OAK)
        .ror(vec3(-2., 0., -0.6), vec3(-1.74, 2.95, 0.), 0.035, 0.035, 5);
    b.f(OAK).kon(vec3(-2., -0.08, -0.6), 0.05, 0.05, 0.32, 6);
    let skin = |u: f32, v: f32| {
        let arc = 4. * u * (1. - u);
        vec3(
            -1.74 + 3.48 * u,
            0.17 + (2.81 - 2.17 * u - 0.17 * arc) * v,
            2.4 * arc * v * (1. - v),
        )
    };
    for i in 0..6 {
        let (u, w) = (i as f32 / 6., (i + 1) as f32 / 6.);
        for (a, c, color) in [
            (0., 0.3, CANVAS),
            (0.3, 0.65, CANVAS),
            (0.65, 0.88, 0xecc17e),
            (0.88, 1., HEM),
        ] {
            panel(b.f(color), skin(u, a), skin(w, a), skin(w, c), skin(u, c));
        }
        let (p, q) = (skin(u, 0.), skin(w, 0.));
        let lip = (p + q) * 0.5 + vec3(0., 0.21, 0.35);
        for t in [u, w] {
            let edge = skin(t, 0.);
            let seam = edge.lerp(skin(t, 0.3), (0.26 / (skin(t, 0.3).y - edge.y)).min(1.));
            panel(b.f(HEM), edge, (p + q) * 0.5, lip, seam);
        }
        b.f(0xffc409)
            .klot(lip + vec3(0., 0.01, -0.07), vec3(0.105, 0.09, 0.11), 0, 0.);
    }
    // A widening fan of saffron pods, widest at the seam.
    for row in 0..4 {
        for j in row..7 - row {
            let p = vec3(
                (j as f32 - 3.) * 0.33 + 0.06 * (row % 2) as f32,
                0.053,
                0.31 + row as f32 * 0.26,
            );
            let tint = if (row + j) % 3 == 0 {
                0xe79819
            } else {
                0xffd532
            };
            b.f(tint).klot(p, vec3(0.13, 0.08, 0.13), 0, 0.08);
        }
    }
}

fn wheel(b: &mut B, centre: Vec3) {
    b.f(IRON).hjul(centre, 0.31, 0.067, 0.058, 10);
    for angle in [
        0.,
        std::f32::consts::FRAC_PI_3,
        -std::f32::consts::FRAC_PI_3,
    ] {
        let spoke = M4::rz(angle).x * 0.27;
        b.f(PINE)
            .ror(centre - spoke, centre + spoke, 0.028, 0.028, 4);
    }
    b.f(OAK).ror(
        centre - Vec3::Z * 0.086,
        centre + Vec3::Z * 0.086,
        0.083,
        0.083,
        6,
    );
}

fn ovenbird(b: &mut B, old: bool) {
    // The broken cart rests on its front runners. One salvaged wheel lies flat.
    let half = if old { 1.03 } else { 1.52 };
    let frame = if old { 0x615248 } else { 0x8c412d };
    let wheelbase = if old { 0.72 } else { 1.17 };
    let rail_y = |x: f32| if old { 0.26 - 0.18 * x } else { 0.41 };
    for z in [-0.38, 0.38] {
        b.f(frame).ror(
            vec3(-half, rail_y(-half), z),
            vec3(half, rail_y(half), z),
            0.083,
            0.083,
            4,
        );
    }
    for x in [-wheelbase, wheelbase] {
        let p = vec3(x, 0.294, 0.);
        if old && x > 0. {
            b.f(IRON)
                .ror(vec3(x, 0.1, -0.5), vec3(x, 0.1, 0.42), 0.06, 0.035, 6);
            b.vid(vec3(0.35, 0.08, 0.), |b| {
                b.med(M4::rx(FRAC_PI_2), |b| wheel(b, Vec3::ZERO));
            });
        } else {
            b.f(IRON)
                .ror(p - Vec3::Z * 0.67, p + Vec3::Z * 0.67, 0.065, 0.065, 6);
            for z in [-0.56, 0.56] {
                wheel(b, p + Vec3::Z * z);
            }
        }
        let y = rail_y(x);
        b.f(frame).lada(vec3(x, y, 0.), 0.083, 0.087, 0.45);
        let height = if !old {
            2.15
        } else if x < 0. {
            1.03
        } else {
            0.36
        };
        b.f(OAK)
            .tapp(vec3(x, y, 0.), (0.07, 0.07), (0.052, 0.052), height - y);
        b.f(PINE)
            .lada(vec3(x, height - 0.12, 0.), 0.08, 0.045, 0.08);
    }
    if old {
        return;
    }
    b.f(PINE)
        .ror(vec3(-1.43, 2.01, 0.), vec3(1.43, 2.01, 0.), 0.054, 0.054, 7);
    // Drapes double over the hot rail. Longest cloth is still dark at the foot.
    for (x, w, drop, tint, wet) in [
        (-0.74, 0.29, 0.94, 0x68b4b1, 0x2d6871),
        (-0.04, 0.34, 1.31, 0xf5dfc3, 0xa17668),
        (0.7, 0.26, 0.65, 0xe06b36, 0x9b3632),
    ] {
        b.f(tint).lada(vec3(x, 2.045, 0.), w, 0.037, 0.075);
        for side in [-1., 1.] {
            let at = |u: f32, v: f32| {
                vec3(
                    x + u * w + v * 0.047,
                    2.055 - v * drop * (0.89 + 0.11 * side),
                    side * (0.074 + v * (0.19 - u.abs() * 0.13)),
                )
            };
            for u in [-1., 0.] {
                for (a, c, color) in [(0., 0.78, tint), (0.78, 0.86, IRON), (0.86, 1., wet)] {
                    panel(b.f(color), at(u, a), at(u, c), at(u + 1., c), at(u + 1., a));
                }
            }
        }
    }
}

fn quay(b: &mut B, old: bool) {
    // The same ferrule datum survives on both ends even where the wood has split.
    let timber = if old { 0x695245 } else { OAK };
    let metal = if old { 0x42796c } else { IRON };
    let hand = if old { -1. } else { 1. };
    for x in [-0.76, 0.76] {
        b.f(timber).kon(vec3(x, -0.12, -0.1), 0.26, 0.225, 1.25, 8);
        b.f(metal).kon(vec3(x, 1.04, -0.1), 0.32, 0.3, 0.16, 8);
        b.f(0xa48664).kon(vec3(x, 0.61, -0.1), 0.253, 0.25, 0.29, 8);
        b.f(metal).lada(vec3(x, 0.76, 0.15), 0.17, 0.17, 0.063);
        b.f(0xe2aa56)
            .hjul(vec3(x, 0.76, 0.233), 0.144, 0.049, 0.046, 9);
        b.f(metal)
            .ror(vec3(x, 0.76, 0.189), vec3(x, 0.76, 0.3), 0.086, 0.08, 7);
    }
    b.f(timber).lada(vec3(0., 0.43, -0.1), 1.2, 0.085, 0.105);
    // The free end of the hawser pays out towards the gangway.
    let rope = if old { 0xb49b77 } else { HEMP };
    b.f(rope)
        .kon(vec3(0.76 * hand, 0.91, -0.1), 0.283, 0.283, 0.11, 9);
    b.f(rope).ror(
        vec3(0.55 * hand, 0.96, 0.),
        vec3(0.24 * hand, 0.17, 0.36),
        0.051,
        0.051,
        6,
    );
    b.med(M4::rx(FRAC_PI_2), |b| {
        for (r, y) in [(0.32, 0.04), (0.212, 0.045), (0.282, 0.136)] {
            b.f(rope).hjul(vec3(0., 0.36, -y), r, 0.104, 0.049, 10);
        }
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn foreshore_meshes_are_grounded_and_fit_their_sites() {
        for port in 0..4 {
            for old in [false, true] {
                let fixture = landings::fixtures()
                    .iter()
                    .find(|f| f.port == port && f.old == old)
                    .unwrap();
                let solid = fixture.solid;
                let (x, z, h) = (solid.hx, solid.hz, solid.y1 - fixture.base);
                let m = work(port, old);
                assert!(!m.tom() && m.p.len() % 3 == 0);
                assert_eq!(m.p.len(), m.n.len());
                assert!(
                    m.n.iter()
                        .all(|n| n.is_finite() && n.length_squared() > 0.99)
                );
                assert!(m.p.iter().any(|p| p.y <= 0.));
                assert!(m.f.iter().flatten().all(|v| v.is_finite()));
                for p in &m.p {
                    // The loose seeds at the foot of the sail are walkable.
                    let depth = if port == 1 && !old && p.y <= 0.18 {
                        1.22
                    } else {
                        z
                    };
                    assert!(
                        p.is_finite()
                            && p.x.abs() <= x + 0.001
                            && p.z.abs() <= depth + 0.001
                            && p.y >= -0.201
                            && p.y <= h + 0.001,
                        "port {port} old {old}: {p}"
                    );
                }
            }
        }
    }
}

use crate::terrang::{Nyckel, RUTA};
use karna::varld::{Hinder, expanse::landings};

fn gangway(h: Hinder) -> Nat {
    let mut b = B::ny();
    let top = h.y1 - h.y0;
    for z in [-h.hz + 0.28, 0., h.hz - 0.28] {
        b.f(0x513627).lada(
            vec3(0., (top - 0.15) * 0.5, z),
            h.hx,
            (top - 0.15) * 0.5,
            0.17,
        );
    }
    // A group of three fresh boards marks the last repair. Keep the
    // exposed edges low so there are no invisible rails to fall through.
    let n = 64;
    let dx = h.hx * 2. / n as f32;
    for i in 0..n {
        let x = -h.hx + dx * (i as f32 + 0.5);
        let plank = match i {
            13..=15 => PINE,
            _ if i % 5 == 0 => 0x93603f,
            _ if i % 3 == 0 => 0x976e4d,
            _ => 0xb28461,
        };
        b.f(plank)
            .lada(vec3(x, top - 0.075, 0.), dx * 0.5 - 0.006, 0.075, h.hz);
        for z in [0.28 - h.hz, h.hz - 0.28] {
            b.f(IRON).lada(vec3(x, top - 0.003, z), 0.038, 0.009, 0.038);
        }
    }
    b.nat
}

// Origin ownership is half-open even in the negative quadrants. Adjacent
// tiles may be replaced independently without duplicating a deck or rack.
pub(super) fn populate(key: Nyckel, mut add: impl FnMut(Nat, Hinder, f32)) {
    let owns = |h: Hinder| {
        key == (
            false,
            (h.x / RUTA).floor() as i32,
            (h.z / RUTA).floor() as i32,
        )
    };
    for f in landings::fixtures() {
        if owns(f.solid) {
            add(work(f.port, f.old), f.solid, f.base);
        }
    }
    let deck = landings::gangway();
    if owns(deck) {
        add(gangway(deck), deck, deck.y0);
    }
}

#[test]
fn one_tile_owns_each_rig_and_the_gangway_matches_its_support() {
    use std::collections::BTreeSet;
    let deck = landings::gangway();
    let mut keys = BTreeSet::new();
    for h in landings::fixtures().iter().map(|f| f.solid).chain([deck]) {
        let x = (h.x / RUTA).floor() as i32;
        let z = (h.z / RUTA).floor() as i32;
        for i in x - 1..=x + 1 {
            for j in z - 1..=z + 1 {
                keys.insert((false, i, j));
                keys.insert((true, i, j));
            }
        }
    }
    let mut count = 0;
    for key in keys {
        populate(key, |nat, h, base| {
            assert!(!key.0);
            assert!(landings::near_tile(
                karna::vec2(key.1 as f32, key.2 as f32) * RUTA,
                RUTA
            ));
            count += 1;
            if h.hx == deck.hx {
                let mut max = Vec3::ZERO;
                for p in nat.p {
                    max = max.max(p.abs());
                }
                assert!((max - vec3(h.hx, h.y1 - base, h.hz)).abs().max_element() < 0.01);
            }
        });
    }
    assert_eq!(count, landings::fixtures().len() + 1);
}
