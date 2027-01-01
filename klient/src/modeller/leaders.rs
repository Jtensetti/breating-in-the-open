//! The nine who wait at the end of a hall, each known by outline alone.
//! Joints 1 to 6 are legs, arms, head and cloak in figur.gdshader, 7 to 10 four legs.
use super::{B, GLOD, M4, Nat, UTAN, Vec3, vec3};
use crate::kit::BRONS;
use std::f32::consts::{PI, TAU};

/// The four dungeon leaders, in the order of `karna::instans::LEADERS`.
pub fn hall(k: u32) -> Nat {
    let mut b = B::ny();
    match k { 0 => marn(&mut b), 1 => lintel(&mut b), 2 => velket(&mut b), _ => moth_eater(&mut b) }
    b.nat
}
/// The five raid leaders, in the order of their kinds.
pub fn raid(b: &mut B, k: u32) {
    match k { 0 => orrek(b), 1 => sparkmother(b), 2 => hollow_king(b), 3 => emberborn(b), _ => first_breath(b) }
}

fn cord(b: &mut B, p: &[Vec3], r0: f32, r1: f32, n: usize) {
    let last = (p.len() - 1) as f32;
    for (k, q) in p.windows(2).enumerate() {
        let r = |k: usize| r0 + (r1 - r0) * k as f32 / last;
        b.ror(q[0], q[1], r(k), r(k + 1), n);
    }
}
/// The same shape on both sides. The joint numbers run left, right.
fn pair(b: &mut B, joint: i32, root: Vec3, bend: f32, f: impl Fn(&mut B, f32)) {
    for (i, s) in [(joint, -1f32), (joint + 1, 1.)] { b.ben(i, vec3(root.x * s, root.y, root.z), bend); f(b, s); }
    b.kropp();
}
fn eyes(b: &mut B, at: Vec3, r: f32, colour: u32) {
    for s in [-1., 1.] { b.f(colour).mask(GLOD).klot(vec3(at.x * s, at.y, at.z), vec3(r, r * 0.6, r * 0.6), 1, 0.); }
}
/// A glowing crack that wanders over a rounded body.
fn crack(b: &mut B, mid: Vec3, r: Vec3, from: (f32, f32), to: (f32, f32), wide: f32) {
    let n = 7;
    let p: Vec<_> = (0..=n).map(|k| {
        let t = k as f32 / n as f32;
        let jag = if k % 2 == 0 { 0.07 } else { -0.07 };
        let (a, h) = (from.0 + (to.0 - from.0) * t + jag, from.1 + (to.1 - from.1) * t - jag);
        mid + r * 1.0 * vec3(a.sin() * h.cos(), h.sin(), a.cos() * h.cos())
    }).collect();
    b.f(0xff6a1c).mask(GLOD);
    cord(b, &p, wide, wide * 0.3, 4);
}
/// Cloth or hide that hangs in folds around part of a circle.
#[allow(clippy::too_many_arguments)]
fn drape(b: &mut B, a0: f32, a1: f32, top: (f32, f32), low: (f32, f32), z: f32, n: usize, colours: [u32; 2]) {
    let q = |k: usize, (y, r): (f32, f32), fold: f32| {
        let a = a0 + (a1 - a0) * k as f32 / n as f32;
        let r = r * if k % 2 == 0 { 1. + fold } else { 1. - fold };
        vec3(a.sin() * r, y, a.cos() * r + z)
    };
    for k in 0..n { b.f(colours[k % 2]).duk(q(k, top, 0.02), q(k + 1, top, 0.02), q(k + 1, low, 0.07), q(k, low, 0.07)); }
}

/// Keeper of the Pour. He wears the last bell he cast, and carries the ladle.
fn marn(b: &mut B) {
    let (bronze, dark, leather) = (0xb98345, 0x7c5230, 0x5c3a2a);
    pair(b, 1, vec3(0.38, 0.95, 0.), 0.5, |b, s| {
        b.f(0x4a3a38).ror(vec3(0.38 * s, 1., 0.), vec3(0.42 * s, 0.2, 0.02), 0.27, 0.2, 8);
        b.f(leather).tapp(vec3(0.42 * s, 0., 0.1), (0.24, 0.34), (0.18, 0.2), 0.3);
        b.f(bronze).mask(BRONS).ror(vec3(0.41 * s, 0.62, 0.06), vec3(0.42 * s, 0.28, 0.1), 0.25, 0.21, 8);
    });
    // The bell: mouth at the knees, crown at the shoulders.
    let profile = [(0.72, 1.12), (0.84, 1.1), (1.02, 0.96), (1.35, 0.82), (1.8, 0.74), (2.15, 0.68), (2.36, 0.5), (2.46, 0.24)];
    for (k, p) in profile.windows(2).enumerate() {
        b.f([bronze, 0xd6a45c, bronze, 0xa87238, bronze, dark, bronze][k]).mask(BRONS);
        b.ror(Vec3::Y * p[0].0, Vec3::Y * p[1].0, p[0].1, p[1].1, 16);
    }
    for k in 0..8 {
        let a = k as f32 * TAU / 8.;
        b.f(0x4f8a7c).mask(BRONS).klot(vec3(a.sin() * 0.8, 1.58, a.cos() * 0.8), vec3(0.11, 0.17, 0.11), 0, 0.);
    }
    crack(b, vec3(0., 1.5, 0.), vec3(0.83, 1., 0.83), (0.25, -0.5), (0.5, 0.5), 0.035);
    pair(b, 3, vec3(0.74, 2.15, 0.), 1.5, |b, s| {
        b.f(bronze).mask(BRONS).klot(vec3(0.8 * s, 2.22, 0.), vec3(0.34, 0.26, 0.36), 1, 0.);
        b.f(0xb5765a).ror(vec3(0.84 * s, 2.15, 0.), vec3(1.02 * s, 1.5, 0.04), 0.2, 0.17, 8);
        b.f(leather).ror(vec3(1.02 * s, 1.52, 0.04), vec3(1.04 * s, 0.98, 0.24), 0.21, 0.17, 8);
        b.klot(vec3(1.04 * s, 0.86, 0.28), vec3(0.19, 0.18, 0.2), 1, 0.05);
        if s > 0. {
            // A long ladle, still full.
            b.f(0x4b4044).ror(vec3(1.05, 0.9, -0.7), vec3(1.05, 0.8, 1.35), 0.05, 0.05, 6);
            b.f(0x574a4c).kon(vec3(1.05, 0.52, 1.66), 0.2, 0.34, 0.36, 12);
            b.f(0xffa238).mask(GLOD).kon(vec3(1.05, 0.84, 1.66), 0.3, 0.3, 0.05, 12);
        }
    });
    // A small bell for a helmet, with a beard below the rim.
    b.ben(5, vec3(0., 2.45, 0.05), UTAN);
    b.f(0xb5765a).klot(vec3(0., 2.66, 0.12), vec3(0.23, 0.26, 0.24), 1, 0.);
    b.f(0xe8dccb).ror(vec3(0., 2.62, 0.24), vec3(0., 2.08, 0.5), 0.2, 0.03, 7);
    for p in [(2.72, 0.42, 2.8, 0.38), (2.8, 0.38, 3.0, 0.27), (3., 0.27, 3.16, 0.1)] { b.f(bronze).mask(BRONS).ror(Vec3::Y * p.0, Vec3::Y * p.2, p.1, p.3, 14); }
    b.f(dark).mask(BRONS).hjul(vec3(0., 3.26, 0.), 0.13, 0.05, 0.05, 8);
    eyes(b, vec3(0.09, 2.68, 0.33), 0.035, 0xffc060);
    b.ben(6, vec3(0., 2.2, -0.4), UTAN);
    drape(b, PI - 0.75, PI + 0.75, (2.25, 0.72), (0.5, 1.35), 0., 6, [0xa3323a, 0x8a2833]);
}

