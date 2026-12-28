//! One lost load between Old Kettle and The Bellfoundry. Local +Z faces the road.
use crate::bygg::{B, M4};
use crate::kit::{BRONS, VAV};
use karna::{Vec3, vec3};
use std::f32::consts::{PI, TAU};

const OAK: u32 = 0x64362b;
const CUT: u32 = 0xd69558;
const GOLD: u32 = 0xf2bc59;
const TEAL: u32 = 0x246566;
const PATINA: u32 = 0x4ea795;
const ORANGE: u32 = 0xff641b;
const SOOT: u32 = 0x291e2b;

pub(super) fn build(b: &mut B, stage: usize, near: bool) {
    match stage {
        0 => cart(b, near),
        1 => mould(b, near),
        2 => {
            b.med(M4::rz(-0.175), |b| bell(b, near));
            if near {
                sprouts(b);
            }
        }
        _ => return,
    };
}

// The tall middle punch and two shorter ones survive the change of distance.
fn stamp(b: &mut B, p: Vec3, yaw: f32, near: bool) {
    b.med(M4::flytt(p).mul(&M4::ry(yaw)), |b| {
        b.f(0x11383f)
            .mask(BRONS)
            .lada(Vec3::ZERO, 0.309, 0.174, 0.060);
        for x in [-0.186_f32, 0., 0.186] {
            let at = vec3(x, 0., 0.062);
            let h = if x == 0. { 0.146 } else { 0.104 };
            let (w, v) = (Vec3::X * 0.072, Vec3::Y * h);
            b.f(ORANGE).fyr(at - w, at - v, at + w, at + v);
        }
        if near {
            for y in [-0.168, 0.168] {
                b.f(GOLD)
                    .mask(BRONS)
                    .lada(vec3(0., y, 0.056), 0.316, 0.016, 0.014);
            }
        }
    });
}

fn ribbon(b: &mut B, path: &[Vec3]) {
    let edge = Vec3::X * 0.084;
    b.f(ORANGE).mask(VAV);
    for pair in path.windows(2) {
        let (p, q) = (pair[0], pair[1]);
        b.duk(p - edge, p + edge, q + edge, q - edge);
    }
    let tip = path[path.len() - 1];
    // Two uneven tails on the torn end.
    for side in [-1., 1.] {
        let (a, c) = (
            tip + edge * side,
            tip + vec3(0.066 * side, -0.114 + side * 0.045, 0.048),
        );
        b.tri(a, tip, c);
        b.tri(c, tip, a);
    }
}

fn cart(b: &mut B, near: bool) {
    let tip = M4::flytt(Vec3::Y * 0.37)
        .mul(&M4::rz(-0.28))
        .mul(&M4::rx(0.225));
    b.med(tip, |b| {
        b.f(OAK).lada(Vec3::Y * 0.118, 0.87, 0.062, 0.556);
        b.f(SOOT)
            .ror(-Vec3::Z * 0.815, Vec3::Z * 0.815, 0.08, 0.08, 6);
        for side in [-1., 1.] {
            b.f(0x925540)
                .lada(vec3(-0.28, 0.04, side * 0.37), 1.034, 0.05, 0.055);
            b.f(CUT)
                .lada(vec3(0., 0.27, side * 0.525), 0.87, 0.081, 0.033);
            b.vid(Vec3::Z * (side * 0.675), |b| wheel(b, side, near));
            if near {
                for x in [-0.792, 0.792] {
                    b.f(OAK)
                        .lada(vec3(x, 0.325, side * 0.536), 0.05, 0.226, 0.046);
                    b.f(GOLD)
                        .mask(BRONS)
                        .lada(vec3(x, 0.496, side * 0.536), 0.056, 0.024, 0.052);
                }
            }
        }
        b.f(TEAL).lada(vec3(-0.08, 0.562, 0.), 0.609, 0.382, 0.433);
        b.f(PATINA)
            .lada(vec3(-0.08, 0.938, 0.), 0.628, 0.035, 0.452);
        if near {
            for y in [0.41, 0.646, 0.865] {
                b.f(0x11383f).lada(vec3(-0.08, y, 0.), 0.612, 0.009, 0.437);
            }
        }
        for x in [-0.495, 0.345] {
            ribbon(
                b,
                &[
                    vec3(x, 0.24, -0.476),
                    vec3(x, 0.982, -0.472),
                    vec3(x, 0.982, 0.472),
                    vec3(x, 0.362, 0.506),
                    vec3(x, 0.33, 0.616),
                ],
            );
        }
        stamp(b, vec3(-0.08, 0.726, 0.47), 0., near);
        // From the foundry the punch faces away. A split end of the orange
        // binding hangs over the far wheel, on the side the traveller sees.
        ribbon(b, &[
            vec3(0.096, 0.576, -0.594),
            vec3(0.096, 0.575, -0.754),
            vec3(-0.084, -0.074, -0.989),
        ]);
        // The missing arc lies beside the axle, exposing pale end grain.
        b.f(CUT).ror(
            vec3(0.53, 0.044, 0.79),
            vec3(0.85, 0.123, 0.654),
            0.045,
            0.068,
            5,
        );
    });
}

