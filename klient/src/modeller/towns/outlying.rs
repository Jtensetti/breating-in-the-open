//! Evidence of everyday use on the new survey. Keep fittings within the
//! eaves and on solid spandrels, even when looking out from the stairs.
mod stead;
use super::rows::plate;
use super::*;
use karna::varld::towns::{RoomUse, room_use};

pub(super) fn draw(b: &mut B, h: &Building, lod: u8) {
    let mut p = paints(h);
    stead::colours(h, &mut p);
    let top = h.floors as f32 * STOREY;
    let original = b.ton;
    b.ton = 0.034;
    if lod != 0 {
        let half = (top + h.foundation) * 0.5;
        b.f(p.lime).lada(Y * (top - half), h.hx, half, h.hz);
    }
    let mut flue = None;
    if lod < 2 {
        parts(h, |part| {
            use Tag::*;
            let at = part.centre;
            let d = part.half;
            if matches!(part.tag, Hearth | Forge) {
                flue = Some(at);
            }
            if part.tag == Roof
                || (lod == 1
                    && !matches!(part.tag, Window | Door)
                    && !(part.tag == Step && at.z > h.hz)
                    && !(part.tag == Wall && at.y > top))
            {
                return;
            }
            let frame = M4::flytt(at).mul(&M4::ry(part.yaw));
            b.med(frame, |b| match part.tag {
                Wall if d.z < 0.15
                    && at.y < top
                    && (at.x.abs() + d.z > h.hx - 0.04 || at.z.abs() + d.z > h.hz - 0.04) =>
                {
                    panel(b, h, &p, part)
                }
                Wall | Beam | Door | Step | Rail => component(b, h, &p, part, lod),
                Window => window(b, h, &p, part, lod),
                Post if d.x < 0.08 => rows::flight(b, h, &p, part),
                Post => slab(b.f(p.beam), Vec3::ZERO, d),
                Floor => slab(b.f(p.board), Vec3::ZERO, d),
                Base => {
                    slab(b.f(p.stone), Vec3::ZERO, d);
                    // A woven runner in the passage to the far bay.
                    let at = vec3(0., d.y + 0.024, h.hz * 0.46);
                    let long = Z * h.hz * 0.38;
                    let edge = X * 0.68;
                    b.f(p.dye).mask(VAV).fyr(
                        at - edge + long,
                        at + edge + long,
                        at + edge - long,
                        at - edge - long,
                    );
                    for side in [-1., 1.] {
                        let m = at + vec3(side * 0.56, 0.02, 0.);
                        let cut = X * 0.043;
                        b.f(p.trim).mask(VAV).fyr(
                            m - cut + long,
                            m + cut + long,
                            m + cut - long,
                            m - cut - long,
                        );
                    }
                }
                _ => fixture(b, h, &p, part),
            });
        });
        // The beam line follows each real slab. Broad bands let the
        // lighter, later storeys read across a court as well as close up.
        for face in 0..4 {
            let (w, depth) = if face % 2 == 0 {
                (h.hx, h.hz)
            } else {
                (h.hz, h.hx)
            };
            b.med(M4::ry(face as f32 * FRAC_PI_2), |b| {
                for level in 1..=h.floors {
                    let mid = vec3(0., STOREY * level as f32 - 0.105, depth + 0.093);
                    if lod == 0 && level < h.floors {
                        b.f(p.beam).lada(mid + Z * 0.02, w + 0.24, 0.128, 0.16);
                    } else {
                        plate(b.f(p.beam), mid, w, 0.103);
                    }
                    if lod == 0 && (face == 0 || level == h.floors) {
                        plate(
                            b.f(if h.kind == Use::Hall { p.trim } else { p.board }),
                            mid + vec3(0., 0.055, if level < h.floors { 0.19 } else { 0.04 }),
                            w,
                            0.038,
                        );
                    }
                }
            });
        }
        relief::draw(b, h, &p, lod);
        fittings(b, h, &p, lod);
    }
    roofs(h, |r| {
        if let Some(at) = flue {
            skyline::chimney(b, h, &p, r, at, lod);
        }
        b.under_sky(|b| {
            b.vid(r.centre, |b| skyline::cover(b, h, &p, r, lod));
            stead::draw(b, h, &p, r, lod);
        });
    });
    b.ton = original;
}

