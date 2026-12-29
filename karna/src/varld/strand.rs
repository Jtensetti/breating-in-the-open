//! An island in each sector of the inner strait. Local X runs between the
//! two landing beaches. Keep the navigable water and the old crossings clear.
use super::{Mark, Objekt, Vec2, YTTRE, brus, lerp, mjuk, vec2};
use std::sync::OnceLock;

pub struct Island {
    pub name: &'static str,
    pub centre: Vec2,
    axis: Vec2,
    pub index: usize,
    lift: f32,
    bend: f32,
    width: f32,
}

pub fn islands() -> &'static [Island; 12] {
    static ALL: OnceLock<[Island; 12]> = OnceLock::new();
    ALL.get_or_init(|| {
        // Offset along the strait, bearing, rise of the path, turn, beach width.
        let shapes = [
            ("Calf Ice", 208., 0.21, 15., -24., 42.),
            ("The Split Reed", -67., -0.44, 2., 34., 16.),
            ("Kettle Teeth", 94., 0.55, 17., 18., 31.),
            ("Rose Salt", -201., 0.12, 0.7, -23., 58.),
            ("The Bellows Eye", -88., -0.28, 24., -13., 28.),
            ("Saucer Steps", 24., 0.61, 11., -31., 48.),
            ("Kiln Choir", 216., -0.08, 16., 9., 35.),
            ("The Bent Mast", 103., -0.38, 3., 41., 20.),
            ("Plum Rain", -113., 0.12, 9., 19., 58.),
            ("The Second Bank", 205., -0.31, 2., -30., 22.),
            ("Bottle Crown", 16., 0.85, 13., 24., 35.),
            ("Lost Mitten", 101., -0.64, 21., -19., 45.),
        ];
        std::array::from_fn(|index| {
            let (name, offset, angle, lift, bend, width) = shapes[index];
            let out = YTTRE[index].mitt.normalize();
            let centre = ((out * 1666. + out.perp() * offset) * 0.5).round() * 2.;
            Island {
                name,
                index,
                centre,
                axis: out.perp().rotate(Vec2::from_angle(angle)),
                lift,
                bend,
                width,
            }
        })
    })
}
pub fn at(p: Vec2) -> Option<&'static Island> {
    if !(1480_f32.powi(2)..1860_f32.powi(2)).contains(&p.length_squared()) {
        return None;
    }
    islands()
        .iter()
        .find(|a| a.centre.distance_squared(p) < 158. * 158.)
}
pub fn near(p: Vec2) -> bool {
    at(p).is_some()
}

impl Island {
    pub fn point(&self, x: f32, z: f32) -> Vec2 {
        self.centre + self.axis * x + self.axis.perp() * z
    }
    fn local(&self, p: Vec2) -> Vec2 {
        let q = p - self.centre;
        vec2(q.dot(self.axis), q.dot(self.axis.perp()))
    }
    fn turn(&self, x: f32) -> f32 {
        let t = x / 103.;
        let u = match self.index {
            1 | 7 | 9 => t * t * 1.6,
            2 | 6 | 11 => (t * 5.).sin() * 0.55,
            _ => (t * 2.85).sin(),
        };
        self.bend * u
    }
    pub fn track(&self, x: f32) -> Vec2 {
        self.point(x, self.turn(x))
    }
    // Each spine is a submerged continuation of the beach. The short
    // taper at either end allows a swimmer to walk straight out of the sea.
    fn relief(&self, p: Vec2, original: f32) -> f32 {
        let q = self.local(p);
        let x = q.x;
        let z = q.y - self.turn(x);
        let d = z.abs();
        let sand = brus(p.x * 0.05, p.y * 0.05) - 0.5;
        let tide = 1.85 + 0.12 * sand - (x.abs() - 76.).max(0.) * 0.17;
        let back = self.lift * mjuk(-78., -2., x) * mjuk(74., 7., x);
        let wid = self.width * (0.78 + 0.19 * (x * 0.059).sin() + 0.26 * sand);
        let slope = mjuk(5., wid.max(10.) + 7., d);
        let ridge = tide + back * (1. - slope * 0.7) - 9. * slope;
        let knob =
            |u: f32, v: f32, a: f32, b: f32| ((vec2(x, q.y) - vec2(u, v)) / vec2(a, b)).length();
        let stack = |r: f32, h: f32| {
            -8. + (h + 8.) * (0.24 * mjuk(1.38, 0.64, r) + 0.76 * mjuk(0.94, 0.68, r + sand * 0.15))
        };
        let hill = |r: f32, h: f32| -8. + (h + 8.) * mjuk(1.18, 0., r + 0.11 * sand);
        let rock = match self.index {
            0 => stack(knob(-28., 59., 66., 24.), 34.).max(hill(knob(57., -41., 31., 56.), 18.)),
            1 => hill(knob(-12., 60., 90., 25.), 3.).max(hill(knob(59., 92., 34., 14.), 2.)),
            2 => stack(knob(12., -47., 23., 31.), 63.)
                .max(stack(knob(-32., -64., 16., 19.), 41.))
                .max(stack(knob(53., 46., 18., 18.), 28.)),
            3 => hill(knob(9., -43., 93., 33.), 2.1).max(hill(knob(-36., 46., 59., 35.), 1.8)),
            4 => {
                let r = knob(2., 11., 96., 87.);
                let rim = stack(((r - 0.77) / 0.28).abs(), 65. + 14. * (0.043 * x).sin());
                lerp(rim, -8., mjuk(43., 16., d))
            }
            5 => {
                let r = knob(19., 48., 68., 58.);
                (0..5)
                    .map(|k| stack(r * 1.23_f32.powi(k), 3. + 5. * k as f32))
                    .fold(-8., f32::max)
            }
            6 => {
                // Prismatic basalt on a black strand.
                let row = ((x + 77.) / 13.).floor();
                let a = vec2(13. * row - 70.5, 46. + 7. * (1.7 * row).sin());
                let b = (q - a).abs();
                let hex = b.x.max(0.5 * b.x + 0.866 * b.y) / 9.;
                stack(hex, 26. + 16. * (row * 0.75).cos())
                    .min(42. - (x.abs() - 66.).max(0.) * 2.)
                    .max(hill(knob(-6., 51., 102., 40.), 9.))
            }
            7 => stack(knob(25., -21., 26., 31.), 52.).max(stack(knob(71., -33., 15., 12.), 22.)),
            8 => hill(knob(-47., 45., 66., 65.), 23.).max(hill(knob(67., -27., 48., 47.), 32.)),
            9 => hill(knob(-36., 37., 69., 19.), 4.).max(hill(knob(61., 25., 46., 22.), 3.)),
            10 => stack(knob(-12., 51., 43., 23.), 36.).max(stack(knob(47., -62., 33., 36.), 56.)),
            _ => hill(knob(-37., -42., 60., 58.), 57.).max(stack(knob(19., -84., 41., 22.), 38.)),
        };
        let terrain = ridge.max(lerp(-8., rock, mjuk(8., 28., d)));
        // At sea level the old skerries are low enough to keep. Preserve a
        // protected line through the shingle along the central walking route.
        let old = lerp(
            original,
            original.min(-6.),
            mjuk(17., 8., d) * mjuk(133., 118., x.abs()),
        );
        lerp(original, old.max(terrain), mjuk(155., 113., q.length()))
    }
    pub fn beach(&self, p: Vec2) -> bool {
        p.distance_squared(self.centre) < 120. * 120.
    }
    fn plant(&self, p: Vec2, s: f32, t: f32) -> Option<Objekt> {
        let q = self.local(p);
        if (q.y - self.turn(q.x)).abs() < 7.5 {
            return None;
        }
        use Objekt::*;
        match self.index {
            0 | 11 if s < 0.24 => Some(Fir),
            1 | 9 if s < 0.67 => Some(if t < 0.15 { Alder } else { Rush }),
            7 | 10 if s < 0.35 => Some(Palm),
            8 if s < 0.75 => Some(if t < 0.12 { Litter } else { Lov }),
            2 | 4 | 6 if s < 0.13 => Some(Dod),
            _ if t < 0.28 => Some(Sten),
            _ => None,
        }
    }
}

