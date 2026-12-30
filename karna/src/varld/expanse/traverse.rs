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
    on_step: impl FnMut(&crate::kropp::Kropp),
) -> Option<bool> {
    steer(world, steps, floor, profile, 0, on_step)
}

fn steer(
    world: &Varld,
    steps: &[Vec2],
    floor: fn(Vec2) -> f32,
    profile: &Fysik,
    buttons: u16,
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
        let speed = if buttons & crate::kropp::knapp::WALK != 0 {
            crate::kropp::WALK
        } else {
            profile.ga
        };
        let seconds = 4. + 2. * distance / speed;
        for _ in 0..(seconds / crate::DT).ceil() as usize {
            let delta = dest - vec2(body.pos.x, body.pos.z);
            if delta.length() < 0.6 {
                break;
            }
            let input = Indata {
                dir: delta.normalize(),
                knappar: buttons,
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

// Walk every metre of a gallery. A waypoint changes
// the steering target only. The controller carries the same body, velocity
// and movement remainder through both chambers and all the way back.
fn gallery_round_trip(index: usize) {
    use super::deep::roads;
    use crate::data::Sort;
    use crate::kropp::Lage;
    use crate::proto::JagLage;
    use crate::strid::fysik;
    use crate::varld::under_floor;
    use glam::vec2;

    let world = Varld::ny();
    let road = roads()[index];
    let (port, start) = (road.from, road.point(0.));
    let (inland, end) = (road.to, road.point(1.));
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

// Two approaches and one pair of outer legs per district. Split up the
// long runs so that a fault can be reproduced one journey at a time.
macro_rules! gallery_tests {
    ($($name:ident => $index:literal),*) => {$(
        #[test]
        #[ignore = "Both directions on foot and Copperjaw"]
        fn $name() { gallery_round_trip($index); }
    )*};
}
gallery_tests! {
    home_to_wick => 4, home_to_knife => 5, home_to_kiln => 6, home_to_keels => 7,
    strings_to_steps => 8, cup_to_shelf => 9, ring_to_curtain => 10, roots_to_pool => 11,
    scar_to_steps => 12, prongs_to_shelf => 13, rift_to_curtain => 14, pith_to_pool => 15,
    steps_to_prongs => 16, shelf_to_rift => 17, curtain_to_pith => 18, pool_to_scar => 19
}

#[test]
fn from_four_working_shaft_landings_across_the_old_world_rim_and_back() {
    use super::deep::{aprons, roads};
    use crate::{
        data::Sort,
        proto::JagLage,
        strid::fysik,
        varld::{hiss, regional_lifts, under_floor},
    };
    use glam::{vec2, vec3};
    let world = Varld::ny();
    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: MANNISKA.maxork,
        orkfaktor: 1.,
        ..Default::default()
    });
    let mut broken = vec![];
    for (i, a) in aprons().iter().enumerate() {
        let lift = regional_lifts()
            .iter()
            .find(|l| vec2(l.bottom.x, l.bottom.z) == a.path[0])
            .unwrap();
        assert_eq!(hiss(lift.top).unwrap().1, lift.bottom);
        let mut path = a.path.to_vec();
        let road = roads()[4 + i];
        assert_eq!(path[8], road.point(0.));
        for n in 1..=12 {
            path.push(road.point(n as f32 * 15. / road.length()));
        }
        let metres: f32 = path.windows(2).map(|w| w[0].distance(w[1])).sum();
        println!("{} to 180 m past the seam {metres:.1} m", lift.name);
        for n in (0..path.len() - 1).rev() {
            path.push(path[n]);
        }
        for f in [&MANNISKA, &mount] {
            let mut last = vec3(0., 0., 0.);
            let result = observe(
                &world,
                &path,
                |p| under_floor(p.x, p.y),
                f,
                |body| last = body.pos,
            );
            if result != Some(false) || hiss(last).map(|h| h.1) != Some(lift.top) {
                broken.push((lift.name, f.rider, result, last));
            }
        }
    }
    assert!(broken.is_empty(), "{broken:?}");
}

// Walking and jogging have different commanded speeds. Start at the actual
// shaft and keep a single body all the way to the distant quay and back.
#[test]
#[ignore = "Four long walks using the walk button throughout"]
fn walk_from_each_lift_to_its_first_port_and_back() {
    use super::deep::{aprons, roads};
    use crate::{
        kropp::{WALK, knapp},
        varld::{hiss, under_floor},
    };
    use glam::vec2;
    let world = Varld::ny();
    for (i, a) in aprons().iter().enumerate() {
        let road = roads()[4 + i];
        let count = (road.length() / 20.).ceil() as usize;
        let mut path = a.path.to_vec();
        path.extend((1..=count).map(|k| road.point(k as f32 / count as f32)));
        let length: f64 = path
            .windows(2)
            .map(|w| f64::from(w[0].distance(w[1])))
            .sum();
        let end = road.point(1.);
        for n in (0..path.len() - 1).rev() {
            path.push(path[n]);
        }
        let mut ticks = 0u64;
        let mut outbound = None;
        let mut last = glam::Vec3::ZERO;
        let result = steer(
            &world,
            &path,
            |p| under_floor(p.x, p.y),
            &MANNISKA,
            knapp::WALK,
            |body| {
                last = body.pos;
                ticks += 1;
                if outbound.is_none() && vec2(last.x, last.z).distance(end) < 0.6 {
                    outbound = Some(ticks);
                }
            },
        );
        assert_eq!(result, Some(false), "{} at {last:?}", road.to);
        assert!(hiss(last).is_some());
        let hours = |steps: u64| steps as f64 / (crate::HZ as f64 * 3600.);
        let out = hours(outbound.unwrap());
        let back = hours(ticks) - out;
        for duration in [out, back] {
            let speed = length / (duration * 3600.);
            assert!(
                (speed / f64::from(WALK) - 1.).abs() < 0.015,
                "{} at {speed} m/s",
                road.to
            );
        }
        println!(
            "Lift to {} {:.2} km, walk {out:.2} h, return {back:.2} h",
            road.to,
            length / 1000.
        );
    }
}