// A length of dressed stone, a later addition in local plaster, then
// the last pale lift. Only solid piers are broad enough to take a brace.
fn panel(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    let c = part.centre;
    let d = part.half;
    let level = (c.y / STOREY) as u8;
    let rebuilt = h.floors > 1 && (h.seed & 32 != 0 || h.kind != Use::House);
    let colour = if level == 0 && rebuilt {
        mix(p.stone, p.lime, 78)
    } else if level > 0 && level + 1 == h.floors && rebuilt {
        mix(p.lime, LINEN, 90)
    } else {
        p.lime
    };
    plate(b.f(colour), Z * d.z, d.x, d.y);
    plate(b.f(mix(p.lime, p.beam, 104)), -Z * d.z, d.x, -d.y);
    // End returns are visible where the side wall terminates against the long face.
    if c.z.abs() + d.z > h.hz - 0.04 {
        for sign in [-1., 1.] {
            let end = X * d.x * sign;
            if (c.x + end.x * part.yaw.cos()).abs() > h.hx - 0.04 {
                let out = Z * sign * d.z;
                let up = Y * d.y;
                b.f(colour).fyr(
                    end + out - up,
                    end - out - up,
                    end - out + up,
                    end + out + up,
                );
            }
        }
    }
    if d.y < 1.46 {
        return;
    }
    let root = Z * (d.z + 0.052);
    let up = Y * (d.y - 0.129);
    if h.kind == Use::Hall {
        let w = d.x.min(0.183);
        plate(b.f(p.stone), root, w, up.y);
        for sign in [-1., 1.] {
            plate(
                b.f(p.trim),
                root + up * sign * 0.92 + Z * 0.04,
                w * 1.35,
                0.095,
            );
        }
    } else if matches!(
        h.style,
        Style::Timber | Style::Frost | Style::Slate | Style::Sail
    ) {
        plate(b.f(p.beam), root, 0.081, up.y);
        let bay = h.seed.rotate_left(5 * level as u32 % 32) ^ ((c.x * 5. + c.z * 9.) as i32 as u32);
        if d.x > 0.48 && bay & 3 != 0 {
            let lean = if ((c.x + c.z * 0.1) > 0.) == (bay & 4 == 0) {
                1.
            } else {
                -1.
            };
            let arm = X * (d.x - 0.09) * lean;
            let a = root + Z * 0.042;
            if bay & 8 == 0 {
                for sign in [-1., 1.] {
                    line(b.f(p.board), a - Y * 0.117, a + up + arm * sign, 0.068);
                }
            } else {
                line(b.f(p.board), a - up - arm, a + up + arm, 0.066);
            }
        }
    }
    // One maker's board on the outermost solid pier. It belongs to the
    // actual ground-floor tenant, even when the upstairs trade is different.
    if level == 0
        && h.kind != Use::House
        && c.z > h.hz - 0.25
        && (h.hx - c.x.abs() - d.x).abs() < 0.04
        && (c.x > 0.) == (h.seed & 8 == 0)
    {
        b.vid(root + vec3(0., 0.22, 0.111), |b| {
            let scale = (d.x - 0.054).clamp(0.10, 0.42);
            b.med(
                M4 {
                    x: X * scale,
                    y: Y * scale,
                    ..M4::ETT
                },
                |b| maker(b, room_use(h, 0), p),
            );
        });
    }
}

