//! The two courts and the exchange towers. The measurements of the dome,
//! occupied floors, doorways, plant rooms and panes all come from the host.
use super::*;
use karna::varld::towns::{Front, ONION, glass_crown};
use std::f32::consts::TAU;

const CLEAR: f32 = 12.;
const STEEL: f32 = 14.;
const GOLD: u32 = 0xf5bd56;
const INK: u32 = 0x203147;

pub(super) fn draw(b: &mut B, h: &Building, lod: u8) {
    let old = b.ton;
    b.ton = 0.024;
    let mut p = paints(h);
    let court = h.front() == Front::Court;
    let dry = h.seed / 40_000_000 == 9;
    let design = (h.seed % 3) as usize;
    let height = h.floors as f32 * STOREY;
    if court {
        p.lime = if dry { 0xdd915e } else { 0xffefd7 };
        p.stone = if dry { 0x8e4d44 } else { 0xcda883 };
        p.trim = GOLD;
        p.roof = if dry { 0x1e6871 } else { 0xeadecb };
        p.beam = if dry { 0x503047 } else { 0x265464 };
        p.dye = if dry { 0x2d8192 } else { 0x348b91 };
    } else {
        p.lime = [0x4b6979, 0xc0caca, 0x684940][design];
        p.stone = [0x263e50, 0x465269, 0x352c36][design];
        p.beam = [0xb1c3c6, 0xe6e1d5, 0xd58455][design];
        p.roof = [0x376b8a, 0x4e949b, 0x345268][design];
        p.trim = [0xffbf55, 0x9fe5d6, 0xf5b870][design];
    }
    if lod == 0 {
        parts(h, |part| {
            // The paired entrance shafts are turned with the arch below.
            if court && part.tag == Tag::Post && part.centre.z > h.hz && part.centre.z < h.hz + 0.75
            {
                return;
            }
            if part.tag == Tag::Roof || part.centre.y > height + 0.22 {
                return;
            }
            let m = M4::flytt(part.centre).mul(&M4::ry(part.yaw));
            b.med(m, |b| {
                let d = part.half;
                if !court && part.tag == Tag::Window {
                    // One optical plane, bounded by the returns of the
                    // same frame that prevents players falling through it.
                    let q = Z * 0.102;
                    let u = X * d.x;
                    let v = Y * d.y;
                    b.f(p.roof)
                        .mask(CLEAR)
                        .fyr(q - u - v, q + u - v, q + u + v, q - u + v);
                    let count = (d.x / 0.80).ceil() as i32;
                    for i in 1..count {
                        let shift = d.x * (2. * i as f32 / count as f32 - 1.);
                        b.f(p.beam)
                            .mask(STEEL)
                            .lada(q + X * shift, 0.038, d.y, 0.045);
                    }
                } else if part.tag == Tag::Wall {
                    slab(b.f(p.lime), Vec3::ZERO, d);
                } else if court && part.tag == Tag::Post && part.centre.z > h.hz {
                    b.f(p.lime).kon(-Y * d.y, 0.265, 0.20, d.y * 2., 12);
                    for y in [-d.y + 0.16, d.y - 0.18] {
                        b.f(p.stone).kon(Y * (y - 0.11), 0.33, 0.33, 0.22, 12);
                        b.f(GOLD)
                            .mask(BRONS)
                            .kon(Y * (y + 0.09), 0.34, 0.34, 0.048, 12);
                    }
                } else if court && part.tag == Tag::Door && part.centre.z > h.hz - 0.3 {
                    // Inlaid leaves slide into the wall behind the paired piers.
                    for hand in [-1., 1.] {
                        let jamb = X * hand * (d.x + 0.185) + Z * 0.182;
                        b.f(p.beam).lada(jamb, 0.189, d.y, 0.15);
                        for sign in [-1., 1.] {
                            let at = jamb + X * sign * 0.13 + Z * 0.184;
                            b.f(p.trim).mask(BRONS).lada(at, 0.026, d.y, 0.03);
                        }
                        for i in -3..=3 {
                            let at = jamb + Y * i as f32 * d.y * 0.268 + Z * 0.164;
                            b.vid(at, |b| {
                                b.med(M4::rz(FRAC_PI_2 * 0.5), |b| {
                                    b.f(p.lime).lada(Vec3::ZERO, 0.074, 0.074, 0.022);
                                });
                            });
                        }
                    }
                    b.f(p.stone)
                        .lada(Y * (d.y + 0.097) + Z * 0.185, d.x + 0.38, 0.094, 0.26);
                } else if court && part.tag == Tag::Window {
                    let s = d.x + 0.095;
                    for sign in [-1., 1.] {
                        b.f(p.beam).lada(X * sign * s + Z * 0.15, 0.072, d.y, 0.075);
                        b.f(p.stone).lada(
                            Y * sign * (d.y + 0.05) + Z * 0.14,
                            s + 0.12,
                            0.077,
                            0.12,
                        );
                    }
                    arch(b, &p, Y * d.y + Z * 0.205, s, 0.39, 0.095, 6);
                } else {
                    component(b, h, &p, part, 0);
                }
            });
        });
    } else {
        let half = (height + h.foundation) * 0.5;
        let outer = if court { p.lime } else { p.roof };
        b.f(outer).lada(Y * (height - half), h.hx, half, h.hz);
        if lod == 1 && court {
            parts(h, |part| {
                // The paired entrance shafts are turned with the arch below.
                if court
                    && part.tag == Tag::Post
                    && part.centre.z > h.hz
                    && part.centre.z < h.hz + 0.75
                {
                    return;
                }
                if matches!(part.tag, Tag::Window | Tag::Door) {
                    let m = M4::flytt(part.centre).mul(&M4::ry(part.yaw));
                    b.med(m, |b| frontage::opening(b, h, &p, part, 1));
                } else if matches!(part.tag, Tag::Floor | Tag::Post) && part.centre.z > h.hz {
                    slab(b.f(p.lime), part.centre, part.half);
                }
            });
        }
    }
    b.under_sky(|b| {
        b.f(p.stone).lada(Y * (height + 0.11), h.hx, 0.11, h.hz);
    });
    if court {
        roofs(h, |r| {
            if r.kind == RoofKind::Spire {
                b.under_sky(|b| lantern(b, &p, r, height, dry, lod));
            }
        });
        if lod < 2 {
            arcade(b, &p, h, height, dry, lod);
        }
    } else {
        glass_crown(h, |a| {
            slab(
                b.f(if a.tag == Tag::Post { p.beam } else { p.stone })
                    .mask(STEEL),
                a.centre,
                a.half,
            );
            if lod == 0 && a.tag == Tag::Wall {
                b.f(p.beam).mask(STEEL).lada(
                    a.centre + Y * a.half.y,
                    a.half.x + 0.08,
                    0.08,
                    a.half.z + 0.08,
                );
                let mut y = -a.half.y + 0.20;
                while y < a.half.y - 0.1 {
                    b.f(INK)
                        .lada(a.centre + Y * y, a.half.x + 0.05, 0.063, a.half.z + 0.05);
                    y += 0.41;
                }
            }
        });
        for i in 0..4 {
            let frame = M4::ry(FRAC_PI_2 * i as f32);
            let (w, z) = if i % 2 == 0 {
                (h.hx, h.hz)
            } else {
                (h.hz, h.hx)
            };
            b.med(frame, |b| exchange(b, &p, w, z, h.floors, i, design, lod));
        }
    }
    b.ton = old;
}

