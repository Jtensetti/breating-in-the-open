//! Everything above and behind the walls of a hall: galleries on a smooth ring
//! round the squares of the map, the roof with its opening, falls of metal and
//! water, and the light and steam those give.
use super::{BRASS, FLOOR, TIMBER, cord, faces, spans};
use super::air::Air;
use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use crate::modeller::leaders::bowed_king;
use karna::{Vec3, brus::hash, instans::{Instans, T}, vec3};
use std::f32::consts::{PI, TAU};

/// The same as in huvud.gd, so that painted shafts lie along the real sunlight.
const SUN: Vec3 = vec3(0.447, 0.844, -0.298);
/// And under a roof.
const HIGH: Vec3 = vec3(0.2, 0.971, -0.13);
fn lands(from: Vec3, y: f32) -> Vec3 { from - SUN * ((from.y - y) / SUN.y) }

/// The middle of a raid's arena.
pub fn heart(i: &Instans) -> Vec3 { if i.mall == 8 { vec3(46.5, FLOOR, 33.) } else { vec3(34.5, FLOOR, if i.mall == 4 { 37.5 } else { 34.5 }) } }

/// A smooth ring just outside an arena's stepped wall. Neighbours run so that a
/// bay built on them looks inward.
pub fn ring(i: &Instans) -> Vec<Vec3> {
    let n = if i.mall == 8 { 30 } else { 24 };
    let c = heart(i);
    let dir = |k: usize| { let a = -(k as f32 + 0.5) * TAU / n as f32; vec3(a.sin(), 0., a.cos()) };
    let r: Vec<f32> = (0..n).map(|k| {
        let d = dir(k);
        let mut r = 4.;
        while r < 60. { let p = c + d * r; let (x, z) = i.vid(p.x, p.z); if matches!(i.ruta(x, z), b'#' | b'D' | b'S') { break; } r += 0.1; }
        r
    }).collect();
    (0..n).map(|k| c + dir(k) * ((r[(k + n - 1) % n] + 2. * r[k] + r[(k + 1) % n]) * 0.25 + 0.3)).collect()
}
/// Connected squares of one kind in the arena: middle and count.
pub fn basins(i: &Instans, c: u8) -> Vec<(Vec3, usize)> {
    let mut left: Vec<(i32, i32)> = (0..i.h).flat_map(|j| (0..i.w).map(move |k| (k, j))).filter(|&(k, j)| i.ruta(k, j) == c).collect();
    let mut out = vec![];
    while let Some(first) = left.pop() {
        let (mut open, mut all) = (vec![first], vec![first]);
        while let Some((k, j)) = open.pop() {
            left.retain(|&(x, z)| { let near = (x - k).abs() + (z - j).abs() == 1; if near { open.push((x, z)); all.push((x, z)); } !near });
        }
        let sum = all.iter().fold(Vec3::ZERO, |s, &(k, j)| s + i.mitt(k, j));
        out.push((sum / all.len() as f32, all.len()));
    }
    out
}

/// Opens a frame on the bay between two points: +X along, +Z into the room.
fn bay(b: &mut B, p: Vec3, q: Vec3, y: f32, f: impl FnOnce(&mut B, f32)) {
    let x = (q - p).with_y(0.);
    let w = x.length();
    let x = x / w;
    let mid = ((p + q) * 0.5).with_y(y);
    b.med(M4 { x, y: Vec3::Y, z: x.cross(Vec3::Y), o: mid }, |b| f(b, w));
}
#[derive(Clone, Copy)]
struct Arch { h: f32, deep: f32, pier: f32, rise: f32, stone: u32, trim: u32, dark: u32, rail: bool }
/// An arch with depth: piers, curved reveal, spandrel, back wall, cornice and rail.
fn arch(b: &mut B, w: f32, a: Arch) {
    let Arch { h, deep, pier, rise, stone, trim, dark, rail } = a;
    let r = w * 0.5 - pier;
    let spring = h - 0.7 - r * rise;
    let top = h - 0.35;
    let p: Vec<_> = (0..=8).map(|k| {
        let t = k as f32 / 8.;
        // Two arcs that meet in a point when the rise is steep.
        let x = -(t * PI).cos();
        vec3(x * r, spring + if rise > 1.1 { (1. - x.abs().powf(1.6)) * r * rise } else { (t * PI).sin() * r * rise }, 0.)
    }).collect();
    b.f(stone);
    for q in p.windows(2) {
        b.fyr(q[0], q[1], q[1].with_y(top), q[0].with_y(top));
        b.fyr(q[0], q[0] - Vec3::Z * deep, q[1] - Vec3::Z * deep, q[1]);
    }
    // A set-back row is wider than its bays, so the pier is too.
    b.tapp(vec3(-w * 0.5, 0., -deep * 0.5 + 0.1), (pier, deep * 0.5 + 0.1), (pier, deep * 0.5 + 0.1), h);
    b.f(dark).duk(vec3(-w * 0.5, 0., -deep), vec3(w * 0.5, 0., -deep), vec3(w * 0.5, h, -deep), vec3(-w * 0.5, h, -deep));
    b.f(trim);
    for q in p.windows(2) { b.ror(q[0], q[1], 0.15, 0.15, 4); }
    b.lada(vec3(0., h - 0.18, 0.12), w * 0.5 + 0.1, 0.18, 0.4);
    b.lada(vec3(-w * 0.5, spring, 0.06), pier + 0.1, 0.14, 0.26).lada(vec3(-w * 0.5, 0.25, 0.06), pier + 0.12, 0.25, 0.26);
    b.lada(vec3(0., 0.05, 0.1), w * 0.5, 0.09, 0.45);
    if rail {
        b.lada(vec3(0., 1.02, 0.3), w * 0.5, 0.07, 0.11);
        for k in 0..6 { b.lada(vec3((k as f32 + 0.5) * w / 6. - w * 0.5, 0.55, 0.3), 0.07, 0.42, 0.07); }
    }
}
/// A ledge that hides the corners of the map between the wall and the ring.
fn ledge(b: &mut B, p: &[Vec3], c: Vec3, y: f32, colour: u32) {
    for k in 0..p.len() {
        let (a, d) = (p[k], p[(k + 1) % p.len()]);
        let out = |q: Vec3, by: f32| (q + (q - c).with_y(0.).normalize() * by).with_y(y);
        b.f(colour);
        b.fyr(out(a, -0.5), out(d, -0.5), out(d, 4.), out(a, 4.));
        b.fyr(out(a, 4.) - Vec3::Y * 0.4, out(d, 4.) - Vec3::Y * 0.4, out(d, -0.5) - Vec3::Y * 0.4, out(a, -0.5) - Vec3::Y * 0.4);
        b.fyr(out(a, -0.5) - Vec3::Y * 0.4, out(d, -0.5) - Vec3::Y * 0.4, out(d, -0.5), out(a, -0.5));
        // A bracket under every pier.
        let foot = out(a, 0.);
        let inward = (c - a).with_y(0.).normalize();
        b.ror(foot + inward * 0.35 - Vec3::Y * 0.3, foot - inward * 0.6 - Vec3::Y * 2., 0.28, 0.16, 5);
    }
}
/// A roof of rough stone from the ring up to an opening toward the sun.
#[allow(clippy::too_many_arguments)]
fn dome(b: &mut B, i: &Instans, p: &[Vec3], back: f32, from: f32, eye: Vec3, eye_r: f32, stone: [u32; 3]) {
    let n = p.len();
    let c = heart(i);
    let at = |k: usize, t: f32| {
        let k = k % n;
        let a = -(k as f32 + 0.5) * TAU / n as f32;
        let rim = eye + vec3(a.sin(), 0., a.cos()) * eye_r * (0.85 + 0.3 * hash(k as i32, 5));
        let low = (p[k] - (c - p[k]).with_y(0.).normalize() * back).with_y(from);
        let rough = if t > 0. && t < 1. { (hash(k as i32 * 7, (t * 40.) as i32) - 0.5) * 3. } else { 0. };
        low.lerp(rim, t).with_y(from + (eye.y - from) * (t * PI * 0.5).sin() + rough)
    };
    // The rooms before the arena lie under the same rock.
    for j in 0..i.h { for k in 0..i.w {
        let m = i.mitt(k, j).with_y(0.);
        if i.ruta(k, j) == b'#' || p.iter().map(|q| q.with_y(0.).distance(c.with_y(0.))).fold(0., f32::max) > m.distance(c.with_y(0.)) + 1. && nearest(p, m).with_y(0.).distance(c.with_y(0.)) > m.distance(c.with_y(0.)) { continue; }
        let y = super::height(i.mall, 0.5) + 0.5 * hash(k, j);
        b.f(stone[((k + j) % 3) as usize]).lada(m + Vec3::Y * (y + 0.3), T * 0.5 + 0.02, 0.5, T * 0.5 + 0.02);
    } }
    for k in 0..n {
        for j in 0..4 {
            let (s, t) = (j as f32 / 4., (j + 1) as f32 / 4.);
            b.f(stone[(k * 2 + j) % 3]).duk(at(k, s), at(k + 1, s), at(k + 1, t), at(k, t));
        }
        // Thickness at the lip, which the light catches.
        b.f(stone[0]).duk(at(k, 1.), at(k + 1, 1.), at(k + 1, 1.) + Vec3::Y * 2., at(k, 1.) + Vec3::Y * 2.);
    }
}
/// Daylight through an opening in a roof, in a few beams of unlike width.
fn beams(air: &mut Air, eye: Vec3, r: f32, floor: f32, colour: u32, strength: f32) {
    let down = |from: Vec3, y: f32| from - HIGH * ((from.y - y) / HIGH.y);
    for k in 0..6 {
        let a = k as f32 * 2.399;
        let from = eye + vec3(a.sin(), 0., a.cos()) * r * 0.75 * (k as f32 / 6.).sqrt();
        let w = r * (0.3 + 0.35 * hash(k, 3));
        air.shaft(from, down(from, floor), (w * 0.8, w * 1.35), colour, strength * (0.6 + 0.6 * hash(k, 9)));
    }
    air.floor(down(eye, floor + 0.06), r * 1.7, colour, strength * 0.9);
}
fn link_chain(b: &mut B, from: Vec3, to: Vec3, sag: f32, size: f32, colour: u32) {
    let n = (from.distance(to) / (size * 1.5)) as usize;
    let at = |t: f32| from.lerp(to, t) - Vec3::Y * (t * PI).sin() * sag;
    for k in 0..n {
        let (p, q) = (at(k as f32 / n as f32), at((k as f32 + 1.) / n as f32));
        let y = (q - p).normalize();
        let x = y.cross(vec3(0.3, 0.2, 1.)).normalize();
        let (wide, thin) = if k % 2 == 0 { (size * 0.5, size * 0.16) } else { (size * 0.16, size * 0.5) };
        b.f(colour).med(M4 { x, y, z: x.cross(y), o: p.lerp(q, 0.5) }, |b| { b.lada(Vec3::ZERO, wide, size * 0.95, thin); });
    }
}
/// The point of the ring nearest to `p`.
fn nearest(ring: &[Vec3], p: Vec3) -> Vec3 { *ring.iter().min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p))).unwrap() }