fn maker(b: &mut B, job: RoomUse, p: &Pigment) {
    use RoomUse::*;
    b.f(p.beam).lada(-Z * 0.066, 0.99, 1.63, 0.107);
    plate(b.f(p.dye), Z * 0.077, 0.835, 1.48);
    let at = Z * 0.112;
    b.f(p.trim).mask(BRONS);
    match job {
        Bakery | SeedStore => {
            line(b, at - Y * 0.92, at + Y * 0.84, 0.074);
            for j in -1..=1 {
                let v = at + Y * (j as f32 * 0.51 - 0.17);
                for s in [-1., 1.] {
                    let mid = v + Y * 0.165;
                    b.tri(
                        mid - Y * (s * 0.165),
                        v + vec3(s * 0.56, 0.49, 0.),
                        mid + Y * (s * 0.165),
                    );
                }
            }
        }
        NetLoft | Laundry | WoolHouse => {
            for n in [-0.62, 0., 0.62] {
                let v = at + Y * n;
                line(b, v - X * 0.66, v + Y * 0.26, 0.113);
                line(b, v + Y * 0.26, v + X * 0.66, 0.113);
            }
        }
        Cooperage | Dairy | CiderPress => {
            b.fyr(
                at - vec3(0.43, 0.88, 0.),
                at + vec3(0.43, -0.88, 0.),
                at + vec3(0.64, 0.54, 0.),
                at + vec3(-0.64, 0.54, 0.),
            );
            plate(b, at + Y * 0.83, 0.54, 0.118);
            plate(b.f(p.beam), at - Y * 0.16 + Z * 0.036, 0.63, 0.114);
        }
        Smithy => {
            b.fyr(
                at - vec3(0.21, 0.05, 0.),
                at + vec3(0.21, -0.05, 0.),
                at + vec3(0.75, 0.58, 0.),
                at + vec3(-0.75, 0.58, 0.),
            );
            plate(b, at - Y * 0.31, 0.182, 0.29);
            plate(b, at - Y * 0.71, 0.62, 0.126);
        }
        Market | CountingHouse | Archive => {
            line(b, at - Y * 0.73, at + Y * 0.93, 0.078);
            plate(b, at + Y * 0.46, 0.71, 0.092);
            for s in [-1., 1.] {
                let tip = at + X * 0.48 * s;
                line(b, tip - Y * 0.26, tip + Y * 0.43, 0.05);
                b.tri(
                    tip - Y * 0.62,
                    tip + vec3(0.32, -0.24, 0.),
                    tip + vec3(-0.32, -0.24, 0.),
                );
            }
        }
        // An open book, a lantern, a bowl, three pipes and a flame.
        School => {
            for s in [-1., 1.] {
                let (spine, edge) = (at - Y * 0.42, at + vec3(s * 0.68, -0.2, 0.));
                b.fyr(spine, edge, edge + Y * 0.94, spine + Y * 0.94);
            }
            line(b.f(p.beam), at - Y * 0.46, at + Y * 0.56, 0.05);
        }
        Watch => {
            plate(b, at - Y * 0.1, 0.34, 0.46);
            plate(b, at + Y * 0.53, 0.48, 0.1);
            plate(b, at - Y * 0.68, 0.48, 0.1);
            line(b, at + Y * 0.62, at + Y * 1.04, 0.06);
            plate(b.f(p.dye), at - Y * 0.1 + Z * 0.036, 0.17, 0.3);
        }
        Kitchen => {
            b.fyr(
                at - vec3(0.34, 0.72, 0.),
                at + vec3(0.34, -0.72, 0.),
                at + vec3(0.72, -0.02, 0.),
                at + vec3(-0.72, -0.02, 0.),
            );
            for n in [-0.36, 0., 0.36] {
                let v = at + vec3(n, 0.18, 0.);
                line(b, v, v + vec3(0.13, 0.3, 0.), 0.07);
                line(b, v + vec3(0.13, 0.3, 0.), v + Y * 0.6, 0.07);
            }
        }
        SongHouse => {
            for (n, tall) in [(-0.46, 0.92), (0., 0.62), (0.46, 0.34)] {
                line(b, at + vec3(n, -0.74, 0.), at + vec3(n, tall, 0.), 0.17);
            }
            plate(b, at - Y * 0.3, 0.72, 0.08);
        }
        WakeHouse => {
            b.tri(at + Y * 0.95, at - vec3(0.44, 0.12, 0.), at + vec3(0.44, -0.12, 0.));
            b.tri(at - Y * 0.52, at + vec3(0.44, -0.12, 0.), at - vec3(0.44, 0.12, 0.));
            plate(b, at - Y * 0.74, 0.66, 0.09);
        }
        Home | Dormitory | Barracks => unreachable!(),
    }
}

