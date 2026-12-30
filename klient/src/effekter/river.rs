//! Ambient cues go straight to the existing batches. They cannot evict
//! combat particles, advance their RNG or outlive a change of room.
use super::{Moln, c};
use crate::rita::Grupp;
use karna::{
    Vec3,
    brus::{hash, mjuk},
    instans::Rum,
    kemi::{Falt, RUTA},
    kropp::ground::sky_field,
    session::Session,
    varld::{ar_under, vind},
    vec3,
};

type Cue = (Vec3, i32);
const FALL: i32 = 2;
const SPRING: i32 = 3;
const LAVA: i32 = 4;
const INTERVAL: f64 = 0.2;

#[derive(Default)]
pub(super) struct Cache {
    last: Option<(Vec3, f64)>,
    previous: Option<Cue>,
    active: Option<Cue>,
}

impl Cache {
    fn sample(&mut self, p: Vec3, time: f64, lookup: impl FnOnce(Vec3) -> Option<Cue>) {
        if let Some((q, t)) = self.last {
            if time < t
                || q.distance_squared(p) > 24. * 24.
                || ar_under(q.y) != ar_under(p.y)
                || sky_field(q) != sky_field(p)
            {
                *self = Self::default();
            } else if time - t < INTERVAL {
                return;
            }
        }
        let cue = lookup(p).filter(|(_, kind)| matches!(*kind, FALL | SPRING | LAVA));
        self.last = Some((p, time));
        // Along a long fissure the closest point slides continuously.
        // Leave sparks attached to the rock and blend between vents.
        self.previous = None;
        if let (Some((a, i)), Some((b, j))) = (self.active, cue)
            && i == j
            && a.distance_squared(b) < 8. * 8.
        {
            return;
        }
        self.previous = self.active;
        self.active = cue;
    }
}

fn visible(kind: i32, field: Option<Falt>) -> bool {
    !matches!(field, Some(Falt::Is | Falt::Kol | Falt::Anga))
        && !(kind == LAVA && field == Some(Falt::Blott))
}

impl Moln {
    pub fn river_cues(
        &mut self,
        groups: &mut (Grupp, Grupp),
        p: Vec3,
        camera: Vec3,
        session: &Session,
        low: bool,
        reduced: bool,
    ) {
        if !matches!(session.rum, Rum::Varld) {
            self.river = Cache::default();
            return;
        }
        let time = session.tid();
        self.river.sample(p, time, crate::surface::river_signs);
        let cache = &self.river;
        let mix = if cache.previous.is_some() {
            mjuk(0., INTERVAL as f32, (time - cache.last.unwrap().1) as f32)
        } else {
            1.
        };
        for (cue, alpha) in [(cache.previous, 1. - mix), (cache.active, mix)] {
            let Some((at, kind)) = cue else { continue };
            // React to a fresh ice patch or quenched crust immediately, even
            // while blending out the previous location between queries.
            let cell = ((at.x / RUTA).floor() as i32, (at.z / RUTA).floor() as i32);
            if alpha <= 0. || !visible(kind, session.falt.get(&cell).copied()) {
                continue;
            }
            plume(
                (at, kind),
                camera,
                time,
                low,
                reduced,
                |pos, radius, mut colour, form, age| {
                    colour[3] *= alpha;
                    let batch = if kind == LAVA {
                        &mut groups.1
                    } else {
                        &mut groups.0
                    };
                    batch.lagg(pos, 0., radius, colour, [form, age, 0., 0.]);
                },
            );
        }
    }
}

