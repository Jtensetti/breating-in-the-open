//! Eld, ånga, stänk, frost, gnistor och vind. En enda partikelpöl, ritad i två anrop.
mod river;
use karna::brus::Slump;
use karna::kemi::El;
use karna::{Vec3, vec3};

#[derive(Clone, Copy)]
pub struct P { pub pos: Vec3, pub fart: Vec3, pub t: f32, pub liv: f32, pub r0: f32, pub r1: f32, pub farg: [f32; 4], pub form: f32, pub lyft: f32, pub broms: f32, pub ljus: bool }
type Kast = (u32, u32); // alias, serverns steg vid bruk
#[derive(Clone, Copy)]
struct Bana {
    id: Kast,
    pos: Vec3, vel: Vec3, el: El, kraft: f32, kvar: f32, ack: f32,
}
pub struct Moln { river: river::Cache, banor: Vec<Bana>, avslutade: std::collections::VecDeque<(Kast, f32)>, pub p: Vec<P>, pub s: Slump, pub tak: usize }
impl Default for Moln { fn default() -> Self { Moln { river: Default::default(), banor: vec![], avslutade: Default::default(), p: vec![], s: Slump(3), tak: 3500 } } }
fn c(h: u32, a: f32) -> [f32; 4] { let f = crate::bygg::rgb(h); [f[0], f[1], f[2], a] }
pub fn elfarg(e: El) -> u32 { match e { El::Luft => 0xe8fff8, El::Eld => 0xff8a2a, El::Vatten => 0x4fb8e8, El::Kold => 0xbfeeff, El::Blixt => 0xc89aff } }
// Separate around the pot, then curl back into the steady column above it.
// Distances here are in the same local space as modeller::hearth.
fn plume_point(height: f32, rise: f32, angle: f32, speed: f32, drift: Vec3) -> Vec3 {
    use karna::brus::mjuk;
    let (x, z) = angle.sin_cos();
    let radius = 0.21 + rise * (0.74 + 0.69 * speed) + 0.12 * (angle * 2.4).sin();
    let y = 0.56 + height * rise;
    let around = mjuk(0.56, 0.74, y) * mjuk(1.86, 1.26, y);
    let radius = radius.max(0.49 * around);
    vec3(x * radius, y, z * radius) + drift * (0.69 * rise * rise)
}

/// Sample a small, continuous plume in the existing particle batches. A wing
/// entering range sees the full column immediately. No emitter state survives
/// a change of room, and these motes never consume the combat particle pool.
pub fn campfire_draft(
    groups: &mut (crate::rita::Grupp, crate::rita::Grupp),
    fire: &karna::varld::Obj, camera: Vec3, time: f64, low: bool,
) {
    use karna::brus::{hash, mjuk};

    let distance = fire.pos.distance(camera);
    let fade = mjuk(58., 40., distance);
    if fade <= 0. { return; }
    let wind = karna::varld::vind(fire.pos, time);
    let drift = vec3(wind.x, 0., wind.y);
    let detail = mjuk(40., 23., distance);
    let count = if low || detail <= 0. { 9 } else { 18 };
    let scale = fire.s;
    for i in 0..count {
        let seed = fire.id as i32;
        let phase = hash(seed, i);
        let speed = hash(i + 31, seed);
        // Keep the world clock in double precision until the cycle wraps.
        let age = (time * (0.25 + 0.12 * speed as f64) + phase as f64).rem_euclid(1.) as f32;
        let rise = age * (0.82 + 0.18 * age);
        let spark = i % 3 == 0;
        let height = if spark { 7. + 5. * speed } else { 17.4 };
        let angle = phase * std::f32::consts::TAU + rise * (3.4 + 2. * speed);
        let pos = fire.pos + plume_point(height, rise, angle, speed, drift) * scale;
        let alpha = fade * mjuk(0., 0.14, age) * mjuk(1., 0.68, age)
            * mjuk(0.9, 2.8, pos.distance_squared(camera))
            * if i < 9 { 1. } else { detail };
        // Additive sparks die first. Pale ash and occasional translucent
        // streaks share the existing drifting dust and updraft silhouettes.
        let (group, form, size, colour) = match i % 3 {
            0 => (&mut groups.1, 0., 0.12 - 0.067 * age, c(0xffad48, 0.87 * alpha)),
            1 => (&mut groups.0, 7., 0.055 + 0.03 * speed, c(0xf3dbbb, 0.52 * alpha)),
            _ => (&mut groups.0, 8., 0.18 + 0.13 * age, c(0xffdb9c, 0.146 * alpha)),
        };
        let apparent = scale * (1. + 0.018 * distance);
        group.lagg(pos, 0., size * apparent, colour, [form, age, 0., 0.]);
    }
}

