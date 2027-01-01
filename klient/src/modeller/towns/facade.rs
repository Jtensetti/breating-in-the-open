//! Regional joinery. The outer wall is split into measured panels by
//! door jambs, lintels and sills, so a brace never crosses an opening.
use super::*;

pub(super) fn exterior(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    use Use::*;
    let (x, z, top) = (h.hx, h.hz, r.centre.y);
    let civil = matches!(h.kind, Palace | Hall);
    let fortress = matches!(h.kind, Castle | Tower | Dungeon);
    let near = lod == 0;
    let base = vec3(0., 0., z);
    if h.kind == Tent {
        if near {
            for s in [-1., 1.] {
                for t in [-1., 1.] {
                    let head = vec3(s * (x + 0.29), top, t * (z + 0.29));
                    let toe = vec3(s * (x + 0.044), 0.076, t * (z + 0.044));
                    b.f(p.beam).ror(head, toe, 0.041, 0.058, 4);
                    b.f(LINEN)
                        .mask(VAV)
                        .ror(head - Y * 0.05, toe + Y * 0.31, 0.029, 0.03, 4);
                }
            }
        }
        return;
    }
    // Deep brackets hold up the cornice. At street distance the eaves,
    // piers and foundation are retained but the small joints disappear.
    let heavy = fortress || civil;
    for side in 0..4 {
        let span = if side % 2 == 0 { x } else { z };
        let off = if side % 2 == 0 { z } else { x };
        b.med(M4::ry(side as f32 * FRAC_PI_2), |b| {
            let at = Z * off;
            let col = if civil {
                p.trim
            } else if fortress {
                p.stone
            } else {
                p.beam
            };
            let height = if heavy { 0.142 } else { 0.089 };
            if heavy || near {
                b.f(col).lada(
                    at + Y * (top - height) + Z * 0.046,
                    span + 0.19,
                    height,
                    0.17,
                );
            }
            if !near {
                return;
            }
            if (heavy
                || h.kind == Inn
                || matches!(h.style, Style::Slate | Style::Ochre | Style::Cinder))
                && side != 0
                && !(side == 2 && h.kind == Stable)
            {
                let colour = if civil {
                    mix(p.stone, p.lime, 78)
                } else {
                    p.stone
                };
                b.f(colour).lada(at + Y * 0.192, span + 0.11, 0.162, 0.103);
            }
            let n = (span * 0.82).round().max(3.) as i32;
            for k in 0..n {
                let u = span * ((2 * k + 1) as f32 / n as f32 - 1.);
                let pos = at + X * u + Y * (top - height * 1.6) + Z * 0.025;
                let width = if heavy { 0.135 } else { 0.087 };
                b.f(if civil { p.stone } else { p.board }).tapp(
                    pos - Y * 0.32,
                    (width, 0.064),
                    (width * 1.28, 0.29),
                    0.31,
                );
            }
        });
    }
    // Corner casings have dressed footings. Their weathering follows the
    // courses instead of introducing a cut through the middle of a wall.
    for sign in [-1., 1.] {
        for end in [-1., 1.] {
            let at = vec3(sign * (x - 0.18), 0., end * (z - 0.18));
            if heavy {
                let colour = if civil {
                    mix(p.lime, p.stone, 96)
                } else {
                    mix(p.stone, p.beam, 72)
                };
                let foot = if civil { 0.46 } else { 0.59 };
                b.f(colour).tapp(at, (foot, foot), (0.32, 0.32), top - 0.1);
                if near {
                    b.f(p.stone).tapp(
                        at,
                        (foot + 0.13, foot + 0.13),
                        (foot + 0.064, foot + 0.064),
                        0.69,
                    );
                    b.f(colour)
                        .tapp(at + Y * (top - 0.69), (0.35, 0.35), (0.52, 0.52), 0.67);
                    for i in 1..=h.floors {
                        let head = at + Y * (STOREY * i as f32 - 0.47);
                        b.f(if civil { p.trim } else { p.lime })
                            .lada(head, 0.448, 0.071, 0.448);
                    }
                }
            } else if near && !matches!(h.style, Style::Timber | Style::Salt | Style::Sail) {
                b.f(if h.style == Style::Ochre {
                    p.trim
                } else {
                    p.stone
                })
                .lada(at + Y * (top * 0.49), 0.274, top * 0.49, 0.274);
                if !matches!(h.style, Style::Frost | Style::Vault) {
                    for i in 0..4 {
                        b.f(mix(p.lime, p.stone, 147)).lada(
                            at + Y * (0.154 + i as f32 * 0.52),
                            0.309,
                            0.137,
                            0.31,
                        );
                    }
                }
            }
        }
    }
    if heavy && h.kind != Dungeon {
        b.vid(base, |b| civic_front(b, h, p, top, near));
    }
    b.vid(base, |b| match h.kind {
        Castle | Dungeon | Palace | Tower | Hall => gateway(b, h, p, near),
        Barn | Stable => hayloft(b, h, p, near),
        House | Inn if h.seed & 16 != 0 || h.kind == Inn => porch(b, h, p, near),
        Forge => hood(b, p, near),
        _ => {}
    });
}

