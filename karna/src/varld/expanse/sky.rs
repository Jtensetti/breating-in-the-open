//! The wind trains of the High Drift. Index outlines, never meshes or actors.
//! A single polygon and its homothetic rings drive both rendering and footing.
use super::reach;
use crate::brus::hash;
use crate::varld::{HALF_WORLD, Hinder, LOCAL_HALF};
use glam::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::f32::consts::TAU;
use std::sync::OnceLock;

pub const SIDES: usize = 48;
const SECTOR: f32 = 2048.;
pub const SIGHTS: &[&str] = &[
    "The Wick Above",
    "The Diver's Perch",
    "Ovenbird Roost",
    "The Keel in the Clouds",
    "The White Pennant",
    "The Spinnaker",
    "Coalwing",
    "The Lamplighter",
    "The Sounding Board",
    "The Tarnished Cup",
    "The Ash Crown",
    "Sky Larch",
    "The Winter Loft",
    "Saltglass",
    "A Cinder Adrift",
    "The Wick Basket",
    "The Bellows",
    "Last Light",
    "The Sickle",
    "Apple Pip",
];

#[derive(Clone, Copy, Debug)]
pub struct Isle {
    pub centre: Vec2,
    pub base: f32,
    pub radius: f32,
    phase: f32,
    rise: f32,
}

impl Isle {
    pub fn outline(self, j: usize) -> Vec2 {
        let a = TAU * (j % SIDES) as f32 / SIDES as f32;
        let t = a - self.phase;
        Vec2::from_angle(a)
            * self.radius
            * (0.79
                + 0.125 * (2. * t).cos()
                + 0.055 * (3. * t + self.phase).sin()
                + 0.03 * (7. * t).cos())
    }

    /// The crown, shoulder, terrace, rim and three narrowing cliff bands.
    pub fn rings(self) -> [(f32, f32); 7] {
        let h = self.rise;
        let drop = self.radius * 0.48;
        [
            (0., h),
            (0.37, 0.93 * h),
            (0.61, 0.24 * h),
            (1., 0.),
            (0.88, -0.36 * drop),
            (0.49, -0.65 * drop),
            (0., -drop),
        ]
    }

    // Projection onto an edge normal gives the radial fraction for every
    // point of the wedge, including both vertices of a rendered triangle.
    fn edge(self, q: Vec2) -> (Vec2, f32) {
        let j = ((q.y.atan2(q.x) / TAU).rem_euclid(1.) * SIDES as f32) as usize;
        let a = self.outline(j);
        let normal = (a - self.outline(j + 1)).perp().normalize();
        (normal, normal.dot(a))
    }

    fn deck(self, q: Vec2) -> Option<(f32, Vec3)> {
        let (axis, width) = self.edge(q);
        let t = axis.dot(q) / width;
        let rings = self.rings();
        for pair in rings[..4].windows(2) {
            let ((u, h), (v, k)) = (pair[0], pair[1]);
            if t <= v + 0.00001 {
                let slope = (k - h) / (v - u);
                let d = axis * (-slope / width);
                return Some((
                    self.base + h + slope * (t - u),
                    vec3(d.x, 1., d.y).normalize(),
                ));
            }
        }
        None
    }
}