/// A doorway that looks back. Two posts, a beam, and one lit eye in the keystone.
fn lintel(b: &mut B) {
    b.kropp();
    for s in [-1f32, 1.] {
        b.f(0x8d8592).tapp(vec3(0.92 * s, 0., 0.), (0.4, 0.42), (0.34, 0.36), 0.3);
        for k in 0..4 {
            let u = (k as f32 * 2.4 + s).sin() * 0.03;
            b.f([0x9a919c, 0x857b8b, 0xa59ca4, 0x8a8090][k]).lada(vec3(0.92 * s + u, 0.5 + k as f32 * 0.42, 0.), 0.31, 0.2, 0.33);
        }
        // The roots it walks on once an age.
        for k in -1..=1 { b.f(0x6d5240).ror(vec3(0.92 * s, 0.35, 0.), vec3((0.92 + 0.5 * (k as f32).cos()) * s, 0., k as f32 * 0.6), 0.14, 0.03, 5); }
    }
    // The beam swings towards whoever moves.
    b.ben(5, vec3(0., 2., 0.), UTAN);
    b.f(0xa79da8).lada(vec3(0., 2.3, 0.), 1.5, 0.2, 0.4);
    b.f(0x857b8b).lada(vec3(0., 2.56, 0.), 1.62, 0.07, 0.46);
    for s in [-1f32, 1.] {
        b.f(0xb5493a);
        b.fyr(vec3(0., 3.15, 0.5), vec3(0., 3.15, -0.5), vec3(1.75 * s, 2.58, -0.5), vec3(1.75 * s, 2.58, 0.5));
        b.fyr(vec3(1.75 * s, 2.58, 0.5), vec3(1.75 * s, 2.58, -0.5), vec3(0., 3.15, -0.5), vec3(0., 3.15, 0.5));
        b.f(0x4f6f90).duk(vec3(0., 3.1, 0.42 * s), vec3(0., 2.62, 0.42 * s), vec3(1.55, 2.62, 0.42 * s), vec3(0., 3.1, 0.42 * s));
        b.duk(vec3(0., 3.1, 0.42 * s), vec3(0., 2.62, 0.42 * s), vec3(-1.55, 2.62, 0.42 * s), vec3(0., 3.1, 0.42 * s));
    }
    b.f(0x6f6577).tapp(vec3(0., 1.72, 0.), (0.26, 0.4), (0.46, 0.48), 0.95);
    b.med(M4::flytt(vec3(0., 2.24, 0.5)), |b| { b.f(0xd0a050).mask(BRONS).hjul(Vec3::ZERO, 0.34, 0.08, 0.07, 14); });
    b.f(0x2a2030).klot(vec3(0., 2.24, 0.46), vec3(0.27, 0.27, 0.08), 1, 0.);
    b.f(0xff8a34).mask(GLOD).klot(vec3(0., 2.24, 0.52), vec3(0.15, 0.2, 0.06), 1, 0.);
    for k in 0..5 { b.f([0xd86a7c, 0x6f9448, 0xe9b04c][k % 3]).klot(vec3(k as f32 * 0.5 - 1., 2.68, 0.46), vec3(0.17, 0.13, 0.12), 0, 0.2); }
}

/// The Listener: blindfold, a purple cloak to the ground and two great brass horns to hear with.
fn velket(b: &mut B) {
    b.ben(6, vec3(0., 1.5, 0.), UTAN);
    drape(b, 0.5, TAU - 0.5, (1.52, 0.27), (0.03, 0.66), 0., 14, [0x54356e, 0x452a5c]);
    drape(b, 0.5, TAU - 0.5, (0.12, 0.655), (0.03, 0.67), 0., 14, [0xc7994e, 0xb0853f]);
    b.kropp();
    b.f(0x6d5240).ror(vec3(0., 0.15, 0.), vec3(0., 1.45, 0.), 0.3, 0.22, 9);
    b.f(0x3b2c38).ror(vec3(0., 0.02, 0.02), vec3(0., 0.75, 0.), 0.36, 0.25, 9);
    b.f(0xc7994e).mask(BRONS).klot(vec3(0., 1.18, 0.24), vec3(0.11, 0.11, 0.04), 1, 0.);
    pair(b, 3, vec3(0.28, 1.44, 0.), 1.05, |b, s| {
        b.f(0x5f3d7a).ror(vec3(0.24 * s, 1.47, 0.), vec3(0.42 * s, 1.02, 0.08), 0.14, 0.12, 7);
        b.f(0x2f2634).ror(vec3(0.42 * s, 1.04, 0.08), vec3(0.4 * s, 0.72, 0.24), 0.08, 0.06, 6);
        b.f(0xb98a68).klot(vec3(0.4 * s, 0.68, 0.27), vec3(0.06, 0.08, 0.06), 1, 0.);
        if s > 0. {
            // The staff carries the net he throws after a sound.
            b.f(0x4d3527).ror(vec3(0.4, 0.02, 0.3), vec3(0.4, 2.35, 0.3), 0.03, 0.025, 6);
            b.f(0xc7994e).mask(BRONS);
            b.vid(vec3(0.4, 2.55, 0.3), |b| { b.hjul(Vec3::ZERO, 0.24, 0.03, 0.02, 12); });
            b.f(0xcbb88f);
            for k in 0..5 { let x = k as f32 * 0.09 - 0.18; b.ror(vec3(0.4 + x, 2.55, 0.3), vec3(0.4 + x * 0.3, 1.95, 0.34), 0.008, 0.008, 3); }
        }
    });
    b.ben(5, vec3(0., 1.52, 0.), UTAN);
    b.f(0xb98a68).klot(vec3(0., 1.7, 0.03), vec3(0.14, 0.18, 0.16), 1, 0.);
    b.f(0x3a2a2c).klot(vec3(0., 1.77, -0.03), vec3(0.16, 0.15, 0.16), 1, 0.08).ror(vec3(0., 1.6, 0.13), vec3(0., 1.4, 0.17), 0.09, 0.02, 6);
    b.f(0xe8dfd0).ror(vec3(0., 1.68, 0.03), vec3(0., 1.76, 0.03), 0.168, 0.168, 10);
    for s in [-1f32, 1.] {
        let p: Vec<_> = (0..6).map(|k| { let t = k as f32 / 5.; vec3((0.15 + 0.5 * t) * s, 1.7 + 0.42 * t * t, 0.02 + 0.2 * t) }).collect();
        b.f(0xd0a050).mask(BRONS);
        for (k, q) in p.windows(2).enumerate() { let r = |k: f32| 0.03 + 0.24 * (k / 5.).powi(2); b.ror(q[0], q[1], r(k as f32), r(k as f32 + 1.), 10); }
        let d = (p[5] - p[4]).normalize();
        b.f(0x2a1c24).ror(p[5], p[5] + d * 0.01, 0.235, 0.235, 10);
    }
}

