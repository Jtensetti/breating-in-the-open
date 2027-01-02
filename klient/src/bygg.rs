//! Builds triangles. Everything in the game is shaped here in code, so nothing is taken from elsewhere.
use karna::brus::hash;
use karna::{Vec3, vec3};

/// What the surface is. The shader colours cloth by people and skin by person.
pub const RAK: f32 = 0.0;
/// Forged iron. Every smith's pigment gets it without asking, see `B::f`.
pub const JARN: f32 = 20.0;
const IRONS: [u32; 5] = [0x373245, 0x38434b, 0x3c3942, 0x3e3442, 0x4b5266];
pub const TYG: f32 = 1.0;
pub const HUD: f32 = 2.0;
pub const HAR: f32 = 3.0;
pub const GLOD: f32 = 4.0;
pub const BLAD: f32 = 5.0;
/// Foliage that belongs to one rounded crown. Still 5 when rounded, see tree.gdshader.
pub const CROWN: f32 = 5.25;
/// Needles on a bough. Still 5 when rounded.
pub const NEEDLE: f32 = 5.4;
/// Added to the leaf kind in a corner where the foliage should fray away.
pub const FRAY: f32 = 0.08;
/// Window glass seen from the street. The second kind has a lamp behind it.
pub const PANE: f32 = 15.0;
pub const LAMP_PANE: f32 = 16.0;
/// Glass with the hearth of Crow's Rest behind it. It glows by day as well.
pub const HEARTH_PANE: f32 = 19.0;
/// An oiled paper blind that rolls down from the head of the window at dusk.
pub const BLIND: f32 = 17.0;
/// The upper side of a roof, where snow and ash settle. Otherwise plain.
pub const ROOF: f32 = 18.0;

/// Weathered rock. Said outright, since moss would hide the grey that tells stone from paint.
pub const ROCK: f32 = 22.0;

/// The joint number of hanging cloth. Its data is the drop and the length.
pub const HUNG: f32 = 14.0;

