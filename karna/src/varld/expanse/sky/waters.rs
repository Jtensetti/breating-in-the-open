//! The lee holds a perched lens of water. Its upper lip is a seep,
//! its lower bowl a sink. The cargo trail stays on the other flank.
//! Express all distances relative to the island until the final lookup.
use super::{Exposure, Isle, near};
use crate::brus::mjuk;
use crate::kemi::Mark;
use glam::{Vec2, Vec3, vec2};

#[derive(Clone, Copy, Debug)]
pub struct Run {
    axis: Vec2,
    scale: f32,
    start: f32,
    length: f32,
    bend: f32,
    bias: f32,
    rise: f32,
    meander: f32,
    climate: Exposure,
}

impl Isle {
    /// The smallest dry satellites lose their runoff through the keel.
    /// A wet windward train retains water even on a small perch.
    pub fn run(self) -> Option<Run> {
        let minimum = match self.exposure {
            Exposure::Damp => 23.,
            Exposure::Frost => 34.,
            Exposure::Soot => 56.,
            Exposure::Dry => 74.,
        };
        if self.radius < minimum {
            return None;
        }
        let start = -0.084 + 0.045 * self.bend;
        let length = 0.261 + 0.028 * self.phase.sin();
        Some(Run {
            axis: self.wind,
            scale: self.radius,
            start,
            length,
            bend: 0.053 * self.bend,
            bias: 0.232 + 0.014 * self.phase.cos(),
            rise: 0.026
                + 0.068 * (self.shoulder - 0.14)
                + if self.exposure == Exposure::Dry {
                    0.
                } else {
                    0.012
                },
            meander: if matches!(
                self.kind,
                super::Caldera | super::Hook | super::Table | super::Fork
            ) {
                std::f32::consts::PI
            } else {
                std::f32::consts::TAU
            },
            climate: self.exposure,
        })
    }
}

impl Run {
    // Surface breaks are also mesh rows. The interpolated water level
    // stays planar between them at every rendering distance.
    pub const HEAD: f32 = 0.14;
    pub const SINK: f32 = 0.81;
    const BOTTOM: f32 = 0.022;
    const V_MIN: f32 = 0.111;
    const V_MAX: f32 = 0.364;
    pub fn bounds(self) -> (f32, f32) {
        (-0.115 / self.length, 1. + 0.112 / self.length)
    }
    fn local(self, q: Vec2) -> Vec2 {
        vec2(
            (q.dot(self.axis) / self.scale - self.start) / self.length,
            q.dot(self.axis.perp()) / self.scale,
        )
    }
    fn bank_margin(self, p: Vec2) -> f32 {
        let (a, b) = self.bounds();
        ((a - p.x).max(p.x - b) * self.length).max((Self::V_MIN - p.y).max(p.y - Self::V_MAX))
    }
    fn axis_y(self, t: f32) -> f32 {
        self.bias + self.bend * (t * self.meander).sin()
    }
    fn along(self, t: f32, v: f32) -> Vec2 {
        (self.axis * (self.start + t * self.length) + self.axis.perp() * v) * self.scale
    }
    /// Coordinate on the rectangular sheet. Banks cover the dry margin.
    pub fn sheet(self, t: f32, u: f32) -> Vec2 {
        self.along(t, Self::V_MIN + (Self::V_MAX - Self::V_MIN) * u)
    }
    pub fn spine(self, t: f32) -> Vec2 {
        self.along(t, self.axis_y(t))
    }
    pub fn level(self, t: f32) -> f32 {
        let descent = ((t - Self::HEAD) / (Self::SINK - Self::HEAD)).clamp(0., 1.);
        self.scale * (Self::BOTTOM + self.rise * (1. - descent))
    }
    fn width(self, t: f32) -> f32 {
        let pool = mjuk(0.52, 0.94, t);
        let seep = mjuk(0.37, 0.03, t);
        let (throat, bowl) = match self.climate {
            Exposure::Damp => (0.051, 0.076),
            Exposure::Dry => (0.043, 0.057),
            Exposure::Soot => (0.046, 0.063),
            Exposure::Frost => (0.048, 0.068),
        };
        throat + (bowl - throat) * pool + 0.009 * seep
    }
    fn distance(self, p: Vec2) -> f32 {
        let t = p.x.clamp(0., 1.);
        ((p.x - t) * self.length).hypot(p.y - self.axis_y(t))
    }
    pub(super) fn carve(self, q: Vec2, old: f32) -> f32 {
        let p = self.local(q);
        let margin = self.bank_margin(p);
        if margin >= 0.103 {
            return old;
        }
        let lateral = self.distance(p);
        let d = lateral - self.width(p.x);
        let pool = mjuk(0.58, 0.91, p.x);
        let depth = (self.scale * 0.012).clamp(0.26, 0.56) * (0.85 + pool * 0.76);
        let level = self.level(p.x);
        // Natural shelves keep a little of the old folded relief.
        // On lower ground the raised lip closes the bowl.
        let ridge = 0.017
            + 0.004 * ((lateral * 47. - p.x * 6.) + self.bias * 81.).cos()
            + 0.007 * mjuk(0.024, 0.125, old / self.scale);
        let incised = level - depth * mjuk(0., -0.032, d) + self.scale * ridge * mjuk(0., 0.033, d);
        // Keep the high slopes where they form a natural retaining wall.
        let bank = incised + (old - incised).max(0.) * mjuk(0.019, 0.074, d);
        bank + (old - bank) * mjuk(0.062, 0.103, margin)
    }
    pub(super) fn submerged(self, q: Vec2, h: f32) -> bool {
        let p = self.local(q);
        self.bank_margin(p) <= 0. && self.level(p.x) > h
    }
    pub(super) fn deposit(self, q: Vec2, h: f32, ny: f32) -> Option<Mark> {
        let p = self.local(q);
        if self.submerged(q, h) {
            return Some(Mark::Vatten);
        }
        if self.ice(q) {
            return Some(Mark::Sno);
        }
        let rise = (h - self.level(p.x)) / self.scale;
        if ny < 0.82
            || self.bank_margin(p) > 0.
            || rise > 0.013
            || self.distance(p) > self.width(p.x) + 0.029
        {
            return None;
        }
        Some(match self.climate {
            Exposure::Damp if p.x > Self::SINK && ny > 0.95 => Mark::Torv,
            Exposure::Damp if p.x > 0.50 => Mark::Lera,
            Exposure::Dry if p.x > Self::SINK => Mark::Sand,
            Exposure::Soot if p.x < 0.2 => Mark::Mineral,
            _ => Mark::Grus,
        })
    }

