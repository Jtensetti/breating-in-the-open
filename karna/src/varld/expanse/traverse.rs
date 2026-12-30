//! Walk authored routes through the same world and controller used in game.
use crate::kropp::{Fysik, MANNISKA};
use crate::varld::Varld;
use glam::Vec2;

/// Return None if blocked, or whether the traveller needed to climb.
pub(super) fn traverse(world: &Varld, steps: &[Vec2], floor: fn(Vec2) -> f32) -> Option<bool> {
    travel(world, steps, floor, &MANNISKA)
}

fn travel(world: &Varld, steps: &[Vec2], floor: fn(Vec2) -> f32, profile: &Fysik) -> Option<bool> {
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
