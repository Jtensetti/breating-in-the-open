//! Merchant houses. Wind stairs and scrolls, plaster between braces, or
//! close-set shuttered windows under a low, tiled roof.
use super::rows::plate;
use super::*;
use karna::varld::towns::{italian, stepped_gable};

fn half_timber(h: &Building, seed: u32) -> bool {
    !italian(h) && !stepped_gable(h) && seed & 1 == 0
}

pub(super) fn paint(h: &Building, seed: u32) -> Pigment {
    let south = italian(h);
    let framed = half_timber(h, seed);
    let walls: &[u32] = if south {
        &[0xead6b0, 0xffe6bb, 0xd78f66, 0xe7b164, 0xc96a49, 0xeead87]
    } else if framed {
        &[0xe6b557, 0xffebcb, 0xdf9363, 0xe9cc9d]
    } else {
        &[
            0xb54434, 0xd68b39, 0xa14842, 0xe37750, 0x7d9d97, 0xce9382, 0x803744, 0xd7b166,
            0x7c5e74, 0xc95e33, 0xc7384a,
        ]
    };
    let choice = |set: &[u32], r: u32| set[(seed.rotate_right(r) as usize) % set.len()];
    let lime = choice(walls, 12);
    let dye = if south {
        choice(&[0x326353, 0x366866, 0x435057, 0x823e37], 19)
    } else {
        choice(
            &[
                0x314942, 0x8c2824, 0x205d70, 0xb84724, 0x4e343d, 0x29446a, 0x897039,
            ],
            18,
        )
    };
    let board = choice(&[0x945333, 0xb46632, 0x97584a], 9);
    let roof = if south {
        choice(&[0xba4b29, 0xa85835, 0xc7723e], 21)
    } else {
        choice(&[0x64414c, 0x46445a, 0x475974, 0x9b3d30, 0x55595f], 22)
    };
    let stone = if south {
        mix(0xdcb992, lime, 63)
    } else if h.kind == Use::Shop {
        mix(0x261d25, dye, 172)
    } else {
        mix(0x945746, lime, 157)
    };
    let beam = choice(&[0x462e29, 0x563029, 0x653539, 0x402c31], 4);
    let trim = if framed {
        beam
    } else {
        choice(&[0xffedc9, 0xf5c994, 0xfbe9de, 0xffd995], 7)
    };
    Pigment {
        lime,
        stone,
        beam,
        board,
        dye,
        roof,
        trim,
    }
}

pub(super) fn light(b: &mut B, h: &Building, p: &Pigment, part: Part, seed: u32, lod: u8) {
    let (x, y) = (part.half.x, part.half.y);
    let bottom = part.centre.y < STOREY;
    let shop = bottom && h.kind == Use::Shop;
    let south = italian(h);
    let frame = if shop { LINEN } else { p.trim };
    let mullion = if south || half_timber(h, seed) {
        p.beam
    } else {
        LINEN
    };
    let crown = Y * (y + 0.082) + Z * 0.088;
    let sill = Y * (-y - 0.058) + Z * 0.085;
    for s in [-1., 1.] {
        plate(b.f(frame), X * s * (x + 0.058) + Z * 0.055, 0.072, y);
    }
    plate(b.f(frame), crown, x + 0.171, 0.088);
    plate(b.f(frame), sill, x + 0.17, 0.075);
    if lod != 0 {
        return;
    }
    // Windowpanes remain open. Small muntins sit inside the reveal.
    let transom = Y * (y * 0.34) - Z * 0.053;
    let upright = X * 0.036;
    b.f(mullion).duk(
        -upright - Y * y - Z * 0.096,
        upright - Y * y - Z * 0.096,
        upright + Y * y - Z * 0.096,
        -upright + Y * y - Z * 0.096,
    );
    let a = X * x;
    let r = Y * 0.044;
    b.f(mullion).duk(
        transom - a - r,
        transom + a - r,
        transom + a + r,
        transom - a + r,
    );
    if shop {
        // The three types of store display goods of different profiles.
        b.f(p.board).lada(sill, x + 0.083, 0.09, 0.21);
        let variant = (seed >> 6) % 3;
        for i in -1..=1 {
            let at = sill - X * (i as f32 * x * 0.56) + Y * 0.09;
            let col = [p.dye, 0xd99436, 0xd44939][(i + 1) as usize];
            if variant == 0 {
                b.f(col).tapp(at, (0.127, 0.13), (0.081, 0.096), 0.29);
                b.f(BRASS).lada(at + Y * 0.32, 0.081, 0.046, 0.086);
            } else {
                b.f(col).tapp(
                    at,
                    (0.165, 0.146),
                    (0.131, 0.149),
                    0.17 + 0.078 * (i + 1) as f32,
                );
                plate(b.f(LINEN), at + Z * 0.164 + Y * 0.091, 0.065, 0.044);
            }
        }
        return;
    }
    if south {
        // Paired louvred blinds overlap the jambs but stop before the next bay.
        for s in [-1., 1.] {
            let at = X * s * (x + 0.301) + Z * 0.131;
            b.f(p.dye).lada(at, 0.201, y, 0.052);
            for t in [-0.75, 0., 0.75] {
                plate(
                    b.f(mix(p.dye, LINEN, 80)),
                    at + Z * 0.073 + Y * (y * t),
                    0.161,
                    0.034,
                );
            }
        }
    } else if half_timber(h, seed) {
        for s in [-1., 1.] {
            let from = sill + X * s * (x + 0.091) + Z * 0.031;
            line(b.f(p.beam), from, from + X * s * 0.294 - Y * 0.54, 0.074);
        }
    } else if seed & 8 == 0 || bottom {
        let q = crown + Z * 0.044;
        if seed & 32 == 0 {
            arch(b, q, x + 0.094, 0.317, p.trim);
        } else {
            for s in [-1., 1.] {
                line(b.f(p.trim), q + X * s * (x + 0.109), q + Y * 0.32, 0.074);
            }
        }
        plate(b.f(p.trim), q + Y * 0.14, 0.101, 0.161);
    } else {
        let ledge = X * (x + 0.183);
        b.f(p.trim).fyr(
            sill - ledge,
            sill + ledge,
            sill + ledge + Z * 0.18,
            sill - ledge + Z * 0.18,
        );
        plate(b.f(p.trim), sill + Z * 0.18, ledge.x, 0.057);
        plate(b.f(p.dye), crown + Y * 0.121, x + 0.086, 0.037);
    }
}