/// Blocks above every gate, so no door stands in a slit of sky.
fn lintels(b: &mut B, i: &Instans) {
    let (wall, trim, _) = super::STONE[i.mall];
    let h = super::height(i.mall, 0.5);
    for j in 0..i.h { for k in 0..i.w {
        if i.ruta(k, j) != b'D' { continue; }
        let at = i.mitt(k, j).with_y(0.);
        b.f(wall).lada(at + Vec3::Y * ((4.3 + h) * 0.5), T * 0.5, (h - 4.3) * 0.5, T * 0.5 - 0.05);
        b.f(trim).lada(at + Vec3::Y * 4.3, T * 0.5, 0.28, T * 0.5 + 0.12);
        b.lada(at + Vec3::Y * (h + 0.2), T * 0.5, 0.2, T * 0.5 + 0.05);
    } }
}
/// Stones laid over the bare floor: rings round an arena's heart, courses elsewhere.
fn paving(b: &mut B, i: &Instans) {
    let base = super::STONE[i.mall].2;
    let c = heart(i);
    let arena = i.mall > 3;
    // Snow, grass, water and metal keep their own ground.
    let bare = |x: f32, z: f32| { let (k, j) = i.vid(x, z); !matches!(i.ruta(k, j), b'~' | b'l' | b's' | b'g' | b'#' | b'^') };
    let soot = |x: f32, z: f32| { let (k, j) = i.vid(x, z); i.ruta(k, j) == b'a' };
    let mut slab = |q: [Vec3; 4], id: i32| {
        if !q.iter().all(|p| bare(p.x, p.z)) { return; }
        let mid = (q[0] + q[2]) * 0.5;
        let rgb = crate::bygg::rgb(base);
        let u = 0.84 + 0.3 * hash(id, 17);
        let warm = 1. + 0.1 * (hash(id, 31) - 0.5);
        let dark = if soot(mid.x, mid.z) { 0.78 } else { 1. };
        b.f(0);
        b.farg = [(rgb[0] * u * warm * dark).min(1.), (rgb[1] * u * dark).min(1.), (rgb[2] * u / warm * dark).min(1.)];
        b.fyr(q[0], q[1], q[2], q[3]);
    };
    let y = FLOOR + 0.02;
    if arena {
        for ring in 0..40 {
            let (r0, r1) = (0.9 + ring as f32 * 1.05, 0.9 + (ring + 1) as f32 * 1.05 - 0.05);
            let n = ((r1 * TAU / 1.75) as i32).max(6);
            for k in 0..n {
                let turn = hash(ring, 77);
                let a = |s: f32| (s + turn) * TAU / n as f32;
                let (s, t) = (a(k as f32), a(k as f32 + 1.) - 0.05 / r1);
                let p = |a: f32, r: f32| vec3(c.x + a.sin() * r, y, c.z + a.cos() * r);
                slab([p(s, r1), p(t, r1), p(t, r0), p(s, r0)], ring * 101 + k);
            }
        }
    }
    let (long, deep) = if i.mall == 1 { (3., 0.5) } else { (1.5, 1.) };
    for j in 0..(i.h as f32 * T / deep) as i32 {
        let shift = if j % 2 == 0 { 0. } else { long * 0.5 };
        for k in 0..(i.w as f32 * T / long) as i32 {
            let (x, z) = (k as f32 * long + shift, j as f32 * deep);
            if arena && z > if i.mall == 8 { 3. } else { 18. } { continue; }
            slab([vec3(x + 0.02, y, z + deep - 0.03), vec3(x + long - 0.02, y, z + deep - 0.03), vec3(x + long - 0.02, y, z + 0.02), vec3(x + 0.02, y, z + 0.02)], j * 97 + k);
        }
    }
}
/// A low kerb round every basin, and the live surface of molten metal in it.
fn kerbs(b: &mut B, air: &mut Air, i: &Instans) {
    for j in 0..i.h { for k in 0..i.w {
        let c = i.ruta(k, j);
        if !matches!(c, b'~' | b'l') { continue; }
        let hot = c == b'l';
        let m = i.mitt(k, j).with_y(FLOOR);
        for (x, z) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let o = i.ruta(k + x, j + z);
            if o == c || o == b'#' { continue; }
            let d = vec3(x as f32, 0., z as f32);
            let e = m + d * T * 0.5;
            let along = vec3(z.abs() as f32, 0., x.abs() as f32);
            for s in 0..2 {
                let u = hash(k * 5 + x + s, j * 3 + z);
                b.f(if hot { [0x3f3538, 0x4c4042][s as usize] } else { super::STONE[i.mall].1 });
                let half = vec3(0.22, 0., 0.22) + along * (T * 0.25 - 0.24);
                b.lada(e + along * ((s as f32 - 0.5) * T * 0.5) + Vec3::Y * 0.05, half.x, 0.13 + 0.05 * u, half.z);
            }
        }
        if !hot { continue; }
        let y = 0.16;
        b.f(0xff8a24).mask(GLOD).fyr(vec3(m.x - 1.5, y, m.z + 1.5), vec3(m.x + 1.5, y, m.z + 1.5), vec3(m.x + 1.5, y, m.z - 1.5), vec3(m.x - 1.5, y, m.z - 1.5));
        // Skin that has begun to set, in plates.
        for s in 0..7 {
            let (u, v) = (hash(k * 11 + s, j), hash(j * 7, k + s * 3));
            let at = vec3(m.x + (u - 0.5) * 2.7, y + 0.01, m.z + (v - 0.5) * 2.7);
            b.f(if s % 2 == 0 { 0x5a2a1c } else { 0xc2471c }).klot(at, vec3(0.25 + 0.35 * u, 0.05, 0.2 + 0.3 * v), 0, 0.3);
        }
        air.floor(m + Vec3::Y * 0.08, 5.2, 0xff6a1e, 0.20);
    } }
}

