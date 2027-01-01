//! What stands out from a plain wall: a battered plinth, the ends of the joists
//! and the things people lean against a house. The wall itself stays the host's.
use super::*;

pub(super) fn draw(b: &mut B, h: &Building, p: &Pigment, lod: u8) {
    if !skyline::everyday(h) || h.kind == Use::Tent {
        return;
    }
    let near = lod == 0;
    let mut door = None;
    parts(h, |part| {
        if part.tag == Tag::Door && (part.centre.z + part.half.z - h.hz).abs() < 0.1 && part.centre.y < STOREY {
            door = Some((part.centre.x, part.half.x));
        }
    });
    let (dx, dw) = door.unwrap_or((0., 1.));
    let tall = 0.5 + 0.06 * (h.seed % 5) as f32;
    let stone = mix(p.stone, p.lime, 30);
    for side in 0..4 {
        let (w, d) = if side % 2 == 0 { (h.hx, h.hz) } else { (h.hz, h.hx) };
        b.med(M4::ry(side as f32 * FRAC_PI_2), |b| {
            // The front stops at the door and starts again on its far side.
            let runs = if side == 0 {
                [(-w, dx - dw - 0.2), (dx + dw + 0.2, w)]
            } else {
                [(-w, w), (0., 0.)]
            };
            for (a, c) in runs {
                if c - a < 0.3 {
                    continue;
                }
                let (lo, hi) = (a - if a <= -w { 0.2 } else { 0. }, c + if c >= w { 0.2 } else { 0. });
                let foot = vec3(0., -h.foundation.min(1.2), d + 0.22);
                let top = vec3(0., tall, d + 0.07);
                b.f(stone).fyr(foot + X * lo, foot + X * hi, top + X * hi, top + X * lo);
                b.f(mix(p.stone, LINEN, 70)).fyr(top + X * lo, top + X * hi, vec3(hi, tall + 0.06, d), vec3(lo, tall + 0.06, d));
                if !near {
                    continue;
                }
                // Single stones of other colours, none of them level with the next.
                let n = ((c - a) * 0.55) as u32;
                for k in 0..n {
                    let q = h.seed.wrapping_add(k * 977 + side * 131).wrapping_mul(0x9e37_79b9) >> 9;
                    let u = (k as f32 + 0.25 + (q % 64) as f32 / 128.) / n as f32;
                    let (m, up) = (a + (c - a) * u, 0.12 + (q >> 6 & 31) as f32 / 90.);
                    let (r, t) = (0.17 + (q >> 11 & 15) as f32 / 90., 0.08);
                    let out = d + 0.23 - 0.15 * (up + 0.3) / (tall + 0.3);
                    b.f(mix(stone, if q & 1 == 0 { p.beam } else { LINEN }, 44 + (q >> 3 & 31)));
                    line(b, vec3(m - r, up, out), vec3(m + r, up, out), t);
                }
            }
            // Joists run one way, from the street to the yard, and show under every upper floor.
            if !near || side % 2 == 1 {
                return;
            }
            for level in 1..h.floors {
                let n = (w * 1.1) as i32;
                for k in 0..=n {
                    let at = vec3((k as f32 / n as f32 * 2. - 1.) * (w - 0.2), level as f32 * STOREY - 0.3, d);
                    let (r, f) = (X * 0.085, Z * 0.24);
                    let (u, q) = (Y * 0.08, at + f);
                    b.f(p.board).fyr(q - r - u, q + r - u, q + r + u, q - r + u);
                    b.f(p.beam).fyr(at - r - u * 2.6, at + r - u * 2.6, q + r - u, q - r - u);
                    b.fyr(at - r - u * 2.6, q - r - u, q - r + u, at - r + u);
                    b.fyr(q + r - u, at + r - u * 2.6, at + r + u, q + r + u);
                }
            }
        });
    }
}

/// The end wall of a row. It may stand against the next house, so everything here
/// lies within the plaster: painted plinth and bands, bricked-up windows, wall anchors.
pub(super) fn gable_end(b: &mut B, h: &Building, p: &Pigment) {
    let top = h.floors as f32 * STOREY;
    for s in [1., -1.] {
        b.med(M4::ry(s * FRAC_PI_2), |b| {
            let w = h.hz;
            let mut flat = |colour: u32, x: f32, y: f32, hx: f32, hy: f32, out: f32| {
                rows::plate(b.f(colour), vec3(x, y, h.hx + out), hx, hy);
            };
            let stone = mix(p.stone, p.beam, 70);
            flat(stone, 0., 0.3, w, 0.42, 0.016);
            flat(mix(p.stone, LINEN, 90), 0., 0.75, w, 0.045, 0.022);
            for floor in 0..h.floors {
                let y = floor as f32 * STOREY;
                if floor > 0 { flat(p.trim, 0., y - 0.06, w, 0.09, 0.02); }
                // Quoins, long and short by turns.
                for k in 0..6 {
                    let long = if k % 2 == 0 { 0.34 } else { 0.21 };
                    for e in [-1., 1.] { flat(mix(p.stone, LINEN, 40 + 20 * (k % 3)), e * (w - long), y + 0.25 + k as f32 * STOREY / 6., long, STOREY / 14., 0.014); }
                }
                let n = (w / 2.1).floor().max(1.) as i32;
                for k in 0..n {
                    let lot = h.seed.wrapping_add(k as u32 * 71 + floor as u32 * 13).wrapping_mul(0x9e37_79b9) >> 20;
                    let x = ((k as f32 + 0.5) / n as f32 * 2. - 1.) * (w - 0.9);
                    // One anchor per tie beam, and here and there a window that was taxed and bricked up.
                    if lot % 3 != 0 {
                        let (x, y) = (x, y + 1.72);
                        flat(p.trim, x, y, 0.58, 0.80, 0.018);
                        flat(mix(p.lime, p.beam, 64), x, y, 0.47, 0.69, 0.024);
                        for r in -2..=2 { flat(mix(p.lime, p.beam, 104), x + if r % 2 == 0 { 0. } else { 0.05 }, y + r as f32 * 0.25, 0.42, 0.012, 0.028); }
                        flat(stone, x, y - 0.88, 0.68, 0.07, 0.026);
                    }
                    flat(IRON, x, y + STOREY - 0.42, 0.035, 0.2, 0.026);
                    flat(IRON, x, y + STOREY - 0.42, 0.14, 0.03, 0.026);
                }
            }
            flat(p.trim, 0., top - 0.1, w, 0.1, 0.02);
        });
    }
}