fn gateway(b: &mut B, h: &Building, p: &Pigment, near: bool) {
    use Use::*;
    let dark = h.kind == Dungeon;
    let castle = matches!(h.kind, Castle | Tower);
    let civic = matches!(h.kind, Palace | Hall);
    let width = if h.kind == Tower { 1.38 } else { 2.01 };
    let colour = if civic {
        p.lime
    } else {
        mix(p.stone, IRON, 94)
    };
    let band = if civic { p.trim } else { p.stone };
    let crown = Y * 3.18;
    let rise = if h.kind == Palace {
        0.21
    } else if civic {
        0.76
    } else if dark {
        1.03
    } else {
        0.53
    };
    let eaves = Z * 0.49 + crown;
    let point = eaves + Y * rise;
    for side in [-1., 1.] {
        let at = X * side * (width + 0.087) + Z * 0.173;
        if civic {
            b.f(p.lime).kon(at, 0.236, 0.17, 3.1, 7);
            b.f(p.stone).kon(at, 0.37, 0.28, 0.34, 7);
            b.f(p.trim)
                .mask(BRONS)
                .kon(at + Y * 2.83, 0.2, 0.33, 0.29, 7);
        } else {
            b.f(colour).tapp(at, (0.34, 0.373), (0.236, 0.232), 3.12);
            if near {
                for i in 0..4 {
                    let y = i as f32 * 0.74 + 0.206;
                    let r = 0.36 - y * 0.025;
                    b.f(band).lada(at + Y * y, r, 0.176, r + 0.065);
                }
            }
        }
        let edge = eaves + X * (width + 0.69) * side;
        let a = point + Y * 0.107;
        let c = edge + Y * 0.107;
        b.f(p.roof).duk(a, c, c - Z * 0.553, a - Z * 0.553);
        line(
            b.f(if civic { p.trim } else { p.stone }),
            point,
            edge,
            0.147,
        );
    }
    b.f(colour)
        .lada(crown + Z * 0.17, width + 0.62, 0.159, 0.33);
    let low = Z * 0.451 + crown;
    b.f(if civic { p.dye } else { p.beam }).tri(
        low - X * (width + 0.54),
        low + X * (width + 0.54),
        low + Y * rise,
    );
    if !near {
        return;
    }
    let centre = Z * 0.612 + crown + Y * (rise * 0.36);
    // The survey mark: an open fork, a brass collar and a hanging point.
    b.f(p.trim).mask(BRONS);
    for s in [-1., 1.] {
        line(
            b,
            centre - Y * 0.098,
            centre + X * s * 0.365 + Y * 0.21,
            0.067,
        );
    }
    b.kon(centre - Y * 0.37, 0., 0.124, 0.28, 5);
    for s in [-1., 1.] {
        let head = vec3(s * (width + 0.207), 2.71, 0.591);
        if castle || civic {
            let foot = head - Y * 1.83;
            let w = X * 0.194;
            b.hung(|b| {
                b.f(p.dye)
                    .mask(VAV)
                    .duk(head - w, foot - w + Y * 0.26, foot, head);
                b.duk(head, foot, foot + w + Y * 0.26, head + w);
                line(
                    b.f(p.trim),
                    head - w + Z * 0.029,
                    head + w + Z * 0.029,
                    0.055,
                );
                line(
                    b,
                    head - Y * 0.29 + Z * 0.029,
                    foot + Y * 0.35 + Z * 0.029,
                    0.056,
                );
            });
        } else {
            b.f(IRON)
                .tapp(head - Y * 1.2, (0.145, 0.137), (0.234, 0.249), 0.451);
            b.f(0x56bcb8)
                .mask(GLOD)
                .kon(head - Y * 0.746, 0.173, 0.031, 0.391, 5);
        }
    }
}