/// Raises the hall over its walls. Everything lies above the heads of people, or behind stone.
pub fn raise(b: &mut B, air: &mut Air, i: &Instans) {
    b.kropp();
    paving(b, i);
    kerbs(b, air, i);
    lintels(b, i);
    match i.mall { 0 => canyon(b, air, i), 1 => house(b, air, i), 2 => cage(b, air, i), 3 => wood(b, air, i), 4 => crucible(b, air, i), 5 => harbour(b, air, i), 6 => court(b, air, i), 7 => ruin(b, air, i), _ => deep(b, air, i) }
    b.kropp();
}

/// L1 to L4. Three rings of furnace galleries under a split summit.
fn crucible(b: &mut B, air: &mut Air, i: &Instans) {
    let (p, c) = (ring(i), heart(i));
    let n = p.len();
    let (stone, trim, dark) = (0x514f5c, 0x757080, 0x1e1a22);
    ledge(b, &p, c, 6.4, 0x484653);
    for (tier, (y, h)) in [(6.4, 6.6), (13., 5.8), (18.8, 4.8)].into_iter().enumerate() {
        for k in 0..n {
            let (s, t) = (p[k], p[(k + 1) % n]);
            let back = (c - s).with_y(0.).normalize() * (tier as f32 * 0.9);
            let fire = (k + tier * 2) % 3 == 0;
            bay(b, s - back, t - back, y, |b, w| {
                arch(b, w, Arch { h, deep: 2.2, pier: 0.5, rise: 1., stone: [stone, 0x494753, 0x5b5966][(k + tier) % 3], trim, dark, rail: tier < 2 });
                if fire {
                    // The mouth of a furnace far back in the gallery.
                    let r = w * 0.24;
                    b.f(0xff7a22).mask(GLOD).fyr(vec3(-r, 0.1, -2.15), vec3(r, 0.1, -2.15), vec3(r, h * 0.42, -2.15), vec3(-r, h * 0.42, -2.15));
                    b.f(0xffc060).mask(GLOD).fyr(vec3(-r * 0.6, 0.1, -2.1), vec3(r * 0.6, 0.1, -2.1), vec3(r * 0.5, h * 0.3, -2.1), vec3(-r * 0.5, h * 0.3, -2.1));
                }
            });
            if fire {
                let m = (s + t) * 0.5 - back;
                let side = (t - s).with_y(0.).normalize() * 4.2;
                air.glow(m.with_y(y + h * 0.35) + (c - m).with_y(0.).normalize() * 0.3, side, Vec3::Y * 3.6, 0xff6a24, 0.42);
            }
        }
    }
    let eye = c + vec3(7., 29.5, -5.);
    dome(b, i, &p, 2.6, 23.4, eye, 9., [0x383644, 0x42404e, 0x302e3c]);
    beams(air, eye, 8., FLOOR, 0xffdfb8, 0.17);
    // The roof plates of the old smelter, folded back from the opening.
    for k in 0..9 {
        let a = k as f32 * TAU / 9.;
        let d = vec3(a.sin(), 0., a.cos());
        let s = vec3(d.z, 0., -d.x);
        let (foot, tip) = (eye + d * 8.6, eye + d * 5. + Vec3::Y * 3.8);
        b.f([0xb5823f, 0xc99a52][k % 2]).mask(BRONS).duk(foot - s * 2.3, foot + s * 2.3, tip + s * 1.5, tip - s * 1.5);
    }
    // Metal from the smelters' spouts, one over every basin.
    for (at, _) in basins(i, b'l') {
        let from = nearest(&p, at);
        let lip = at.lerp(from, 0.35).with_y(9.3);
        spout(b, from.with_y(10.6), lip, 0x4a3d40, Some(0xffa03a));
        let half = (from - at).with_y(0.).normalize().cross(Vec3::Y) * 0.55;
        air.fall(lip - Vec3::Y * 0.1, half, 9., 0xffa83c, 1.);
        air.fall(lip - Vec3::Y * 0.1 + half.cross(Vec3::Y) * 0.25, half * 1.9, 9., 0xff5a14, 0.35);
        air.floor(lip.with_y(0.62), 15., 0xff7a2a, 0.5);
        air.plume(lip.with_y(0.6), lip.with_y(13.), (1.6, 6.), 0x8a7a80, 0.6);
    }
    // Cooling water runs over hot billets in the other. That is where the steam comes from.
    for (at, _) in basins(i, b'~') {
        let from = nearest(&p, at);
        let lip = at.lerp(from, 0.35).with_y(9.3);
        spout(b, from.with_y(10.6), lip, 0x6a5038, None);
        let half = (from - at).with_y(0.).normalize().cross(Vec3::Y) * 0.6;
        air.fall(lip - Vec3::Y * 0.1, half, 9., 0x9fd6e8, 0.85);
        for k in 0..3 { b.f([0xff7a2a, 0xd8481c, 0xffa040][k]).mask(GLOD).lada(at + vec3(k as f32 * 1.1 - 1.1, 2.55, 0.4), 0.42, 0.24, 1.1); }
        for k in 0..3 {
            let foot = vec3(at.x + k as f32 * 2.2 - 2.2, 0.3, at.z + (k as f32 - 1.) * 1.4);
            air.plume(foot, foot + vec3(1.5 - k as f32, 13. + 2. * k as f32, 1.), (1.8, 6.), 0xcfdde4, 0.75);
        }
    }
    // The chains of the yoke still hang from the galleries.
    for k in 0..6 {
        let from = p[(k * 4 + 2) % n].with_y(19.5);
        let to = c.lerp(from, 0.45).with_y(13.5 + 1.5 * (k % 2) as f32);
        link_chain(b, from, to, 2.2, 0.55, 0x6b5744);
        b.f(0xb07a3c).mask(BRONS).vid(to, |b| { b.hjul(Vec3::ZERO, 0.8, 0.22, 0.16, 12); });
    }
}
/// A trough from the gallery out over a basin, on a strut.
fn spout(b: &mut B, from: Vec3, lip: Vec3, colour: u32, hot: Option<u32>) {
    let d = lip - from;
    let side = d.with_y(0.).normalize().cross(Vec3::Y) * 0.75;
    for s in [-1., 1.] { b.f(colour).ror(from + side * s, lip + side * s, 0.2, 0.2, 4); }
    b.duk(from - side - Vec3::Y * 0.2, from + side - Vec3::Y * 0.2, lip + side - Vec3::Y * 0.2, lip - side - Vec3::Y * 0.2);
    b.ror(from - Vec3::Y * 3., lip.lerp(from, 0.25) - Vec3::Y * 0.3, 0.2, 0.16, 5);
    if let Some(c) = hot { b.f(c).mask(GLOD).duk(from - side * 0.8, from + side * 0.8, lip + side * 0.8, lip - side * 0.8); }
}

