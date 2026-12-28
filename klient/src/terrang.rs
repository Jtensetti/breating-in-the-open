//! Landskapet laddas i rutor om 128 m, bara det som syns och i lägre detalj längre bort.
//! Allt räknas i egna trådar ur samma formler som servern använder.
use crate::bygg::rgb;
use karna::brus::{brus, fbm, hash, lerp, mjuk};
use karna::kemi::Mark;
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::sync::mpsc::{Receiver, Sender, channel};
use std::sync::{Arc, Mutex};

pub const RUTA: f32 = 128.0;
pub type Nyckel = (bool, i32, i32);
#[derive(Clone, Copy)]
pub struct Order { pub nyckel: Nyckel, pub lod: u8 }
pub struct Klar { pub nyckel: Nyckel, pub lod: u8, pub p: Vec<Vec3>, pub n: Vec<Vec3>, pub f: Vec<[f32; 4]>, pub ix: Vec<i32>, pub vp: Vec<Vec3>, pub vf: Vec<[f32; 4]>, pub gras: Vec<Vec<(Vec3, [f32; 4], f32)>>, pub obj: Vec<Obj> }

pub fn markfarg(m: Mark, x: f32, z: f32) -> [f32; 4] {
    let v = brus(x * 0.013 + 7.0, z * 0.013); let w = brus(x * 0.09, z * 0.09 + 40.0);
    let bl = |a: u32, b: u32, t: f32| { let (a, b) = (rgb(a), rgb(b)); [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.0] };
    let mut f = match m {
        Mark::Gras => bl(0x7ea653, 0xb9b56a, mjuk(0.3, 0.85, v) * 0.85),
        Mark::Ljung => bl(0x9478a8, 0xad9e70, mjuk(0.45, 0.8, v)),
        Mark::Sno => bl(0xd3e0ec, 0xe9f0f5, v),
        Mark::Aska => bl(0x4a4247, 0x6b5a55, v),
        Mark::Sand => bl(0xdcc893, 0xeedfb4, v),
        Mark::Sten => bl(0x857f7c, 0xa09890, v),
        Mark::Vatten => bl(0x9a9268, 0x7c8a6a, v),
        Mark::Lava => [1.0, 0.36, 0.08, 1.0],
        Mark::Moss => bl(0x35605a, 0x4d4a78, mjuk(0.3, 0.7, v)),
        Mark::Tra => bl(0x8a5f3c, 0x7a5234, v),
    };
    for c in &mut f[..3] { *c *= 0.93 + w * 0.14; }
    f
}
fn hit(under: bool, x: f32, z: f32) -> f32 { if under { hojd_under(x, z) } else { hojd(x, z) } }

