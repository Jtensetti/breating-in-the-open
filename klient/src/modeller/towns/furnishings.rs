//! Stock, bedding and tools are built in the local frame of the matching
//! piece of solid furniture. A shelf always faces the room.
use super::*;

pub(super) fn fixture(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    use Tag::*;
    let (x, y, z) = (part.half.x, part.half.y, part.half.z);
    let at = Y * y;
    let seed = h.seed.rotate_left(11)
        ^ (part.centre.x * 17.) as i32 as u32
        ^ ((part.centre.z * 29.) as i32 as u32).rotate_left(7);
    let stripe = match seed % 4 {
        0 => p.trim,
        1 => 0x6a7283,
        2 => 0x9e4735,
        _ => p.dye,
    };
    match part.tag {
        Bed => {
            let mat = 0.135_f32.min(y * 0.68);
            b.f(p.beam).lada(-Y * mat, x, y - mat, z);
            b.f(LINEN)
                .tapp(at - Y * mat * 2., (x, z), (x - 0.058, z - 0.046), mat * 2.);
            b.f(stripe)
                .mask(VAV)
                .lada(at - Y * 0.028 + Z * z * 0.31, x + 0.022, 0.06, z * 0.69);
            let line = at + Z * z * 0.83;
            b.f(LINEN).mask(VAV).lada(line, x + 0.029, 0.045, 0.042);
            let pillow = at - Z * z * 0.67 + X * (if seed & 32 == 0 { 0.06 } else { -0.06 });
            b.f(0xffedcd)
                .mask(VAV)
                .tapp(pillow, (0.34, 0.212), (0.239, 0.142), 0.127);
            if h.kind != Use::Tent {
                b.f(p.board)
                    .lada(-Z * (z - 0.043) + Y * 0.145, x, y + 0.15, 0.048);
            }
        }
        Table | Bench | Seat => {
            b.f(p.board).lada(at - Y * 0.055, x, 0.055, z);
            // The long dimension may be across or along the room.
            for s in [-1., 1.] {
                let v = if x >= z { X * x } else { Z * z };
                let d = if x >= z {
                    (0.059, z * 0.79)
                } else {
                    (x * 0.79, 0.059)
                };
                b.f(p.beam)
                    .lada(v * s * 0.72 - Y * 0.055, d.0, y - 0.055, d.1);
            }
            if part.tag == Seat {
                let royal = h.kind == Use::Palace && y >= 0.3;
                let rise = if royal { 1.33 } else { 0.53 };
                let back = at - Z * (z - 0.037);
                b.f(p.beam).tapp(back, (x, 0.059), (x * 0.85, 0.046), rise);
                if royal {
                    b.f(p.trim)
                        .mask(BRONS)
                        .kon(back + Y * rise, 0.19, 0.02, 0.27, 5);
                    b.f(p.dye)
                        .mask(VAV)
                        .lada(back + Y * 0.62 + Z * 0.054, x * 0.64, 0.55, 0.033);
                    b.f(p.dye).mask(VAV).lada(at, x - 0.07, 0.069, z - 0.08);
                }
            } else if part.tag == Table {
                b.vid(at, |b| table(b, h, p, seed));
            } else if h.kind == Use::Forge {
                // A hammer left on the fitting bench.
                b.f(p.trim).ror(
                    at + vec3(-0.2, 0.041, 0.38),
                    at + vec3(0.13, 0.041, -0.25),
                    0.037,
                    0.034,
                    5,
                );
                b.f(IRON)
                    .lada(at + vec3(0.13, 0.073, -0.25), 0.142, 0.072, 0.066);
            }
        }
        Counter => {
            let above = vec3(-x * 0.5, STOREY - 0.18 - y, 0.);
            pendant(b, p, above);
            let front = Z * (z - 0.048) - Y * 0.081;
            for k in -2..=2 {
                let centre = front + X * (k as f32 * x * 0.409);
                line(
                    b.f(p.beam),
                    centre - Y * (y - 0.09),
                    centre + Y * (y - 0.09),
                    0.041,
                );
            }
            b.f(p.board)
                .lada(-Y * 0.064, x - 0.092, y - 0.064, z - 0.079);
            b.f(p.beam).lada(at - Y * 0.065, x, 0.063, z);
            let runner = X * x * 0.48;
            b.f(stripe)
                .mask(VAV)
                .lada(at - runner, 0.28, 0.021, z + 0.033);
            b.f(stripe).mask(VAV).lada(
                at - runner + Z * (z + 0.025) - Y * 0.25,
                0.282,
                0.25,
                0.022,
            );
            if h.kind == Use::Shop {
                // Two suspended pans and one offset fulcrum.
                let pivot = at + runner + Y * 0.46;
                b.f(BRASS)
                    .mask(BRONS)
                    .kon(at + runner, 0.129, 0.041, 0.48, 5);
                b.lada(pivot, 0.35, 0.029, 0.025);
                for s in [-1., 1.] {
                    let top = pivot + X * s * 0.29;
                    let pan = top - Y * 0.245;
                    b.kon(pan, 0.051, 0.133, 0.055, 6);
                    for t in [-1., 1.] {
                        line(b, top, pan + X * t * 0.129 + Y * 0.055, 0.013);
                    }
                }
            } else {
                b.f(p.trim)
                    .mask(BRONS)
                    .kon(at + runner, 0.135, 0.09, 0.32, 7);
                b.f(LINEN)
                    .kon(at + runner + X * 0.26, 0.074, 0.087, 0.14, 6);
            }
        }
        Shelf => shelf(b, h, p, part.half, seed),
        Stall => {
            for s in [-1., 1.] {
                b.f(p.beam).lada(X * s * (x - 0.087), 0.085, y, z);
                b.f(p.board).lada(Y * y * s * 0.74, x, 0.11, z * 0.74);
            }
            b.f(p.board).ror(
                vec3(-x, -y * 0.74, 0.),
                vec3(x, y * 0.74, 0.),
                0.083,
                0.083,
                4,
            );
        }
        Crate => {
            slab(b.f(p.board), Vec3::ZERO, part.half);
            for s in [-1., 1.] {
                b.f(p.beam)
                    .lada(Y * (y - 0.065) * s, x + 0.042, 0.059, z + 0.043);
                let face = Z * s * (z + 0.043);
                let diag = X * x + Y * (y - 0.11);
                line(b.f(p.beam), face - diag, face + diag, 0.062);
            }
        }
        Trough => {
            b.f(p.beam)
                .tapp(-at, (x - 0.095, z - 0.095), (x, z), 2. * y - 0.11);
            for s in [-1., 1.] {
                b.f(p.board)
                    .lada(at + Z * s * (z - 0.036) - Y * 0.059, x, 0.059, 0.038);
                b.lada(
                    at + X * s * (x - 0.036) - Y * 0.059,
                    0.038,
                    0.059,
                    z - 0.075,
                );
            }
            if h.kind == Use::Barn || (h.kind == Use::Stable && seed & 3 != 0) {
                for j in -1..=1 {
                    b.f(if j == 0 { 0xd4ac46 } else { 0xbd8e3b }).klot(
                        at + Z * z * j as f32 * 0.56,
                        vec3(x * 0.8, 0.21, z * 0.39),
                        0,
                        0.129,
                    );
                }
            } else {
                let centre = at - Y * 0.061;
                let a = X * (x - 0.066);
                let c = Z * (z - 0.066);
                b.f(0x488184).fyr(
                    centre - a + c,
                    centre + a + c,
                    centre + a - c,
                    centre - a - c,
                );
            }
        }
        Anvil => {
            let top = at - Y * 0.36;
            b.f(p.board).kon(-at, 0.309, 0.27, 2. * y - 0.36, 8);
            b.f(IRON).tapp(top, (0.33, 0.246), (0.141, 0.118), 0.096);
            b.tapp(top + Y * 0.095, (0.131, 0.119), (0.212, 0.142), 0.15);
            b.lada(at + X * 0.112 - Y * 0.062, 0.431, 0.062, 0.161);
            b.f(0x6b6166).ror(
                at - X * 0.306 - Y * 0.072,
                at - X * 0.582 - Y * 0.041,
                0.082,
                0.021,
                6,
            );
        }
        Forge | Hearth => {
            if part.tag == Forge {
                // Three plates carry soot up to the flue above the grate.
                b.f(0x513832)
                    .tapp(at, (x * 0.94, z * 0.88), (0.456, 0.42), 0.78);
                b.f(IRON)
                    .tapp(at + Y * 0.776, (0.46, 0.42), (0.38, 0.35), 1.08);
                b.f(BRASS)
                    .mask(BRONS)
                    .lada(at + Y * 0.765, 0.49, 0.049, 0.45);
            }
            b.f(p.stone).lada(-Y * y * 0.56, x, y * 0.44, z);
            b.f(0x382831)
                .lada(Y * y * 0.44 - Z * z * 0.79, x, y * 0.56, z * 0.205);
            for s in [-1., 1.] {
                b.f(p.stone)
                    .lada(X * s * x * 0.84 + Y * y * 0.44, x * 0.16, y * 0.56, z);
                b.f(0x573527).ror(
                    vec3(-x * 0.43, 0., z * s * 0.26),
                    vec3(x * 0.43, 0.02, z * s * 0.09),
                    0.087,
                    0.078,
                    6,
                );
            }
            b.f(p.beam)
                .lada(at - Y * 0.115, x + 0.048, 0.115, z + 0.055);
            b.f(0xbe6431)
                .mask(BRONS)
                .lada(at - Y * 0.064, x + 0.074, 0.032, z + 0.072);
        }
        _ => unreachable!("Expected an interior fixture"),
    }
}