/// M1. Timber galleries round a harbour basin, and a piece of an island held by its chains.
fn harbour(b: &mut B, air: &mut Air, i: &Instans) {
    let (p, c) = (ring(i), heart(i));
    let n = p.len();
    ledge(b, &p, c, 7.6, 0x6d5140);
    for (tier, y) in [7.6, 12.2].into_iter().enumerate() {
        for k in 0..n {
            let (s, t) = (p[k], p[(k + 1) % n]);
            let back = (c - s).with_y(0.).normalize() * (tier as f32 * 1.1);
            bay(b, s - back, t - back, y, |b, w| {
                b.f([0x6a4c38, 0x5c4231, 0x745541][(k + tier) % 3]).duk(vec3(-w * 0.5, 0., -2.4), vec3(w * 0.5, 0., -2.4), vec3(w * 0.5, 4.6, -2.4), vec3(-w * 0.5, 4.6, -2.4));
                b.f(0x4d3729).lada(vec3(-w * 0.5, 2.3, 0.), 0.2, 2.3, 0.2).lada(vec3(0., 4.45, 0.), w * 0.5, 0.18, 0.22).lada(vec3(0., 0.08, -0.9), w * 0.5, 0.12, 1.6);
                for q in 1..8 { b.f([0x59402f, 0x7f5f48][q % 2]).lada(vec3((q as f32 / 8. - 0.5) * w, 2.2, -2.36), 0.1, 2.2, 0.06); }
                b.f(0x4d3729).ror(vec3(-w * 0.5, 0.3, -2.3), vec3(w * 0.5, 4.2, -2.3), 0.12, 0.12, 4);
                for s in [-1., 1.] { b.ror(vec3(s * w * 0.5, 3.2, 0.), vec3(s * (w * 0.5 - 1.2), 4.3, 0.), 0.12, 0.12, 4); }
                b.f(0x8a6546).lada(vec3(0., 1.05, 0.35), w * 0.5, 0.06, 0.08).lada(vec3(0., 0.6, 0.35), w * 0.5, 0.04, 0.05);
                match (k * 5 + tier * 3) % 7 {
                    0 => { b.f(0xffb450).mask(GLOD).lada(vec3(0.3, 1.9, -2.35), 0.55, 0.7, 0.05); b.f(0x4d3729).lada(vec3(0.3, 1.9, -2.32), 0.05, 0.7, 0.06); }
                    2 => { b.f(0x8a6546); for q in 0..3 { b.lada(vec3(q as f32 * 0.9 - 0.9, 0.55 + 0.1 * (q % 2) as f32, -1.5), 0.4, 0.4, 0.4); } }
                    4 => { b.f([0xb8353c, 0xe5d6b4][tier]).hung(|b| { b.duk(vec3(-0.8, 4.2, 0.28), vec3(0.8, 4.2, 0.28), vec3(0.8, 0.4, 0.3), vec3(-0.8, 0.4, 0.3)); }); b.kropp(); }
                    _ => {}
                }
            });
        }
    }
    // Ribs of the great roof that the sea broke open.
    for k in 0..n / 2 {
        if k % 2 == 1 { continue; }
        for s in [k, k + n / 2] {
            let foot = p[s].with_y(16.8);
            let d = (c - foot).with_y(0.);
            let pts: Vec<_> = (0..7).map(|j| { let t = j as f32 / 6.; foot + d * (t * 0.72) + Vec3::Y * ((t * PI * 0.5).sin() * 9.) }).collect();
            b.f([0x5b4232, 0x6a4c36][k / 2 % 2]);
            cord(b, &pts, 0.5, 0.3, 6);
        }
    }
    // The island. It tugs upward, so the chains run down to the galleries.
    // Its stream falls into the basin beneath, so it hangs where that is.
    let pool = nearest(&basins(i, b'~').iter().map(|p| p.0).collect::<Vec<_>>(), c + vec3(-9., 0., -4.));
    let at = vec3(pool.x - 1.2, 17., pool.z - 5.9);
    for (y, r, h, colour) in [(0., 7.2, 1.3, 0x6f6a5c), (-1.4, 6.4, 2.2, 0x7d7264), (-3.6, 4.6, 2.6, 0x6a6158), (-6.2, 2.5, 2.6, 0x5d564f)] {
        b.f(colour).klot(at + Vec3::Y * (y - h * 0.5), vec3(r, h, r * 0.85), 2, 0.12);
    }
    b.f(0x7ea04a).klot(at + Vec3::Y * 0.5, vec3(7.3, 0.9, 6.3), 2, 0.06);
    for k in 0..12 {
        let a = k as f32 * TAU / 12. + 0.2;
        let q = at + vec3(a.sin() * 6.8, 0., a.cos() * 5.8);
        b.f([0x5f7f38, 0x87a24c][k % 2]).ror(q, q - Vec3::Y * (1.2 + 2. * hash(k as i32, 4)), 0.35, 0.02, 5);
    }
    for (x, z) in [(-3.5, 1.5), (-2.3, -2.), (4., -2.5), (4.8, 0.4)] { let q = at + vec3(x, 1., z); b.f(0x3f5f3a).ror(q, q + Vec3::Y * 4.6, 0.75, 0.05, 7); }
    for k in 0..3 {
        let q = at + vec3(k as f32 * 1.9 - 1.6, 1., 1.6);
        b.f(0xd2c3a4).lada(q + Vec3::Y * 1.1, 0.28, 1.1, 0.3);
        if k < 2 { let pts: Vec<_> = (0..6).map(|j| { let t = j as f32 / 5. * PI; q + vec3(0.95 - t.cos() * 0.95, 2.2 + t.sin() * 0.8, 0.) }).collect(); cord(b, &pts, 0.24, 0.24, 5); }
    }
    for k in 0..5 {
        let a = k as f32 * TAU / 5. + 0.5;
        let q = at + vec3(a.sin() * 5.6, -1., a.cos() * 4.6);
        link_chain(b, q, nearest(&p, c + (q - c) * 2.).with_y(8.4), 0.8, 0.7, 0x5a504c);
    }
    let lip = at + vec3(1.2, 0.6, 5.9);
    air.fall(lip, Vec3::X * 1.1, lip.y - 0.2, 0xd5f0f2, 0.88);
    air.fall(lip + vec3(0.3, 0.1, 0.15), Vec3::X * 0.5, lip.y - 0.2, 0xffffff, 0.6);
    // The fall throws spray where it lands.
    air.plume(lip.with_y(0.2), lip.with_y(5.5), (1.5, 3.2), 0xe4f4f4, 0.5);
    for k in 0..4 { let from = c + vec3(4. + 4. * k as f32, 25., -9. + 3. * k as f32); air.shaft(from, lands(from, FLOOR), (1., 1.9), 0xfff0cc, 0.10); }
}