#[derive(Clone, Default)]
pub struct Nat { pub p: Vec<Vec3>, pub n: Vec<Vec3>, pub f: Vec<[f32; 4]>, pub uv: Vec<[f32; 2]>, pub led: Vec<[f32; 4]> }
impl Nat {
    pub fn tom(&self) -> bool { self.p.is_empty() }
    /// Cuts every triangle from `from` on with a side longer than `side` into four.
    fn split(&mut self, from: usize, side: f32) {
        for t in (from..self.p.len()).step_by(3) {
            let p = [self.p[t], self.p[t + 1], self.p[t + 2]];
            if (0..3).all(|i| p[i].distance(p[(i + 1) % 3]) <= side) { continue; }
            let mid = [(p[0] + p[1]) * 0.5, (p[1] + p[2]) * 0.5, (p[2] + p[0]) * 0.5];
            for q in [[mid[0], p[1], mid[1]], [mid[2], mid[1], p[2]], mid] {
                for v in q {
                    self.p.push(v); self.n.push(self.n[t]); self.f.push(self.f[t]); self.uv.push(self.uv[t]); self.led.push(self.led[t]);
                }
            }
            (self.p[t + 1], self.p[t + 2]) = (mid[0], mid[2]);
        }
    }
    /// Turns the facets of wood and stone into one worn surface. Corners that meet
    /// share a normal and a tone unless the surface folds by more than some 75 degrees.
    pub fn round(mut self) -> Self { self.weld(0); self }
    /// The same for everything from corner `from` on.
    pub fn weld(&mut self, from: usize) {
        let key = |p: Vec3| (p * 500.0).round().as_ivec3().to_array();
        let mut meet: std::collections::HashMap<([i32; 3], u32), Vec<usize>> = Default::default();
        for i in from..self.p.len() { meet.entry((key(self.p[i]), self.uv[i][1].to_bits())).or_default().push(i); }
        let (n, f) = (self.n.clone(), self.f.clone());
        for group in meet.values() {
            for &i in group {
                let (mut out, mut tone, mut count) = (Vec3::ZERO, [0.0; 3], 0.0);
                for &j in group.iter().filter(|&&j| n[i].dot(n[j]) > 0.25) {
                    out += n[j];
                    for c in 0..3 { tone[c] += f[j][c]; }
                    count += 1.0;
                }
                self.n[i] = out.normalize_or(n[i]);
                for c in 0..3 { self.f[i][c] = tone[c] / count; }
            }
        }
    }
    /// Turns the facets of a tree's foliage into one soft mass. Corners that meet
    /// share a normal and a tone, every normal leans out from the heart of the
    /// crown, and the underside sinks into shade.
    pub fn soften(mut self) -> Self {
        let leaves: Vec<usize> = (0..self.p.len()).filter(|&i| (BLAD..CROWN).contains(&self.uv[i][1]) || (NEEDLE..5.5).contains(&self.uv[i][1])).collect();
        if leaves.is_empty() { return self; }
        let (mut lo, mut hi) = (Vec3::splat(f32::MAX), Vec3::splat(f32::MIN));
        let mut shared: std::collections::HashMap<[i32; 3], (Vec3, [f32; 3], f32)> = Default::default();
        let key = |p: Vec3| (p * 200.0).round().as_ivec3().to_array();
        for &i in &leaves {
            (lo, hi) = (lo.min(self.p[i]), hi.max(self.p[i]));
            let s = shared.entry(key(self.p[i])).or_default();
            s.0 += self.n[i];
            for c in 0..3 { s.1[c] += self.f[i][c]; }
            s.2 += 1.0;
        }
        let (heart, half) = ((lo + hi) * 0.5, ((hi - lo) * 0.5).max(Vec3::splat(0.01)));
        for i in leaves {
            let (n, f, count) = shared[&key(self.p[i])];
            let out = ((self.p[i] - heart) / half).normalize_or(Vec3::Y);
            self.n[i] = (n.normalize_or_zero() * 0.9 + out + Vec3::Y * 0.15).normalize_or(Vec3::Y);
            let shade = 0.66 + 0.40 * ((self.p[i].y - lo.y) / (half.y * 2.0)).clamp(0.0, 1.0);
            for c in 0..3 { self.f[i][c] = (f[c] / count * shade).min(1.0); }
            if self.uv[i][1] < CROWN { self.uv[i][1] += CROWN - BLAD; }
        }
        self
    }
}

#[derive(Clone, Copy)]
pub struct M4 { pub x: Vec3, pub y: Vec3, pub z: Vec3, pub o: Vec3 }
impl M4 {
    pub const ETT: M4 = M4 { x: Vec3::X, y: Vec3::Y, z: Vec3::Z, o: Vec3::ZERO };
    pub fn v(&self, p: Vec3) -> Vec3 { self.x * p.x + self.y * p.y + self.z * p.z }
    pub fn p(&self, p: Vec3) -> Vec3 { self.v(p) + self.o }
    pub fn mul(&self, b: &M4) -> M4 { M4 { x: self.v(b.x), y: self.v(b.y), z: self.v(b.z), o: self.p(b.o) } }
    pub fn flytt(o: Vec3) -> M4 { M4 { o, ..M4::ETT } }
    pub fn rx(a: f32) -> M4 { let (s, c) = a.sin_cos(); M4 { x: Vec3::X, y: vec3(0.0, c, s), z: vec3(0.0, -s, c), o: Vec3::ZERO } }
    pub fn ry(a: f32) -> M4 { let (s, c) = a.sin_cos(); M4 { x: vec3(c, 0.0, -s), y: Vec3::Y, z: vec3(s, 0.0, c), o: Vec3::ZERO } }
    pub fn rz(a: f32) -> M4 { let (s, c) = a.sin_cos(); M4 { x: vec3(c, s, 0.0), y: vec3(-s, c, 0.0), z: Vec3::Z, o: Vec3::ZERO } }
}
pub fn rgb(h: u32) -> [f32; 3] { [(h >> 16 & 255) as f32 / 255.0, (h >> 8 & 255) as f32 / 255.0, (h & 255) as f32 / 255.0] }

pub struct B { pub nat: Nat, pub m: M4, pub farg: [f32; 3], pub ben: f32, pub mask: f32, pub led: [f32; 4], pub ton: f32,
    /// The material draws both sides, so `duk` needs only one.
    pub thin: bool }