// One thing in each house for the street, large enough to know it by from the door.
fn landmark(b: &mut B, work: RoomUse, p: &Pigment, d: Vec3) {
    let face = Z * (d.z + 0.02);
    match work {
        RoomUse::School => {
            slab(b.f(p.beam), Vec3::ZERO, d);
            plate(b.f(0x24443f), face + Y * 0.12, d.x - 0.11, d.y - 0.25);
            // Sums in chalk. The last one has been rubbed out twice.
            for (row, marks) in [(0.62, 5), (0.24, 7), (-0.14, 4)] {
                for k in 0..marks {
                    let at = face + vec3(-1. + k as f32 * 0.27, row + 0.12, 0.02);
                    let lean = if (k * 3 + marks) % 4 == 0 { 0.1 } else { 0.02 };
                    line(b.f(LINEN), at - Y * 0.1, at + vec3(lean, 0.1, 0.), 0.028);
                }
            }
            plate(b.f(0x3b5a53), face + vec3(0.52, -0.12, 0.018), 0.34, 0.13);
            b.f(p.trim).lada(Z * (d.z + 0.07) - Y * (d.y - 0.1), d.x - 0.11, 0.03, 0.07);
        }
        RoomUse::SongHouse => {
            b.f(p.board).lada(-Y * (d.y * 0.62), d.x, d.y * 0.38, d.z);
            for k in -5..=5i32 {
                let tall = 0.72 + 0.11 * (k.abs() as f32);
                let at = vec3(k as f32 * 0.22, -0.28, 0.05);
                b.f(p.trim).mask(BRONS).tapp(at, (0.085, 0.085), (0.1, 0.1), tall);
                plate(b.f(IRON), at + Z * 0.1 + Y * 0.2, 0.05, 0.035);
            }
            for k in -7..=7 {
                let at = face + vec3(k as f32 * 0.13, -d.y * 0.42, 0.06);
                plate(b.f(if k % 2 == 0 { LINEN } else { IRON }), at, 0.055, 0.07);
            }
        }
        RoomUse::WakeHouse => {
            slab(b.f(p.beam), Vec3::ZERO, d);
            // Name boards, some of them still blank.
            for row in 0..4 {
                for k in -2..=2i32 {
                    let at = face + vec3(k as f32 * 0.5, 0.7 - row as f32 * 0.37, 0.015);
                    plate(b.f(p.board), at, 0.22, 0.14);
                    if (row * 5 + k + 2) % 7 != 6 {
                        for j in [-0.045, 0.035] {
                            plate(b.f(p.trim).mask(BRONS), at + vec3(j * 0.6, j, 0.012), 0.15, 0.014);
                        }
                    }
                }
            }
            for s in [-1., 1.] {
                let at = Z * (d.z + 0.12) + vec3(s * (d.x - 0.14), -d.y, 0.);
                b.f(IRON).tapp(at, (0.1, 0.1), (0.05, 0.05), 0.92);
                b.f(LINEN).tapp(at + Y * 0.92, (0.045, 0.045), (0.04, 0.04), 0.2);
                b.f(0xffc35c).tapp(at + Y * 1.12, (0.035, 0.035), (0.004, 0.004), 0.12);
            }
        }
        RoomUse::Watch => {
            slab(b.f(p.board), Vec3::ZERO, d);
            for (k, dye) in [(-0.84, p.dye), (0., p.trim), (0.84, p.dye)] {
                let at = face + vec3(k, 0.24, 0.05);
                plate(b.f(IRON), at, 0.36, 0.5);
                plate(b.f(dye), at + Z * 0.02, 0.3, 0.44);
                plate(b.f(p.trim).mask(BRONS), at + Z * 0.05, 0.1, 0.1);
            }
            // Lamps for the night round hang under the shields.
            for k in [-1.05, -0.42, 0.42, 1.05] {
                let at = face + vec3(k, -0.78, 0.08);
                b.f(IRON).lada(at, 0.09, 0.14, 0.07);
                plate(b.f(0xffd682), at + Z * 0.08, 0.06, 0.09);
            }
        }
        _ => {
            // A cauldron for the whole street on a low brick range.
            b.f(p.stone).lada(-Y * (d.y * 0.66), d.x, d.y * 0.34, d.z);
            b.f(p.stone).lada(vec3(0., d.y * 0.2, -d.z * 0.7), d.x, d.y * 0.8, d.z * 0.3);
            for k in [-0.72, 0.72] {
                let at = vec3(k, -d.y * 0.32, 0.03);
                b.f(IRON).tapp(at, (0.34, 0.2), (0.46, 0.24), 0.52);
                let top = at + Y * 0.522;
                b.f(if k < 0. { 0xb5632f } else { 0xc9a24a }).lada(top, 0.4, 0.006, 0.2);
                for j in -2..=2 {
                    let foot = face + vec3(k + j as f32 * 0.12, -d.y * 0.86, 0.02);
                    line(b.f(0xd9722f), foot, foot + vec3(0.03, 0.2, 0.), 0.06);
                }
            }
            line(b.f(p.beam), vec3(-1.2, 0.72, 0.14), vec3(1.2, 0.72, 0.14), 0.06);
            for k in [-1., -0.3, 0.1, 0.4, 1.05] {
                line(b.f(IRON), vec3(k, 0.7, 0.14), vec3(k, 0.42, 0.14), 0.035);
                plate(b.f(IRON), vec3(k, 0.38, 0.16), 0.07, 0.07);
            }
        }
    }
}