fn hayloft(b: &mut B, h: &Building, p: &Pigment, near: bool) {
    let stable = h.kind == Use::Stable;
    let lintel = Y * (if stable { 4.56 } else { 3.27 });
    let reach = if stable { 3.02 } else { 2.25 };
    let far = lintel + Z * 0.81;
    b.f(p.beam).lada(far - Z * 0.416, reach, 0.096, 0.48);
    for s in [-1., 1.] {
        let at = lintel + X * s * (reach - 0.045);
        b.f(p.board)
            .ror(at - Y * 0.78, at + Z * 0.9, 0.122, 0.149, 4);
    }
    if near {
        let at = far + Z * 0.158;
        if stable {
            b.f(p.trim).mask(BRONS).hjul(at, 0.34, 0.076, 0.061, 10);
            b.f(p.trim)
                .ror(at - X * 0.45, at + X * 0.45, 0.036, 0.043, 4);
        } else {
            b.f(p.dye).lada(lintel + Y * 0.573, 0.657, 0.571, 0.131);
            b.f(p.beam).lada(lintel + Y * 1.12, 0.84, 0.081, 0.179);
            for s in [-1., 1.] {
                line(
                    b.f(p.trim),
                    lintel + Z * 0.166 + X * s * 0.583 + Y * 0.117,
                    lintel + Z * 0.166 - X * s * 0.583 + Y * 1.08,
                    0.057,
                );
            }
        }
    }
}

fn hood(b: &mut B, p: &Pigment, near: bool) {
    let at = Y * 2.86;
    b.f(IRON).tapp(at, (1.84, 0.48), (1.21, 0.26), 0.42);
    b.f(p.trim).mask(BRONS).lada(at, 1.92, 0.053, 0.532);
    if near {
        for s in [-1., 1.] {
            let heel = at + X * 1.71 * s;
            b.f(IRON).ror(
                heel - Z * 0.085 - Y * 0.74,
                heel + Z * 0.489,
                0.058,
                0.101,
                5,
            );
        }
    }
}

fn porch(b: &mut B, h: &Building, p: &Pigment, near: bool) {
    let x = if h.kind == Use::Inn { 1.81 } else { 1.39 };
    let top = if h.kind == Use::Inn { 3.17 } else { 2.87 };
    let tip = Z * 1.31 + Y * (top - 0.312);
    let colour = if matches!(h.style, Style::Frost | Style::Slate) {
        p.roof
    } else {
        p.dye
    };
    b.f(colour)
        .duk(tip - X * x, tip + X * x, Y * top + X * x, Y * top - X * x);
    b.f(p.beam).lada(tip, x + 0.071, 0.081, 0.077);
    if near {
        for s in [-1., 1.] {
            let end = tip + X * s * x;
            b.ror(end, Y * top + X * s * x, 0.065, 0.062, 4);
            b.ror(Y * (top - 0.93) + X * s * x, end, 0.051, 0.065, 4);
        }
    }
}

