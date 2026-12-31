//! The stone bridge tax lapsed. The old corbels now hold whichever trade
//! expanded first. Even a sealed loft still has a loading hatch to the lane.
use super::*;
use karna::varld::towns::infill::{Addition::*, Infill, infill};

pub(super) fn draw(b: &mut B, h: &Building, lod: u8) {
    let Some(a) = infill(h) else { return };
    let p = paints(h);
    let skin = match a.kind {
        Cistern => 0x547b70,
        Flue => 0x473d45,
        DryLoft => mix(p.board, p.dye, 115),
        Granary => mix(p.lime, p.dye, 100),
    };
    course(b, &a, skin, -1., 1., 0., a.height);
    if lod >= 2 {
        return;
    }
    for side in [-1., 1.] {
        course(b, &a, p.stone, 0.32 * side, side, -0.36, 0.);
        course(
            b,
            &a,
            mix(p.stone, p.beam, 65),
            0.62 * side,
            side,
            -0.72,
            -0.36,
        );
    }
    for (z, turn) in [(a.front, 0.), (a.back, std::f32::consts::PI)] {
        let (x, w) = a.cut(z);
        let y = a.height;
        b.med(M4::flytt(vec3(x, a.sill, z)).mul(&M4::ry(turn)), |b| {
            b.f(p.beam).lada(vec3(0., 0.07, 0.021), w, 0.107, 0.10);
            b.f(p.roof).lada(vec3(0., y - 0.09, 0.056), w, 0.11, 0.151);
            if lod != 0 {
                return;
            }
            match a.kind {
                Flue => {
                    // A lighter slip sleeve where the pipe ruptured. The
                    // downstream pipe is still sooty as far as the joint.
                    let joint = w * if h.seed & 1 == 0 { 0.32 } else { -0.57 };
                    let at = vec3(joint, 0.39, 0.095);
                    b.f(IRON).ror(at - X * (joint + w), at, 0.18, 0.18, 8);
                    b.f(0xa05637).ror(at, at + X * (w - joint), 0.18, 0.18, 8);
                    for d in [-0.16, 0.16] {
                        let j = at + X * d;
                        b.f(BRASS)
                            .mask(BRONS)
                            .ror(j - X * 0.06, j + X * 0.06, 0.23, 0.23, 8);
                    }
                }
                Cistern => {
                    let step = w / (w * 1.1).ceil();
                    for i in 1..(2. * w / step).round() as i32 {
                        let at = vec3(step * i as f32 - w, 0.68, 0.059);
                        b.f(0x71463b).lada(at, 0.047, 0.514, 0.068);
                        for d in [-0.34, 0.34] {
                            b.f(p.trim)
                                .lada(at + vec3(0., d, 0.09), 0.089, 0.059, 0.049);
                        }
                    }
                    // One copper outlet, with a streak of verdigris below.
                    let at = vec3(-w * 0.61, 0.52, 0.03);
                    b.f(0x67a496).lada(at - Y * 0.29, 0.12, 0.275, 0.028);
                    b.f(0xc87e43)
                        .ror(at, at + Z * 0.41 - Y * 0.14, 0.146, 0.123, 9);
                    b.f(0x202130).ror(
                        at + Z * 0.41 - Y * 0.14,
                        at + Z * 0.421 - Y * 0.145,
                        0.084,
                        0.084,
                        9,
                    );
                }
                DryLoft => {
                    b.f(IRON).lada(vec3(0., 0.92, 0.04), w * 0.91, 0.65, 0.05);
                    for i in 0..6 {
                        let middle = vec3(0., 0.39 + 0.217 * i as f32, 0.14);
                        b.f(if i == 2 { p.trim } else { p.board }).lada(
                            middle,
                            w * 0.94,
                            0.066,
                            0.10,
                        );
                    }
                    // The last bundle has been left to dry in the shutters.
                    for i in 0..3 {
                        let at = vec3(w * 0.39 + i as f32 * 0.19, 1.04, 0.276);
                        b.f([0x993838, 0xe39c42, 0x597663][i]).tapp(
                            at - Y * 0.68,
                            (0.086, 0.069),
                            (0.035, 0.044),
                            0.71,
                        );
                    }
                }
                Granary => {
                    let at = vec3(if h.seed & 1 == 0 { -0.21 } else { 0.21 } * w, 1.05, 0.076);
                    b.f(p.beam).lada(at, 0.78, 0.89, 0.084);
                    for i in 0..6 {
                        b.f(if i == 1 { p.board } else { p.dye }).lada(
                            at + vec3(0.223 * i as f32 - 0.558, 0., 0.11),
                            0.103,
                            0.77,
                            0.049,
                        );
                    }
                    let v = vec3(0.64, 0.70, 0.);
                    line(b.f(p.trim), at - v + Z * 0.17, at + v + Z * 0.17, 0.063);
                    b.f(p.beam)
                        .lada(at + vec3(0., 0.87, 0.39), 0.085, 0.091, 0.53);
                    b.f(BRASS)
                        .hjul(at + vec3(0., 0.72, 0.8), 0.145, 0.064, 0.048, 8);
                    for side in [-1., 1.] {
                        let post = vec3(side * (w - 0.12), y * 0.5, 0.06);
                        b.f(p.beam).lada(post, 0.075, y * 0.46, 0.082);
                    }
                }
            }
        });
    }
}

// An exact trapezoid between the two gables. Only the host needs
// short rectangular collision proxies along the slant.
fn course(b: &mut B, a: &Infill, colour: u32, lo: f32, hi: f32, from: f32, to: f32) {
    let point = |z, x| {
        let (c, w) = a.cut(z);
        vec3(c + w * x, a.sill + from, z)
    };
    let u = Y * (to - from);
    let (a, b1, c, d) = (
        point(a.front, lo),
        point(a.front, hi),
        point(a.back, hi),
        point(a.back, lo),
    );
    b.f(colour).fyr(a + u, b1 + u, c + u, d + u);
    b.fyr(d, c, b1, a);
    for (l, r) in [(a, b1), (b1, c), (c, d), (d, a)] {
        b.fyr(l, r, r + u, l + u);
    }
}