/// A shaggy bulk with curled tusks and moths in its wool.
fn moth_eater(b: &mut B) {
    for (i, x, z) in [(7, -0.42, 0.5), (8, 0.42, 0.5), (9, -0.4, -0.55), (10, 0.4, -0.55)] {
        b.ben(i, vec3(x, 0.85, z), 0.4);
        b.f(0x3c332f).ror(vec3(x, 0.95, z), vec3(x * 1.05, 0.02, z), 0.29, 0.22, 8);
        b.f(0x6d6358).kon(vec3(x * 1.05, 0., z + 0.03), 0.25, 0.22, 0.12, 8);
    }
    b.kropp();
    b.f(0x4a3f38).klot(vec3(0., 1.35, -0.1), vec3(0.78, 0.72, 1.12), 2, 0.05).klot(vec3(0., 1.86, 0.3), vec3(0.55, 0.45, 0.6), 1, 0.07);
    // Wool in long locks, in rows that overlap like thatch.
    for row in 0..4 {
        for k in 0..22 {
            let a = (k as f32 + 0.5 * (row % 2) as f32) * TAU / 22.;
            let (y, r) = (1.72 - row as f32 * 0.25, [0.72, 0.95, 1.02, 0.98][row]);
            let (x, z) = (a.sin() * 0.8 * r, a.cos() * 1.14 * r - 0.1);
            let d = vec3(-a.cos() * 0.8, 0., a.sin() * 1.14) * 0.2;
            let long = 0.55 + 0.16 * (k as f32 * 2.7 + row as f32).sin();
            b.f([0x86745f, 0x6c5b4c, 0x9a866c][(k + row) % 3]);
            b.duk(vec3(x, y, z) - d, vec3(x, y, z) + d, vec3(x * 1.1, y - long, z * 1.06) + d * 0.3, vec3(x * 1.1, y - long, z * 1.06) - d * 0.3);
        }
    }
    b.f(0x6f7a3c);
    for (x, z) in [(-0.3f32, -0.5f32), (0.25, 0.1), (0.1, -0.9)] { b.klot(vec3(x, 1.98 - z.abs() * 0.15, z), vec3(0.34, 0.1, 0.34), 0, 0.3); }
    b.ben(5, vec3(0., 1.5, 0.75), UTAN);
    b.f(0x7a6855).klot(vec3(0., 1.62, 1.05), vec3(0.43, 0.5, 0.42), 1, 0.05).klot(vec3(0., 2., 0.95), vec3(0.32, 0.26, 0.3), 1, 0.1);
    cord(b, &[vec3(0., 1.5, 1.38), vec3(0., 1.05, 1.58), vec3(0., 0.6, 1.58), vec3(0., 0.32, 1.72), vec3(0., 0.36, 1.92)], 0.2, 0.07, 8);
    for s in [-1f32, 1.] {
        b.f(0xe0d2b4);
        let p: Vec<_> = (0..9).map(|k| { let a = k as f32 * 0.5f32; let r = 0.72 - k as f32 * 0.045; vec3((0.28 + k as f32 * 0.075) * s, 1.2 - (a.sin()) * r, 1.3 + (1. - a.cos()) * r * 0.95) }).collect();
        cord(b, &p, 0.1, 0.02, 7);
        b.f(0x493d36).duk(vec3(0.34 * s, 1.9, 0.95), vec3(0.38 * s, 1.75, 0.75), vec3(0.8 * s, 1.3, 0.6), vec3(0.72 * s, 1.45, 0.95));
    }
    eyes(b, vec3(0.24, 1.72, 1.4), 0.045, 0xffd070);
    b.f(0xffe08a).mask(GLOD);
    for k in 0..7 {
        // Moths that settled on the brow.
        let a = k as f32 * 2.4;
        let q = vec3(a.sin() * 0.3, 2.22 + 0.05 * (a * 2.).cos(), 0.95 + a.cos() * 0.25);
        b.duk(q, q + vec3(0.09, 0.07, 0.02), q + vec3(0.07, -0.01, 0.06), q).duk(q, q + vec3(-0.09, 0.07, 0.02), q + vec3(-0.07, -0.01, 0.06), q);
    }
}

