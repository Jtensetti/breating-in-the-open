//! Houses with corners: Brindlewick in plaster and mossed tile against plate
//! E1, Crow's Rest in tarred logs under snow against F1, Reedle in pale
//! sandstone against G1 and G2, and Leth in limewash under red tile against J1. Measures are metres, the door faces +Z, and
//! the outline comes from `villages::form`.
use super::kettle::{arch, casement, door, dressed, CHUNKY, flames, panel, pick, window};
use crate::bygg::{B, GLOD, HEARTH_PANE, M4, ROOF, rgb};
use crate::kit::BRONS;
use karna::brus::hash;
use karna::varld::villages::{self, House};
use karna::{Vec3, vec3};
use std::f32::consts::{FRAC_PI_2, PI, TAU};

const CROW: usize = 2;
const REEDLE: usize = 3;
const LETH: usize = villages::TRADE;
/// Dressed stone of each village, warm where the sun comes from.
pub(crate) const STONE: [[u32; 6]; 5] = [
    [0x75675a, 0x83725f, 0x66584f, 0x594b45, 0x8b7661, 0x6f5d52],
    [0xb3a684, 0xa39a7c, 0xc2b28c, 0x8f8d70, 0xb5a078, 0x9c9473],
    [0x6d6a72, 0x7b7780, 0x5d5b66, 0x86808a, 0x737079, 0x66636d],
    [0xe6cba0, 0xd9ba8c, 0xefdab4, 0xcfac7e, 0xe2c496, 0xdcbf94],
    [0xcdbfa9, 0xbcae9b, 0xddd0b8, 0xaba095, 0xc6b598, 0xb4a89c],
];
pub(crate) const JOINT: [u32; 5] = [0x54464c, 0x5f5a48, 0x3d3b46, 0xa07c5c, 0x7d7274];
const TILE: [[u32; 5]; 5] = [
    [0x8e3b2f; 5],
    [0xa98559, 0x9a774e, 0x9c8350, 0xb49163, 0x8c7248],
    [0x554640, 0x625148, 0x4b3f3c, 0x6b594d, 0x5b4b45],
    [0xbf6440, 0xd07a4c, 0xb0583a, 0xc86c44, 0xa95236],
    [0xbc5638, 0xcb6a43, 0xa84830, 0xd47a4e, 0x9c4430],
];
const TIMBER: [u32; 5] = [0x6b4630, 0x6a4a33, 0x4b3530, 0x8a5f40, 0x6e4a32];
const SNOW: u32 = 0xe9f1fb;
const RED: u32 = 0xb5352c;

fn quarter(b: &mut B, k: usize, f: impl FnOnce(&mut B)) { b.med(M4::ry(k as f32 * FRAC_PI_2), f); }

/// Laid stone on a flat wall at depth `z`. `open` leaves a hole.
pub(crate) fn blocks(b: &mut B, home: usize, (w, z): (f32, f32), (y0, y1): (f32, f32), size: f32, near: bool, open: &dyn Fn(f32, f32) -> bool) {
    let salt = (w * 31. + z * 17. + y0 * 7.) as i32;
    if !near {
        let n = (w * 2. / 2.2).ceil() as i32;
        for k in 0..n {
            let (a, c) = (-w + 2. * w * k as f32 / n as f32, -w + 2. * w * (k + 1) as f32 / n as f32);
            b.f(pick(STONE[home], k, salt)).fyr(vec3(a, y0, z), vec3(c, y0, z), vec3(c, y1, z), vec3(a, y1, z));
        }
        return;
    }
    let from = b.nat.p.len();
    b.f(JOINT[home]).fyr(vec3(-w, y0, z - 0.03), vec3(w, y0, z - 0.03), vec3(w, y1, z - 0.03), vec3(-w, y1, z - 0.03));
    let size = size * CHUNKY;
    let rows = ((y1 - y0) / (size * 0.6)).round().max(1.) as i32;
    let n = (w * 2. / size).round().max(1.) as i32;
    for r in 0..rows {
        let (lo, hi) = (y0 + (y1 - y0) * r as f32 / rows as f32, y0 + (y1 - y0) * (r + 1) as f32 / rows as f32);
        for k in 0..=n {
            let j = |m: i32| hash(salt + k * 13 + m, r * 29 + m) - 0.5;
            // Some stones are long and some short. A neighbour gives up what this one takes.
            let at = |k: i32| (-w + 2. * w * (k as f32 - 0.5 * (r % 2) as f32 + 0.5 * (hash(k * 5 + salt, r * 23) - 0.5)) / n as f32).clamp(-w, w);
            let (a, c) = (if k == 0 { -w } else { at(k) } + 0.012, if k == n { w } else { at(k + 1) } - 0.012);
            if c - a < 0.12 || open((a + c) * 0.5, (lo + hi) * 0.5) { continue; }
            // What lies in the ground only has to close the wall.
            if hi < -0.7 { b.f(pick(STONE[home], salt + k * 7, r)).fyr(vec3(a, lo, z), vec3(c, lo, z), vec3(c, hi, z), vec3(a, hi, z)); continue; }
            dressed(b, pick(STONE[home], salt + k * 7, r), (c - a, hi - lo - 0.03), salt + k * 7 + r * 131, 0.05 + 0.06 * (j(1) + 0.5), &|x, y, d| vec3(a + x, lo + 0.015 + y, z - 0.02 + d));
        }
    }
    b.nat.weld(from);
}

/// The outline of a pitched roof: height above the eave at the share `t` of
/// the way from wall to ridge. It sweeps out below the wall plate.
fn pitch(t: f32) -> f32 { if t < 0. { t * 0.62 } else { t * (0.84 + 0.16 * t) } }