/// M2. High windows, a pale vault, and the kings who bow from every other bay.
fn court(b: &mut B, air: &mut Air, i: &Instans) {
    let (p, c) = (ring(i), heart(i));
    let n = p.len();
    ledge(b, &p, c, 10.7, 0xaec0d6);
    for k in 0..n {
        let (s, t) = (p[k], p[(k + 1) % n]);
        let king = k % 4 == 1;
        bay(b, s, t, 10.7, |b, w| {
            arch(b, w, Arch { h: 11.5, deep: if king { 3. } else { 1.2 }, pier: 0.55, rise: 1.7, stone: [0x94a8ca, 0x869cc2][k % 2], trim: 0xdfeaf6, dark: if king { 0x2c3f66 } else { 0x6d86ab }, rail: false });
            // A cluster of slim shafts in front of each pier.
            for x in [-0.45, 0., 0.45] { b.f(0xd3e1f1).ror(vec3(x - w * 0.5, 0., 0.4), vec3(x - w * 0.5, 11.3, 0.4), 0.2, 0.17, 7); }
            if king {
                b.med(M4::flytt(vec3(0., 0.1, -0.7)).mul(&M4 { x: Vec3::X * 1.45, y: Vec3::Y * 1.5, z: Vec3::Z * 1.45, o: Vec3::ZERO }), bowed_king);
                b.kropp();
            } else {
                let z = -1.1;
                b.f(0xa4d0f0).mask(GLOD);
                let r = w * 0.5 - 0.75;
                b.fyr(vec3(-r, 1., z), vec3(r, 1., z), vec3(r, 6.2, z), vec3(-r, 6.2, z));
                b.fyr(vec3(-r, 6.2, z), vec3(r, 6.2, z), vec3(0.03, 9.9, z), vec3(-0.03, 9.9, z));
                b.f(0xe6f0fa).lada(vec3(0., 5.2, z + 0.06), 0.07, 4.5, 0.08);
                for y in [2.6, 4.4, 6.2] { b.lada(vec3(0., y, z + 0.06), r, 0.05, 0.07); }
                for s in [-1., 1.] { b.ror(vec3(s * r * 0.5, 1., z + 0.06), vec3(s * r * 0.5, 7.6, z + 0.06), 0.05, 0.05, 4); }
            }
        });
        if !king {
            let m = (s + t) * 0.5;
            let inward = (c - m).with_y(0.).normalize();
            if inward.dot(SUN.with_y(0.)) < -0.1 { air.shaft(m.with_y(17.) + inward, (m + inward * 15.).with_y(FLOOR), (1.1, 2.1), 0xd8ecff, 0.12); }
            // Ice gives the window back.
            air.glow((m + inward * 6.).with_y(FLOOR + 0.05), inward * 6.5, inward.cross(Vec3::Y) * 2.1, 0xcfe8ff, 0.34);
        }
    }
    let eye = c + vec3(6., 31., -4.);
    dome(b, i, &p, 0.4, 22.2, eye, 4.5, [0x7088b4, 0x7c94be, 0x667ea8]);
    for k in 0..n {
        // Ribs run from the clusters up to the crown of the vault.
        let foot = p[k].with_y(21.8);
        let pts: Vec<_> = (0..6).map(|j| { let t = j as f32 / 5. * 0.86; foot.lerp(eye, t).with_y(21.8 + (eye.y - 22.8) * (t * PI * 0.5).sin()) }).collect();
        b.f(0xe1ebf6);
        cord(b, &pts, 0.34, 0.2, 6);
        if k % 2 == 0 { b.f(0xd2ecfb).ror(pts[2], pts[2] - Vec3::Y * (1.2 + 1.5 * hash(k as i32, 8)), 0.25, 0.01, 5); }
    }
    beams(air, eye, 4.5, FLOOR, 0xdff0ff, 0.16);
}

/// M3. A broken ring of arches under open storm light, with the herders' rods.
fn ruin(b: &mut B, air: &mut Air, i: &Instans) {
    let (p, c) = (ring(i), heart(i));
    let n = p.len();
    ledge(b, &p, c, 6.2, 0x8d7f9a);
    for k in 0..n {
        let (s, t) = (p[k], p[(k + 1) % n]);
        let left = hash(k as i32, 21);
        bay(b, s, t, 6.2, |b, w| {
            let (stone, trim) = ([0x94849c, 0xa08fa4, 0x877892][k % 3], 0xc0aeb6);
            if left > 0.3 {
                arch(b, w, Arch { h: 7.2, deep: 1.5, pier: 0.6, rise: 1., stone, trim, dark: 0x5c4f70, rail: false });
                if left > 0.72 { arch_over(b, w, stone, trim); }
            } else {
                // Only the pier is left, and what fell from it.
                b.f(stone).tapp(vec3(-w * 0.5, 0., -0.6), (0.6, 0.8), (0.5, 0.65), 2.2 + 9. * left);
                for q in 0..4 { let u = hash(k as i32, q); b.f(trim).med(M4::flytt(vec3((u - 0.4) * w * 0.7, 0.3, -0.5 - u)).mul(&M4::rz(u * 2.)), |b| { b.lada(Vec3::ZERO, 0.4, 0.28, 0.35); }); }
            }
            if k % 3 == 0 {
                b.f(0xb98a4e).mask(BRONS).ror(vec3(-w * 0.5, 0., 0.5), vec3(-w * 0.5, 14.5, 0.5), 0.13, 0.06, 6).hjul(vec3(-w * 0.5, 15., 0.5), 0.55, 0.1, 0.07, 12);
                b.f(0xe6ccff).mask(GLOD).klot(vec3(-w * 0.5, 15., 0.5), Vec3::splat(0.22), 1, 0.);
            }
        });
    }
    // Stones the storm never put down again.
    for k in 0..9 {
        let a = k as f32 * 2.399;
        let r = 9. + 2.6 * k as f32;
        let q = c + vec3(a.sin() * r, 15. + 9. * hash(k, 3), a.cos() * r);
        let s = 0.9 + 1.7 * hash(3, k);
        b.f([0x7a6c86, 0x8c7c90][k as usize % 2]).klot(q, vec3(s * 1.3, s * 0.8, s), 1, 0.15).klot(q - Vec3::Y * s * 0.8, vec3(s * 0.7, s, s * 0.6), 1, 0.2);
        b.f(0xb7a24a).klot(q + Vec3::Y * s * 0.55, vec3(s * 1.15, s * 0.3, s * 0.9), 1, 0.1);
    }
    grass(b, i, [0xc9a24a, 0xd9b75c, 0xa9893e]);
    for k in 0..5 { let from = c + vec3(-4. + 5. * k as f32, 24., -16. + 5. * k as f32); air.shaft(from, lands(from, FLOOR), (1.4, 2.8), 0xffdca0, 0.13); }
}
/// A second, smaller arcade where the ruin still stands to its full height.
fn arch_over(b: &mut B, w: f32, stone: u32, trim: u32) {
    for s in [-1., 1.] { b.vid(vec3(s * w * 0.25, 7.2, -0.3), |b| arch(b, w * 0.5, Arch { h: 4., deep: 1., pier: 0.35, rise: 1., stone, trim, dark: 0x5c4f70, rail: false })); }
}
/// Tufts that stand no higher than a shin on the squares that are grass.
fn grass(b: &mut B, i: &Instans, colours: [u32; 3]) {
    for j in 0..i.h { for k in 0..i.w {
        if i.ruta(k, j) != b'g' { continue; }
        let m = i.mitt(k, j);
        for s in 0..26 {
            let (u, v) = (hash(k * 31 + s, j * 7), hash(j * 13 + s * 5, k));
            let at = vec3(m.x + (u - 0.5) * 3.3, FLOOR, m.z + (v - 0.5) * 3.3);
            let (x, z) = i.vid(at.x, at.z);
            if matches!(i.ruta(x, z), b'#' | b'~' | b'l') { continue; }
            let (sn, cs) = (u * 40.).sin_cos();
            for q in 0..3 {
                let d = vec3(cs, 0., sn) * (q as f32 - 1.) * 0.11;
                let tip = at + d * 2.1 + vec3(0.03, 0.2 + 0.14 * v, 0.);
                b.f(colours[(s as usize + q) % 3]).tri(at + d - vec3(cs, 0., sn) * 0.05, at + d + vec3(cs, 0., sn) * 0.05, tip);
                b.tri(at + d + vec3(cs, 0., sn) * 0.05, at + d - vec3(cs, 0., sn) * 0.05, tip);
            }
        }
    } }
}