fn wheel(b: &mut B, side: f32, near: bool) {
    let broken = side > 0.;
    let n = if near { 12 } else { 8 };
    if broken {
        for k in 0..n * 3 / 4 {
            let angle = (k as f32 + 0.34) * TAU / n as f32 - 0.29;
            let half = 0.466 * (PI / n as f32).tan();
            b.med(M4::rz(angle), |b| {
                b.f(if k == 0 { CUT } else { OAK })
                    .lada(Vec3::X * 0.456, 0.056, half, 0.058);
            });
        }
    } else {
        b.f(OAK).hjul(Vec3::ZERO, 0.55, 0.109, 0.055, n);
    }
    for k in 0..if near { 6 } else { 4 } {
        let angle = k as f32 * TAU / if near { 6. } else { 4. };
        let reach = if broken && angle > 4.29 { 0.20 } else { 0.462 };
        b.med(M4::rz(angle), |b| {
            b.f(CUT)
                .lada(Vec3::X * (reach * 0.5), reach * 0.5, 0.028, 0.03);
        });
    }
    b.f(GOLD)
        .mask(BRONS)
        .ror(Vec3::ZERO, Vec3::Z * (side * 0.146), 0.142, 0.09, 6);
}

// The two halves are open at both seams. A stepped jacket surrounds a
// smooth, heat-blackened negative, with cut faces joining the two skins.
fn mould(b: &mut B, near: bool) {
    let n = if near { 11 } else { 6 };
    let rows = [
        (-0.16, 1.04, 0.89, SOOT),
        (0.25, 1.04, 0.79, 0x7d4730),
        (0.36, 0.904, 0.71, GOLD),
        (0.95, 0.745, 0.53, TEAL),
        (1.22, 0.736, 0.47, 0x9d5732),
        (1.32, 0.798, 0.40, GOLD),
    ];
    for side in [-1., 1.] {
        let point = |k: usize, level: usize, inside: bool| {
            let (h, outer, inner, _) = rows[level];
            let angle = PI * k as f32 / n as f32;
            let r = if inside { inner } else { outer };
            let split = 0.108 + h * if side < 0. { 0.085 } else { 0.195 };
            vec3(
                side * (split + angle.sin() * r),
                h * if side < 0. { 1.11 } else { 0.88 },
                angle.cos() * r,
            )
        };
        let mut face = |a, c, d, e, colour| {
            b.f(colour).mask(BRONS);
            if side > 0. {
                b.fyr(a, c, d, e);
            } else {
                b.fyr(e, d, c, a);
            }
        };
        for j in 1..rows.len() {
            let ring = |i, inside| (point(i, j - 1, inside), point(i, j, inside));
            for i in 0..n {
                let (a, c) = ring(i, false);
                let (d, e) = ring(i + 1, false);
                face(a, d, e, c, rows[j].3);
                let (u, v) = ring(i, true);
                let (w, x) = ring(i + 1, true);
                face(u, v, x, w, if j == 2 { 0x69362b } else { SOOT });
                if j == rows.len() - 1 {
                    face(c, e, x, v, PATINA);
                }
                if j == 1 {
                    face(u, w, d, a, SOOT);
                }
            }
            for i in [0, n] {
                let (a, c) = ring(i, false);
                let (u, v) = ring(i, true);
                if i == 0 {
                    face(a, c, v, u, 0xb87a4b);
                } else {
                    face(u, v, c, a, 0x814537);
                }
            }
        }
    }
    stamp(b, vec3(-0.636, 0.831, 0.68), -0.54, near);
    ribbon(
        b,
        &[
            vec3(0.63, 1.07, 0.245),
            vec3(0.63, 1.185, 0.31),
            vec3(0.63, 1.20, 0.78),
            vec3(0.58, 0.78, 0.75),
            vec3(0.62, 0.52, 0.86),
        ],
    );
    if near {
        for side in [-1., 1.] {
            b.f(GOLD)
                .mask(BRONS)
                .hjul(vec3(side * 1.026, 0.928, 0.), 0.184, 0.063, 0.039, 8);
        }
    }
}