/// A full-height pier can accept a diagonal. The panel under a sill gets
/// the shorter stretcher or a raised course of stone instead.
pub(super) fn panel(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    let d = part.half;
    let face = Z * (d.z + 0.052);
    let stripe = mix(p.beam, p.board, 101);
    let side = if part.centre.x + part.centre.z < 0. {
        -1.
    } else {
        1.
    };
    let salt = matches!(h.style, Style::Salt | Style::Sail);
    let timber = matches!(h.style, Style::Timber | Style::Frost | Style::Slate);
    let solid = matches!(h.kind, Use::Tower | Use::Castle | Use::Dungeon);
    let alt = h.seed.wrapping_mul(0x9e3779b9) >> 6;
    if h.kind == Use::Tent {
        let fabric = mix(p.roof, LINEN, 115);
        let edge = face - X * d.x;
        let tip = face - Y * d.y;
        let up = Y * d.y;
        b.f(fabric).mask(VAV).tri(edge - up, tip, edge + up);
        b.f(mix(p.dye, p.beam, 74))
            .mask(VAV)
            .tri(edge + up, face + X * d.x + up, face + up * 0.41);
        let face = face + Z * 0.047;
        for y in [0.26, 2. * d.y - 0.29] {
            let rail = face + Y * (y - d.y);
            line(b.f(p.dye).mask(VAV), rail - X * d.x, rail + X * d.x, 0.118);
            line(
                b.f(LINEN).mask(VAV),
                rail - X * d.x + Y * 0.146,
                rail + X * d.x + Y * 0.146,
                0.029,
            );
        }
        for i in 0..(d.x * 0.76) as i32 {
            let v = face + X * (i as f32 * 1.82 - d.x + 1.1) + Z * 0.047;
            let shape = X * 0.47;
            let point = Y * 0.56;
            b.f(p.dye)
                .mask(VAV)
                .fyr(v - point, v + shape, v + point, v - shape);
        }
    } else if solid && d.x > 0.56 && d.y > 0.40 {
        // Uncoursed repairs, keeping the arrow slits free of decoration.
        let n = (d.x * d.y * 1.62).ceil().min(18.) as u32;
        for i in 0..n {
            let k = alt.wrapping_add(i.wrapping_mul(2_654_435_761));
            let x = (k % 67) as f32 / 33. - 1.;
            let y = ((k >> 8) % 9) as f32 / 4. - 1.;
            let w = 0.23 + 0.064 * ((k >> 15) & 3) as f32;
            let at = face + X * (d.x - 0.48) * x + Y * (d.y - 0.18) * y;
            let patch = if k & 1 != 0 {
                p.stone
            } else {
                mix(p.lime, p.stone, 96)
            };
            line(b.f(patch), at - X * w, at + X * w, 0.138);
        }
    } else if d.y > 1.47 {
        if matches!(h.kind, Use::Palace | Use::Hall) {
            b.f(p.lime).kon(face - Y * d.y, 0.178, 0.143, d.y * 2., 7);
            b.f(p.stone).kon(face - Y * d.y, 0.231, 0.209, 0.395, 7);
            b.f(p.trim)
                .mask(BRONS)
                .lada(face + Y * (d.y - 0.36), 0.21, 0.093, 0.212);
        } else if matches!(h.kind, Use::Stable | Use::Barn) || timber || salt && alt & 2 != 0 {
            let half = X * (d.x - 0.096).max(0.081);
            let tip = Y * (d.y - 0.15);
            let colour = if h.kind == Use::Stable || h.kind == Use::Barn {
                p.beam
            } else {
                stripe
            };
            line(b.f(colour), face - tip, face + tip, 0.093);
            if d.x > 0.445 {
                let v = face + Z * 0.034;
                if alt & 2 == 0 || h.kind == Use::Barn {
                    for s in [-1., 1.] {
                        line(b, v - Y * 0.12, v + tip + half * s, 0.079);
                    }
                } else {
                    line(b, v - tip - half * side, v + tip + half * side, 0.091);
                }
            }
        } else if d.x > 0.55 {
            let top = face + Y * (d.y - 0.43);
            b.f(p.dye).fyr(
                top - Y * 0.26,
                top + X * 0.16,
                top + Y * 0.26,
                top - X * 0.16,
            );
            line(b.f(p.trim), face - Y * d.y, face - Y * (d.y - 0.56), 0.075);
        }
    } else if d.y > 0.41 && d.x > 0.33 && timber && alt & 1 == 1 {
        for s in [-1., 1.] {
            let left = face - X * (d.x - 0.072) + Y * (d.y - 0.084) * s;
            let right = face + X * (d.x - 0.072) - Y * (d.y - 0.084) * s;
            line(b.f(stripe), left, right, 0.053);
        }
    }
}