fn build() -> Vec<Isle> {
    let mut out = Vec::new();
    let train = |out: &mut Vec<Isle>, p: Vec2, seed: i32| {
        let rand = |n| hash(seed, n);
        let phase = TAU * rand(5);
        let wind = Vec2::from_angle(phase);
        let base = 245. + rand(8) * 204.;
        let radius = 78. + rand(9) * 91.;
        out.push(Isle {
            centre: p,
            base,
            radius,
            phase,
            rise: radius * (0.05 + 0.12 * rand(6)),
        });
        let mut centre = p;
        for n in 0..(1 + (rand(10) * 3.) as i32) {
            let size = 23. + 44. * rand(14 + n);
            centre +=
                wind * (if n == 0 {
                    radius + size + 65.
                } else {
                    165. + rand(23 + n) * 60.
                }) + wind.perp() * (rand(31 + n) - 0.5) * 150.;
            out.push(Isle {
                centre,
                base: base + 90. * (rand(61 + n) - 0.5),
                radius: size,
                phase: TAU * rand(41 + n),
                rise: size * 0.12,
            });
        }
    };
    for (i, &(_, p)) in reach::SIGHTS.iter().enumerate() {
        train(&mut out, p, i as i32);
    }
    // Follow the four crossings and their landward spurs. Leave broad gaps
    // between currents, and a clear separation around every named train.
    for i in 0..4 {
        let mut a = Vec2::ZERO;
        for &idx in &[i, 8 + i, 12 + i, 16 + i] {
            let b = reach::SIGHTS[idx].1;
            let steps = ((b - a).length() / 6200.).floor() as i32;
            for k in 1..steps {
                let id = (idx as i32 + 1) * 1000 + k;
                let axis = (b - a).normalize();
                let p = a.lerp(b, k as f32 / steps as f32)
                    + axis.perp() * (hash(id, 71) - 0.5) * 8200.
                    + axis * (hash(id, 73) - 0.5) * 3000.;
                if p.length() > 7300.
                    && p.abs().max_element() < HALF_WORLD - 1000.
                    && !out
                        .iter()
                        .any(|o| o.centre.distance_squared(p) < 1400. * 1400.)
                {
                    train(&mut out, p, id);
                }
            }
            a = b;
        }
    }
    out
}

pub fn all() -> &'static [Isle] {
    static ALL: OnceLock<Vec<Isle>> = OnceLock::new();
    ALL.get_or_init(build)
}

fn near(p: Vec3, margin: f32) -> Option<(Isle, Vec2)> {
    let pos = vec2(p.x, p.z);
    if p.y < 120. || pos.abs().max_element() <= LOCAL_HALF {
        return None;
    }
    static INDEX: OnceLock<HashMap<(i32, i32), Vec<usize>>> = OnceLock::new();
    let cell = |v: Vec2| ((v.x / SECTOR).floor() as i32, (v.y / SECTOR).floor() as i32);
    let links = INDEX.get_or_init(|| {
        let mut index = HashMap::<_, Vec<usize>>::new();
        for (i, o) in all().iter().enumerate() {
            let (x, z) = cell(o.centre);
            for u in x - 1..=x + 1 {
                for v in z - 1..=z + 1 {
                    index.entry((u, v)).or_default().push(i);
                }
            }
        }
        index
    });
    for &i in links.get(&cell(pos))? {
        let o = all()[i];
        let q = pos - o.centre;
        if q.length_squared() <= (o.radius + margin).powi(2) {
            return Some((o, q));
        }
    }
    None
}

pub fn support(p: Vec3) -> Option<(f32, Vec3)> {
    let (o, q) = near(p, 0.)?;
    if p.y < o.base - 0.5 {
        return None;
    }
    o.deck(q)
}

pub fn obstacle(p: Vec3, r: f32, height: f32) -> Option<Hinder> {
    let (o, q) = near(p, r)?;
    let rings = o.rings();
    let level = (p.y + height - o.base).min(0.);
    let (axis, width) = o.edge(q);
    let length = q.length();
    let rim = if length < 0.001 {
        width
    } else {
        width * length / axis.dot(q)
    };
    for pair in rings[3..].windows(2) {
        let ((u, h), (v, k)) = (pair[0], pair[1]);
        if level >= k {
            let radius = rim * (u + (v - u) * (level - h) / (k - h));
            if length > radius + r {
                return None;
            }
            return Some(Hinder::cyl(
                o.centre.x,
                o.centre.y,
                radius,
                o.base + rings[6].1,
                o.base,
            ));
        }
    }
    None
}
