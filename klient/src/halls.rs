//! What the nine halls are made of, after K1 to K4 and M1 to M3 in docs/plates.
//! Nothing here can be walked into. It hangs above four metres or stays within
//! a hand's breadth or two of a wall that is already solid.
use crate::bygg::{B, GLOD, M4};
use karna::{
    Vec3,
    brus::hash,
    instans::{Instans, T},
    vec3,
};

const TIMBER: u32 = 0x6b4a34;
const BRASS: u32 = 0xc9954a;
const FLOOR: f32 = 0.5;

/// Wall, coping and floor of each hall.
pub const STONE: [(u32, u32, u32); 9] = [
    (0xb0745a, 0xcc9670, 0xa88a6c),
    (0x587794, 0x7a5238, 0x9c7e5e),
    (0x6f6478, 0x8a7c88, 0x8d8488),
    (0x3c3a34, 0x4d4b40, 0x646a54),
    (0x6e5a56, 0x8a726a, 0x7c6c68),
    (0x7d6450, 0x98785a, 0x97907e),
    (0x8b9cb8, 0xc3cfdf, 0x9fafc4),
    (0x857a94, 0xa79bae, 0x968e8a),
    (0x565270, 0x6c688a, 0x64607a),
];

/// Height of the wall over one square. Built halls are level, ruins are not.
pub fn height(mall: usize, u: f32) -> f32 {
    match mall {
        1 | 2 | 5 => 7.4,
        6 => 10.5,
        3 => 6.5 + u,
        7 => 3.8 + u * u * 6.,
        _ => 8.4 + u * 2.4,
    }
}

/// Every stretch of wall that faces open floor: foot, direction into the room
/// and a number of its own.
fn faces(i: &Instans) -> impl Iterator<Item = (Vec3, Vec3, i32)> + '_ {
    (0..i.h).flat_map(move |j| {
        (0..i.w).filter(move |&k| i.ruta(k, j) == b'#').flat_map(move |k| {
            [(1, 0), (-1, 0), (0, 1), (0, -1)].into_iter().filter(move |&(x, z)| {
                let c = i.ruta(k + x, j + z);
                c != b'#' && c != b'D'
            }).map(move |(x, z)| {
                let out = vec3(x as f32, 0., z as f32);
                let id = (hash(k * 37 + x * 5, j * 53 + z * 11) * 9973.) as i32;
                (i.mitt(k, j).with_y(FLOOR) + out * T * 0.5, out, id)
            })
        })
    })
}
/// Rows that carry something across the room: middle and half width.
fn spans(i: &Instans, every: usize) -> impl Iterator<Item = (Vec3, f32, usize)> + '_ {
    (3..i.h - 2).step_by(every).enumerate().filter_map(move |(n, j)| {
        let open = |k: &i32| i.ruta(*k, j) != b'#';
        let (a, b) = ((0..i.w).find(open)?, (0..i.w).rev().find(open)?);
        let mid = (i.mitt(a, j) + i.mitt(b, j)) * 0.5;
        Some((mid.with_y(FLOOR), (b - a + 1) as f32 * T * 0.5, n))
    })
}
/// Fire bowls over the menagerie, and the lamps of the walking house.
fn bowls(i: &Instans) -> impl Iterator<Item = Vec3> + '_ {
    let every = if i.mall == 1 { 4 } else { 3 };
    spans(i, every).filter(move |_| matches!(i.mall, 1 | 2)).flat_map(|(c, half, n)| {
        let x = half * if n % 2 == 0 { 0.38 } else { 0.62 };
        [c + vec3(-x, 5.2, 0.), c + vec3(x, 5.2, 0.)]
    })
}
/// Lights that hang in the hall, for the nearest few real lamps.
pub fn lamps(i: &Instans) -> impl Iterator<Item = Vec3> + '_ { bowls(i).map(|p| p - Vec3::Y * 0.4) }