impl Default for B { fn default() -> Self { B { nat: Nat::default(), m: M4::ETT, farg: [1.0; 3], ben: 0.0, mask: RAK, led: [0.0, 0.0, 0.0, -99.0], ton: 0.06, thin: false } } }
impl B {
    pub fn ny() -> Self { Self::default() }
    pub fn f(&mut self, h: u32) -> &mut Self { self.farg = rgb(h); self.mask = if IRONS.contains(&h) { JARN } else { RAK }; self }
    pub fn mask(&mut self, m: f32) -> &mut Self { self.mask = m; self }
    /// Choose a bone: the joint that everything after this hangs from.
    pub fn ben(&mut self, b: i32, led: Vec3, kna: f32) -> &mut Self { self.ben = b as f32; self.led = [led.x, led.y, led.z, kna]; self }
    /// Marks what `f` draws facing the sky as open to snow and ash.
    pub fn under_sky(&mut self, f: impl FnOnce(&mut B)) -> &mut Self {
        let from = self.nat.uv.len();
        f(self);
        for (uv, n) in self.nat.uv[from..].iter_mut().zip(&self.nat.n[from..]) { if uv[1] == RAK && n.y > 0.2 { uv[1] = ROOF; } }
        self
    }
    pub fn kropp(&mut self) -> &mut Self { self.ben(0, Vec3::ZERO, -99.0) }
    pub fn med(&mut self, m: M4, f: impl FnOnce(&mut B)) -> &mut Self { let g = self.m; self.m = g.mul(&m); f(self); self.m = g; self }
    pub fn vid(&mut self, o: Vec3, f: impl FnOnce(&mut B)) -> &mut Self { self.med(M4::flytt(o), f) }
    /// One triangle. Godot draws the front clockwise.
    pub fn tri(&mut self, a: Vec3, b: Vec3, c: Vec3) {
        let (a, b, c) = (self.m.p(a), self.m.p(b), self.m.p(c));
        let n = (b - a).cross(c - a).normalize_or_zero();
        if n == Vec3::ZERO { return; }
        // Small differences in tone between faces give a hand-painted feel
        let t = 1.0 + (hash((a.x * 91.0 + b.y * 57.0) as i32, (c.z * 73.0 + a.y * 31.0) as i32) - 0.5) * 2.0 * self.ton;
        for p in [a, c, b] {
            self.nat.p.push(p); self.nat.n.push(n);
            self.nat.f.push([(self.farg[0] * t).min(1.0), (self.farg[1] * t).min(1.0), (self.farg[2] * t).min(1.0), 1.0]);
            self.nat.uv.push([self.ben, self.mask]); self.nat.led.push(self.led);
        }
    }
    pub fn fyr(&mut self, a: Vec3, b: Vec3, c: Vec3, d: Vec3) { self.tri(a, b, c); self.tri(a, c, d); }
    /// A box that can narrow upwards. `m` is the middle of the bottom.
    pub fn tapp(&mut self, m: Vec3, b: (f32, f32), t: (f32, f32), h: f32) -> &mut Self {
        let q = |s: (f32, f32), y: f32, i: usize| m + vec3(s.0 * [-1.0, 1.0, 1.0, -1.0][i], y, s.1 * [1.0, 1.0, -1.0, -1.0][i]);
        for i in 0..4 { let j = (i + 1) % 4; self.fyr(q(b, 0.0, i), q(b, 0.0, j), q(t, h, j), q(t, h, i)); }
        self.fyr(q(t, h, 0), q(t, h, 1), q(t, h, 2), q(t, h, 3));
        self.fyr(q(b, 0.0, 3), q(b, 0.0, 2), q(b, 0.0, 1), q(b, 0.0, 0));
        self
    }
    pub fn lada(&mut self, m: Vec3, hx: f32, hy: f32, hz: f32) -> &mut Self { self.tapp(m - Vec3::Y * hy, (hx, hz), (hx, hz), hy * 2.0) }
    /// A cone or cut cone along y, from the bottom m.
    pub fn kon(&mut self, m: Vec3, r0: f32, r1: f32, h: f32, n: usize) -> &mut Self { self.ror(m, m + Vec3::Y * h, r0, r1, n) }
    /// A tapering tube between two points.
    pub fn ror(&mut self, a: Vec3, b: Vec3, r0: f32, r1: f32, n: usize) -> &mut Self {
        let d = (b - a).normalize_or(Vec3::Y);
        let u = if d.y.abs() > 0.9 { vec3(1.0, 0.0, 0.0).cross(d).normalize() } else { Vec3::Y.cross(d).normalize() };
        let v = d.cross(u);
        let q = |c: Vec3, r: f32, i: usize| { let t = (i % n) as f32 / n as f32 * 6.2832; c + (u * t.cos() + v * t.sin()) * r };
        for i in 0..n {
            if r1 > 0.001 { self.fyr(q(a, r0, i), q(a, r0, i + 1), q(b, r1, i + 1), q(b, r1, i)); self.tri(b, q(b, r1, i), q(b, r1, i + 1)); } else { self.tri(q(a, r0, i), q(a, r0, i + 1), b); }
            if r0 > 0.001 { self.tri(a, q(a, r0, i + 1), q(a, r0, i)); }
        }
        self
    }
    /// An angular ball. `skrov` makes it uneven like stone or leaves.
    pub fn klot(&mut self, m: Vec3, r: Vec3, del: u32, skrov: f32) -> &mut Self {
        let fro = (m.x * 13.0 + m.y * 7.0 + m.z * 29.0) as i32;
        let f = move |p: Vec3| m + p * r * (1.0 + (hash((p.x * 40.0).round() as i32 + fro, (p.y * 40.0).round() as i32 * 131 + (p.z * 40.0).round() as i32) - 0.5) * 2.0 * skrov);
        self.sphere(del, &f)
    }
    /// Twenty faces halved `del` times. `f` places each direction from the middle.
    pub fn sphere(&mut self, del: u32, f: &dyn Fn(Vec3) -> Vec3) -> &mut Self {
        let t = 1.618034f32;
        let h: [Vec3; 12] = [vec3(-1.0, t, 0.0), vec3(1.0, t, 0.0), vec3(-1.0, -t, 0.0), vec3(1.0, -t, 0.0), vec3(0.0, -1.0, t), vec3(0.0, 1.0, t), vec3(0.0, -1.0, -t), vec3(0.0, 1.0, -t), vec3(t, 0.0, -1.0), vec3(t, 0.0, 1.0), vec3(-t, 0.0, -1.0), vec3(-t, 0.0, 1.0)].map(|p| p.normalize());
        const Y: [[usize; 3]; 20] = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
        fn dela(b: &mut B, a: Vec3, c: Vec3, d: Vec3, n: u32, f: &dyn Fn(Vec3) -> Vec3) {
            if n == 0 { b.tri(f(a), f(c), f(d)); return; }
            let (x, y, z) = (((a + c) / 2.0).normalize(), ((c + d) / 2.0).normalize(), ((d + a) / 2.0).normalize());
            dela(b, a, x, z, n - 1, f); dela(b, x, c, y, n - 1, f); dela(b, z, y, d, n - 1, f); dela(b, x, y, z, n - 1, f);
        }
        for y in Y { dela(self, h[y[0]], h[y[1]], h[y[2]], del, f); }
        self
    }
    /// A flat ring or wheel around the z axis.
    pub fn hjul(&mut self, m: Vec3, r: f32, tj: f32, bredd: f32, n: usize) -> &mut Self {
        for i in 0..n {
            let vinkel = |k: usize| (k % n) as f32 * std::f32::consts::TAU / n as f32;
            let (a, b) = (vinkel(i + 1), vinkel(i));
            let q = |a: f32, r: f32, z: f32| m + vec3(a.cos() * r, a.sin() * r, z);
            self.fyr(q(a, r, bredd), q(b, r, bredd), q(b, r, -bredd), q(a, r, -bredd)); self.fyr(q(b, r - tj, bredd), q(a, r - tj, bredd), q(a, r - tj, -bredd), q(b, r - tj, -bredd));
            self.fyr(q(a, r - tj, bredd), q(b, r - tj, bredd), q(b, r, bredd), q(a, r, bredd)); self.fyr(q(b, r - tj, -bredd), q(a, r - tj, -bredd), q(a, r, -bredd), q(b, r, -bredd)); }
        self
    }
    /// Cloth that hangs from its upper edge. The lower it is, the further the
    /// wind carries it, and its trim goes with it. See figur.gdshader.
    pub fn hung(&mut self, f: impl FnOnce(&mut B)) -> &mut Self {
        let from = self.nat.p.len();
        f(self);
        let y = || self.nat.p[from..].iter().map(|p| p.y);
        let (low, high) = (y().fold(f32::MAX, f32::min), y().fold(f32::MIN, f32::max));
        for i in from..self.nat.p.len() {
            self.nat.uv[i][0] = HUNG;
            self.nat.led[i] = [high - self.nat.p[i].y, high - low, 0., -99.];
        }
        self
    }
    /// Hung cloth with joints to bend at. For the large banners, which would swing like boards.
    pub fn folds(&mut self, f: impl FnOnce(&mut B)) -> &mut Self {
        self.hung(|b| {
            let from = b.nat.p.len();
            f(b);
            for _ in 0..2 { b.nat.split(from, 0.85); }
        })
    }
    /// Thin cloth that shows from both sides.
    pub fn duk(&mut self, a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> &mut Self { self.fyr(a, b, c, d); if !self.thin { self.fyr(d, c, b, a); } self }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn hung_cloth_is_held_at_the_top() {
        let mut b = B::ny();
        b.folds(|b| { b.duk(vec3(0., 3., 0.), vec3(1., 3., 0.), vec3(1., 1., 0.), vec3(0., 1., 0.)); });
        for (p, led) in b.nat.p.iter().zip(&b.nat.led) { assert_eq!(led[..2], [3. - p.y, 2.]); }
        // It bends in the middle, and no corner of the cut has turned over or gone missing.
        assert!(b.nat.p.iter().any(|p| p.y == 2.));
        let area: f32 = b.nat.p.chunks(3).map(|t| (t[1] - t[0]).cross(t[2] - t[0]).length() * 0.5).sum();
        assert!((area - 4.).abs() < 1e-4, "{area}");
        for (t, n) in b.nat.p.chunks(3).zip(b.nat.n.chunks(3)) { assert!((t[1] - t[0]).cross(t[2] - t[0]).dot(n[0]) < 0.); }
    }
    #[test]
    fn hjulets_utsidor_vander_utat() {
        let mut b = B::ny();
        b.hjul(Vec3::ZERO, 1., 0.2, 0.1, 16);
        let m = &b.nat;
        for i in (0..m.p.len()).step_by(3) {
            let p = (m.p[i] + m.p[i+1] + m.p[i+2]) / 3.;
            let n = m.n[i];
            let sida = if n.z.abs() > 0.5 { p.z * n.z } else {
                let v = vec3(p.x,p.y,0.);
                n.dot(v) * (v.length()-0.9)
            };
            assert!(sida > 0., "Face turned the wrong way at {p}");
        }
    }
}

#[test]
fn a_softened_crown_is_one_mass_and_the_trunk_is_left_alone() {
    let raw = crate::modeller::ecology::mesh(karna::varld::ecology::Kind::Oak, 0);
    let soft = raw.clone().soften();
    assert_eq!(raw.p, soft.p);
    let mut tone = std::collections::HashMap::new();
    let mut crown = 0;
    for i in 0..soft.p.len() {
        // Leaves, and the corners of a spray that fray away.
        if !(BLAD..CROWN).contains(&raw.uv[i][1]) {
            assert_eq!((raw.n[i], raw.f[i], raw.uv[i]), (soft.n[i], soft.f[i], soft.uv[i]));
            continue;
        }
        crown += 1;
        assert!(soft.uv[i][1] == raw.uv[i][1] + CROWN - BLAD && (soft.n[i].length() - 1.0).abs() < 1e-3);
        let here = (soft.n[i], soft.f[i]);
        let key = (soft.p[i] * 200.0).round().as_ivec3().to_array();
        assert_eq!(*tone.entry(key).or_insert(here), here, "a crown corner shows its facets");
    }
    assert!(crown > 100);
}