// A blunt ogee around a void. Each half is a ribbon rather than a solid tympanum.
fn arch(b: &mut B, p: &Pigment, at: Vec3, w: f32, rise: f32, r: f32, n: usize) {
    for s in [-1., 1.] {
        let q = |j: usize| {
            let t = j as f32 / n as f32;
            at + X * (s * w * (1. - t * t))
                + Y * rise * (0.72 * (1. - (1. - t).powi(3)) + 0.28 * t * t)
        };
        for j in 0..n {
            b.f(if j + 1 == n { p.trim } else { p.beam });
            let a = q(j);
            let c = q(j + 1);
            let side = (c - a).cross(Z).normalize_or_zero() * r;
            b.fyr(a - side, c - side, c + side, a + side);
            b.fyr(a + side, c + side, c - side, a - side);
        }
    }
}

fn arcade(b: &mut B, p: &Pigment, h: &Building, y: f32, dry: bool, lod: u8) {
    let (x, z) = (h.hx, h.hz);
    for &(level, depth, width) in &[
        (0.20, 0.12, 0.21),
        (STOREY - 0.10, 0.09, 0.13),
        (y - 0.22, 0.18, 0.21),
        (y + 0.115, 0.075, 0.26),
    ] {
        let tone = if level >= y { p.trim } else { p.stone };
        for s in [-1., 1.] {
            // The threshold stays clear across the centre of the facade.
            if level < 1. && s > 0. {
                for side in [-1., 1.] {
                    b.f(tone).lada(
                        vec3(side * (x + 2.25) * 0.5, level, z),
                        (x - 2.25) * 0.5,
                        depth,
                        width,
                    );
                }
            } else {
                b.f(tone)
                    .lada(vec3(0., level, s * z), x + width, depth, width);
            }
            b.f(tone)
                .lada(vec3(s * x, level, 0.), width, depth, z + width);
        }
    }
    let col = x * 0.63;
    let piers = [-col, -3., 3., col];
    for pair in piers.windows(2) {
        let at = vec3((pair[0] + pair[1]) * 0.5, 2.38, z + 1.51);
        arch(
            b,
            p,
            at,
            (pair[1] - pair[0]) * 0.5,
            0.82,
            0.13,
            if lod == 0 { 10 } else { 4 },
        );
    }
    // A tall recessed portal around both the audience door and the balcony.
    let f = z + 0.34;
    for s in [-1., 1.] {
        b.f(p.lime)
            .lada(vec3(s * 3.07, y * 0.48, f), 0.28, y * 0.48, 0.31);
        b.f(p.dye)
            .lada(vec3(s * 3.07, y * 0.47, f + 0.33), 0.14, y * 0.47, 0.036);
        if lod == 0 {
            for j in 0..12 {
                let t = vec3(3.07 * s, 0.45 + j as f32 * 0.755, f + 0.389);
                b.vid(t, |b| {
                    b.med(M4::rz(FRAC_PI_2 * 0.5), |b| {
                        b.f(if j % 2 == 0 { p.trim } else { p.lime }).lada(
                            Vec3::ZERO,
                            0.11,
                            0.11,
                            0.026,
                        );
                    });
                });
            }
        }
        for side in [-1., 1.] {
            let foot = vec3(s * (x - 0.25), 0., side * (z - 0.25));
            b.f(p.lime)
                .kon(foot, 0.66, 0.51, y + 0.32, if lod == 0 { 10 } else { 6 });
            b.f(p.trim).kon(foot + Y * y, 0.66, 0.66, 0.18, 8);
        }
    }
    arch(b, p, vec3(0., STOREY * 2., f + 0.34), 2.92, 2.74, 0.22, 14);
    if lod != 0 {
        return;
    }
    arch(
        b,
        p,
        vec3(0., STOREY * 2., f + 0.355),
        2.63,
        2.35,
        0.067,
        16,
    );
    // A band of lozenges between floors. At the sandstone court the
    // stones form a continuous sawtooth instead of a constellation.
    for side in 0..4 {
        let (w, d) = if side % 2 == 0 { (x, z) } else { (z, x) };
        b.med(M4::ry(side as f32 * FRAC_PI_2), |b| {
            for floor in [STOREY, 2. * STOREY] {
                let runs = if side == 0 {
                    vec![(-w + 0.46, -3.39), (3.39, w - 0.46)]
                } else {
                    vec![(-w + 0.46, w - 0.46)]
                };
                for (left, right) in runs {
                    let center = vec3((left + right) * 0.5, floor - 0.016, d + 0.245);
                    b.f(p.dye).lada(center, (right - left) * 0.5, 0.12, 0.048);
                    let n = ((right - left) / if dry { 0.337 } else { 0.495 }).round() as i32;
                    let delta = (right - left) / n as f32;
                    for k in 0..n {
                        let at = vec3(left + (k as f32 + 0.5) * delta, floor - 0.016, d + 0.298);
                        let a = Y * 0.109;
                        let c = X * (if dry { delta * 0.5 } else { 0.16 });
                        if dry {
                            let up = if k % 2 == 0 { a } else { -a };
                            b.f(p.trim).duk(at - c - up, at + c - up, at + up, at + up);
                        } else {
                            b.f(if k % 3 == 0 { GOLD } else { p.lime }).fyr(
                                at - c,
                                at - a,
                                at + c,
                                at + a,
                            );
                        }
                    }
                }
            }
        });
    }
    // Perforated parapets leave the sky visible through the stonework.
    for face in 0..4 {
        let (w, d) = if face % 2 == 0 { (x, z) } else { (z, x) };
        let m = M4::ry(face as f32 * FRAC_PI_2);
        b.med(m, |b| {
            let span = w - 2.37;
            let n = (span * 2.35).floor() as i32;
            for k in 0..=n {
                let c = vec3(span * (2. * k as f32 / n as f32 - 1.), y + 0.205, d - 0.20);
                b.f(if k % 4 == 0 { p.stone } else { p.lime }).tapp(
                    c,
                    (0.28, 0.14),
                    (0.14, 0.11),
                    if k % 4 == 0 { 0.9 } else { 0.54 },
                );
            }
            b.f(p.trim)
                .lada(vec3(0., y + 0.75, d - 0.2), span, 0.05, 0.14);
        });
    }
    // A geometric runner cut in the floor of the entrance hall.
    for i in 0..5 {
        let at = vec3(0., 0.018, z - 1.6 - 1.19 * i as f32);
        let a = X * 0.54;
        let c = Z * 0.54;
        b.f(if dry { p.dye } else { p.beam })
            .fyr(at + a, at - c, at - a, at + c);
        b.f(p.trim).fyr(
            at + Y * 0.006 + a * 0.38,
            at + Y * 0.006 - c * 0.38,
            at + Y * 0.006 - a * 0.38,
            at + Y * 0.006 + c * 0.38,
        );
    }
}