// Each opening keeps both reveals and the sill without four box meshes.
fn window(b: &mut B, h: &Building, p: &Pigment, part: Part, lod: u8) {
    let d = part.half;
    let face = Z * (d.z + 0.056);
    if lod != 0 {
        glaze(b, h, part, lod, 0x392c32);
        return;
    }
    glaze(b, h, part, lod, 0);
    let (a, t, u) = (X * d.x, Z * d.z, Y * d.y);
    for s in [-1., 1.] {
        let q = a * s;
        b.f(p.beam).fyr(q - t - u, q + t - u, q + t + u, q - t + u);
        b.f(p.board)
            .fyr(u * s - q - t, u * s + q - t, u * s + q + t, u * s - q + t);
    }
    plate(b.f(p.board), face - Y * (d.y + 0.067), d.x + 0.132, 0.072);
    plate(b.f(p.beam), face + Y * (d.y + 0.07), d.x + 0.145, 0.077);
    if part.centre.z > h.hz - 0.3 {
        for s in [-1., 1.] {
            plate(b.f(p.beam), face + X * (d.x + 0.064) * s, 0.064, d.y);
        }
        if h.kind == Use::Hall {
            facade::arch(
                b,
                p,
                face + u + Z * 0.066,
                (d.x + 0.076, 0.301),
                (0.115, 0.),
                5,
            );
        } else {
            let level = (part.centre.y / STOREY) as u32;
            let bay = h
                .seed
                .wrapping_mul(0x9e37_79b9)
                .rotate_right(level * 3 % 32)
                ^ ((part.centre.x * 3.71) as i32 as u32);
            let tint = if bay & 16 == 0 {
                p.dye
            } else {
                mix(p.board, p.dye, 76)
            };
            if level == 0 && h.kind == Use::Shop {
                // The window shades use the same cloth as the door canopy.
                let a = face + Y * (d.y + 0.248);
                for j in 0..5 {
                    let left = a + X * (d.x * (j as f32 * 0.4 - 1.));
                    let right = left + X * d.x * 0.4;
                    let edge = vec3(0., -0.186, 0.285);
                    b.f(if j % 2 == 0 { tint } else { LINEN }).mask(VAV).duk(
                        left,
                        left + edge,
                        right + edge,
                        right,
                    );
                }
            } else if bay & 3 != 0 {
                for s in [-1., 1.] {
                    if bay & 1 == 0 && (bay & 4 == 0) == (s > 0.) {
                        continue;
                    }
                    let at = face + X * (d.x + 0.276) * s + Z * 0.084;
                    plate(b.f(tint), at, 0.137, d.y * 0.94);
                    for k in [-0.67, 0.67] {
                        plate(b.f(p.beam), at + vec3(0., k * d.y, 0.045), 0.137, 0.037);
                    }
                }
            }
        }
    }
}

// Each occupied floor needs several of these furnishings. Model
// the bedding, trade and tools with the same extents as each station.
fn fixture(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    use Tag::*;
    let d = part.half;
    let top = Y * d.y;
    let face = Z * (d.z + 0.033);
    let work = room_use(h, (part.centre.y / STOREY) as u8);
    let salt = h.seed
        ^ ((part.centre.x * 39.) as i32 as u32).rotate_left(4)
        ^ (part.centre.y * 17.) as u32;
    let accent = [p.trim, p.dye, 0x6a7283, 0x9e4735][(salt % 4) as usize];
    match part.tag {
        Bed => {
            b.f(p.board).lada(-Y * 0.064, d.x, d.y - 0.064, d.z);
            b.f(LINEN).mask(VAV).tapp(
                top - Y * 0.128,
                (d.x, d.z),
                (d.x - 0.037, d.z - 0.034),
                0.128,
            );
            let edge = X * d.x;
            let m = top + Y * 0.019;
            b.f(accent).mask(VAV).fyr(
                m - edge + Z * d.z,
                m + edge + Z * d.z,
                m + edge - Z * 0.317,
                m - edge - Z * 0.317,
            );
            b.f(0xffefd7)
                .tapp(top - Z * 0.68, (0.32, 0.21), (0.26, 0.14), 0.108);
        }
        Table | Bench | Counter => {
            b.f(p.board).lada(top - Y * 0.066, d.x, 0.066, d.z);
            b.f(p.beam).tapp(
                -top,
                (d.x * 0.8, d.z * 0.77),
                (d.x * 0.63, d.z * 0.62),
                2. * d.y - 0.132,
            );
            if part.tag != Bench {
                let colour = match work {
                    RoomUse::Archive | RoomUse::CountingHouse => LINEN,
                    RoomUse::Bakery | RoomUse::SeedStore => 0xd9a457,
                    _ => accent,
                };
                b.f(colour)
                    .lada(top + vec3(0.17, 0.033, 0.), 0.26, 0.033, 0.185);
            }
        }
        Trough => {
            b.f(p.board)
                .tapp(-top, (d.x * 0.89, d.z * 0.83), (d.x, d.z), d.y * 2.);
            let fill = match work {
                RoomUse::Dairy | RoomUse::WoolHouse => LINEN,
                RoomUse::CiderPress => 0x994535,
                RoomUse::Market => 0xce9b44,
                _ => 0x437887,
            };
            let (a, v, m) = (X * (d.x - 0.086), Z * (d.z - 0.073), top + Y * 0.023);
            b.f(fill).fyr(m - a + v, m + a + v, m + a - v, m - a - v);
        }
        Shelf if work.serves() && d.x > 1. => landmark(b, work, p, d),
        Crate | Shelf => {
            slab(b.f(p.board), Vec3::ZERO, d);
            if part.tag == Shelf {
                for j in -1..=1 {
                    let level = face + Y * j as f32 * 0.49;
                    plate(b.f(p.beam), level, d.x * 0.88, 0.19);
                    plate(b.f(accent), level + vec3(-0.15, -0.05, 0.04), 0.238, 0.109);
                }
            } else {
                for s in [-1., 1.] {
                    let diag = X * d.x + Y * (d.y - 0.063) * s;
                    line(b.f(p.beam), face - diag, face + diag, 0.049);
                }
            }
        }
        Hearth | Forge => {
            slab(b.f(p.stone), Vec3::ZERO, d);
            plate(b.f(IRON), face, d.x * 0.71, d.y * 0.65);
            plate(b.f(p.beam), face + Y * (d.y - 0.05), d.x + 0.04, 0.094);
            for j in -2..=2 {
                let foot = face + vec3(j as f32 * 0.179, -d.y * 0.53, 0.05);
                line(b.f(0x8e452a), foot, foot + vec3(0.063, 0.31, 0.), 0.064);
            }
        }
        Anvil => furnishings::fixture(b, h, p, part),
        _ => unreachable!("Unexpected lease fixture {:?}", part.tag),
    }
}

