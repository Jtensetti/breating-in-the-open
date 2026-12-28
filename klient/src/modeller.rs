//! Alla figurer, djur, fiender och ting. En funktion per form.
mod luftgard;
pub(crate) mod hamnhus;
pub(crate) mod hometowns;
use crate::bygg::*;
use karna::data::Sort;
use karna::varld::Objekt;
use karna::{Vec3, vec3};

// Ben: 1 v ben, 2 h ben, 3 v arm, 4 h arm, 5 huvud, 6 mantel/svans, 7–10 fyra ben (vf hf vb hb), 11 v vinge, 12 h vinge, 13 snurrar, 14 käke, 15 svävar
const UTAN: f32 = -99.0;

/// drakt: 0 vardag, 1 värn, 2 vävare, 3 vindskytt, 4 ångkokare
pub fn manniska(drakt: usize, niva: usize) -> Nat {
    let mut b = B::ny();
    let metall = [0x8d8f98, 0xb7bcc9, 0xe2c27a][niva.min(2)];
    let lader = 0x5a3d2b;
    // Ben
    for (i, s) in [(1, -1.0f32), (2, 1.0)] {
        let h = vec3(0.105 * s, 0.86, 0.0);
        b.ben(i, h, 0.47);
        b.f(if drakt == 1 { 0x4a4550 } else { 0x4d4238 }).ror(h + Vec3::Y * 0.04, vec3(0.105 * s, 0.47, 0.01), 0.095, 0.072, 6);
        b.ror(vec3(0.105 * s, 0.475, 0.01), vec3(0.105 * s, 0.2, 0.0), 0.074, 0.06, 6);
        b.f(lader).kon(vec3(0.105 * s, 0.05, 0.0), 0.075, 0.088, 0.28, 6).tapp(vec3(0.105 * s, 0.0, 0.045), (0.066, 0.135), (0.056, 0.1), 0.1);
        if drakt == 1 { b.f(metall).tapp(vec3(0.105 * s, 0.4, 0.05), (0.07, 0.05), (0.05, 0.04), 0.13).tapp(vec3(0.105 * s, 0.12, 0.05), (0.06, 0.04), (0.075, 0.05), 0.24); }
    }
    // Bål
    b.kropp();
    b.f(0xffffff).mask(TYG).tapp(vec3(0.0, 0.88, 0.0), (0.165, 0.115), (0.205, 0.13), 0.4);
    b.tapp(vec3(0.0, 1.28, 0.0), (0.205, 0.13), (0.1, 0.09), 0.09);
    // Kjolen på tunikan
    for i in 0..8 { let q = |k: usize, r: f32, y: f32| { let a = k as f32 * 0.7854 + 0.39; vec3(a.sin() * r, y, a.cos() * r * 0.78) }; let l = [0.62, 0.42, 0.64, 0.6, 0.66][drakt]; b.duk(q(i, 0.25, l), q(i + 1, 0.25, l), q(i + 1, 0.19, 0.92), q(i, 0.19, 0.92)); }
    b.f(lader).tapp(vec3(0.0, 0.88, 0.0), (0.18, 0.13), (0.18, 0.13), 0.07);
    b.f(0xd8b25a).lada(vec3(0.0, 0.915, 0.135), 0.035, 0.03, 0.012);
    // Hals
    b.f(0xffffff).mask(HUD).kon(vec3(0.0, 1.33, 0.0), 0.055, 0.05, 0.1, 6);
    // Halsduk: folkets färg, syns på håll
    b.f(0xf4ead2).kon(vec3(0.0, 1.325, 0.0), 0.115, 0.095, 0.075, 7);
    match drakt {
        1 => { b.f(metall).tapp(vec3(0.0, 0.98, 0.02), (0.18, 0.13), (0.225, 0.155), 0.3); b.f(0xffffff).mask(TYG).tapp(vec3(0.0, 1.0, 0.16), (0.05, 0.016), (0.07, 0.02), 0.24); }
        2 => { b.f(0x3b2f52).duk(vec3(-0.05, 0.62, 0.17), vec3(0.05, 0.62, 0.17), vec3(0.05, 1.28, 0.14), vec3(-0.05, 1.28, 0.14)); }
        3 => { b.f(lader).med(M4::flytt(vec3(0.0, 1.1, 0.0)).mul(&M4::rz(0.7)), |b| { b.tapp(vec3(0.0, -0.25, 0.0), (0.03, 0.142), (0.03, 0.142), 0.5); }); }
        4 => { b.f(0xe8dcc0).tapp(vec3(0.0, 0.6, 0.15), (0.13, 0.012), (0.11, 0.012), 0.6); b.f(0xb87333).klot(vec3(0.0, 1.08, -0.24), vec3(0.15, 0.17, 0.12), 1, 0.0).kon(vec3(0.0, 1.22, -0.24), 0.04, 0.05, 0.16, 6); }
        _ => {}
    }
    // Armar
    for (i, s) in [(3, -1.0f32), (4, 1.0)] {
        let a = vec3(0.235 * s, 1.27, 0.0);
        b.ben(i, a, 1.0);
        b.f(0xffffff).mask(TYG).ror(a + Vec3::Y * 0.02, vec3(0.255 * s, 1.0, 0.0), 0.078, 0.06, 6);
        b.f(if drakt == 1 { metall } else { 0xf0e6d2 }).ror(vec3(0.255 * s, 1.01, 0.0), vec3(0.262 * s, 0.8, 0.01), 0.058, 0.045, 6);
        b.f(lader).ror(vec3(0.262 * s, 0.86, 0.01), vec3(0.262 * s, 0.8, 0.01), 0.056, 0.05, 6);
        b.f(0xffffff).mask(HUD).klot(vec3(0.263 * s, 0.755, 0.015), vec3(0.045, 0.06, 0.05), 0, 0.0);
        if drakt == 1 { b.f(metall).klot(a + vec3(0.03 * s, 0.05, 0.0), vec3(0.12, 0.09, 0.13), 1, 0.0); }
        if drakt == 3 { b.f(0xe9e2d0); for k in 0..4 { let y = 1.24 - k as f32 * 0.075; b.duk(vec3(0.3 * s, y, -0.05), vec3(0.36 * s, y - 0.1, -0.12), vec3(0.3 * s, y - 0.04, -0.02), vec3(0.28 * s, y, 0.0)); } }
    }
    // Huvud
    b.ben(5, vec3(0.0, 1.41, 0.0), UTAN);
    b.f(0xffffff).mask(HUD).klot(vec3(0.0, 1.545, 0.005), vec3(0.128, 0.148, 0.135), 2, 0.0);
    b.tapp(vec3(0.0, 1.505, 0.125), (0.018, 0.022), (0.01, 0.01), 0.05);
    for s in [-1.0f32, 1.0] {
        b.f(0xffffff).mask(HUD).med(M4::flytt(vec3(0.125 * s, 1.545, 0.0)).mul(&M4::rz(-0.5 * s)), |b| { b.tapp(vec3(0.0, -0.03, 0.0), (0.012, 0.028), (0.01, 0.008), 0.075); });
        b.f(0xfafafa).klot(vec3(0.05 * s, 1.555, 0.112), vec3(0.027, 0.03, 0.02), 1, 0.0);
        b.f(0x263238).klot(vec3(0.05 * s, 1.553, 0.124), vec3(0.015, 0.02, 0.014), 1, 0.0);
        b.f(0xffffff).mask(HAR).med(M4::flytt(vec3(0.05 * s, 1.6, 0.128)).mul(&M4::rz(-0.12 * s)), |b| { b.lada(Vec3::ZERO, 0.028, 0.006, 0.008); });
    }
    b.f(0x9a4a42).lada(vec3(0.0, 1.468, 0.124), 0.024, 0.004, 0.006);
    if drakt == 1 {
        b.f(metall).klot(vec3(0.0, 1.6, -0.01), vec3(0.158, 0.135, 0.165), 1, 0.0).tapp(vec3(0.0, 1.49, 0.14), (0.013, 0.012), (0.016, 0.014), 0.17);
        b.f(0xffffff).mask(TYG); for k in 0..4 { let z = 0.1 - k as f32 * 0.075; b.tapp(vec3(0.0, 1.71, z), (0.018, 0.04), (0.012, 0.02), 0.13 - (k as f32 - 1.0).abs() * 0.025); }
    } else {
        b.f(0xffffff).mask(HAR).klot(vec3(0.0, 1.585, -0.025), vec3(0.15, 0.14, 0.145), 1, 0.06);
        for (x, y, z, l) in [(-0.09, 1.63, 0.09, 0.09), (-0.02, 1.655, 0.11, 0.1), (0.06, 1.645, 0.1, 0.085), (0.11, 1.6, 0.05, 0.1), (-0.12, 1.59, 0.03, 0.11)] { b.ror(vec3(x, y, z), vec3(x * 1.15, y - l, z + 0.035), 0.045, 0.0, 4); }
        for x in [-0.08f32, 0.0, 0.08] { b.ror(vec3(x, 1.55, -0.12), vec3(x * 1.1, 1.36, -0.15), 0.06, 0.012, 5); }
        if drakt == 2 { b.f(0x4a3a68).kon(vec3(0.0, 1.62, -0.01), 0.3, 0.28, 0.02, 9).ror(vec3(0.0, 1.63, -0.01), vec3(0.02, 1.9, -0.08), 0.165, 0.05, 8).ror(vec3(0.02, 1.9, -0.08), vec3(0.03, 1.95, -0.2), 0.05, 0.0, 6); b.f(0xffffff).mask(TYG).kon(vec3(0.0, 1.635, -0.01), 0.172, 0.16, 0.04, 8); }
        if drakt == 3 { b.f(0xffffff).mask(TYG).klot(vec3(0.0, 1.6, -0.035), vec3(0.165, 0.145, 0.16), 1, 0.0).ror(vec3(0.0, 1.62, -0.14), vec3(0.0, 1.52, -0.33), 0.09, 0.0, 6); b.f(0xe9e2d0).ror(vec3(0.13, 1.66, -0.02), vec3(0.2, 1.86, -0.16), 0.02, 0.0, 4); }
        if drakt == 4 { b.f(0xf2ead8).kon(vec3(0.0, 1.62, -0.01), 0.155, 0.15, 0.07, 8).klot(vec3(0.0, 1.74, -0.02), vec3(0.19, 0.09, 0.19), 1, 0.08); }
    }
    // Mantel
    b.ben(6, vec3(0.0, 1.3, -0.1), UTAN);
    b.f(0xffffff).mask(TYG);
    let l = [0.95, 0.72, 0.42, 1.0, 1.2][drakt];
    if drakt != 4 { for i in 0..3 { let y = |k: i32| 1.32 + (l - 1.32) * k as f32 / 3.0; let w = |k: i32| 0.14 + 0.055 * k as f32; let z = |k: i32| -0.13 - 0.03 * k as f32; let j = i as i32; b.duk(vec3(-w(j + 1), y(j + 1), z(j + 1)), vec3(w(j + 1), y(j + 1), z(j + 1)), vec3(w(j), y(j), z(j)), vec3(-w(j), y(j), z(j))); } }
    b.nat
}
pub fn vapen(v: usize, niva: usize) -> Nat {
    let mut b = B::ny();
    let metall = [0x9a9ca6, 0xc8d0de, 0xf0cf86][niva.min(2)];
    let g = [0x7fd6ff, 0x9ff0ff, 0xffe08a][niva.min(2)];
    b.ben(4, vec3(0.235, 1.27, 0.0), 1.0);
    // Vapnet hålls i handen och pekar framåt
    b.med(M4::flytt(vec3(0.263, 0.755, 0.03)).mul(&M4::rx(1.35)), |b| match v {
        1 => { b.f(0x4a3020).kon(vec3(0.0, -0.3, 0.0), 0.022, 0.022, 0.95, 6); b.f(metall).lada(vec3(0.0, 0.68, 0.0), 0.085, 0.09, 0.17).tapp(vec3(0.0, 0.6, 0.17), (0.07, 0.02), (0.07, 0.05), 0.16); b.f(g).mask(GLOD).lada(vec3(0.0, 0.68, 0.0), 0.09, 0.02, 0.1); }
        2 => { b.f(0x6b4a35).ror(vec3(0.0, -0.6, 0.0), vec3(0.0, 0.75, 0.0), 0.02, 0.026, 6); b.f(metall).hjul(vec3(0.0, 0.9, 0.0), 0.15, 0.03, 0.018, 9); b.f(g).mask(GLOD).klot(vec3(0.0, 0.9, 0.0), Vec3::splat(0.07), 1, 0.0); }
        3 => { b.f(0x7a5a3a).ror(vec3(0.0, -0.75, 0.0), vec3(0.0, 0.85, 0.0), 0.018, 0.018, 6); b.f(metall).tapp(vec3(0.0, 0.85, 0.0), (0.05, 0.014), (0.0, 0.0), 0.32); b.f(0xffffff).mask(TYG).duk(vec3(0.0, 0.8, 0.0), vec3(0.0, 0.62, -0.02), vec3(0.0, 0.6, -0.24), vec3(0.0, 0.72, -0.26)); }
        4 => { b.f(0x5a3d2b).ror(vec3(0.0, -0.3, 0.0), vec3(0.0, 0.6, 0.0), 0.02, 0.02, 6); b.f([0xb87333, 0xd98f4a, 0xf0cf86][niva.min(2)]).klot(vec3(0.0, 0.7, 0.0), vec3(0.15, 0.13, 0.15), 1, 0.0); b.f(g).mask(GLOD).klot(vec3(0.0, 0.78, 0.0), vec3(0.11, 0.06, 0.11), 1, 0.0); }
        _ => { b.f(0x6b4a35).ror(vec3(0.0, -0.12, 0.0), vec3(0.0, 0.62, 0.0), 0.024, 0.036, 6); b.f(0x8f6a48).klot(vec3(0.0, 0.62, 0.0), vec3(0.05, 0.07, 0.05), 0, 0.2); }
    });
    // Skölden på ryggen: rund, med hemlandets märke
    b.ben(0, Vec3::ZERO, UTAN);
    b.med(M4::flytt(vec3(0.0, 1.08, -0.2)).mul(&M4::rx(0.12)), |b| { b.f(0x6b4a35).ror(vec3(0.0, 0.0, 0.03), vec3(0.0, 0.0, -0.02), 0.27, 0.25, 10); b.f(metall).hjul(vec3(0.0, 0.0, 0.0), 0.28, 0.035, 0.03, 10); b.f(0xffffff).mask(TYG).ror(vec3(0.0, 0.0, -0.02), vec3(0.0, 0.0, -0.05), 0.12, 0.06, 6); });
    b.nat
}
/// C2. Varje våd spänns mellan en fast framkant och två ribbor.
/// Handtaget ligger i spelarens grepp i glidposen, före bålens lutning.
pub fn vinge(niva: u32) -> Nat {
    let mut b = B::ny();
    let (antal,snitt) = match niva { 0 => (8,5), 1 => (6,3), _ => (4,2) };
    let fjarr = niva >= 2;
    for s in [-1.0, 1.0] {
        let q = |i: usize, k: usize| {
            let u = i as f32 / antal as f32;
            let v = k as f32 / snitt as f32;
            let buk = (v * std::f32::consts::PI).sin();
            let spets = if i % 2 == 1 { 0.065 * v } else { 0. };
            vec3(s * u * (1.87 + 0.08 * v), 2.22 + 0.14 * buk - 0.14 * u * u - 0.18 * v,
                0.52 - u * u * 0.4 - v * (1.21 - 0.65 * u) + spets)
        };
        b.ben(16, Vec3::ZERO, UTAN);
        for i in 0..antal {
            for j in 0..snitt {
                if j + 1 == snitt && !fjarr { b.f(0xe4c492).mask(TYG); }
                else { b.f([0xffe7be, 0xf7d8ab][i % 2]).mask(crate::kit::VAV); }
                b.duk(q(i,j), q(i+1,j), q(i+1,j+1), q(i,j+1));
                if !fjarr && i % 2 == 0 {
                    b.f(0x865232).ror(q(i,j), q(i,j+1), 0.012, 0.011, 4);
                }
            }
            b.f(0x8e5330).ror(q(i,0), q(i+1,0), 0.023, 0.018, if fjarr { 4 } else { 6 });
            if !fjarr && i % 2 == 0 {
                b.f(0xd99c45).mask(crate::kit::BRONS).klot(q(i,snitt), Vec3::splat(0.028), 0, 0.);
            }
        }
        let g = vec3(s*0.71455, 1.34359, 0.06836);
        let v = Vec3::Z * 0.165;
        b.ben(0, Vec3::ZERO, UTAN);
        b.f(0x62382b).ror(g-v, g+v, 0.034, 0.036, 6);
        for d in [-1.,1.] {
            let e = g + v*d;
            let topp = q(antal/2,0);
            b.f(0x764331).ror(e, topp, 0.018, 0.025, 5);
            if !fjarr {
                b.f(0xdfae64).mask(crate::kit::BRONS).klot(e,Vec3::splat(0.049),if niva == 0 {1} else {0},0.);
                b.f(0xc89359).ror(e,q(antal,0),0.007,0.008,4);
            }
        }
    }
    b.nat
}
pub fn surfskold() -> Nat { let mut b = B::ny(); b.kropp(); b.f(0x6b4a35).kon(vec3(0.0, -0.02, 0.0), 0.36, 0.4, 0.05, 10); b.f(0xffffff).mask(TYG).kon(vec3(0.0, 0.03, 0.0), 0.2, 0.16, 0.012, 8); b.nat }