pub(super) fn form(p: Vec2, old: f32) -> f32 {
    at(p).map_or(old, |a| a.relief(p, old))
}
pub(super) fn vegetation(a: &Island, p: Vec2, s: f32, t: f32) -> Option<Objekt> {
    a.plant(p, s, t)
}
pub(super) fn material(p: Vec2, h: f32) -> Option<Mark> {
    let a = at(p)?;
    if !a.beach(p) {
        return None;
    }
    if h < 2.1 {
        return Some(Mark::Sand);
    }
    Some(match a.index {
        0 | 11 if h > 13. => Mark::Sno,
        1 | 9 => Mark::Moss,
        2 | 4 | 6 if h > 7. => Mark::Sten,
        3 => Mark::Sand,
        6 => Mark::Aska,
        5 | 11 => Mark::Ljung,
        _ => Mark::Gras,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        DT, HZ,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::{Varld, bygd, vag_avst},
    };
    #[test]
    fn land_from_either_beach_walk_over_and_swim_clear() {
        let w = Varld::ny();
        let env = Omgivning {
            varld: &w,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for a in islands() {
            assert_eq!(bygd(a.centre), a.index);
            assert!(vag_avst(a.centre) > 160.);
            let mut rise = 0_f32;
            for x in (-80..80).step_by(2) {
                let t = a.track(x as f32);
                let h = w.hojd(t.x, t.y, false);
                assert!(h > 0.6, "{} has a gap at {x}, {h} m", a.name);
                rise = rise.max(h);
            }
            eprintln!("{} high point along the path {rise:.1} m", a.name);
            for sign in [-1., 1.] {
                let t = a.track(-112. * sign);
                let mut k = Kropp {
                    pos: crate::vec3(t.x, -0.9, t.y),
                    ork: MANNISKA.maxork,
                    ..Default::default()
                };
                assert!(
                    w.hojd(t.x, t.y, false) < -1.6,
                    "{} has a shallow start",
                    a.name
                );
                for x in (-108i32..=112).step_by(4) {
                    let goal = a.track(x as f32 * sign);
                    for _ in 0..14 * HZ {
                        let d = goal - vec2(k.pos.x, k.pos.z);
                        if d.length() < 0.35 {
                            break;
                        }
                        steg(
                            &mut k,
                            &MANNISKA,
                            &Indata {
                                dir: d.normalize(),
                                ..Default::default()
                            },
                            &env,
                            false,
                            DT,
                        );
                        if x.abs() <= 76 {
                            assert_eq!(
                                k.lage,
                                Lage::Mark,
                                "{} lost contact at {:?} toward {x}",
                                a.name,
                                k.pos
                            );
                            assert!(k.pos.y > 0., "{} wet feet at {:?}", a.name, k.pos);
                        }
                    }
                    assert!(
                        goal.distance(vec2(k.pos.x, k.pos.z)) < 0.35,
                        "{} stuck at {:?} toward {x}",
                        a.name,
                        k.pos
                    );
                }
                assert_eq!(k.lage, Lage::Sim, "{} blocked departure", a.name);
            }
        }
    }
}