impl Moln {
    fn ny(&mut self, p: P) { if self.p.len() < self.tak { self.p.push(p); } }
    fn sp(&mut self, r: f32) -> Vec3 { vec3(self.s.mellan(-r, r), self.s.mellan(-r, r), self.s.mellan(-r, r)) }
    pub fn eld(&mut self, p: Vec3, r: f32) { let q = p + vec3(self.s.mellan(-r, r), 0.1, self.s.mellan(-r, r)); let f = vec3(self.s.mellan(-0.3, 0.3), self.s.mellan(1.4, 2.8), self.s.mellan(-0.3, 0.3)); let l = self.s.mellan(0.45, 0.9); let s = self.s.mellan(0.35, 0.7); let k = [0xffd24a, 0xff8a1e, 0xff5a1a][self.s.n(3)]; self.ny(P { pos: q, fart: f, t: 0.0, liv: l, r0: s, r1: 0.06, farg: c(k, 0.85), form: 1.0, lyft: 1.5, broms: 0.6, ljus: true }); if self.s.f() < 0.18 { let f = f + self.sp(0.8); self.ny(P { pos: q, fart: f, t: 0.0, liv: 1.6, r0: 0.045, r1: 0.02, farg: c(0xffc04a, 1.0), form: 0.0, lyft: 1.8, broms: 0.3, ljus: true }); } if self.s.f() < 0.1 { self.ny(P { pos: q + Vec3::Y, fart: f, t: 0.0, liv: 2.2, r0: 0.4, r1: 1.3, farg: c(0x3a3438, 0.3), form: 2.0, lyft: 0.8, broms: 0.4, ljus: false }); } }
    pub fn anga(&mut self, p: Vec3, r: f32) { let q = p + vec3(self.s.mellan(-r, r), self.s.mellan(0.1, 0.8), self.s.mellan(-r, r)); let f = vec3(self.s.mellan(-0.3, 0.3), self.s.mellan(0.3, 0.9), self.s.mellan(-0.3, 0.3)); self.ny(P { pos: q, fart: f, t: 0.0, liv: 2.0, r0: 0.5, r1: 1.5, farg: c(0xf4fbff, 0.42), form: 2.0, lyft: 0.3, broms: 0.5, ljus: false }); if self.s.f() < 0.12 { self.ny(P { pos: q, fart: f * 1.6, t: 0.0, liv: 1.3, r0: 0.09, r1: 0.03, farg: c(0x9affb0, 1.0), form: 3.0, lyft: 0.5, broms: 0.2, ljus: true }); } }
    pub fn kvav(&mut self, p: Vec3) { let q = p + self.sp(0.9); let f = self.sp(0.25); self.ny(P { pos: q + Vec3::Y * 0.8, fart: f, t: 0.0, liv: 1.8, r0: 0.4, r1: 0.95, farg: c(0x8474a0, 0.15), form: 2.0, lyft: 0.1, broms: 0.5, ljus: false }); }
    /// Handens verktyg ger en enda bana. Inga lokala kast före serverns besked.
    pub fn puff(&mut self, id: Kast, pos: Vec3, vel: Vec3, el: El, kraft: f32, kvar: f32) -> bool {
        if kvar <= 0. || self.banor.len() >= self.tak
            || self.banor.iter().any(|b| b.id == id)
            || self.avslutade.iter().any(|s| s.0 == id) { return false; }
        let b = Bana { id, pos, vel, el, kraft, kvar, ack: 0. };
        self.banor.push(b);
        self.spar(b);
        true
    }
    /// Sista spåret hör till serverns träffpunkt. Tidigare partiklar tonar ut
    /// där de redan ligger. Ett sent startpaket får inte väcka banan igen.
    pub fn stopp(&mut self, id: Kast, pos: Vec3) {
        if let Some(i) = self.banor.iter().position(|b| b.id == id) {
            let b = self.banor.swap_remove(i);
            self.spar(Bana { pos, ..b });
        }
        if self.avslutade.len() >= self.tak { self.avslutade.pop_front(); }
        self.avslutade.push_back((id, 3.));
    }
    fn spar(&mut self, b: Bana) {
        let (form, r0, r1, liv, a, ljus) = match b.el {
            El::Luft => (6., 0.14, 0.57, 0.22, 0.50, false),
            El::Eld => (1., 0.22, 0.04, 0.14, 0.94, true),
            El::Vatten => (4., 0.135, 0.05, 0.15, 0.98, false),
            El::Kold => (3., 0.165, 0.045, 0.125, 0.95, true),
            El::Blixt => (5., 0.25, 0.12, 0.105, 0.97, true),
        };
        let r0 = r0 * b.kraft.clamp(0.7,1.35);
        self.ny(P { pos: b.pos, fart: Vec3::ZERO, t: 0., liv, r0, r1, farg: c(elfarg(b.el), a), form, lyft: 0., broms: 0., ljus });
    }
    /// Samma fart och gravitation som i simuleringen. Sampla per tidsenhet
    /// så att antalet spår är oberoende av bildskärmens uppdateringstakt.
    fn banor(&mut self, dt: f32) {
        for (_, tid) in &mut self.avslutade { *tid -= dt; }
        while self.avslutade.front().is_some_and(|s| s.1 <= 0.) { self.avslutade.pop_front(); }
        for i in 0..self.banor.len() {
            let mut b = self.banor[i];
            b.ack += dt;
            while b.kvar > 0. {
                let steg = b.kvar.min(1. / 60.);
                if b.ack < steg { break; }
                karna::verktyg::steg(&mut b.pos, &mut b.vel, b.el, steg);
                b.ack -= steg;
                b.kvar -= steg;
                self.spar(b);
            }
            self.banor[i] = b;
        }
        self.banor.retain(|b| b.kvar > 0.);
    }
    /// Stänk vid flaskhalsen, issplitter i skopan, gnistor vid spetsen.
    pub fn fyll(&mut self, spets: Vec3, e: El) {
        let form = match e { El::Eld => 1., El::Vatten => 4., El::Kold => 3., El::Blixt => 5., El::Luft => return };
        for _ in 0..7 {
            let fart = self.sp(0.54) + Vec3::Y * 0.4;
            let liv = self.s.mellan(0.12,0.28);
            self.ny(P { pos: spets, fart, t: 0., liv, r0: 0.063, r1: 0.014,
                farg: c(elfarg(e), 0.92), form, lyft: -5.2, broms: 1.2, ljus: e != El::Vatten });
        }
    }
    pub fn small(&mut self, p: Vec3, farg: u32, n: usize, fart: f32, form: f32, r: f32) { for _ in 0..n { let d = self.sp(1.0).normalize_or(Vec3::Y); let v = d * self.s.mellan(fart * 0.3, fart) + Vec3::Y * fart * 0.3; let l = self.s.mellan(0.35, 0.8); self.ny(P { pos: p, fart: v, t: 0.0, liv: l, r0: r, r1: r * 0.2, farg: c(farg, 0.95), form, lyft: -7.0, broms: 1.2, ljus: form != 2.0 }); } }
    pub fn ring(&mut self, p: Vec3, r: f32, farg: u32) { let n = (r * 7.0) as usize; for i in 0..n { let a = i as f32 / n as f32 * 6.2832; let d = vec3(a.cos(), 0.0, a.sin()); self.ny(P { pos: p + d + Vec3::Y * 0.3, fart: d * r / 0.55 + Vec3::Y * 1.5, t: 0.0, liv: 0.6, r0: 0.35, r1: 0.9, farg: c(farg, 0.6), form: 2.0, lyft: -2.0, broms: 0.0, ljus: false }); } }
    pub fn linje(&mut self, a: Vec3, b: Vec3, farg: u32) { let n = (a.distance(b) * 3.0) as usize; for i in 0..n.min(120) { let j = self.sp(0.12); self.ny(P { pos: a.lerp(b, i as f32 / n as f32) + j, fart: j, t: 0.0, liv: 0.35, r0: 0.34, r1: 0.05, farg: c(farg, 0.95), form: 0.0, lyft: 0.0, broms: 0.0, ljus: true }); } }
    pub fn stoft(&mut self, p: Vec3, farg: u32, r: f32) { let q = p + self.sp(r); let f = self.sp(0.35); let l = self.s.mellan(2.5, 5.0); self.ny(P { pos: q, fart: f, t: 0.0, liv: l, r0: 0.05, r1: 0.05, farg: c(farg, 0.9), form: 7.0, lyft: 0.02, broms: 0.0, ljus: true }); }
    pub fn uppvind(&mut self, p: Vec3, r: f32, styrka: f32) { let a = self.s.f() * 6.28; let d = self.s.mellan(0.3, r); let l = self.s.mellan(0.8, 1.6); self.ny(P { pos: p + vec3(a.cos() * d, 0.2, a.sin() * d), fart: vec3(-a.sin() * 1.6, styrka, a.cos() * 1.6), t: 0.0, liv: l, r0: 0.35, r1: 0.6, farg: c(0xe8fff8, 0.3), form: 8.0, lyft: 0.0, broms: 0.0, ljus: false }); }
    pub fn splash(&mut self, at: Vec3, colour: u32, count: usize) {
        for _ in 0..count {
            let v = self.sp(1.3).with_y(self.s.mellan(0.9, 1.8));
            self.ny(P { pos: at + Vec3::Y * 0.05, fart: v, t: 0., liv: 2.*v.y/10.,
                r0: 0.061, r1: 0.033, farg: c(colour, 0.84), form: 4., lyft: -10.,
                broms: 0., ljus: false });
        }
    }

