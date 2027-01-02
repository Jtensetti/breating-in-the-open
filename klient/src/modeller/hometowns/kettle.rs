//! Old Kettle against plates D1 and D2: round bakehouses of dark stone under
//! one swept roof of thick red tiles, an oven mouth on the street side and a
//! door the size of the people who use it. All measures are metres. The caller
//! scales them to the object's own size.
use crate::bygg::{B, GLOD, LAMP_PANE, M4, ROOF};
use crate::kit::BRONS;
use karna::brus::hash;
use karna::varld::villages::House;
use karna::{Vec3, vec3};
use std::f32::consts::{PI, TAU};

const STONE: [u32; 6] = [0x75675a, 0x83725f, 0x66584f, 0x594b45, 0x8b7661, 0x6f5d52];
const JOINT: u32 = 0x382d2b;
const TILE: [u32; 5] = [0x8e3b2f, 0x7f342d, 0x9c4a37, 0x6e2f2d, 0x894235];
const WOOD: u32 = 0x6b4630;
const DARK: u32 = 0x3a2a2e;
const BRASS: u32 = 0xc98d48;
const BREAD: [u32; 3] = [0xc98742, 0xb87434, 0xd89b55];

pub(crate) fn pick<const N: usize>(of: [u32; N], a: i32, b: i32) -> u32 { of[((hash(a, b) * N as f32) as usize).min(N - 1)] }
fn out(a: f32, r: f32, y: f32) -> Vec3 { vec3(a.sin() * r, y, a.cos() * r) }
fn turn(a: f32, b: &mut B, f: impl FnOnce(&mut B)) { b.med(M4::ry(a), f); }

/// Stones are laid this much larger than asked, to pay for their broken corners.
pub(crate) const CHUNKY: f32 = 1.19;

/// One stone as the mason left it: corners knocked off by different amounts, a
/// belly that catches the light and a bed that lies in shade. `at` takes metres
/// along and up the face and how far the stone stands out.
pub(crate) fn dressed(b: &mut B, colour: u32, (w, h): (f32, f32), salt: i32, proud: f32, at: &dyn Fn(f32, f32, f32) -> Vec3) {
    let roll = |k: i32| hash(salt + 37 * k, salt ^ 91);
    let small = w.min(h);
    let cut = |k: i32| small * (0.10 + 0.28 * roll(k) * roll(k));
    let slip = |k: i32| small * 0.07 * roll(k);
    // Weather and feet take the upper corners. The lower ones sit in their bed.
    let rim = [(slip(8), slip(9)), (w - slip(10), slip(11)), (w - slip(12), h - cut(4)), (w - cut(5), h - slip(13)), (cut(6), h - slip(14)), (slip(15), h - cut(7))];
    let edge = small * 0.13;
    let inner = rim.map(|(x, y)| (x + (w * 0.5 - x).clamp(-edge, edge), if y < h * 0.2 { y } else { y + (h * 0.5 - y).clamp(-edge, edge) }));
    // Say it is stone. A kind guessed from the pigment turns into glass half way down a dark bevel.
    b.f(colour).mask(crate::bygg::ROCK);
    let shade = b.farg.map(|c| c * 0.60);
    let face = inner.map(|(x, y)| at(x, y, proud));
    for i in 1..5 { b.tri(face[0], face[i], face[i + 1]); }
    for i in 0..6 {
        let j = (i + 1) % 6;
        // Nobody looks at a stone from below.
        if rim[i].1.max(rim[j].1) < h * 0.2 { continue; }
        let (p, q) = (face[i], face[j]);
        let [r, s] = [rim[i], rim[j]].map(|(x, y)| at(x, y, 0.));
        let from = b.nat.p.len();
        b.fyr(r, s, q, p);
        // `tri` stores its corners as first, last, middle.
        for k in [0, 2, 3] { if let Some(f) = b.nat.f.get_mut(from + k) { f[..3].copy_from_slice(&shade); } }
    }
}