fn fyrben(b: &mut B, farg: u32, hov: u32, h: f32, dx: f32, zf: f32, zb: f32, r: f32) { for (i, x, z) in [(7, -dx, zf), (8, dx, zf), (9, -dx, zb), (10, dx, zb)] { let kna = h * 0.48; b.ben(i, vec3(x, h, z), kna); b.f(farg).ror(vec3(x, h + r, z), vec3(x, kna, z), r * 1.35, r * 0.8, 6).ror(vec3(x, kna + r * 0.3, z), vec3(x, h * 0.1, z), r * 0.8, r * 0.55, 6); b.f(hov).kon(vec3(x, 0.0, z), r * 0.85, r * 0.65, h * 0.14, 6); } }
fn ogon(b: &mut B, y: f32, z: f32, dx: f32, r: f32, f: u32) { for s in [-1.0f32, 1.0] { b.f(f).mask(GLOD).klot(vec3(dx * s, y, z), Vec3::splat(r), 1, 0.0); } }

/// Kvavets varelser: stillastående, tung luft som klumpat ihop sig. Gula springor där andetagen läcker ut.
fn kvav(b: &mut B, skala: f32, sort: Sort) {
    let (mork, mellan, ljus) = (0x3b3346, 0x574a66, 0x8b7a94);
    let glo = 0xffc83d;
    b.med(M4 { x: Vec3::X * skala, y: Vec3::Y * skala, z: Vec3::Z * skala, o: Vec3::ZERO }, |b| match sort {
        Sort::Kvaving => {
            for (i, s) in [(1, -1.0f32), (2, 1.0)] { b.ben(i, vec3(0.17 * s, 0.42, 0.0), 0.2); b.f(mork).ror(vec3(0.17 * s, 0.46, 0.0), vec3(0.2 * s, 0.0, 0.06), 0.11, 0.07, 5).tapp(vec3(0.2 * s, 0.0, 0.1), (0.09, 0.13), (0.06, 0.06), 0.09); }
            for (i, s) in [(3, -1.0f32), (4, 1.0)] { b.ben(i, vec3(0.33 * s, 0.78, 0.0), 0.5); b.f(mellan).ror(vec3(0.3 * s, 0.82, 0.0), vec3(0.42 * s, 0.28, 0.12), 0.09, 0.06, 5); b.f(ljus); for k in -1..2 { b.ror(vec3((0.42 + 0.04 * k as f32) * s, 0.3, 0.12), vec3((0.43 + 0.06 * k as f32) * s, 0.12, 0.24), 0.03, 0.0, 4); } }
            b.kropp(); b.f(mork).klot(vec3(0.0, 0.66, 0.0), vec3(0.36, 0.38, 0.31), 1, 0.12);
            b.f(glo).mask(GLOD).lada(vec3(0.0, 0.62, 0.29), 0.05, 0.13, 0.02);
            b.ben(5, vec3(0.0, 0.9, 0.05), UTAN); b.f(mellan).klot(vec3(0.0, 1.02, 0.1), vec3(0.29, 0.24, 0.27), 1, 0.08);
            for s in [-1.0f32, 1.0] { b.f(ljus).ror(vec3(0.18 * s, 1.16, 0.0), vec3(0.42 * s, 1.42, -0.12), 0.08, 0.0, 5); }
            ogon(b, 1.06, 0.33, 0.11, 0.055, glo); b.f(0x1d1822).tapp(vec3(0.0, 0.87, 0.32), (0.13, 0.03), (0.1, 0.02), 0.05);
        }
        Sort::Buse => {
            for (i, s) in [(1, -1.0f32), (2, 1.0)] { b.ben(i, vec3(0.42 * s, 1.05, 0.0), 0.55); b.f(mork).ror(vec3(0.42 * s, 1.15, 0.0), vec3(0.46 * s, 0.1, 0.05), 0.32, 0.24, 6).tapp(vec3(0.46 * s, 0.0, 0.15), (0.27, 0.36), (0.2, 0.2), 0.22); }
            for (i, s) in [(3, -1.0f32), (4, 1.0)] { b.ben(i, vec3(0.95 * s, 2.25, 0.0), 1.45); b.f(mellan).ror(vec3(0.85 * s, 2.35, 0.0), vec3(1.12 * s, 1.45, 0.05), 0.32, 0.24, 6).ror(vec3(1.12 * s, 1.5, 0.05), vec3(1.15 * s, 0.75, 0.25), 0.26, 0.3, 6); b.f(ljus).klot(vec3(1.15 * s, 0.62, 0.28), vec3(0.3, 0.27, 0.3), 1, 0.1); if s > 0.0 { b.f(0x4a3428).ror(vec3(1.15, 0.62, 0.0), vec3(1.15, 0.7, 1.5), 0.09, 0.2, 6); b.f(0x9a9ca6); for k in 0..5 { let a = k as f32 * 1.257; b.ror(vec3(1.15 + a.cos() * 0.15, 0.7 + a.sin() * 0.15, 1.3), vec3(1.15 + a.cos() * 0.38, 0.7 + a.sin() * 0.38, 1.36), 0.06, 0.0, 4); } } }
            b.kropp(); b.f(mork).klot(vec3(0.0, 1.75, 0.0), vec3(0.95, 0.95, 0.75), 2, 0.07); b.f(mellan).klot(vec3(0.0, 1.5, 0.28), vec3(0.62, 0.62, 0.55), 1, 0.05);
            for k in 0..3 { b.f(glo).mask(GLOD).med(M4::flytt(vec3(0.0, 1.3 + k as f32 * 0.25, 0.82 - (k as f32 - 1.0).abs() * 0.05)).mul(&M4::rz(0.2)), |b| { b.lada(Vec3::ZERO, 0.24, 0.028, 0.03); }); }
            b.f(0x8d8f98).tapp(vec3(0.0, 2.35, -0.2), (0.7, 0.4), (0.4, 0.25), 0.3);
            b.ben(5, vec3(0.0, 2.45, 0.3), UTAN); b.f(mellan).klot(vec3(0.0, 2.6, 0.45), vec3(0.36, 0.33, 0.36), 1, 0.08); ogon(b, 2.66, 0.77, 0.13, 0.06, glo);
            for s in [-1.0f32, 1.0] { b.f(ljus).ror(vec3(0.25 * s, 2.7, 0.4), vec3(0.62 * s, 3.05, 0.6), 0.12, 0.0, 6).ror(vec3(0.14 * s, 2.36, 0.74), vec3(0.17 * s, 2.55, 0.88), 0.05, 0.0, 4); }
        }
        Sort::Blasare => {
            b.kropp(); b.f(mellan).klot(vec3(0.0, 0.75, -0.1), vec3(0.58, 0.55, 0.62), 2, 0.05); b.f(0xa78fb0).klot(vec3(0.0, 0.62, 0.05), vec3(0.48, 0.42, 0.55), 1, 0.03);
            for (i, x, z) in [(7, -0.42, 0.25), (8, 0.42, 0.25), (9, -0.4, -0.4), (10, 0.4, -0.4)] { b.ben(i, vec3(x, 0.45, z), 0.2); b.f(mork).ror(vec3(x, 0.5, z), vec3(x * 1.25, 0.0, z), 0.12, 0.08, 5); }
            b.ben(5, vec3(0.0, 0.8, 0.4), UTAN); b.f(mork).ror(vec3(0.0, 0.8, 0.35), vec3(0.0, 1.05, 1.0), 0.24, 0.13, 7).ror(vec3(0.0, 1.03, 0.95), vec3(0.0, 1.12, 1.15), 0.13, 0.22, 7); b.f(0x3f9fd0).mask(GLOD).ror(vec3(0.0, 1.1, 1.1), vec3(0.0, 1.125, 1.16), 0.15, 0.17, 7); ogon(b, 1.13, 0.55, 0.2, 0.07, glo);
            b.kropp(); for k in 0..4 { b.f(ljus).ror(vec3(0.0, 1.22 - k as f32 * 0.08, 0.1 - k as f32 * 0.2), vec3(0.0, 1.5 - k as f32 * 0.13, -0.02 - k as f32 * 0.24), 0.08, 0.0, 4); }
        }
        Sort::Skuggvakt => {
            b.ben(6, vec3(0.0, 1.4, 0.0), UTAN); b.f(0x241f2e); for i in 0..9 { let q = |k: usize, r: f32, y: f32| { let a = k as f32 * 0.698; vec3(a.sin() * r, y + if k % 2 == 0 && y < 0.5 { 0.14 } else { 0.0 }, a.cos() * r) }; b.duk(q(i, 0.5, 0.1), q(i + 1, 0.5, 0.1), q(i + 1, 0.22, 1.45), q(i, 0.22, 1.45)); }
            for (i, s) in [(3, -1.0f32), (4, 1.0)] { b.ben(i, vec3(0.28 * s, 1.4, 0.0), 1.05); b.f(0x2e2739).ror(vec3(0.25 * s, 1.42, 0.0), vec3(0.34 * s, 0.75, 0.08), 0.1, 0.07, 5); if s > 0.0 { b.f(0xb9b3c9).tapp(vec3(0.34, 0.72, 0.1), (0.02, 0.05), (0.02, 0.05), 0.04); b.med(M4::flytt(vec3(0.34, 0.72, 0.1)).mul(&M4::rx(1.4)), |b| { b.tapp(Vec3::ZERO, (0.012, 0.05), (0.004, 0.012), 1.0); }); } else { b.f(0x6b4a35).ror(vec3(-0.34, 0.72, 0.1), vec3(-0.34, 0.5, 0.22), 0.015, 0.015, 4); b.f(glo).mask(GLOD).klot(vec3(-0.34, 0.42, 0.24), vec3(0.08, 0.1, 0.08), 1, 0.0); } }
            b.ben(5, vec3(0.0, 1.5, 0.0), UTAN); b.f(0x241f2e).klot(vec3(0.0, 1.68, 0.0), vec3(0.2, 0.23, 0.21), 1, 0.0).ror(vec3(0.0, 1.78, -0.08), vec3(0.0, 1.98, -0.3), 0.13, 0.0, 6); b.f(0xe9e2f4).tapp(vec3(0.0, 1.55, 0.17), (0.07, 0.03), (0.11, 0.03), 0.22); ogon(b, 1.68, 0.21, 0.05, 0.025, glo);
        }
        _ => { // Strålare: ett stenöga på tre ben
            b.kropp(); b.f(0x5b5a66); for k in 0..3 { let a = k as f32 * 2.094 + 0.5; b.ror(vec3(a.sin() * 0.3, 0.95, a.cos() * 0.3), vec3(a.sin() * 0.95, 0.75, a.cos() * 0.95), 0.12, 0.09, 5).ror(vec3(a.sin() * 0.95, 0.8, a.cos() * 0.95), vec3(a.sin() * 1.05, 0.0, a.cos() * 1.05), 0.1, 0.05, 5); }
            b.f(0x6f6d7c).kon(vec3(0.0, 0.8, 0.0), 0.5, 0.36, 0.35, 8);
            b.ben(5, vec3(0.0, 1.2, 0.0), UTAN); b.f(0x5b5a66).klot(vec3(0.0, 1.6, 0.0), vec3(0.56, 0.5, 0.56), 1, 0.05); b.f(0x8d8b9c).ror(vec3(0.0, 1.6, 0.4), vec3(0.0, 1.6, 0.6), 0.36, 0.3, 9); b.f(0xff7a2e).mask(GLOD).klot(vec3(0.0, 1.6, 0.52), Vec3::splat(0.2), 1, 0.0); b.f(0x3b3346).tapp(vec3(0.0, 2.0, -0.1), (0.4, 0.4), (0.1, 0.1), 0.25);
        }
    });
}
fn boss(b: &mut B, sort: Sort) {
    let (kropp, sten, glo) = match sort { Sort::Slaggfadern => (0x2d2623, 0x5a4a42, 0xff6a1e), Sort::Gnistmodern => (0x2e2f52, 0x5d5a96, 0xd58bff), Sort::Isfadern => (0x5f86a8, 0xb9dcf2, 0x9ff0ff), _ => (0x7a2a1c, 0xb5502c, 0xffd04a) };
    for (i, s) in [(1, -1.0f32), (2, 1.0)] { b.ben(i, vec3(0.95 * s, 2.2, 0.0), 1.15); b.f(kropp).ror(vec3(0.95 * s, 2.4, 0.0), vec3(1.0 * s, 0.3, 0.1), 0.62, 0.5, 7); b.f(sten).tapp(vec3(1.0 * s, 0.0, 0.3), (0.6, 0.85), (0.42, 0.5), 0.5).klot(vec3(1.0 * s, 1.2, 0.45), vec3(0.4, 0.45, 0.3), 1, 0.12); }
    for (i, s) in [(3, -1.0f32), (4, 1.0)] { b.ben(i, vec3(1.9 * s, 4.5, 0.0), 3.0); b.f(kropp).ror(vec3(1.7 * s, 4.7, 0.0), vec3(2.35 * s, 3.0, 0.1), 0.6, 0.42, 7).ror(vec3(2.35 * s, 3.1, 0.1), vec3(2.4 * s, 1.5, 0.5), 0.5, 0.66, 7); b.f(sten).klot(vec3(2.4 * s, 1.25, 0.55), vec3(0.72, 0.62, 0.72), 1, 0.12).klot(vec3(1.95 * s, 4.95, 0.0), vec3(0.85, 0.6, 0.8), 1, 0.15); b.f(glo).mask(GLOD).hjul(vec3(2.35 * s, 2.6, 0.2), 0.62, 0.08, 0.1, 8); }
    b.kropp(); b.f(kropp).klot(vec3(0.0, 3.5, 0.0), vec3(1.85, 1.95, 1.35), 2, 0.07); b.f(sten).tapp(vec3(0.0, 3.3, 0.6), (1.1, 0.75), (1.55, 0.85), 1.5);
    b.f(glo).mask(GLOD).klot(vec3(0.0, 3.95, 1.4), vec3(0.45, 0.55, 0.25), 1, 0.05); for k in 0..4 { let a = k as f32 * 1.57 + 0.78; b.med(M4::flytt(vec3(a.cos() * 0.85, 3.95 + a.sin() * 0.75, 1.42)).mul(&M4::rz(a)), |b| { b.lada(Vec3::ZERO, 0.42, 0.04, 0.05); }); }
    b.ben(5, vec3(0.0, 5.1, 0.4), UTAN); b.f(sten).klot(vec3(0.0, 5.45, 0.6), vec3(0.72, 0.68, 0.72), 1, 0.08); b.f(kropp).tapp(vec3(0.0, 4.95, 0.95), (0.42, 0.25), (0.5, 0.3), 0.35); ogon(b, 5.55, 1.22, 0.28, 0.12, glo);
    match sort {
        Sort::Slaggfadern => { b.f(sten); for s in [-1.0f32, 1.0] { b.ror(vec3(0.5 * s, 5.8, 0.4), vec3(1.5 * s, 6.3, 0.9), 0.28, 0.16, 6).ror(vec3(1.5 * s, 6.3, 0.9), vec3(1.6 * s, 7.0, 1.4), 0.17, 0.0, 6); } b.kropp(); for k in 0..3 { b.f(sten).kon(vec3(-0.7 + 0.7 * k as f32, 5.0, -0.9), 0.32, 0.24, 1.1 + 0.4 * (k % 2) as f32, 7); b.f(glo).mask(GLOD).kon(vec3(-0.7 + 0.7 * k as f32, 6.0 + 0.4 * (k % 2) as f32, -0.9), 0.2, 0.2, 0.13, 7); } }
        Sort::Gnistmodern => { b.f(sten); for k in 0..7 { let a = (k as f32 - 3.0) * 0.38; b.ror(vec3(a.sin() * 0.6, 5.9, 0.3), vec3(a.sin() * 1.9, 6.0 + a.cos() * 1.7, 0.0), 0.13, 0.05, 5); } for k in 0..7 { let a = (k as f32 - 3.0) * 0.38; b.f(glo).mask(GLOD).klot(vec3(a.sin() * 1.9, 6.0 + a.cos() * 1.7, 0.0), Vec3::splat(0.17), 1, 0.0); } }
        Sort::Isfadern => { b.f(0xe4f6ff); for k in 0..7 { let a = (k as f32 - 3.0) * 0.33; b.ror(vec3(a.sin() * 0.6, 5.9, 0.5), vec3(a.sin() * 1.3, 6.6 + a.cos() * (0.5 + 0.4 * (k % 2) as f32), 0.4), 0.2, 0.0, 4); } for k in 0..6 { b.ror(vec3(-0.4 + 0.16 * k as f32, 5.05, 1.1), vec3(-0.45 + 0.18 * k as f32, 4.2 - 0.3 * (k % 2) as f32, 1.35), 0.12, 0.0, 4); } b.kropp(); for k in 0..5 { b.f(0xcdeeff).ror(vec3(-1.2 + 0.6 * k as f32, 4.8, -0.8), vec3(-1.7 + 0.85 * k as f32, 6.2, -1.5), 0.3, 0.0, 5); } }
        _ => { b.f(glo).mask(GLOD); for k in 0..9 { let a = (k as f32 - 4.0) * 0.32; b.ror(vec3(a.sin() * 0.6, 5.9, 0.35), vec3(a.sin() * 1.1, 6.5 + a.cos() * 0.6 + 0.3 * (k % 2) as f32, -0.2), 0.2, 0.0, 4); } b.kropp(); for k in 0..5 { b.ror(vec3(-1.0 + 0.5 * k as f32, 4.9, -0.9), vec3(-1.4 + 0.7 * k as f32, 5.9 + 0.4 * (k % 2) as f32, -1.4), 0.26, 0.0, 4); } }
    }
}
/// Urandan: världens första andetag, fången i sten. Mossig, sorgsen, enorm.
fn urandan(b: &mut B) {
    let (sten, mossa, ljus) = (0x5d6470, 0x5f7a58, 0x8e96a3);
    for (i, s) in [(1, -1.0f32), (2, 1.0)] { b.ben(i, vec3(2.0 * s, 4.6, 0.0), 2.5); b.f(sten).ror(vec3(1.9 * s, 5.0, 0.0), vec3(2.2 * s, 0.8, 0.2), 1.35, 1.1, 8); b.f(ljus).tapp(vec3(2.2 * s, 0.0, 0.7), (1.35, 1.9), (0.95, 1.1), 1.1); b.f(mossa).klot(vec3(2.1 * s, 2.7, 0.9), vec3(0.9, 0.9, 0.6), 1, 0.15); }
    for (i, s) in [(3, -1.0f32), (4, 1.0)] { b.ben(i, vec3(4.0 * s, 9.6, 0.0), 6.2); b.f(sten).ror(vec3(3.6 * s, 9.9, 0.0), vec3(4.9 * s, 6.2, 0.4), 1.25, 0.95, 8).ror(vec3(4.9 * s, 6.4, 0.4), vec3(5.1 * s, 3.0, 1.3), 1.05, 1.35, 8); b.f(ljus).klot(vec3(5.1 * s, 2.5, 1.5), vec3(1.5, 1.3, 1.5), 1, 0.1); b.f(mossa).klot(vec3(4.1 * s, 10.5, -0.1), vec3(1.7, 1.0, 1.6), 1, 0.14); }
    b.kropp(); b.f(sten).klot(vec3(0.0, 7.6, 0.0), vec3(3.9, 4.0, 2.8), 2, 0.07); b.f(ljus).klot(vec3(0.0, 7.0, 1.3), vec3(2.5, 2.8, 1.9), 2, 0.05); b.f(mossa).klot(vec3(0.0, 9.9, -1.5), vec3(3.2, 1.8, 1.8), 1, 0.13);
    // Bandet som stryper andetaget
    b.f(0x2b2535).med(M4::flytt(vec3(0.0, 10.6, 0.5)).mul(&M4::rx(1.3)), |b| { b.hjul(Vec3::ZERO, 2.3, 0.5, 0.35, 12); });
    b.f(0x7fe8d8).mask(GLOD).klot(vec3(0.0, 7.6, 2.75), vec3(0.9, 1.3, 0.5), 1, 0.05); for k in 0..6 { let a = k as f32 * 1.047; b.med(M4::flytt(vec3(a.cos() * 1.6, 7.6 + a.sin() * 1.9, 2.75)).mul(&M4::rz(a)), |b| { b.lada(Vec3::ZERO, 0.55, 0.06, 0.08); }); }
    b.ben(5, vec3(0.0, 11.0, 0.6), UTAN); b.f(ljus).klot(vec3(0.0, 12.1, 1.2), vec3(1.6, 1.5, 1.6), 2, 0.06); b.f(sten).tapp(vec3(0.0, 12.6, 2.1), (1.35, 0.5), (1.1, 0.4), 0.4).tapp(vec3(0.0, 11.0, 1.9), (0.95, 0.6), (1.1, 0.7), 0.6); ogon(b, 12.25, 2.6, 0.62, 0.24, 0x7fe8d8);
    b.f(mossa).klot(vec3(0.0, 13.3, 0.8), vec3(1.4, 0.5, 1.3), 1, 0.2); b.f(0x6b4a35); for s in [-1.0f32, 1.0] { b.ror(vec3(0.9 * s, 13.0, 0.8), vec3(2.3 * s, 14.4, 0.3), 0.3, 0.17, 6).ror(vec3(2.3 * s, 14.4, 0.3), vec3(2.5 * s, 15.9, 0.7), 0.17, 0.0, 5).ror(vec3(2.0 * s, 14.1, 0.4), vec3(3.2 * s, 14.5, 1.1), 0.13, 0.0, 5); }
}

