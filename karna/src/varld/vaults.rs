//! Erosion left spans of rock across four cuts. The banks and floor belong
//! to the height field. Only the overhanging stone needs a second surface.
use super::*;

pub struct Vault {
    pub name: &'static str,
    pub centre: Vec2,
    pub angle: f32,
    pub bed: f32,
    width: f32,
    clearance: f32,
    length: f32,
    split: f32,
    // Along the cut, across the cut, bed elevation. Only the two enclosed
    // passes need a longer grade to reach natural ground beyond their lips.
    grade: &'static [(f32, f32, f32)],
}

pub const CUTS: [Vault; 4] = [
    Vault {
        name: "Cinder Throat",
        centre: vec2(247., 874.),
        angle: -0.44,
        bed: 9.,
        width: 4.,
        clearance: 6.4,
        length: 19.,
        split: 3.2,
        grade: &[],
    },
    Vault {
        name: "The Sounding Arch",
        centre: vec2(-1092., 330.),
        angle: 1.26,
        bed: 3.,
        width: 8.,
        clearance: 8.3,
        length: 7.,
        split: 0.,
        grade: &[],
    },
    Vault {
        name: "Ice Window",
        centre: vec2(-244., -896.),
        angle: 0.34,
        bed: 37.,
        width: 6.,
        clearance: 3.9,
        length: 21.,
        split: 2.1,
        grade: &[
            (-120., 80., 34.),
            (-94., 73., 39.),
            (-71., 46., 42.),
            (-50., 14., 39.),
            (-34., 0., 37.),
            (34., 0., 37.),
            // Turn west along the cirque. Straight ahead is the southern horn.
            (53., 16., 39.),
            (78., 47., 41.),
            (104., 55., 36.),
            (126., 55., 31.),
        ],
    },
    Vault {
        name: "Split Shade",
        centre: vec2(866., -178.),
        angle: -0.16,
        bed: 12.,
        width: 3.5,
        clearance: 10.1,
        length: 14.,
        split: 5.,
        grade: &[
            (-139., 6., 54.),
            (-117., 10., 51.),
            (-82., -9., 37.),
            (-49., -12., 22.),
            (-26., 0., 12.),
            (26., 0., 12.),
            (52., 9., 13.),
            (78., 32., 12.),
            (104., 49., 10.),
        ],
    },
];

impl Vault {
    pub fn axis(&self) -> Vec2 {
        Vec2::from_angle(self.angle).perp()
    }

    pub fn spans(&self) -> [Hinder; 2] {
        let half = (self.length - self.split) * 0.5;
        [-1., 1.].map(|side| {
            let at = self.centre + self.axis() * (side * (self.split + half));
            let base = self.bed + self.clearance + 0.52 * side;
            Hinder::lada(
                at.x,
                at.y,
                self.width + 10.,
                half,
                self.angle,
                base,
                base + 4.4 + side * 0.8,
            )
        })
    }

    pub(crate) fn approach(&self) -> Vec<Vec2> {
        let axis = self.axis();
        if self.grade.is_empty() {
            return vec![self.centre - axis * 66., self.centre + axis * 66.];
        }
        self.grade
            .iter()
            .map(|&(s, x, _)| self.centre + axis * s + axis.perp() * x)
            .collect()
    }

    // The approaches must join the hillside, not just clear the roof.
    // Keep an extra grid cell on the inside of a turn so interpolating a
    // diagonal never drags the outside bank across the walkable strip.
    fn grade_at(&self, q: Vec2) -> Option<(f32, f32, f32)> {
        let start = self.grade.first()?.0;
        let end = self.grade.last()?.0;
        if q.y <= start || q.y >= end || q.y.abs() <= self.length + 3. {
            return None;
        }
        let i = self.grade.partition_point(|p| p.0 < q.y);
        let (s, x, h) = self.grade[i - 1];
        let (t, y, k) = self.grade[i];
        let u = (q.y - s) / (t - s);
        let offset = (q.x - lerp(x, y, u)).abs();
        let blend = mjuk(self.length + 3., self.length + 10., q.y.abs())
            * mjuk(0., 19., (q.y - start).min(end - q.y));
        Some((offset, lerp(h, k, u), blend))
    }

    fn local(&self, p: Vec2) -> Vec2 {
        let v = p - self.centre;
        let axis = self.axis();
        vec2(v.dot(axis.perp()), v.dot(axis))
    }
}

/// The grade, the visible wear and the collision tests use the same bends.
pub fn approaches() -> &'static [Vec<Vec2>; CUTS.len()] {
    static TRAILS: std::sync::OnceLock<[Vec<Vec2>; CUTS.len()]> = std::sync::OnceLock::new();
    TRAILS.get_or_init(|| std::array::from_fn(|i| CUTS[i].approach()))
}

