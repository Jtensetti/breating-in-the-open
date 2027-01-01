//! Ovenbird's light shops. Projecting cabinets face both directions along
//! the lane, with a matching maker's seal on the canopy above the shop.
use super::rows::plate;
use super::*;

pub(super) const NEON: f32 = 13.;
const INK: u32 = 0x1b1729;
const WARM: u32 = 0xffd686;
const PAPER: u32 = 0xffecd3;
// Lamp light through painted glass: warm first, and never a raw primary.
const LIGHTS: [u32; 9] = [
    0xe24a55, 0x5cc9c6, 0xe8789f, 0xf09a4c, 0xf5cd68, 0x7ea9dc, 0x77cfa6, 0xbd79c4, 0xe86c45,
];
fn ink(seed: u32) -> u32 {
    LIGHTS[(seed as usize) % LIGHTS.len()]
}
pub(super) fn paint(seed: u32) -> Pigment {
    let lime =
        [0x675965, 0x35384e, 0x2b4d59, 0x624b56, 0x575778, 0x385065][(seed >> 13) as usize % 6];
    let dye = ink(seed);
    let trim = if dye == LIGHTS[1] || seed & 4 == 0 {
        0xe86050
    } else {
        0x74cdd6
    };
    let stone = mix(lime, INK, 151);
    Pigment {
        lime,
        stone,
        dye,
        trim,
        board: 0x76505a,
        beam: INK,
        roof: 0x384051,
    }
}

pub(super) fn light(b: &mut B, p: &Pigment, part: Part, seed: u32, lod: u8) {
    let (x, y) = (part.half.x, part.half.y);
    let shop = part.centre.y < STOREY;
    let offset = Z * 0.077;
    let variant =
        seed.rotate_left((part.centre.y * 4.) as u32) ^ (part.centre.x * 5.) as i32 as u32;
    let bulb = if variant & 3 == 0 { p.trim } else { WARM };
    let crown = Y * (y + 0.071) + offset;
    plate(b.f(INK), crown, x + 0.134, 0.102);
    if lod != 0 {
        if variant & 4 != 0 {
            plate(b.f(bulb).mask(NEON), crown + Z * 0.041, x, 0.067);
        }
        return;
    }
    let base = offset - Y * (y + 0.056);
    b.f(mix(p.lime, INK, 121))
        .lada(base, x + 0.149, 0.082, 0.131);
    for s in [-1., 1.] {
        plate(b.f(INK), offset + X * s * (x + 0.069), 0.077, y);
    }
    let u = X * x;
    // The light strip and its hood extend inside the opening too.
    let hood = Y * (y - 0.108);
    b.f(bulb).mask(if shop { NEON } else { GLOD }).duk(
        hood - u + Z * 0.084,
        hood + u + Z * 0.084,
        hood + u - Z * 0.32,
        hood - u - Z * 0.32,
    );
    if shop {
        let shade = if variant & 1 == 0 { p.dye } else { WARM };
        let hanging = crown + Z * 0.097 - Y * 0.364;
        for i in -1..=1 {
            let at = hanging + X * x * 0.642 * i as f32;
            let a = X * x * 0.306;
            let v = Y * 0.363;
            b.f(mix(shade, INK, 138))
                .mask(VAV)
                .duk(at - a - v, at + a - v, at + a + v, at - a + v);
            glyph(
                b,
                at + Z * 0.037,
                0.218,
                variant.wrapping_add(i as u32),
                PAPER,
            );
        }
        // Stock on the sill: stacked takeaway boxes and a tray of
        // glowing bottled cordials break up the view from street level.
        let ledge = base + Y * 0.095;
        b.f(INK).lada(ledge, x + 0.052, 0.043, 0.217);
        for i in -1..=1 {
            let at = ledge + X * x * 0.48 * i as f32 + Y * 0.041;
            let col = [p.dye, 0xe88239, p.trim][(i + 1) as usize];
            if variant & 4 == 0 {
                let height = 0.077 + ((variant.rotate_left((i + 2) as u32)) % 3) as f32 * 0.04;
                b.f(mix(col, INK, 108))
                    .lada(at + Y * height, 0.183, height, 0.161);
                plate(
                    b.f(col).mask(NEON),
                    at + Y * height + Z * 0.175,
                    0.122,
                    0.037,
                );
            } else {
                b.f(mix(col, INK, 88))
                    .tapp(at, (0.096, 0.082), (0.059, 0.054), 0.344);
                b.f(PAPER).lada(at + Y * 0.373, 0.058, 0.038, 0.057);
                plate(
                    b.f(col).mask(NEON),
                    at + Y * 0.166 + Z * 0.085,
                    0.081,
                    0.076,
                );
            }
        }
        // A strip menu with changing colour blocks, below the sill.
        for i in -2..=2 {
            let at = base + X * x * 0.395 * i as f32 - Y * 0.248;
            let hue = if i == -2 || i == 2 { p.trim } else { shade };
            plate(b.f(INK), at, x * 0.193, 0.165);
            plate(b.f(hue).mask(NEON), at + Z * 0.043, x * 0.168, 0.107);
        }
    } else {
        for s in [-1., 1.] {
            let bar = X * (x * 0.35 * s);
            b.f(INK).duk(
                bar - X * 0.029 - Y * y,
                bar + X * 0.029 - Y * y,
                bar + X * 0.029 + Y * y,
                bar - X * 0.029 + Y * y,
            );
        }
        if variant & 3 == 1 {
            let at = base + Y * 0.31 + Z * 0.18;
            b.f(INK).lada(at, x + 0.073, 0.048, 0.042);
            for s in [-1., 1.] {
                plate(b.f(INK), at + X * x * s - Y * 0.171, 0.038, 0.192);
            }
        }
    }
}