fn bygg(o: Order, varld: &Varld) -> Klar {
    let (under, tx, tz) = o.nyckel;
    let steg = [2.0f32, 8.0, 16.0][o.lod as usize];
    let n = (RUTA / steg) as usize;
    let (ox, oz) = (tx as f32 * RUTA, tz as f32 * RUTA);
    let w = n + 3;
    let h: Vec<f32> = (0..w * w).map(|i| hit(under, ox + ((i % w) as f32 - 1.0) * steg, oz + ((i / w) as f32 - 1.0) * steg)).collect();
    let hh = |i: usize, j: usize| h[(j + 1) * w + i + 1];
    let k = n + 1;
    let mut r = Klar { nyckel: o.nyckel, lod: o.lod, p: Vec::with_capacity(k * k), n: vec![], f: vec![], ix: Vec::with_capacity(n * n * 6), vp: vec![], vf: vec![], gras: vec![], obj: vec![] };
    let mut marker = vec![Mark::Sten; k * k];
    for j in 0..k { for i in 0..k {
        let (x, z, y) = (ox + i as f32 * steg, oz + j as f32 * steg, hh(i, j));
        let c = |a: usize, b: usize| h[b * w + a];
        let no = vec3(c(i, j + 1) - c(i + 2, j + 1), 2.0 * steg, c(i + 1, j) - c(i + 1, j + 2)).normalize();
        let m = if under { if no.y < 0.72 { Mark::Sten } else if brus(x * 0.03, z * 0.03) > 0.5 { Mark::Moss } else { Mark::Aska } } else { mark_typ(x, z, y, no.y) };
        marker[j * k + i] = m;
        let mut f = markfarg(m, x, z);
        if !under {
            let p = vec2(x, z);
            // Vägar och bytorg i nött jord
            let v = vag_avst(p) + (brus(x * 0.3, z * 0.3) - 0.5) * 2.2;
            let torg = (0..4).map(|i| p.distance(by(i)) - 22.0).chain([p.distance(LA) - 34.0]).fold(1e9, f32::min) + (brus(x * 0.2, z * 0.2) - 0.5) * 8.0;
            let t = mjuk(3.6, 1.6, v).max(mjuk(5.0, -3.0, torg)) * if y > 0.4 { 1.0 } else { 0.0 };
            if t > 0.0 && m != Mark::Lava { let j = if m == Mark::Sno { rgb(0xc9ccd4) } else if m == Mark::Aska { rgb(0x7a6358) } else { rgb(0xc2a273) }; for q in 0..3 { f[q] = lerp(f[q], j[q], t * 0.85); } }
        }
        r.p.push(vec3(x, y, z)); r.n.push(no); r.f.push(f);
    } }
    for j in 0..n { for i in 0..n {
        let a = (j * k + i) as i32; let (b, c, d) = (a + 1, a + k as i32, a + k as i32 + 1);
        if !under && (vec2(ox + (i as f32 + 0.5) * steg, oz + (j as f32 + 0.5) * steg)).length() < GAP_R - 1.0 { continue; } // Gapet har eget lock
        r.ix.extend([a, b, c, d, c, b]);
    } }
    // Kjol runt kanten så att inga springor syns mellan detaljnivåer
    for s in 0..4 { let v0 = r.p.len() as i32; for i in 0..k { let q = match s { 0 => i, 1 => (k - 1) * k + i, 2 => i * k, _ => i * k + k - 1 }; let (p, no, f) = (r.p[q], r.n[q], r.f[q]); r.p.extend([p, p - Vec3::Y * steg]); r.n.extend([no, no]); r.f.extend([f, f]); } for i in 0..n as i32 { let a = v0 + i * 2; r.ix.extend([a, a + 1, a + 2, a + 2, a + 1, a + 3, a, a + 2, a + 1, a + 2, a + 3, a + 1]); } }
    // Vatten med djupet i färgen
    if !under { let vs = steg.max(4.0); let m = (RUTA / vs) as usize; for j in 0..m { for i in 0..m {
        let q: [Vec3; 4] = std::array::from_fn(|t| vec3(ox + (i + t % 2) as f32 * vs, 0.0, oz + (j + t / 2) as f32 * vs));
        let hs = q.map(|p| hojd(p.x, p.z));
        if hs.iter().all(|&h| h > 0.3) { continue; }
        for t in [0, 1, 2, 3, 2, 1] { r.vp.push(q[t]); r.vf.push([(-hs[t] / 7.0).clamp(0.0, 1.0), 0.0, 0.0, 1.0]); }
    } } }
    // Gräs, bara nära
    if o.lod == 0 { for gz in 0..4 { for gx in 0..4 {
        let mut g = vec![];
        for j in 0..16 { for i in 0..16 {
            let (ci, cj) = (gx * 16 + i, gz * 16 + j);
            let m = marker[cj * k + ci]; let m2 = marker[(cj + 1) * k + ci + 1];
            if m != m2 || !matches!(m, Mark::Gras | Mark::Ljung | Mark::Moss) { continue; }
            let (x0, z0) = (ox + ci as f32 * 2.0, oz + cj as f32 * 2.0);
            let tat = if under { 2 } else { (mjuk(0.25, 0.6, fbm(x0 * 0.03, z0 * 0.03, 2)) * 7.0) as i32 + 2 };
            for t in 0..tat {
                let s = |k: i32| hash(x0 as i32 * 31 + t * 7 + k * 101, z0 as i32 * 17 + k * 13);
                let (x, z) = (x0 + s(1) * 2.0, z0 + s(2) * 2.0);
                if !under && (vag_avst(vec2(x, z)) < 3.4 || (0..4).any(|i| by(i).distance(vec2(x, z)) < 24.0) || LA.distance(vec2(x, z)) < 36.0) { continue; }
                let (u, v) = ((x - x0) / 2.0, (z - z0) / 2.0); let (a, b, c, d) = (hh(ci, cj), hh(ci + 1, cj), hh(ci, cj + 1), hh(ci + 1, cj + 1));
                let y = if u + v < 1.0 { a + (b - a) * u + (c - a) * v } else { d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v) };
                let mut f = markfarg(m, x, z);
                let l = 1.02 + s(3) * 0.28; for q in 0..3 { f[q] = (f[q] * l).min(1.0); }
                // Blommor: 0 = ingen, annars vilken färg toppen har
                f[3] = if s(4) < if under { 0.12 } else { 0.05 } { 0.25 + (s(5) * 3.0).floor() * 0.25 } else { 0.0 };
                g.push((vec3(x, y, z), f, 0.65 + s(6) * 0.75));
            }
        } }
        r.gras.push(g);
    } } }
    for cz in 0..4 { for cx in 0..4 { r.obj.extend(varld.bit(under, tx * 4 + cx, tz * 4 + cz).obj.iter().copied()); } }
    r
}
pub struct Fabrik { pub order: Sender<Order>, pub klara: Receiver<Klar>, pub vantar: usize }
impl Fabrik {
    pub fn ny(tradar: usize) -> Self {
        let (order, ro) = channel::<Order>(); let (tk, klara) = channel();
        let ro = Arc::new(Mutex::new(ro));
        for _ in 0..tradar { let (ro, tk) = (ro.clone(), tk.clone()); std::thread::spawn(move || { let v = Varld::ny(); loop { let o = { ro.lock().unwrap().recv() }; let Ok(o) = o else { break }; let k = bygg(o, &v); if v.antal_bitar() > 400 { v.glom(Vec3::new(0.0, 1e9, 0.0), 0.0); } if tk.send(k).is_err() { break; } } }); }
        Fabrik { order, klara, vantar: 0 }
    }
}
/// Världskartan, samma landskap uppifrån.
pub fn karta(n: usize) -> Vec<u8> {
    let s = 3000.0 / n as f32; let mut v = Vec::with_capacity(n * n * 3);
    for j in 0..n { for i in 0..n {
        let (x, z) = (-1500.0 + i as f32 * s, -1500.0 + j as f32 * s); let h = hojd(x, z);
        let e = 6.0; let no = vec3(hojd(x - e, z) - hojd(x + e, z), 2.0 * e, hojd(x, z - e) - hojd(x, z + e)).normalize();
        let mut f = if h < 0.0 { let d = (-h / 8.0).min(1.0); [lerp(0.45, 0.16, d), lerp(0.72, 0.42, d), lerp(0.74, 0.52, d), 0.0] } else { markfarg(mark_typ(x, z, h, no.y), x, z) };
        if h > 0.3 && vag_avst(Vec2::new(x, z)) < 5.0 { f = [0.93, 0.84, 0.64, 0.0]; }
        let l = (no.dot(vec3(-0.6, 0.7, -0.4).normalize()) * 0.75 + 0.45).clamp(0.4, 1.25);
        let l = if h < 0.0 { 1.0 } else { l };
        if vec2(x, z).length() < GAP_R + 4.0 { f = [0.1, 0.08, 0.16, 0.0]; }
        for c in &f[..3] { v.push((c * l * 255.0).clamp(0.0, 255.0) as u8); }
    } }
    v
}
