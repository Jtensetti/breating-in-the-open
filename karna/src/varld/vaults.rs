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

    fn local(&self, p: Vec2) -> Vec2 {
        let v = p - self.centre;
        let axis = self.axis();
        vec2(v.dot(axis.perp()), v.dot(axis))
    }
}

pub(super) fn carve(p: Vec2, original: f32) -> f32 {
    for v in &CUTS {
        if p.distance_squared(v.centre) > 85. * 85. {
            continue;
        }
        let q = v.local(p);
        let edge = mjuk(56., 26., q.x.abs()) * mjuk(v.length + 41., v.length + 12., q.y.abs());
        if edge == 0. {
            continue;
        }
        let bow = 1.1 * (q.y * 0.16).sin();
        let side = mjuk(v.width, v.width + 6., (q.x - bow).abs());
        let shoulder = v.clearance + 8. + 2.2 * (q.y * 0.12 + q.x * 0.18).sin() + 0.11 * q.x.abs();
        return lerp(original, v.bed + side * shoulder, edge);
    }
    original
}

pub(super) fn in_cut(p: Vec2) -> bool {
    CUTS.iter().any(|v| {
        p.distance_squared(v.centre) < 44. * 44. && {
            let q = v.local(p).abs();
            q.x < v.width + 3. && q.y < v.length + 13.
        }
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
