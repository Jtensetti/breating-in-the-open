//! Beacons, houses and workshops in The High Drift.
//! Walls and roofs follow the bounds in Obj::hinder. A solid wall
//! never has a doorway that looks passable.
use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use karna::{Vec3, varld::Objekt, vec3};
use std::f32::consts::{FRAC_PI_2, FRAC_PI_4, FRAC_PI_8, TAU};

const KALK: u32 = 0xf4ddae;
const EK: u32 = 0x663827;
const GLAS: u32 = 0xffc763;
const GULD: u32 = 0xe6a944;

pub(super) fn bygg(b: &mut B, sort: Objekt, nara: bool) {
    if sort == Objekt::Torn {
        fyr(b, nara);
        return;
    }
    let stall = sort == Objekt::Stall;
    let smedja = sort == Objekt::Smedja;
    // Octagonal hulls with limestone foundations embedded in the hillside.
    b.f(0xa88065).kon(Vec3::Y * -1.65, 2.65, 2.57, 2., 8);
    b.f(if stall { 0x956042 } else { KALK })
        .kon(Vec3::Y * 0.34, 2.56, 2.48, 2., 8);
    b.f(EK).kon(Vec3::Y * 2.2, 2.62, 2.68, 0.19, 8);
    tak(b, sort, nara);
    b.med(M4::ry(FRAC_PI_8), |b| {
        if smedja {
            b.f(0x5a4a48)
                .tapp(vec3(0., 0.22, 2.22), (0.96, 0.35), (0.71, 0.34), 1.9);
            b.f(0x2d252f).lada(vec3(0., 1.16, 2.58), 0.56, 0.54, 0.04);
            b.f(0xff7926)
                .mask(GLOD)
                .lada(vec3(0., 1., 2.63), 0.47, 0.31, 0.05);
            b.f(0x483a42).lada(vec3(0., 0.62, 2.64), 0.69, 0.13, 0.24);
            for s in [-1., 1.] {
                b.f(0x60545d)
                    .kon(vec3(0.94 * s, 1.34, 1.91), 0.32, 0.21, 2.13, 8);
                b.f(GULD)
                    .mask(BRONS)
                    .kon(vec3(0.94 * s, 3.38, 1.91), 0.28, 0.33, 0.16, 8);
            }
        } else {
            // Double doors with brass fittings or a slatted feeding hatch.
            b.f(EK).lada(vec3(0., 1.14, 2.35), 0.7, 1., 0.12);
            for s in [-1., 1.] {
                b.f(if stall { 0x422c2a } else { 0x9b4833 }).lada(
                    vec3(s * 0.31, 1.13, 2.49),
                    0.29,
                    0.87,
                    0.045,
                );
            }
            if stall {
                b.f(0xc8783e).lada(vec3(0., 0.74, 2.48), 0.87, 0.38, 0.15);
                for k in -2..=2 {
                    b.f(0xe4b55b).klot(
                        vec3(k as f32 * 0.29, 1.12, 2.54),
                        vec3(0.25, 0.16, 0.22),
                        0,
                        0.16,
                    );
                }
            } else {
                b.f(GULD)
                    .mask(BRONS)
                    .hjul(vec3(0., 1.2, 2.57), 0.18, 0.05, 0.04, 10);
            }
        }
        if !nara {
            return;
        }
        for k in 0..8 {
            b.med(M4::ry(k as f32 * FRAC_PI_4), |b| {
                // Brace under the eaves.
                b.f(EK).ror(
                    vec3(0.94, 0.18, 2.38),
                    vec3(0.9, 2.35, 2.33),
                    0.098,
                    0.076,
                    5,
                );
                b.ror(
                    vec3(0.93, 1.68, 2.36),
                    vec3(1.09, 2.29, 2.81),
                    0.074,
                    0.052,
                    5,
                );
                b.f(GULD)
                    .mask(BRONS)
                    .kon(vec3(0.94, 0.46, 2.38), 0.114, 0.114, 0.11, 5);
                if k == 0 {
                    return;
                }
                let lucka = stall || smedja && k % 2 == 0;
                b.f(0x673424).lada(vec3(0., 1.38, 2.34), 0.48, 0.54, 0.09);
                if lucka {
                    b.f(0x423139);
                } else {
                    b.f(GLAS).mask(GLOD);
                }
                b.lada(vec3(0., 1.4, 2.44), 0.36, 0.42, 0.025);
                b.f(EK).lada(vec3(0., 1.4, 2.48), 0.035, 0.43, 0.03);
                b.lada(vec3(0., 1.47, 2.48), 0.42, 0.035, 0.03);
                b.f(0xd0a16c).lada(vec3(0., 0.84, 2.43), 0.56, 0.065, 0.16);
            });
        }
    });
}