/// Courses of uneven blocks on a round wall. `open` leaves a hole.
pub(crate) fn masonry(b: &mut B, (r0, y0): (f32, f32), (r1, y1): (f32, f32), size: f32, near: bool, open: &dyn Fn(f32, f32) -> bool) {
    let from = b.nat.p.len();
    let size = if near { size * CHUNKY } else { size };
    let courses = ((y1 - y0) / (size * if near { 0.62 } else { 1.3 })).round().max(1.) as usize;
    let radius = |y: f32| r0 + (r1 - r0) * (y - y0) / (y1 - y0);
    let n = ((TAU * r0.max(r1) / (size * if near { 1. } else { 1.7 })) as usize).max(7);
    if near { b.f(JOINT).kon(Vec3::Y * y0, r0, r1, y1 - y0, n.min(18)); }
    for c in 0..courses {
        let (lo, hi) = (y0 + (y1 - y0) * c as f32 / courses as f32, y0 + (y1 - y0) * (c + 1) as f32 / courses as f32);
        for k in 0..n {
            let salt = (k * 17 + c * 101) as i32;
            let j = |i: i32| hash(salt + i, (size * 90.) as i32 + c as i32) - 0.5;
            // Some stones are long and some short. A neighbour gives up what this one takes.
            let seam = |k: usize| (k as f32 + 0.5 * (c % 2) as f32 + if near { 0.42 * (hash((k % n) as i32 * 5 + 1, c as i32 * 23) - 0.5) } else { 0. }) * TAU / n as f32;
            let (at, step) = (seam(k), seam(k + 1) - seam(k));
            if open(at + step * 0.5, (lo + hi) * 0.5) { continue; }
            // What lies in the ground only has to close the wall.
            if !near || hi < -0.7 {
                b.f(pick(STONE, salt, 7));
                let p = |a: f32, y: f32| out(a, radius(y), y);
                b.fyr(p(at, lo), p(at + step, lo), p(at + step, hi), p(at, hi));
                continue;
            }
            let (gap, lift) = (step * 0.02, (hi - lo) * 0.03);
            let wide = (step - 2. * gap) * radius(lo);
            dressed(b, pick(STONE, salt, 7), (wide, hi - lo - 2. * lift), salt * 7 + c as i32, 0.07 + 0.06 * (j(1) + 0.5), &|x, y, d| {
                let y = lo + lift + y;
                out(at + gap + (step - 2. * gap) * x / wide, radius(y) + d, y)
            });
        }
    }
    if near { b.nat.weld(from); }
}

/// One roof from flared eave to flue. The eave sags between its posts.
fn roof(b: &mut B, eave: f32, crown: f32, y0: f32, rise: f32, near: bool) {
    let p = |a: f32, t: f32, lift: f32| {
        let sag = (0.13 * (3. * a + 0.7).sin() + 0.06 * (7. * a).sin()) * (1. - t);
        // Flat at the eave, steep at the crown: the outline of a pulled-down hat.
        out(a, eave + (crown - eave) * t + lift * 0.4, y0 + rise * (0.25 * t + 0.75 * t.powf(1.9)) + sag + lift)
    };
    let bed = if near { 18 } else { 12 };
    for k in 0..bed {
        let (a, c) = (TAU * k as f32 / bed as f32, TAU * (k + 1) as f32 / bed as f32);
        for i in 0..4 {
            let (t, u) = (i as f32 / 4., (i + 1) as f32 / 4.);
            b.f(if near { 0x6d2a2a } else { pick(TILE, k as i32, i) }).mask(ROOF).fyr(p(a, t, 0.), p(c, t, 0.), p(c, u, 0.), p(a, u, 0.));
        }
        // Boarded soffit and the thick edge of the lowest course.
        let drop = Vec3::Y * 0.2;
        b.f(0x7d2c28).fyr(p(a, 0., 0.) - drop, p(c, 0., 0.) - drop, p(c, 0., 0.), p(a, 0., 0.));
        let wall = |a: f32| out(a, crown.max(eave - 1.5), y0 + 0.1);
        b.f(WOOD - 0x181010).fyr(p(c, 0., 0.) - drop, p(a, 0., 0.) - drop, wall(a), wall(c));
    }
    if !near { return; }
    let rows = (((eave - crown).hypot(rise)) / 0.66).round() as i32;
    for i in 0..rows {
        let (t, u) = (i as f32 / rows as f32, ((i as f32 + 1.22) / rows as f32).min(1.));
        let n = (TAU * (eave + (crown - eave) * t) / 0.68).round().max(8.) as i32;
        let step = TAU / n as f32;
        for k in 0..n {
            let j = |m: i32| hash(k * 31 + m, i * 57 + rows);
            let a = (k as f32 + 0.5 * (i % 2) as f32) * step;
            let (a0, a1) = (a + step * 0.03, a + step * 0.97);
            let (lift, slip) = (0.1 + 0.05 * j(1), (j(2) - 0.5) * 0.25 / rows as f32);
            let low = (t + slip).max(0.) - if i == 0 { 0.03 } else { 0. };
            b.f(pick(TILE, k * 7 + i, rows)).mask(ROOF);
            let (c, d) = (p(a0, low, lift), p(a1, low, lift));
            b.fyr(c, d, p(a1, u, 0.03), p(a0, u, 0.03));
            b.fyr(p(a0, low, 0.), p(a1, low, 0.), d, c);
        }
    }
    for k in 0..9 {
        let a = TAU * (k as f32 + 0.5) / 9.;
        b.f(WOOD).ror(p(a, -0.02, -0.16), p(a, 0.3, -0.34), 0.07, 0.09, 4);
    }
}

