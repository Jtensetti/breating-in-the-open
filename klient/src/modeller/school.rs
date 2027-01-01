//! Two ends of the same handrail. The strip of brass where the third pair of
//! pins should be and the split hoof-shaped caps survive the flood.
use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use karna::varld::school::{EYE, POST_HALF, POSTS, RAIL_HALF, REAR, ROOF, Remnant, SEAT};
use karna::{Vec3, vec3};

pub const FIRST: u8 = 40;
pub const LAST: u8 = FIRST + 5;
pub fn style(part: Remnant) -> u8 {
    FIRST
        + 2 * match part {
            Remnant::Rail => 0,
            Remnant::Register => 1,
            Remnant::Hall => 2,
        }
}
const BRASS: u32 = 0xd49b51;
const GREEN: u32 = 0x346965;
const CLAY: u32 = 0xa44932;
const LIMESTONE: u32 = 0xf3d39a;
const OAK: u32 = 0x583338;

fn rail(b: &mut B, near: bool, wet: bool) {
    let edge = if wet { GREEN } else { CLAY };
    b.f(OAK).lada(Vec3::Y * 0.49, RAIL_HALF, 0.065, 0.076);
    b.f(edge).lada(Vec3::Y * 0.93, RAIL_HALF, 0.102, 0.12);
    b.f(BRASS)
        .mask(BRONS)
        .lada(Vec3::Y * 1.05, RAIL_HALF, 0.023, 0.107);
    for x in [-1.6, 0., 1.6] {
        b.f(if wet { 0x637b76 } else { LIMESTONE }).tapp(
            vec3(x, -0.41, 0.),
            (0.17, 0.17),
            (0.082, 0.082),
            1.42,
        );
        b.f(BRASS)
            .mask(BRONS)
            .lada(vec3(x, 1.055, 0.), 0.138, 0.063, 0.144);
        if near {
            b.f(GREEN).lada(vec3(x, 0.67, 0.), 0.122, 0.047, 0.125);
        }
    }
    if !near {
        return;
    }
    for face in [-1., 1.] {
        for (i, x) in [-1.12, -0.5, 0.5, 1.12].into_iter().enumerate() {
            for dx in [-0.074, 0.074] {
                let missing = i == 2 && dx > 0.;
                b.f(if missing { 0x241d24 } else { BRASS }).ror(
                    vec3(x + dx, 0.93, 0.117 * face),
                    vec3(x + dx, 0.93, 0.141 * face),
                    0.042,
                    0.031,
                    6,
                );
            }
        }
        // Two pairs of tally strokes cut into the underside of the cap.
        for x in [-0.98, -0.87, 0.87, 0.98] {
            b.f(LIMESTONE)
                .lada(vec3(x, 0.846, 0.121 * face), 0.015, 0.043, 0.009);
        }
    }
}

fn register(b: &mut B, near: bool) {
    for s in [-1., 1.] {
        b.f(GREEN)
            .tapp(vec3(0.84 * s, -0.35, 0.), (0.17, 0.41), (0.1, 0.36), 1.21);
    }
    b.f(OAK).lada(Vec3::Y * 0.86, 1.04, 0.073, 0.52);
    b.f(CLAY).lada(Vec3::Y * 0.95, 0.42, 0.026, 0.29);
    for s in [-1., 1.] {
        b.f(LIMESTONE)
            .lada(vec3(s * 0.19, 1., 0.), 0.182, 0.024, 0.27);
        if near {
            for i in 0..7 {
                let z = i as f32 * 0.06 - 0.18;
                b.f(OAK).lada(vec3(0.19 * s, 1.026, z), 0.13, 0.003, 0.009);
            }
        }
    }
    for i in 0..3 {
        let x = -0.9 + i as f32 * 0.145;
        b.f(if i == 1 { BRASS } else { GREEN }).ror(
            vec3(x, 1., -0.32),
            vec3(x, 1., 0.31),
            0.066,
            0.066,
            8,
        );
    }
    b.f(BRASS)
        .mask(BRONS)
        .kon(vec3(0.74, 0.93, -0.18), 0.17, 0.12, 0.07, 8);
    b.f(LAMP_GLASS)
        .mask(GLOD)
        .kon(vec3(0.74, 1., -0.18), 0.09, 0.075, 0.12, 8);
}