pub(super) fn relic(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    let d = part.half;
    let face = Z * (d.z + 0.042);
    if h.kind == Use::Ruin {
        if matches!(part.tag, Tag::Wall | Tag::Beam) {
            let n = (d.x * 1.52).max(1.) as u32;
            let slope = if h.seed & 1 == 0 { 1. } else { -1. };
            for i in 0..n {
                let k = h.seed.rotate_left(i + 3);
                let height = 0.082 + (k % 7) as f32 * 0.093;
                let x = (2. * i as f32 + 1.) / n as f32 - 1.;
                let w = d.x / n as f32;
                b.f(if k & 1 == 0 { p.stone } else { p.lime }).tapp(
                    Y * d.y + X * (x * d.x),
                    (w * 0.988, d.z),
                    (w * 0.74, d.z * 0.71),
                    height,
                );
                let at = face + X * x * d.x;
                if k % 3 != 0 {
                    let cap = at + Y * d.y;
                    b.f(mix(p.lime, 0x596f42, 144)).tri(
                        cap - X * w * 0.75,
                        cap - Y * (0.39 + height),
                        cap + X * w * 0.61,
                    );
                    let edge = cap - Z * d.z;
                    b.f(mix(p.lime, p.stone, 65)).klot(
                        edge + Y * height,
                        vec3(w * 0.69, 0.164, d.z * 0.58),
                        0,
                        0.236,
                    );
                }
                line(
                    b.f(mix(p.stone, p.lime, 63)),
                    at + Y * d.y,
                    at - Y * d.y + X * slope * 0.074,
                    0.016,
                );
            }
        }
    } else if part.tag == Tag::Post {
        let stem = face + Y * (d.y * 0.59);
        if part.half.x < 0.44 {
            let tip = Y * d.y;
            b.f(mix(p.beam, p.stone, 95)).tapp(
                tip,
                (d.x + 0.12, d.z + 0.119),
                (d.x + 0.04, d.z + 0.05),
                0.15,
            );
            b.f(p.trim).mask(BRONS).tapp(
                tip + Y * 0.15,
                (d.x + 0.046, d.z + 0.05),
                (0.051, 0.053),
                0.472,
            );
        }
        if part.half.x > 0.65 {
            b.f(p.beam)
                .ror(face - Z * 0.053, face + Z * 0.149, 0.395, 0.342, 12);
            b.f(p.trim)
                .mask(BRONS)
                .hjul(face + Z * 0.162, 0.323, 0.051, 0.053, 12);
        }
        b.f(p.trim).mask(BRONS);
        line(b, stem, face - Y * (d.y * 0.69), 0.037);
        b.fyr(
            stem - Y * 0.28,
            stem + X * 0.135,
            stem + Y * 0.28,
            stem - X * 0.135,
        );
        if h.style == Style::Vault {
            b.f(0x5ca7a4)
                .mask(GLOD)
                .lada(Y * (d.y + 0.03), d.x * 0.72, 0.034, d.z * 0.78);
        }
    }
}