/// Voussoirs over an opening `w` wide on each side, sprung at `y`.
pub(crate) fn arch(b: &mut B, w: f32, foot: f32, y: f32, z: f32, deep: f32, near: bool, of: &[u32; 6]) {
    let n = if near { 9 } else { 5 };
    for k in 0..n {
        let a = PI * ((k as f32 + 0.5) / n as f32 - 0.5);
        b.med(M4::flytt(vec3(0., y, z)).mul(&M4::rz(-a)), |b| {
            let half = PI * (w + 0.36) / n as f32 * 0.49;
            b.f(pick(*of, k * 13, 3)).tapp(vec3(0., w - 0.02, 0.), (half * 0.72, deep), (half, deep), 0.36 + 0.06 * hash(k, 5));
        });
    }
    for s in [-1., 1.] {
        let n = if near { ((y - foot) / 0.5).round().max(1.) as i32 } else { 1 };
        for k in 0..n {
            let h = (y - foot) / n as f32;
            b.f(pick(*of, k * 5 + s as i32, 11)).lada(vec3(s * (w + 0.17 + 0.03 * (k % 2) as f32), foot + h * (k as f32 + 0.5), z), 0.2, h * 0.48, deep);
        }
    }
}
/// A filled round-headed panel facing +Z.
pub(crate) fn panel(b: &mut B, w: f32, foot: f32, y: f32, z: f32, n: usize) {
    b.fyr(vec3(-w, foot, z), vec3(w, foot, z), vec3(w, y, z), vec3(-w, y, z));
    for k in 0..n {
        let q = |k: usize| { let a = PI * k as f32 / n as f32; vec3(a.cos() * w, y + a.sin() * w, z) };
        b.tri(vec3(0., y, z), q(k), q(k + 1));
    }
}

/// Layered tongues over the coals. Three are enough across the village.
pub(super) fn flames(b: &mut B, foot: f32, r: f32, size: f32, near: bool) {
    let n = if near { 7 } else { 3 };
    for k in 0..n {
        let x = (k as f32 / (n - 1) as f32 - 0.5) * 1.56 * size;
        let tall = (0.95 - 0.85 * x.abs() / size + 0.2 * (k % 2) as f32) * size;
        for (c, part, z) in [(0xff6a1e, 1., 0.18), (0xffa238, 0.66, 0.21), (0xffe08a, 0.34, 0.24)] {
            if !near && part < 0.5 { continue; }
            b.f(c).mask(GLOD);
            let (a, h) = (if near { 0.15 } else { 0.3 } * part * size, tall * part);
            let lean = 0.07 * (k as f32 * 2.3).sin();
            let (left, right) = (vec3(x - a * 0.9 + lean, foot + h * 0.45, r + z), vec3(x + a * 0.8 + lean, foot + h * 0.5, r + z));
            b.fyr(vec3(x - a, foot, r + z), vec3(x + a, foot, r + z), right, left);
            b.tri(left, right, vec3(x + lean * 2., foot + h, r + z));
        }
    }
}