/// Two slopes of uneven tiles with the ridge along z. `shade` is the village.
pub(crate) fn roof(b: &mut B, home: usize, (hx, hz): (f32, f32), (eave, ridge): (f32, f32), near: bool) {
    let rise = ridge - eave;
    let over = 0.55 / hx;
    let depth = hz + 0.5;
    let p = |s: f32, t: f32, z: f32, lift: f32| {
        // The ridge is a tree trunk that has settled between the gables.
        let sag = 0.05 * rise * ((z / depth).powi(2) - 1.) * t.max(0.);
        vec3(s * (hx * (1. - t) + lift * 0.7), eave + rise * pitch(t) + sag + lift * 0.7, z)
    };
    let wood = TIMBER[home];
    let bands = if near { 6 } else { 3 };
    for s in [-1., 1.] {
        let quad = |b: &mut B, q: [Vec3; 4]| if s > 0. { b.fyr(q[0], q[1], q[2], q[3]) } else { b.fyr(q[3], q[2], q[1], q[0]) };
        for i in 0..bands {
            let t = |i: i32| -over + (1. + over) * i as f32 / bands as f32;
            for j in 0..2 {
                let (z0, z1) = (-depth + depth * j as f32, -depth + depth * (j + 1) as f32);
                let (t0, t1) = (t(i), t(i + 1));
                b.f(if near { rgb_mix(TILE[home][0], 0x1a1016, 0.35) } else { pick(TILE[home], i, j) }).mask(ROOF);
                quad(b, [p(s, t0, z1, 0.), p(s, t0, z0, 0.), p(s, t1, z0, 0.), p(s, t1, z1, 0.)]);
                b.f(rgb_mix(wood, 0x1a1016, 0.3));
                quad(b, [p(s, t0, z0, -0.16), p(s, t0, z1, -0.16), p(s, t1, z1, -0.16), p(s, t1, z0, -0.16)]);
            }
        }
        // The thick edge of the lowest course.
        b.f(rgb_mix(TILE[home][2], 0x1a1016, 0.2));
        quad(b, [p(s, -over, depth, -0.16), p(s, -over, -depth, -0.16), p(s, -over, -depth, 0.02), p(s, -over, depth, 0.02)]);
        // Barge boards close the gables.
        for (e, z) in [(1., depth), (-1., -depth)] {
            for i in 0..bands {
                let t = |i: i32| -over + (1. + over) * i as f32 / bands as f32;
                let (a, c) = (p(s, t(i), z, 0.05), p(s, t(i + 1), z, 0.05));
                let (al, cl) = (a - Vec3::Y * 0.34, c - Vec3::Y * 0.34);
                let o = Vec3::Z * e * 0.05;
                b.f(wood);
                if s * e > 0. { b.fyr(al + o, a + o, c + o, cl + o); b.fyr(a - o, al - o, cl - o, c - o); } else { b.fyr(cl + o, c + o, a + o, al + o); b.fyr(c - o, cl - o, al - o, a - o); }
            }
        }
        if near {
            // Larger shingles on a larger roof.
            let size = if home == CROW { 0.8 } else { 0.6 } + 0.03 * (depth - 4.).max(0.);
            let slope = (hx + 0.55).hypot(rise);
            let rows = (slope / size).round() as i32;
            let cols = (depth * 2. / (size * 1.1)).round() as i32;
            // Snow covers the upper courses of Crow's Rest.
            let bare = if home == CROW { 3 } else { rows };
            for r in 0..bare {
                let t = |r: f32| -over + (1. + over) * r / rows as f32;
                for k in 0..cols {
                    let j = |m: i32| hash(k * 31 + m + s as i32, r * 57 + cols) - 0.5;
                    let at = |k: f32| (-depth + 2. * depth * k / cols as f32).clamp(-depth, depth);
                    let half = 0.5 * (r % 2) as f32;
                    let (z0, z1) = (at(k as f32 + half) + 0.012, at(k as f32 + 1. + half) - 0.012);
                    if z1 - z0 < 0.05 { continue; }
                    let (lo, hi) = (t(r as f32 + 0.18 * j(1)).max(-over - 0.01), t(r as f32 + 1.2).min(1.));
                    let lift = 0.1 + 0.05 * j(2);
                    // Moss settles in the lower, wetter courses.
                    let c = if home == 1 && hash(k / 3 + 5, r / 2 + cols) > 0.55 + 0.45 * r as f32 / rows as f32 { [0x8c8a46, 0xa2974e, 0x7c7d42][(k + r) as usize % 3] } else { pick(TILE[home], k * 7 + r, rows) };
                    b.f(c).mask(ROOF);
                    quad(b, [p(s, lo, z1, lift), p(s, lo, z0, lift), p(s, hi, z0, 0.03), p(s, hi, z1, 0.03)]);
                    b.f(rgb_mix(c, 0x1a1016, 0.35));
                    quad(b, [p(s, lo, z1, 0.), p(s, lo, z0, 0.), p(s, lo, z0, lift), p(s, lo, z1, lift)]);
                }
            }
        }
        if home == CROW {
            // A heavy blanket with a broken lower edge.
            let n = if near { 10 } else { 3 };
            let low = |k: i32| -0.02 + 0.15 * hash(k * 3, (hx * 9.) as i32 + s as i32);
            let thick = 0.3;
            for k in 0..n {
                let z = |k: i32| -depth - 0.06 + (2. * depth + 0.12) * k as f32 / n as f32;
                let (a, c, l0, l1) = (z(k), z(k + 1), low(k), low(k + 1));
                let (m0, m1) = (l0 + 0.06, l1 + 0.06);
                b.f(SNOW).mask(ROOF);
                quad(b, [p(s, m1, c, thick), p(s, m0, a, thick), p(s, 0.55, a, thick), p(s, 0.55, c, thick)]);
                quad(b, [p(s, 0.55, c, thick), p(s, 0.55, a, thick), p(s, 1., a, thick), p(s, 1., c, thick)]);
                b.f(0xc3d4ec);
                quad(b, [p(s, l1, c, 0.02), p(s, l0, a, 0.02), p(s, m0, a, thick), p(s, m1, c, thick)]);
                if near && k % 2 == 0 { let q = p(s, -over, (a + c) * 0.5, 0.); b.f(0xbfdcf0).ror(q, q - Vec3::Y * (0.25 + 0.3 * hash(k, 9)), 0.05, 0., 4); }
            }
            b.f(0xc3d4ec);
            for (e, z) in [(1., depth + 0.06), (-1., -depth - 0.06)] {
                let end = if e > 0. { low(n) } else { low(0) } + 0.06;
                let q = [p(s, end, z, 0.), p(s, 0.55, z, 0.), p(s, 0.55, z, thick), p(s, end, z, thick)];
                let m = [p(s, 0.55, z, 0.), p(s, 1., z, 0.), p(s, 1., z, thick), p(s, 0.55, z, thick)];
                for q in [q, m] { if s * e > 0. { b.fyr(q[3], q[2], q[1], q[0]) } else { b.fyr(q[0], q[1], q[2], q[3]) } }
            }
        }
    }
    let top = |z: f32| p(1., 1., z, 0.) + Vec3::Y * if home == CROW { 0.26 } else { 0.08 };
    let n = if near { (depth * 2. / 0.7) as i32 } else { 2 };
    for k in 0..n {
        let z = |k: i32| -depth + 2. * depth * k as f32 / n as f32;
        b.f(if home == CROW { SNOW } else { pick(TILE[home], k, 77) }).mask(ROOF).ror(top(z(k)), top(z(k + 1)) + Vec3::Y * 0.03, 0.17, 0.15, 5);
    }
}
fn rgb_mix(a: u32, c: u32, t: f32) -> u32 {
    let (a, c) = (rgb(a), rgb(c));
    (0..3).fold(0, |h, k| h << 8 | ((a[k] + (c[k] - a[k]) * t) * 255.) as u32)
}

/// Upright boards that fill the triangle under the roof.
fn gable(b: &mut B, home: usize, hx: f32, z: f32, (eave, ridge): (f32, f32), near: bool) {
    let n = if near { (hx * 2. / 0.34).round() as i32 } else { 6 };
    let at = |k: i32| -hx + 2. * hx * k as f32 / n as f32;
    let y = |x: f32| eave + (ridge - eave) * pitch(1. - x.abs() / hx) - 0.1;
    let tone: [u32; 4] = if home == 1 { [0xd9bd86, 0xcfae76, 0xe2c994, 0xc6a46c] } else { [0x52423c, 0x5d4b43, 0x493c38, 0x66534a] };
    for k in 0..n {
        let (a, c) = (at(k), at(k + 1));
        let d = if near { 0.03 * (k % 2) as f32 } else { 0. };
        b.f(pick(tone, k * 3, n)).fyr(vec3(a, eave - 0.05, z + d), vec3(c, eave - 0.05, z + d), vec3(c, y(c), z + d), vec3(a, y(a), z + d));
        if near { b.f(0x3a2a2a).fyr(vec3(a + 0.012, eave, z + 0.035), vec3(a - 0.012, eave, z + 0.035), vec3(a - 0.012, y(a), z + 0.035), vec3(a + 0.012, y(a), z + 0.035)); }
    }
    b.f(TIMBER[home]).lada(vec3(0., eave - 0.02, z + 0.06), hx, 0.12, 0.09);
}

/// Limewash between posts, rails and braces.
fn framed(b: &mut B, (w, z): (f32, f32), (y0, y1): (f32, f32), near: bool) {
    let wood = TIMBER[1];
    let n = (w * 2. / 1.7).round().max(2.) as i32;
    for k in 0..n {
        let at = |k: i32| -w + 2. * w * k as f32 / n as f32;
        let (a, c) = (at(k), at(k + 1));
        let mid = y0 + (y1 - y0) * (0.35 + 0.3 * hash(k, w as i32));
        // Damp climbs the lower half of the plaster.
        b.f(pick([0xd8c08e, 0xcdb380, 0xe0ca9a], k, 4)).fyr(vec3(a, y0, z), vec3(c, y0, z), vec3(c, mid, z), vec3(a, mid, z));
        b.f(pick([0xecdcb4, 0xe6d2a6, 0xf2e4c2], k, 9)).fyr(vec3(a, mid, z), vec3(c, mid, z), vec3(c, y1, z), vec3(a, y1, z));
        if near && (k == 0 || k == n - 1) {
            let (from, to) = if k == 0 { (c - 0.1, a + 0.1) } else { (a + 0.1, c - 0.1) };
            b.f(wood).ror(vec3(from, y0 + 0.1, z + 0.03), vec3(to, y1 - 0.5, z + 0.03), 0.075, 0.065, 4);
        }
    }
    for k in 0..=n {
        if !near && k > 0 && k < n { continue; }
        b.f(wood).lada(vec3(-w + 2. * w * k as f32 / n as f32, (y0 + y1) * 0.5, z + 0.03), 0.1, (y1 - y0) * 0.5, 0.06);
    }
    b.f(wood).lada(vec3(0., y0 + 0.06, z + 0.04), w, 0.1, 0.08).lada(vec3(0., y1 - 0.08, z + 0.04), w, 0.1, 0.08);
}