fn letter(key: u32, i: u32) -> u32 {
    // Each shop draws from its own seven-character repertoire.
    let low = ((key >> 8) % 7 + i * (1 + (key >> 4) % 6)) % 7;
    low + 7 * ((key ^ i) & 1)
}

/// A sign painter's own alphabet. Each pair of digits locates the pen
/// in a five-by-five square. A new string starts a fresh brush stroke.
fn glyph(b: &mut B, at: Vec3, r: f32, key: u32, col: u32) {
    let strokes: &[&[u8]] = match key % 14 {
        0 => &[&[24, 3, 41, 20, 24], &[12, 32]],
        1 => &[&[3, 43], &[14, 10, 31], &[34, 32, 12]],
        2 => &[&[4, 14, 1], &[33, 12, 30, 44], &[2, 42]],
        3 => &[&[4, 40], &[44, 0], &[2, 42], &[24, 20]],
        4 => &[&[13, 23, 2, 42, 30], &[24, 44], &[12, 20]],
        5 => &[&[4, 44, 41, 1, 4], &[23, 20], &[12, 32]],
        6 => &[&[3, 33, 1], &[24, 20, 40], &[42, 21]],
        7 => &[&[2, 24, 42], &[3, 43], &[11, 31, 20]],
        8 => &[&[4, 14, 0], &[24, 20], &[44, 42, 22, 40]],
        9 => &[&[12, 24, 32, 12], &[1, 41], &[22, 20]],
        10 => &[&[4, 43, 12, 10], &[1, 41], &[33, 30]],
        11 => &[&[0, 14, 24, 31, 43], &[3, 42], &[21, 40]],
        12 => &[&[4, 0, 20], &[3, 43, 42, 22, 20, 40]],
        _ => &[&[2, 14, 20, 34, 41], &[3, 43], &[1, 31]],
    };
    let point = |i: u8| at + vec3((i / 10) as f32 - 2., (i % 10) as f32 - 2., 0.) * r * 0.5;
    b.f(col);
    if col != INK {
        b.mask(NEON);
    }
    for stroke in strokes {
        for pair in stroke.windows(2) {
            let a = point(pair[0]);
            let c = point(pair[1]);
            let d = (c - a).normalize() * r * 0.069;
            line(b, a - d, c + d, r * 0.104);
        }
    }
}