pub fn varelse(s: Sort) -> Nat {
    let mut b = B::ny();
    match s {
        Sort::Kvaving | Sort::Blasare | Sort::Skuggvakt | Sort::Stralare | Sort::Buse => kvav(&mut b, 1.0, s),
        Sort::Slaggfadern | Sort::Gnistmodern | Sort::Isfadern | Sort::Glodfodd => boss(&mut b, s),
        Sort::Urandan => urandan(&mut b),
        Sort::Ragbock | Sort::Jattebock => {
            let k = if s == Sort::Jattebock { 2.05 } else { 1.0 };
            let (pals, buk, horn) = if s == Sort::Jattebock { (0x6b5648, 0x9c8672, 0xe0d2b0) } else { (0xc9a45c, 0xf0dcae, 0x6b4a35) };
            b.med(M4 { x: Vec3::X * k, y: Vec3::Y * k, z: Vec3::Z * k, o: Vec3::ZERO }, |b| {
                fyrben(b, pals, 0x33281f, 0.85, 0.2, 0.48, -0.5, 0.085);
                b.kropp(); b.f(pals).klot(vec3(0.0, 1.14, -0.32), vec3(0.33, 0.34, 0.5), 1, 0.04).klot(vec3(0.0, 1.2, 0.3), vec3(0.32, 0.39, 0.46), 1, 0.05); b.f(buk).klot(vec3(0.0, 1.04, 0.1), vec3(0.27, 0.28, 0.62), 1, 0.02);
                b.f(buk); for i in 0..5 { b.ror(vec3(0.0, 1.42, 0.45 - i as f32 * 0.17), vec3(0.0, 1.62, 0.3 - i as f32 * 0.18), 0.09, 0.0, 4); }
                b.f(0x8a3f2c).tapp(vec3(0.0, 1.42, -0.12), (0.2, 0.24), (0.17, 0.22), 0.08).tapp(vec3(0.0, 1.0, -0.12), (0.34, 0.04), (0.34, 0.04), 0.44);
                b.ben(5, vec3(0.0, 1.38, 0.55), UTAN); b.f(pals).ror(vec3(0.0, 1.25, 0.5), vec3(0.0, 1.74, 0.88), 0.21, 0.13, 7).klot(vec3(0.0, 1.8, 0.96), vec3(0.14, 0.15, 0.2), 1, 0.0).ror(vec3(0.0, 1.78, 1.05), vec3(0.0, 1.68, 1.32), 0.11, 0.075, 6); b.f(0x33281f).klot(vec3(0.0, 1.69, 1.34), vec3(0.06, 0.05, 0.04), 0, 0.0); b.f(buk).ror(vec3(0.0, 1.62, 1.18), vec3(0.0, 1.4, 1.14), 0.05, 0.0, 5);
                for s in [-1.0f32, 1.0] { b.f(0x1f1a16).klot(vec3(0.115 * s, 1.84, 1.06), Vec3::splat(0.028), 1, 0.0); b.f(horn).ror(vec3(0.07 * s, 1.92, 0.92), vec3(0.26 * s, 2.24, 0.74), 0.05, 0.042, 6).ror(vec3(0.26 * s, 2.24, 0.74), vec3(0.36 * s, 2.3, 0.44), 0.042, 0.026, 6).ror(vec3(0.36 * s, 2.3, 0.44), vec3(0.42 * s, 2.13, 0.3), 0.026, 0.0, 5); b.f(pals).ror(vec3(0.12 * s, 1.88, 0.88), vec3(0.32 * s, 1.84, 0.8), 0.05, 0.0, 4); }
                b.ben(6, vec3(0.0, 1.3, -0.8), UTAN); b.f(buk).ror(vec3(0.0, 1.3, -0.76), vec3(0.0, 1.05, -1.02), 0.08, 0.02, 5);
            });
        }
        Sort::Stenbagge => {
            for (i, x, z) in [(7, -0.8, 0.6), (8, 0.8, 0.6), (9, -0.8, -0.6), (10, 0.8, -0.6)] { b.ben(i, vec3(x, 0.8, z), 0.4); b.f(0x3a2c2a).ror(vec3(x * 0.8, 0.75, z), vec3(x * 1.4, 0.95, z * 1.1), 0.13, 0.11, 6).ror(vec3(x * 1.4, 0.95, z * 1.1), vec3(x * 1.55, 0.0, z * 1.15), 0.12, 0.05, 6); }
            b.kropp(); b.f(0x7a4a36).klot(vec3(0.0, 0.95, -0.1), vec3(1.0, 0.72, 1.25), 2, 0.06); b.f(0x9b6a4c).tapp(vec3(0.0, 1.45, -0.15), (0.6, 0.75), (0.35, 0.45), 0.2); b.f(0x5a3428); for i in 0..4 { b.ror(vec3(0.0, 1.5, 0.5 - i as f32 * 0.35), vec3(0.0, 1.75, 0.35 - i as f32 * 0.38), 0.14, 0.0, 5); } b.f(0xff8a3c).mask(GLOD); for i in 0..3 { b.lada(vec3(0.0, 1.05 + 0.02 * i as f32, -1.2 - 0.02 * i as f32 + i as f32 * 0.02), 0.5 - 0.12 * i as f32, 0.02, 0.08); }
            b.ben(5, vec3(0.0, 0.9, 1.0), UTAN); b.f(0x5a3428).klot(vec3(0.0, 0.85, 1.25), vec3(0.45, 0.36, 0.42), 1, 0.05); b.f(0xd8c8a0).ror(vec3(0.0, 1.0, 1.5), vec3(0.0, 1.65, 2.0), 0.16, 0.0, 6); for s in [-1.0f32, 1.0] { b.ror(vec3(0.25 * s, 0.7, 1.55), vec3(0.1 * s, 0.65, 2.0), 0.08, 0.0, 5); b.f(0x1f1a16).klot(vec3(0.3 * s, 0.98, 1.5), Vec3::splat(0.06), 1, 0.0); b.f(0xd8c8a0); }
        }
        Sort::Flotare => {
            b.kropp(); b.f(0x3f8f8a).klot(vec3(0.0, 0.75, 0.0), vec3(1.05, 0.55, 1.35), 2, 0.04); b.f(0xe8d8b0).klot(vec3(0.0, 0.55, 0.05), vec3(0.95, 0.4, 1.25), 1, 0.02); b.f(0x6fb58a); for (x, z) in [(-0.4, 0.3), (0.45, 0.1), (0.0, -0.6), (-0.3, -0.3)] { b.klot(vec3(x, 1.2, z), vec3(0.22, 0.08, 0.22), 0, 0.1); } b.f(0xf2a8c0).klot(vec3(0.45, 1.3, 0.1), vec3(0.1, 0.1, 0.1), 0, 0.2);
            for (i, x, z) in [(7, -0.95, 0.75), (8, 0.95, 0.75), (9, -0.9, -0.75), (10, 0.9, -0.75)] { b.ben(i, vec3(x, 0.5, z), UTAN); b.f(0x357a78).ror(vec3(x * 0.8, 0.5, z), vec3(x * 1.45, 0.1, z * 1.05), 0.22, 0.12, 6).tapp(vec3(x * 1.5, 0.0, z * 1.1), (0.24, 0.26), (0.14, 0.12), 0.1); }
            b.ben(5, vec3(0.0, 0.8, 1.2), UTAN); b.f(0x3f8f8a).ror(vec3(0.0, 0.75, 1.1), vec3(0.0, 1.3, 1.65), 0.28, 0.2, 7).klot(vec3(0.0, 1.42, 1.8), vec3(0.3, 0.25, 0.38), 1, 0.0); for s in [-1.0f32, 1.0] { b.f(0xf5f0e0).klot(vec3(0.22 * s, 1.58, 1.88), Vec3::splat(0.09), 1, 0.0); b.f(0x1f1a16).klot(vec3(0.27 * s, 1.59, 1.93), Vec3::splat(0.05), 1, 0.0); }
        }
        Sort::Vindlopare => {
            for (i, s) in [(1, -1.0f32), (2, 1.0)] { b.ben(i, vec3(0.2 * s, 1.2, -0.05), 0.62); b.f(0xd8e4ee).ror(vec3(0.2 * s, 1.3, -0.05), vec3(0.2 * s, 0.62, -0.02), 0.16, 0.07, 6); b.f(0x4a5a72).ror(vec3(0.2 * s, 0.64, -0.02), vec3(0.2 * s, 0.05, 0.0), 0.055, 0.045, 5); for k in -1..2 { b.ror(vec3(0.2 * s, 0.05, 0.0), vec3((0.2 + 0.09 * k as f32) * s, 0.0, 0.24), 0.04, 0.01, 4); } }
            b.kropp(); b.f(0xeef4fa).klot(vec3(0.0, 1.5, -0.08), vec3(0.36, 0.36, 0.58), 2, 0.04); b.f(0x7fa8d8).tapp(vec3(0.0, 1.82, -0.1), (0.17, 0.24), (0.14, 0.2), 0.06);
            for (i, s) in [(11, -1.0f32), (12, 1.0)] { b.ben(i, vec3(0.32 * s, 1.6, 0.15), UTAN); for k in 0..4 { b.f([0xcfdcec, 0xa8c4e4, 0x7fa8d8, 0x5a86bc][k]); let z = 0.2 - k as f32 * 0.2; b.duk(vec3(0.32 * s, 1.65 - k as f32 * 0.03, z), vec3(0.4 * s, 1.3 - k as f32 * 0.02, z - 0.1), vec3(0.46 * s, 1.25, z - 0.42), vec3(0.34 * s, 1.6 - k as f32 * 0.03, z - 0.28)); } }
            b.ben(5, vec3(0.0, 1.65, 0.4), UTAN); b.f(0xeef4fa).ror(vec3(0.0, 1.58, 0.36), vec3(0.0, 2.25, 0.62), 0.17, 0.09, 7).klot(vec3(0.0, 2.36, 0.68), vec3(0.14, 0.14, 0.19), 1, 0.0); b.f(0xe8a040).ror(vec3(0.0, 2.34, 0.82), vec3(0.0, 2.24, 1.14), 0.07, 0.0, 5); b.f(0x4a78b8); for k in 0..4 { b.ror(vec3(0.0, 2.44 - k as f32 * 0.08, 0.6 - k as f32 * 0.03), vec3(0.0, 2.72 - k as f32 * 0.14, 0.3 - k as f32 * 0.05), 0.045, 0.0, 4); } for s in [-1.0f32, 1.0] { b.f(0x1f1a16).klot(vec3(0.12 * s, 2.4, 0.76), Vec3::splat(0.026), 1, 0.0); }
            b.ben(6, vec3(0.0, 1.55, -0.6), UTAN); for k in -2..3 { b.f(if k % 2 == 0 { 0x7fa8d8 } else { 0xcfdcec }).duk(vec3(-0.04, 1.58, -0.55), vec3(0.04, 1.58, -0.55), vec3(0.07 + 0.14 * k as f32, 1.35 + 0.1 * (k as f32).abs(), -1.45), vec3(-0.07 + 0.14 * k as f32, 1.35, -1.45)); }
        }
        Sort::Stenrygg => {
            fyrben(&mut b, 0x6a645c, 0x4a453f, 2.6, 1.7, 1.9, -1.9, 0.62);
            b.kropp(); b.f(0x7a736a).klot(vec3(0.0, 3.9, 0.0), vec3(2.6, 1.9, 3.3), 2, 0.09); b.f(0x8f887c); for (x, z, h) in [(0.0, 1.6, 1.6), (-0.9, 0.4, 1.9), (0.9, 0.2, 1.7), (0.0, -0.8, 2.2), (-0.6, -1.9, 1.5), (0.8, -1.7, 1.4)] { b.ror(vec3(x, 5.0, z), vec3(x * 1.5, 5.2 + h, z - 0.4), 0.75, 0.25, 6); } b.f(0x6f9a58).klot(vec3(0.0, 5.6, -0.3), vec3(1.7, 0.5, 1.9), 1, 0.16).klot(vec3(-1.4, 5.1, 1.0), vec3(0.8, 0.4, 0.9), 1, 0.2); b.f(0x6b4a35).ror(vec3(0.4, 5.9, 0.3), vec3(0.5, 7.4, 0.2), 0.14, 0.09, 5); b.f(0x86b65c).klot(vec3(0.5, 7.9, 0.2), vec3(0.8, 0.7, 0.8), 1, 0.15);
            b.ben(5, vec3(0.0, 3.8, 2.9), UTAN); b.f(0x6a645c).klot(vec3(0.0, 3.6, 3.7), vec3(1.05, 0.95, 1.25), 1, 0.08); b.f(0x8f887c).tapp(vec3(0.0, 4.2, 3.7), (0.9, 0.9), (0.5, 0.6), 0.5); ogon(&mut b, 3.8, 4.65, 0.55, 0.13, 0xffe08a);
            b.ben(6, vec3(0.0, 3.5, -3.0), UTAN); b.f(0x6a645c).ror(vec3(0.0, 3.5, -2.8), vec3(0.0, 2.2, -5.0), 0.7, 0.2, 7);
        }
        Sort::Sandval => {
            b.kropp(); b.f(0x8a7a6c).klot(vec3(0.0, 1.2, 0.0), vec3(1.7, 1.25, 3.2), 2, 0.04); b.f(0xd8c4a4).klot(vec3(0.0, 0.8, 0.5), vec3(1.4, 0.95, 2.7), 1, 0.02); b.f(0x6a5a50); for k in 0..6 { b.ror(vec3(0.0, 2.3 - (k as f32 - 2.0).abs() * 0.1, 1.6 - k as f32 * 0.7), vec3(0.0, 2.9 - (k as f32 - 2.0).abs() * 0.15, 1.1 - k as f32 * 0.75), 0.28, 0.0, 5); }
            for (i, s) in [(11, -1.0f32), (12, 1.0)] { b.ben(i, vec3(1.4 * s, 0.9, 0.8), UTAN); b.f(0x7a6a5e).duk(vec3(1.3 * s, 0.95, 1.2), vec3(1.3 * s, 0.9, 0.1), vec3(3.0 * s, 0.5, -0.9), vec3(2.8 * s, 0.6, -0.2)); }
            b.ben(6, vec3(0.0, 1.2, -2.8), UTAN); b.f(0x8a7a6c).ror(vec3(0.0, 1.2, -2.7), vec3(0.0, 1.4, -4.6), 0.75, 0.25, 7); for s in [-1.0f32, 1.0] { b.f(0x6a5a50).duk(vec3(0.0, 1.45, -4.3), vec3(0.0, 1.35, -4.8), vec3(1.5 * s, 1.7, -5.6), vec3(1.3 * s, 1.75, -5.0)); }
            b.ben(5, vec3(0.0, 1.0, 2.4), UTAN); b.f(0x4a3c34).tapp(vec3(0.0, 0.75, 2.75), (1.0, 0.35), (1.0, 0.35), 0.08); for s in [-1.0f32, 1.0] { b.f(0xf0c060).klot(vec3(1.2 * s, 1.45, 2.0), Vec3::splat(0.13), 1, 0.0); }
        }
        Sort::IsKnut => { b.kropp(); b.f(0xa8e0ff); for (x, z, h, r) in [(0.0, 0.0, 2.6, 0.62), (0.6, 0.3, 1.7, 0.4), (-0.6, 0.2, 1.9, 0.42), (0.1, -0.6, 1.5, 0.4), (0.2, 0.65, 1.2, 0.32)] { b.ror(vec3(x, 0.0, z), vec3(x * 1.4, h * 0.75, z * 1.4), r, r * 0.85, 6).ror(vec3(x * 1.4, h * 0.75, z * 1.4), vec3(x * 1.6, h, z * 1.6), r * 0.85, 0.0, 6); } b.f(0x3ff0ff).mask(GLOD).klot(vec3(0.0, 1.3, 0.62), vec3(0.22, 0.3, 0.12), 1, 0.0); }
        Sort::GlodKnut => { b.kropp(); b.f(0x3a2c2a).kon(Vec3::ZERO, 1.05, 0.85, 0.7, 9).kon(vec3(0.0, 0.7, 0.0), 0.75, 1.0, 0.7, 9); b.f(0xff7a1e).mask(GLOD).klot(vec3(0.0, 1.55, 0.0), vec3(0.78, 0.6, 0.78), 1, 0.15); for k in 0..6 { let a = k as f32 * 1.05; b.ror(vec3(a.cos() * 0.4, 1.7, a.sin() * 0.4), vec3(a.cos() * 0.55, 2.5 + 0.3 * (k % 2) as f32, a.sin() * 0.55), 0.24, 0.0, 5); } }
        Sort::SlaggKnut => { b.kropp(); b.f(0x40302c).klot(vec3(0.0, 1.1, 0.0), vec3(1.15, 1.25, 1.15), 2, 0.13); b.f(0xff4a1a).mask(GLOD); for k in 0..7 { let a = k as f32 * 0.9; b.med(M4::ry(a).mul(&M4::flytt(vec3(0.0, 0.6 + 0.2 * (k % 5) as f32, 1.1))).mul(&M4::rz(a * 1.7)), |b| { b.lada(Vec3::ZERO, 0.42, 0.045, 0.06); }); } }
        Sort::GnistKnut => { b.kropp(); b.f(0x5a5a78).kon(Vec3::ZERO, 0.95, 0.6, 0.6, 8).kon(vec3(0.0, 0.6, 0.0), 0.3, 0.26, 1.0, 8); b.ben(13, vec3(0.0, 1.8, 0.0), UTAN); b.f(0xd8b25a).hjul(vec3(0.0, 1.9, 0.0), 0.95, 0.12, 0.07, 12); b.med(M4::flytt(vec3(0.0, 1.9, 0.0)).mul(&M4::ry(1.57)), |b| { b.hjul(Vec3::ZERO, 0.75, 0.1, 0.06, 12); }); b.f(0xc08bff).mask(GLOD).klot(vec3(0.0, 1.9, 0.0), Vec3::splat(0.36), 1, 0.0); }
        Sort::Dorr => { b.kropp(); b.f(0x6f6a78).tapp(Vec3::ZERO, (1.5, 0.55), (1.5, 0.5), 5.6); b.f(0x8d8796).lada(vec3(0.0, 2.8, 0.55), 1.2, 2.3, 0.08); b.f(0x7fe8d8).mask(GLOD); b.vid(vec3(0.0, 3.2, 0.66), |b| { b.hjul(Vec3::ZERO, 0.75, 0.1, 0.04, 14); b.hjul(Vec3::ZERO, 0.4, 0.08, 0.04, 10); }); b.vid(vec3(0.0, 3.2, -0.58), |b| { b.hjul(Vec3::ZERO, 0.75, 0.1, 0.04, 14); }); b.lada(vec3(0.0, 1.5, 0.64), 0.04, 0.9, 0.04); }
        Sort::Ranka => { b.kropp(); for k in 0..7 { let x = -1.4 + k as f32 * 0.46; b.f(if k % 2 == 0 { 0x5b4470 } else { 0x47603c }); let mut p = vec3(x, 0.0, 0.0); for j in 0..5 { let q = vec3(x + ((j * 3 + k) as f32 * 1.7).sin() * 0.5, (j + 1) as f32 * 0.95, ((j * 5 + k) as f32 * 1.3).cos() * 0.35); b.ror(p, q, 0.2 - j as f32 * 0.02, 0.18 - j as f32 * 0.025, 5); if j % 2 == 0 { b.ror(q, q + vec3(0.2, 0.1, 0.45), 0.07, 0.0, 4); } p = q; } } b.f(0xb87be0).mask(GLOD); for k in 0..4 { b.klot(vec3(-1.0 + k as f32 * 0.7, 1.4 + (k % 2) as f32 * 1.6, 0.35), Vec3::splat(0.14), 0, 0.1); } }
        Sort::Kista => { b.kropp(); b.f(0x7a4a2c).lada(vec3(0.0, 0.3, 0.0), 0.62, 0.3, 0.4); b.f(0xe0b84c).lada(vec3(0.0, 0.58, 0.0), 0.65, 0.04, 0.43).lada(vec3(-0.45, 0.4, 0.0), 0.05, 0.42, 0.44).lada(vec3(0.45, 0.4, 0.0), 0.05, 0.42, 0.44); b.f(0x8a5634).med(M4::flytt(vec3(0.0, 0.6, 0.0)).mul(&M4::rz(1.5708)), |b| { b.ror(vec3(0.0, -0.6, 0.0), vec3(0.0, 0.6, 0.0), 0.38, 0.38, 10); }); b.f(0x7fe8d8).mask(GLOD).klot(vec3(0.0, 0.6, 0.44), vec3(0.1, 0.12, 0.06), 1, 0.0); }
        Sort::Fro => { b.ben(15, vec3(0.0, 0.7, 0.0), UTAN); b.f(0xc8fff0).mask(GLOD).klot(vec3(0.0, 0.75, 0.0), vec3(0.2, 0.27, 0.2), 1, 0.0); b.f(0xeafff8); for k in 0..5 { let a = k as f32 * 1.257; b.duk(vec3(a.cos() * 0.12, 0.9, a.sin() * 0.12), vec3(a.cos() * 0.35 - a.sin() * 0.1, 1.15, a.sin() * 0.35 + a.cos() * 0.1), vec3(a.cos() * 0.5, 1.35, a.sin() * 0.5), vec3(a.cos() * 0.35 + a.sin() * 0.1, 1.15, a.sin() * 0.35 - a.cos() * 0.1)); } }
        Sort::Vagn => { b.kropp(); b.f(0x8a5a36).lada(vec3(0.0, 0.95, 0.0), 0.95, 0.12, 1.6).lada(vec3(-0.92, 1.3, 0.0), 0.05, 0.3, 1.6).lada(vec3(0.92, 1.3, 0.0), 0.05, 0.3, 1.6); b.f(0xffffff).mask(TYG); for i in 0..6 { let q = |k: usize, z: f32| { let a = k as f32 / 6.0 * 3.1416; vec3(a.cos() * 0.98, 1.55 + a.sin() * 1.0, z) }; b.duk(q(i, 1.35), q(i + 1, 1.35), q(i + 1, -1.45), q(i, -1.45)); } for (x, z) in [(-1.05, 1.0), (1.05, 1.0), (-1.05, -1.0), (1.05, -1.0)] { b.f(0x4a3020).med(M4::flytt(vec3(x, 0.6, z)).mul(&M4::ry(1.5708)), |b| { b.hjul(Vec3::ZERO, 0.6, 0.12, 0.07, 12); b.lada(Vec3::ZERO, 0.55, 0.05, 0.03); b.lada(Vec3::ZERO, 0.05, 0.55, 0.03); }); } b.f(0xd8b25a).klot(vec3(0.3, 1.35, 1.2), Vec3::splat(0.28), 1, 0.05); b.f(0x9c5b3b).lada(vec3(-0.35, 1.35, 1.1), 0.28, 0.28, 0.28); b.f(0x6b4a35).ror(vec3(-0.35, 0.9, 1.5), vec3(-0.35, 0.8, 2.9), 0.05, 0.05, 5).ror(vec3(0.35, 0.9, 1.5), vec3(0.35, 0.8, 2.9), 0.05, 0.05, 5); }
        Sort::Byggmur | Sort::Byggport => { b.kropp(); for k in 0..7 { let x = -1.72 + k as f32 * 0.575; if s == Sort::Byggport && (2..5).contains(&k) { continue; } b.f(if k % 2 == 0 { 0x8a5f3c } else { 0x7a5234 }).kon(vec3(x, -0.4, 0.0), 0.29, 0.27, 3.9, 7).kon(vec3(x, 3.5, 0.0), 0.27, 0.0, 0.6, 7); } b.f(0x5a3d2b).lada(vec3(0.0, 2.9, 0.26), 2.0, 0.12, 0.08).lada(vec3(0.0, 2.9, -0.26), 2.0, 0.12, 0.08); if s == Sort::Byggmur { b.lada(vec3(0.0, 1.1, 0.26), 2.0, 0.12, 0.08); } else { b.f(0xffffff).mask(TYG).lada(vec3(0.0, 1.3, 0.0), 0.8, 1.4, 0.1); b.f(0xd8b25a).hjul(vec3(0.0, 1.5, 0.13), 0.35, 0.06, 0.03, 10); } }
        Sort::Byggtorn => { b.kropp(); b.f(0x7a5234); for (x, z) in [(-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2)] { b.ror(vec3(x * 1.15, -0.4, z * 1.15), vec3(x, 6.4, z), 0.2, 0.16, 6); } for k in 0..2 { let y = 1.8 + 2.2 * k as f32; b.lada(vec3(0.0, y, 1.3), 1.4, 0.09, 0.06).lada(vec3(0.0, y, -1.3), 1.4, 0.09, 0.06).lada(vec3(1.3, y, 0.0), 0.06, 0.09, 1.4).lada(vec3(-1.3, y, 0.0), 0.06, 0.09, 1.4); } b.f(0x8a5f3c).lada(vec3(0.0, 6.0, 0.0), 1.75, 0.12, 1.75); for (x, z, a, c) in [(0.0, 1.7, 1.7, 0.06), (0.0, -1.7, 1.7, 0.06), (1.7, 0.0, 0.06, 1.7), (-1.7, 0.0, 0.06, 1.7)] { b.lada(vec3(x, 6.45, z), a, 0.35, c); } b.f(0xffffff).mask(TYG).kon(vec3(0.0, 7.6, 0.0), 2.3, 0.0, 1.5, 4); b.f(0x5a3d2b); for (x, z) in [(-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2)] { b.ror(vec3(x, 6.0, z), vec3(x, 7.7, z), 0.1, 0.1, 5); } }
        Sort::Byggsmedja => b.nat = objekt(Objekt::Smedja, 1),
        Sort::Hjartsten => { b.kropp(); b.f(0x77717f).kon(Vec3::ZERO, 1.5, 1.3, 0.35, 8).kon(vec3(0.0, 0.35, 0.0), 1.1, 0.95, 0.3, 8); b.f(0x8d8796).tapp(vec3(0.0, 0.6, 0.0), (0.55, 0.4), (0.4, 0.3), 2.3); b.f(0xffffff).mask(TYG).lada(vec3(0.0, 1.5, 0.4), 0.25, 0.55, 0.03); b.ben(13, vec3(0.0, 3.4, 0.0), UTAN); b.f(0x7fe8d8).mask(GLOD).klot(vec3(0.0, 3.5, 0.0), vec3(0.32, 0.45, 0.32), 0, 0.0); }
        _ => return manniska(0, 0),
    }
    b.nat
}