fn table(b: &mut B, h: &Building, p: &Pigment, seed: u32) {
    if matches!(h.kind, Use::Hall | Use::Castle | Use::Tower | Use::Palace)
        || (h.kind == Use::House && seed & 1 == 0)
    {
        // A weighted survey, with a second sheet slipping out underneath.
        b.med(M4::ry((seed % 7) as f32 * 0.062 - 0.16), |b| {
            b.f(LINEN).lada(Y * 0.012, 0.36, 0.012, 0.25);
            b.f(0xefe3ba).lada(Y * 0.026 - X * 0.08, 0.29, 0.013, 0.21);
            b.f(BRASS)
                .mask(BRONS)
                .kon(vec3(-0.28, 0.033, 0.129), 0.072, 0.045, 0.084, 5);
            b.f(IRON)
                .kon(vec3(0.273, 0.021, -0.14), 0.049, 0.046, 0.108, 6);
        });
    } else {
        b.f(p.dye).kon(Vec3::ZERO, 0.086, 0.201, 0.12, 8);
        b.f(0x663425).kon(Y * 0.119, 0.191, 0.164, 0.015, 8);
        for (i, c) in [0xa93724, 0xf29931, 0xb6b551].into_iter().enumerate() {
            let phase = i as f32 * 2.094;
            b.f(c).klot(
                vec3(phase.cos() * 0.094, 0.143, phase.sin() * 0.094),
                Vec3::splat(0.079),
                0,
                0.066,
            );
        }
        b.f(LINEN)
            .kon(vec3(0.35, 0., -0.19), 0.069, 0.080, 0.143, 6);
    }
}