// Turn almost a full circle. Each tier stops at its own fracture angle.
// Two charred bevels step down into the recessed black fissure.
fn bell(b: &mut B, near: bool) {
    let n = if near { 18 } else { 10 };
    let rows = [
        // height, radius, fracture, half width, colour of the band below
        (-0.075, 1.105, 0.18, 0.108, SOOT),
        (0.094, 1.118, 0.19, 0.095, GOLD),
        (0.215, 0.959, 0.28, 0.084, 0xb36831),
        (0.317, 0.89, 0.235, 0.066, PATINA),
        (0.596, 0.739, 0.48, 0.058, 0xc07b3e),
        (0.752, 0.692, 0.35, 0.047, 0xb56735),
        (1.087, 0.622, 0.58, 0.025, 0xc88945),
        (1.222, 0.61, 0.563, 0.012, TEAL),
        (1.29, 0.60, 0.563, 0.010, GOLD),
        (1.448, 0.272, 0.563, 0.009, 0xa4552f),
    ];
    let point = |j: usize, k: usize, depth: f32| {
        let (h, radius, split, gap, _) = rows[j];
        let width = gap * (1. - depth * 6.);
        let angle = split + width + (TAU - 2. * width) * (k as f32 / n as f32);
        let r = radius - depth;
        vec3(angle.sin() * r, h, angle.cos() * r)
    };
    for j in 1..rows.len() {
        let band = |k| (point(j - 1, k, 0.), point(j, k, 0.));
        b.f(rows[j].4).mask(BRONS);
        for i in 0..n {
            let (a, c) = band(i);
            let (d, e) = band(i + 1);
            b.fyr(a, d, e, c);
        }
        let (a, c) = band(0);
        let (d, e) = band(n);
        let (u, v) = (point(j - 1, 0, 0.092), point(j, 0, 0.092));
        let (w, x) = (point(j - 1, n, 0.092), point(j, n, 0.092));
        b.f(if j < 8 { 0x512931 } else { 0x915332 }).fyr(a, c, v, u);
        b.f(SOOT).fyr(d, w, x, e);
        b.f(0x140e1b).fyr(w, u, v, x);
    }
    // A forged suspension eye and the square socket for the lost yoke.
    b.f(TEAL)
        .mask(BRONS)
        .kon(Vec3::Y * 1.408, 0.305, 0.247, 0.125, n);
    b.f(GOLD)
        .mask(BRONS)
        .hjul(Vec3::Y * 1.672, 0.263, 0.093, 0.066, n);
    stamp(b, vec3(-0.248, 0.913, 0.602), -0.39, near);
}

fn sprouts(b: &mut B) {
    for (x, z, h) in [
        (-0.93, 0.761, 0.447),
        (-0.748, 0.989, 0.308),
        (0.835, 0.786, 0.246),
    ] {
        let base = vec3(x, -0.07, z);
        let head = vec3(x - 0.06, h, z + 0.058);
        b.f(TEAL).ror(base, head, 0.018, 0.012, 4);
        for side in [-1., 1.] {
            let p = base.lerp(head, 0.42);
            let q = p + vec3(side * 0.16, 0.157, -0.04);
            let mid = p.lerp(q, 0.56);
            let edge = vec3(0., 0.048, 0.024);
            b.f(PATINA).duk(p, mid + edge, q, mid - edge);
        }
        b.f(0xffedb5).klot(head, vec3(0.081, 0.057, 0.078), 0, 0.04);
        b.f(GOLD).kon(head, 0.048, 0.033, 0.072, 5);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::rgb;

    #[test]
    fn both_distances_fit_the_roadside_and_keep_the_same_stamp() {
        for stage in 0..3 {
            for near in [false, true] {
                let mut b = B::ny();
                b.ton = 0.;
                build(&mut b, stage, near);
                let m = &b.nat;
                let tris = m.p.len() / 3;
                assert!(
                    tris <= if near { 850 } else { 480 },
                    "{stage} produced {tris} faces"
                );
                let punches =
                    m.f.iter()
                        .zip(&m.uv)
                        .filter(|(c, uv)| c[..3] == rgb(ORANGE) && uv[1] != VAV)
                        .count();
                assert_eq!(punches, 3 * 2 * 3);
                if stage == 0 {
                    assert!(m.p.iter().zip(&m.f).zip(&m.uv).any(|((p, c), uv)| {
                        p.z < -0.92 && c[..3] == rgb(ORANGE) && uv[1] == VAV
                    }), "missing reverse approach binding");
                }
                assert!(m.p.iter().any(|p| p.y < 0.));
                assert!(m.p.iter().any(|p| p.y > [1.32, 1.40, 1.83][stage]));
                for p in &m.p {
                    assert!(
                        p.is_finite() && (-0.3..=2.).contains(&p.y) && p.x.hypot(p.z) <= 1.55,
                        "stage {stage} at {p}"
                    );
                }
                for (face, normal) in m.p.chunks_exact(3).zip(m.n.iter().step_by(3)) {
                    let area = (face[2] - face[0]).cross(face[1] - face[0]);
                    assert!(
                        normal.is_normalized() && area.dot(*normal) > 1e-7,
                        "stage {stage} has a collapsed or reversed face {face:?}"
                    );
                }
            }
        }
    }
}