/// Four upswept corners with hammered metal seams. Each building
/// has its own canvas color so pilots can recognize it from above.
fn tak(b: &mut B, sort: Objekt, nara: bool) {
    let palett = match sort {
        Objekt::Smedja => [0x254655, 0x346766, 0x519385],
        Objekt::Stall => [0xbc632d, 0xdc8933, 0xe6ad46],
        _ => [0x982e2b, 0xc54631, 0xe76144],
    };
    let n = if nara { 24 } else { 12 };
    let p = |j: usize, k: usize| {
        let a = (j % n) as f32 * TAU / n as f32;
        let v = (a * 2.).cos().powi(4);
        let (r, y) = match k {
            0 => (2.85 + 0.46 * v, 2.24 + 0.43 * v),
            1 => (1.95 + 0.1 * v, 2.56 + 0.1 * v),
            2 => (1.16, 2.99),
            _ => (0.48, 3.32),
        };
        vec3(r * a.sin(), y, r * a.cos())
    };
    for j in 0..n {
        for k in 0..3 {
            b.f(palett[(j + k) % 3])
                .duk(p(j, k), p(j + 1, k), p(j + 1, k + 1), p(j, k + 1));
            if nara && j % 3 == 0 {
                b.f(GULD)
                    .mask(BRONS)
                    .ror(p(j, k), p(j, k + 1), 0.048, 0.037, 4);
            }
        }
        if nara {
            b.f(EK).ror(p(j, 0), p(j + 1, 0), 0.057, 0.057, 4);
        }
    }
    b.f(GULD)
        .mask(BRONS)
        .kon(Vec3::Y * 3.23, 0.62, 0.54, 0.17, 8);
}

/// Two limestone spires support a lens in a tilted brass ring.
/// The silhouette echoes the open bell arch at Kite's End.
fn fyr(b: &mut B, nara: bool) {
    b.f(0x826354).kon(-Vec3::Y * 1.6, 2.32, 2.19, 2., 10);
    b.f(KALK).kon(Vec3::Y * 0.4, 2.17, 1.58, 4.7, 10);
    b.f(0xbf4730).kon(Vec3::Y * 4.86, 1.7, 2.14, 0.55, 10);
    b.f(GULD)
        .mask(BRONS)
        .kon(Vec3::Y * 5.41, 2.18, 2.18, 0.13, 10);
    let nav = Vec3::Y * 7.14;
    b.f(0xffce65).mask(GLOD).klot(nav, Vec3::splat(0.67), 1, 0.);
    b.f(GULD).mask(BRONS).hjul(nav, 1.34, 0.13, 0.11, 18);
    b.med(
        M4::flytt(nav).mul(&M4::ry(FRAC_PI_2)).mul(&M4::rx(0.42)),
        |b| {
            b.hjul(Vec3::ZERO, 1.14, 0.09, 0.075, 14);
        },
    );
    for s in [-1., 1.] {
        let topp = vec3(s * 0.29, 9., 0.);
        let mid = vec3(s * 1.93, 6.91, 0.);
        b.f(KALK)
            .ror(vec3(s * 1.43, 5.3, 0.), mid, 0.46, 0.27, 7)
            .ror(mid, topp, 0.28, 0.045, 7);
        b.f(GULD).mask(BRONS).klot(mid, Vec3::splat(0.32), 0, 0.);
        b.ror(mid, nav, 0.092, 0.092, 6);
    }
    if !nara {
        return;
    }
    for j in 0..5 {
        b.med(M4::ry(j as f32 * TAU / 5.), |b| {
            b.f(0xd0a376)
                .ror(vec3(0., 0.21, 2.11), vec3(0., 4.89, 1.61), 0.22, 0.11, 5);
            b.med(M4::ry(TAU / 20.), |b| {
                b.f(EK).lada(vec3(0., 3.45, 1.76), 0.29, 0.65, 0.1);
                b.f(GLAS)
                    .mask(GLOD)
                    .lada(vec3(0., 3.45, 1.89), 0.17, 0.51, 0.035);
            });
        });
    }
}