/// Squared logs with a dark seam. Their heads cross at the corners.
fn logs(b: &mut B, (w, z): (f32, f32), (y0, y1): (f32, f32), near: bool) {
    let n = ((y1 - y0) / if !near { 1. } else if w > 5. { 0.46 } else { 0.36 }).round().max(1.) as i32;
    let h = (y1 - y0) / n as f32;
    if near { b.f(0x2f2528).fyr(vec3(-w, y0, z - 0.01), vec3(w, y0, z - 0.01), vec3(w, y1, z - 0.01), vec3(-w, y1, z - 0.01)); }
    for k in 0..n {
        let y = y0 + h * k as f32;
        b.f(pick([0x594840, 0x655148, 0x4e403b, 0x6f5b4f], k * 5, (w * 10.) as i32));
        if !near { b.fyr(vec3(-w, y, z), vec3(w, y, z), vec3(w, y + h, z), vec3(-w, y + h, z)); continue; }
        let (a, c, e) = (h * 0.22, h * 0.78, 0.09);
        for (u, v, du, dv) in [(0.02, a, 0., e), (a, c, e, e), (c, h - 0.02, e, 0.)] { b.fyr(vec3(-w, y + u, z + du), vec3(w, y + u, z + du), vec3(w, y + v, z + dv), vec3(-w, y + v, z + dv)); }
        for s in [-1., 1.] { b.lada(vec3(s * (w + 0.13), y + h * 0.5, z - 0.1), 0.14, h * 0.42, 0.13); }
    }
}

/// Warm glass in a timber frame.
fn lattice(b: &mut B, (x, y): (f32, f32), (w, h): (f32, f32), z: f32, near: bool) {
    b.f(TIMBER[CROW] - 0x100c0a).lada(vec3(x, y, z + 0.06), w + 0.11, h + 0.11, 0.07);
    b.f(0xffbe62).mask(HEARTH_PANE).lada(vec3(x, y, z + 0.1), w, h, 0.05);
    if !near { return; }
    b.f(TIMBER[CROW]);
    for k in -1..=1 { b.lada(vec3(x + k as f32 * w * 0.5, y, z + 0.16), 0.028, h, 0.02); }
    b.lada(vec3(x, y, z + 0.16), w, 0.03, 0.02).lada(vec3(x, y - h - 0.1, z + 0.14), w + 0.2, 0.05, 0.14);
    b.f(SNOW).lada(vec3(x, y - h - 0.03, z + 0.15), w + 0.14, 0.035, 0.1);
}
/// Broad boards between two posts, with a lantern.
fn plank_door(b: &mut B, w: f32, y: f32, z: f32, near: bool) {
    b.f(0x402c2a).lada(vec3(0., y * 0.5, z + 0.04), w + 0.14, y * 0.5 + 0.1, 0.05);
    b.f(0x7a4b33).lada(vec3(0., y * 0.5, z + 0.09), w, y * 0.5, 0.05);
    b.f(TIMBER[CROW]);
    for s in [-1., 1.] { b.tapp(vec3(s * (w + 0.16), -0.3, z + 0.14), (0.15, 0.13), (0.12, 0.11), y + 0.5); }
    b.lada(vec3(0., y + 0.2, z + 0.16), w + 0.42, 0.13, 0.17);
    b.f(SNOW).lada(vec3(0., y + 0.36, z + 0.16), w + 0.44, 0.05, 0.19);
    b.f(0x7c7782).lada(vec3(0., 0.05, z + 0.5), w + 0.25, 0.09, 0.36);
    if !near { return; }
    b.f(0x4a3030);
    for k in -2..=2 { b.lada(vec3(k as f32 * w * 0.36, y * 0.5, z + 0.145), 0.012, y * 0.48, 0.008); }
    for h in [0.3, 0.75] { b.f(0x3b3238).lada(vec3(0., y * h, z + 0.15), w * 0.94, 0.04, 0.012); }
    b.f(0xcf9a4c).mask(BRONS).hjul(vec3(w * 0.6, 1., z + 0.18), 0.09, 0.022, 0.016, 8);
    b.f(0x3b3238).ror(vec3(w + 0.42, 2.2, z), vec3(w + 0.42, 2.25, z + 0.44), 0.03, 0.025, 4);
    b.f(0xffbf62).mask(GLOD).tapp(vec3(w + 0.42, 1.83, z + 0.44), (0.09, 0.09), (0.11, 0.11), 0.24);
    b.f(0x3b3238).tapp(vec3(w + 0.42, 2.07, z + 0.44), (0.16, 0.16), (0.03, 0.03), 0.13);
}
/// Ivy, vine or roses from a root at the corner and up the wall.
pub(crate) fn climber(b: &mut B, x: f32, z: f32, tall: f32, of: [u32; 5], n: i32) {
    for k in 0..n {
        let h = (k as f32 + 0.5) / n as f32;
        let u = hash(k, 41) - 0.5;
        let size = 0.13 + 0.09 * hash(k, 47);
        let at = vec3(x + ((k % 3) as f32 - 1.) * (0.1 + 0.55 * h) + u * 0.3, tall * h, z + 0.06);
        for m in 0..9 {
            // Pointed leaves that hang from the stem and overlap.
            let j = |s: i32| hash(k * 11 + m, s + k) - 0.5;
            let p = at + vec3(j(3) * size * 4.2, j(5) * size * 4., 0.02 + 0.05 * (j(7) + 0.5));
            let (l, a) = (size * (0.85 + 0.5 * j(9)), j(11) * 1.9);
            let (down, side) = (vec3(a.sin(), -a.cos(), 0.25) * l, vec3(a.cos(), a.sin(), 0.) * l * 0.42);
            b.f(of[(k + m) as usize % 5]);
            b.fyr(p + down, p + side + down * 0.35, p - down * 0.2, p - side + down * 0.35);
        }
    }
}
const IVY: [u32; 5] = [0x6f8f3c, 0x8aa244, 0x5d7c38, 0xb3a63f, 0x7c9a40];
const VINE: [u32; 5] = [0x5f7f45, 0x71904f, 0xa9552f, 0x4f6f3e, 0xc06a38];

/// A cloth on two poles over a door or a bench. The front edge moves.
pub(crate) fn shade(b: &mut B, (w, d): (f32, f32), (back, front): (f32, f32), c: u32, near: bool) {
    let n = if near { 5 } else { 2 };
    let p = |i: i32, j: i32| {
        let (u, t) = (i as f32 / n as f32 * 2. - 1., j as f32 / n as f32);
        vec3(u * w, back + (front - back) * t - 0.35 * (1. - u * u) * (PI * t).sin() - 0.12 * (1. - u * u), d * (2. * t - 1.))
    };
    for i in 0..n {
        for j in 0..n {
            b.f(if i % 2 == 0 { c } else { rgb_mix(c, 0xffd9a0, 0.16) });
            b.duk(p(i, j + 1), p(i + 1, j + 1), p(i + 1, j), p(i, j));
        }
    }
    b.hung(|b| for i in 0..n {
        let (a, e) = (p(i, n), p(i + 1, n));
        b.f(rgb_mix(c, 0x401018, 0.2)).duk(a - Vec3::Y * (0.3 + 0.1 * (i % 2) as f32), e - Vec3::Y * 0.34, e, a);
    });
}

pub(super) fn build(b: &mut B, home: usize, house: House, near: bool) {
    let [hx, hz, eave, ridge] = villages::form(home, house).unwrap();
    match home {
        CROW => crow(b, house, (hx, hz), (eave, ridge), near),
        REEDLE => reedle(b, house, (hx, hz), (eave, ridge), near),
        LETH => leth(b, house, (hx, hz), (eave, ridge), near),
        _ => brindle(b, house, (hx, hz), (eave, ridge), near),
    }
}

