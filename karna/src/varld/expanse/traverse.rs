//! Walk authored routes through the same world and controller used in game.
use crate::kropp::{Fysik, MANNISKA};
use crate::varld::Varld;
use glam::Vec2;

/// Return None if blocked, or whether the traveller needed to climb.
pub(super) fn traverse(world: &Varld, steps: &[Vec2], floor: fn(Vec2) -> f32) -> Option<bool> {
    travel(world, steps, floor, &MANNISKA)
}

pub(super) fn travel(
    world: &Varld,
    steps: &[Vec2],
    floor: fn(Vec2) -> f32,
    profile: &Fysik,
) -> Option<bool> {
    observe(world, steps, floor, profile, |_| {})
}

pub(super) fn observe(
    world: &Varld,
    steps: &[Vec2],
    floor: fn(Vec2) -> f32,
    profile: &Fysik,
    mut on_step: impl FnMut(&crate::kropp::Kropp),
) -> Option<bool> {
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, Omgivning, steg};
    use glam::{vec2, vec3};
    let start = *steps.first()?;
    let env = Omgivning {
        varld: world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut body = Kropp {
        pos: vec3(start.x, floor(start), start.y),
        ork: profile.maxork,
        ..Default::default()
    };
    let mut climbed = false;
    for &dest in &steps[1..] {
        // Twice the normal travel time, plus time to start or turn.
        let distance = dest.distance(vec2(body.pos.x, body.pos.z));
        let seconds = 4. + 2. * distance / profile.ga;
        for _ in 0..(seconds / crate::DT).ceil() as usize {
            let delta = dest - vec2(body.pos.x, body.pos.z);
            if delta.length() < 0.6 {
                break;
            }
            let input = Indata {
                dir: delta.normalize(),
                ..Default::default()
            };
            steg(&mut body, profile, &input, &env, false, crate::DT);
            on_step(&body);
            climbed |= body.lage == Lage::Klattra;
        }
        if dest.distance(vec2(body.pos.x, body.pos.z)) >= 0.6 {
            return None;
        }
    }
    Some(climbed)
}

#[test]
fn home_passages_are_walkable_in_both_directions() {
    use crate::varld::{surface_floor, vaults};

    let world = Varld::ny();
    for v in &vaults::CUTS {
        let mut steps = v.approach();
        for direction in ["outbound", "return"] {
            assert_eq!(
                traverse(&world, &steps, |p| surface_floor(p.x, p.y)),
                Some(false),
                "{} {direction} blocked or required climbing along {steps:?}",
                v.name
            );
            steps.reverse();
        }
    }
}

#[test]
fn copperjaw_can_ride_both_ways_on_the_pass_trails() {
    use super::{prospect, reach};
    use crate::data::Sort;
    use crate::proto::JagLage;
    use crate::strid::fysik;
    use crate::varld::{surface_floor, vaults};

    let world = Varld::ny();
    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: MANNISKA.maxork,
        orkfaktor: 1.,
        ..Default::default()
    });
    assert!(mount.rider && !mount.klattrar);
    let ride = |name: &str, steps: &mut [Vec2]| {
        for direction in ["outbound", "return"] {
            assert_eq!(
                travel(&world, steps, |p| surface_floor(p.x, p.y), &mount),
                Some(false),
                "Copperjaw blocked at {name} {direction} along {steps:?}"
            );
            steps.reverse();
        }
    };
    for (i, &(name, _)) in reach::SIGHTS.iter().enumerate() {
        ride(name, &mut prospect::trail(i));
    }
    for v in &vaults::CUTS {
        ride(v.name, &mut v.approach());
    }
}

// Walk every metre of each harbour-to-inland gallery. A waypoint changes
// the steering target only. The controller carries the same body, velocity
// and movement remainder through both chambers and all the way back.
fn gallery_round_trip(index: usize) {
    use super::deep::{SIGHTS, roads};
    use crate::data::Sort;
    use crate::kropp::Lage;
    use crate::proto::JagLage;
    use crate::strid::fysik;
    use crate::varld::under_floor;
    use glam::vec2;

    let world = Varld::ny();
    let road = roads()[index];
    let (port, start) = SIGHTS[index];
    let (inland, end) = SIGHTS[index + 4];
    let count = (road.length() / 20.).ceil() as usize;
    let mut steps: Vec<_> = (0..=count)
        .map(|i| road.point(i as f32 / count as f32))
        .collect();
    assert!(steps[0].distance(start) < 0.1 && steps[count].distance(end) < 0.1);
    let length: f64 = steps.windows(2).map(|p| p[0].distance(p[1]) as f64).sum();
    println!("{port} to {inland} along {length:.1} m of gallery");
    for i in (0..count).rev() {
        steps.push(steps[i]);
    }

    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: MANNISKA.maxork,
        orkfaktor: 1.,
        ..Default::default()
    });
    assert!(mount.rider && !mount.klattrar);
    let mut jogging = 0;
    for (name, profile) in [("jog", &MANNISKA), ("Copperjaw", &mount)] {
        let mut ticks = 0_u64;
        let mut outbound = None;
        let mut last = start;
        let mut metres = 0_f64;
        let mut reached = false;
        let result = observe(
            &world,
            &steps,
            |p| under_floor(p.x, p.y),
            profile,
            |body| {
                let p = vec2(body.pos.x, body.pos.z);
                metres += last.distance(p) as f64;
                last = p;
                ticks += 1;
                reached |= p.distance_squared(end) < 0.6 * 0.6;
                if reached && outbound.is_none() {
                    outbound = Some(ticks);
                }
                assert!(
                    matches!(body.lage, Lage::Mark | Lage::Luft) && body.luft < 0.7,
                    "{port} {name} lost footing at {body:?}"
                );
                // The wear deliberately dies out at each chamber junction.
                if p.distance_squared(start).min(p.distance_squared(end)) > 12. * 12. {
                    let wear = road.wear(p);
                    assert!(
                        wear >= 0.6,
                        "{port} {name} left gallery at {p:?}, wear {wear}"
                    );
                }
            },
        );
        assert_eq!(result, Some(false), "{port} {name} blocked at {last:?}");
        assert!(
            reached && last.distance(start) < 0.6,
            "{port} {name} missed a chamber"
        );
        assert!(metres >= 2. * start.distance(end) as f64 - 2.);
        let hours = |t: u64| t as f64 / (crate::HZ as f64 * 3600.);
        println!(
            "{port} {name} one way {:.2} h, round trip {:.2} h over {metres:.1} m",
            hours(outbound.unwrap()),
            hours(ticks)
        );
        if profile.rider {
            assert!(ticks < jogging, "no gain from riding to {inland}");
        } else {
            jogging = ticks;
        }
    }
}

#[test]
#[ignore = "Full return journeys on foot and Copperjaw"]
fn long_gallery_snuffed_wick_to_broken_strings() {
    gallery_round_trip(0);
}

#[test]
#[ignore = "Full return journeys on foot and Copperjaw"]
fn long_gallery_salt_knife_to_inverted_cup() {
    gallery_round_trip(1);
}

#[test]
#[ignore = "Full return journeys on foot and Copperjaw"]
fn long_gallery_cold_kiln_to_clinker_ring() {
    gallery_round_trip(2);
}

#[test]
#[ignore = "Full return journeys on foot and Copperjaw"]
fn long_gallery_joined_keels_to_larkwoods_roots() {
    gallery_round_trip(3);
}