fn shelf(b: &mut B, h: &Building, p: &Pigment, d: Vec3, seed: u32) {
    let (x, y, z) = (d.x, d.y, d.z);
    b.f(mix(p.beam, 0x1f1821, 99))
        .lada(-Z * (z * 0.84), x, y, z * 0.16);
    for s in [-1., 1.] {
        b.f(p.beam).lada(X * s * (x - 0.055), 0.055, y, z);
    }
    let stock = [
        p.dye, 0x73433c, 0x3f6970, p.board, 0x978354, 0x8e613b, 0x75394a,
    ];
    for j in 0..=3 {
        let v = Y * ((y - 0.043) * (j as f32 * 2. / 3. - 1.));
        b.f(p.board).lada(v, x - 0.082, 0.039, z);
        if j == 3 {
            continue;
        }
        let first = seed.rotate_left(9 * j);
        if h.kind == Use::Forge || (h.kind == Use::Shop && first & 1 == 0) {
            for i in -1..=1 {
                let at = v + X * (i as f32 * x * 0.53) + Y * 0.035;
                if h.kind == Use::Forge {
                    b.f(IRON)
                        .tapp(at, (x * 0.138, z * 0.71), (x * 0.086, z * 0.64), 0.157);
                } else {
                    b.f(stock[((first as usize) % 5) + (i + 1) as usize])
                        .kon(at, 0.156, 0.101, 0.27, 5);
                    b.f(p.trim).kon(at + Y * 0.25, 0.112, 0.075, 0.064, 5);
                }
            }
        } else {
            // Different sets of bound registers, with an empty reach on one shelf.
            for i in 0..6 {
                if i == 3 && first & 4 == 0 {
                    continue;
                }
                let h = 0.164 + 0.064 * ((first >> (3 * i)) & 3) as f32;
                let pos = v + X * x * (i as f32 * 0.28 - 0.7) + Y * (h + 0.04);
                let colour = stock[(i + first as usize) % stock.len()];
                b.f(colour).lada(pos, x * 0.131, h, z * 0.79);
                line(
                    b.f(p.trim),
                    pos + Z * (z * 0.81) + Y * h * 0.56 - X * x * 0.11,
                    pos + Z * (z * 0.81) + Y * h * 0.56 + X * x * 0.11,
                    0.018,
                );
            }
        }
    }
}