#[test]
fn vindgaller_ligger_lagt_och_bar_bade_nara_och_pa_hall() {
    for detalj in [0, 1] {
        let nat = objekt(Objekt::Andhal, detalj);
        assert!(nat.p.iter().all(|p| p.is_finite() && p.y * 1.2 < 0.2));
        assert!(nat.p.iter().any(|p| p.y > 0.13));
        assert!(nat.uv.iter().any(|uv| uv[1] == crate::kit::BRONS));
        assert!(nat.p.len() / 3 <= 1100, "{} trianglar", nat.p.len() / 3);
    }
}

/// Byns galler över ett andhål: smidda bronsstänger i en krans av huggen kalksten.
/// Marken har inget hål, så schaktets djup målas strax ovanför gräset.
/// Högsta punkten är 0,155 m, alltså under 0,19 m även i skala 1,2.
fn vindgaller(b: &mut B, nara: bool) {
    use crate::kit::BRONS;
    use karna::brus::hash;
    use std::f32::consts::{FRAC_PI_2, TAU};
    const VARV: usize = 20;
    let p = |a: f32, r: f32, y: f32| vec3(a.cos() * r, y, a.sin() * r);
    let v = |k: usize| (k % VARV) as f32 * TAU / VARV as f32;

    // Schaktet mörknar mot en punkt vid sidan av mitten.
    let start = b.nat.p.len();
    b.f(0x5a4632).ton = 0.0;
    for k in 0..VARV {
        b.tri(vec3(0.3, 0.055, -0.2), p(v(k + 1), 2.16, 0.055), p(v(k), 2.16, 0.055));
    }
    for f in b.nat.f[start..].iter_mut().step_by(3) {
        for c in &mut f[..3] { *c *= 0.25; }
    }

    // Bruk under stenarna och en ärgad ram som bär stängernas ändar.
    b.ton = 0.07;
    for k in 0..VARV {
        let (a, c) = (v(k), v(k + 1));
        b.f(0x75685a).fyr(p(a, 2.1, 0.07), p(c, 2.1, 0.07), p(c, 2.32, 0.07), p(a, 2.32, 0.07));
        let kulor = [0x66897a, 0x8b6a3c, 0x78998a, 0xa97a3b];
        b.f(kulor[(hash(k as i32, 401) * 4.0) as usize % 4]).mask(BRONS);
        b.fyr(p(a, 1.93, 0.084), p(c, 1.93, 0.084), p(c, 2.16, 0.084), p(a, 2.16, 0.084));
        b.fyr(p(a, 1.93, 0.05), p(c, 1.93, 0.05), p(c, 1.93, 0.084), p(a, 1.93, 0.084));
    }

    // En stång längs x. Små smidesknäckar bryter blänket. Ändarna döljs under stenen,
    // och undersidan syns aldrig.
    let stang = |b: &mut B, z: f32, w: f32, y: f32, kulor: [u32; 3], fro: i32| {
        let halv = (2.12f32 * 2.12 - z * z).sqrt();
        let snitt = [-halv, -halv * (0.3 + 0.35 * hash(fro, 411)), halv * (0.3 + 0.35 * hash(fro, 412)), halv];
        let q = |i: usize, sida: f32, topp: bool| {
            let inre = if i == 1 || i == 2 { 1.0 } else { 0.0 };
            let dy = (hash(fro, 420 + i as i32) - 0.5) * 0.008 * inre;
            let dz = (hash(fro, 430 + i as i32) - 0.5) * 0.02 * inre;
            vec3(snitt[i], if topp { y + dy } else { 0.05 }, z + dz + sida * if topp { w * 0.72 } else { w })
        };
        for i in 0..3 {
            let j = i + 1;
            b.f(kulor[i]).mask(BRONS);
            b.fyr(q(i, 1.0, true), q(j, 1.0, true), q(j, -1.0, true), q(i, -1.0, true));
            b.fyr(q(i, 1.0, false), q(j, 1.0, false), q(j, 1.0, true), q(i, 1.0, true));
            b.fyr(q(j, -1.0, false), q(i, -1.0, false), q(i, -1.0, true), q(j, -1.0, true));
        }
    };
    b.med(M4::ry(0.31), |b| {
        // Bärande stänger ligger lägst, så att inga ovansidor delar plan.
        b.med(M4::ry(FRAC_PI_2), |b| {
            for j in -3..=3 {
                stang(b, j as f32 * 0.55, 0.06, 0.072, [0x587a6b, 0x80603a, 0x668675], 60 + j);
            }
        });
        // Fötter har nött mitten honungsgul. Ärgen sitter kvar mot kanten.
        for i in -7..=7 {
            let bunden = i % 3 == 0;
            let arg = |k: i32| if hash(i, k) < 0.65 { [0x719988, 0x82a38c][(i & 1) as usize] } else { 0xa67a3d };
            let mitt = if bunden { 0xd6a04a } else { [0xc08a40, 0xb47d39][(i & 1) as usize] };
            stang(b, i as f32 * 0.26, if bunden { 0.062 } else { 0.054 }, 0.094, [arg(441), mitt, arg(442)], i);
        }
        // Guldbanden håller ihop var tredje stång med bärarna under.
        if nara {
            b.f(0xe0b557).mask(BRONS);
            for i in [-6, -3, 0, 3, 6] {
                for j in -3i32..=3 {
                    let (x, z) = (j as f32 * 0.55, i as f32 * 0.26);
                    if (i + j) % 2 == 0 && x.hypot(z) < 1.85 {
                        b.tapp(vec3(x, 0.06, z), (0.085, 0.08), (0.07, 0.064), 0.048);
                    }
                }
            }
        }
    });

    // Kransens stenar har olika bredd, höjd och ytterkant. Foten når ned i sluttande mark.
    const STENAR: usize = 15;
    let fog = |k: usize| (k as f32 + (hash((k % STENAR) as i32, 451) - 0.5) * 0.3) * TAU / STENAR as f32;
    for k in 0..STENAR {
        let sl = |n: i32| hash(k as i32, n);
        let (a, c) = (fog(k) + 0.008, fog(k + 1) - 0.008);
        let (ut, h) = (2.45 + 0.1 * sl(452), 0.138 + 0.017 * sl(453));
        let varv = |indrag: f32, y: f32| {
            let (a, c, r0, r1) = (a + indrag * 0.45, c - indrag * 0.45, 2.1 + indrag, ut - indrag * 1.4);
            [p(a, r0, y), p(c, r0, y), p(c, r1, y), p(a, r1, y)]
        };
        let lager = [varv(0.0, -0.3), varv(0.0, h - 0.03), varv(0.035, h)];
        b.f([0xe7d7b5, 0xdac6a1, 0xcfba96, 0xe0ceb0, 0xbeae99][(sl(454) * 5.0) as usize % 5]);
        for par in lager.windows(2) {
            for i in 0..4 {
                let j = (i + 1) % 4;
                b.fyr(par[0][i], par[0][j], par[1][j], par[1][i]);
            }
        }
        let t = lager[2];
        b.fyr(t[0], t[1], t[2], t[3]);
    }
    // Låg naturklippa bryter kransens ytterkant på några ställen.
    if nara {
        for (i, a) in [0.4f32, 1.35, 2.9, 4.15, 5.3].into_iter().enumerate() {
            b.f([0x9a8d7d, 0x867d75][i % 2]).klot(p(a, 2.54, 0.01), vec3(0.23, 0.085, 0.19), 0, 0.15);
        }
    }
}