fn seal(b: &mut B, at: Vec3, r: f32, key: u32, col: u32) {
    let v = |x, y| at + vec3(x, y, 0.) * r;
    b.f(col).mask(NEON);
    match key % 5 {
        // Sailfish, noodle bowl, a paper crane, ferry or a jeweller's cut.
        0 => {
            b.fyr(v(-0.74, 0.), v(0.13, -0.51), v(1., 0.07), v(0.09, 0.62));
            b.tri(v(-1., -0.57), v(-0.51, 0.), v(-1., 0.57));
            plate(b.f(INK), v(0.43, 0.16) + Z * 0.024, r * 0.104, r * 0.097);
        }
        1 => {
            b.fyr(
                v(-0.94, 0.07),
                v(-0.41, -0.71),
                v(0.41, -0.71),
                v(0.94, 0.07),
            );
            line(b, v(-0.49, -0.87), v(0.49, -0.87), r * 0.084);
            for s in [-1., 1.] {
                line(b, v(0.16 * s, 0.17), v(0.37 * s, 0.87), r * 0.069);
            }
        }
        2 => {
            b.tri(v(-1., 0.65), v(-0.09, -0.51), v(0.37, -0.29));
            b.tri(v(-0.13, -0.48), v(0.42, -0.33), v(0.78, 0.61));
            b.tri(v(0.42, -0.27), v(0.97, 0.15), v(0.71, 0.27));
            b.f(WARM)
                .mask(NEON)
                .tri(v(-0.42, 0.92), v(0.19, 0.097), v(0.41, 0.46));
        }
        3 => {
            b.fyr(
                v(-1., -0.27),
                v(-0.56, -0.71),
                v(0.52, -0.71),
                v(0.97, -0.27),
            );
            b.tri(v(-0.11, 0.92), v(-0.14, -0.17), v(0.81, -0.17));
            b.f(WARM)
                .mask(NEON)
                .tri(v(-0.85, -0.17), v(-0.24, -0.17), v(-0.21, 0.61));
        }
        _ => {
            for s in [-1., 1.] {
                line(b, v(-s, 0.23), v(0., -0.86), r * 0.106);
                line(b, v(s, 0.23), v(0.55 * s, 0.78), r * 0.106);
                line(b, v(s * 0.41, 0.23), v(0., -0.86), r * 0.07);
            }
            line(b, v(-0.54, 0.78), v(0.54, 0.78), r * 0.086);
            line(b, v(-1., 0.23), v(1., 0.23), r * 0.086);
        }
    }
}

pub(super) fn entry(b: &mut B, h: &Building, p: &Pigment, d: Vec3, seed: u32, lod: u8) {
    let width = h.hx - 0.139;
    let projection = 0.225 + ((seed >> 10) % 7) as f32 * 0.062;
    let root = Y * (3.13 - d.y);
    let face = root + Z * (projection * 2. + 0.045);
    let lit = seed & 1 != 0;
    let title = if lit { INK } else { PAPER };
    let font = if lit { INK } else { p.dye };
    b.f(p.beam)
        .lada(root + Z * projection, width, 0.42, projection);
    plate(
        b.f(if lit { p.dye } else { p.stone })
            .mask(if lit { NEON } else { 0. }),
        face,
        width - 0.12,
        0.352,
    );
    for s in [-1., 1.] {
        plate(b.f(p.trim).mask(NEON), face + Y * 0.414 * s, width, 0.037);
    }
    if lod != 0 {
        return;
    }
    let rail = Y * (d.y + 0.026) + Z * 0.124;
    b.f(mix(p.lime, 0xc0adbb, 108))
        .lada(rail, d.x + 0.191, 0.114, 0.094);
    for j in -1..=1 {
        plate(
            b.f(INK),
            rail + Y * j as f32 * 0.079 + Z * 0.109,
            d.x,
            0.015,
        );
    }
    let letters = if seed & 128 == 0 || width < 3.92 {
        3
    } else {
        5
    };
    let label = face + Z * 0.048;
    for i in 0..letters {
        let at = label + X * (2. * i as f32 + 1. - letters as f32) * 0.404;
        glyph(b, at, 0.263, letter(seed, i), font);
    }
    for s in [-1., 1.] {
        let at = label + X * width * 0.801 * s;
        plate(b.f(INK), at, 0.451, 0.344);
        seal(b, at + Z * 0.042, 0.352, seed, p.trim);
        let edge = label + X * width * 0.587 * s;
        plate(
            b.f(title).mask(if lit { 0. } else { NEON }),
            edge,
            0.177,
            0.041,
        );
        let underside = root - Y * 0.429 + Z * projection + X * s * width * 0.512;
        let a = X * width * 0.39;
        b.f(WARM).mask(NEON).fyr(
            underside - a,
            underside + a,
            underside + a + Z * 0.113,
            underside - a + Z * 0.113,
        );
        if seed & 0xc000 == 0 || (s < 0. && seed & 0x400 == 0) {
            continue;
        }
        let at = face - Y * 0.415 + X * (width - 0.563) * s - Z * 0.246;
        paper_lamp(
            b,
            at,
            if s < 0. || seed & 16 != 0 {
                p.dye
            } else {
                WARM
            },
        );
    }
}