pub(super) fn pendant(b: &mut B, p: &Pigment, above: Vec3) {
    b.f(IRON).ror(above, above - Y * 0.31, 0.028, 0.027, 4);
    b.f(p.trim)
        .mask(BRONS)
        .kon(above - Y * 0.51, 0.24, 0.045, 0.225, 6);
    b.f(0xffc364)
        .mask(GLOD)
        .kon(above - Y * 0.776, 0.113, 0.164, 0.263, 6);
    b.f(p.beam).kon(above - Y * 0.846, 0.046, 0.16, 0.09, 6);
}

fn surface(b: &mut B, centre: Vec3, dx: f32, dz: f32) {
    let a = X * dx;
    let c = Z * dz;
    b.fyr(
        centre - a + c,
        centre + a + c,
        centre + a - c,
        centre - a - c,
    );
}

pub(super) fn finish(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    use Use::*;
    let d = part.half;
    let face = Y * (d.y + 0.014);
    if part.tag == Tag::Step {
        // A pick-out at each tread lets the risers read from above.
        let colour = if part.centre.z.abs() > h.hz {
            p.stone
        } else {
            mix(p.board, p.lime, 78)
        };
        let side = if part.centre.z.abs() > h.hz {
            part.centre.z.signum()
        } else if h.seed & 16 == 0 {
            1.
        } else {
            -1.
        };
        surface(
            b.f(colour),
            face + Z * (d.z - 0.059) * side,
            d.x - 0.035,
            0.027,
        );
        return;
    }
    if part.centre.z > h.hz {
        return;
    }
    if part.tag == Tag::Floor {
        let n = (d.z / 1.26).round().max(1.) as i32;
        for i in 0..n {
            let at = Z * ((2 * i + 1) as f32 / n as f32 - 1.) * d.z - Y * (d.y + 0.061);
            b.f(p.beam).lada(at, d.x - 0.06, 0.071, 0.104);
        }
        // The loft soffit is visible from below, its top disappears under tiles.
        if part.centre.y + d.y >= h.floors as f32 * STOREY - 0.04 {
            return;
        }
    }
    let masonry = matches!(h.kind, Palace | Hall | Castle | Tower | Dungeon | Forge);
    let wood = mix(p.board, IRON, 94);
    let field = if masonry {
        mix(p.stone, IRON, 87)
    } else {
        wood
    };
    let rows = (d.z * if masonry { 1.73 } else { 3.27 })
        .ceil()
        .clamp(2., 33.) as i32;
    let pitch = d.z / rows as f32;
    for i in 0..rows {
        let j = h.seed.wrapping_add(i as u32 * 149).wrapping_mul(0x9e3779b9);
        let at = face + Z * ((2 * i + 1) as f32 * pitch - d.z);
        let count = if masonry {
            (d.x * 0.89).ceil() as i32
        } else {
            2
        };
        let stride = d.x / count as f32;
        let offset = if i % 2 == 0 {
            0.
        } else if masonry {
            stride
        } else {
            stride * 0.49
        };
        for k in 0..=count {
            let start = (k as f32 * 2. * stride - offset).max(0.);
            let end = ((k + 1) as f32 * 2. * stride - offset).min(2. * d.x);
            if end - start < 0.08 {
                continue;
            }
            let tint = mix(field, p.board, j.rotate_left(k as u32 * 13) % 47);
            surface(
                b.f(tint),
                at + X * ((start + end) * 0.5 - d.x),
                (end - start) * 0.5 - 0.006,
                pitch - 0.005,
            );
        }
    }
    if part.tag != Tag::Base {
        return;
    }
    if matches!(h.kind, Palace | Hall | Inn | Shop | House | Tent) {
        let width = if h.kind == Palace { 1.36 } else { 0.573 };
        let long = if matches!(h.kind, Hall | Palace) {
            h.hz - 1.11
        } else {
            h.hz * 0.407
        };
        let at = face + Y * 0.02 + Z * (h.hz - long - 0.635);
        let col = if h.kind == House {
            mix(p.dye, p.board, 96)
        } else {
            p.dye
        };
        surface(b.f(col).mask(VAV), at, width, long);
        for s in [-1., 1.] {
            let side = at + X * s * (width - 0.099) + Y * 0.009;
            surface(b.f(p.trim).mask(VAV), side, 0.027, long - 0.041);
            let border = at + Z * s * (long - 0.15) + Y * 0.009;
            surface(b, border, width - 0.068, 0.036);
        }
        let m = at + Y * 0.014;
        let a = X * width * 0.46;
        b.f(p.trim)
            .mask(VAV)
            .fyr(m - a, m + Z * 0.64, m + a, m - Z * 0.64);
        b.f(col).mask(VAV).fyr(
            m - a * 0.51 + Y * 0.006,
            m + Z * 0.38 + Y * 0.006,
            m + a * 0.51 + Y * 0.006,
            m - Z * 0.38 + Y * 0.006,
        );
    }
    if h.kind == Forge {
        // An empty slot in the rack matches the hammer on the bench.
        let at = Y * (d.y + 2.071) - Z * (h.hz - 0.361);
        b.f(p.beam).lada(at, 1.67, 0.118, 0.097);
        for i in 0..6 {
            let eye = at + X * (i as f32 - 2.5) * 0.53;
            b.f(BRASS)
                .mask(BRONS)
                .ror(eye, eye + Z * 0.27, 0.039, 0.047, 4);
            if i == 2 {
                continue;
            }
            let start = eye + Z * 0.218;
            let grip = start - Y * (0.66 + i as f32 * 0.073);
            if i % 2 == 0 {
                for s in [-1., 1.] {
                    line(
                        b.f(IRON),
                        start + X * 0.087 * s,
                        grip - X * 0.121 * s,
                        0.039,
                    );
                }
            } else {
                b.f(p.board).ror(grip, start, 0.058, 0.042, 5);
                b.f(IRON).lada(start + Y * 0.105, 0.158, 0.104, 0.108);
            }
        }
        pendant(b, p, Y * (d.y + 3.22) - Z * h.hz * 0.62);
    }
}
