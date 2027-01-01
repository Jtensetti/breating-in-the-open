//! What hangs in a hall's air: light through an opening, the glow a fire throws on
//! stone, steam over its source and falling water or metal. One mesh, one draw call,
//! shaped and moved by hall_air.gdshader.
use crate::bygg::rgb;
use karna::{Vec3, vec3};

const SHAFT: f32 = 0.;
const GLOW: f32 = 1.;
const PLUME: f32 = 2.;
const FALL: f32 = 3.;

#[derive(Default)]
pub struct Air { pub p: Vec<Vec3>, pub n: Vec<Vec3>, pub f: Vec<[f32; 4]>, pub uv: Vec<[f32; 2]>, pub wide: Vec<[f32; 2]> }
impl Air {
    /// Four corners with their place across and along. `half` is set for strips
    /// that turn to face the eye about the axis `n`.
    fn quad(&mut self, kind: f32, q: [(Vec3, f32, f32, f32); 4], n: Vec3, colour: u32, strength: f32) {
        let c = rgb(colour);
        for k in [0, 1, 2, 0, 2, 3] {
            let (p, u, v, half) = q[k];
            self.p.push(p); self.n.push(n); self.f.push([c[0], c[1], c[2], strength]);
            self.uv.push([kind * 2. + u, v]); self.wide.push([half, 0.]);
        }
    }
    fn strip(&mut self, kind: f32, from: Vec3, to: Vec3, w: (f32, f32), colour: u32, strength: f32) {
        // Broken into lengths, so a wide end never shears a narrow one.
        let n = (to - from).normalize_or(Vec3::Y);
        for k in 0..4 {
            let (a, b) = (k as f32 / 4., (k + 1) as f32 / 4.);
            let (p, q) = (from.lerp(to, a), from.lerp(to, b));
            let (r, s) = (w.0 + (w.1 - w.0) * a, w.0 + (w.1 - w.0) * b);
            self.quad(kind, [(p, 0., a, -r), (p, 1., a, r), (q, 1., b, s), (q, 0., b, -s)], n, colour, strength);
        }
    }
    /// Daylight that comes in at `from` and lands at `to`.
    pub fn shaft(&mut self, from: Vec3, to: Vec3, w: (f32, f32), colour: u32, strength: f32) { self.strip(SHAFT, from, to, w, colour, strength); }
    /// Steam or smoke that rises from `from` and is gone at `to`.
    pub fn plume(&mut self, from: Vec3, to: Vec3, w: (f32, f32), colour: u32, strength: f32) { self.strip(PLUME, from, to, w, colour, strength); }
    /// Light that a fire lays on a surface. `u` and `v` reach from the middle to its rim.
    pub fn glow(&mut self, mid: Vec3, u: Vec3, v: Vec3, colour: u32, strength: f32) {
        self.quad(GLOW, [(mid - u - v, 0., 0., 0.), (mid + u - v, 1., 0., 0.), (mid + u + v, 1., 1., 0.), (mid - u + v, 0., 1., 0.)], Vec3::Y, colour, strength);
    }
    /// The same on a level floor, just clear of the paving.
    pub fn floor(&mut self, at: Vec3, r: f32, colour: u32, strength: f32) { self.glow(at, Vec3::X * r, Vec3::Z * r, colour, strength); }
    /// Water or molten metal that drops `h` from a lip. `half` runs along the lip.
    pub fn fall(&mut self, lip: Vec3, half: Vec3, h: f32, colour: u32, strength: f32) {
        let low = vec3(0., -h, 0.);
        self.quad(FALL, [(lip - half, 0., 0., 0.), (lip + half, 1., 0., 0.), (lip + half * 1.1 + low, 1., h / 8., 0.), (lip - half * 1.1 + low, 0., h / 8., 0.)], Vec3::Y, colour, strength);
    }
}