    /// Keep a full-strength shower below 100 active streaks and leave
    /// the remaining capacity for held tools and encounter effects.
    pub fn shower(&mut self, origin: Vec3, wind: Vec3, rate: f32, dt: f32, exposed: impl Fn(Vec3) -> bool) {
        let available = (self.tak / 2).saturating_sub(self.p.len());
        let count = (rate * 160. * dt.min(0.1) + self.s.f()) as usize;
        for _ in 0..count.min(available) {
            let offset = self.sp(6.).with_y(self.s.mellan(4., 7.));
            let v = (wind * 0.18).with_y(-self.s.mellan(12., 16.));
            let life = -offset.y / v.y;
            if !exposed(origin + offset) || !exposed(origin + offset + v * life) { continue; }
            self.ny(P { pos: origin + offset, fart: v, t: 0., liv: life,
                r0: 0.090, r1: 0.055, farg: c(0xbadce9, 0.58), form: 9., lyft: 0.,
                broms: 0., ljus: false });
        }
    }
    pub fn damm(&mut self, p: Vec3, farg: u32) { let f = self.sp(0.7) + Vec3::Y * 0.6; self.ny(P { pos: p, fart: f, t: 0.0, liv: 0.55, r0: 0.12, r1: 0.42, farg: c(farg, 0.4), form: 2.0, lyft: 0.0, broms: 1.5, ljus: false }); }
    pub fn steg(&mut self, dt: f32, vind: Vec3) { for p in &mut self.p { p.t += dt; p.fart.y += p.lyft * dt; let b = (1.0 - p.broms * dt).max(0.0); p.fart *= b; if p.form == 2.0 || p.form == 1.0 || p.form == 7.0 { p.fart += vind * dt * 1.4; } p.pos += p.fart * dt; } self.p.retain(|p| p.t < p.liv); self.banor(dt); }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn showers_leave_room_for_tool_effects_and_stop_when_sheltered() {
        let mut pool = Moln::default();
        for _ in 0..240 {
            pool.shower(Vec3::ZERO, Vec3::X, 1., 1./60., |_| true);
            pool.steg(1./60., Vec3::ZERO);
            assert!(pool.p.len() < 100);
        }
        assert!(!pool.p.is_empty());
        pool.shower(Vec3::ZERO, Vec3::X, 0., 1., |_| true);
        pool.steg(0.65, Vec3::ZERO);
        assert!(pool.p.is_empty());
        pool.shower(Vec3::ZERO, Vec3::X, 1., 0.1, |_| false);
        assert!(pool.p.is_empty());
        pool.shower(Vec3::ZERO, Vec3::X, 1., 0.1, |q| q.x > 0.);
        assert!(!pool.p.is_empty() && pool.p.iter().all(|p| p.pos.x > 0.));
        pool.steg(0.65, Vec3::ZERO);
        pool.splash(Vec3::ZERO, 0x935e46, 3);
        assert!(pool.p.iter().all(|p| !p.ljus && p.fart.y > 0. && p.lyft < 0.));
    }