fn arch(b: &mut B, at: Vec3, width: f32, rise: f32, col: u32) {
    let q = |j: i32| {
        let t = std::f32::consts::PI * j as f32 / 8.;
        at + vec3(t.cos() * width, t.sin() * rise, 0.)
    };
    for j in 0..8 {
        line(b.f(col), q(j), q(j + 1), 0.074);
    }
}

pub(super) fn entry(b: &mut B, h: &Building, p: &Pigment, d: Vec3, seed: u32, lod: u8) {
    let head = Y * (d.y + 0.207);
    if lod == 0 {
        let s = if seed & 0x4000 == 0 { 1. } else { -1. };
        let at = X * s * (d.x + 0.143) + Y * (d.y - 0.092);
        b.f(IRON).lada(at + Z * 0.35, 0.043, 0.045, 0.386);
        let lamp = at + Z * 0.63 - Y * 0.221;
        b.f(IRON).kon(lamp, 0.158, 0.044, 0.235, 5);
        b.f(0xffc058)
            .mask(GLOD)
            .kon(lamp - Y * 0.271, 0.102, 0.134, 0.271, 5);
        b.f(IRON).kon(lamp - Y * 0.34, 0.057, 0.135, 0.081, 5);
    }
    if h.kind == Use::Shop || h.kind == Use::Inn {
        // A broad striped sunshade, a valance with a plain border or a
        // narrow unfurled blind. Keep clearance above the whole door.
        let width = if seed & 0x200 != 0 {
            h.hx - 0.093
        } else {
            d.x + 0.686
        };
        let edge = Z * (0.736 + ((seed >> 13) % 5) as f32 * 0.263)
            - Y * (0.26 + ((seed >> 9) % 4) as f32 * 0.052);
        let stripes = if lod > 0 {
            1
        } else if seed & 2 == 0 {
            11
        } else {
            15
        };
        let stripe = if seed & 16 != 0 {
            LINEN
        } else {
            mix(p.dye, LINEN, 82)
        };
        for i in 0..stripes {
            let at = |j: i32| head + X * width * (j as f32 * 2. / stripes as f32 - 1.);
            let (a, c) = (at(i), at(i + 1));
            b.f(if i % 2 == 0 { p.dye } else { stripe })
                .mask(VAV)
                .duk(a, c, c + edge, a + edge);
            let low = Y * (if seed & 1 == 0 { 0.133 } else { 0.172 });
            b.duk(a + edge - low, c + edge - low, c + edge, a + edge);
            if seed & 1 == 0 && lod == 0 {
                b.tri(
                    a + edge - low,
                    (a + c) * 0.5 + edge - low - Y * 0.084,
                    c + edge - low,
                );
            }
        }
        if lod == 0 {
            if seed & 0x200 == 0 {
                // A painted guild plate hung beside the shorter shade.
                let at = head + X * (h.hx - 0.321) * if seed & 128 == 0 { 1. } else { -1. };
                b.f(p.beam).lada(at + Z * 0.68, 0.048, 0.066, 0.726);
                let centre = at + Z * 0.917 - Y * 0.418;
                b.f(p.dye).lada(centre, 0.037, 0.375, 0.467);
                for s in [-1., 1.] {
                    b.med(
                        M4::flytt(centre + X * s * 0.052).mul(&M4::ry(s * FRAC_PI_2)),
                        |b| {
                            for d in [-1., 1.] {
                                plate(b.f(LINEN), Y * d * 0.316, 0.426, 0.032);
                                line(b.f(BRASS), X * d * 0.307 - Y * 0.217, Y * 0.217, 0.044);
                            }
                            plate(b.f(LINEN), Vec3::ZERO, 0.059, 0.127);
                        },
                    );
                }
            }
            for s in [-1., 1.] {
                let root = head + X * s * (width - 0.114);
                b.f(p.beam)
                    .ror(root - Y * 0.78, root + edge, 0.047, 0.041, 4);
            }
        }
    } else {
        let q = head + Z * 0.177;
        b.f(p.trim).lada(q - Y * 0.065, d.x + 0.285, 0.114, 0.198);
        if lod == 0 {
            arch(b, q, d.x + 0.181, 0.478, p.trim);
            plate(b.f(p.dye), q + Y * 0.208, d.x * 0.42, 0.109);
            for s in [-1., 1.] {
                plate(
                    b.f(LINEN),
                    q + Y * 0.209 + X * s * 0.189 + Z * 0.027,
                    0.044,
                    0.084,
                );
            }
        }
    }
}