const LAMP_GLASS: u32 = 0xffc36a;
fn classroom(b: &mut B, near: bool) {
    b.vid(Vec3::Z * REAR, |b| rail(b, near, true));
    for c in POSTS {
        b.f(0x637b76).lada(c, POST_HALF.x, POST_HALF.y, POST_HALF.z);
        for y in [0.46, 3.21] {
            b.f(GREEN).lada(vec3(c.x, y, c.z), 0.205, 0.1, 0.205);
        }
        if near {
            b.f(BRASS)
                .mask(BRONS)
                .lada(vec3(c.x, 3.265, c.z), 0.21, 0.015, 0.21);
            let start = vec3(c.x, 2.52, c.z);
            b.f(OAK).ror(
                start,
                start + vec3(-c.x.signum() * 0.88, 0.92, 0.),
                0.11,
                0.092,
                5,
            );
        }
    }
    for (c, h) in ROOF {
        b.f(0x435659).lada(c, h.x, h.y, h.z);
        if near {
            // Alternating tiles stop at the torn edge. Keep the sky opening intact.
            let n = (h.x * 3.8).ceil() as usize;
            let w = h.x / n as f32;
            for j in 0..n {
                let x = c.x - h.x + w * (j as f32 * 2. + 1.);
                b.f([0x39706e, 0x437978, 0x3d7478][j % 3]).lada(
                    vec3(x, 3.68, c.z),
                    w * 0.97,
                    0.035,
                    h.z,
                );
            }
        }
    }
    for s in [-1., 1.] {
        b.f(OAK).lada(vec3(0., 3.30, s * 2.66), 3.58, 0.12, 0.11);
        b.f(BRASS)
            .mask(BRONS)
            .lada(vec3(0., 3.54, s * 3.135), 3.62, 0.09, 0.085);
        b.f(CLAY).ror(
            vec3(EYE.x - 1.3, 3.59, s * 0.92),
            vec3(EYE.x - 1.62, 4.35, s * 1.03),
            0.134,
            0.053,
            5,
        );
        if near {
            // The gutter forks at the two front corners. The bronze drops
            // hang above the entrance facing the pump.
            let foot = vec3(3.43 * s, 3.54, 3.11);
            b.f(GREEN)
                .ror(foot, foot + vec3(0.36 * s, 0.28, 0.), 0.15, 0.082, 6)
                .ror(
                    foot + vec3(0.36 * s, 0.28, 0.),
                    foot + vec3(0.43 * s, 0.58, 0.),
                    0.083,
                    0.016,
                    6,
                );
            for j in 0..4 {
                let x = s * (2.45 - j as f32 * 0.41);
                b.f(BRASS)
                    .mask(BRONS)
                    .kon(vec3(x, 3.05, 3.1), 0.018, 0.088, 0.4, 5);
            }
        }
        // Frayed remains of the pennant tied to the roof when the bell was taken.
        b.hung(|b| { b.f(0xd96e36).duk(
            vec3(0.57, 4.31, s * 1.03),
            vec3(0.65, 4.09, s * 1.02),
            vec3(-0.27, 3.83, s * 1.21),
            vec3(-0.71, 4.09, s * 1.31),
        ); });
    }
    b.f(BRASS)
        .mask(BRONS)
        .hjul(vec3(0.9, 4., 0.), 0.34, 0.11, 0.09, 12);
    b.f(0xe4b06c)
        .ror(vec3(0.77, 4.34, 0.), vec3(1.28, 4., 0.), 0.045, 0.045, 6)
        .ror(vec3(1.28, 4., 0.), vec3(1.28, 1.12, 0.), 0.045, 0.036, 6);
    b.f(0x8febce)
        .mask(GLOD)
        .kon(vec3(1.28, 1., 0.), 0.06, 0.095, 0.12, 7);
    b.vid(SEAT, |b| {
        b.f(OAK).lada(Vec3::Y * 0.61, 0.4, 0.067, 0.39);
        b.f(CLAY).lada(vec3(0., 1., 0.33), 0.38, 0.26, 0.06);
        for x in [-0.31, 0.31] {
            b.f(GREEN).lada(vec3(x, 0.28, 0.), 0.043, 0.31, 0.32);
        }
        b.f(BRASS)
            .mask(BRONS)
            .lada(vec3(0., 1.26, 0.33), 0.38, 0.025, 0.063);
        if near {
            b.med(M4::rx(std::f32::consts::FRAC_PI_2), |b| {
                for r in [0.17, 0.23] {
                    b.f(0xd49d60)
                        .hjul(vec3(0., -0.12, -0.19), r, 0.053, 0.035, 12);
                }
            });
        }
    });
    if near {
        // Four rows of seven pairs of feet wore through the seal on the stone.
        for row in 0..4 {
            for seat in 0..7 {
                let c = vec3(-2.39 + 0.78 * seat as f32, 0.025, -1.92 + row as f32 * 0.73);
                b.f(0x765049).lada(c, 0.212, 0.02, 0.151);
                b.f(0xf6c783).lada(c + Vec3::Y * 0.025, 0.175, 0.014, 0.106);
            }
        }
    }
}

pub(super) fn build(b: &mut B, key: u8) {
    let near = key % 2 == 1;
    match (key - FIRST) / 2 {
        0 => rail(b, near, false),
        1 => register(b, near),
        _ => classroom(b, near),
    }
}

#[test]
fn school_roof_is_open_above_the_bell_rope_at_both_distances() {
    for part in [Remnant::Hall, Remnant::Rail, Remnant::Register] {
        for near in [false, true] {
            let m = super::objekt(karna::varld::Objekt::Mur, (style(part) + near as u8) as u32);
            assert!(!m.p.is_empty() && m.p.iter().all(|v| v.is_finite()));
            let n = m.p.len() / 3;
            assert!(n <= if near { 2700 } else { 810 }, "{part:?} {near} {n}");
            if part == Remnant::Hall {
                assert!(m.p.iter().any(|v| v.y > 4.));
                assert!(
                    m.p.iter()
                        .filter(|v| v.y > 2.)
                        .all(|v| (v.x - EYE.x).hypot(v.z - EYE.z) > 0.78)
                );
            }
        }
    }
}