/// O1 and O4. Arcades of a drowned city up the walls of a cavern, falls between them and one shaft of day.
fn deep(b: &mut B, air: &mut Air, i: &Instans) {
    let (p, c) = (ring(i), heart(i));
    let n = p.len();
    ledge(b, &p, c, 8.6, 0x565a7c);
    for (tier, (y, h)) in [(8.6, 8.), (16.6, 7.), (23.6, 5.8)].into_iter().enumerate() {
        for k in 0..n {
            let (s, t) = (p[k], p[(k + 1) % n]);
            let back = (c - s).with_y(0.).normalize() * (tier as f32 * 1.6);
            let whole = tier == 0 || hash(k as i32, tier as i32 * 9) > 0.28;
            bay(b, s - back, t - back, y, |b, w| {
                let stone = [0x7f88a6, 0x727b9c, 0x8c95b0][(k + tier) % 3];
                if whole {
                    arch(b, w, Arch { h, deep: 2.6, pier: 0.7, rise: 1., stone, trim: 0x9dabd0, dark: 0x1c2858, rail: false });
                    b.f([0x5f8a4a, 0x7ba052][k % 2]).klot(vec3(w * 0.2, h - 0.05, 0.35), vec3(w * 0.28, 0.2, 0.3), 1, 0.3);
                    if k % 2 == 0 { for q in 0..3 { let x = q as f32 * 0.6 - w * 0.3; b.ror(vec3(x, h, 0.5), vec3(x, h - 1.2 - 1.6 * hash(k as i32, q), 0.52), 0.12, 0.01, 4); } }
                } else {
                    for q in 0..3 { let u = hash(k as i32 * 3, q); b.f(stone).klot(vec3((q as f32 - 1.) * w * 0.33, h * 0.4, -1.6), vec3(w * 0.28, h * (0.5 + 0.2 * u), 1.4), 1, 0.18); }
                }
            });
        }
    }
    let eye = c + vec3(9., 43., -6.);
    dome(b, i, &p, 3.8, 29., eye, 8., [0x4e587c, 0x5a6488, 0x454e70]);
    for k in 0..26 {
        let a = k as f32 * 2.399;
        let r = 11. + 0.9 * k as f32;
        let q = c + vec3(a.sin() * r, 0., a.cos() * r * 0.8);
        let y = 42. - r * 0.38;
        b.f([0x39406c, 0x4a5382][k as usize % 2]).ror(q.with_y(y), q.with_y(y - 3. - 5. * hash(k, 2)), 1.2, 0.02, 6);
    }
    beams(air, eye, 7.5, FLOOR, 0xfff0c8, 0.24);
    // Water from the arcades into the two pools, and threads of it farther round.
    for (at, _) in basins(i, b'~') {
        let from = nearest(&p, at);
        let side = (from - c).with_y(0.).normalize().cross(Vec3::Y);
        let lip = at.lerp(from, 0.45).with_y(8.9);
        b.f(0x6f7ba0).ror(from.with_y(8.3), lip - Vec3::Y * 0.5, 1.1, 0.8, 6);
        air.fall(from.with_y(23.8) + (c - from).with_y(0.).normalize() * 0.9, side * 1.3, 14.8, 0x9fdcf0, 0.8);
        air.fall(lip, side * 1.5, 8.6, 0xb8ecf6, 0.85);
        air.plume(lip.with_y(0.2), lip.with_y(7.), (2., 4.5), 0xa9d4e6, 0.5);
        air.floor(at.with_y(0.2), 6.5, 0x3fd8e0, 0.5);
    }
    for k in [3, 8, 14, 19, 25] {
        let q = p[k % n];
        let d = (c - q).with_y(0.).normalize();
        air.fall(q.with_y(23.6) + d * 0.6, d.cross(Vec3::Y) * 0.7, 15., 0x8fd0ea, 0.65);
    }
    // Flowers and ferns on the ledge, as in the painting's foreground.
    for k in 0..n {
        let m = (p[k] + p[(k + 1) % n]) * 0.5;
        let q = m + (c - m).with_y(0.).normalize() * 0.3;
        for s in 0..4 { let u = hash(k as i32, s); b.f([0x8f6ad0, 0x5f8a4a, 0xa884e0, 0x4f7a44][s as usize]).klot(q.with_y(8.75) + vec3(u - 0.5, 0.1, hash(s, k as i32) - 0.5) * 1.8, vec3(0.5, 0.35, 0.45), 1, 0.3); }
    }
}

/// True where a wall has rock behind it all the way, so a cliff can stand there.
fn outer(i: &Instans, at: Vec3, out: Vec3) -> bool {
    let q = at - out * T * 1.6;
    let (k, j) = i.vid(q.x, q.z);
    let r = at - out * T * 2.6;
    let (x, z) = i.vid(r.x, r.z);
    i.ruta(k, j) == b'#' && i.ruta(x, z) == b'#'
}
fn against(b: &mut B, at: Vec3, out: Vec3, f: impl FnOnce(&mut B)) { b.med(M4::flytt(at).mul(&M4::ry(out.x.atan2(out.z))), f); }