pub(super) fn street(b: &mut B, h: &Building, p: &Pigment, r: Roof, seed: u32, lod: u8) {
    let x = h.hx;
    let y = r.centre.y;
    let south = italian(h);
    let framed = half_timber(h, seed);
    let stepped = stepped_gable(h);
    let scrolls = !south && !framed && !stepped && seed & 4 == 0;
    b.vid(r.centre, |b| {
        roof(b, h, p, r, lod);
        if !south {
            let offset = if stepped {
                0.265
            } else if scrolls {
                0.391
            } else {
                0.038
            };
            let centre = Z * (h.hz + offset);
            if scrolls {
                scroll(b, p, centre, x - 0.139, r.rise, lod);
            }
            if lod == 2 {
                return;
            }
            let n = if x > 4. && r.rise > 3.32 && seed & 16 != 0 {
                2
            } else {
                1
            };
            let height = (r.rise * 0.194).min(0.69);
            for i in 0..n {
                let at = centre + X * (2 * i + 1 - n) as f32 * 0.71 + Y * (height + 0.327);
                plate(b.f(p.trim), at, 0.524, height + 0.095);
                plate(b.f(0x352333), at + Z * 0.026, 0.393, height);
                plate(b.f(p.trim), at + Z * 0.052, 0.039, height);
                plate(b.f(p.trim), at + Z * 0.052, 0.418, 0.039);
                if n == 1 && lod == 0 {
                    arch(b, at + Y * (height + 0.079), 0.447, 0.26, p.trim);
                }
            }
            if framed {
                for s in [-1., 1.] {
                    let foot = centre + X * (x - 0.123) * s + Z * 0.061;
                    let peak = centre + Y * (r.rise - 0.093) + Z * 0.061;
                    line(b.f(p.beam), foot, peak, 0.093);
                    line(
                        b.f(p.beam),
                        foot.lerp(peak, 0.53),
                        centre + X * 1.21 * s,
                        0.066,
                    );
                }
            } else if !stepped && !scrolls {
                for s in [-1., 1.] {
                    line(
                        b.f(p.trim),
                        centre + X * (x - 0.076) * s,
                        centre + Y * (r.rise - 0.098),
                        0.12,
                    );
                }
            }
            if lod == 0 && seed & 0x80 != 0 {
                for s in [-1., 1.] {
                    let point = vec3(x * s * 0.67, r.rise * 0.33, h.hz * 0.38 * s);
                    b.med(M4::flytt(point).mul(&M4::ry(s * FRAC_PI_2)), |b| {
                        dormer(b, p, r.half.x / r.rise)
                    });
                }
            }
        }
    });
    if lod == 2 {
        return;
    }
    b.vid(Z * h.hz, |b| {
        for level in 1..=h.floors {
            let edge = Y * (level as f32 * STOREY - 0.113) + Z * 0.132;
            let cap = level == h.floors;
            let col = if south && !cap {
                mix(p.lime, p.trim, 121)
            } else {
                p.trim
            };
            if lod == 0 || cap || level == 1 {
                b.f(col).lada(
                    edge,
                    x,
                    if cap { 0.136 } else { 0.084 },
                    if cap { 0.23 } else { 0.145 },
                );
            } else {
                plate(b.f(col), edge, x, 0.078);
            }
            if lod == 0 && (seed & 0x200 != 0 || cap) {
                plate(b.f(p.beam), edge - Y * 0.139 - Z * 0.035, x, 0.039);
            }
        }
        if lod == 0 {
            for s in [-1., 1.] {
                let width = if framed { 0.118 } else { 0.085 };
                let edge = X * s * (x - width) + Z * 0.074;
                plate(b.f(p.trim), edge + Y * y * 0.5, width, y * 0.5);
                if (seed & 256 == 0 || south) && !framed {
                    for i in 0..h.floors * 3 {
                        let corner =
                            edge + Y * (i as f32 * STOREY / 3. + 0.39) + Z * 0.038 - X * s * 0.108;
                        plate(b.f(p.trim), corner, 0.191, 0.136);
                    }
                }
            }
            if !south && !framed {
                let side = if seed & 512 != 0 { 1. } else { -1. };
                let at = vec3((x - 0.121) * side, 0., 0.317);
                b.f(p.beam).mask(BRONS).kon(at, 0.064, 0.067, y, 5);
            }
        }
    });
}

