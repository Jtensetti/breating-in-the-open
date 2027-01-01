//! Hoofed mounts use the same stride phase for their rig, saddle and local
//! contacts. The phase is presentation only, never a second movement clock.
use karna::{Vec3, brus::mjuk, data::{Sak, Sort}, kemi::Mark, kropp::Lage, vec3};
use std::f32::consts::{PI, TAU};

/// These two rigs share a fore/hind hoof chain. Keep the six-legged
/// Copperjaw on alternating tripods and the two-legged Skerrick on foot.
pub fn hoofed(kind: Sort) -> bool {
    matches!(kind, Sort::Ragbock | Sort::Jattebock)
}

pub fn mounted(speed: f32, kind: Sort, mode: Lage) -> (f32, f32) {
    if !hoofed(kind) {
        return super::stride(speed, kind.def().h / 1.7);
    }
    if mode != Lage::Mark {
        return (0., 0.);
    }
    let ride = kind.def().rid.unwrap();
    let height = if kind == Sort::Jattebock { 1.58 } else { 1.12 };
    // At mid-stance the hoof moves backwards at h * swing * frequency.
    // Open out the stride above a trot. Bound extrapolated network speeds.
    let trot = (speed / ride.ga).clamp(0., 1.).sqrt();
    let run = ((speed - ride.ga) / (ride.spring - ride.ga).max(0.1)).clamp(0., 1.);
    let swing = trot + 0.45 * run;
    let cadence = speed / (height * 0.51 * swing).max(0.01);
    (swing, cadence.clamp(3.5, 17.))
}

#[derive(Debug)]
pub struct Contact {
    pub offset: Vec3,
    pub sound: &'static str,
    pub hind: bool,
}

/// The two diagonals separate as the animal gathers speed. Angle order is
/// fore left, fore right, hind left, hind right, as in figur.gdshader.
/// Emit one sound per diagonal in trot. After a stall let the newest impact
/// through without replaying a backlog of footfalls.
pub fn contact(kind: Sort, yaw: f32, phase: f32, swing: f32, advance: f32) -> Option<Contact> {
    let run = mjuk(1., 1.45, swing);
    let beats = [1.50 * run, PI - 0.62 * run, PI + 2.10 * run, 0.];
    let mut newest = None;
    let mut window = advance.min(PI);
    for (foot, angle) in beats.into_iter().enumerate() {
        if foot % 2 == 0 && run < 0.55 {
            continue;
        }
        let age = (phase - angle).rem_euclid(TAU);
        if age < window {
            newest = Some(foot);
            window = age;
        }
    }
    let foot = newest?;
    let (width, length) = if kind == Sort::Jattebock {
        (0.50, 0.91)
    } else {
        (0.29, 0.71)
    };
    let x = if foot % 2 == 0 { width } else { -width };
    let z = if foot >= 2 { -length } else { length };
    let (s, c) = yaw.sin_cos();
    Some(Contact {
        offset: vec3(x * c + z * s, 0., z * c - x * s),
        sound: if foot >= 2 { "hoof_push" } else { "hoof_set" },
        hind: foot >= 2,
    })
}

pub fn dust(ground: Mark) -> Option<u32> {
    match ground {
        Mark::Sand => Some(0xe9c084),
        Mark::Sno => Some(0xd5ecfb),
        Mark::Aska => Some(0x9d8b81),
        Mark::Jord => Some(0xa87251),
        Mark::Grus => Some(0xb09d89),
        Mark::Gras | Mark::Ljung => Some(0xbfab78),
        _ => None,
    }
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Disturbance {
    None,
    /// Colour, and how far a light bed flies off the heel.
    Dust(u32, f32),
    Spray(u32),
}

/// What clothing sounds like follows from the ware it is made of.
pub fn worn(dress: Sak) -> Option<&'static str> {
    let (kind, ..) = dress.utr()?;
    Some(match karna::data::VARA[kind as usize] {
        Sak::Malm => "worn_ore",
        Sak::Vass => "worn_reed",
        Sak::Frostglas => "worn_glass",
        _ => "worn_hide",
    })
}

/// The tread comes from the bed. The surface film determines whether the
/// heel lifts dust, shakes off drops, or skates on solid ice.
pub fn step(m: Mark, field: Option<karna::kemi::Falt>, rain: f32) -> (&'static str, Disturbance) {
    use karna::kemi::{Falt, Mark::*};
    use karna::kropp::ground::wetness;
    if field == Some(Falt::Is) {
        return ("step_ice", Disturbance::None);
    }
    let wet = wetness(m, field, rain) > 0.52;
    let sound = match m {
        Lera => "step_mud",
        Jord if wet => "step_mud",
        Jord => "steg",
        Torv => "step_peat",
        Sten => "step_stone",
        Grus => "step_gravel",
        Gras | Ljung | Moss => "step_grass",
        Sand => "step_sand",
        Mineral => "step_ore",
        Tra => "step_plank",
        Vatten => "step_wade",
        Sno => "step_snow",
        Aska => "step_sand",
        Lava => "steg",
    };
    let trail = if wet {
        Disturbance::Spray(match m {
            Torv => 0x796249,
            Jord | Lera => 0x935e46,
            Sand => 0xc3aa78,
            _ => 0x94cbd9,
        })
    } else {
        let fly = (1.3 / m.physics().density).sqrt().clamp(0.6, 1.8);
        dust(m).map_or(Disturbance::None, |c| Disturbance::Dust(c, fly))
    };
    (sound, trail)
}