/// A folded hanging rather than a painted mark. Put it on a solid pier,
/// never on the opening next to it. The two tails end at different heights.
fn colour(b: &mut B, p: &Pigment, rod: Vec3, w: f32, length: f32, near: bool) {
    let point = |u: f32, v: f32| {
        rod + X * w * u - Y * length * v + Z * ((1. - u.abs()) * 0.095 + 0.072 * v)
    };
    let at = |u, v| point(u, v) + Z * 0.044;
    b.f(p.beam)
        .ror(rod - X * w * 1.21, rod + X * w * 1.21, 0.068, 0.068, 5);
    b.hung(|b| {
    for s in [-1., 1.] {
        let c = if s > 0. {
            p.dye
        } else {
            mix(p.dye, p.beam, 68)
        };
        b.f(c).mask(VAV).duk(
            point(0., 0.),
            point(s, 0.),
            point(s, 0.97 + s * 0.032),
            point(0., 0.78),
        );
        if near {
            b.f(p.trim).mask(VAV);
            line(b, at(s * 0.89, 0.012), at(s * 0.89, 0.91), 0.032);
            line(b, at(s * 0.63, 0.21), at(0., 0.394), 0.056);
            line(b, at(0., 0.13), at(s * 0.47, 0.21), 0.05);
        }
    }
    if near {
        b.f(p.trim).mask(BRONS);
        line(b, at(0., 0.382), at(0., 0.6), 0.051);
        b.fyr(at(0., 0.69), at(0.253, 0.6), at(0., 0.518), at(-0.253, 0.6));
    }
    });
}

fn civic_front(b: &mut B, h: &Building, p: &Pigment, top: f32, near: bool) {
    use Use::*;
    let fort = matches!(h.kind, Castle | Tower);
    let wall = if fort {
        mix(p.stone, p.beam, 83)
    } else {
        p.lime
    };
    let band = if fort {
        mix(p.lime, p.trim, 76)
    } else {
        p.trim
    };
    for s in [-1., 1.] {
        let x = (h.hx - 0.384) * s;
        let edge = vec3(x, top, 0.071);
        if matches!(h.kind, Palace | Castle) {
            // The ribs below the watch boxes strengthen their silhouette.
            let cap = edge - Y * 0.077;
            b.f(wall)
                .tapp(cap - Y * 1.47, (0.32, 0.22), (0.739, 0.512), 1.48);
            b.f(band).lada(cap, 0.781, 0.135, 0.553);
        }
        let w = if h.kind == Hall { 0.302 } else { 0.425 };
        let at = edge + Z * 0.54 - Y * 0.389;
        colour(b, p, at, w, (top * 0.63).min(5.1), near);
        if near {
            b.f(band)
                .mask(BRONS)
                .ror(at - Z * 0.712, at + Z * 0.082, 0.085, 0.073, 5);
        }
    }
    if h.kind == Palace {
        let width = h.hx * 0.63;
        let edge = Z * 1.86;
        let central = edge + Y * 2.85;
        b.f(p.stone)
            .lada(edge + Y * 3.23, width + 0.48, 0.112, 0.123);
        b.f(p.trim)
            .mask(BRONS)
            .lada(edge + Y * 3.39, width + 0.527, 0.066, 0.167);
        arch(b, p, central, (2.75, 0.295), (0.221, 0.41), 9);
        let side_span = (width - 3.) * 0.5;
        let half = side_span - 0.218;
        for sign in [-1., 1.] {
            let side = X * sign * (width - side_span);
            arch(
                b,
                p,
                edge + side + Y * 2.19,
                (half, 0.942),
                (0.227, 0.441),
                9,
            );
            let rod = edge + X * 3. * sign + Y * 3.345;
            colour(b, p, rod + Z * 0.227, 0.395, 1.73, near);
            if near {
                let top = side + Z * 1.95 + Y * 3.185;
                b.f(p.beam)
                    .mask(BRONS)
                    .ror(top, top - Y * 0.304, 0.031, 0.031, 5);
                b.f(p.trim)
                    .mask(BRONS)
                    .kon(top - Y * 0.538, 0.221, 0.043, 0.235, 6);
                b.f(0xffcb69)
                    .mask(GLOD)
                    .kon(top - Y * 0.823, 0.106, 0.155, 0.29, 6);
                b.f(p.trim)
                    .mask(BRONS)
                    .kon(top - Y * 0.908, 0.06, 0.138, 0.093, 6);
            }
        }
        // The crown of the arcade points at the audience hall. Its ridge
        // is fixed to the wall between the upper sills.
        let apex = edge + Y * 7.296 + Z * 0.217;
        let heel = edge + Z * 0.217 + Y * 6.558;
        for sign in [-1., 1.] {
            let at = heel + X * 3.38 * sign;
            b.f(p.trim)
                .mask(BRONS)
                .ror(at - Z * 0.08, at - Z * 2.15 + Y * 0.713, 0.046, 0.048, 5);
            b.f(p.beam)
                .ror(at - Z * 0.05, at - Z * 2.15, 0.085, 0.094, 5);
        }
        b.f(p.dye).tri(heel - X * 3.63, heel + X * 3.63, apex);
        for sign in [-1., 1.] {
            let end = heel + X * sign * 3.63;
            b.f(p.roof)
                .duk(end, apex, apex - Z * 2.115, end - Z * 2.115);
            line(b.f(p.trim), end + Z * 0.037, apex + Z * 0.037, 0.078);
        }
        if near {
            let mark = apex - Y * 0.43 + Z * 0.086;
            b.f(p.trim).mask(BRONS).hjul(mark, 0.266, 0.063, 0.054, 9);
            b.f(p.lime).klot(mark, Vec3::splat(0.126), 0, 0.);
        }
    }
}