pub(super) fn trail_distance(p: Vec2) -> f32 {
    for (cut, path) in CUTS.iter().zip(approaches()) {
        // The four passes are isolated. Even the longest bend and its
        // shoulders fit within this radius.
        if p.distance_squared(cut.centre) <= 190. * 190. {
            return path
                .windows(2)
                .map(|w| segavst(p, w[0], w[1]))
                .fold(1e9, f32::min);
        }
    }
    1e9
}

pub(super) fn carve(p: Vec2, original: f32) -> f32 {
    for v in &CUTS {
        let radius = if v.grade.is_empty() { 85. } else { 190. };
        if p.distance_squared(v.centre) > radius * radius {
            continue;
        }
        let q = v.local(p);
        let edge = mjuk(56., 26., q.x.abs()) * mjuk(v.length + 41., v.length + 12., q.y.abs());
        let grade = v.grade_at(q);
        if edge == 0. && grade.is_none() {
            continue;
        }
        let bow = 1.1 * (q.y * 0.16).sin();
        let side = mjuk(v.width, v.width + 6., (q.x - bow).abs());
        let shoulder = v.clearance + 8. + 2.2 * (q.y * 0.12 + q.x * 0.18).sin() + 0.11 * q.x.abs();
        let bed = lerp(original, v.bed + side * shoulder, edge);
        if let Some((offset, height, blend)) = grade {
            let bank = 14. + (bed - height).clamp(0., 47.) * 0.53;
            return lerp(bed, height, blend * mjuk(bank, 5., offset));
        }
        return bed;
    }
    original
}

pub(super) fn in_cut(p: Vec2) -> bool {
    trail_distance(p) < 5.
        || CUTS.iter().any(|v| {
            if p.distance_squared(v.centre) > 44. * 44. {
                return false;
            }
            let q = v.local(p);
            q.x.abs() < v.width + 3. && q.y.abs() < v.length + 13.
        })
}

pub(crate) fn obstacles(p: Vec3, radius: f32, out: &mut Vec<Hinder>) {
    if p.y < -100. || p.y > 150. {
        return;
    }
    for v in &CUTS {
        if vec2(p.x, p.z).distance_squared(v.centre) <= (radius + 32.).powi(2) {
            out.extend(
                v.spans()
                    .into_iter()
                    .filter(|h| h.avst(p.x, p.z).0 <= radius),
            );
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{instans::Rum, kropp::*};

    #[test]
    fn both_mouths_open_stone_overhead_and_solid_landings() {
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for v in &CUTS {
            for sign in [-1., 1.] {
                let along = v.axis() * sign;
                let start = v.centre - along * (v.length + 5.);
                let mut k = Kropp {
                    pos: vec3(start.x, v.bed, start.y),
                    ork: 100.,
                    ..Default::default()
                };
                let ctrl = Indata {
                    dir: along,
                    ..Default::default()
                };
                // End after clearing the far mouth, allowing for different footing.
                for _ in 0..((2. * v.length + 11.) * 60. / WALK) as usize {
                    if (vec2(k.pos.x, k.pos.z) - v.centre).dot(along) > v.length + 4. {
                        break;
                    }
                    steg(&mut k, &MANNISKA, &ctrl, &env, false, 1. / 60.);
                    assert!((k.pos.y - v.bed).abs() < 0.3, "{} {:?}", v.name, k.pos);
                }
                assert!(
                    (vec2(k.pos.x, k.pos.z) - v.centre).dot(along) > v.length + 3.,
                    "{} {:?}",
                    v.name,
                    k.pos
                );
            }
            for slab in v.spans() {
                let eye = vec3(slab.x, v.bed + 1.6, slab.z);
                assert!(!env.fri_sikt(eye, eye.with_y(slab.y1 + 2.)));
                for sign in [-1., 1.] {
                    let end = v.axis().perp() * slab.hx * sign;
                    assert!(
                        world.hojd(slab.x + end.x, slab.z + end.y, false) > slab.y0,
                        "unseated {}",
                        v.name
                    );
                }
                let mut k = Kropp {
                    pos: eye.with_y(slab.y1 + 2.),
                    lage: Lage::Luft,
                    ..Default::default()
                };
                for _ in 0..60 {
                    steg(&mut k, &MANNISKA, &Indata::default(), &env, false, 1. / 60.);
                }
                assert!(
                    (k.pos.y - slab.y1).abs() < 0.05,
                    "roof {} {:?}",
                    v.name,
                    k.pos
                );
            }
        }
    }
}