/// Ting i landskapet. detalj 1 = nära, 0 = på håll.
pub fn objekt(o: Objekt, detalj: u32) -> Nat {
    use Objekt::*;
    let mut b = B::ny();
    let d = detalj;
    b.kropp();
    match o {
        Hydda | Stall | Smedja | Torn if d >= hometowns::FIRST as u32 => hometowns::build(&mut b, o, d),
        Hydda | Stall | Smedja | Torn if d>=4 => hamnhus::bygg(&mut b,o,d),
        Hydda | Stall | Smedja | Torn if d>=2 => luftgard::bygg(&mut b,o,d==3),
        Sten if d>=2 => {
            // Oxidized copper in dark slate. The bright veins distinguish
            // ore from ordinary stone even in shadow.
            b.f(0x58414a).klot(vec3(0.,0.35,0.), vec3(1.09,0.81,0.98),1,0.11);
            for j in 0..5 {
                b.med(M4::ry(j as f32 * std::f32::consts::TAU/5.), |b|{
                    b.f(0x38786c).klot(vec3(0.,0.61,0.81),vec3(0.42,0.35,0.23),0,0.14);
                    b.f(0xf2994d).mask(crate::kit::BRONS)
                        .ror(vec3(-0.19,0.23,1.01),vec3(0.05,0.72,1.03),0.09,0.07,5)
                        .ror(vec3(0.05,0.72,1.03),vec3(-0.21,1.18,0.26),0.07,0.12,5);
                });
            }
        }
        // Öarnas fällbara träd. Samma instans och rot i båda detaljgraderna.
        Lov if d >= 2 => {
            use karna::brus::hash;
            // Tvärsnitten följer böjen hela vägen ut till nästa klyka.
            fn gren(b: &mut B, vag: &[(Vec3, f32)], n: usize) {
                let mut forra = vec![Vec3::ZERO; n];
                let mut axel = Vec3::X;
                for (i, &(mitt, r)) in vag.iter().enumerate() {
                    let fram = vag[(i + 1).min(vag.len() - 1)].0;
                    let bak = vag[i.saturating_sub(1)].0;
                    let t = (fram - bak).normalize_or(Vec3::Y);
                    let sida = t.cross(axel).normalize_or(Vec3::Z);
                    axel = sida.cross(t);
                    let ring: Vec<_> = (0..n).map(|k| {
                        let a = std::f32::consts::TAU * k as f32 / n as f32 + 0.17 * i as f32;
                        let v = axel * a.cos() + sida * a.sin();
                        mitt + v * (r * (1.0 + 0.085 * (a * 5.0).sin()))
                    }).collect();
                    if i > 0 {
                        for k in 0..n {
                            let j = (k + 1) % n;
                            b.f([0x704739, 0x86593f, 0x614039, 0x785041][k % 4]);
                            b.fyr(forra[k], forra[j], ring[j], ring[k]);
                        }
                    }
                    forra = ring;
                }
            }

            fn krona(b: &mut B, p: Vec3, fro: i32, nara: bool) {
                let antal = if nara { 10 } else { 4 };
                let kant: &[f32] = if nara { &[0.76, 0.96, 1.0, 0.80, 1.0, 0.93, 0.74] } else { &[0.89, 1.0, 0.88] };
                let toner = [0xbb5c2c, 0xdb7c29, 0xea9628, 0xf6ad32, 0xffc441, 0xffd758, 0xffe379];
                for j in 0..antal {
                    let h = (j as f32 + 0.5) * 2.0 / antal as f32 - 1.0;
                    let a = j as f32 * 2.4 + fro as f32 * 1.73;
                    let r = (1.0 - h * h).sqrt() * (0.32 + 0.31 * hash(fro, j));
                    let q = p + vec3(a.cos() * r, h * 0.39, a.sin() * r);
                    if nara { b.f(0x714939).ror(p, q, 0.022, 0.0, 3); }
                    for k in 0..3 {
                        let v = a + k as f32 * 2.095;
                        let lut = h * 0.69 - 0.24 + 0.71 * (hash(j + k, fro) - 0.5);
                        let ram = M4::ry(-v).mul(&M4::rz(lut)).mul(&M4::rx(0.55 * v.sin()));
                        let langd = if nara { 0.42 + 0.23 * hash(fro + k, j) } else { 0.84 };
                        let kantpunkt = |m: usize| {
                            let u = (m as f32 / (kant.len() - 1) as f32 - 0.5) * 1.58;
                            let veck = 0.14 * u.abs() - 0.05 * (m % 2) as f32;
                            q + ram.v(vec3(u.cos(), veck, u.sin())) * (langd * kant[m])
                        };
                        let ton = 3.5 + h * 1.65 + 2.5 * (hash(fro, j * 3 + k) - 0.5);
                        b.f(toner[ton.clamp(0.0, 6.0) as usize]).mask(BLAD);
                        let start = b.nat.p.len();
                        for m in 1..kant.len() {
                            let (l, r) = (kantpunkt(m - 1), kantpunkt(m));
                            b.tri(q, l, r);
                            b.tri(q, r, l);
                        }
                        // Ljuset faller igenom bladet. Skugga stjälken på båda sidor.
                        for i in start..b.nat.p.len() {
                            let n = b.nat.n[i];
                            let upp = if n.y < 0.0 { -n } else { n };
                            b.nat.n[i] = (upp + Vec3::Y * 0.42).normalize();
                            if (i - start) % 3 == 0 {
                                b.nat.f[i][0] *= 0.81;
                                b.nat.f[i][1] *= 0.68;
                                b.nat.f[i][2] *= 0.72;
                            }
                        }
                    }
                }
            }

            let nara = d == 3;
            let y = Vec3::Y;
            let klyka = vec3(0.13, 1.64, 0.06);
            let led = vec3(-0.19, 2.84, 0.18);
            let topp = vec3(-0.25, 4.38, -0.07);
            gren(&mut b, &[(-y * 0.22, 0.44), (vec3(-0.06, 0.55, 0.), 0.32),
                (klyka, 0.28), (led, 0.21), (vec3(0.04, 3.54, 0.), 0.10), (topp, 0.026)],
                if nara { 12 } else { 5 });
            krona(&mut b, topp, 15, nara);
            for k in 0..7 {
                let t = k as f32 * 2.4;
                let arm = vec3(t.cos(), 0., t.sin());
                let sida = y.cross(arm);
                let rot = klyka.lerp(led, k as f32 / 6.);
                let armbage = rot + arm * 0.61 + y * (0.62 + 0.22 * hash(k, 1));
                let bojen = armbage + arm * 0.47 + sida * 0.17 + y * 0.22;
                let a = bojen + arm * (0.51 + 0.23 * hash(k, 3)) + y * (0.12 + 0.33 * hash(k, 4));
                let bukt = armbage + arm * 0.32 - sida * 0.35 + y * 0.44;
                let c = bukt - sida * 0.43 + y * 0.31;
                if nara {
                    gren(&mut b, &[(rot, 0.17), (armbage, 0.131), (bojen, 0.082), (a, 0.025)], 7);
                    gren(&mut b, &[(armbage, 0.068), (bukt, 0.046), (c, 0.016)], 5);
                    gren(&mut b, &[(y * 0.5, 0.17), (arm * 0.44 + y * 0.1, 0.12),
                        (arm * 0.97 - y * 0.07, 0.02)], 5);
                } else {
                    b.f(0x744938).ror(rot, a, 0.13, 0., 4);
                }
                krona(&mut b, a, 2 * k, nara);
                krona(&mut b, c, 2 * k + 1, nara);
            }
        }
        Lov => { let n = if d > 0 { 7 } else { 4 }; b.f(0x6b4a35).ror(vec3(0.0, -0.3, 0.0), vec3(0.15, 2.1, 0.05), 0.42, 0.24, n).ror(vec3(0.15, 2.0, 0.05), vec3(-0.2, 3.4, 0.1), 0.25, 0.14, n); if d > 0 { b.ror(vec3(0.1, 2.0, 0.0), vec3(1.2, 3.2, 0.4), 0.14, 0.06, 5).ror(vec3(0.05, 2.2, 0.0), vec3(-1.2, 3.3, -0.5), 0.13, 0.05, 5); } b.mask = BLAD; b.ton = 0.1;
            for (x, y, z, r) in [(-0.1, 4.6, 0.0, 1.55), (1.25, 3.9, 0.5, 1.05), (-1.3, 3.95, -0.45, 1.1), (0.2, 3.9, -1.25, 1.0), (-0.3, 3.85, 1.25, 0.95)].into_iter().take(if d > 0 { 5 } else { 3 }) { b.farg = rgb(0x7aa65a); b.mask = BLAD; b.klot(vec3(x, y, z), vec3(r, r * 0.82, r), d, 0.13); } }
        Gran => { b.f(0x5a4334).kon(vec3(0.0, -0.3, 0.0), 0.3, 0.16, 2.2, if d > 0 { 6 } else { 4 }); let n = if d > 0 { 4 } else { 2 }; b.ton = 0.1; for i in 0..n { let t = i as f32 / n as f32; b.f(0x3f6e5c).mask(BLAD); let y = 1.1 + t * 4.6; let r = 1.75 * (1.0 - t * 0.72); b.med(M4::ry(i as f32), |b| { b.kon(vec3(0.0, y, 0.0), r, 0.0, 2.4 - t * 0.6, if d > 0 { 8 } else { 5 }); }); b.f(0xe8f2f8).med(M4::ry(i as f32), |b| { b.kon(vec3(0.0, y + 0.95 - t * 0.2, 0.0), r * 0.62, 0.0, 1.5 - t * 0.4, if d > 0 { 8 } else { 5 }); }); } }
        Sten => { b.f(0x8b8a86).ton = 0.09; b.klot(vec3(0.0, 0.45, 0.0), vec3(1.05, 0.8, 0.95), d.min(1), 0.17); if d > 0 { b.f(0x7f9a5e).klot(vec3(-0.1, 1.02, 0.05), vec3(0.62, 0.2, 0.55), 1, 0.2); b.f(0x7f7e7a).klot(vec3(0.95, 0.1, 0.5), vec3(0.35, 0.3, 0.33), 0, 0.15); } }
        Dod => { let n = if d > 0 { 6 } else { 4 }; b.f(0x2e2826).ror(vec3(0.0, -0.3, 0.0), vec3(0.25, 2.2, 0.1), 0.34, 0.2, n).ror(vec3(0.25, 2.1, 0.1), vec3(-0.15, 4.3, 0.3), 0.2, 0.05, n).ror(vec3(0.2, 2.0, 0.1), vec3(1.4, 3.4, -0.3), 0.12, 0.02, 4).ror(vec3(0.15, 1.7, 0.1), vec3(-1.1, 3.0, 0.5), 0.12, 0.02, 4); if d > 0 { b.ror(vec3(0.0, 3.2, 0.2), vec3(0.7, 4.3, 0.7), 0.07, 0.0, 4); b.f(0xff6a2a).mask(GLOD).lada(vec3(0.2, 0.9, 0.3), 0.05, 0.25, 0.03); } }
        Svamptrad => { let n = if d > 0 { 9 } else { 6 }; b.f(0xd8c8d8).ror(vec3(0.0, -0.3, 0.0), vec3(0.15, 3.4, 0.0), 0.5, 0.26, n.min(7)); b.f(0x8d5fb0).ton = 0.08; b.kon(vec3(0.15, 3.2, 0.0), 2.1, 1.5, 0.55, n).kon(vec3(0.15, 3.75, 0.0), 1.5, 0.35, 0.65, n); if d > 0 { b.f(0xf0d8ff).mask(GLOD); for k in 0..5 { let a = k as f32 * 1.257; b.klot(vec3(0.15 + a.cos() * 1.35, 3.85, a.sin() * 1.35), vec3(0.2, 0.1, 0.2), 0, 0.0); } b.f(0xe8d8ee).kon(vec3(0.15, 3.1, 0.0), 0.4, 1.9, 0.12, n); } }
        Palm => { let n = if d > 0 { 6 } else { 4 }; let mut p = vec3(0.0, -0.3, 0.0); b.f(0x9a7a56); for k in 0..4 { let q = vec3(0.1 * (k * k) as f32, 1.35 * (k + 1) as f32, 0.0); b.ror(p, q, 0.3 - k as f32 * 0.03, 0.24 - k as f32 * 0.03, n); p = q; } b.ton = 0.1; for k in 0..(if d > 0 { 8 } else { 5 }) { let a = k as f32 * if d > 0 { 0.785 } else { 1.257 }; let r = vec3(a.cos(), 0.0, a.sin()); let t = vec3(-a.sin(), 0.0, a.cos()) * 0.42; b.f(0x4f9a62).mask(BLAD).duk(p, p + r * 1.4 + Vec3::Y * 0.6 - t, p + r * 2.7 - Vec3::Y * 0.5, p + r * 1.4 + Vec3::Y * 0.6 + t); } if d > 0 { b.f(0xd98f4a); for k in 0..3 { let a = k as f32 * 2.1; b.klot(p + vec3(a.cos() * 0.25, -0.2, a.sin() * 0.25), Vec3::splat(0.16), 0, 0.0); } } }
        Hydda => { b.f(0x9a8a76).kon(vec3(0.0, -0.8, 0.0), 2.75, 2.6, 1.2, 9); b.f(0xe4d6ba).kon(vec3(0.0, 0.4, 0.0), 2.45, 2.3, 2.1, 9); b.f(0xffffff).mask(TYG).ton = 0.12; b.kon(vec3(0.0, 2.35, 0.0), 3.3, 1.7, 1.0, 9).kon(vec3(0.0, 3.3, 0.0), 1.75, 0.2, 1.5, 9); b.f(0x6b4a35).kon(vec3(0.0, 4.6, 0.0), 0.12, 0.08, 0.7, 5); for k in 0..9 { let a = k as f32 * 0.698 + 0.35; b.ror(vec3(a.cos() * 2.5, 0.3, a.sin() * 2.5), vec3(a.cos() * 2.45, 2.5, a.sin() * 2.45), 0.09, 0.09, 4); }
            b.med(M4::ry(1.5708), |b| { b.f(0x5a3d2b).lada(vec3(0.0, 1.2, -2.42), 0.55, 0.95, 0.1); b.f(0x8a5f3c).lada(vec3(0.0, 2.2, -2.5), 0.72, 0.1, 0.14).lada(vec3(-0.65, 1.2, -2.46), 0.09, 1.0, 0.13).lada(vec3(0.65, 1.2, -2.46), 0.09, 1.0, 0.13); b.f(0xffdf8a).mask(GLOD).klot(vec3(0.95, 1.85, -2.5), Vec3::splat(0.13), 1, 0.0); }); b.f(0xffe2a0).mask(GLOD); for a in [0.9f32, -0.9] { b.med(M4::ry(a), |b| { b.lada(vec3(0.0, 1.6, 2.38), 0.32, 0.32, 0.05); }); } }
        Smedja => { b.f(0x77717f).kon(vec3(0.0, -0.8, 0.0), 2.75, 2.6, 1.0, 8); b.f(0x6b4a35); for k in 0..6 { let a = k as f32 * 1.047; b.ror(vec3(a.cos() * 2.2, 0.0, a.sin() * 2.2), vec3(a.cos() * 2.2, 2.9, a.sin() * 2.2), 0.15, 0.13, 6); } b.f(0xffffff).mask(TYG).kon(vec3(0.0, 2.8, 0.0), 3.1, 0.6, 1.3, 6); b.f(0x5b5a66).tapp(vec3(0.0, 0.2, -0.9), (0.85, 0.6), (0.6, 0.45), 1.3).kon(vec3(0.0, 1.5, -0.9), 0.4, 0.3, 3.4, 6); b.f(0xff7a1e).mask(GLOD).lada(vec3(0.0, 0.8, -0.35), 0.42, 0.28, 0.08); b.f(0x33323a).tapp(vec3(0.6, 0.2, 0.9), (0.2, 0.2), (0.15, 0.15), 0.5).tapp(vec3(0.6, 0.7, 0.9), (0.42, 0.16), (0.5, 0.18), 0.2); }
        Stall => { b.f(0x8a5f3c); for (x, z) in [(-2.0, -1.6), (2.0, -1.6), (2.0, 1.6), (-2.0, 1.6)] { b.ror(vec3(x, -0.6, z), vec3(x, 2.6, z), 0.15, 0.13, 6); } b.lada(vec3(0.0, 0.9, -1.6), 2.0, 0.1, 0.07).lada(vec3(0.0, 1.5, -1.6), 2.0, 0.1, 0.07).lada(vec3(-2.0, 0.9, 0.0), 0.07, 0.1, 1.6).lada(vec3(2.0, 0.9, 0.0), 0.07, 0.1, 1.6); b.f(0xffffff).mask(TYG).fyr(vec3(-2.6, 2.4, 2.2), vec3(2.6, 2.4, 2.2), vec3(2.6, 3.9, 0.0), vec3(-2.6, 3.9, 0.0)); b.fyr(vec3(2.6, 2.4, -2.2), vec3(-2.6, 2.4, -2.2), vec3(-2.6, 3.9, 0.0), vec3(2.6, 3.9, 0.0)); b.f(0x6b4a35).fyr(vec3(2.6, 2.4, 2.2), vec3(-2.6, 2.4, 2.2), vec3(-2.6, 3.8, 0.0), vec3(2.6, 3.8, 0.0)); b.fyr(vec3(-2.6, 2.4, -2.2), vec3(2.6, 2.4, -2.2), vec3(2.6, 3.8, 0.0), vec3(-2.6, 3.8, 0.0)); b.f(0xd8b45a).klot(vec3(-1.0, 0.3, -0.7), vec3(0.75, 0.5, 0.6), 1, 0.12).klot(vec3(0.9, 0.2, -0.9), vec3(0.6, 0.4, 0.5), 1, 0.12); }
        Pelare => { // Andpelaren: ett stelnat andetag som skruvar sig mot himlen
            let n = 11; b.f(0x9a94a8).kon(vec3(0.0, -1.5, 0.0), 8.2, 7.4, 2.0, n).kon(vec3(0.0, 0.5, 0.0), 6.9, 6.2, 1.0, n); b.f(0xb9b2c6).ton = 0.07; for k in 0..8 { let t = k as f32 / 8.0; let r = |t: f32| 5.9 - 2.4 * (t * 3.1416).sin() + t * 0.8; b.med(M4::ry(k as f32 * 0.28), |b| { b.kon(vec3(0.0, 1.5 + t * 32.0, 0.0), r(t), r(t + 0.125), 4.05, n); }); }
            for s in 0..3 { let mut p: Option<Vec3> = None; for k in 0..=22 { let t = k as f32 / 22.0; let a = t * 7.5 + s as f32 * 2.094; let r = 6.2 - 2.4 * (t * 3.1416).sin() + t * 0.9; let q = vec3(a.cos() * r, 1.6 + t * 31.5, a.sin() * r); if let Some(p) = p { b.f(0x7fe8d8).mask(GLOD).ror(p, q, 0.2, 0.2, 4); } p = Some(q); } } b.f(0x9a94a8).kon(vec3(0.0, 32.4, 0.0), 6.6, 7.6, 1.6, n); if d > 0 { for k in 0..n { let a = k as f32 / n as f32 * 6.2832; b.ror(vec3(a.cos() * 7.0, 33.8, a.sin() * 7.0), vec3(a.cos() * 8.4, 37.5, a.sin() * 8.4), 0.7, 0.0, 5); } } }
        Vindpelare => { b.f(0x9a94a8).kon(vec3(0.0, -1.0, 0.0), 3.2, 2.6, 1.5, 8); b.f(0xc4bccb).kon(vec3(0.0, 0.5, 0.0), 1.6, 1.0, 10.0, 7).kon(vec3(0.0, 10.3, 0.0), 1.7, 1.75, 0.7, 7); b.ben(13, vec3(0.0, 12.6, 0.0), UTAN); b.f(0xffffff).mask(TYG); for k in 0..4 { let a = k as f32 * 1.5708; let r = vec3(a.cos(), 0.0, a.sin()); let t = vec3(-a.sin(), 0.0, a.cos()); b.duk(r * 0.3 + Vec3::Y * 11.6, r * 2.3 + Vec3::Y * 11.9 + t * 0.6, r * 2.3 + Vec3::Y * 13.4 + t * 0.6, r * 0.3 + Vec3::Y * 13.6); } b.f(0x7fe8d8).mask(GLOD).klot(vec3(0.0, 12.6, 0.0), Vec3::splat(0.5), 1, 0.0); }
        Port => { b.f(0x6f6a78); for s in [-1.0f32, 1.0] { b.tapp(vec3(0.0, -1.0, 2.2 * s), (0.8, 0.7), (0.6, 0.55), 5.2).klot(vec3(0.0, 4.4, 2.2 * s), vec3(0.8, 0.5, 0.75), 1, 0.08); } b.f(0x8d8796).tapp(vec3(0.0, 4.4, 0.0), (0.7, 2.9), (0.6, 2.4), 0.9); b.f(0x7fe8d8).mask(GLOD); b.med(M4::flytt(vec3(0.0, 1.9, 0.0)).mul(&M4::ry(1.5708)), |b| { b.hjul(Vec3::ZERO, 1.55, 0.1, 0.05, 16); b.hjul(Vec3::ZERO, 1.0, 0.08, 0.05, 14); b.hjul(Vec3::ZERO, 0.5, 0.06, 0.05, 10); }); b.f(0x18142a).lada(vec3(0.0, 1.7, 0.0), 0.02, 2.4, 1.6); }
        Ring => { b.f(0x8b8a86); for k in 0..7 { let a = k as f32 * 0.898; b.klot(vec3(a.cos() * 1.9, 0.25, a.sin() * 1.9), vec3(0.42, 0.5 + 0.2 * (k % 2) as f32, 0.36), 0, 0.15); } b.f(0xffffff).mask(BLAD); for k in 0..5 { let a = k as f32 * 1.3; b.klot(vec3(a.cos() * 0.8, 0.12, a.sin() * 0.8), vec3(0.2, 0.18, 0.2), 0, 0.1); } }
        Stubbe => { b.f(0x6b4a35).kon(vec3(0.0, -0.2, 0.0), 0.5, 0.4, 0.7, 7); b.f(0xd8b88a).kon(vec3(0.0, 0.5, 0.0), 0.36, 0.34, 0.03, 7); }
        Glodlok => { b.f(0x5a7a6a).ror(vec3(0.0, -0.2, 0.0), vec3(0.2, 1.3, 0.0), 0.12, 0.07, 5).ror(vec3(0.2, 1.3, 0.0), vec3(0.75, 1.55, 0.0), 0.07, 0.04, 5); b.f(0xffb84a).mask(GLOD).klot(vec3(0.85, 1.25, 0.0), vec3(0.33, 0.4, 0.33), 1, 0.0); b.f(0x4f8a70); for k in 0..4 { let a = k as f32 * 1.57; b.duk(vec3(0.0, 0.0, 0.0), vec3(a.cos() * 0.5 - a.sin() * 0.15, 0.45, a.sin() * 0.5 + a.cos() * 0.15), vec3(a.cos(), 0.15, a.sin()), vec3(a.cos() * 0.5 + a.sin() * 0.15, 0.45, a.sin() * 0.5 - a.cos() * 0.15)); } }
        Kristall => { b.f(0x7fc8f0).mask(GLOD); for (x, z, h, r) in [(0.0, 0.0, 2.0, 0.36), (0.45, 0.2, 1.3, 0.26), (-0.4, 0.3, 1.5, 0.26), (0.0, -0.5, 1.1, 0.24)] { b.ror(vec3(x, -0.2, z), vec3(x * 1.8, h * 0.8, z * 1.8), r, r * 0.8, 5).ror(vec3(x * 1.8, h * 0.8, z * 1.8), vec3(x * 2.0, h, z * 2.0), r * 0.8, 0.0, 5); } }
        Askvaxt => { b.f(0x4a4468).ror(vec3(0.0, -0.2, 0.0), vec3(0.0, 1.5, 0.0), 0.16, 0.08, 6); b.f(0x6a5f98); for k in 0..5 { let a = k as f32 * 1.257; b.duk(vec3(0.0, 0.2, 0.0), vec3(a.cos() * 0.6 - a.sin() * 0.2, 0.65, a.sin() * 0.6 + a.cos() * 0.2), vec3(a.cos() * 1.2, 0.9, a.sin() * 1.2), vec3(a.cos() * 0.6 + a.sin() * 0.2, 0.65, a.sin() * 0.6 - a.cos() * 0.2)); } b.f(0xe0b0ff).mask(GLOD).klot(vec3(0.0, 1.75, 0.0), Vec3::splat(0.3), 1, 0.12); for k in 0..6 { let a = k as f32 * 1.047; b.ror(vec3(a.cos() * 0.2, 1.8, a.sin() * 0.2), vec3(a.cos() * 0.6, 2.25, a.sin() * 0.6), 0.04, 0.0, 3); } }
        Lager => { b.f(0x77736c); for k in 0..9 { let a = k as f32 * 0.698; b.klot(vec3(a.cos() * 0.85, 0.12, a.sin() * 0.85), vec3(0.24, 0.2, 0.22), 0, 0.15); } b.f(0x4a3020); for k in 0..5 { let a = k as f32 * 1.257; b.ror(vec3(a.cos() * 0.6, 0.08, a.sin() * 0.6), vec3(-a.cos() * 0.08, 0.6, -a.sin() * 0.08), 0.09, 0.07, 5); } b.f(0xff7a1e).mask(GLOD).klot(vec3(0.0, 0.15, 0.0), vec3(0.4, 0.13, 0.4), 0, 0.1); if d > 0 { b.f(0x5a3d2b).ror(vec3(-1.0, 0.0, 0.9), vec3(0.0, 1.8, 0.0), 0.04, 0.04, 4).ror(vec3(1.0, 0.0, 0.9), vec3(0.0, 1.8, 0.0), 0.04, 0.04, 4).ror(vec3(0.0, 0.0, -1.25), vec3(0.0, 1.8, 0.0), 0.04, 0.04, 4); b.f(0x33323a).klot(vec3(0.0, 1.0, 0.0), vec3(0.32, 0.26, 0.32), 1, 0.0); } }
        Mur => { b.f(0x8f8996).ton = 0.12; for k in 0..4 { let x = -2.25 + k as f32 * 1.5; let h = [3.1, 2.7, 3.2, 2.3][k]; b.tapp(vec3(x, -2.0, 0.0), (0.76, 0.62), (0.7, 0.52), 2.0 + h); b.tapp(vec3(x, h, 0.0), (0.42, 0.56), (0.38, 0.5), 0.4); } b.f(0x7f9a5e).klot(vec3(-1.0, 2.9, 0.3), vec3(0.7, 0.3, 0.35), 0, 0.2); }
        Andhal => vindgaller(&mut b, d % 2 == 1),
        Torn => { b.f(0x8d8796).kon(vec3(0.0, -1.0, 0.0), 2.5, 1.9, 8.6, 8).kon(vec3(0.0, 7.6, 0.0), 2.4, 2.5, 1.0, 8); b.f(0xffffff).mask(TYG).kon(vec3(0.0, 8.8, 0.0), 2.7, 0.0, 3.2, 8); b.f(0xffe2a0).mask(GLOD); for k in 0..4 { b.med(M4::ry(k as f32 * 1.5708), |b| { b.lada(vec3(0.0, 5.8, 1.98), 0.25, 0.5, 0.08); }); } }
        Obelisk => { b.f(0x857f92).tapp(vec3(0.0, -0.8, 0.0), (1.1, 1.1), (0.95, 0.95), 1.2).tapp(vec3(0.0, 0.4, 0.0), (0.72, 0.72), (0.45, 0.45), 5.0).tapp(vec3(0.0, 5.4, 0.0), (0.45, 0.45), (0.0, 0.0), 0.8); b.f(0x7fe8d8).mask(GLOD); for k in 0..4 { b.med(M4::ry(k as f32 * 1.5708), |b| { b.lada(vec3(0.0, 2.9, 0.58), 0.05, 1.3, 0.03).lada(vec3(0.0, 3.6, 0.55), 0.22, 0.05, 0.03); }); } }
    }
    b.nat
}
/// Samma vinkelsteg i grästorv och klippkant. Yttersta vandringsytan
/// följer serverns radie även där klippan skjuter ut längre ned.
pub(super) const SEGMENT: usize = 64;
pub(super) fn radial(i: usize) -> Vec3 {
    let a = -((i % SEGMENT) as f32) * std::f32::consts::TAU / SEGMENT as f32;
    vec3(a.cos(), 0., a.sin())
}