fn fittings(b: &mut B, h: &Building, p: &Pigment, lod: u8) {
    if lod > 1 {
        return;
    }
    let place = (h.seed - 3_400_000_000) / 100_000_000;
    let s = h.seed.wrapping_mul(0x9e37_79b9).rotate_right(11);
    let side = if s & 1 == 0 { 1. } else { -1. };
    let near = lod == 0;
    // The lee wall carries the work in a single-storey house. In a court
    // the same jobs move upstairs to catch the light above the gate.
    let upper = h.floors > 1 && h.kind == Use::House;
    let level = if upper {
        1 + (s >> 7) % (h.floors as u32 - 1)
    } else {
        0
    };
    let (angle, span, depth) = if upper {
        (0., h.hx, h.hz)
    } else {
        (-side * FRAC_PI_2, h.hz, h.hx)
    };
    let width = (span * 0.51).min(2.42);
    let offset = side * (span - width - 0.55).max(0.) * ((s >> 14) % 8) as f32 / 8.;
    let rail = vec3(offset, level as f32 * STOREY + 0.78, depth + 0.21);
    // Leave quiet stretches. A house with no drying rack can still show
    // where the winter line broke or how high the flood came.
    if s & 6 != 0 || h.kind != Use::House {
        b.med(M4::ry(angle), |b| {
            b.vid(rail, |b| match (room_use(h, level as u8), place) {
                (RoomUse::Archive | RoomUse::CountingHouse | RoomUse::Market, _) => {
                    measure(b, p, width, near)
                }
                (RoomUse::Bakery | RoomUse::SeedStore | RoomUse::CiderPress, _)
                | (RoomUse::Home, 1) => harvest(b, p, width, s, near),
                (RoomUse::WoolHouse | RoomUse::Laundry | RoomUse::Dairy, _)
                | (RoomUse::Home, 0 | 3) => linen(b, p, width, s, near),
                (RoomUse::Home, 2) if s & 8 == 0 => harvest(b, p, width, s, near),
                _ => spars(b, p, width, s, near),
            });
        });
    }
    if near && (s & 6 == 0 || s & 32 != 0) {
        b.med(M4::ry(side * FRAC_PI_2), |b| {
            b.vid(Z * h.hx, |b| weather(b, h, p, s));
        });
    }
}

// The cloth measure used at the exchange. A missing short brass division
// has left two nail holes in the long rail.
fn measure(b: &mut B, p: &Pigment, w: f32, near: bool) {
    let c = -Y * 0.14;
    b.f(p.beam).lada(c - Z * 0.09, w, 0.14, 0.12);
    if near {
        for i in -6..=6 {
            let at = c + X * (w * i as f32 / 7.) + Z * 0.06;
            if i == 3 {
                for k in [-0.047, 0.047] {
                    plate(b.f(IRON), at + Y * k, 0.027, 0.022);
                }
            } else {
                let reach = if i % 3 == 0 { 0.13 } else { 0.067 };
                line(
                    b.f(p.trim).mask(BRONS),
                    at - Y * reach,
                    at + Y * reach,
                    0.032,
                );
            }
        }
    }
}