fn brindle(b: &mut B, house: House, (hx, hz): (f32, f32), (eave, ridge): (f32, f32), near: bool) {
    let sill = 1.05;
    for k in 0..4 {
        let (w, z) = if k % 2 == 0 { (hx, hz) } else { (hz, hx) };
        quarter(b, k, |b| {
            blocks(b, 1, (w + 0.05, z + 0.05), (-1.6, sill), if hx > 4.2 { 0.95 } else { 0.72 }, near, &|_, _| false);
            framed(b, (w, z), (sill, eave), near);
        });
    }
    for k in [0, 2] { quarter(b, k, |b| gable(b, 1, hx, hz, (eave, ridge), near)); }
    roof(b, 1, (hx, hz), (eave, ridge), near);
    let of = &STONE[1];
    let side = |b: &mut B, k: usize, x: f32, y: f32| quarter(b, k, |b| { b.med(M4::flytt(vec3(x, y, 0.)), |b| if k == 0 { window(b, hz + 0.02, near, of) } else { casement(b, if k == 2 { hz } else { hx } + 0.02, near, of) }); });
    match house {
        House::Forge | House::Barn => {
            let (w, y) = (1.3, 1.5);
            arch(b, w, 0., y, hz + 0.1, 0.3, near, of);
            b.f(0x2a1d25);
            panel(b, w, 0., y, hz + 0.12, 8);
            if house == House::Forge {
                b.f(0x7a2a16);
                panel(b, 0.66, 0.7, 1.15, hz + 0.16, 6);
                flames(b, 0.74, hz + 0.04, 0.75, near);
                b.f(0x8d8470).lada(vec3(0., 0.4, hz + 0.2), 0.75, 0.36, 0.14);
            } else {
                // The bow of a boat waits under the arch.
                b.f(0x9c4a37).ror(vec3(0., 0.75, hz - 0.5), vec3(0., 1.1, hz + 0.7), 0.62, 0.05, if near { 8 } else { 5 });
                b.f(0xe0c894).ror(vec3(0., 0.98, hz - 0.5), vec3(0., 1.16, hz + 0.72), 0.5, 0.05, 6);
            }
            side(b, 1, -1., 0.4);
            side(b, 3, 1., 0.4);
        }
        _ => {
            door(b, hz + 0.05, near, of);
            for x in [-1.9, 1.9] { if x + 0.9 < hx && -x + 0.9 < hx { side(b, 0, x, 0.); } }
            for (k, x) in [(1, -1.6), (1, 1.5), (3, 0.), (2, 0.8)] { side(b, k, x, 0.); }
            if house == House::Inn {
                for (k, x) in [(0, -2.), (0, 0.), (0, 2.), (1, -2.), (1, 1.6), (3, 0.2)] { side(b, k, x, 2.55); }
                // A gallery where the washing dries.
                b.f(TIMBER[1]).lada(vec3(0., 3.05, hz + 0.45), hx * 0.86, 0.07, 0.45);
                for s in [-1., 1.] { b.ror(vec3(s * hx * 0.7, 2.2, hz), vec3(s * hx * 0.7, 3., hz + 0.75), 0.09, 0.08, 5); }
                b.lada(vec3(0., 3.95, hz + 0.84), hx * 0.86, 0.05, 0.05);
                let n = if near { 9 } else { 5 };
                for k in 0..n { b.lada(vec3(hx * 0.86 * (2. * k as f32 / (n - 1) as f32 - 1.), 3.5, hz + 0.84), 0.04, 0.44, 0.04); }
                b.hung(|b| for (k, c) in [0xf4e6d0, 0xe89a86, 0x5b7f92].into_iter().enumerate() {
                    let x = -2.6 + 1.9 * k as f32;
                    b.f(c).duk(vec3(x, 2.9, hz + 0.93), vec3(x + 0.95, 2.95, hz + 0.93), vec3(x + 0.95, 3.98, hz + 0.91), vec3(x, 3.98, hz + 0.91));
                });
            } else if house == House::Cottage {
                // Attic light in the gable.
                side(b, 0, 0., eave - 1.1);
            } else if near {
                // A net hangs to dry from the tie beam.
                for k in 0..12 { let x = -hx * 0.9 + 0.13 * k as f32; b.f(0xcbb078).ror(vec3(x, eave - 0.1, hz + 0.16), vec3(x + 0.5, 1.1 + 0.2 * (k % 3) as f32, hz + 0.2), 0.013, 0.013, 3).ror(vec3(x + 0.5, eave - 0.1, hz + 0.16), vec3(x, 1.1 + 0.2 * (k % 3) as f32, hz + 0.2), 0.013, 0.013, 3); }
            }
        }
    }
    if near {
        climber(b, -hx + 0.5, hz + 0.1, eave + 0.5, IVY, 20);
        quarter(b, 3, |b| climber(b, hz * 0.55, hx + 0.05, eave, IVY, 16));
    }
}

fn crow(b: &mut B, house: House, (hx, hz): (f32, f32), (eave, ridge): (f32, f32), near: bool) {
    let hall = house == House::Inn;
    let plinth = if hall { 0.9 } else { 0.55 };
    for k in 0..4 {
        let (w, z) = if k % 2 == 0 { (hx, hz) } else { (hz, hx) };
        quarter(b, k, |b| {
            blocks(b, CROW, (w + 0.12, z + 0.12), (-2., plinth), if hall { 1.15 } else { 0.85 }, near, &|_, _| false);
            logs(b, (w, z), (plinth, eave), near);
        });
    }
    for s in [-1., 1.] { for t in [-1., 1.] { b.f(TIMBER[CROW]).tapp(vec3(s * hx, plinth - 0.1, t * hz), (0.2, 0.2), (0.16, 0.16), eave - plinth + 0.2); } }
    for k in [0, 2] { quarter(b, k, |b| gable(b, CROW, hx, hz, (eave, ridge), near)); }
    roof(b, CROW, (hx, hz), (eave, ridge), near);
    // Ridge beams cross and rise past the roof. On the hall they are horns.
    for (k, z) in [(0, hz + 0.5), (2, hz + 0.5)] {
        quarter(b, k, |b| for s in [-1., 1.] {
            if hall {
                let mut a = vec3(s * 0.1, ridge - 0.3, z);
                for i in 1..=5 {
                    let t = i as f32 / 5.;
                    let c = vec3(s * (0.1 + 1.25 * (t * 2.1).sin()), ridge - 0.3 + 2.1 * t, z + 0.15 * t);
                    b.f(if i > 3 { 0xd8c7a6 } else { 0x3e2d2c }).ror(a, c, 0.24 - 0.17 * (t - 0.2), 0.24 - 0.17 * t, if near { 7 } else { 4 });
                    a = c;
                }
            } else {
                b.f(TIMBER[CROW]).ror(vec3(-s * 0.5, ridge - 0.75, z + 0.04 * s), vec3(s * 0.55, ridge + 0.75, z + 0.04 * s), 0.1, 0.07, 4);
            }
        });
    }
    let side = |b: &mut B, k: usize, x: f32, y: f32, w: f32, h: f32| quarter(b, k, |b| lattice(b, (x, y), (w, h), if k % 2 == 0 { hz } else { hx } + 0.06, near));
    match house {
        House::Inn => {
            plank_door(b, 1.15, 2.9, hz + 0.05, near);
            // The great window over the door, lit by the hearth inside.
            let (z, w, foot, y) = (hz + 0.1, 2.9, 5.6, 8.3);
            b.f(0x3e2d2c);
            panel(b, w + 0.35, foot - 0.2, y, z, 12);
            b.f(0xffb44e).mask(HEARTH_PANE);
            panel(b, w, foot, y, z + 0.05, 12);
            b.f(TIMBER[CROW]);
            for k in -3_i32..=3 { let x = k as f32 * w * 0.28; let top = y + (w * w - x * x).max(0.).sqrt(); b.lada(vec3(x, (foot + top) * 0.5, z + 0.1), 0.07, (top - foot) * 0.5, 0.05); }
            for h in [0.45, 1.] { b.lada(vec3(0., foot + (y - foot) * h, z + 0.1), w, 0.065, 0.05); }
            b.hjul(vec3(0., y + 0.9, z + 0.1), 1.25, 0.12, 0.05, if near { 14 } else { 8 });
            b.lada(vec3(0., foot - 0.25, z + 0.2), w + 0.5, 0.15, 0.25);
            b.f(SNOW).lada(vec3(0., foot - 0.07, z + 0.22), w + 0.5, 0.04, 0.24);
            // Carved posts stand before the wall and carry the tie beam.
            for s in [-1., 1.] {
                for x in [3.1, 5.9] {
                    b.f(TIMBER[CROW]).tapp(vec3(s * x, -0.5, hz + 0.28), (0.28, 0.24), (0.21, 0.18), eave + 0.6);
                    b.f(RED).lada(vec3(s * x, 3.1, hz + 0.3), 0.27, 0.16, 0.245);
                    if near { b.f(0xcf9a4c).mask(BRONS).lada(vec3(s * x, 2.88, hz + 0.3), 0.275, 0.035, 0.25).lada(vec3(s * x, 3.32, hz + 0.3), 0.275, 0.035, 0.25); }
                }
                b.folds(|b| { b.f(RED).duk(vec3(s * 4.5 - 0.7, 1.4, hz + 0.36), vec3(s * 4.5 + 0.7, 1.4, hz + 0.36), vec3(s * 4.5 + 0.7, 4.7, hz + 0.3), vec3(s * 4.5 - 0.7, 4.7, hz + 0.3)); });
            }
            for k in [1, 3] { for x in [-5.2, -1.8, 1.6, 5.] { side(b, k, x, 2.9, 0.65, 0.95); } }
        }
        House::Forge => {
            b.f(0x3a2a2a).lada(vec3(0., 1.15, hz + 0.1), 1.4, 1.25, 0.06);
            b.f(0x7a2a16).lada(vec3(0., 1., hz + 0.16), 0.9, 0.62, 0.02);
            flames(b, 0.72, hz + 0.02, 0.75, near);
            b.f(0x66636d).lada(vec3(0., 0.36, hz + 0.24), 1., 0.34, 0.2);
            b.f(TIMBER[CROW]).lada(vec3(0., 2.5, hz + 0.2), 1.75, 0.14, 0.2);
            for s in [-1., 1.] { b.tapp(vec3(s * 1.55, -0.3, hz + 0.2), (0.16, 0.15), (0.13, 0.12), 2.8); }
            for k in [1, 3] { side(b, k, 0., 1.5, 0.5, 0.45); }
        }
        House::Barn => {
            plank_door(b, 1.5, 2.2, hz + 0.05, near);
            for k in 0..(if near { 6 } else { 2 }) { b.f(pick([0xd9a94e, 0xc8963f, 0xe6bd68], k, 2)).klot(vec3(-2.9 + 0.35 * (k % 3) as f32, 0.3 + 0.3 * (k / 3) as f32, hz + 0.35), vec3(0.34, 0.26, 0.28), 0, 0.2); }
            side(b, 0, 0., eave + 1.1, 0.5, 0.4);
        }
        _ => {
            plank_door(b, 0.55, 1.95, hz + 0.05, near);
            let x = (hx + 0.9) * 0.5;
            for s in [-1., 1.] { side(b, 0, s * x - s * 0.02, 1.55, 0.5, 0.48); }
            side(b, 0, 0., eave + 0.95, 0.55, 0.5);
            for (k, x) in [(1, -1.4), (1, 1.4), (3, -1.2), (3, 1.5), (2, 0.)] { side(b, k, x, 1.5, 0.5, 0.45); }
        }
    }
}