fn oven(b: &mut B, r: f32, near: bool) {
    let (w, sill, y) = (1.15, 0.92, 1.5);
    arch(b, w, sill, y, r + 0.12, 0.36, near, &STONE);
    b.f(0x2b1b20);
    panel(b, w + 0.02, sill, y, r + 0.1, 8);
    // The brick behind the fire glows dark red. Only the flames are bright.
    b.f(0x7a2a16);
    panel(b, w * 0.9, sill, y - 0.06, r + 0.12, 6);
    b.f(0xb8431a).mask(GLOD);
    panel(b, w * 0.72, sill, y - 0.55, r + 0.14, 6);
    b.f(0x97857a).lada(vec3(0., sill - 0.09, r + 0.34), 1.6, 0.1, 0.42);
    b.f(0x7c6c69).lada(vec3(-1.25, sill * 0.5 - 0.1, r + 0.26), 0.2, sill * 0.5, 0.26).lada(vec3(1.25, sill * 0.5 - 0.1, r + 0.26), 0.2, sill * 0.5, 0.26);
    flames(b, sill + 0.08, r, 1., near);
    if !near { return; }
    for k in 0..9 {
        let x = (k as f32 - 4.) * 0.21;
        b.f(if k % 3 == 0 { 0xff7a2c } else { 0x35222a }).mask(if k % 3 == 0 { GLOD } else { crate::bygg::RAK }).klot(vec3(x, sill + 0.07, r + 0.27), vec3(0.13, 0.09, 0.08), 0, 0.3);
    }
    for s in [-1., 1.] { b.f(0x3b2520).ror(vec3(-0.5 * s, sill + 0.05, r + 0.24), vec3(0.42 * s, sill + 0.16, r + 0.18), 0.08, 0.07, 6); }
    // Loaves cool on the sill beside the peel that drew them out.
    for k in 0..4 {
        loaf(b, vec3(-1.38 + 0.2 * (k % 2) as f32 + 2.5 * (k / 2) as f32, sill + 0.1, r + 0.46 + 0.13 * (k % 2) as f32), 0.19, k as i32);
    }
    b.f(0xa87846).ror(vec3(1.95, 0.05, r + 0.5), vec3(1.8, 2.25, r + 0.1), 0.032, 0.03, 5);
    b.med(M4::flytt(vec3(1.8, 2.25, r + 0.1)).mul(&M4::rx(-0.18)), |b| { b.f(0xb98a55).lada(Vec3::Y * 0.22, 0.17, 0.25, 0.02); });
    // Soot runs up the stones above the mouth.
    b.f(0x42363c).tapp(vec3(0., y + w + 0.36, r + 0.13), (0.5, 0.02), (0.14, 0.01), 0.55);
}
pub(crate) fn loaf(b: &mut B, p: Vec3, r: f32, k: i32) {
    b.f(pick(BREAD, k, 3)).klot(p + Vec3::Y * r * 0.45, vec3(r * 1.15, r * 0.62, r), 1, 0.03);
    b.f(0xf0d3a0);
    for s in [-0.4, 0.15] { b.lada(p + vec3(s * r, r * 1.02, 0.), r * 0.07, 0.008, r * 0.5); }
}

pub(super) fn door(b: &mut B, r: f32, near: bool, of: &[u32; 6]) {
    let (w, y) = (0.5, 1.62);
    arch(b, w, 0., y, r + 0.06, 0.24, near, of);
    b.f(0x71402b);
    panel(b, w, 0.02, y, r + 0.12, 6);
    b.f(0x8b7a70).lada(vec3(0., 0.06, r + 0.5), 0.78, 0.09, 0.36);
    if !near { return; }
    for k in -2..=2 { b.f(DARK).lada(vec3(k as f32 * 0.2, 1., r + 0.125), 0.008, 0.95, 0.012); }
    for h in [0.5, 1.5] { b.f(DARK).lada(vec3(-0.06, h, r + 0.14), 0.42, 0.035, 0.012); }
    b.f(BRASS).mask(BRONS).hjul(vec3(0.3, 1.02, r + 0.17), 0.075, 0.02, 0.014, 8);
    // A lantern on an iron arm, on the side the door opens to.
    b.f(DARK).ror(vec3(0.86, 2.15, r), vec3(0.86, 2.2, r + 0.42), 0.025, 0.02, 4);
    b.f(0xffbf62).mask(GLOD).tapp(vec3(0.86, 1.78, r + 0.42), (0.085, 0.085), (0.11, 0.11), 0.24);
    b.f(DARK).tapp(vec3(0.86, 2.02, r + 0.42), (0.15, 0.15), (0.03, 0.03), 0.12);
}

