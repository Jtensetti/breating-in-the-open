//! Three building traditions on the lower coast. Share a mesh for each
//! combination of building, style and detail level. Dye each instance locally.
use crate::bygg::{B, GLOD, M4, TYG};
use crate::kit::BRONS;
use karna::varld::{HEM_R, Obj, Objekt, bygd};
use karna::{Vec2, Vec3, vec2, vec3};
use std::f32::consts::{FRAC_PI_2, FRAC_PI_4, FRAC_PI_8, TAU};

const EK: u32 = 0x533432;
const GLAS: u32 = 0xffc66b;
const MALM: u32 = 0xd89044;
const SKEPP: u8 = 4;
const DUK: u8 = 6;
const UGN: u8 = 8;

/// Levels 0–1 cover the homeland, 2–3 the islands, then two per coastal style.
pub(crate) fn stil(o: &Obj) -> u8 {
    if !matches!(
        o.sort,
        Objekt::Hydda | Objekt::Stall | Objekt::Torn | Objekt::Smedja
    ) {
        return 0;
    }
    let p = vec2(o.pos.x, o.pos.z);
    if p.length_squared() < HEM_R * HEM_R {
        return 0;
    }
    match bygd(p) {
        0 | 2 | 9 | 10 => SKEPP,
        1 | 3 | 7 | 8 => DUK,
        _ => UGN,
    }
}

pub(crate) fn garn(p: Vec2) -> u32 {
    [
        0x388295, 0x96405c, 0x567496, 0xc64b34, 0x754a64, 0x34829e, 0x9d482b, 0xd18c3a, 0x8c4a32,
        0x5d8852, 0x328c84, 0x53608c,
    ][bygd(p)]
}

pub(super) fn bygg(b: &mut B, sort: Objekt, detalj: u32) {
    let stil = (detalj as u8) & !1;
    let nara = detalj & 1 != 0;
    if sort == Objekt::Torn {
        fyr(b, stil, nara);
        return;
    }
    let sten = match stil {
        SKEPP => 0x726160,
        DUK => 0xaf7759,
        _ => 0x554650,
    };
    let vagg = match sort {
        Objekt::Stall => 0x986243,
        Objekt::Smedja => 0xa18474,
        _ => match stil {
            SKEPP => 0xd5b282,
            DUK => 0xf2d098,
            _ => 0xd7b8ad,
        },
    };
    // Eight walls enclose the solid body. The front shutter faces
    // the workplace along the local positive X axis.
    b.med(M4::ry(FRAC_PI_8), |b| {
        b.f(sten).kon(-Vec3::Y * 1.6, 2.65, 2.59, 2.05, 8);
        b.f(vagg).kon(Vec3::Y * 0.43, 2.54, 2.54, 1.98, 8);
        b.f(EK).kon(Vec3::Y * 2.21, 2.68, 2.7, 0.2, 8);
    });
    for i in 0..8 {
        b.med(M4::ry(FRAC_PI_2 + i as f32 * FRAC_PI_4), |b| {
            if i == 0 {
                lucka(b, sort, nara);
            } else if i % 2 == 0 {
                b.f(EK).lada(vec3(0., 1.42, 2.36), 0.64, 0.51, 0.06);
                b.f(GLAS)
                    .mask(GLOD)
                    .lada(vec3(0., 1.42, 2.42), 0.49, 0.40, 0.025);
                if nara {
                    b.f(EK).lada(vec3(0., 1.42, 2.47), 0.045, 0.41, 0.045);
                    b.f(MALM)
                        .mask(BRONS)
                        .lada(vec3(0., 0.92, 2.46), 0.70, 0.075, 0.12);
                }
            }
            if nara {
                b.f(EK).lada(vec3(0.96, 1.35, 2.33), 0.08, 0.95, 0.09);
                if i % 2 == 1 {
                    b.f(0x87523b).ror(
                        vec3(-0.88, 0.48, 2.38),
                        vec3(0.88, 2.2, 2.38),
                        0.08,
                        0.08,
                        4,
                    );
                }
            }
        });
    }
    tak(b, stil, nara);
    if sort == Objekt::Smedja {
        // The smithy stacks rise above the keel at the back.
        for s in [-1., 1.] {
            let p = vec3(-1.6, 2.35, s * 0.69);
            b.f(sten).kon(p, 0.39, 0.24, 2.17, 7);
            b.f(MALM)
                .mask(BRONS)
                .kon(p + Vec3::Y * 2.01, 0.32, 0.34, 0.24, 7);
            b.f(0x2d2330).kon(p + Vec3::Y * 2.22, 0.23, 0.23, 0.05, 7);
        }
    }
}