fn roof(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    let (x, z) = (r.half.x, r.half.y);
    let crest = |a: Vec3| {
        if r.kind == RoofKind::Gable {
            vec3(0., r.rise, a.z)
        } else if x > z {
            vec3((x - 0.75 * z) * a.x.signum(), r.rise, 0.)
        } else {
            vec3(0., r.rise, (z - 0.75 * x) * a.z.signum())
        }
    };
    let n = if lod == 0 { 8 } else { 1 };
    let corners = [
        vec3(-x, 0., z),
        vec3(x, 0., z),
        vec3(x, 0., -z),
        vec3(-x, 0., -z),
    ];
    for i in 0..4 {
        let a = corners[i];
        let c = corners[(i + 1) % 4];
        let (u, v) = (crest(a), crest(c));
        if r.kind == RoofKind::Gable && i % 2 == 0 {
            let shift = Z * (h.hz - z) * a.z.signum();
            if i == 2 || !stepped_gable(h) || lod == 2 {
                b.f(p.lime).tri(a + shift, c + shift, u + shift);
            }
            if lod < 2 {
                for e in [a, c] {
                    let thick = Y * 0.128;
                    b.f(p.beam).duk(e - thick, u - thick, u, e);
                    b.f(p.board)
                        .duk(e - thick, u - thick, u - thick + shift, e - thick + shift);
                }
            }
            continue;
        }
        for j in 0..n {
            let lo = j as f32 / n as f32;
            let hi = (j + 1) as f32 / n as f32;
            let tint = if j == 0 && n > 1 {
                mix(p.roof, p.beam, 135)
            } else {
                mix(p.roof, LINEN, (j % 3) * 9)
            };
            b.f(tint)
                .fyr(a.lerp(u, lo), c.lerp(v, lo), c.lerp(v, hi), a.lerp(u, hi));
        }
    }
}

fn scroll(b: &mut B, p: &Pigment, centre: Vec3, x: f32, rise: f32, lod: u8) {
    // The ogee rises clear of the tile plane. Return the coping to the roof.
    let shoulder = [
        (1., 0.035),
        (0.96, 0.18),
        (0.78, 0.267),
        (0.61, 0.423),
        (0.5, 0.602),
        (0.46, 0.782),
        (0.399, 0.936),
        (0.265, 1.027),
        (0.14, 1.062),
        (0., 1.071),
    ];
    for s in [-1., 1.] {
        let mut last = vec3(s * x, 0., 0.);
        for (u, v) in shoulder {
            let a = centre + last - Z * 0.032;
            let c = centre + vec3(x * s * u, v * rise, -0.032);
            b.f(p.lime).duk(a.with_y(0.), a, c, c.with_y(0.));
            b.f(p.trim).duk(a, c, c - Z * 0.375, a - Z * 0.375);
            if lod < 2 {
                line(b.f(p.trim), a + Z * 0.057, c + Z * 0.057, 0.138);
            }
            last = c - centre + Z * 0.032;
        }
    }
}

fn dormer(b: &mut B, p: &Pigment, run: f32) {
    let l = -X * 0.648;
    let r = -l;
    let a = Y * 0.887;
    let peak = Y * 1.34;
    let back = -Z * run;
    b.f(p.lime).fyr(l, r, r + a, l + a);
    b.tri(l + a, r + a, peak);
    for s in [l, r] {
        b.f(p.lime).duk(s, s + a, s + a + back * 0.887, s);
        b.f(p.roof).duk(
            s * 1.16 + a + Z * 0.134,
            s * 1.16 + a + back * 0.887,
            peak + back * 1.34,
            peak + Z * 0.134,
        );
    }
    plate(b.f(p.beam), a * 0.5 + Z * 0.036, 0.439, 0.36);
    plate(b.f(p.trim), a * 0.5 + Z * 0.064, 0.042, 0.372);
}