// The curve and radii on the survey also govern the collision hull.
fn lantern(b: &mut B, p: &Pigment, r: Roof, base: f32, dry: bool, lod: u8) {
    let centre = r.centre;
    let radius = r.half.x;
    let large = radius > 2.;
    let n = match (large, lod) {
        (true, 0) => 32,
        (true, 1) => 18,
        (false, 0) => 12,
        _ => 8,
    };
    let shaft = radius * 0.72;
    let depth = centre.y - base - 0.21;
    b.f(p.lime).kon(centre - Y * depth, shaft, shaft, depth, n);
    let stride = if lod == 0 {
        1
    } else if lod == 1 {
        2
    } else {
        4
    };
    let point = |i: usize, j: usize| {
        let (u, w) = ONION[j];
        let angle = TAU * (i % n) as f32 / n as f32;
        centre
            + vec3(
                angle.sin() * w * radius,
                u * r.rise,
                angle.cos() * w * radius,
            )
    };
    for j in (0..ONION.len() - 1).step_by(stride) {
        let k = (j + stride).min(ONION.len() - 1);
        for i in 0..n {
            let c = if j == 0 || j >= ONION.len() - 3 {
                p.trim
            } else if dry && i % 4 == 0 {
                p.dye
            } else if i % 4 == 0 {
                mix(p.roof, p.lime, 135)
            } else {
                p.roof
            };
            b.f(c)
                .fyr(point(i, j), point(i + 1, j), point(i + 1, k), point(i, k));
        }
    }
    if large && lod == 0 {
        // Gilt seams follow the actual onion profile up from the shoulder.
        let step = if dry { 2 } else { 4 };
        for i in (0..n).step_by(step) {
            for j in 1..ONION.len() - 3 {
                b.f(if dry { 0xc89b61 } else { 0xe4c181 }).mask(BRONS).ror(
                    point(i, j),
                    point(i, j + 1),
                    0.029,
                    0.029,
                    4,
                );
            }
        }
        let collar = centre + Y * 0.15;
        b.f(GOLD)
            .mask(BRONS)
            .kon(collar, shaft + 0.245, shaft + 0.35, 0.105, n);
    }
    let top = centre + Y * r.rise;
    b.f(GOLD).mask(BRONS).kon(
        top - Y * 0.11,
        if large { 0.20 } else { 0.083 },
        0.,
        if large { 1.15 } else { 0.6 },
        6,
    );
    if lod == 2 {
        return;
    }
    for f in [0.05, 0.18, 0.85, 0.94] {
        let extent = shaft + if large { 0.19 } else { 0.12 };
        b.f(if f < 0.1 || f > 0.9 { p.trim } else { p.stone }).kon(
            centre - Y * (f * depth),
            extent,
            extent,
            if large { 0.11 } else { 0.16 },
            n,
        );
    }
    if lod == 1 {
        return;
    }
    let count = if large { 16 } else { 6 };
    for k in 0..count {
        b.med(
            M4::flytt(centre).mul(&M4::ry(TAU * k as f32 / count as f32)),
            |b| {
                let at = -Y * depth * 0.49 + Z * (shaft + 0.018);
                let v = if large { 0.77 } else { 0.86 };
                let w = if large { 0.30 } else { 0.145 };
                b.f(if dry { 0x253348 } else { 0x23515d }).fyr(
                    at - X * w - Y * v,
                    at + X * w - Y * v,
                    at + X * w + Y * v,
                    at - X * w + Y * v,
                );
                b.f(p.trim)
                    .tri(at - X * w + Y * v, at + X * w + Y * v, at + Y * (v + 0.27));
                if large {
                    b.f(GOLD)
                        .mask(BRONS)
                        .lada(at + X * (w * 1.52), 0.035, v * 1.39, 0.038);
                }
            },
        );
    }
}