fn reedle(b: &mut B, house: House, (hx, hz): (f32, f32), (eave, top): (f32, f32), near: bool) {
    let of = &STONE[REEDLE];
    for k in 0..4 {
        let (w, z) = if k % 2 == 0 { (hx, hz) } else { (hz, hx) };
        quarter(b, k, |b| {
            // The foot leans out like the rock it was cut from.
            blocks(b, REEDLE, (w + 0.14, z + 0.14), (-1.6, 0.5), 1.05, near, &|_, _| false);
            b.f(pick(STONE[REEDLE], k as i32, 2)).fyr(vec3(-w - 0.14, 0.5, z + 0.14), vec3(w + 0.14, 0.5, z + 0.14), vec3(w, 0.62, z), vec3(-w, 0.62, z));
            blocks(b, REEDLE, (w, z), (0.55, top), if hx > 4.2 { 1.4 } else { 0.95 }, near, &|_, _| false);
            // A string course and a parapet of uneven caps.
            b.f(0xf2dfba).lada(vec3(0., eave, z + 0.06), w + 0.1, 0.1, 0.1);
            let n = if near { (w * 2. / 0.9).round() as i32 } else { 1 };
            for i in 0..n {
                let x = -w + 2. * w * (i as f32 + 0.5) / n as f32;
                b.f(pick(STONE[REEDLE], i, k as i32 + 30)).lada(vec3(x, top + 0.04, z - 0.14), w / n as f32 * 0.97, 0.09 + 0.03 * hash(i, k as i32), 0.24);
            }
        });
    }
    b.f(0xcfa878).lada(vec3(0., eave + 0.05, 0.), hx - 0.2, 0.05, hz - 0.2);
    let side = |b: &mut B, k: usize, x: f32, y: f32| quarter(b, k, |b| { b.med(M4::flytt(vec3(x, y, 0.)), |b| if k == 0 { window(b, hz + 0.05, near, of) } else { casement(b, if k == 2 { hz } else { hx } + 0.05, near, of) }); });
    let dark = |b: &mut B, x: f32, w: f32, lo: f32, y: f32, z: f32| { b.med(M4::flytt(vec3(x, 0., 0.)), |b| {
        arch(b, w, lo, y, z + 0.06, 0.26, near, of);
        b.f(0x6a4038);
        panel(b, w, lo, y, z + 0.08, 8);
        b.f(0x3c2630);
        panel(b, w * 0.82, lo, y - 0.1, z + 0.1, 8);
    }); };
    match house {
        House::Forge => {
            dark(b, 0., 1.25, 0., 1.5, hz);
            b.f(0x7a2a16);
            panel(b, 0.66, 0.7, 1.15, hz + 0.16, 6);
            flames(b, 0.74, hz + 0.04, 0.75, near);
            b.f(0xcfac7e).lada(vec3(0., 0.4, hz + 0.22), 0.75, 0.36, 0.14);
            for s in [-1., 1.] { side(b, 0, s * 2.7, 0.2); }
        }
        House::Barn => {
            for x in [-2.1, 2.1] { dark(b, x, 1.2, 0., 1.6, hz); }
            for k in [1, 3] { side(b, k, 0., 0.9); }
        }
        House::Oven => {
            for x in [-2.9, 0., 2.9] { if x != 0. { dark(b, x, 0.95, 0., 1.7, hz); } }
            door(b, hz + 0.06, near, of);
            // Copper pipes wait to be tuned.
            for k in 0..5 { let (x, h) = (-2.3 + 0.22 * k as f32 - 0.9, 1.9 - 0.22 * k as f32); b.f([0xc36a39, 0xd88048][k % 2]).mask(BRONS).ror(vec3(x, 0.05, hz + 0.55), vec3(x + 0.06, h, hz + 0.24), 0.08, 0.085, if near { 7 } else { 4 }); }
            for k in [1, 3] { side(b, k, 0.6, 0.5); }
        }
        House::Inn => {
            door(b, hz + 0.06, near, of);
            for x in [-2.9, 2.9] { dark(b, x, 1.15, 0., 1.7, hz); }
            for x in [-3., -1., 1., 3.] { dark(b, x, 0.62, 4.1, 5.2, hz); }
            for k in [1, 2, 3] { for x in [-2.4, 0., 2.4] { side(b, k, x, 2.9); } side(b, k, 1., 0.); }
            // A skirt of red tiles over the gallery.
            for k in 0..4 {
                let (w, z) = if k % 2 == 0 { (hx, hz) } else { (hz, hx) };
                let n = if near { (w * 2. / 0.5) as i32 } else { 2 };
                quarter(b, k, |b| for i in 0..n {
                    let x = |i: i32| -w - 0.5 + (2. * w + 1.) * i as f32 / n as f32;
                    b.f(pick(TILE[REEDLE], i, k as i32)).mask(ROOF).fyr(vec3(x(i), 6.3, z + 0.6), vec3(x(i + 1), 6.3, z + 0.6), vec3(x(i + 1).clamp(-w, w), 6.85, z), vec3(x(i).clamp(-w, w), 6.85, z));
                    b.f(0x8a5f40).fyr(vec3(x(i + 1), 6.22, z + 0.6), vec3(x(i), 6.22, z + 0.6), vec3(x(i), 6.3, z), vec3(x(i + 1), 6.3, z));
                });
            }
        }
        House::Cottage => {
            b.med(M4::flytt(vec3(-0.9, 0., 0.)), |b| door(b, hz + 0.06, near, of));
            side(b, 0, 1.6, 0.);
            for (k, x) in [(1, -1.2), (1, 1.2), (3, 0.), (2, 0.8)] { side(b, k, x, 0.3); }
            // The stair to the roof, where people sleep in the hot months.
            for i in 0..(if near { 9 } else { 3 }) { let n = if near { 9. } else { 3. }; let h = eave * (i as f32 + 1.) / n; quarter(b, 2, |b| { b.f(pick(STONE[REEDLE], i, 60)).lada(vec3(-hx + 0.4 + (hx * 1.5) * i as f32 / n, h * 0.5 - 0.2, hz + 0.35), hx * 0.75 / n + 0.02, h * 0.5 + 0.2, 0.35); }); }
        }
    }
    if house != House::Barn && house != House::Forge {
        b.med(M4::flytt(vec3(if house == House::Cottage { -0.9 } else { 0. }, 0., hz + 0.5)), |b| shade(b, (1.25, 0.5), (2.95, 2.55), 0xd0583a, near));
    }
    if near {
        climber(b, hx - 0.6, hz + 0.08, eave * 0.85, VINE, 24);
    }
}