/// The Ever-Burning: a mountain that sits up. Basalt, live cracks and the smelters' bronze yoke.
fn orrek(b: &mut B) {
    let (basalt, face, edge) = (0x4a4650, 0x605b64, 0x77707a);
    let bronze = 0xb07a3c;
    pair(b, 1, vec3(1.05, 1.9, -0.1), 1., |b, s| {
        b.f(basalt).ror(vec3(1.05 * s, 2.3, -0.1), vec3(1.35 * s, 1.05, 0.35), 0.95, 0.7, 7);
        b.f(face).ror(vec3(1.35 * s, 1.2, 0.3), vec3(1.3 * s, 0.2, 0.1), 0.72, 0.62, 7);
        b.f(edge).tapp(vec3(1.3 * s, 0., 0.4), (0.7, 0.95), (0.5, 0.5), 0.5);
        crack(b, vec3(1.3 * s, 1., 0.25), vec3(0.72, 0.9, 0.72), (-0.3, 0.6), (0.4, -0.5), 0.07);
    });
    let (belly, chest, back) = (vec3(0., 2.9, 0.1), vec3(0., 4.25, 0.1), vec3(0., 5.35, -0.85));
    b.f(basalt).klot(belly, vec3(1.8, 1.45, 1.4), 2, 0.05);
    b.f(face).klot(chest, vec3(2.35, 1.6, 1.65), 2, 0.06);
    b.f(basalt).klot(back, vec3(2., 1.25, 1.35), 2, 0.07);
    // Columns of basalt off the back, each with fire at its foot.
    for k in 0..13 {
        let a = k as f32 * 2.399;
        let r = 0.35 + 0.12 * k as f32;
        let foot = back + vec3(a.sin() * r, 0.6 - 0.16 * (r - 0.3), a.cos() * r * 0.55 - 0.35);
        let up = vec3(a.sin() * 0.35, 1.1 + 0.55 * (k as f32 * 1.7).sin(), -0.45);
        b.f([basalt, face, 0x342e35][k % 3]).ror(foot, foot + up, 0.36, 0.28, 6);
        if k % 3 == 0 { b.f(0xff7a24).mask(GLOD).ror(foot + up, foot + up * 1.03, 0.19, 0.17, 6); }
    }
    for (from, to, w) in [((-0.9, 0.5), (-0.2, -0.6), 0.17), ((0.15, 0.2), (1., -0.3), 0.15), ((1.3, 0.7), (1.9, -0.4), 0.15), ((-1.4, 0.4), (-2., -0.5), 0.15), ((-0.1, -0.1), (0.3, -0.8), 0.12), ((1.7, 0.1), (2.6, -0.5), 0.14), ((-2.2, 0.6), (-2.9, -0.3), 0.14)] { crack(b, chest, vec3(2.38, 1.64, 1.7), from, to, w); }
    crack(b, belly, vec3(1.84, 1.48, 1.45), (-0.6, 0.1), (0.7, -0.5), 0.08);
    crack(b, back, vec3(2.05, 1.3, 1.4), (2.3, 0.6), (3.8, -0.2), 0.1);
    // The yoke. Two arms over the shoulders meet in a boss on the breast.
    for s in [-1f32, 1.] {
        let strap = [vec3(0., 3.75, 1.95), vec3(0.75 * s, 4.45, 1.9), vec3(1.45 * s, 5.35, 1.25), vec3(1.75 * s, 6.05, 0.1), vec3(1.6 * s, 6.2, -1.1), vec3(1.2 * s, 5.5, -2.1)];
        for p in strap.windows(2) {
            b.f(bronze).mask(BRONS).ror(p[0], p[1], 0.25, 0.25, 6);
        }
        b.med(M4::flytt(vec3(1.5 * s, 5.35, 1.35)).mul(&M4::rx(-0.7)), |b| {
            b.f(0xd09a52).mask(BRONS).hjul(Vec3::ZERO, 0.58, 0.2, 0.2, 12);
            b.f(0x2b2528).klot(Vec3::ZERO, vec3(0.38, 0.38, 0.12), 1, 0.);
        });
        // A torn end of the chains that used to hold it.
        for k in 0..6 { b.f(0x6b5a4c).med(M4::flytt(vec3((1.55 + 0.04 * k as f32) * s, 4.72 - 0.3 * k as f32, 1.75 + 0.03 * k as f32)), |b| { b.lada(Vec3::ZERO, if k % 2 == 0 { 0.13 } else { 0.05 }, 0.2, if k % 2 == 0 { 0.05 } else { 0.13 }); }); }
    }
    b.med(M4::flytt(vec3(0., 3.75, 1.9)), |b| { b.f(0xd09a52).mask(BRONS).hjul(Vec3::ZERO, 0.66, 0.22, 0.24, 12); b.f(0xff7a24).mask(GLOD).klot(Vec3::ZERO, vec3(0.4, 0.4, 0.14), 1, 0.); });
    pair(b, 3, vec3(2.2, 4.9, 0.), 2.9, |b, s| {
        b.f(face).klot(vec3(2.3 * s, 5., 0.), vec3(1.05, 1., 1.05), 1, 0.1);
        b.f(basalt).ror(vec3(2.45 * s, 4.8, 0.), vec3(2.95 * s, 2.9, 0.2), 0.78, 0.6, 7);
        b.f(face).ror(vec3(2.95 * s, 3.1, 0.2), vec3(2.85 * s, 1.15, 0.95), 0.62, 0.82, 7);
        b.f(edge).klot(vec3(2.82 * s, 0.85, 1.1), vec3(0.88, 0.72, 0.88), 1, 0.12);
        for k in 0..4 { b.f(basalt).klot(vec3((2.35 + 0.32 * k as f32) * s, 0.55, 1.75), vec3(0.19, 0.3, 0.28), 1, 0.05); }
        crack(b, vec3(2.9 * s, 2.1, 0.6), vec3(0.76, 1.1, 0.76), (-0.4, 0.8), (0.5, -0.7), 0.14);
        crack(b, vec3(2.3 * s, 5., 0.), vec3(1.1, 1.05, 1.1), (0.3 * s, 0.9), (0.9 * s, -0.2), 0.15);
        crack(b, vec3(2.65 * s, 3.9, 0.1), vec3(0.8, 1.1, 0.8), (1.6 * s, 0.7), (2.5 * s, -0.6), 0.12);
    });
    // The head hangs low and forward, heavy brow, underjaw and blunt teeth.
    b.ben(5, vec3(0., 5.1, 1.1), UTAN);
    b.f(basalt).klot(vec3(0., 5.6, 1.5), vec3(0.85, 0.85, 0.85), 2, 0.05);
    b.f(face).lada(vec3(0., 5.85, 2.12), 0.72, 0.15, 0.25).klot(vec3(0., 5.45, 2.3), vec3(0.24, 0.24, 0.2), 1, 0.05);
    b.f(0x1f191b).lada(vec3(0., 5.06, 2.1), 0.46, 0.15, 0.2);
    b.f(edge).tapp(vec3(0., 4.55, 1.85), (0.5, 0.45), (0.68, 0.55), 0.42);
    for k in 0..6 { b.f(0xe0cdb0).tapp(vec3(k as f32 * 0.17 - 0.425, 4.95, 2.34), (0.07, 0.05), (0.05, 0.04), 0.16); }
    eyes(b, vec3(0.34, 5.64, 2.24), 0.13, 0xffa030);
    crack(b, vec3(0., 5.6, 1.5), vec3(0.88, 0.88, 0.88), (0.5, 1.1), (1.3, 0.1), 0.05);
}