// Three different exposed frames wrap the occupied rectangular floors.
// The porter sees the underside of the overhang. Its upper face is seen
// from the wing. All projecting braces begin above the shop entrance.
fn exchange(
    b: &mut B,
    p: &Pigment,
    w: f32,
    z: f32,
    floors: u8,
    face: usize,
    style: usize,
    lod: u8,
) {
    let count = floors as usize;
    let h = STOREY * floors as f32;
    let steel = |b: &mut B, c: u32, at: Vec3, e: Vec3| slab(b.f(c).mask(STEEL), at, e);
    let rod = |b: &mut B, a: Vec3, c: Vec3, r: f32| {
        b.f(p.beam)
            .mask(STEEL)
            .ror(a, c, r, r, if lod == 0 { 5 } else { 3 });
    };
    let station = |i: usize| i as f32 / count as f32;
    let frame = |x: f32, y: f32, offset: f32| vec3(x, y, z + offset);
    let skin = |u: f32, t: f32| {
        let phase = FRAC_PI_2 * face as f32 + u * 0.77;
        let wave = (TAU * t * 0.86 + phase).sin();
        match style {
            0 => 0.35 + 0.9 * wave.max(0.) + 0.61 * t,
            1 => 1.03 + 0.77 * wave,
            _ => {
                if (t * 3.).floor() as i32 % 2 == 0 {
                    0.52
                } else {
                    1.38
                }
            }
        }
    };
    if lod == 2 {
        // Keep the full-height spine or the horizontal shelf profile at range.
        for sign in [-1., 1.] {
            steel(
                b,
                p.beam,
                frame(sign * (w - 0.18), h * 0.5, 0.12),
                vec3(0.20, h * 0.5, 0.16),
            );
        }
        let bands = if style == 2 { 3 } else { 2 };
        for i in 1..=bands {
            steel(
                b,
                p.beam,
                frame(0., h * i as f32 / bands as f32, 0.38),
                vec3(w + 0.4, 0.26, 0.42),
            );
        }
        return;
    }
    // A continuous spandrel changes shade and reach as the facades turn.
    for i in 1..=count {
        let t = station(i);
        let y = STOREY * i as f32;
        let segments = if style == 1 { 6 } else { 2 };
        let at = |j: usize| {
            let u = j as f32 * 2. / segments as f32 - 1.;
            frame(u * w, y, skin(u, t))
        };
        let depth = if style == 2 && i % 3 == 0 { 0.34 } else { 0.15 };
        for j in 0..segments {
            let a = at(j);
            let c = at(j + 1);
            let up = Y * depth;
            let (l, r) = (a.with_z(z), c.with_z(z));
            b.f(if style == 2 && i % 3 != 0 {
                p.stone
            } else {
                p.beam
            })
            .mask(STEEL);
            b.fyr(a - up, c - up, c + up, a + up);
            if lod == 0 {
                b.fyr(a + up, c + up, r + up, l + up);
                b.fyr(l - up, r - up, c - up, a - up);
            }
        }
        let dark = if style == 0 { p.stone } else { p.lime };
        if lod == 0 {
            steel(b, dark, frame(0., y - 0.07, 0.035), vec3(w, 0.17, 0.064));
        }
    }
    if face == 0 {
        steel(b, p.stone, frame(0., 3.18, 1.14), vec3(3.3, 0.14, 1.26));
        steel(b, p.trim, frame(0., 3.12, 2.38), vec3(3.3, 0.052, 0.05));
        for hand in [-1., 1.] {
            steel(
                b,
                p.beam,
                frame(hand * 1.52, 1.5, 0.14),
                vec3(0.093, 1.5, 0.18),
            );
            if lod == 0 {
                b.f(0xffdb94)
                    .mask(GLOD)
                    .lada(frame(hand * 1.52, 1.73, 0.345), 0.034, 1.02, 0.019);
            }
        }
    }
    for side in [-1., 1.] {
        let x = (w - 0.1) * side;
        steel(
            b,
            p.beam,
            frame(x, h * 0.5, 0.15),
            vec3(0.24, h * 0.5, 0.23),
        );
    }
    match style {
        0 => {
            // Alternating diagrid. The most exposed face carries twin fins.
            let mut j = 1;
            let mut side = 1.;
            while j < count {
                let k = (j + 3).min(count);
                for i in [-1., 1.] {
                    let edge = |s: f32, y: usize| {
                        let u = 0.5 * (i + s * 0.97);
                        frame(w * u, STOREY * y as f32, skin(u, station(y)) + 0.10)
                    };
                    rod(b, edge(side, j), edge(-side, k), 0.145);
                    if lod == 0 {
                        rod(b, edge(-side, j), edge(side, k), 0.08);
                    }
                }
                side = -side;
                j = k;
            }
        }
        1 => {
            // Curved twisting shade vanes. Their sweep changes direction
            // independently of the vertical columns behind the glazing.
            for j in 0..=4 {
                let u = (j as f32 - 2.) * 0.40;
                let tip = |i: usize| {
                    let t = station(i);
                    let a = u + 0.153 * (t * TAU + face as f32 * FRAC_PI_2).sin();
                    frame(w * a, i as f32 * STOREY, skin(a, t) + 0.085)
                };
                for i in 1..count {
                    let a = tip(i);
                    let c = tip(i + 1);
                    let d = X * 0.147;
                    b.f(p.beam).mask(STEEL).fyr(a - d, a + d, c + d, c - d);
                    if lod == 0 {
                        b.f(p.stone).mask(STEEL).fyr(a + d, a - d, c - d, c + d);
                        b.f(p.lime).mask(STEEL).fyr(
                            a - d,
                            c - d,
                            (c - d).with_z(z),
                            (a - d).with_z(z),
                        );
                    }
                }
            }
        }
        _ => {
            // Three-floor bronze frames are offset like stacked cargo.
            for i in (1..count).step_by(3) {
                let top = (i + 3).min(count);
                let d = STOREY * (top - i) as f32 * 0.5;
                let sign = if (face + i) % 2 == 0 { 1. } else { -1. };
                let c = frame(w * sign * 0.22, STOREY * i as f32 + d, 1.41);
                for hand in [-1., 1.] {
                    steel(b, p.beam, c + hand * X * w * 0.71, vec3(0.21, d, 0.24));
                    steel(
                        b,
                        p.beam,
                        c + hand * Y * d,
                        vec3(0.71 * w + 0.21, 0.17, 0.24),
                    );
                }
                if lod == 0 {
                    for j in 0..6 {
                        steel(
                            b,
                            p.trim,
                            c + X * sign * (w * 0.60 - j as f32 * 0.37),
                            vec3(0.04, d, 0.09),
                        );
                    }
                }
            }
        }
    }
}