/// A cord through points that sag and swell.
fn cord(b: &mut B, points: &[Vec3], r0: f32, r1: f32, n: usize) {
    let last = (points.len() - 1) as f32;
    for (k, p) in points.windows(2).enumerate() {
        let r = |k: usize| r0 + (r1 - r0) * k as f32 / last;
        b.ror(p[0], p[1], r(k), r(k + 1), n);
    }
}
fn banner(b: &mut B, cloth: u32, y: f32) {
    b.f(TIMBER).ror(vec3(-0.75, y, 0.14), vec3(0.75, y, 0.14), 0.05, 0.05, 6);
    for (a, c, colour) in [(0., 1.7, cloth), (1.7, 1.95, BRASS)] {
        b.f(colour).lada(vec3(0., y - (a + c) * 0.5, 0.13), 0.6, (c - a) * 0.5, 0.02);
    }
    for s in [-1., 1.] {
        let q = |x: f32, d: f32| vec3(x * s, y - d, 0.13);
        b.f(cloth).duk(q(0.6, 1.95), q(0., 1.95), q(0.3, 2.35), q(0.6, 2.6));
    }
}
/// Leaves and flower heads down a wall, `long` metres from the coping.
fn vine(b: &mut B, id: i32, top: f32, long: f32, leaf: u32, bloom: u32) {
    for s in 0..3 {
        let x = (s as f32 - 1.) * 0.8 + hash(id, s) * 0.3 - 0.15;
        let l = long * (0.55 + 0.45 * hash(s, id));
        b.f(0x4d3a2a).ror(vec3(x, top, 0.06), vec3(x, top - l, 0.1), 0.035, 0.015, 5);
        for k in 0..(l / 0.42) as i32 {
            let u = hash(id + k * 7, s * 13);
            let at = vec3(x + (u - 0.5) * 0.5, top - 0.2 - k as f32 * 0.42, 0.14);
            let size = 0.13 + 0.12 * u;
            b.f(if k % 3 == 2 { bloom } else { leaf }).klot(at, vec3(size * 1.1, size * 1.2, 0.09), 0, 0.3);
        }
    }
}

pub fn dress(b: &mut B, i: &Instans) {
    b.kropp();
    for (at, out, id) in faces(i) {
        let turn = M4::flytt(at).mul(&M4::ry(out.x.atan2(out.z)));
        b.med(turn, |b| face(b, i.mall, id));
    }
    match i.mall {
        1 => for (c, half, _) in spans(i, 4) { b.vid(c, |b| truss(b, half + T)); },
        2 => for (c, half, n) in spans(i, 3) { b.vid(c, |b| perch(b, half, n)); },
        3 => for (c, half, n) in spans(i, 3) { b.vid(c, |b| boughs(b, half, n as i32)); },
        5 => for (c, half, n) in spans(i, 4) { b.vid(c, |b| rib(b, half, n)); },
        6 => for (c, half, _) in spans(i, 3) { b.vid(c, |b| vault(b, half)); },
        8 => for (c, half, n) in spans(i, 4) { b.vid(c, |b| roots(b, half, n as i32)); },
        _ => {}
    }
    for p in bowls(i) { b.vid(p, |b| bowl(b, if i.mall == 1 { 2.4 } else { 1.7 })); }
    b.kropp();
}