    /// Packed stream coordinates and flow for the island water shader.
    pub fn flow(self, q: Vec2, depth: f32) -> ([f32; 4], Vec2) {
        let p = self.local(q);
        let t = p.x;
        let cross = (p.y - self.axis_y(t)) / self.width(t);
        let ramp = mjuk(Self::HEAD, 0.35, t) * mjuk(Self::SINK, 0.61, t);
        let pace = match self.climate {
            Exposure::Dry => 0.12,
            Exposure::Damp => 0.23,
            Exposure::Soot => 0.18,
            Exposure::Frost => 0.28,
        };
        let speed = f32::min(pace, self.scale * self.length / 32.)
            * ramp
            * mjuk(0., 0.22, depth)
            * mjuk(1., 0.4, cross.abs());
        let grade = self.bend * self.meander * (t * self.meander).cos() / self.length;
        let current = (self.axis + self.axis.perp() * grade).normalize() * speed;
        let rate = current.dot(self.axis) * 32. / (self.scale * self.length);
        (
            [
                depth.clamp(0., 1.),
                (cross * 0.5 + 0.5).clamp(0., 1.),
                t.clamp(0., 1.),
                rate.min(1.),
            ],
            current,
        )
    }
    /// A glacial tongue above the northern springs. Its foot meets
    /// the upper pool without freezing the flowing meltwater below.
    pub fn ice(self, q: Vec2) -> bool {
        if self.climate != Exposure::Frost {
            return false;
        }
        let p = self.local(q);
        let u = (p.x * self.length + 0.087) / 0.07;
        let v = (p.y - self.bias + 0.024 * u) / 0.047;
        u * u + v * v <= 1.
    }
}

pub fn water(p: Vec3) -> Option<(f32, Vec2)> {
    let (o, q) = near(p, 0.)?;
    if p.y < o.base - 0.5 {
        return None;
    }
    let run = o.run()?;
    let uv = run.local(q);
    if run.bank_margin(uv) > 0. {
        return None;
    }
    let floor = o.deck(q)?.0;
    let h = o.base + run.level(uv.x);
    (h > floor).then(|| (h, run.flow(q, h - floor).1))
}

pub fn glacier(p: Vec3) -> bool {
    let Some((o, q)) = near(p, 0.) else {
        return false;
    };
    if p.y < o.base - 0.5 {
        return false;
    }
    let Some(run) = o.run() else {
        return false;
    };
    run.ice(q)
        && o.deck(q)
            .is_some_and(|(floor, _)| !run.submerged(q, floor - o.base))
}

