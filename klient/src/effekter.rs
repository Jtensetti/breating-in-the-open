//! Eld, ånga, stänk, frost, gnistor och vind. En enda partikelpöl, ritad i två anrop.
use karna::brus::Slump;
use karna::kemi::El;
use karna::{Vec3, vec3};

#[derive(Clone, Copy)]
pub struct P { pub pos: Vec3, pub fart: Vec3, pub t: f32, pub liv: f32, pub r0: f32, pub r1: f32, pub farg: [f32; 4], pub form: f32, pub lyft: f32, pub broms: f32, pub ljus: bool }
pub struct Moln { pub p: Vec<P>, pub s: Slump, pub tak: usize }
impl Default for Moln { fn default() -> Self { Moln { p: vec![], s: Slump(3), tak: 3500 } } }
fn c(h: u32, a: f32) -> [f32; 4] { let f = crate::bygg::rgb(h); [f[0], f[1], f[2], a] }
pub fn elfarg(e: El) -> u32 { match e { El::Luft => 0xe8fff8, El::Eld => 0xff8a2a, El::Vatten => 0x4fb8e8, El::Kold => 0xbfeeff, El::Blixt => 0xc89aff } }
impl Moln {
    fn ny(&mut self, p: P) { if self.p.len() < self.tak { self.p.push(p); } }
    fn sp(&mut self, r: f32) -> Vec3 { vec3(self.s.mellan(-r, r), self.s.mellan(-r, r), self.s.mellan(-r, r)) }
    pub fn eld(&mut self, p: Vec3, r: f32) { let q = p + vec3(self.s.mellan(-r, r), 0.1, self.s.mellan(-r, r)); let f = vec3(self.s.mellan(-0.3, 0.3), self.s.mellan(1.4, 2.8), self.s.mellan(-0.3, 0.3)); let l = self.s.mellan(0.45, 0.9); let s = self.s.mellan(0.35, 0.7); let k = [0xffd24a, 0xff8a1e, 0xff5a1a][self.s.n(3)]; self.ny(P { pos: q, fart: f, t: 0.0, liv: l, r0: s, r1: 0.06, farg: c(k, 0.85), form: 1.0, lyft: 1.5, broms: 0.6, ljus: true }); if self.s.f() < 0.18 { let f = f + self.sp(0.8); self.ny(P { pos: q, fart: f, t: 0.0, liv: 1.6, r0: 0.045, r1: 0.02, farg: c(0xffc04a, 1.0), form: 0.0, lyft: 1.8, broms: 0.3, ljus: true }); } if self.s.f() < 0.1 { self.ny(P { pos: q + Vec3::Y, fart: f, t: 0.0, liv: 2.2, r0: 0.4, r1: 1.3, farg: c(0x3a3438, 0.3), form: 2.0, lyft: 0.8, broms: 0.4, ljus: false }); } }
    pub fn anga(&mut self, p: Vec3, r: f32) { let q = p + vec3(self.s.mellan(-r, r), self.s.mellan(0.1, 0.8), self.s.mellan(-r, r)); let f = vec3(self.s.mellan(-0.3, 0.3), self.s.mellan(0.3, 0.9), self.s.mellan(-0.3, 0.3)); self.ny(P { pos: q, fart: f, t: 0.0, liv: 2.0, r0: 0.5, r1: 1.5, farg: c(0xf4fbff, 0.42), form: 2.0, lyft: 0.3, broms: 0.5, ljus: false }); if self.s.f() < 0.12 { self.ny(P { pos: q, fart: f * 1.6, t: 0.0, liv: 1.3, r0: 0.09, r1: 0.03, farg: c(0x9affb0, 1.0), form: 3.0, lyft: 0.5, broms: 0.2, ljus: true }); } }
    pub fn kvav(&mut self, p: Vec3) { let q = p + self.sp(0.9); let f = self.sp(0.25); self.ny(P { pos: q + Vec3::Y * 0.8, fart: f, t: 0.0, liv: 1.8, r0: 0.4, r1: 0.95, farg: c(0x4a3a5a, 0.3), form: 2.0, lyft: 0.1, broms: 0.5, ljus: false }); }
    /// En utandning. Formen säger vilket element det är, inte bara färgen.
    pub fn puff(&mut self, fran: Vec3, dir: Vec3, e: El, kraft: f32) {
        for i in 0..34 { let v = dir * self.s.mellan(9.0, 23.0) * kraft.clamp(0.7, 1.6) + self.sp(2.4); let p = fran + dir * (0.3 + i as f32 * 0.02) + self.sp(0.12); let l = self.s.mellan(0.4, 0.8);
            let (farg, form, r0, r1, lyft, ljus) = match e { El::Eld => ([0xffd24a, 0xff8a1e, 0xff5a1a][i % 3], 1.0, 0.2, 0.7, 2.0, true), El::Vatten => (0x5fc4ee, 4.0, 0.16, 0.12, -9.0, false), El::Kold => (0xd8f6ff, 3.0, 0.14, 0.2, -1.0, true), El::Blixt => (0xd0a8ff, 5.0, 0.35, 0.25, 0.0, true), El::Luft => (0xf2fffa, 6.0, 0.3, 0.75, 0.3, false) };
            self.ny(P { pos: p, fart: v, t: 0.0, liv: l, r0, r1, farg: c(farg, if e == El::Luft { 0.32 } else { 0.85 }), form, lyft, broms: 1.6, ljus }); }
    }
    /// Luft som sugs in mot munnen.
    pub fn in_(&mut self, mun: Vec3, e: Option<El>) { for _ in 0..16 { let d = self.sp(1.0).normalize_or(Vec3::Y); let l = self.s.mellan(1.2, 2.6); let f = e.map_or(0xffffff, elfarg); self.ny(P { pos: mun + d * l, fart: -d * l / 0.38, t: 0.0, liv: 0.38, r0: 0.16, r1: 0.05, farg: c(f, if e.is_some() { 0.9 } else { 0.4 }), form: e.map_or(6.0, |e| match e { El::Eld => 1.0, El::Vatten => 4.0, El::Kold => 3.0, El::Blixt => 5.0, El::Luft => 6.0 }), lyft: 0.0, broms: 0.0, ljus: e.is_some() }); } }
    pub fn small(&mut self, p: Vec3, farg: u32, n: usize, fart: f32, form: f32, r: f32) { for _ in 0..n { let d = self.sp(1.0).normalize_or(Vec3::Y); let v = d * self.s.mellan(fart * 0.3, fart) + Vec3::Y * fart * 0.3; let l = self.s.mellan(0.35, 0.8); self.ny(P { pos: p, fart: v, t: 0.0, liv: l, r0: r, r1: r * 0.2, farg: c(farg, 0.95), form, lyft: -7.0, broms: 1.2, ljus: form != 2.0 }); } }
    pub fn ring(&mut self, p: Vec3, r: f32, farg: u32) { let n = (r * 7.0) as usize; for i in 0..n { let a = i as f32 / n as f32 * 6.2832; let d = vec3(a.cos(), 0.0, a.sin()); self.ny(P { pos: p + d + Vec3::Y * 0.3, fart: d * r / 0.55 + Vec3::Y * 1.5, t: 0.0, liv: 0.6, r0: 0.35, r1: 0.9, farg: c(farg, 0.6), form: 2.0, lyft: -2.0, broms: 0.0, ljus: false }); } }
    pub fn linje(&mut self, a: Vec3, b: Vec3, farg: u32) { let n = (a.distance(b) * 3.0) as usize; for i in 0..n.min(120) { let j = self.sp(0.12); self.ny(P { pos: a.lerp(b, i as f32 / n as f32) + j, fart: j, t: 0.0, liv: 0.35, r0: 0.34, r1: 0.05, farg: c(farg, 0.95), form: 0.0, lyft: 0.0, broms: 0.0, ljus: true }); } }
    pub fn stoft(&mut self, p: Vec3, farg: u32, r: f32) { let q = p + self.sp(r); let f = self.sp(0.35); let l = self.s.mellan(2.5, 5.0); self.ny(P { pos: q, fart: f, t: 0.0, liv: l, r0: 0.05, r1: 0.05, farg: c(farg, 0.9), form: 7.0, lyft: 0.02, broms: 0.0, ljus: true }); }
    pub fn uppvind(&mut self, p: Vec3, r: f32, styrka: f32) { let a = self.s.f() * 6.28; let d = self.s.mellan(0.3, r); let l = self.s.mellan(0.8, 1.6); self.ny(P { pos: p + vec3(a.cos() * d, 0.2, a.sin() * d), fart: vec3(-a.sin() * 1.6, styrka, a.cos() * 1.6), t: 0.0, liv: l, r0: 0.35, r1: 0.6, farg: c(0xe8fff8, 0.3), form: 8.0, lyft: 0.0, broms: 0.0, ljus: false }); }
    pub fn damm(&mut self, p: Vec3, farg: u32) { let f = self.sp(0.7) + Vec3::Y * 0.6; self.ny(P { pos: p, fart: f, t: 0.0, liv: 0.55, r0: 0.12, r1: 0.42, farg: c(farg, 0.4), form: 2.0, lyft: 0.0, broms: 1.5, ljus: false }); }
    pub fn steg(&mut self, dt: f32, vind: Vec3) { for p in &mut self.p { p.t += dt; p.fart.y += p.lyft * dt; let b = (1.0 - p.broms * dt).max(0.0); p.fart *= b; if p.form == 2.0 || p.form == 1.0 || p.form == 7.0 { p.fart += vind * dt * 1.4; } p.pos += p.fart * dt; } self.p.retain(|p| p.t < p.liv); }
}