fn lucka(b: &mut B, sort: Objekt, nara: bool) {
    let verkstad = sort == Objekt::Smedja;
    b.f(EK).lada(vec3(0., 1.02, 2.36), 0.87, 1.02, 0.11);
    b.f(if verkstad { 0x30222b } else { 0x965837 })
        .lada(vec3(0., 0.98, 2.48), 0.70, 0.95, 0.04);
    if verkstad {
        b.f(0xff672b)
            .mask(GLOD)
            .tapp(vec3(0., 0.79, 2.52), (0.54, 0.05), (0.33, 0.05), 0.71);
        b.f(0x44333b).lada(vec3(0., 0.67, 2.56), 0.76, 0.12, 0.21);
    } else if nara {
        let n = if sort == Objekt::Stall { 5 } else { 1 };
        for i in 0..n {
            b.f(EK).lada(
                vec3((i as f32 - 0.5 * (n - 1) as f32) * 0.27, 0.98, 2.54),
                0.035,
                0.95,
                0.04,
            );
        }
        for y in [0.35, 1.6] {
            b.f(MALM)
                .mask(BRONS)
                .lada(vec3(0., y, 2.56), 0.71, 0.05, 0.04);
        }
    }
    b.f(0xfde5c6)
        .mask(TYG)
        .tapp(vec3(0., 1.98, 2.59), (1., 0.40), (0.80, 0.14), 0.29);
}

// Boathouses carry upturned keels. Market canopies hang from twelve
// fastenings. The kiln houses have layered, glazed lids.
fn tak(b: &mut B, stil: u8, nara: bool) {
    let n = if nara { 24 } else { 12 };
    let profil = |i: usize, k: usize| {
        let (x, z) = (TAU * (i % n) as f32 / n as f32).sin_cos();
        let punkt = |r: f32, h: f32| vec3(x * r, h, z * r);
        match stil {
            SKEPP => {
                let v = 0.21 * z * z;
                let (rx, rz, y) = [
                    (2.9, 3., 2.34),
                    (2.32, 2.84, 2.72),
                    (1.54, 2.66, 3.01),
                    (0.12, 2.47, 3.25),
                ][k];
                vec3(x * rx, y + v, z * rz)
            }
            DUK => {
                let hang = if (i * 12 / n) % 2 == 0 { 0. } else { 0.25 };
                let (r, h) = [
                    (3.02, 2.65 - hang),
                    (2.30, 2.62 - hang * 0.4),
                    (1.45, 2.88),
                    (0.51, 3.36),
                ][k];
                punkt(r, h)
            }
            _ => {
                let (r, h) = [(2.89, 2.34), (2.74, 2.71), (1.92, 2.83), (1.73, 3.34)][k];
                punkt(r, h)
            }
        }
    };
    for i in 0..n {
        for k in 0..3 {
            let (f, mask) = match (stil, k) {
                (SKEPP, 0) => (0x805242, 0.),
                (DUK, _) if (i * 12 / n) % 2 == 0 => (0xf6dba3, 0.),
                (UGN, 1) => (MALM, BRONS),
                _ => (0xefe9d4, TYG),
            };
            b.f(f).mask(mask).fyr(
                profil(i, k),
                profil(i + 1, k),
                profil(i + 1, k + 1),
                profil(i, k + 1),
            );
        }
        let a = profil(i, 0);
        let c = profil(i + 1, 0);
        b.f(EK).fyr(a - Vec3::Y * 0.13, c - Vec3::Y * 0.13, c, a);
        b.f(EK)
            .tri(Vec3::Y * 2.36, c - Vec3::Y * 0.13, a - Vec3::Y * 0.13);
        b.f(MALM)
            .mask(BRONS)
            .tri(Vec3::Y * 3.4, profil(i, 3), profil(i + 1, 3));
        if nara && i % 4 == 0 {
            for k in 0..3 {
                b.f(MALM)
                    .mask(BRONS)
                    .ror(profil(i, k), profil(i, k + 1), 0.05, 0.045, 4);
            }
        }
    }
    if stil == SKEPP {
        b.f(MALM)
            .mask(BRONS)
            .ror(vec3(0., 3.4, -2.61), vec3(0., 3.4, 2.61), 0.11, 0.11, 6);
    }
}