/// True while a body stands so close to the camera that it covers the play.
/// Once hidden it stays so for another hand's breadth, so nobody flickers at the edge.
pub fn fills_view(eye: Vec3, foot: Vec3, height: f32, hidden: bool) -> bool {
    let nearest = foot.with_y(eye.y.clamp(foot.y, foot.y + height));
    eye.distance(nearest) < if hidden { 1.35 } else { 1.1 }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn clothing_sounds_of_its_own_ware() {
        let heard: std::collections::HashSet<_> = (0..4).filter_map(|i| worn(Sak::rustning(i, 0, 2))).collect();
        assert_eq!(heard.len(), 4);
        assert!(heard.iter().all(|n| crate::ljud::NAMN.contains(n)), "{heard:?}");
        assert_eq!(worn(Sak::Malm), None, "ore in a bag is not worn");
    }

    #[test]
    fn only_a_body_against_the_lens_leaves_the_picture() {
        let foot = Vec3::new(4., 1., 4.);
        assert!(fills_view(foot + Vec3::new(0.6, 1.5, 0.), foot, 1.7, false));
        assert!(!fills_view(foot + Vec3::new(1.2, 1.5, 0.), foot, 1.7, false));
        assert!(fills_view(foot + Vec3::new(1.2, 1.5, 0.), foot, 1.7, true));
        assert!(!fills_view(foot + Vec3::new(1.4, 1.5, 0.), foot, 1.7, true));
        // Looking down from above someone's head is not the same as standing in them.
        assert!(!fills_view(foot + Vec3::Y * 3., foot, 1.7, false));
    }
    #[test]
    fn dry_beds_have_individual_steps_and_wet_beds_never_puff_dust() {
        use karna::kemi::{Falt, Mark::*};
        let mut sounds = std::collections::HashSet::new();
        for m in [Sten, Lera, Jord, Sand, Grus, Gras, Torv, Mineral] {
            let (sound, _) = step(m, None, 0.);
            assert!(sounds.insert(sound) && crate::ljud::NAMN.contains(&sound));
            assert!(matches!(step(m, None, 1.).1, Disturbance::Spray(_)));
            assert_eq!(step(m, Some(Falt::Blott), 0.), step(m, None, 1.));
            assert_eq!(step(m, Some(Falt::Is), 1.), ("step_ice", Disturbance::None));
        }
        assert_eq!(step(Jord, None, 1.).0, step(Lera, None, 0.).0);
        assert!(matches!(step(Vatten, None, 0.).1, Disturbance::Spray(_)));
    }

    #[test]
    fn longer_reach_and_quicker_beat_without_sliding_at_mid_stance() {
        for (sort, height) in [(Sort::Ragbock, 1.12), (Sort::Jattebock, 1.58)] {
            let ride = sort.def().rid.unwrap();
            let trot = mounted(ride.ga, sort, Lage::Mark);
            let run = mounted(ride.spring, sort, Lage::Mark);
            assert!(run.0 > trot.0 && run.1 > trot.1);
            for (speed, (swing, rate)) in [(ride.ga, trot), (ride.spring, run)] {
                assert!((height * rate * 0.51 * swing - speed).abs() < 0.1);
            }
            assert_eq!(mounted(0., sort, Lage::Mark).0, 0.);
            for mode in [Lage::Luft, Lage::Sim, Lage::Glid] {
                assert_eq!(mounted(ride.spring, sort, mode), (0., 0.));
            }
        }
        assert!(!hoofed(Sort::Stenbagge));
        assert!(!hoofed(Sort::Vindlopare));
    }

    #[test]
    fn two_diagonals_then_four_feet_even_across_phase_wrap() {
        for frames in [12, 24, 60, 120] {
            for (swing, count) in [(1., 2), (1.45, 4)] {
                let step = TAU / frames as f32;
                let hits: Vec<_> = (0..frames)
                    .filter_map(|i| {
                        let phase = (5.01 + i as f32 * step) % TAU;
                        contact(Sort::Ragbock, 0., phase, swing, step)
                    })
                    .collect();
                assert_eq!(hits.len(), count);
                assert_eq!(hits.iter().filter(|h| h.hind).count(), count / 2);
                for h in hits {
                    assert_eq!(h.offset.z < 0., h.hind);
                }
            }
        }
        let hit = contact(Sort::Jattebock, PI * 0.5, 0.01, 1.45, 0.02).unwrap();
        assert!(hit.hind && hit.offset.x < 0.);
        for surface in [Mark::Tra, Mark::Vatten, Mark::Sten, Mark::Moss] {
            assert_eq!(dust(surface), None);
        }
        assert_ne!(dust(Mark::Sno), dust(Mark::Sand));
    }
}