/// A storm bird as tall as a mast. Her folded wings hang like sails.
fn sparkmother(b: &mut B) {
    let (deep, mid, pale, cream) = (0x3d3960, 0x5c5788, 0x8d88b4, 0xe2d6c4);
    let spark = 0xdcb0ff;
    pair(b, 1, vec3(0.75, 2.5, -0.1), 1.4, |b, s| {
        b.f(mid).ror(vec3(0.7 * s, 2.9, -0.1), vec3(0.8 * s, 1.5, -0.35), 0.62, 0.24, 8);
        b.f(0xb98a4e).ror(vec3(0.8 * s, 1.55, -0.35), vec3(0.85 * s, 0.25, 0.15), 0.17, 0.13, 7);
        for a in [-0.5f32, 0., 0.5, PI] { b.ror(vec3(0.85 * s, 0.22, 0.15), vec3(0.85 * s + a.sin() * 0.8, 0.05, 0.15 + a.cos() * 0.9), 0.12, 0.03, 5); }
    });
    b.f(deep).klot(vec3(0., 3.7, -0.3), vec3(1.15, 1.2, 1.7), 2, 0.03);
    b.f(cream).klot(vec3(0., 3.85, 0.55), vec3(0.92, 1.15, 1.05), 2, 0.04);
    for row in 0..5 { for k in 0..7 {
        // Breast feathers, pale and pointed.
        let a = (k as f32 - 3. + 0.5 * (row % 2) as f32) * 0.3;
        let q = vec3(a.sin() * 0.98, 4.75 - row as f32 * 0.38, 0.5 + a.cos() * (1.02 + 0.08 * row as f32));
        b.f([cream, 0xcfc0b4, 0xb9aabc][(k + row) % 3]).duk(q + vec3(-0.17, 0., 0.), q + vec3(0.17, 0., 0.), q + vec3(0.03, -0.52, 0.06), q + vec3(-0.03, -0.52, 0.06));
    } }
    b.ben(6, vec3(0., 3.6, -1.6), UTAN);
    for k in -4..=4 {
        let x = k as f32;
        b.f([deep, mid, pale][(k + 6) as usize % 3]).duk(vec3(x * 0.1 - 0.12, 3.8, -1.5), vec3(x * 0.1 + 0.12, 3.8, -1.5), vec3(x * 0.42 + 0.2, 1.3 + x.abs() * 0.22, -4.3), vec3(x * 0.42 - 0.2, 1.3 + x.abs() * 0.22, -4.3));
    }
    // Wings held open: shoulder, a high wrist and long primaries fanned out from it.
    pair(b, 3, vec3(0.95, 4.6, -0.1), UTAN, |b, s| {
        let (root, elbow, wrist) = (vec3(0.8 * s, 4.7, 0.), vec3(2.3 * s, 5., -0.6), vec3(3.9 * s, 6.5, -0.1));
        b.f(deep).ror(root, elbow, 0.5, 0.3, 7).ror(elbow, wrist, 0.32, 0.18, 7);
        for k in 0..16 {
            let t = k as f32 / 15.;
            let top = if t < 0.4 { root.lerp(elbow, t / 0.4) } else { elbow.lerp(wrist, ((t - 0.4) / 0.45).min(1.)) };
            // The fan turns from straight down by the body to straight out at the tip.
            let a = (t * 1.5 - 0.12).max(0.) * 1.15;
            let long = 2.3 + 1.5 * t;
            let d = vec3(a.sin() * s, -a.cos(), -0.28);
            let tip = top + d * long;
            let w = vec3(a.cos() * s, a.sin(), 0.) * 0.25;
            b.f([deep, mid][k % 2]).duk(top - w, top + w, tip + w * 0.3, tip - w * 0.3);
            for (reach, lift, colour) in [(0.62, 0.05, mid), (0.36, 0.1, pale), (0.2, 0.15, cream)] {
                let q = top + d * long * reach;
                let z = Vec3::Z * lift;
                b.f(colour).duk(top - w + z, top + w + z, q + w * 0.45 + z, q - w * 0.45 + z);
                b.duk(top - w - z, top + w - z, q + w * 0.45 - z, q - w * 0.45 - z);
            }
            if k > 8 && k % 2 == 1 { b.f(spark).mask(GLOD).klot(tip, Vec3::splat(0.11), 0, 0.); }
        }
    });
    b.f(mid);
    cord(b, &[vec3(0., 4.5, 0.7), vec3(0., 5.2, 1.35), vec3(0., 5.8, 1.6), vec3(0., 6.3, 1.7)], 0.8, 0.46, 9);
    b.ben(5, vec3(0., 6., 1.5), UTAN);
    b.f(cream).klot(vec3(0., 6.55, 1.95), vec3(0.5, 0.46, 0.68), 2, 0.).klot(vec3(0., 6.25, 1.75), vec3(0.58, 0.55, 0.6), 1, 0.06);
    // A hooked beak as long as an arm, under a brow that frowns.
    b.f(0xe0a848).ror(vec3(0., 6.58, 2.4), vec3(0., 6.55, 2.95), 0.3, 0.2, 8).ror(vec3(0., 6.55, 2.95), vec3(0., 6.3, 3.3), 0.2, 0.1, 7).ror(vec3(0., 6.3, 3.3), vec3(0., 5.98, 3.34), 0.1, 0.01, 6);
    b.f(0xb5823a).ror(vec3(0., 6.36, 2.35), vec3(0., 6.28, 2.95), 0.2, 0.06, 6);
    for s in [-1f32, 1.] { b.f(deep).med(M4::flytt(vec3(0.36 * s, 6.84, 2.25)).mul(&M4::rz(0.3 * s)).mul(&M4::ry(-0.35 * s)), |b| { b.lada(Vec3::ZERO, 0.2, 0.06, 0.34); }); }
    eyes(b, vec3(0.42, 6.68, 2.28), 0.11, 0xffe0a0);
    // A mane that streams backward. The charge gathers along its tips.
    for k in 0..26 {
        let (a, row) = ((k % 9) as f32 * 0.36 - 1.44 + 0.12 * (k / 9) as f32, (k / 9) as f32);
        let foot = vec3(a.sin() * 0.46, 6.5 + a.cos() * 0.42 - row * 0.32, 1.7 - row * 0.22);
        let long = 1.7 - 0.25 * row + 0.35 * (k as f32 * 2.3).sin();
        let tip = foot + vec3(a.sin() * 0.85, 0.28 + a.cos() * 0.5 - 0.3 * row, -1.25) * long;
        let w = vec3(a.cos(), -a.sin(), 0.) * 0.15;
        b.f([cream, pale, 0xf0e4d0][k % 3]).duk(foot - w, foot + w, tip + w * 0.15, tip - w * 0.15);
        if row == 0. { b.f(spark).mask(GLOD).klot(tip, Vec3::splat(0.1), 0, 0.); }
    }
}

/// A king of the court, bowed for good. Sleeves meet in front and the collar shows that nobody is in it.
pub fn bowed_king(b: &mut B) {
    let (steel, light, dark, robe) = (0xb4c4d8, 0xe2eaf4, 0x6c82a2, [0xdcdce0, 0xb9c2d2]);
    drape(b, 0.55, TAU - 0.55, (5.3, 1.35), (0., 1.95), 0., 22, robe);
    drape(b, 0.55, TAU - 0.55, (0.5, 1.9), (0., 2.), 0., 22, [0xd4bf84, 0xbda870]);
    b.f(steel).ror(vec3(0., 0., 0.3), vec3(0., 3., 0.3), 1.1, 0.72, 12);
    for y in [0.9, 1.7, 2.5] { b.f(light).ror(vec3(0., y, 0.3), vec3(0., y + 0.14, 0.3), 1.16 - 0.14 * y, 1.14 - 0.14 * y, 12); }
    b.f(light).ror(vec3(0., 2.9, 0.3), vec3(0., 4.3, 0.55), 0.75, 1.25, 12).ror(vec3(0., 4.3, 0.55), vec3(0., 5.2, 1.), 1.25, 0.9, 12);
    // The collar leans out over the hall, open and dark.
    b.f(steel).ror(vec3(0., 5.1, 1.), vec3(0., 5.7, 1.6), 0.72, 0.84, 14);
    b.f(0x101a30).ror(vec3(0., 5.7, 1.6), vec3(0., 5.71, 1.61), 0.74, 0.74, 14);
    b.f(0xd4bf84).mask(BRONS).ror(vec3(0., 5.64, 1.54), vec3(0., 5.74, 1.64), 0.88, 0.88, 14);
    for s in [-1f32, 1.] {
        for (k, r) in [0.95, 0.8, 0.64].into_iter().enumerate() { let k = k as f32; b.f([light, steel, dark][k as usize]).klot(vec3((1.45 + 0.1 * k) * s, 5.05 - 0.38 * k, 0.75 + 0.12 * k), vec3(r, r * 0.6, r), 1, 0.); }
        b.f(steel).ror(vec3(1.65 * s, 4.4, 0.9), vec3(1.2 * s, 3.1, 1.5), 0.42, 0.34, 9);
        b.f(light).klot(vec3(1.2 * s, 3.1, 1.5), vec3(0.4, 0.36, 0.4), 1, 0.).ror(vec3(1.2 * s, 3.1, 1.5), vec3(0.22 * s, 2.35, 1.95), 0.38, 0.26, 9);
        b.f(dark).klot(vec3(0.16 * s, 2.15, 2.05), vec3(0.26, 0.38, 0.26), 1, 0.);
    }
}