/// Lager av kalksten och skiffer, med förkastningar som fortsätter
/// från den torviga ovankanten ned till kölen. Origo på gångytan.
pub fn o(r: f32, fro: i32, fjarr: bool) -> Nat {
    use karna::brus::hash;
    let mut b = B::ny();
    b.ton = 0.083;
    let sl = |i: usize, k| hash((i % SEGMENT) as i32, fro * 71 + k);
    let djup = karna::varld::klippdjup(r, fro as usize);
    let bredd_i = |i| {
        let v = radial(i);
        karna::varld::strandradie(fro as usize, karna::vec2(v.x,v.z))
    };
    let q = |i: usize, j: usize| {
        let r = bredd_i(i);
        let veck = 0.45 * sl(i % SEGMENT / 3 * 3, 5) + 0.55 * sl(i, 2);
        let (djupandel, bredd) = match j {
            0 => return radial(i)*r + Vec3::Y*0.03,
            1 => ((0.24 + 0.52 * sl(i, 6))/djup, 1.),
            2 => ((1.1 + 0.65 * sl(i, 1))/djup, 0.99),
            3..=7 => karna::varld::KLIPPA[j-2],
            _ => return -Vec3::Y*djup,
        };
        let variation = if j >= 7 { 0. } else { (veck-0.5) * 0.078 * r.min(17.) };
        radial(i) * (r*bredd + variation) - Vec3::Y * (djup * djupandel)
    };
    for i in 0..SEGMENT {
        let kulor = [0x9ea93d, 0x7d8f46, 0xd1ae80, 0xb5a290, 0x91888a, 0x777a8b, 0x676983];
        let skarv = [0x69823a, 0x58683f, 0x887575, 0x817480, 0x716985, 0x555c76, 0x48526b];
        for j in 0..7 {
            b.f(if sl(i, 10) < 0.37 { skarv[j] } else { kulor[j] });
            b.fyr(q(i, j+1), q(i+1, j+1), q(i+1, j), q(i, j));
        }
        b.f(0x48526b).tri(q(i,8),q(i+1,7),q(i,7));
        if fjarr { continue; }
        let v = radial(i);
        let r = bredd_i(i);
        if sl(i, 8) < 0.65 {
            // Bryt silhuetten med utskjutande kantsten och rötter.
            let h = 0.11 + 0.49 * sl(i, 9);
            let fot = v * r * (0.87 + 0.04 * sl(i, 11));
            let spets = v * (karna::varld::klippradie(r, h + 0.16) + 0.63) - Vec3::Y * (djup * (h + 0.16));
            b.f(if i%3 == 0 {0xb7ada0} else {0x858591})
                .ror(spets, fot - Vec3::Y * 0.8, 0.12, r*0.095, 5);
            b.f(if i%3 == 0 {0xc1b345} else {0x84963c})
                .klot(v * r * 0.974 - Vec3::Y * 0.12, vec3(0.94, 0.35, 0.91), 0, 0.26);
        }
        if sl(i, 12) < 0.33 {
            let rot = q(i,1) + v * 0.08;
            let langd = 1.4 + sl(i,13).powi(2) * r * 0.49;
            let spets = rot - Vec3::Y * langd + v * 0.21;
            b.f(0x668442).ror(rot, spets, 0.18, 0.024, 4);
            for k in 0..6 {
                let t = (k as f32 + 0.4) / 6.;
                let p = rot.lerp(spets, t) + v.cross(Vec3::Y) * (0.13 * (-1.0_f32).powi(k));
                b.f(if k%2 == 0 { 0x83973b } else { 0x607a42 })
                    .klot(p, vec3(0.36, 0.55, 0.36) * (1.-0.68*t), 0, 0.19);
            }
        }
    }
    b.nat
}