/// One face of limewash, stained where rain runs off the sills, with dressed corners.
fn limewash(b: &mut B, (w, z): (f32, f32), (y0, y1): (f32, f32), salt: i32, near: bool) {
    let (n, rows) = (if near { (w * 2. / 1.5).round() as i32 } else { 2 }, if near { ((y1 - y0) / 1.3).round().max(2.) as i32 } else { 2 });
    for r in 0..rows { for k in 0..n {
        let (x, y) = (|k: i32| -w + 2. * w * k as f32 / n as f32, |r: i32| y0 + (y1 - y0) * r as f32 / rows as f32);
        // Pale at the top, warm and damp at the foot.
        let c = if r == 0 { pick([0xcdb48c, 0xc4aa82, 0xd4bd98], k, salt) } else { pick([0xeddcba, 0xe6d3ae, 0xf1e3c6, 0xe0cba4], k * 3 + r, salt) };
        b.f(c).fyr(vec3(x(k), y(r), z), vec3(x(k + 1), y(r), z), vec3(x(k + 1), y(r + 1), z), vec3(x(k), y(r + 1), z));
    } }
    if !near { return; }
    let n = ((y1 - y0) / 0.46) as i32;
    for k in 0..n { for s in [-1., 1.] {
        let (half, h) = (if k % 2 == 0 { 0.34 } else { 0.22 }, (y1 - y0) / n as f32);
        b.f(pick(STONE[LETH], k * 3 + s as i32, salt)).lada(vec3(s * (w - half + 0.04), y0 + h * (k as f32 + 0.5), z + 0.01), half, h * 0.47, 0.05);
    } }
}

/// Merchants' houses: a stone ground floor for the goods, white rooms over it
/// and a low roof of red tile.
fn leth(b: &mut B, house: House, (hx, hz): (f32, f32), (eave, ridge): (f32, f32), near: bool) {
    let of = &STONE[LETH];
    for k in 0..4 {
        let (w, z) = if k % 2 == 0 { (hx, hz) } else { (hz, hx) };
        quarter(b, k, |b| {
            blocks(b, LETH, (w + 0.08, z + 0.08), (-1.6, 0.7), 0.95, near, &|_, _| false);
            limewash(b, (w, z), (0.7, eave), k as i32 + (hx * 9.) as i32, near);
            // A string course under every row of windows.
            for y in [2.95, 5.75] { if y + 1.5 < eave { b.f(of[2]).lada(vec3(0., y, z + 0.06), w + 0.08, 0.09, 0.08); } }
            b.f(of[0]).lada(vec3(0., eave - 0.1, z + 0.1), w + 0.14, 0.12, 0.12);
        });
    }
    // The wall goes on into the gable and has a round light there.
    for k in [0, 2] { quarter(b, k, |b| {
        b.f(0xe9d8b6);
        for s in [-1., 1.] { let (p, q, t) = (vec3(s * hx, eave, hz), vec3(0., eave, hz), vec3(0., ridge - 0.12, hz)); if s > 0. { b.tri(q, p, t) } else { b.tri(p, q, t) }; }
        b.f(of[1]).hjul(vec3(0., eave + (ridge - eave) * 0.38, hz + 0.05), 0.34, 0.1, 0.06, if near { 12 } else { 7 });
        b.f(0x4a3a44).ror(vec3(0., eave + (ridge - eave) * 0.38, hz), vec3(0., eave + (ridge - eave) * 0.38, hz + 0.04), 0.3, 0.3, 8);
    }); }
    roof(b, LETH, (hx, hz), (eave, ridge), near);
    let side = |b: &mut B, k: usize, x: f32, y: f32| quarter(b, k, |b| { b.med(M4::flytt(vec3(x, y, 0.)), |b| if k == 0 && y > 0. && y < 3. { window(b, hz + 0.02, near, of) } else { casement(b, if k % 2 == 0 { hz } else { hx } + 0.02, near && (k == 0 && y < 3. || y < 1.), of) }); });
    // Two leaves of plank under an arch. The goods go in here.
    let store = |b: &mut B, x: f32, w: f32, y: f32| { b.med(M4::flytt(vec3(x, 0., 0.)), |b| {
        arch(b, w, 0., y, hz + 0.1, 0.24, near, of);
        b.f(0x7a5236);
        panel(b, w, 0., y, hz + 0.13, 8);
        if !near { return; }
        b.f(0x4a3028).lada(vec3(0., (y + w) * 0.5, hz + 0.14), 0.02, (y + w) * 0.5, 0.012);
        for s in [-1., 1.] { for h in [0.5, y] { b.lada(vec3(s * w * 0.5, h, hz + 0.15), w * 0.42, 0.04, 0.012); } for m in 1..3 { b.lada(vec3(s * w * 0.33 * m as f32, y * 0.5, hz + 0.14), 0.01, y * 0.5, 0.008); } }
    }); };
    match house {
        House::Forge => {
            arch(b, 1.25, 0., 1.5, hz + 0.1, 0.3, near, of);
            b.f(0x33222a);
            panel(b, 1.25, 0., 1.5, hz + 0.12, 8);
            b.f(0x7a2a16);
            panel(b, 0.66, 0.7, 1.15, hz + 0.16, 6);
            flames(b, 0.74, hz + 0.04, 0.75, near);
            b.f(of[3]).lada(vec3(0., 0.4, hz + 0.22), 0.75, 0.36, 0.14);
            for (k, x) in [(0, -2.7), (0, 2.7), (1, 0.), (3, 0.)] { side(b, k, x, 0.5); }
        }
        House::Barn => {
            store(b, 0., 1.45, 1.6);
            for (k, x) in [(1, -2.), (1, 1.6), (3, 0.)] { side(b, k, x, 0.9); }
        }
        House::Cottage => {
            b.med(M4::flytt(vec3(-1.3, 0., 0.)), |b| door(b, hz + 0.05, near, of));
            side(b, 0, 1.3, 0.);
            for x in [-1.5, 1.5] { side(b, 0, x, 2.6); }
            for (k, x) in [(1, -1.6), (1, 1.5), (3, 0.), (2, 0.9)] { side(b, k, x, 0.1); side(b, k, -x, 2.6); }
        }
        _ => {
            let inn = house == House::Inn;
            store(b, if inn { -2.9 } else { -2.3 }, 1.05, 1.5);
            b.med(M4::flytt(vec3(0.6, 0., 0.)), |b| door(b, hz + 0.05, near, of));
            side(b, 0, if inn { 3.4 } else { 2.9 }, 0.);
            let rows: &[f32] = if inn { &[2.7, 5.5] } else { &[2.7] };
            for &y in rows { for x in [-0.62, 0., 0.62] { side(b, 0, x * hx, y); } for (k, w) in [(1, hz), (2, hx), (3, hz)] { for x in [-0.55, 0.05, 0.6] { side(b, k, x * w, y); } } }
            // A hoist beam over the store.
            let (x, y) = (if inn { -2.9 } else { -2.3 }, eave - 0.5);
            b.f(TIMBER[LETH]).lada(vec3(x, y, hz + 0.5), 0.1, 0.12, 0.6).ror(vec3(x, y - 0.7, hz), vec3(x, y - 0.1, hz + 0.9), 0.07, 0.07, 4);
            b.f(0xcbb487).ror(vec3(x, y, hz + 0.95), vec3(x, y - 1.3, hz + 0.95), 0.025, 0.025, 3);
            b.f(0xe4d6b4).klot(vec3(x, y - 1.65, hz + 0.95), vec3(0.4, 0.34, 0.25), 0, 0.1);
            if inn {
                // The sign of the exchange: a pair of pans.
                b.f(0xd9a05a).mask(BRONS).lada(vec3(0.6, 4.1, hz + 0.16), 0.85, 0.05, 0.05);
                for s in [-1., 1.] { b.kon(vec3(0.6 + s * 0.8, 3.5, hz + 0.2), 0.1, 0.3, 0.1, 8).ror(vec3(0.6 + s * 0.8, 4.1, hz + 0.18), vec3(0.6 + s * 0.8, 3.6, hz + 0.2), 0.015, 0.015, 3); }
            }
        }
    }
    if house != House::Barn && house != House::Forge {
        // Cloth over the door in the colours of the four roads.
        let c = [0xb9503a, 0x3d7f83, 0xc98f3a][(hx * 10.) as usize % 3];
        b.med(M4::flytt(vec3(if house == House::Cottage { -1.3 } else { 0.6 }, 0., hz + 0.5)), |b| shade(b, (1.2, 0.5), (2.85, 2.45), c, near));
    }
    if near { climber(b, hx - 0.6, hz + 0.06, eave * 0.8, VINE, 22); }
}