/// Half-elliptical voussoirs. At close range the soffit, front and
/// outer edge are separate surfaces, so sunlight stops at the arch.
pub(super) fn arch(
    b: &mut B,
    p: &Pigment,
    centre: Vec3,
    radii: (f32, f32),
    section: (f32, f32),
    count: usize,
) {
    let (a, h) = radii;
    let (w, depth) = section;
    let at = |i: usize, d: f32| {
        let (s, c) = (std::f32::consts::PI * (i as f32 / count as f32)).sin_cos();
        centre + X * c * (a + w * d) + Y * s * (h + w * d)
    };
    for i in 0..count {
        let u = at(i, 0.);
        let v = at(i + 1, 0.);
        let l = at(i, 1.);
        let r = at(i + 1, 1.);
        let col = if 2 * i + 1 == count {
            p.trim
        } else if i % 2 == 0 {
            p.lime
        } else {
            mix(p.lime, p.stone, 68)
        };
        b.f(col).fyr(u, l, r, v);
        if depth > 0. {
            let z = Z * depth;
            b.fyr(v - z, r - z, l - z, u - z);
            b.fyr(u, v, v - z, u - z);
            b.fyr(r, l, l - z, r - z);
        }
    }
}

pub(super) fn court_column(b: &mut B, p: &Pigment, d: Vec3, near: bool) {
    let at = -Y * d.y;

    b.f(p.stone).tapp(at, (0.366, 0.366), (0.333, 0.333), 0.29);
    b.f(p.lime)
        .kon(at + Y * 0.286, 0.262, 0.197, d.y * 2. - 0.51, 9);
    b.f(p.trim)
        .mask(BRONS)
        .kon(Y * (d.y - 0.48), 0.212, 0.412, 0.436, 9);
    if near {
        b.f(p.trim)
            .mask(BRONS)
            .kon(at + Y * 0.296, 0.316, 0.27, 0.174, 8);
        b.f(p.lime).lada(Y * (d.y - 0.13), 0.408, 0.133, 0.401);
    }
}