/// Armour that went on standing watch when the king had gone. No head, only the crown above the collar.
fn hollow_king(b: &mut B) {
    let (steel, light, dark) = (0xa9bdd4, 0xdcE6f2, 0x7389a6);
    let gold = 0xd8c48c;
    pair(b, 1, vec3(0.62, 2.4, 0.), 1.25, |b, s| {
        b.f(dark).ror(vec3(0.62 * s, 2.6, 0.), vec3(0.66 * s, 1.3, 0.05), 0.5, 0.34, 9);
        b.f(steel).ror(vec3(0.66 * s, 1.25, 0.05), vec3(0.7 * s, 0.25, 0.), 0.4, 0.3, 9);
        b.f(light).klot(vec3(0.66 * s, 1.3, 0.25), vec3(0.3, 0.33, 0.24), 1, 0.).tapp(vec3(0.7 * s, 0., 0.3), (0.34, 0.65), (0.25, 0.28), 0.34);
    });
    // Skirt plates, waist, breast. Ellipses, so the shoulders are wide and the chest is not deep.
    b.med(M4 { z: Vec3::Z * 0.72, ..M4::ETT }, |b| {
        for (k, (y0, r0, y1, r1)) in [(1.7, 1.45, 2.2, 1.28), (2.15, 1.32, 2.65, 1.1), (2.6, 1.12, 3., 0.95)].into_iter().enumerate() { b.f([steel, light, steel][k]).ror(Vec3::Y * y0, Vec3::Y * y1, r0, r1, 14); }
        b.f(dark).ror(Vec3::Y * 2.95, Vec3::Y * 3.25, 0.92, 0.95, 14);
        b.f(light).ror(Vec3::Y * 3.2, Vec3::Y * 4.3, 0.98, 1.55, 14);
        b.f(steel).ror(Vec3::Y * 4.3, Vec3::Y * 5., 1.55, 1.05, 14);
        // The collar stands open. There is only cold inside.
        b.f(light).ror(Vec3::Y * 4.95, Vec3::Y * 5.5, 0.72, 0.9, 14);
        b.f(0x16233a).ror(Vec3::Y * 5.5, Vec3::Y * 5.51, 0.78, 0.78, 14);
        b.f(0x9ff0ff).mask(GLOD).ror(Vec3::Y * 5.51, Vec3::Y * 5.52, 0.34, 0.3, 10);
    });
    for k in 0..5 { b.f(gold).mask(BRONS).klot(vec3(0., 3.45 + k as f32 * 0.2, 0.86 + k as f32 * 0.06), vec3(0.07 + 0.02 * k as f32, 0.07, 0.05), 0, 0.); }
    b.f(gold).mask(BRONS).ror(vec3(-0.95, 4.35, 0.85), vec3(0.95, 4.35, 0.85), 0.05, 0.05, 5);
    b.ben(6, vec3(0., 4.9, -0.5), UTAN);
    drape(b, PI - 1.35, PI + 1.35, (4.95, 1.35), (0.06, 2.45), 0., 14, [0xe4e0dc, 0xc3c8d4]);
    drape(b, PI - 1.35, PI + 1.35, (0.5, 2.3), (0.05, 2.5), 0., 14, [gold, 0xbfae7c]);
    pair(b, 3, vec3(1.65, 4.6, 0.), 3.1, |b, s| {
        // Three plates over the shoulder, each larger than the one below.
        for (k, r) in [(0, 0.98), (1, 0.84), (2, 0.68)] { b.f([light, steel, dark][k]).klot(vec3((1.72 + 0.16 * k as f32) * s, 4.85 - 0.36 * k as f32, 0.), vec3(r, r * 0.62, r), 1, 0.); }
        b.f(gold).mask(BRONS).klot(vec3(1.78 * s, 5.42, 0.), vec3(0.16, 0.22, 0.16), 0, 0.);
        b.f(dark).ror(vec3(1.95 * s, 4.5, 0.), vec3(2.1 * s, 3.1, 0.1), 0.4, 0.3, 9);
        b.f(light).klot(vec3(2.1 * s, 3.1, 0.05), vec3(0.38, 0.34, 0.38), 1, 0.);
        b.f(steel).ror(vec3(2.1 * s, 3.05, 0.1), vec3(2.02 * s, 1.95, 0.55), 0.44, 0.3, 9);
        b.f(dark).klot(vec3(2. * s, 1.72, 0.66), vec3(0.3, 0.32, 0.3), 1, 0.);
        for k in 0..4 { b.f(steel).ror(vec3((1.84 + 0.11 * k as f32) * s, 1.62, 0.78), vec3((1.86 + 0.1 * k as f32) * s, 1.2, 0.86), 0.065, 0.045, 5); }
    });
    b.ben(5, vec3(0., 5.3, 0.), UTAN);
    b.med(M4::flytt(vec3(0., 6.15, 0.25)).mul(&M4::rx(0.28)), |b| {
        b.f(0xe9f6ff).ror(Vec3::ZERO, Vec3::Y * 0.28, 0.66, 0.7, 14);
        b.f(0x16233a).ror(Vec3::Y * 0.28, Vec3::Y * 0.29, 0.6, 0.6, 14);
        for k in 0..9 { let a = k as f32 * TAU / 9.; let d = vec3(a.sin(), 0., a.cos()); b.f(0xf4fbff).ror(d * 0.66 + Vec3::Y * 0.2, d * 0.82 + Vec3::Y * if k % 2 == 0 { 1.15 } else { 0.8 }, 0.15, 0., 4); }
        b.f(0x9ff0ff).mask(GLOD).klot(Vec3::Y * -0.25, vec3(0.16, 0.24, 0.16), 1, 0.);
    });
}

