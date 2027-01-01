//! Deterministic noise. The whole world is worked out from it, so no landscape is stored or sent.
pub fn hash(x: i32, y: i32) -> f32 {
    let mut h = (x.wrapping_mul(374761393)).wrapping_add(y.wrapping_mul(668265263)) as u32;
    h = (h ^ (h >> 13)).wrapping_mul(1274126177);
    ((h ^ (h >> 16)) & 0xffffff) as f32 / 16777216.0
}
pub fn brus(x: f32, y: f32) -> f32 {
    let (xi, yi) = (x.floor(), y.floor());
    let (u, v) = (x - xi, y - yi);
    let (a, b) = (u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v));
    let (i, j) = (xi as i32, yi as i32);
    let l = |p: f32, q: f32, t: f32| p + (q - p) * t;
    l(l(hash(i, j), hash(i + 1, j), a), l(hash(i, j + 1), hash(i + 1, j + 1), a), b)
}
pub fn fbm(mut x: f32, mut y: f32, oktaver: u32) -> f32 {
    let (mut s, mut a, mut n) = (0.0, 0.5, 0.0);
    for _ in 0..oktaver {
        s += a * brus(x, y);
        n += a;
        x = x * 2.03 + 17.0;
        y = y * 2.03 + 9.0;
        a *= 0.5;
    }
    s / n
}
pub fn lerp(a: f32, b: f32, t: f32) -> f32 { a + (b - a) * t }
/// Smooth step from 0 at a to 1 at b (a may be larger than b).
pub fn mjuk(a: f32, b: f32, v: f32) -> f32 {
    let t = ((v - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}
/// A small random source for the server. Not cryptographic.
#[derive(Clone, Debug)]
pub struct Slump(pub u64);
impl Slump {
    pub fn nasta(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E3779B97F4A7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB);
        z ^ (z >> 31)
    }
    pub fn f(&mut self) -> f32 { (self.nasta() >> 40) as f32 / 16777216.0 }
    pub fn mellan(&mut self, a: f32, b: f32) -> f32 { a + (b - a) * self.f() }
    pub fn n(&mut self, n: usize) -> usize { (self.nasta() % n.max(1) as u64) as usize }
}