fn linen(b: &mut B, p: &Pigment, w: f32, s: u32, near: bool) {
    let centre = -Y * 0.11;
    for end in [-1., 1.] {
        let pin = X * w * end;
        line(b.f(p.beam), pin, centre, 0.022);
        if near {
            b.lada(pin - Z * 0.105, 0.044, 0.052, 0.124);
        }
    }
    for i in 0..4 {
        let k = s.rotate_left(i * 5);
        if k & 3 == 0 {
            continue;
        }
        let x = w * (0.5 * i as f32 - 0.75);
        let edge = |u: f32| vec3(u, -0.11 * (1. - u.abs() / w), 0.017);
        let a = edge(x - w * 0.19);
        let c = edge(x + w * 0.19);
        let fall = vec3(0.048, -0.29 - (k % 5) as f32 * 0.05, 0.068);
        let colour = [LINEN, p.dye, p.trim, mix(p.dye, LINEN, 146)][(k >> 4 & 3) as usize];
        b.hung(|b| {
            b.f(colour)
                .mask(VAV)
                .duk(a, a + fall, c + fall - Y * 0.046, c);
            if near && k & 4 == 0 {
                let hem = fall - Y * 0.008 + Z * 0.023;
                line(b.f(p.beam).mask(VAV), a + hem, c + hem - Y * 0.046, 0.029);
            }
        });
    }
}

fn harvest(b: &mut B, p: &Pigment, w: f32, s: u32, near: bool) {
    b.f(p.board).lada(-Z * 0.105, w, 0.054, 0.125);
    let straw = [0xc28135, 0xb55329, 0xe9b849, 0x92904c][(s >> 9 & 3) as usize];
    for i in 0..6 {
        let k = s.rotate_left(4 * i);
        if k & 3 == 0 {
            continue;
        }
        let at = X * (w * (i as f32 - 2.5) / 3.) + Z * 0.047;
        let foot = at - Y * (0.29 + (k % 6) as f32 * 0.056);
        let fan = X * (w * 0.091);
        b.f(straw)
            .duk(foot - fan, foot + fan, at + fan * 0.27, at - fan * 0.27);
        if near {
            plate(b.f(p.beam), at - Y * 0.095 + Z * 0.036, fan.x * 0.69, 0.029);
            b.f(mix(straw, LINEN, 93))
                .tri(foot - fan, foot + Z * 0.047, at);
        }
    }
}

fn spars(b: &mut B, p: &Pigment, w: f32, s: u32, near: bool) {
    // One replacement runner still shows the pale sapwood.
    let end = if s & 128 == 0 { -1. } else { 1. };
    for i in 0..=u32::from(near) {
        let c = -Y * (0.13 + i as f32 * 0.196);
        let paint = if i == 0 {
            p.beam
        } else {
            mix(p.board, LINEN, 125)
        };
        let toe = c + X * (w * end);
        line(b.f(paint), c - X * (w * end), toe, 0.073);
        line(b, toe, toe + vec3(0.2 * end, 0.117, 0.), 0.068);
    }
    if near {
        for x in [-0.65, 0.65] {
            let pin = vec3(w * x, 0., 0.04);
            line(b.f(IRON), pin, pin - Y * 0.48, 0.055);
            b.f(p.board)
                .lada(pin - vec3(0., 0.45, 0.12), 0.081, 0.039, 0.146);
        }
    }
}