#[cfg(test)]
mod tests {
    use super::super::{SIGHTS, all, footing};
    use super::*;
    use crate::{kemi::Mark, vec3};
    #[test]
    fn wading_and_freezing_on_the_outer_landings() {
        use crate::{
            DT,
            instans::Rum,
            kemi::Falt,
            kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
            varld::Varld,
        };
        let world = Varld::ny();
        let o = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let ice = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..o
        };
        for island in all().iter().filter(|o| o.landing().is_some()) {
            let r = island.run().unwrap();
            let at = |q: Vec2| {
                let v = island.centre + q;
                let h = island.deck(v - island.centre).unwrap().0;
                vec3(v.x, h, v.y)
            };
            let p = at(r.spine(0.5));
            let (level, flow) = water(p).unwrap();
            assert_eq!(o.vatten(p), level);
            assert_eq!(o.marktyp(p), Mark::Vatten);
            let mut k = Kropp {
                pos: p,
                ork: 100.,
                ..Default::default()
            };
            let frozen = p.with_y(ice.mark(p));
            assert_eq!(frozen.y, level + 0.12);
            let mut f = Kropp { pos: frozen, ..k };
            for _ in 0..30 {
                steg(&mut k, &MANNISKA, &Indata::default(), &o, false, DT);
                steg(&mut f, &MANNISKA, &Indata::default(), &ice, false, DT);
            }
            assert_eq!(k.lage, Lage::Mark);
            assert_eq!(f.pos, frozen);
            let v = vec2(k.pos.x - p.x, k.pos.z - p.z);
            assert!(
                v.dot(flow) > 0. && v.length() < 0.42,
                "wade {p:?} {v:?} {flow:?}"
            );
            if island.exposure == Exposure::Frost {
                let tongue = at(r.along(-0.109 / r.length, r.bias));
                assert_eq!(o.footing(tongue, None), (Mark::Sno, Some(Falt::Is)));
            }
        }
    }

    #[test]
    fn trace_all_perched_springs_and_contain_their_pools() {
        let mut wet = [0; 4];
        let mut dry = [0; 4];
        let mut iced = 0;
        for (i, &o) in all().iter().enumerate() {
            let at = |q: Vec2| {
                let v = o.centre + q;
                let h = o.deck(v - o.centre).unwrap().0;
                vec3(v.x, h, v.y)
            };
            let Some(r) = o.run() else {
                dry[o.exposure as usize] += 1;
                assert_eq!(water(at(Vec2::ZERO)), None);
                continue;
            };
            wet[o.exposure as usize] += 1;
            if let Some(ix) = crate::varld::expanse::reach::SIGHTS
                .iter()
                .position(|&(_, p)| p == o.centre)
            {
                println!(
                    "{} {:?} {:?} {:?}",
                    SIGHTS[ix],
                    at(r.spine(0.)),
                    at(r.spine(0.5)),
                    at(r.spine(1.))
                );
            }
            let mut last = f32::INFINITY;
            for k in 0..=96 {
                let t = k as f32 / 96.;
                let p = at(r.spine(t));
                let (h, v) = water(p).unwrap_or_else(|| {
                    panic!("gap {i} {t} {p:?} level {} {o:?}", o.base + r.level(t))
                });
                assert!(h <= last + 0.001 && h > p.y, "{} {} {h} {last} {p:?}", i, t);
                assert_eq!(footing(p), Some(Mark::Vatten), "{i} {t} {p:?}");
                assert!(!glacier(p));
                if (0.32..0.64).contains(&t) {
                    assert!(v.dot(o.wind) > 0., "{i} still at {t}");
                } else if k == 0 || k == 96 {
                    assert_eq!(v, Vec2::ZERO);
                }
                last = h;
            }
            let (lo, hi) = r.bounds();
            for k in 0..=96 {
                let u = k as f32 / 96.;
                let along = lo + u * (hi - lo);
                for (t, cross) in [(lo, u), (hi, u), (along, 0.), (along, 1.)] {
                    let p = r.sheet(t, cross);
                    let h = o.deck(p).unwrap().0;
                    assert!(
                        h >= o.base + r.level(t),
                        "leak {i} {t} {cross} {p:?} delta {} {o:?}",
                        h - o.base - r.level(t)
                    );
                }
            }
            if o.exposure == Exposure::Frost {
                let p = at(r.along(-0.109 / r.length, r.bias));
                assert!(glacier(p), "{i} {p:?} {r:?}");
                assert_eq!(footing(p), Some(Mark::Sno));
                iced += 1;
            }
            let q = r.spine(0.5);
            let above = at(q);
            assert_eq!(water(above.with_y(o.base - 0.8)), None);
        }
        println!(
            "{} islands, {wet:?} perched, {dry:?} dry, {iced} glacial.",
            all().len()
        );
        assert!(wet.iter().all(|n| *n > 0) && dry[Exposure::Dry as usize] > 0 && iced > 0);
    }
}