fn fyr(b: &mut B, stil: u8, nara: bool) {
    let (sten, glas) = match stil {
        SKEPP => (0x736671, 0x84ebdd),
        DUK => (0xd09665, 0xffc050),
        _ => (0x554552, 0xff8549),
    };
    b.f(sten).kon(-Vec3::Y * 1.6, 2.24, 1.90, 7.88, 10);
    b.f(EK).kon(Vec3::Y * 6.02, 1.96, 2.45, 0.52, 10);
    b.f(glas)
        .mask(GLOD)
        .kon(Vec3::Y * 6.49, 1.34, 1.22, 1.65, 10);
    b.f(0xe4cfb4)
        .mask(TYG)
        .kon(Vec3::Y * 8.08, 2.38, 1.78, 0.82, 10);
    b.f(MALM)
        .mask(BRONS)
        .kon(Vec3::Y * 8.86, 1.79, 1.79, 0.14, 10);
    for j in 0..5 {
        b.med(M4::ry(TAU * j as f32 / 5.), |b| {
            b.f(EK).lada(vec3(0., 7.31, 1.56), 0.11, 0.84, 0.11);
            if nara {
                b.f(sten)
                    .tapp(vec3(0., -0.73, 2.), (0.28, 0.42), (0.16, 0.05), 6.95);
                b.f(glas)
                    .mask(GLOD)
                    .lada(vec3(0., 4.18, 2.19), 0.065, 0.56, 0.08);
                b.f(MALM)
                    .mask(BRONS)
                    .lada(vec3(0., 2.2, 2.34), 0.34, 0.14, 0.1);
            }
        });
    }
}

#[cfg(test)]
mod yttre_prov {
    use super::*;
    #[test]
    fn hamnhus_har_fasta_vaggar_och_tva_detaljnivaer() {
        for sort in [Objekt::Torn, Objekt::Smedja, Objekt::Hydda, Objekt::Stall] {
            for stil in [SKEPP, DUK, UGN] {
                let mut antal = [0; 2];
                for (lod, n) in antal.iter_mut().enumerate() {
                    let nat = crate::modeller::objekt(sort, stil as u32 + lod as u32);
                    *n = nat.p.len() / 3;
                    assert!(
                        nat.p
                            .iter()
                            .all(|p| p.is_finite() && p.y <= 9.01 && p.x.hypot(p.z) < 3.2)
                    );
                    assert!(nat.n.iter().all(|n| n.is_normalized()));
                    for m in [TYG, BRONS, GLOD] {
                        assert!(nat.uv.iter().any(|u| u[1] == m));
                    }
                }
                assert!(
                    antal[0] < antal[1] && antal[1] < 1600,
                    "{sort:?} {stil} {antal:?}"
                );
            }
        }
    }
}
