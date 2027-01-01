//! Work faces the crops. A hoist stays entirely above the loft openings,
//! and the low frames fit between the foot course and the lowest sill.
use super::*;

pub(super) fn colours(h: &Building, p: &mut Pigment) {
    let n = h.seed.wrapping_mul(0x9e37_79b9) >> 16;
    match h.seed / 100_000_000 {
        35 if n % 5 <= 2 => {
            let fibre = match h.style {
                Style::Frost | Style::Slate => 0x9b5039,
                Style::Cinder => 0x844635,
                _ => 0xd09a4f,
            };
            p.roof = mix(p.roof, fibre, 195);
            p.lime = mix(p.lime, p.board, 48);
        }
        38 if n % 5 >= 2 => {
            p.roof = mix(p.roof, 0x214955, 134);
            p.beam = mix(p.beam, 0x342b39, 127);
        }
        _ => (),
    }
}

pub(super) fn draw(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    let estate = h.seed / 100_000_000;
    if !matches!(estate, 35 | 38) {
        return;
    }
    let n = h.seed.wrapping_mul(0x9e37_79b9) >> 16;
    let drying = estate == 35 && n % 5 <= 2;
    let lift = estate == 38 && n % 5 >= 2;
    if !drying && !lift {
        return;
    }
    let near = lod == 0;
    let loft = r.kind == RoofKind::Gable && r.rise >= 2.12;
    if drying && loft && n & 1 == 0 {
        // Dry warm air escapes through the slats. A skirt covers the
        // joint with the ridge, even on the steep snow-country pitch.
        let foot = r.centre + vec3(0., r.rise, -h.hz * 0.49);
        b.f(p.beam)
            .tapp(foot - Y * 0.83, (0.93, 0.93), (0.81, 0.81), 1.82);
        if near {
            for i in 0..4 {
                b.med(M4::flytt(foot).mul(&M4::ry(i as f32 * FRAC_PI_2)), |b| {
                    for j in 0..3 {
                        let at = vec3(0., 0.19 + j as f32 * 0.26, 0.886);
                        plate(b.f(p.trim), at, 0.66, 0.068);
                    }
                });
            }
        }
        b.f(p.dye)
            .tapp(foot + Y * 0.95, (1.13, 1.13), (0.17, 0.17), 0.94);
        b.f(p.trim).lada(foot + Y * 0.954, 1.14, 0.069, 1.14);
    }
    if lod == 2 {
        return;
    }
    let side = if n & 8 == 0 { 1. } else { -1. };
    let frame = M4::flytt(-Z * h.hz).mul(&M4::ry(std::f32::consts::PI));
    b.med(frame, |b| {
        if drying {
            let w = h.hx * (0.66 + (n % 4) as f32 * 0.057);
            let start = vec3(side * (h.hx - w - 0.18), 3.29, 0.);
            let edge = start + vec3(0., -0.32, 1.50);
            for i in 0..7 {
                let a = X * w * (i as f32 * 2. / 7. - 1.);
                let c = a + X * (2. * w / 7.);
                let dye = if i == 1 || i == 5 { p.trim } else { p.dye };
                b.f(dye)
                    .mask(VAV)
                    .duk(start + a, edge + a, edge + c, start + c);
                if near {
                    b.hung(|b| {
                        b.f(dye).mask(VAV).duk(
                            edge + a,
                            edge + a - Y * 0.14,
                            edge + c - Y * 0.14,
                            edge + c,
                        );
                    });
                }
            }
            b.f(p.beam).lada(edge + Y * 0.036, w + 0.13, 0.071, 0.069);
            for x in [-w, w] {
                let at = edge + X * x;
                b.f(p.board)
                    .ror(at - Z * 1.54 - Y * 0.14, at, 0.101, 0.071, 4);
            }
            if near {
                let rail = vec3(start.x, 0.793, 0.205);
                b.vid(rail, |b| {
                    harvest(b, p, w * 0.93, h.seed.wrapping_mul(0x9e37_79b9), true)
                });
                if loft {
                    let vent = vec3(0., r.centre.y + r.rise * 0.32, 0.188);
                    let width = h.hx * 0.34;
                    plate(b.f(p.beam), vent, width, 0.63);
                    for i in 0..4 {
                        plate(
                            b.f(p.board),
                            vent + vec3(0., i as f32 * 0.265 - 0.4, 0.059),
                            width - 0.112,
                            0.065,
                        );
                    }
                }
            }
        } else {
            if loft {
                let pivot = vec3(0., r.centre.y + r.rise * 0.76, 0.);
                b.vid(pivot, |b| hoist(b, p, near));
            }
            if near {
                let rail = vec3(h.hx * 0.46 * side, 0.32, 0.158);
                b.f(p.beam).lada(rail, 1.91, 0.075, 0.175);
                for i in 0..4 {
                    if i == n % 6 {
                        continue;
                    }
                    let at = rail + vec3(i as f32 * 0.89 - 1.34, 0.072, 0.);
                    b.f(p.board).tapp(at, (0.31, 0.144), (0.386, 0.183), 0.396);
                    for dy in [0.105, 0.309] {
                        plate(b.f(p.trim), at + vec3(0., dy, 0.193), 0.355, 0.031);
                    }
                }
            }
        }
    });
}

fn hoist(b: &mut B, p: &Pigment, near: bool) {
    // The pair of closed hay doors sit in the attic face, behind
    // the tackle. The working windows on both floors remain clear.
    let hatch = vec3(0., -0.769, 0.21);
    for s in [-1., 1.] {
        let at = hatch + X * 0.49 * s;
        plate(b.f(p.dye), at, 0.469, 0.755);
        let diagonal = vec3(0.44 * s, 0.673, 0.);
        line(
            b.f(p.trim),
            at - diagonal + Z * 0.04,
            at + diagonal + Z * 0.04,
            0.074,
        );
    }
    b.f(p.beam).lada(Z * 1.32, 0.16, 0.144, 1.39);
    let cleat = Z * 1.71;
    for s in [-1., 1.] {
        b.f(p.board)
            .ror(vec3(1.12 * s, -1.257, 0.035), cleat, 0.12, 0.102, 4);
    }
    let axle = vec3(0., -0.30, 2.38);
    b.f(IRON).lada(axle + Y * 0.157, 0.111, 0.28, 0.174);
    if near {
        b.f(p.trim).mask(BRONS).hjul(axle, 0.381, 0.124, 0.12, 8);
        for s in [-1., 1.] {
            let rope = axle + X * s * 0.38;
            b.f(LINEN).ror(rope, rope - Y * 0.81, 0.043, 0.043, 4);
        }
        b.f(p.board).lada(axle - Y * 0.81, 0.512, 0.086, 0.087);
    }
}