fn weather(b: &mut B, h: &Building, p: &Pigment, s: u32) {
    use Style::*;
    let w = h.hz - 0.64;
    let sign = if s & 256 == 0 { 1. } else { -1. };
    let at = vec3(w * 0.46 * sign, 0.602, 0.155);
    match h.style {
        Frost => {
            // A taut rescue line, a short splice and a loop of slack.
            let knot = at + Z * 0.064;
            for x in [-w, w] {
                let anchor = vec3(x, 0.82, 0.216);
                b.f(IRON).lada(anchor - Z * 0.1, 0.105, 0.145, 0.116);
                line(b.f(LINEN), anchor + Z * 0.04, knot, 0.039);
            }
            plate(b.f(p.dye), knot + Z * 0.051, 0.14, 0.072);
            for x in [-0.106, 0.106] {
                line(b.f(LINEN), knot + X * x, knot - Y * 0.278, 0.03);
            }
        }
        Salt => {
            // Old water line below a newer, shorter high-water mark.
            let wash = vec3(0., 0.515, 0.142);
            plate(b.f(mix(p.stone, p.roof, 106)), wash, w, 0.104);
            plate(b.f(LINEN), wash + Y * 0.124, w, 0.026);
            plate(b.f(p.roof), at + vec3(0., 0.18, 0.037), w * 0.39, 0.052);
            b.f(p.beam).lada(at - Z * 0.052, 0.087, 0.32, 0.114);
            for i in -2..=2 {
                plate(
                    b.f(LINEN),
                    at + vec3(0., 0.12 * i as f32, 0.097),
                    0.062,
                    0.022,
                );
            }
        }
        Ochre | Sail => {
            // Sun screens spliced from a second sail. The seam follows
            // the change in tension where the canopy was shortened.
            let seam = sign * w * 0.34;
            let root = Y * (STOREY - 0.197);
            let edge = vec3(0., -0.231, 0.344);
            for (a, c, dye) in [(-w, seam, p.dye), (seam, w, mix(p.dye, LINEN, 141))] {
                let left = root + X * a;
                let right = root + X * c;
                b.f(dye)
                    .mask(VAV)
                    .duk(left, left + edge, right + edge, right);
                b.hung(|b| {
                    b.f(dye).mask(VAV).duk(
                        left + edge,
                        left + edge - Y * 0.103,
                        right + edge - Y * 0.103,
                        right + edge,
                    );
                });
            }
        }
        Cinder | Vault => {
            let burn = mix(IRON, p.stone, 51);
            for k in [-1., 1.] {
                let flue = at + X * k * 0.347;
                plate(b.f(burn), flue, 0.291, 0.225);
                if k == sign {
                    for j in -1..=1 {
                        plate(
                            b.f(p.roof),
                            flue + vec3(0., j as f32 * 0.134, 0.045),
                            0.264,
                            0.057,
                        );
                    }
                } else {
                    for j in -2..=2 {
                        let bar = flue + vec3(0.108 * j as f32, 0., 0.046);
                        line(b.f(IRON), bar - Y * 0.205, bar + Y * 0.205, 0.034);
                    }
                }
            }
        }
        Timber | Slate => {
            // A new sill course stops exactly at the iron stitch.
            let old = at - X * sign * 0.79;
            let fresh = at + X * sign * 0.39;
            plate(b.f(p.stone), old, 0.78, 0.155);
            plate(b.f(mix(p.stone, LINEN, 151)), fresh, 0.382, 0.155);
            for k in [-1., 1.] {
                let a = at + Y * k * 0.114 + Z * 0.051;
                line(b.f(IRON), a - X * 0.16, a + X * 0.166, 0.031);
            }
        }
    }
}

#[test]
fn fittings_stay_out_of_openings() {
    use Style::*;
    let styles = [Frost, Slate, Salt, Sail, Ochre, Cinder, Timber, Vault];
    let mut peak = [0; 3];
    for place in 0..5 {
        for style in styles {
            for kind in [Use::House, Use::Shop, Use::Hall] {
                for n in 0..20 {
                    let h = Building {
                        kind,
                        style,
                        seed: 3_400_000_000 + place * 100_000_000 + n,
                        pos: Vec3::ZERO,
                        yaw: 0.,
                        hx: 4.68,
                        hz: 5.59,
                        floors: 1 + (n % 5) as u8,
                        foundation: 0.5,
                        rise: 0.14,
                    };
                    let mut gaps = vec![];
                    parts(&h, |part| {
                        if matches!(part.tag, Tag::Window | Tag::Door) {
                            gaps.push((
                                part.centre.z > h.hz - 0.3,
                                part.centre.y - part.half.y,
                                part.centre.y + part.half.y,
                                part.centre.x.abs() > h.hx - 0.3,
                            ));
                        }
                    });
                    for lod in 0..3 {
                        let mut b = B::ny();
                        fittings(&mut b, &h, &paints(&h), lod);
                        let cost = b.nat.p.len() / 3;
                        peak[lod as usize] = peak[lod as usize].max(cost);
                        assert!(b.nat.n.iter().all(|n| n.is_normalized()));
                        for tri in b.nat.p.chunks_exact(3) {
                            let lo = tri[0].min(tri[1]).min(tri[2]);
                            let hi = tri[0].max(tri[1]).max(tri[2]);
                            assert!(
                                hi.x.max(-lo.x) <= h.hx + 0.36 && hi.z.max(-lo.z) <= h.hz + 0.36
                            );
                            for &(front, bottom, top, flank) in &gaps {
                                if (front && hi.z >= h.hz) || (flank && hi.x.max(-lo.x) >= h.hx) {
                                    assert!(hi.y <= bottom || lo.y >= top, "{h:?} {tri:?}");
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    eprintln!("Fittings peak triangles {peak:?}");
    assert!(peak[0] <= 110 && peak[1] <= 36 && peak[2] == 0);
}
