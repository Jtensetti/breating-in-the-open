//! A bell balances a coloured sail on the long arm of a road scale.
//! The cloth twists out over the bench so it also reads along the road.
use crate::bygg::B;
use crate::kit::BRONS;
use karna::{Vec3, vec3};
use std::f32::consts::TAU;

const CANVAS: f32 = 6.;
const OAK: u32 = 0x633425;
const BRASS: u32 = 0xf3b754;
const FLAX: u32 = 0xffe6af;
const DYES: [u32; 4] = [0xc34726, 0x129b98, 0x80cafa, 0xbd4e98];
const SHADOWS: [u32; 4] = [0x852d22, 0x12636c, 0x31588c, 0x743663];

fn cord(b: &mut B, from: Vec3, to: Vec3, radius: f32) {
    let d = (to - from).cross(Vec3::Z).normalize() * radius;
    b.f(0xe4be80).duk(from - d, from + d, to + d, to - d);
}

fn spar(x: f32) -> Vec3 {
    vec3(x, 4.2 + 0.14 * x, -0.52 + 0.18 * x)
}

pub(super) fn build(b: &mut B, cargo: usize, detail: bool) {
    let region = cargo / 4;
    let post = |y| vec3(0., y, -0.52);
    b.f(OAK).tapp(post(-0.48), (0.09, 0.09), (0.055, 0.055), 5.11);
    b.f(BRASS).mask(BRONS).kon(post(4.63), 0.115, 0.023, 0.22, 4);
    b.f(0x814730).ror(spar(-1.32), spar(1.05), 0.058, 0.069, 4);
    for x in [-1.24, 0.96] {
        cord(b, post(4.61), spar(x), 0.019);
    }

    // One through four bindings record the load's place in the local run.
    // A cart leaves with one. The finished bell carries all four.
    if detail {
        b.f(0x462638).lada(post(4.2), 0.088, 0.144, 0.088);
        for i in 0..=cargo % 4 {
            b.f(BRASS).mask(BRONS).lada(post(2.46 + i as f32 * 0.106), 0.088, 0.027, 0.088);
        }
        b.f(BRASS).mask(BRONS).ror(post(4.2), post(4.2) + Vec3::Z * 0.127, 0.095, 0.057, 6);
    }

    // A square reef, a swallowtail, a spear point and a long diagonal cut.
    // The hem is pulled around the post by the lower tie.
    let hem = [
        [0., 0.06, 0.08, 0.06, 0.],
        [0., 0.28, 0.51, 0.28, 0.],
        [0.46, 0.23, 0., 0.23, 0.46],
        [0., 0.15, 0.3, 0.45, 0.6],
    ][region];
    let corner = |i: usize, v: f32| {
        let u = i as f32 * 0.25;
        let head = spar(-1.24 + 1.1 * u);
        let foot = vec3(-0.97 + 0.84 * u, 2.52 + hem[i], 0.36 - 0.79 * u);
        let billow = 4. * v * (1. - v);
        head.lerp(foot, v) + vec3(-0.15, 0., 0.44 + 0.09 * (i % 2) as f32) * billow
    };
    let rows: &[f32] = if detail { &[0., 0.16, 0.59, 0.73, 1.] } else { &[0., 0.59, 0.73, 1.] };
    for row in rows.windows(2) {
        for i in 0..4 {
            let colour = if row[0] == 0.59 {
                FLAX
            } else if i == 3 || row[1] == 0.16 {
                SHADOWS[region]
            } else {
                DYES[region]
            };
            b.f(colour).mask(CANVAS).duk(
                corner(i, row[0]), corner(i, row[1]),
                corner(i + 1, row[1]), corner(i + 1, row[0]),
            );
        }
    }
    cord(b, corner(4, 1.), post(2.46), 0.022);

    let hook = spar(0.76);
    cord(b, hook, hook - Vec3::Y * 0.47, 0.035);
    bell(b, hook - Vec3::Y * 0.46, detail);
}

// Turn an open shell from the lip up to the crown. The return underneath
// keeps a dark mouth visible when looking up from the workbench.
fn bell(b: &mut B, top: Vec3, detail: bool) {
    let n = if detail { 8 } else { 5 };
    let ring = |i: usize, r: f32, y: f32| {
        let (x, z) = (TAU * (i % n) as f32 / n as f32).sin_cos();
        top + vec3(x * r, y, z * r)
    };
    let mut band = |r0, y0, r1, y1, colour| {
        b.f(colour).mask(BRONS);
        for i in 0..n {
            b.fyr(ring(i, r0, y0), ring(i + 1, r0, y0), ring(i + 1, r1, y1), ring(i, r1, y1));
        }
    };
    band(0., -0.43, 0.37, -0.62, 0x552c25);
    band(0.37, -0.62, 0.265, -0.49, BRASS);
    band(0.265, -0.49, 0.19, -0.12, 0xc87b35);
    band(0.19, -0.12, 0., 0., BRASS);
    b.f(0x562b24).mask(BRONS).kon(top - Vec3::Y * 0.77, 0.066, 0.023, 0.36, 4);
    if detail {
        b.f(0x49887d).mask(BRONS).kon(top - Vec3::Y * 0.24, 0.227, 0.211, 0.072, 8);
        b.f(BRASS).mask(BRONS).kon(top - Vec3::Y * 0.8, 0.055, 0.103, 0.092, 6);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::rgb;

    #[test]
    fn both_distances_keep_the_route_colour_and_leave_the_bench_clear() {
        for cargo in 0..16 {
            for detail in [false, true] {
                let mut b = B::ny();
                b.ton = 0.;
                build(&mut b, cargo, detail);
                let m = &b.nat;
                let triangles = m.p.len() / 3;
                assert!(triangles <= if detail { 330 } else { 160 }, "{cargo}: {triangles}");
                assert!(m.n.iter().all(|n| n.is_normalized()));
                assert!(m.p.iter().any(|p| p.y > 4.84));
                assert!(m.p.iter().all(|p| {
                    (-1.36..=1.15).contains(&p.x)
                        && (-0.85..=0.42).contains(&p.z)
                        && (-0.49..=4.851).contains(&p.y)
                        && (p.y >= 2.45 || p.x.hypot(p.z + 0.52) <= 0.13)
                }));
                let dye = rgb(DYES[cargo / 4]);
                assert!(m.f.iter().any(|f| f[..3] == dye));
                assert!(m.p.iter().zip(&m.uv).any(|(p, uv)| p.x > 1. && uv[1] == BRONS));
            }
        }
    }
}