    #[test]
    fn sparks_clear_the_hanging_pot_and_stay_inside_the_thermal() {
        for height in [7., 12., 17.4] {
            for i in 0..96 {
                let angle = std::f32::consts::TAU * i as f32 / 96.;
                let radial = vec3(angle.sin(), 0., angle.cos());
                for drift in [-radial, Vec3::ZERO, radial] {
                    for j in 0..=180 {
                        for speed in [0., 1.] {
                            let q = plume_point(height, j as f32 / 180., angle, speed, drift);
                            let r = q.x.hypot(q.z);
                            assert!(q.y < 18. && r < 2.6);
                            if (0.745..=1.156).contains(&q.y) { assert!(r > 0.43); }
                        }
                    }
                }
            }
        }
    }
    #[test]
    fn tidigt_stopp_galler_bara_ratt_kast_och_ratt_person() {
        let mut m = Moln::default();
        let kast = |m: &mut Moln, id: Kast, x: f32| m.puff(id, Vec3::X*x, Vec3::Z, El::Vatten, 1., 1.);
        assert!(kast(&mut m, (0, 42), 0.));
        assert!(kast(&mut m, (7, 42), 7.));
        assert!(kast(&mut m, (0, 51), 12.));
        m.steg(0.1, Vec3::ZERO);
        let hit = vec3(0., -0.07, 0.11);
        m.stopp((0, 42), hit);
        assert_eq!(m.p.last().unwrap().pos, hit);
        let n = m.p.len();
        m.stopp((0, 42), hit);
        assert_eq!(m.p.len(), n);
        assert!(!kast(&mut m, (0, 42), 0.));
        m.stopp((8, 42), hit);
        assert!(!kast(&mut m, (8, 42), 8.));
        m.steg(0.25, Vec3::ZERO);
        assert_eq!(m.banor.len(), 2);
        assert!(m.p.iter().all(|p| p.pos.x != 0.));
        for x in [7.,12.] {
            assert!(m.p.iter().any(|p| p.pos.x == x && p.pos.z > 0.3));
        }
    }
    #[test]
    fn kast_borjar_i_hand_och_foljer_serverns_bana() {
        let p = karna::verktyg::grepp(Vec3::ZERO,Vec3::Z);
        for el in El::ALLA {
            let (fart, tid) = karna::verktyg::bana(el, 1.);
            let mut moln = Moln::default();
            let v = Vec3::Z * fart;
            assert!(moln.puff((0, 27), p, v, el, 1., tid));
            assert_eq!(moln.p[0].pos, p);
            for _ in 0..(tid * 144.) as usize + 3 { moln.steg(1./144.,Vec3::ZERO); }
            let (mut mal, mut slut) = (p,v);
            karna::verktyg::steg(&mut mal, &mut slut, el, tid);
            assert!(moln.banor.is_empty());
            assert!(moln.p.last().unwrap().pos.distance(mal) < 0.001);
        }
    }
}