pub(super) fn paper_lamp(b: &mut B, at: Vec3, col: u32) {
    let foot = at - Y * 0.67;
    b.f(INK).lada(at - Y * 0.362, 0.102, 0.386, 0.098);
    let bottom = foot + Y * 0.196;
    let shoulder = at - Y * 0.226;
    for (a, c, r, t) in [
        (foot, bottom, 0.11, 0.218),
        (bottom, shoulder, 0.218, 0.214),
        (shoulder, at - Y * 0.061, 0.214, 0.117),
    ] {
        for j in 0..6 {
            let radial = |i: i32| {
                let phase = i as f32 * std::f32::consts::FRAC_PI_3;
                vec3(phase.cos(), 0., phase.sin())
            };
            let u = radial(j);
            let v = radial(j + 1);
            b.f(col)
                .mask(GLOD)
                .fyr(a + u * r, c + u * t, c + v * t, a + v * r);
        }
    }
}

pub(super) fn street(b: &mut B, h: &Building, p: &Pigment, r: Roof, seed: u32, lod: u8) {
    let top = r.centre.y;
    let x = h.hx;
    b.f(p.roof)
        .lada(r.centre + Y * r.rise * 0.5, x, r.rise * 0.5, h.hz);
    if lod == 2 {
        return;
    }
    b.vid(Z * h.hz, |b| {
        let hanging = if seed & 64 == 0 { -1. } else { 1. };
        let mast = (x - 0.303) * hanging;
        let spare = -(x - 0.749) * hanging;
        let front = Z * 0.094;
        for i in 1..=h.floors {
            let edge = front + Y * (STOREY * i as f32 - 0.16);
            plate(b.f(p.stone), edge, x, 0.146);
            if i >= 2 && seed.rotate_left(i as u32 * 7) & 1 != 0 {
                plate(
                    b.f(ink(seed.rotate_left(i as u32))).mask(NEON),
                    edge + Z * 0.043,
                    x - 0.107,
                    0.04,
                );
            }
        }
        // One large projecting cabinet, a second tenant above, and a
        // narrow opposite blade angled towards the door.
        let width = 0.447 + (seed % 5) as f32 * 0.068;
        let low = 3.78 + (seed.rotate_left(8) % 3) as f32 * 0.42;
        let high = (low + 4.4 + (seed % 6) as f32 * 0.836).min(top - 0.71);
        let key = seed.rotate_left(15);
        cabinet(
            b,
            vec3(mast, low, 0.408 + width),
            width,
            high - low,
            seed,
            lod,
        );
        if top - high > 2.65 && key & 32 != 0 {
            cabinet(
                b,
                vec3(mast, high + 0.345, width + 0.34),
                width * 0.78,
                (top - high - 0.658).min(6.7),
                seed.rotate_right(6),
                lod,
            );
        }
        let base = if seed & 128 == 0 {
            3.976
        } else {
            (top * 0.49).max(4.41)
        };
        if key & 64 != 0 {
            cabinet(
                b,
                vec3(spare, base, 0.968),
                0.474,
                (top - base - 0.139).min(5.762),
                key,
                lod,
            );
        } else if lod == 0 {
            let at = vec3(spare, base + 0.508, 1.04);
            b.f(INK).lada(at - Z * 0.56, 0.067, 0.044, 0.51);
            b.f(INK)
                .ror(at - X * 0.109, at + X * 0.109, 0.629, 0.629, 12);
            for s in [-1., 1.] {
                b.med(
                    M4::flytt(at + X * s * 0.127).mul(&M4::ry(s * FRAC_PI_2)),
                    |b| {
                        seal(b, Vec3::ZERO, 0.451, key, ink(key));
                        for i in 0..12 {
                            let q = |j: i32| {
                                let a = j as f32 * std::f32::consts::FRAC_PI_6;
                                vec3(a.cos() * 0.551, a.sin() * 0.551, 0.)
                            };
                            line(b.f(p.trim).mask(NEON), q(i), q(i + 1), 0.025);
                        }
                    },
                );
            }
        }
        // A wall-mounted fascia advertising the rooms above the store.
        let y = if seed & 128 == 0 && !karna::varld::towns::spans::door(h, 2) {
            6.702
        } else {
            top - 0.172
        };
        let panel = vec3(-hanging * x * 0.109, y, 0.32);
        let half = x * 0.589;
        let hue = ink(key);
        b.f(INK).lada(panel, half, 0.494, 0.237);
        let at = panel + Z * 0.261;
        plate(b.f(hue).mask(NEON), at, half - 0.061, 0.417);
        if lod == 0 {
            for j in 0..4 {
                let v = at + Z * 0.041 + X * ((j as f32 - 1.5) * half * 0.48);
                glyph(b, v, 0.307, letter(key, j), INK);
            }
            for s in [-1., 1.] {
                let at = X * s * (x - 0.143) + Y * (top * 0.5) + Z * 0.116;
                b.f(INK).lada(at, 0.106, top * 0.5, 0.135);
                plate(
                    b.f(if s < 0. { p.trim } else { p.dye }).mask(NEON),
                    at + Z * 0.152,
                    0.034,
                    top * 0.5,
                );
            }
            if !karna::varld::towns::spans::door(h, 2) {
                wires(b, x, top, seed);
            }
            if key & 8 != 0 {
                // Pavement-level illustrated specials board.
                let at = vec3(-hanging * (x - 0.59), 0.808, 0.491);
                b.f(INK).lada(at, 0.378, 0.809, 0.127);
                for i in 0..3 {
                    let pos = at + Y * (i as f32 - 1.) * 0.475 + Z * 0.151;
                    plate(b.f(mix(p.dye, INK, 172)), pos, 0.317, 0.209);
                    seal(
                        b,
                        pos + Z * 0.041,
                        0.208,
                        key.wrapping_add(i),
                        if i == 1 { p.trim } else { PAPER },
                    );
                }
            }
        }
    });
}