/// Vandrande berg: en ö på ben som går genom landskapet. Origo är ryggens topp.
pub fn berg() -> Nat {
    let mut b = B::ny(); fyrben(&mut b, 0x7a736a, 0x5a544c, 14.0, 5.2, 4.6, -4.6, 1.7);
    for v in &mut b.nat.p { v.y -= 22.0; } for l in &mut b.nat.led { l[1] -= 22.0; if l[3] > -90.0 { l[3] -= 22.0; } }
    b.kropp(); b.f(0x8f887c).ton = 0.09; b.klot(vec3(0.0, -6.0, 0.0), vec3(9.0, 5.6, 9.0), 2, 0.07); b.f(0x86b65c).mask(BLAD).kon(vec3(0.0, -1.2, 0.0), 8.2, 8.0, 1.2, 16); b.f(0x6b4a35).ror(vec3(4.0, 0.0, 3.0), vec3(4.4, 3.2, 3.0), 0.4, 0.2, 6); b.f(0x86b65c).mask(BLAD).klot(vec3(4.4, 4.4, 3.0), vec3(1.9, 1.5, 1.9), 1, 0.13);
    b.f(0x5f8a4c); for k in 0..4 { let a = k as f32 * 1.5708; b.ror(vec3(a.cos() * 8.4, 0.0, a.sin() * 8.4), vec3(a.cos() * 8.8, -21.0, a.sin() * 8.8), 0.8, 0.45, 6); for j in 0..7 { let y = -2.0 - j as f32 * 2.7; b.klot(vec3(a.cos() * 9.1, y, a.sin() * 9.1), vec3(0.6, 0.3, 0.6), 0, 0.1); } }
    b.ben(5, vec3(0.0, -7.0, 8.0), UTAN); b.f(0x8f887c).klot(vec3(0.0, -7.5, 10.5), vec3(3.0, 2.6, 3.4), 1, 0.08); ogon(&mut b, -6.8, 13.3, 1.5, 0.35, 0xffe08a);
    b.nat
}
/// Himmelsrocka. Origo är ryggen.
pub fn rocka() -> Nat {
    let mut b = B::ny(); b.kropp(); b.f(0x5f86b8).klot(vec3(0.0, -0.75, 0.0), vec3(2.2, 0.75, 4.2), 2, 0.03); b.f(0xe4eef8).klot(vec3(0.0, -1.0, 0.2), vec3(1.9, 0.6, 3.8), 1, 0.0); ogon(&mut b, -0.6, 3.8, 1.0, 0.2, 0xfff0b0);
    for (i, s) in [(11, -1.0f32), (12, 1.0)] { b.ben(i, vec3(1.6 * s, -0.6, 0.0), UTAN); b.f(0x6f98c8).duk(vec3(1.6 * s, -0.55, 3.0), vec3(1.6 * s, -0.55, -2.6), vec3(4.6 * s, -0.5, -2.2), vec3(5.0 * s, -0.5, 0.6)); b.f(0x8fb4dc).duk(vec3(5.0 * s, -0.5, 0.6), vec3(4.6 * s, -0.5, -2.2), vec3(7.6 * s, -0.5, -2.8), vec3(7.4 * s, -0.5, -2.0)); }
    b.ben(6, vec3(0.0, -0.7, -3.6), UTAN); b.f(0x5f86b8).ror(vec3(0.0, -0.7, -3.4), vec3(0.0, -0.6, -9.5), 0.4, 0.04, 6);
    b.nat
}
pub const ALLA_OBJEKT: [Objekt; 22] = { use Objekt::*; [Lov, Gran, Sten, Dod, Svamptrad, Palm, Hydda, Pelare, Vindpelare, Port, Ring, Stubbe, Glodlok, Kristall, Askvaxt, Lager, Mur, Stall, Smedja, Andhal, Torn, Obelisk] };