/// One stretch of wall, three metres wide, seen from the room: +Z is towards us.
fn face(b: &mut B, mall: usize, id: i32) {
    match mall {
        0 => match id % 9 {
            0 | 5 => vine(b, id, 7.4, 4.2, 0x5f7a3c, 0x9a70c8),
            2 => banner(b, 0xa8323a, 6.4),
            4 => kiln(b),
            _ => for k in 0..3 {
                // Loose courses of the canyon's own stone.
                let (u, v) = (hash(id, k), hash(k, id));
                b.f(if u < 0.5 { 0xbd6c48 } else { 0x8f4732 }).lada(vec3((u - 0.5) * 1.2, 1.3 + k as f32 * 2.2 + v, 0.), 0.35 + v * 0.5, 0.16 + u * 0.14, 0.1);
            },
        },
        1 => {
            b.f(0x7a5238).lada(vec3(0., 0.45, 0.), 1.5, 0.45, 0.07).lada(vec3(0., 6.9, 0.), 1.5, 0.16, 0.12);
            b.f(0xd9c7a0).lada(vec3(0., 0.96, 0.), 1.5, 0.06, 0.11).lada(vec3(0., 3.35, 0.), 1.5, 0.07, 0.1);
            for s in [-1., 1.] { b.f(0x5b3c2a).lada(vec3(s * 1.4, 3.5, 0.), 0.1, 3.5, 0.13); }
            for k in 0..6 { b.f(if k % 2 == 0 { 0x5f83a4 } else { 0x527390 }).lada(vec3(k as f32 * 0.44 - 1.1, 5.1, 0.), 0.2, 1.65, 0.05); }
            match id % 4 {
                0 => {
                    b.f(0xe6d8b6).lada(vec3(0., 2.15, 0.), 0.82, 0.92, 0.1);
                    b.f(0xc99a58).mask(GLOD).lada(vec3(0., 2.15, 0.), 0.7, 0.8, 0.115);
                    b.f(0x7a5238).lada(vec3(0., 2.15, 0.), 0.04, 0.8, 0.14).lada(vec3(0., 2.35, 0.), 0.7, 0.035, 0.14);
                    b.f(0xa84a3c).lada(vec3(-0.98, 2.15, 0.), 0.16, 0.86, 0.12).lada(vec3(0.98, 2.15, 0.), 0.16, 0.86, 0.12);
                    b.f(0x8b5b3a).lada(vec3(0., 1.16, 0.12), 0.8, 0.1, 0.13);
                    for k in 0..5 { b.f([0xd86a7c, 0x6f9448, 0xe9b04c][k % 3]).klot(vec3(k as f32 * 0.32 - 0.64, 1.36, 0.14), vec3(0.17, 0.15, 0.12), 0, 0.2); }
                }
                1 => {
                    b.f(0x7a5238).lada(vec3(0., 2.2, 0.), 0.56, 0.7, 0.09);
                    b.f([0x9cc3c4, 0xd6b27a, 0xb8846a][(id / 4 % 3) as usize]).lada(vec3(0., 2.2, 0.), 0.46, 0.6, 0.105);
                    b.f(0x55745a).klot(vec3(0.05, 1.95, 0.1), vec3(0.32, 0.22, 0.03), 0, 0.2);
                }
                _ => for k in 0..5 { b.f(if k % 2 == 0 { 0xcdb68c } else { 0xbfa477 }).lada(vec3(k as f32 * 0.54 - 1.08, 2.15, 0.), 0.25, 1.12, 0.04); },
            }
        }
        2 => {
            b.f(0x3b2a35).lada(vec3(0., 3.7, 0.), 1.5, 0.17, 0.17);
            for s in [-1., 1.] { b.lada(vec3(s * 1.42, 3.5, 0.), 0.13, 3.6, 0.16); }
            if id % 3 == 0 { vine(b, id, 6.8, 4.6, 0xa5303c, 0xd4504a); }
        }
        3 => {
            // Trunks stand shoulder to shoulder where another hall has walls.
            let u = hash(id, 3);
            let foot = vec3((u - 0.5) * 0.7, -0.6, -0.95);
            b.f(if u < 0.5 { 0x5a4a3c } else { 0x4b423c }).ror(foot, foot + vec3(u - 0.5, 15., -0.6), 1.28 + u * 0.1, 0.6, 9);
            for s in [-1., 1.] { b.ror(foot + vec3(s * 0.5, 1.8, 0.35), vec3(s * 1.25, -0.1, 0.1), 0.34, 0.12, 6); }
// Moss in torn sheets, never two at the same height.
            for k in 0..5 {
                let (u, v) = (hash(id, k), hash(k * 3, id));
                if u < 0.35 { continue; }
                let (x, y, w, l) = ((v - 0.5) * 1.9, 1.4 + k as f32 * 1.25 + v, 0.16 + u * 0.3, 0.5 + v * 1.3);
                let q = |x: f32, y: f32| vec3(x, y, 0.42);
                b.f([0x5f7034, 0x4f6232, 0x74823c][k as usize % 3]).duk(q(x - w, y), q(x + w, y + 0.12), q(x + w * 0.45, y - l), q(x - w * 0.6, y - l * 0.7));
            }
            if id % 3 == 0 {
                for k in 0..4 {
                    let at = vec3(k as f32 * 0.42 - 0.7, 0.55 + hash(k, id) * 1.3, 0.04);
                    b.f(0x7cf0b4).mask(GLOD).kon(at, 0.16, 0.05, 0.09, 7);
                    b.f(0xb8c7a0).kon(at - Vec3::Y * 0.14, 0.03, 0.04, 0.14, 5);
                }
            }
        }
        5 => {
            for k in 0..5 { b.f([0x7d5f46, 0x6a4f3c, 0x745741][(k + id as usize) % 3]).lada(vec3(0., 0.8 + k as f32 * 1.5, 0.), 1.5, 0.66, 0.05); }
            b.f(0x3f6a5c).lada(vec3(0., 0.2, 0.), 1.5, 0.34, 0.075);
            b.f(0x4b382c).lada(vec3(1.4, 3.6, 0.), 0.14, 3.7, 0.18);
            match id % 6 {
                0 => banner(b, 0xb8353c, 6.6),
                3 => banner(b, 0xe5d6b4, 6.6),
                1 => {
                    b.med(M4::flytt(vec3(-0.1, 4.9, 0.12)), |b| { b.f(TIMBER).hjul(Vec3::ZERO, 0.8, 0.13, 0.08, 14); for s in 0..4 { let a = s as f32 * 0.785; let d = vec3(a.cos(), a.sin(), 0.) * 0.95; b.ror(-d, d, 0.045, 0.045, 5); } b.f(BRASS).ror(Vec3::Z * -0.08, Vec3::Z * 0.12, 0.15, 0.13, 8); }).kropp();
                }
                _ => {}
            }
        }
        6 => {
            b.f(0xd5e4f4).ror(vec3(-1.5, 0., 0.), vec3(-1.5, 9.6, 0.), 0.3, 0.24, 8).kon(vec3(-1.5, 0., 0.), 0.42, 0.32, 0.7, 8).kon(vec3(-1.5, 9., 0.), 0.24, 0.46, 0.6, 8);
            if id % 5 != 0 {
                // A lancet window. Two panes and a pointed head.
                let head = |b: &mut B, w: f32, y: f32, h: f32, z: f32| b.fyr(vec3(-w, y, z), vec3(w, y, z), vec3(w * 0.02, y + h, z), vec3(-w * 0.02, y + h, z));
                b.f(0xe8f1fb).lada(vec3(0., 4.1, 0.), 0.88, 2.5, 0.08);
                head(b, 0.88, 6.6, 1.65, 0.081);
                b.f(0x55789c).mask(GLOD).lada(vec3(0., 4.1, 0.), 0.72, 2.35, 0.095);
                head(b, 0.72, 6.45, 1.4, 0.096);
                b.f(0xf4f8fd).lada(vec3(0., 4.7, 0.), 0.045, 2.95, 0.12);
                for y in [2.6, 3.9, 5.2, 6.45] { b.lada(vec3(0., y, 0.), 0.72, 0.035, 0.115); }
            }
            for k in 0..3 { let u = hash(id, k + 9); b.f(0xe9f3fc).tapp(vec3((u - 0.5) * 2.4, -0.05, 0.), (0.4 + u * 0.3, 0.22), (0.12, 0.05), 0.16 + u * 0.25); }
        }
        7 => {
            for k in 0..3 { let u = hash(id, k); b.f([0x8a7b98, 0x685b7e, 0xa394ac][k as usize]).lada(vec3((u - 0.5) * 1.3, 0.7 + k as f32 * 1.2, 0.), 0.4 + u * 0.4, 0.2 + u * 0.18, 0.08); }
            if id % 4 == 0 {
                // A conductor. The herders' rods stand in the same bronze.
                b.f(0xb98a4e).ror(vec3(0., 2., 0.12), vec3(0., 9.5, 0.12), 0.07, 0.04, 6).hjul(vec3(0., 9.75, 0.12), 0.3, 0.06, 0.04, 12);
                b.f(0xe2c8ff).mask(GLOD).klot(vec3(0., 9.75, 0.12), Vec3::splat(0.13), 1, 0.);
            }
            if id % 3 == 1 { for k in 0..5 { b.f(0xb9a05c).tapp(vec3(k as f32 * 0.5 - 1., 0., 0.05), (0.09, 0.05), (0.01, 0.01), 0.5 + 0.3 * hash(k, id)); } }
        }
        8 => {
            let u = hash(id, 2);
            let p: Vec<_> = (0..7).map(|k| { let h = k as f32 * 1.45; vec3((h * 0.55 + u * 6.).sin() * 0.7, h - 0.2, 0.02) }).collect();
            b.f(if u < 0.5 { 0x4d4468 } else { 0x423d5c });
            cord(b, &p, 0.28, 0.14, 7);
            if id % 2 == 0 {
                let vein: Vec<_> = p.iter().map(|q| *q + vec3(0.03, 0., 0.24)).collect();
                b.f(0x5fe0d0).mask(GLOD);
                cord(b, &vein[..5], 0.035, 0.015, 5);
            }
        }
        _ => {}
    }
}