/// A white bell tower with a tiled cap, 17 m. The harbour reads the wind from its vane.
fn campanile(b: &mut B, near: bool) {
    let of = &STONE[LETH];
    for k in 0..4 { quarter(b, k, |b| {
        blocks(b, LETH, (2.7, 2.7), (-3., 1.6), 1.2, near, &|_, _| false);
        limewash(b, (2.5, 2.5), (1.6, 11.), k as i32, near);
        for y in [1.6, 6.2, 11.] { b.f(of[2]).lada(vec3(0., y, 2.6), 2.72, 0.14, 0.2); }
        for y in [1.4, 5.6] { b.med(M4::flytt(vec3(0., y, 0.)), |b| casement(b, 2.52, near, of)); }
        for s in [-1., 1.] { b.f(pick(STONE[LETH], k as i32, 3)).lada(vec3(s * 1.95, 12.5, 2.05), 0.5, 1.5, 0.45); }
        arch(b, 1.3, 11., 12.7, 2.1, 0.36, near, of);
        b.f(0xe9d8b6).lada(vec3(0., 14.35, 2.1), 2.45, 0.22, 0.4);
        for i in 0..(if near { 4 } else { 1 }) {
            let n = if near { 4. } else { 1. };
            let (r, y) = (|t: f32| 2.85 * (1. - t) + 0.02, |t: f32| 14.45 + 2. * t);
            let (t0, t1) = (i as f32 / n, (i + 1) as f32 / n);
            let lift = if near { 0.12 } else { 0. };
            b.f(pick(TILE[LETH], i, k as i32)).mask(ROOF).fyr(vec3(-r(t0), y(t0) + lift, r(t0)), vec3(r(t0), y(t0) + lift, r(t0)), vec3(r(t1), y(t1), r(t1)), vec3(-r(t1), y(t1), r(t1)));
            b.f(0x6c2f26).fyr(vec3(-r(t0), y(t0), r(t0)), vec3(r(t0), y(t0), r(t0)), vec3(r(t0), y(t0) + lift, r(t0)), vec3(-r(t0), y(t0) + lift, r(t0)));
        }
    }); }
    b.f(0x6e4a32).lada(vec3(0., 13.9, 0.), 2., 0.12, 0.12);
    let n = if near { 12 } else { 7 };
    for (y, r0, r1, t) in [(12., 0.8, 0.6, 0.6), (12.6, 0.6, 0.25, 0.7), (13.3, 0.1, 0.1, 0.6)] { b.f(0xe0a63c).mask(BRONS).kon(Vec3::Y * y, r0, r1, t, n); }
    b.f(0xe0a63c).mask(BRONS).ror(vec3(0., 16.3, 0.), vec3(0., 17.05, 0.), 0.04, 0.03, 4);
}

/// The landmark of a village, at the size its collision has.
pub(super) fn landmark(b: &mut B, home: usize, near: bool) {
    match home { CROW => watch(b, near), REEDLE => keep(b, near), LETH => campanile(b, near), _ => belfry(b, near) }
}

/// The bell of Brindlewick, 18 m. It counts the boats in through the fog.
fn belfry(b: &mut B, near: bool) {
    let of = &STONE[1];
    let h = 3.05;
    let none = |_: f32, _: f32| false;
    for k in 0..4 { quarter(b, k, |b| {
        blocks(b, 1, (h + 0.25, h + 0.25), (-3., 1.1), 1.4, near, &none);
        blocks(b, 1, (h, h), (1.1, 9.6), 1.25, near, &none);
        // A tall arch on each side, glazed with shade.
        arch(b, 1.05, 0.9, 3.4, h + 0.06, 0.24, near, of);
        b.f(0x4a5148);
        panel(b, 1.05, 0.9, 3.4, h + 0.08, 8);
        b.med(M4::flytt(vec3(0., 4.7, 0.)), |b| casement(b, h, near, of));
        for (y, d) in [(9.6, 0.34), (1.1, 0.16), (6.1, 0.1), (9.95, 0.2)].into_iter().take(if near { 4 } else { 1 }) { b.f(0xd8c79c).lada(vec3(0., y, h + d * 0.5), h + d, 0.13, d * 0.6 + 0.05); }
        // The open bell stage: two piers and an arch a side.
        for s in [-1., 1.] { b.f(pick(STONE[1], k as i32, 3)).lada(vec3(s * 2.15, 11.5, 2.3), 0.5, 1.6, 0.36); }
        arch(b, 1.6, 10., 11.9, 2.3, 0.36, near, of);
        b.f(0xc7b78e).lada(vec3(0., 14., 2.34), 2.65, 0.26, 0.34);
        b.f(0xe2d3aa).lada(vec3(0., 14.3, 2.5), 2.9, 0.1, 0.4);
        // Corner finials.
        if near { b.f(0xd8c79c).tapp(vec3(-h + 0.15, 10., h - 0.15), (0.3, 0.3), (0.2, 0.2), 0.9).klot(vec3(-h + 0.15, 11.1, h - 0.15), Vec3::splat(0.26), 0, 0.); }
        b.f(0xe2d3aa).tapp(vec3(-2.5, 14.4, 2.5), (0.22, 0.22), (0.05, 0.05), 1.1);
        if near { climber(b, -1.9 + k as f32, h + 0.05, 8. + k as f32 * 0.5, IVY, 18); }
    }); }
    b.f(0x5d5a48).lada(vec3(0., 9.9, 0.), 2.9, 0.06, 2.9);
    // The bell hangs from a beam across the stage.
    b.f(0x5a3f2e).lada(vec3(0., 13.4, 0.), 2.2, 0.14, 0.14);
    let n = if near { 14 } else { 7 };
    for (y, r0, r1, t) in [(11.1, 1.02, 0.8, 0.35), (11.45, 0.8, 0.62, 0.75), (12.2, 0.62, 0.3, 0.5), (12.7, 0.16, 0.16, 0.6)] { b.f(0xe0a63c).mask(BRONS).kon(Vec3::Y * y, r0, r1, t, n); }
    b.f(0x6b4a24).mask(BRONS).ror(vec3(0., 11.7, 0.), vec3(0., 10.9, 0.), 0.05, 0.13, 6);
    // Dome, lantern and a gilded ball.
    for i in 0..5 {
        let a = |i: i32| i as f32 / 5. * FRAC_PI_2;
        b.f([0xc98f3c, 0xd6a04a, 0xb98238, 0xd6a04a, 0xc98f3c][i as usize]).mask(ROOF).kon(Vec3::Y * (14.4 + 2.2 * a(i).sin()), 2.45 * a(i).cos(), (2.45 * a(i + 1).cos()).max(0.1), 2.2 * (a(i + 1).sin() - a(i).sin()), n);
    }
    b.f(0xe2d3aa).kon(Vec3::Y * 16.5, 0.45, 0.38, 0.7, 8);
    b.f(0xe8b850).mask(BRONS).kon(Vec3::Y * 17.2, 0.5, 0.05, 0.45, 8).klot(Vec3::Y * 17.75, Vec3::splat(0.16), 0, 0.);
}

/// The watch on the last rock of Crow's Rest, 13.5 m.
fn watch(b: &mut B, near: bool) {
    let wood = TIMBER[CROW];
    let leg = |k: usize, y: f32| { let (s, t) = ([-1., 1., 1., -1.][k], [1., 1., -1., -1.][k]); let r = 2.15 - 0.055 * y; vec3(s * r, y, t * r) };
    for k in 0..4 {
        b.f(wood).ror(leg(k, -2.5), leg(k, 7.4), 0.26, 0.2, if near { 7 } else { 4 });
        let m = (k + 1) % 4;
        for (lo, hi) in [(0.4, 3.6), (3.7, 7.)] { b.ror(leg(k, lo), leg(m, hi), 0.1, 0.1, 4).ror(leg(m, lo), leg(k, hi), 0.1, 0.1, 4).ror(leg(k, hi), leg(m, hi), 0.13, 0.13, 4); }
        b.f(0x66636d).klot(leg(k, 0.), vec3(0.6, 0.5, 0.6), 0, 0.25);
    }
    b.f(0x7a5947).lada(vec3(0., 7.35, 0.), 2.75, 0.12, 2.75);
    for k in 0..4 { quarter(b, k, |b| {
        logs(b, (1.75, 1.75), (7.45, 9.7), near);
        lattice(b, (0., 8.75), (0.75, 0.45), 1.8, near);
        b.f(wood).lada(vec3(0., 8.3, 2.66), 2.7, 0.05, 0.05);
        for x in [-2.66, -0.9, 0.9] { b.lada(vec3(x, 7.9, 2.66), 0.05, 0.45, 0.05); }
        // A hipped roof with its snow.
        b.f(0x5a4338).fyr(vec3(-2.5, 9.55, 2.5), vec3(2.5, 9.55, 2.5), vec3(0., 12., 0.), vec3(0., 12., 0.));
        b.f(0x3e2d2c).fyr(vec3(2.5, 9.55, 2.5), vec3(-2.5, 9.55, 2.5), vec3(-1.6, 9.7, 1.6), vec3(1.6, 9.7, 1.6));
        b.f(SNOW).mask(ROOF).fyr(vec3(-2.3, 9.95, 2.3), vec3(2.3, 9.95, 2.3), vec3(0., 12.3, 0.), vec3(0., 12.3, 0.));
        b.f(0xc3d4ec).fyr(vec3(-2.3, 9.7, 2.32), vec3(2.3, 9.7, 2.32), vec3(2.3, 9.95, 2.3), vec3(-2.3, 9.95, 2.3));
    }); }
    b.f(wood).ror(vec3(0., 11.8, 0.), vec3(0., 13.45, 0.), 0.08, 0.05, 5);
    streamer(b, vec3(0.05, 13.4, 0.), 2.4, 0.75, near);
}
/// Red cloth that the wind carries out from a pole.
pub(crate) fn streamer(b: &mut B, p: Vec3, long: f32, wide: f32, near: bool) {
    let n = if near { 9 } else { 4 };
    b.folds(|b| {
        let q = |k: i32, low: f32| {
            let t = k as f32 / n as f32;
            // The tail sinks and splits.
            p + vec3(long * t, -long * 0.12 * t * t - wide * (low * (1. - 0.55 * t) + 0.16 * (t * 9.).sin() * t), 0.3 * long * 0.3 * (t * 6.).sin() * t)
        };
        for k in 0..n {
            b.f(if k % 2 == 0 { RED } else { 0xc8433a }).duk(q(k, 1.), q(k + 1, if k == n - 1 { 0.4 } else { 1. }), q(k + 1, 0.), q(k, 0.));
        }
    });
}