pub(super) fn window(b: &mut B, r: f32, near: bool, of: &[u32; 6]) {
    casement(b, r, near, of);
    if near { flowers(b, r); }
}
/// The window without its box of flowers.
pub(super) fn casement(b: &mut B, r: f32, near: bool, of: &[u32; 6]) {
    let (w, sill, y) = (0.36, 1.3, 1.85);
    if near { arch(b, w, sill, y, r + 0.04, 0.16, near, of); } else { b.f(of[1]); panel(b, w + 0.32, sill, y, r + 0.08, 5); }
    b.f(0xffc878).mask(LAMP_PANE);
    panel(b, w, sill, y, r + 0.1, 5);
    if !near { return; }
    b.f(0x97857a).lada(vec3(0., sill - 0.06, r + 0.14), 0.6, 0.06, 0.2);
    b.f(WOOD).lada(vec3(0., (sill + y + w) * 0.5, r + 0.12), 0.025, (y + w - sill) * 0.5, 0.02).lada(vec3(0., y - 0.08, r + 0.12), w, 0.025, 0.02);
    for s in [-1., 1.] {
        b.med(M4::flytt(vec3(s * 0.62, 0., r + 0.02)).mul(&M4::ry(s * 0.2)), |b| { b.f(0x3f6460).lada(vec3(s * 0.16, 1.68, 0.06), 0.2, 0.42, 0.03); });
    }
}
fn flowers(b: &mut B, r: f32) {
    let sill = 1.3;
    for k in 0..8 {
        let green = k % 2 == 0;
        b.f(if green { [0x5f7f45, 0x71904f][k / 2 % 2] } else { [0xe88d98, 0xf3cdc8, 0xd8707c][k % 3] });
        let y = sill + if green { 0.03 } else { 0.1 } - 0.06 * (k % 3) as f32;
        b.klot(vec3(-0.46 + 0.13 * k as f32, y, r + 0.27 + 0.03 * (k % 3) as f32), Vec3::splat(if green { 0.11 } else { 0.065 }), 0, 0.3);
    }
}

/// Where the door lantern hangs: the angle of the door and the wall's radius.
pub(crate) fn lantern(house: House) -> Option<(f32, f32)> {
    Some(match house {
        House::Oven => (1.05, 5.),
        House::Inn => (0., 5.1),
        House::Forge => (1.1, 4.7),
        House::Cottage => (0.35, 3.6),
        House::Barn => return None,
    })
}