/// A kiln mouth in the canyon wall, with the glow behind its arch.
fn kiln(b: &mut B) {
    b.f(0x5c2f26).lada(vec3(0., 1.1, 0.), 1.2, 1.1, 0.12);
    b.f(0xff8a34).mask(GLOD).lada(vec3(0., 0.95, 0.), 0.72, 0.75, 0.13);
    for k in 0..9 {
        let a = k as f32 * std::f32::consts::PI / 8.;
        b.f(if k % 2 == 0 { 0xc98a5c } else { 0xa9623f }).lada(vec3(a.cos() * 0.92, 1.45 + a.sin() * 0.8, 0.02), 0.17, 0.17, 0.2);
    }
    b.f(0x3c3336).ror(vec3(0.6, 2.5, 0.1), vec3(0.6, 7.6, 0.1), 0.2, 0.17, 9);
}
fn truss(b: &mut B, half: f32) {
    b.f(TIMBER).lada(vec3(0., 7.7, 0.), half, 0.2, 0.2);
    b.lada(vec3(0., 9.2, 0.), 0.18, 1.5, 0.18);
    for s in [-1., 1.] {
        b.ror(vec3(s * half, 7.7, 0.), vec3(0., 11., 0.), 0.2, 0.2, 4);
        b.ror(vec3(s * half * 0.5, 7.7, 0.), vec3(0., 9.6, 0.), 0.12, 0.12, 4);
        // The red shingles that stayed on along the eaves.
        for k in 0..4 {
            let (x, y) = (half * (1. - k as f32 * 0.09), 7.95 + k as f32 * 0.33);
            b.f(if k % 2 == 0 { 0xb5493a } else { 0x9c3d34 }).lada(vec3(s * x, y, 0.), half * 0.06, 0.07, T * 2.);
        }
        b.f(TIMBER);
    }
}
fn chain(b: &mut B, from: Vec3, to: Vec3) { b.f(0x8a6b45).ror(from, to, 0.022, 0.022, 4); }
fn bowl(b: &mut B, up: f32) {
    for k in 0..3 { let a = k as f32 * 2.094; chain(b, vec3(a.cos() * 0.42, 0., a.sin() * 0.42), Vec3::Y * up); }
    b.f(BRASS).kon(vec3(0., -0.24, 0.), 0.16, 0.46, 0.24, 12).kon(vec3(0., -0.34, 0.), 0.05, 0.12, 0.1, 8);
    b.f(0xffb347).mask(GLOD).klot(vec3(0., 0.1, 0.), vec3(0.2, 0.26, 0.2), 1, 0.15);
    b.f(0xfff0b0).mask(GLOD).klot(vec3(0., 0.3, 0.), vec3(0.09, 0.2, 0.09), 0, 0.1);
}
/// A beam with cages. The birds inside are asleep.
fn perch(b: &mut B, half: f32, n: usize) {
    b.f(0x3b2a35).lada(vec3(0., 7.0, 0.), half + 0.4, 0.21, 0.19);
    for s in [-1., 1.] { b.ror(vec3(s * half, 5.2, 0.), vec3(s * (half - 1.8), 6.9, 0.), 0.13, 0.13, 4); }
    for (k, x) in [-0.82, -0.12, 0.18, 0.86].into_iter().enumerate() {
        let u = hash(n as i32 * 7, k as i32);
        let (r, h) = (0.55 + u * 0.35, 1.2 + u * 0.5);
        b.vid(vec3(x * half, 4.5 + u * 0.3, (u - 0.5) * 0.8), |b| {
            b.f(BRASS).kon(Vec3::ZERO, r, r, 0.09, 12);
            for j in 0..12 {
                let a = j as f32 * 0.5236;
                let d = vec3(a.cos(), 0., a.sin()) * r * 0.95;
                b.ror(d, d + Vec3::Y * h, 0.02, 0.02, 4).ror(d + Vec3::Y * h, vec3(0., h + r * 0.55, 0.), 0.02, 0.02, 4);
            }
            chain(b, Vec3::Y * (h + r * 0.5), vec3(0., 2.4, 0.));
            b.f(TIMBER).ror(vec3(-r * 0.9, h * 0.3, 0.), vec3(r * 0.9, h * 0.3, 0.), 0.025, 0.025, 5);
            let bird = [0xe9713c, 0xe8e2ee, 0xeebf4b, 0x7fa6d8][(n + k) % 4];
            let y = h * 0.3 + 0.2;
            b.f(bird).klot(vec3(0., y, 0.), vec3(0.17, 0.2, 0.24), 1, 0.05).klot(vec3(0., y + 0.21, 0.16), Vec3::splat(0.1), 1, 0.);
            b.ror(vec3(0., y, -0.18), vec3(0., y - 0.24, -0.46), 0.08, 0.02, 5);
            b.f(0xf2c14e).ror(vec3(0., y + 0.2, 0.24), vec3(0., y + 0.17, 0.34), 0.03, 0.004, 4);
        });
    }
}
/// Branches that meet over the path, with moss hanging from them.
fn boughs(b: &mut B, half: f32, n: i32) {
    for s in [-1f32, 1.] {
        let u = hash(n, s as i32);
        let reach = half * (0.85 + u * 0.3);
        let p: Vec<_> = (0..6).map(|k| { let t = k as f32 / 5.; vec3(s * (half + 0.5 - reach * t), 5.4 + (t * 2.6).sin() * 1.7 + u, (t * 3.).sin() * (u - 0.5) * 4.) }).collect();
        b.f(0x2f2a28);
        cord(b, &p, 0.42, 0.09, 7);
        for k in 0..16 {
            let t = (k as f32 + 0.5) / 16. * 5.;
            let q = p[t as usize].lerp(p[t as usize + 1], t.fract());
            let (long, w) = (0.7 + hash(k, n) * 1.4, 0.16 + 0.1 * hash(n, k));
            b.f([0x8c9a3c, 0x6f8036, 0xa3a84a][(k % 3) as usize]).duk(q + vec3(-w, 0.05, 0.), q + vec3(w, 0.05, 0.), q + vec3(w * 0.3, -long, 0.12), q + vec3(-w * 0.2, -long * 0.9, 0.1));
        }
        for k in 1..6 { b.f(0x35402f).klot(p[k] + Vec3::Y * 0.7, vec3(1.7, 0.6, 1.5), 1, 0.35); }
    }
}
/// A ship's rib over the harbour, with the chains that hold up the sky.
fn rib(b: &mut B, half: f32, n: usize) {
    let p: Vec<_> = (0..11).map(|k| { let a = k as f32 * std::f32::consts::PI / 10.; vec3(-a.cos() * (half + 0.2), 4.6 + a.sin() * 6., 0.) }).collect();
    b.f(if n % 2 == 0 { 0x6a4c36 } else { 0x5b4232 });
    cord(b, &p, 0.3, 0.3, 6);
    b.lada(vec3(0., 10.55, 0.), 0.22, 0.2, T * 2.);
    for s in [-1., 1.] {
        for k in 0..19 {
            // Links, turned every other one.
            let t = k as f32 / 19.;
            let q = vec3(s * half * (0.15 + 0.6 * t), 10. - 4.6 * t - (t * std::f32::consts::PI).sin() * 0.7, 0.);
            b.f(0x4c4a50).med(M4::flytt(q).mul(&M4::rz(s * 1.05)), |b| { b.lada(Vec3::ZERO, if k % 2 == 0 { 0.2 } else { 0.07 }, 0.36, if k % 2 == 0 { 0.07 } else { 0.2 }); });
        }
    }
}
fn vault(b: &mut B, half: f32) {
    for s in [-1., 1.] {
        let p: Vec<_> = (0..6).map(|k| { let t = k as f32 / 5.; vec3(s * half * (1. - t), 8.6 + 5.2 * (1. - (1. - t) * (1. - t)).sqrt(), 0.) }).collect();
        b.f(0xdbe8f6);
        cord(b, &p, 0.24, 0.17, 6);
        for (k, q) in p.iter().enumerate().skip(1) { b.f(0xb9dcf7).ror(*q, *q - Vec3::Y * (0.5 + 0.7 * hash(k as i32, (half * 3.) as i32)), 0.1, 0.004, 5); }
    }
    b.f(0xc3d6ea).lada(vec3(0., 13.85, 0.), 0.16, 0.16, T * 1.5);
}
/// Roots of the pillars above, grown through the roof of the deep.
fn roots(b: &mut B, half: f32, n: i32) {
    for s in [-1f32, 1.] {
        let p: Vec<_> = (0..8).map(|k| { let t = k as f32 / 7.; vec3(s * half * (1.05 - t), 7. + (t * 1.7).sin() * 6.5, (t * 6. + n as f32).sin() * 1.1) }).collect();
        b.f(0x453f60);
        cord(b, &p, 0.62, 0.3, 8);
        b.f(0x5fe0d0).mask(GLOD);
        let vein: Vec<_> = p.iter().map(|q| *q - vec3(0., 0.46, 0.)).collect();
        cord(b, &vein[1..7], 0.05, 0.03, 5);
        for k in 2..7 {
            let l = 0.9 + 1.8 * hash(k, n);
            b.f(0x3b3654).ror(p[k as usize], p[k as usize] - vec3(0.2 * s, l, 0.), 0.13, 0.015, 5);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Whatever dresses a hall leaves the room that people fight in free.
    #[test]
    fn dressing_never_stands_in_the_way() {
        for mall in 0..9 {
            let i = Instans::ny(mall);
            let mut b = B::ny();
            dress(&mut b, &i);
            assert!(b.nat.p.len() < 400_000, "{mall}: {} corners", b.nat.p.len());
            for p in &b.nat.p {
                assert!(p.is_finite());
                if p.y < FLOOR + 0.35 || p.y > FLOOR + 3.2 { continue; }
                let wall = |x: f32, z: f32| { let (k, j) = i.vid(x, z); i.ruta(k, j) == b'#' };
                let near = [-0.52, 0., 0.52].iter().any(|x| [-0.52, 0., 0.52].iter().any(|z| wall(p.x + x, p.z + z)));
                assert!(near, "hall {mall}: {p} stands in the room");
            }
            println!("hall {mall}: {} triangles", b.nat.p.len() / 3);
        }
    }
}