/// A square tower of the old wind court in Reedle, 14.4 m, with its stair turret.
fn keep(b: &mut B, near: bool) {
    let of = &STONE[REEDLE];
    let none = |_: f32, _: f32| false;
    for k in 0..4 { quarter(b, k, |b| {
        blocks(b, REEDLE, (2.55, 2.55), (-3., 1.4), 1.1, near, &none);
        blocks(b, REEDLE, (2.3, 2.3), (1.4, 11.2), 1.1, near, &none);
        b.f(0xf2dfba).lada(vec3(0., 1.4, 2.45), 2.6, 0.12, 0.16).lada(vec3(0., 7.4, 2.34), 2.42, 0.1, 0.1).lada(vec3(0., 11.2, 2.4), 2.62, 0.14, 0.24);
        b.med(M4::flytt(vec3(0., 3., 0.)), |b| casement(b, 2.35, near, of));
        for x in [-0.75, 0.75] { b.med(M4::flytt(vec3(x, 0., 0.)), |b| {
            arch(b, 0.42, 8.4, 9.5, 2.36, 0.18, near, of);
            b.f(0x4a2e38);
            panel(b, 0.42, 8.4, 9.5, 2.4, 6);
        }); }
        // Broken crown.
        for (i, h) in [1.25, 0.5, 0.95].into_iter().enumerate() { let h: f32 = h * (0.7 + 0.5 * hash(i as i32, k as i32)); b.f(pick(STONE[REEDLE], i as i32, k as i32)).lada(vec3(-1.75 + 1.75 * i as f32, 11.3 + h * 0.5, 2.3), 0.6, h * 0.5, 0.26); }
    }); }
    b.f(0xcfa878).lada(vec3(0., 11.15, 0.), 2.3, 0.08, 2.3);
    b.med(M4::flytt(vec3(-1.5, 0., -1.5)), |b| for k in 0..4 { quarter(b, k, |b| { blocks(b, REEDLE, (0.85, 0.85), (11.2, 13.3), 0.7, near, &none); b.f(0xc86c44).mask(ROOF).fyr(vec3(-1., 13.25, 1.), vec3(1., 13.25, 1.), vec3(0., 14.2, 0.), vec3(0., 14.2, 0.)); }); });
    b.f(0x8a5f40).ror(vec3(1.6, 11.2, 1.6), vec3(1.6, 14.3, 1.6), 0.07, 0.05, 5);
    streamer(b, vec3(1.65, 14.2, 1.6), 1.6, 0.7, near);
    if near { quarter(b, 1, |b| climber(b, -1.2, 2.4, 6.5, VINE, 20)); }
}

/// What a small tower object is: a mooring pile, a snow cairn or a pole of chimes.
pub(super) fn post(b: &mut B, home: usize, near: bool) {
    let n = if near { 8 } else { 5 };
    let lamp = |b: &mut B, p: Vec3| {
        b.f(0x3b3238).tapp(p + Vec3::Y * 0.34, (0.19, 0.19), (0.03, 0.03), 0.16);
        b.f(0xffbf62).mask(GLOD).tapp(p, (0.1, 0.1), (0.13, 0.13), 0.33);
        b.f(0x3b3238).lada(p, 0.14, 0.03, 0.14);
    };
    match home {
        CROW => {
            for (i, (y, r)) in [(0.05, 0.5), (0.36, 0.42), (0.64, 0.34), (0.9, 0.27)].into_iter().enumerate() { b.f(pick(STONE[CROW], i as i32, 4)).klot(vec3(0.03 * i as f32, y, -0.03 * i as f32), vec3(r, 0.24, r * 0.92), 0, 0.18); }
            b.f(SNOW).klot(vec3(0.06, 1.1, -0.06), vec3(0.28, 0.12, 0.27), 0, 0.1);
            lamp(b, vec3(0.06, 1.2, -0.06));
            b.f(0x4b3530).ror(vec3(-0.25, 0., 0.1), vec3(-0.25, 1.95, 0.1), 0.045, 0.035, 5);
            b.hung(|b| { b.f(RED).duk(vec3(-0.24, 1.55, 0.1), vec3(0.3, 1.66, 0.12), vec3(0.24, 1.9, 0.1), vec3(-0.24, 1.93, 0.1)); });
        }
        REEDLE => {
            b.f(pick(STONE[REEDLE], 1, 1)).kon(-Vec3::Y * 0.3, 0.48, 0.4, 0.62, n);
            b.f(0x8a5f40).ror(Vec3::ZERO, vec3(0., 2.66, 0.), 0.09, 0.07, 6).ror(vec3(0., 2.5, 0.), vec3(0., 2.56, 0.62), 0.06, 0.05, 5);
            let at = vec3(0., 2.2, 0.46);
            b.med(M4::flytt(at).mul(&M4::rx(FRAC_PI_2)), |b| { b.f(0xa8613a).mask(BRONS).hjul(Vec3::ZERO, 0.36, 0.05, 0.03, n + 2); });
            b.f(0x6b4a2c);
            for k in 0..3 { let (x, z) = (TAU * k as f32 / 3.).sin_cos(); b.ror(at + vec3(x, 0., z) * 0.33, vec3(0., 2.54, 0.46), 0.012, 0.012, 3); }
            for k in 0..6 {
                let (x, z) = (TAU * k as f32 / 6.).sin_cos();
                let (p, l) = (at + vec3(x, 0., z) * 0.32, 0.62 + 0.13 * (k % 3) as f32);
                b.f([0xc8693a, 0xdd8850][k % 2]).mask(BRONS).ror(p - Vec3::Y * (l + 0.08), p - Vec3::Y * 0.08, 0.055, 0.055, if near { 7 } else { 4 });
                if near { b.f(0xb84a30).klot(p - Vec3::Y * (l + 0.24), vec3(0.05, 0.13, 0.03), 0, 0.); }
            }
            lamp(b, vec3(0., 1.55, -0.24));
        }
        LETH => {
            b.f(pick(STONE[LETH], 1, 1)).kon(-Vec3::Y * 0.5, 0.34, 0.26, 0.85, n);
            b.f(0x3b3238).ror(Vec3::Y * 0.3, Vec3::Y * 1.75, 0.07, 0.05, 6);
            lamp(b, vec3(0., 1.76, 0.));
        }
        _ => {
            for (x, z, h) in [(0., 0., 1.5), (0.24, 0.08, 1.15), (-0.1, 0.24, 1.)] { b.f(pick([0x6a4a33, 0x7a5840, 0x5b4030], (h * 9.) as i32, 1)).ror(vec3(x * 1.3, -2.6, z * 1.3), vec3(x, h, z), 0.17, 0.15, n); }
            b.f(0xcbb078).ror(vec3(0.05, 0.72, 0.06), vec3(0.05, 0.95, 0.06), 0.31, 0.31, n);
            lamp(b, vec3(0., 1.52, 0.));
        }
    }
}