fn cabinet(b: &mut B, at: Vec3, w: f32, height: f32, key: u32, lod: u8) {
    let y = height * 0.5;
    let c = at + Y * y;
    let hue = ink(key);
    let glow = key & 4 == 0;
    let face = if glow { hue } else { INK };
    let col = if glow { INK } else { hue };
    for s in [-1., 1.] {
        let reach = (at.z - w + 0.12) * 0.5;
        let arm = c + Y * s * (y - 0.371) - Z * (at.z - reach);
        b.f(INK).lada(arm, 0.117, 0.083, reach);
    }
    b.f(INK).lada(c, 0.151, y, w);
    plate(b.f(hue).mask(NEON), c + Z * (w + 0.024), 0.062, y - 0.066);
    for s in [-1., 1.] {
        b.med(
            M4::flytt(c + X * 0.18 * s).mul(&M4::ry(s * FRAC_PI_2)),
            |b| {
                plate(
                    b.f(face).mask(if glow { NEON } else { 0. }),
                    Vec3::ZERO,
                    w - 0.043,
                    y - 0.073,
                );
                if lod != 0 {
                    if !glow {
                        plate(b.f(hue).mask(NEON), Z * 0.041, w * 0.57, y - 0.26);
                    }
                    return;
                }
                if !glow {
                    for side in [-1., 1.] {
                        plate(
                            b.f(hue).mask(NEON),
                            X * side * (w - 0.079) + Z * 0.033,
                            0.034,
                            y - 0.085,
                        );
                    }
                }
                let n = ((height / (1.91 * w)).round() as u32).clamp(2, 7);
                let cell = (height - 0.229) / n as f32;
                let radius = (cell * 0.388).min(w * 0.714);
                for i in 0..n {
                    let at = Y * (y - 0.11 - cell * (i as f32 + 0.5)) + Z * 0.053;
                    if i == 0 {
                        plate(b.f(INK), at, w - 0.118, cell * 0.471);
                        seal(
                            b,
                            at + Z * 0.039,
                            radius,
                            key,
                            if glow { PAPER } else { hue },
                        );
                    } else {
                        glyph(b, at, radius, letter(key, i), col);
                    }
                }
            },
        );
    }
}

fn wires(b: &mut B, x: f32, top: f32, seed: u32) {
    // All endpoints tie back to this plot. A dip and a separate return
    // cable clear both the pavement and the projecting boards.
    for i in 0..2 {
        let high = (5.607 + (seed.rotate_left(i * 4) % 5) as f32 * 0.791)
            .min(top - 0.39 - i as f32 * 0.26);
        let sag = 0.31 + (seed.rotate_right(i * 4) % 5) as f32 * 0.134;
        let path = |j: i32| {
            let u = j as f32 / 4. - 1.;
            vec3(
                (x - 0.141) * u,
                high - sag * (1. - u * u),
                0.282 + 0.051 * (1. - u * u),
            )
        };
        b.f(0x171420);
        for j in 0..8 {
            let (a, c) = (path(j), path(j + 1));
            b.duk(a - Y * 0.024, c - Y * 0.024, c + Y * 0.024, a + Y * 0.024);
            b.duk(a - Z * 0.021, c - Z * 0.021, c + Z * 0.021, a + Z * 0.021);
        }
    }
}