/// A burnt tree that got up. Seed heads of live coal stand where its crown was.
fn emberborn(b: &mut B) {
    let (bark, char, ash) = (0x4a3029, 0x2e2124, 0x7d6258);
    pair(b, 1, vec3(0.65, 2.3, 0.), 1.15, |b, s| {
        b.f(bark).ror(vec3(0.55 * s, 2.6, 0.), vec3(0.95 * s, 1.2, 0.15), 0.46, 0.3, 7).ror(vec3(0.95 * s, 1.25, 0.15), vec3(0.8 * s, 0.25, 0.), 0.31, 0.34, 7);
        for k in 0..5 { let a = k as f32 * TAU / 5.; b.f(char).ror(vec3(0.8 * s, 0.4, 0.), vec3(0.8 * s + a.sin() * 0.95, 0.03, a.cos() * 1.), 0.2, 0.03, 5); }
    });
    // Three stems twist round a core that never went out.
    b.f(0xff9a34).mask(GLOD).klot(vec3(0., 3.7, 0.), vec3(0.5, 1.15, 0.45), 1, 0.1);
    for k in 0..6 {
        let p: Vec<_> = (0..7).map(|j| { let t = j as f32 / 6.; let a = k as f32 * TAU / 6. + t * 1.5; let r = 0.62 + 0.42 * (t * PI).sin() + 0.25 * t; vec3(a.sin() * r, 2.15 + t * 3.1, a.cos() * r * 0.8) }).collect();
        b.f([bark, char, ash][k % 3]);
        cord(b, &p, 0.38, 0.27, 7);
    }
    b.f(bark).klot(vec3(0., 5.2, 0.), vec3(1.25, 0.55, 0.85), 1, 0.12);
    pair(b, 3, vec3(1.15, 5.1, 0.), 3.4, |b, s| {
        let (e, h) = (vec3(2.15 * s, 3.4, 0.15), vec3(2.25 * s, 1.7, 0.75));
        b.f(bark).ror(vec3(1.05 * s, 5.15, 0.), e, 0.42, 0.25, 7);
        b.f(char).ror(e, h, 0.28, 0.24, 7);
        for k in 0..4 { let x = (k as f32 - 1.5) * 0.24; b.ror(h, h + vec3(x, -0.55, 0.25), 0.13, 0.09, 5).ror(h + vec3(x, -0.55, 0.25), h + vec3(x * 1.3, -1.05, 0.1), 0.09, 0.01, 5); }
        // Twigs, and the last red leaves.
        for k in 0..4 {
            let q = vec3(1.05 * s, 5.15, 0.).lerp(e, 0.2 + k as f32 * 0.22);
            let t = q + vec3((0.5 + 0.1 * k as f32) * s, 0.75 - 0.1 * k as f32, (k as f32 - 1.5) * 0.3);
            b.f(char).ror(q, t, 0.09, 0.015, 5);
            for j in 0..3 { let l = q.lerp(t, 0.5 + 0.25 * j as f32); b.f([0xb5502c, 0xd98a3a, 0x8c3526][j]).duk(l, l + vec3(0.16, 0.05, 0.1), l + vec3(0.05 * s, -0.28, 0.14), l + vec3(-0.12, -0.08, 0.02)); }
        }
        b.f(0xff8a2a).mask(GLOD);
        cord(b, &[vec3(1.3 * s, 4.75, 0.38), vec3(1.7 * s, 4.1, 0.4), vec3(2.05 * s, 3.5, 0.42)], 0.05, 0.02, 4);
    });
    // A long face of split wood.
    b.ben(5, vec3(0., 5.5, 0.2), UTAN);
    b.f(ash).klot(vec3(0., 5.95, 0.45), vec3(0.44, 0.68, 0.38), 1, 0.06).ror(vec3(0., 5.6, 0.66), vec3(0., 5.05, 0.75), 0.2, 0.02, 6);
    b.f(char).lada(vec3(0., 6.12, 0.8), 0.34, 0.06, 0.08);
    eyes(b, vec3(0.17, 6., 0.8), 0.08, 0xffe070);
    for k in 0..11 {
        let a = (k as f32 - 5.) * 0.27;
        let l = 1.35 + 0.5 * (k as f32 * 2.1).sin().abs();
        let p = [vec3(a.sin() * 0.3, 6.35, 0.3), vec3(a.sin() * 1., 6.9, 0.05), vec3(a.sin() * (0.9 + l * 0.75), 6.5 + a.cos() * l, -0.25 * (k % 3) as f32)];
        b.f(char);
        cord(b, &p, 0.14, 0.05, 5);
        b.f(0xffb040).mask(GLOD).klot(p[2], Vec3::splat(0.16), 1, 0.);
        // Bristles round the coal, like a thistle gone to seed.
        for j in 0..7 { let (u, v) = (j as f32 * 0.9, (j as f32 * 1.7 + a).sin()); let d = vec3(u.sin() * (1. - v * v).sqrt(), v, u.cos() * (1. - v * v).sqrt()); b.f(0xf0c088).ror(p[2] + d * 0.14, p[2] + d * 0.4, 0.025, 0.006, 3); }
    }
}