/// K1. Red cliffs over the walls, arches cut in them, and scaffolds with bells.
fn canyon(b: &mut B, air: &mut Air, i: &Instans) {
    let strata = [0xc4633c, 0xb0532f, 0xd27a48, 0xa8492c, 0xdb8c58];
    for (at, out, id) in faces(i) {
        let u = hash(id, 11);
        if outer(i, at, out) {
            against(b, at, out, |b| {
                // Bands of stone, each set back a little and none of them level.
                let mut y = 7.6;
                for k in 0..4 {
                    let h = 2.6 + 1.6 * hash(id, k);
                    let z = -1.4 - 0.7 * k as f32 + 0.8 * hash(k, id);
                    b.f(strata[(id as usize + k as usize) % 5]).tapp(vec3(0., y, z), (1.75, 1.6), (1.65, 1.35), h);
                    y += h - 0.1;
                }
            });
            if id % 5 == 0 { against(b, at, out, |b| { b.vid(vec3(0., 8.2, 0.55), |b| arch(b, 3.6, Arch { h: 5.6, deep: 1.7, pier: 0.45, rise: 1., stone: 0xbd5f3a, trim: 0xe09a68, dark: 0x6a2a22, rail: true })); }); }
        }
        if id % 6 == 1 {
            // A working platform on brackets, with a bell to be finished.
            against(b, at, out, |b| {
                b.f(0x6f4a32).lada(vec3(0., 4.75, 0.95), 1.55, 0.09, 1.);
                for s in [-1., 1.] { b.f(TIMBER).ror(vec3(s * 1.3, 3.6, 0.1), vec3(s * 1.3, 4.66, 1.7), 0.1, 0.1, 5).ror(vec3(s * 1.4, 4.7, 1.8), vec3(s * 1.4, 7.6, 1.8), 0.09, 0.09, 5); }
                b.lada(vec3(0., 7.5, 1.8), 1.7, 0.12, 0.12).lada(vec3(0., 5.7, 1.85), 1.5, 0.05, 0.05);
                let r = 0.42 + 0.2 * u;
                let y = 7.1;
                for (k, (h, a, g)) in [(0., 0.3, 0.55), (0.35, 0.55, 0.68), (1.1, 0.68, 0.85), (1.6, 0.85, 1.05)].into_iter().enumerate() {
                    let down = [0.35, 0.75, 0.5, 0.18][k];
                    b.f([0x8f7a52, 0xa98a55, 0x9c8050, 0xc09a5a][k]).mask(BRONS).ror(vec3(0., y - h * r * 1.3, 1.8), vec3(0., y - (h + down) * r * 1.3, 1.8), a * r, g * r, 12);
                }
            });
        }
        if id % 9 == 4 {
            // Kilns push light out over the floor.
            air.floor(at + out * 2.4 + Vec3::Y * 0.06, 4.4, 0xff8a3c, 0.5);
            air.glow(at + out * 0.3 + Vec3::Y * 1.6, out.cross(Vec3::Y) * 2.6, Vec3::Y * 2.6, 0xff7a30, 0.4);
            air.plume(at + out * 0.3 + Vec3::Y * 7.6, at + vec3(2., 16., 1.), (0.5, 2.4), 0xb8a49a, 0.55);
        }
    }
    // Arches of living rock between the cliffs, high over the work.
    for (k, (c, half, _)) in spans(i, 7).enumerate() {
        let n = 12;
        let pts: Vec<_> = (0..=n).map(|j| { let t = j as f32 / n as f32; c + vec3((t * 2. - 1.) * (half + 1.8), 10. + (t * PI).sin() * 5.5, (k as f32 * 2.).sin() * 2.) }).collect();
        for (j, q) in pts.windows(2).enumerate() { b.f(strata[j % 5]).ror(q[0], q[1], 1.7 - 0.6 * (j as f32 / n as f32 * PI).sin(), 1.7 - 0.6 * ((j + 1) as f32 / n as f32 * PI).sin(), 7); }
        for s in 0..3 { let from = c + vec3((s as f32 - 0.6) * half * 0.6 + 6., 17., -4. - s as f32); air.shaft(from, lands(from, FLOOR), (0.9, 1.9), 0xffe2b0, 0.17); }
    }
    grass(b, i, [0x6f8f3c, 0x8aa548, 0x577a34]);
}

/// K2. A street that is indoors: upper storeys, shingles, gears, and sun through the gaps in the roof.
fn house(b: &mut B, air: &mut Air, i: &Instans) {
    for (at, out, id) in faces(i) {
        if !outer(i, at, out) { continue; }
        against(b, at, out, |b| {
            // A storey that leans out over the first, as old houses do.
            b.f([0x5f83a4, 0x527390, 0x6b8fae][id as usize % 3]).lada(vec3(0., 9.4, -0.7), 1.5, 2., 1.1);
            b.f(0x6a4630).lada(vec3(0., 7.5, -0.6), 1.5, 0.2, 1.3).lada(vec3(-1.4, 9.4, 0.42), 0.12, 2., 0.08).lada(vec3(0., 11.3, 0.42), 1.5, 0.14, 0.08);
            if id % 2 == 0 {
                b.f(0xffc978).mask(GLOD).lada(vec3(0.05, 9.6, 0.42), 0.5, 0.65, 0.04);
                b.f(0x6a4630).lada(vec3(0.05, 9.6, 0.46), 0.04, 0.65, 0.04).lada(vec3(0.05, 9.7, 0.46), 0.5, 0.04, 0.04);
                b.f(0xa84a3c).lada(vec3(-0.62, 9.6, 0.45), 0.14, 0.7, 0.04).lada(vec3(0.72, 9.6, 0.45), 0.14, 0.7, 0.04);
                for k in 0..4 { b.f([0xd86a7c, 0x6f9448, 0xe9b04c, 0x7fa050][k]).klot(vec3(k as f32 * 0.3 - 0.4, 8.85, 0.6), vec3(0.19, 0.17, 0.16), 0, 0.2); }
            }
            // The roof comes down over it in red shingles.
            for k in 0..5 {
                let (y, z) = (11.2 + k as f32 * 0.52, 1.2 - k as f32 * 0.62);
                b.f([0xb5493a, 0x9c3d34, 0xc25a42][(k + id as usize) % 3]).tapp(vec3(0., y, z), (1.52, 0.5), (1.52, 0.38), 0.24);
            }
            if id % 7 == 2 {
                // One of the wheels that make the floor walk.
                b.med(M4::flytt(vec3(0., 5.3, 0.3)), |b| { b.f(BRASS).mask(BRONS).hjul(Vec3::ZERO, 1.05, 0.22, 0.1, 14); for k in 0..12 { let a = k as f32 * TAU / 12.; b.lada(vec3(a.cos() * 1.14, a.sin() * 1.14, 0.), 0.11, 0.11, 0.09); } for k in 0..3 { let a = k as f32 * PI / 3.; let d = vec3(a.cos(), a.sin(), 0.) * 0.95; b.ror(-d, d, 0.06, 0.06, 4); } });
            }
        });
    }
    for (c, half, n) in spans(i, 4) {
        // Rows of boards between the trusses, with gaps that let the day in.
        for k in 0..7 {
            let x = (k as f32 / 6. - 0.5) * 2. * half;
            if (k + n) % 3 == 0 {
                let from = c + vec3(x + 4.5, 11., -3.);
                air.shaft(from, lands(from, FLOOR), (0.8, 1.3), 0xfff0c8, 0.17);
                continue;
            }
            let y = |x: f32| 8. + 3. * (1. - (x / half).abs());
            let w = half / 7.;
            b.f([0x7a5238, 0x6a4630][k % 2]).duk(c + vec3(x - w, y(x - w), 1.), c + vec3(x + w, y(x + w), 1.), c + vec3(x + w, y(x + w), 6.), c + vec3(x - w, y(x - w), 6.));
            for z in [1.5, 3.5, 5.5] { b.f(TIMBER).ror(c + vec3(x - w, y(x - w) - 0.1, z), c + vec3(x + w, y(x + w) - 0.1, z), 0.1, 0.1, 4); }
        }
    }
}