fn plume(
    (at, kind): Cue,
    camera: Vec3,
    time: f64,
    low: bool,
    reduced: bool,
    mut emit: impl FnMut(Vec3, f32, [f32; 4], f32, f32),
) {
    let d = camera.distance(at);
    let fade = if kind == FALL {
        mjuk(80., 54., d)
    } else {
        mjuk(45., 30., d)
    };
    if fade <= 0. {
        return;
    }
    // Reduced motion keeps a static veil at the pool or a red glow on
    // exposed magma. No travelling sparks, spray or wind-driven scroll.
    let time = if reduced { 0. } else { time };
    let wind = vind(at, time);
    let drift = if ar_under(at.y) {
        Vec3::ZERO
    } else {
        vec3(wind.x, 0., wind.y)
    };
    let seed = (at.x.floor() as i32).rotate_left(16) ^ at.z.floor() as i32;
    let count = if reduced {
        4
    } else if low {
        6
    } else {
        12
    };
    for i in 0..count {
        let phase = hash(seed, i);
        let variation = hash(i + 17, seed);
        let (x, z) = (hash(seed, i + 41) * std::f32::consts::TAU).sin_cos();
        let outward = vec3(x, 0., z);
        let mist = kind == SPRING || (kind == FALL && (reduced || i % 3 == 0));
        let period = if mist {
            2.4 + variation
        } else {
            0.58 + 0.55 * variation
        };
        let age = if reduced {
            0.18 + 0.42 * phase
        } else {
            (time / period as f64 + phase as f64).rem_euclid(1.) as f32
        };
        let (offset, radius, colour, form) = if mist {
            let height = if kind == SPRING { 3.8 } else { 1.9 };
            let offset = outward * (0.25 + 1.3 * variation + 0.42 * age)
                + Vec3::Y * (0.13 + height * age)
                + drift * (2.1 * age * age);
            (offset, 0.52 + age, c(0xdff4fa, 0.29), 2.)
        } else if reduced {
            (
                outward * variation + Vec3::Y * 0.1,
                0.7,
                c(0xff7c28, 0.5),
                0.,
            )
        } else {
            // A short ballistic arc returns to the liquid at end of life.
            let y = 0.08 + 4.9 * period * period * age * (1. - age);
            let offset = outward * (0.35 + variation + 1.25 * age) + Vec3::Y * y;
            if kind == LAVA {
                (offset, 0.15 - 0.1 * age, c(0xffad43, 0.92), 0.)
            } else {
                (offset, 0.09 - 0.04 * age, c(0xe4f6ff, 0.78), 4.)
            }
        };
        let pos = at + offset;
        let mut colour = colour;
        colour[3] *= fade
            * mjuk(0., 0.14, age)
            * mjuk(1., 0.68, age)
            * mjuk(0.65, 2.2, pos.distance_squared(camera));
        if colour[3] > 0.002 {
            emit(pos, radius * (1. + 0.011 * d), colour, form, age);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn misses_are_cached_and_vents_stay_on_the_rock() {
        let p = vec3(-376201., 149., 82156.);
        let mut cache = Cache::default();
        cache.sample(p, 0., |_| None);
        cache.sample(p, 0.19, |_| panic!("empty tile searched twice"));
        cache.sample(p, 0.21, |at| Some((at, LAVA)));
        cache.sample(p + Vec3::X, 0.42, |at| Some((at, LAVA)));
        assert_eq!(cache.active, Some((p, LAVA)));
        cache.sample(p + Vec3::X * 9., 0.63, |at| Some((at, LAVA)));
        assert_eq!(cache.previous, Some((p, LAVA)));
        assert_eq!(cache.active, Some((p + Vec3::X * 9., LAVA)));
        // A sky seam discards both plumes even within the query interval.
        cache.sample(p.with_y(151.), 0.64, |at| Some((at, 1)));
        assert!(cache.previous.is_none() && cache.active.is_none());
        for kind in [FALL, SPRING, LAVA] {
            assert!(visible(kind, None));
            for field in [Falt::Is, Falt::Kol, Falt::Anga] {
                assert!(!visible(kind, Some(field)));
            }
        }
        assert!(!visible(LAVA, Some(Falt::Blott)));
    }

    #[test]
    fn cues_start_at_actual_reach_and_underfold_sources() {
        use karna::varld::expanse::{deep, reach::waters};
        let check = |q: karna::Vec2, y: f32, kind| {
            let at = vec3(q.x, y, q.y);
            let player = at + vec3(1., 1., 0.);
            let mut cache = Cache::default();
            cache.sample(player, 0., crate::surface::river_signs);
            let (origin, effect) = cache.active.expect("source has no ambient effect");
            assert_eq!(effect, kind);
            assert!(origin.distance(at) < 2., "{origin:?} vs {at:?}");
            assert!(origin != player);
        };
        for r in deep::waters::courses().iter().filter(|r| r.hot || r.lava) {
            let q = r.at(0.5);
            check(
                q,
                deep::waters::sample(q).unwrap().level,
                if r.hot { SPRING } else { LAVA },
            );
        }
        let runs = waters::runs();
        let fall = runs.iter().find(|r| r.has_fall()).unwrap();
        let q = fall.at(0.54 + 3. / fall.length());
        check(q, waters::sample(q).unwrap().level, FALL);
        for (head, kind) in [(waters::Head::Hot, SPRING), (waters::Head::Fissure, LAVA)] {
            let r = runs.iter().find(|r| r.head == head).unwrap();
            check(r.from, r.high, kind);
        }
    }

    #[test]
    fn bounded_spray_steam_and_sparks_keep_reduced_motion_still() {
        let at = vec3(-385205., 21.5, 314253.);
        let camera = at + Vec3::X * 10.;
        let now = 1_850_000_000.;
        for (kind, expected_form) in [(FALL, 4.), (SPRING, 2.), (LAVA, 0.)] {
            let frame = |time, low, reduced| {
                let mut out = vec![];
                plume(
                    (at, kind),
                    camera,
                    time,
                    low,
                    reduced,
                    |pos, radius, colour, form, age| {
                        assert!(pos.y > at.y && pos.distance(at) < 6.);
                        assert!(radius > 0. && (0.0..1.).contains(&colour[3]));
                        out.push((pos, radius, colour, form, age));
                    },
                );
                out
            };
            let full = frame(now, false, false);
            assert!(full.len() <= 12 && full.iter().any(|m| m.3 == expected_form));
            assert_ne!(full, frame(now + 0.03, false, false));
            assert!(frame(now, true, false).len() <= 6);
            let still = frame(now, false, true);
            assert_eq!(still.len(), 4);
            assert_eq!(still, frame(now + 13., false, true));
            plume(
                (at, kind),
                at + Vec3::X * 90.,
                now,
                false,
                false,
                |_, _, _, _, _| panic!("outside fade distance"),
            );
        }
    }
}