/// The world's first breath, caught in stone. Mossy, sorrowful, enormous, and bound four times.
fn first_breath(b: &mut B) {
    let (stone, pale, shade) = (0x95918a, 0xb5b0a2, 0x74737a);
    let moss = [0x6f8a3c, 0x87a046, 0x566f36];
    pair(b, 1, vec3(1.75, 5., 0.), 2.6, |b, s| {
        b.f(stone).ror(vec3(1.6 * s, 5.5, 0.), vec3(2.05 * s, 2.7, 0.45), 1.5, 1.15, 10);
        b.f(pale).klot(vec3(2.05 * s, 2.75, 0.7), vec3(1.15, 1.05, 1.), 1, 0.05);
        b.f(stone).ror(vec3(2.05 * s, 2.6, 0.4), vec3(2.1 * s, 0.6, 0.1), 1.1, 0.85, 10);
        b.f(pale).tapp(vec3(2.1 * s, 0., 0.75), (1.05, 1.7), (0.75, 0.9), 0.85);
        for k in 0..4 { b.klot(vec3((1.45 + 0.44 * k as f32) * s, 0.28, 2.45), vec3(0.25, 0.28, 0.4), 1, 0.05); }
        for k in 0..3 { b.f(moss[k]).klot(vec3((1.8 + 0.3 * k as f32) * s, 3.4 - k as f32 * 0.9, 1. - 0.2 * k as f32), vec3(0.75, 0.3, 0.45), 1, 0.25); }
    });
    // A waist, ribs and two broad breast muscles.
    b.f(shade).klot(vec3(0., 5.6, 0.), vec3(2.25, 1.5, 1.7), 2, 0.03);
    b.f(stone).klot(vec3(0., 7.2, 0.05), vec3(2.45, 1.9, 1.75), 2, 0.03).klot(vec3(0., 9., -0.05), vec3(3.25, 1.75, 1.95), 2, 0.03);
    for s in [-1f32, 1.] { b.f(pale).klot(vec3(1.25 * s, 9., 1.05), vec3(1.4, 1., 0.95), 2, 0.02).klot(vec3(0.65 * s, 7.1, 1.35), vec3(0.62, 0.5, 0.45), 1, 0.02).klot(vec3(0.62 * s, 6.1, 1.35), vec3(0.58, 0.48, 0.42), 1, 0.02); }
    b.f(stone).ror(vec3(0., 10.2, 0.1), vec3(0., 11.4, 0.45), 1.05, 0.85, 10);
    // Four bands, each made by other hands. They keep its chest from rising.
    for (k, (y, r, c, metal)) in [(8.75, 1.06, 0x9a3f34, 0xc99a5c), (7.75, 1., 0x8f8f96, 0xd0d4da), (6.8, 0.97, 0xb98a42, 0xe0bd70), (5.85, 0.95, 0x5c4560, 0xa88ab0)].into_iter().enumerate() {
        let tilt = [0.16, -0.1, 0.07, -0.05][k];
        let rx = [3.2, 2.75, 2.5, 2.35][k] * r;
        b.med(M4::flytt(vec3(0., y, 0.02)).mul(&M4::rz(tilt)).mul(&M4 { x: Vec3::X * rx, z: Vec3::Z * [2.15, 1.95, 1.85, 1.78][k], ..M4::ETT }), |b| {
            b.f(c).mask(if k == 0 { 0. } else { BRONS }).ror(Vec3::Y * -0.3, Vec3::Y * 0.3, 1.03, 1.03, 20);
        });
        b.med(M4::flytt(vec3(0.5, y + 0.5 * tilt, [2.28, 2.08, 1.98, 1.9][k])), |b| {
            b.f(metal).mask(BRONS).lada(Vec3::ZERO, 0.52, 0.45, 0.1);
            b.f(c).lada(Vec3::Z * 0.06, 0.3, 0.24, 0.08);
            b.f(metal).mask(BRONS).lada(Vec3::Z * 0.15, 0.07, 0.36, 0.05);
        });
    }
    b.f(0x7fe8d8).mask(GLOD).klot(vec3(0., 8.15, 1.9), vec3(0.42, 0.2, 0.16), 1, 0.05);
    // Moss in clumps, thick over the back and shoulders and thin down the breast.
    for k in 0..70 {
        let (u, a) = (1. - 1.15 * (k as f32 + 0.5) / 70., k as f32 * 2.399);
        let d = vec3((1. - u * u).sqrt() * a.sin(), u, (1. - u * u).sqrt() * a.cos());
        if d.z > 0.35 && k % 5 > 0 { continue; }
        let size = 0.5 + 0.3 * (k as f32 * 1.7).sin().abs();
        b.f(moss[k % 3]).klot(vec3(0., 9., -0.05) + d * vec3(3.2, 1.72, 1.92), vec3(size * 1.2, size * 0.75, size), 1, 0.15);
    }
    pair(b, 3, vec3(3.15, 9.4, 0.), 6.2, |b, s| {
        b.f(stone).klot(vec3(3.3 * s, 9.5, 0.), vec3(1.4, 1.25, 1.35), 2, 0.03);
        b.ror(vec3(3.5 * s, 9.3, 0.), vec3(4.35 * s, 6.3, 0.2), 1.12, 0.8, 10);
        b.f(pale).ror(vec3(4.35 * s, 6.45, 0.2), vec3(4.3 * s, 3.5, 1.15), 0.95, 0.68, 10);
        b.f(pale).klot(vec3(4.28 * s, 2.85, 1.4), vec3(1.1, 1.05, 0.72), 2, 0.03);
        for k in 0..4 {
            let x = (3.55 + 0.5 * k as f32) * s;
            b.f(stone).ror(vec3(x, 2.4, 1.5), vec3(x, 1.35, 1.85), 0.31, 0.28, 8).ror(vec3(x, 1.4, 1.85), vec3(x, 0.55, 1.6), 0.28, 0.19, 8);
        }
        b.ror(vec3(3.6 * s, 3.1, 1.6), vec3(3.2 * s, 2.1, 2.05), 0.36, 0.25, 8);
        for k in 0..3 { b.f(moss[k]).klot(vec3((3.5 + 0.35 * k as f32) * s, 10.4 - 1.9 * k as f32, 0.25 * k as f32 - 0.3), vec3(1.15, 0.5, 1.05), 1, 0.2); }
    });
    // The face is at peace. Closed lids, a long nose, hair of moss.
    b.ben(5, vec3(0., 11., 0.5), UTAN);
    b.f(pale).klot(vec3(0., 12.25, 0.95), vec3(1.2, 1.5, 1.25), 2, 0.02).klot(vec3(0., 11.25, 1.45), vec3(0.75, 0.55, 0.6), 1, 0.02);
    b.tapp(vec3(0., 11.85, 2.15), (0.24, 0.3), (0.13, 0.12), 0.95);
    b.f(shade).lada(vec3(0., 11.42, 2.06), 0.4, 0.045, 0.06);
    for s in [-1f32, 1.] {
        b.f(stone).med(M4::flytt(vec3(0.5 * s, 12.68, 2.0)).mul(&M4::rz(-0.16 * s)), |b| { b.lada(Vec3::ZERO, 0.4, 0.09, 0.2); });
        b.f(0xb9b6aa).klot(vec3(0.5 * s, 12.38, 1.95), vec3(0.3, 0.16, 0.16), 1, 0.);
        b.f(0x7fe8d8).mask(GLOD).lada(vec3(0.5 * s, 12.27, 2.09), 0.2, 0.018, 0.03);
        b.f(pale).klot(vec3(1.2 * s, 12.1, 0.8), vec3(0.16, 0.36, 0.25), 1, 0.);
    }
    for k in 0..16 {
        let a = k as f32 * 2.399;
        let r = (k as f32 / 16.).sqrt() * 1.35;
        b.f(moss[k % 3]).klot(vec3(a.sin() * r, 13.55 - r * 0.72, 0.55 + a.cos() * r * 0.9), vec3(0.55, 0.45, 0.55), 1, 0.15);
    }
    for k in 0..5 { b.f(moss[k % 3]).klot(vec3(k as f32 * 0.24 - 0.48, 10.85 - 0.1 * (k % 2) as f32, 1.8), vec3(0.22, 0.4, 0.2), 0, 0.2); }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Which squares a leader fills from the front and from the side, at one size.
    fn outline(n: &Nat) -> [bool; 2 * 24 * 24] {
        let (lo, hi) = n.p.iter().fold((Vec3::MAX, Vec3::MIN), |(a, b), p| (a.min(*p), b.max(*p)));
        let size = (hi - lo).max_element();
        let mut seen = [false; 2 * 24 * 24];
        for t in n.p.chunks(3) {
            for k in 0..=12 { for j in 0..=12 - k {
                let p = t[0] + (t[1] - t[0]) * (k as f32 / 12.) + (t[2] - t[0]) * (j as f32 / 12.);
                let at = |v: f32| ((v / size * 23.).round().clamp(0., 23.)) as usize;
                seen[at(p.y - lo.y) * 24 + at(p.x + size * 0.5)] = true;
                seen[(24 + at(p.y - lo.y)) * 24 + at(p.z + size * 0.5)] = true;
            } }
        }
        seen
    }
    #[test]
    fn every_leader_is_known_by_outline() {
        let mut all: Vec<_> = (0..4).map(hall).collect();
        for k in 0..5 { let mut b = B::ny(); raid(&mut b, k); all.push(b.nat); }
        let drawn: Vec<_> = all.iter().map(outline).collect();
        for (i, n) in all.iter().enumerate() {
            assert!(n.p.iter().all(|p| p.is_finite() && p.y > -0.3) && n.p.len() < 60_000, "leader {i}: {} corners", n.p.len());
            for j in 0..i {
                let (mut both, mut either) = (0, 0);
                for (a, b) in drawn[i].iter().zip(&drawn[j]) { both += (*a && *b) as i32; either += (*a || *b) as i32; }
                assert!((both as f32) < 0.8 * either as f32, "{i} and {j} share {both} of {either}");
            }
        }
    }
}