pub(super) fn build(b: &mut B, house: House, near: bool) {
    let (r, eave, wall, rise, flue) = match house {
        House::Oven => (5., 6.3, 3.3, 4., 1.6),
        House::Forge => (4.7, 5.75, 3.3, 3.3, 1.5),
        House::Inn => (5.1, 6.2, 4.3, 2.95, 0.3),
        House::Cottage => (3.6, 4.7, 2.5, 2.75, 0.2),
        House::Barn => (3.8, 4.95, 2.7, 2.9, 0.2),
    };
    // Keep the courses clear of what stands in the wall.
    let holes: &[(f32, f32, f32, f32)] = match house {
        House::Oven => &[(0., 1.5, 0.9, 3.05), (1.05, 0.75, 0., 2.4), (-0.85, 0.5, 1.2, 2.3)],
        House::Inn => &[(0., 0.75, 0., 2.4), (0.8, 0.5, 1.2, 2.3), (-0.8, 0.5, 1.2, 2.3)],
        House::Forge => &[(0., 1.6, 0., 2.75), (1.1, 0.75, 0., 2.4)],
        House::Cottage => &[(0.35, 0.75, 0., 2.4), (-0.6, 0.5, 1.2, 2.3)],
        House::Barn => &[(0., 1.6, 0., 2.75)],
    };
    let open = |a: f32, y: f32| holes.iter().any(|&(at, half, lo, hi)| {
        let d = (a - at + PI).rem_euclid(TAU) - PI;
        (d * r).abs() < half && y > lo && y < hi
    });
    masonry(b, (r + 0.28, -1.5), (r + 0.12, 0.35), 1.1, near, &|_, _| false);
    masonry(b, (r + 0.05, 0.35), (r - 0.12, wall + 0.35), 0.92, near, &|a, y| near && open(a, y));
    roof(b, eave, flue, wall, rise, near);
    match house {
        House::Oven => {
            oven(b, r, near);
            turn(1.05, b, |b| door(b, r, near, &STONE));
            turn(-0.85, b, |b| window(b, r, near, &STONE));
            turn(2.6, b, |b| window(b, r, near, &STONE));
        }
        House::Inn => {
            door(b, r, near, &STONE);
            for a in [0.8, -0.8, 2.2, -2.2] { turn(a, b, |b| window(b, r, near, &STONE)); }
            for a in [0., 1.25, -1.25] { turn(a, b, |b| { b.med(M4::flytt(vec3(0., 1.72, -0.08)), |b| window(b, r, near, &STONE)); }); }
            // The split kettle on its bracket.
            turn(0.42, b, |b| {
                b.f(WOOD).ror(vec3(0., 3.1, r), vec3(0., 3.25, r + 0.9), 0.07, 0.055, 5);
                b.f(0xb8683a).mask(BRONS).kon(vec3(0., 2.35, r + 0.62), 0.2, 0.36, 0.2, 10).kon(vec3(0., 2.55, r + 0.62), 0.36, 0.25, 0.22, 10);
                b.f(BRASS).mask(BRONS).hjul(vec3(0., 2.86, r + 0.62), 0.24, 0.035, 0.03, 10);
            });
        }
        House::Forge | House::Barn => {
            let (w, y) = (1.25, 1.35);
            arch(b, w, 0., y, r + 0.05, 0.3, near, &STONE);
            b.f(0x2a1d25);
            panel(b, w, 0., y, r + 0.08, 8);
            if house == House::Forge {
                b.f(0x7a2a16);
                panel(b, 0.66, 0.7, 1.15, r + 0.12, 6);
                flames(b, 0.74, r, 0.75, near);
                b.f(0x5f5057).lada(vec3(0., 0.4, r + 0.16), 0.75, 0.36, 0.12);
                turn(1.1, b, |b| door(b, r, near, &STONE));
                if near {
                    b.f(0x6b4630).kon(vec3(1.75, 0., r + 0.3), 0.3, 0.27, 0.5, 8);
                    b.f(0x4a4550).mask(BRONS).tapp(vec3(1.75, 0.5, r + 0.3), (0.16, 0.13), (0.34, 0.13), 0.26);
                }
            } else if near {
                for k in 0..7 { b.f(pick([0xd9a94e, 0xc8963f, 0xe6bd68], k, 2)).klot(vec3(-0.9 + 0.3 * k as f32, 0.3 + 0.14 * (k % 3) as f32, r + 0.2), vec3(0.34, 0.3, 0.2), 0, 0.2); }
                b.f(WOOD).lada(vec3(0., 0.62, r + 0.42), 1.25, 0.05, 0.05);
            }
            turn(-1.1, b, |b| window(b, r, near, &STONE));
        }
        House::Cottage => {
            turn(0.35, b, |b| door(b, r, near, &STONE));
            for a in [-0.6, 1.9, -2.1] { turn(a, b, |b| window(b, r, near, &STONE)); }
        }
    }
    if near {
        // Roses climb beside the door and along the eave.
        for k in 0..40 {
            let (u, h) = (hash(k, 41), (k as f32 + 0.5) / 40.);
            // Three stems that fan out as they climb.
            let a = 1.9 + ((k % 3) as f32 - 1.) * (0.08 + 0.2 * h) + (u - 0.5) * 0.14;
            let c = if k % 5 < 3 { [0x5f7f45, 0x4f6f3e, 0x71904f][k as usize % 3] } else { [0xf3cdc8, 0xe58c96][k as usize % 2] };
            let size = if k % 5 < 3 { 0.13 } else { 0.075 } + 0.06 * hash(k, 47);
            b.f(c).klot(out(a, r + 0.13, 0.05 + h * (wall - 0.1)), vec3(size, size * 0.8, size), 0, 0.3);
        }
    }
}

/// A pier of the aqueduct. Its height is the collision height of the tower object.
pub(super) fn pier(b: &mut B, near: bool) {
    masonry(b, (2.05, -1.5), (1.95, 0.7), 1.1, near, &|_, _| false);
    masonry(b, (1.7, 0.7), (1.5, 8.2), 1.15, near, &|_, _| false);
    masonry(b, (1.85, 8.2), (2.05, 9.), 1.15, near, &|_, _| false);
}