/// K3. The whole hall is one great birdcage, with the night outside its bars.
fn cage(b: &mut B, air: &mut Air, i: &Instans) {
    for (k, (c, half, _)) in spans(i, 1).enumerate() {
        let pts: Vec<_> = (0..=10).map(|j| { let a = j as f32 * PI / 10.; c + vec3(-a.cos() * (half + 0.9), 6.6 + a.sin() * 8., 0.) }).collect();
        b.f([0xb98a42, 0x9a7036][k % 2]).mask(BRONS);
        cord(b, &pts, 0.13, 0.13, 5);
        if k % 4 == 1 {
            for x in [-0.35, 0.3] {
                // Moonlight between the bars.
                let from = c + vec3(x * half + 5., 14., -4.);
                air.shaft(from, lands(from, FLOOR), (1., 2.), 0x9a92ff, 0.16);
            }
        }
    }
    for (c, half, n) in spans(i, 3) {
        let next = T * 3.;
        for j in 1..10 {
            let a = j as f32 * PI / 10.;
            let q = c + vec3(-a.cos() * (half + 0.9), 6.6 + a.sin() * 8., 0.);
            b.f(0xa57a3a).mask(BRONS).ror(q, q + Vec3::Z * next, 0.08, 0.08, 4);
        }
        b.f(0x35253a).lada(c + vec3(0., 9.6, 1.5), half + 0.6, 0.24, 0.24);
        for s in [-1., 1.] { b.ror(c + vec3(s * half, 7., 1.5), c + vec3(s * half * 0.45, 9.5, 1.5), 0.17, 0.17, 4); }
        // Two tall cages, one of them with the fire bird of the painting in it.
        for s in [-1f32, 1.] {
            let u = hash(n as i32, s as i32);
            let at = c + vec3(s * half * (0.55 + 0.2 * u), 5.5 + 1.2 * u, 3. + 2. * u);
            b.vid(at, |b| {
                let (r, h) = (1.15, 2.2);
                b.f(0xcf9d4a).mask(BRONS).kon(Vec3::ZERO, r, r, 0.14, 16);
                for y in [1.1, 2.2] { b.med(M4::flytt(Vec3::Y * y).mul(&M4::rx(PI * 0.5)), |b| { b.hjul(Vec3::ZERO, r, 0.06, 0.04, 16); }); }
                for k in 0..16 { let a = k as f32 * TAU / 16.; let d = vec3(a.cos(), 0., a.sin()) * r * 0.97; b.ror(d, d + Vec3::Y * h, 0.03, 0.03, 4).ror(d + Vec3::Y * h, d * 0.45 + Vec3::Y * (h + 0.7), 0.03, 0.03, 4).ror(d * 0.45 + Vec3::Y * (h + 0.7), Vec3::Y * (h + 0.95), 0.03, 0.03, 4); }
                b.f(0x8a6b45).ror(Vec3::Y * (h + 0.9), Vec3::Y * (9.4 - at.y + FLOOR), 0.04, 0.04, 4);
                let bird = if s > 0. { [0xe8602c, 0xf2a03c, 0xc23a2c] } else { [0xe6e0ee, 0xc6bcd8, 0x9a92b8] };
                b.f(bird[0]).klot(vec3(0., 1., 0.), vec3(0.3, 0.42, 0.34), 1, 0.04).ror(vec3(0., 1.3, 0.1), vec3(0., 1.75, 0.24), 0.16, 0.1, 7).klot(vec3(0., 1.84, 0.27), vec3(0.14, 0.13, 0.17), 1, 0.);
                b.f(0xf2c14e).ror(vec3(0., 1.83, 0.4), vec3(0., 1.76, 0.58), 0.05, 0., 4);
                for k in 0..5 { let a = (k as f32 - 2.) * 0.35; b.f(bird[k % 3]).duk(vec3(a * 0.3 - 0.05, 0.9, -0.24), vec3(a * 0.3 + 0.05, 0.9, -0.24), vec3(a * 0.9 + 0.08, 0.1, -0.62), vec3(a * 0.9 - 0.08, 0.1, -0.62)); b.ror(vec3(0., 1.95, 0.22), vec3(a * 0.5, 2.25, 0.02), 0.03, 0.01, 4); }
            });
        }
    }
    for p in super::bowls(i) { air.floor(p.with_y(FLOOR + 0.06), 4.2, 0xff9a40, 0.42); air.glow(p + Vec3::Y * 0.3, Vec3::X * 1.1, Vec3::Y * 1.1, 0xffa850, 0.3); }
}

/// K4. Trunks behind trunks, curtains of gold moss and mist along the ground.
fn wood(b: &mut B, air: &mut Air, i: &Instans) {
    for (at, out, id) in faces(i) {
        let (u, v) = (hash(id, 41), hash(id, 43));
        if outer(i, at, out) && id % 2 == 0 {
            let foot = at - out * (3.5 + 4. * u);
            // A trunk is three metres through. It needs rock, or nothing at all, on every side.
            if [(-3.2, 0.), (3.2, 0.), (0., -3.2), (0., 3.2)].iter().any(|&(x, z)| { let (k, j) = i.vid(foot.x + x, foot.z + z); i.ruta(k, j) != b'#' }) { continue; }
            let top = foot + vec3((v - 0.5) * 6., 26., (u - 0.5) * 6.);
            let bend = foot.lerp(top, 0.45) + vec3(u - 0.5, 0., v - 0.5) * 5.;
            b.f([0x332e2e, 0x3d3632, 0x2b2a2c][id as usize % 3]);
            cord(b, &[foot, foot.lerp(bend, 0.4), bend, top], 1.9 + u, 0.9, 9);
            for k in 0..3 { let q = bend.lerp(top, k as f32 * 0.3); let d = out * (3. + 3. * hash(id, k)) + vec3(v - 0.5, 0., u - 0.5) * 7. + Vec3::Y * 2.; b.ror(q, q + d, 0.5, 0.08, 6); b.f([0x2f3d2c, 0x3b4a30][k as usize % 2]).klot(q + d, vec3(3.2, 1.2, 2.8), 1, 0.3); b.f(0x332e2e); }
        }
        if id % 4 == 1 {
            // Moss in one long curtain, lit from behind where the canopy opens.
            against(b, at, out, |b| {
                for k in 0..9 {
                    let (w, l) = (0.3, 1.6 + 2.6 * hash(id, k));
                    let x = k as f32 * 0.42 - 1.7;
                    let (y, z) = (8.6 + 0.5 * (k as f32).sin(), 1.1 + 0.5 * hash(k, id));
                    b.f([0xb5a63c, 0x94953a, 0xcdb94a][k as usize % 3]).duk(vec3(x - w, y, z), vec3(x + w, y + 0.1, z), vec3(x + w * 0.2, y - l, z + 0.1), vec3(x - w * 0.3, y - l * 0.9, z));
                }
                b.f(0x332e2e).ror(vec3(-2.2, 8.3, 0.9), vec3(2.3, 9.1, 1.4), 0.34, 0.2, 7);
            });
        }
    }
    for (k, (c, half, _)) in spans(i, 3).enumerate() {
        let s = if k % 2 == 0 { -1. } else { 1. };
        air.plume(c + vec3(-half * 0.9 * s, 0.9, 1.), c + vec3(half * 0.9 * s, 1.6, 2.5), (1.4, 2.6), 0xaabfc2, 0.5);
        if k % 2 == 0 { let from = c + vec3(5. - 4. * s, 15., -4.); air.shaft(from, lands(from, FLOOR), (1.1, 2.2), 0xd8dca0, 0.15); }
    }
    grass(b, i, [0x55703a, 0x6d8440, 0x435c34]);
}
