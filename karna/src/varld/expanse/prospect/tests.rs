use super::super::traverse::traverse;
use super::*;
use crate::varld::{Varld, surface_floor};

fn ground(p: Vec2) -> f32 {
    surface_floor(p.x, p.y)
}

// The height difference is linear inside each collision triangle. Test the
// three families of edges, including the x+z diagonal of every two-metre cell.
// Use f64 to calculate crossings near the edge of the chart.
fn visible(eye: Vec2, y: f32, target: Vec2, lift: f32) -> bool {
    let end = ground(target) + lift;
    let a = eye.as_dvec2();
    let b = target.as_dvec2();
    for (from, to) in [(a.x, b.x), (a.y, b.y), (a.x + a.y, b.x + b.y)] {
        let low = (from.min(to) * 0.5).floor() as i32;
        let high = (from.max(to) * 0.5).ceil() as i32;
        for i in low + 1..high {
            let t = (2. * i as f64 - from) / (to - from);
            if ground(a.lerp(b, t).as_vec2()) >= lerp(y, end, t as f32) {
                return false;
            }
        }
    }
    true
}

impl Pass {
    fn first_view(&self, eye: Vec2, y: f32) -> [bool; 4] {
        let [a, b] = self.shelves();
        let top = self.point(
            self.crown
                - vec2(
                    match self.rock {
                        Salt => 0.,
                        Bench => 0.185,
                        _ => 0.13,
                    },
                    0.,
                ),
        );
        let foot = self.point(HOLLOW);
        let patch = |p: Vec2, yes: bool| {
            [-1.4, 0., 1.4]
                .into_iter()
                .all(|d| visible(eye, y, p + self.side * d, 0.25) == yes)
        };
        [
            patch(top, true),
            patch(foot, false),
            patch(self.point(a), false),
            patch(self.point(b), false),
        ]
    }
    fn second_view(&self, eye: Vec2) -> [bool; 4] {
        let [a, b] = self.shelves();
        [a, b, HOLLOW, self.home() + vec2(0.065, 0.)]
            .map(|p| visible(eye, ground(eye) + 1.65, self.point(p), 0.25))
    }
}

#[test]
fn silhouette_hides_the_foot_and_flanks_across_the_approach() {
    let mut failures = Vec::new();
    for (pass, &(name, _)) in passes().iter().zip(reach::SIGHTS) {
        for d in [-2., 0., 2.] {
            let at = pass.start + pass.side * d;
            assert_eq!(
                pass.first_view(at, ground(at) + 1.65),
                [true; 4],
                "{name} lateral {d}"
            );

            // Settled, unobstructed shoulder boom in huvud.gd. A taller
            // saddle sees over the salt crust long before a walker does.
            use crate::data::Sort::{Jattebock, Stenbagge};
            for mount in [None, Some(Stenbagge), Some(Jattebock)] {
                let saddle = mount.map_or(0., |s| s.def().rid.unwrap().sits);
                let boom = 4.45 + (0.82 * saddle).min(4.8);
                let pivot = if mount.is_some() { saddle + 1.08 } else { 1.47 };
                for pitch in [-0.121_f32, -0.15, -0.18] {
                    let eye = at - pass.axis * (boom * pitch.cos()) + pass.axis.perp() * 0.38;
                    let y = ground(at) + pivot + 0.35 - boom * pitch.sin();
                    assert_eq!(
                        pass.first_view(eye, y),
                        [true; 4],
                        "{name} lateral {d} mount {mount:?} pitch {pitch}"
                    );
                }
            }
        }
        for eye in [pass.point(Vec2::X), pass.point(pass.lip())] {
            let view = pass.second_view(eye);
            if view != [true; 4] {
                failures.push((name, eye, view));
            }
        }
    }
    assert!(failures.is_empty(), "{failures:?}");
}

#[test]
fn the_dry_cart_pan_and_the_timber_switchback_offer_different_tradeoffs() {
    // Compare route lengths relative to each local crest. Scaling a single
    // path to match the run of every hill used to give a 71–73% premium.
    let mut groups = [0; 3];
    for (pass, &(name, _)) in passes().iter().zip(reach::SIGHTS) {
        let low: f32 = pass.trail().windows(2).map(|p| p[0].distance(p[1])).sum();
        let direct = pass.run + pass.point(Vec2::X).distance(pass.point(HOLLOW));
        let relative = low / direct;
        assert!(relative > 1., "{name} low way no longer a detour");
        if name == "Copper Basin" {
            assert!(
                relative < 1.35,
                "the salt cart should stay close to the rim"
            );
        }
        if name == "Larkwood" {
            assert!(relative > 2., "the log skid should double back");
        }
        groups[if relative < 1.5 {
            0
        } else if relative < 1.8 {
            1
        } else {
            2
        }] += 1;
    }
    assert!(
        groups.iter().all(|&count| count >= 3),
        "detours by cost {groups:?}"
    );
}

#[test]
fn two_routes_reach_the_same_hollow_on_foot() {
    let world = Varld::ny();
    let mut failures = Vec::new();
    for (pass, &(name, _)) in passes().iter().zip(reach::SIGHTS) {
        let over = [pass.start, pass.point(Vec2::X), pass.point(HOLLOW)];
        let around = pass.trail();
        let short = traverse(&world, &over, ground);
        let long = traverse(&world, &around, ground);
        let mut back = around;
        back.reverse();
        let home = traverse(&world, &back, ground);
        if short != Some(pass.wall) || long != Some(false) || home != Some(false) {
            failures.push((name, short, long, home, pass.wall));
        }
    }
    assert!(failures.is_empty(), "{failures:?}");
}

#[test]
fn packed_trails_follow_the_low_route_and_leave_the_crest_bare() {
    use crate::varld::vag_avst;

    for (i, &(name, start)) in reach::SIGHTS.iter().enumerate() {
        let path = trail(i);
        assert_eq!(path[0], start);
        for leg in path.windows(2) {
            let normal = (leg[1] - leg[0]).normalize().perp();
            for n in 0..=16 {
                let p = leg[0].lerp(leg[1], n as f32 / 16.);
                assert!(vag_avst(p) < 0.1, "gap at {name} {p:?}");
            }
            let mid = leg[0].lerp(leg[1], 0.5);
            for side in [normal, -normal] {
                assert!(vag_avst(mid + side * 2.8) <= 3., "narrow trail at {name}");
                assert!(vag_avst(mid + side * 4.) > 3.6, "wide trail at {name}");
            }
        }
        assert!(
            vag_avst(passes()[i].point(Vec2::X)) > 9.,
            "paved crest at {name}"
        );
    }
}

#[test]
fn the_low_way_enters_the_frame_before_it_rounds_the_shoulder() {
    // At 65 degrees vertical even a 4:3 view has a 40 degree half-angle.
    // Keep the eye on the distant summit and leave margin at the edge.
    for (pass, &(name, _)) in passes().iter().zip(reach::SIGHTS) {
        let start = pass.start;
        let eye = ground(start) + 1.65;
        let path = pass.trail();
        let delta = path[1] - start;
        let direction = delta.normalize();
        let angle = direction.dot(pass.axis).acos().to_degrees();
        assert!((18.0..37.0).contains(&angle), "{name} first bend {angle}");
        assert!(delta.length() >= 7., "{name} turns too early");
        for metres in [5., 7.] {
            assert!(
                visible(start, eye, start + metres * direction, 0.),
                "{name} at {metres} m"
            );
        }
    }
}

#[test]
fn the_four_harbour_outcrops_differ_even_without_scale_or_bearing() {
    // Sample the collision surface in the local frame. A taller or rotated
    // copy of the same cone should not pass as a new wayfinding feature.
    let mut profiles: Vec<Vec<f32>> = Vec::new();
    for pass in &passes()[..4] {
        let mut profile = Vec::new();
        for x in -3..=3 {
            for y in -4..=4 {
                let local = pass.home() + vec2(x as f32, y as f32) * 0.085;
                profile.push((ground(pass.point(local)) - pass.base).max(0.));
            }
        }
        let peak = profile.iter().copied().fold(0., f32::max);
        assert!(peak > 5.);
        for sample in &mut profile {
            *sample /= peak;
        }
        for (i, other) in profiles.iter().enumerate() {
            let mean = profile
                .iter()
                .zip(other)
                .map(|(a, b)| (a - b).abs())
                .sum::<f32>()
                / profile.len() as f32;
            assert!(
                mean > 0.08,
                "{} and {} differ by {mean}",
                reach::SIGHTS[i].0,
                reach::SIGHTS[profiles.len()].0
            );
        }
        profiles.push(profile);
    }
}

// Protect the half-hidden shelves when both paths come round the spur.
// Test a conservative crown envelope including the outer boughs.
#[test]
fn branches_frame_both_reveals_and_the_return_marker() {
    use crate::varld::{BIT, ecology::Kind};
    use glam::Vec3Swizzles;
    let mut blocked = Vec::new();
    for (pass, &(name, anchor)) in passes().iter().zip(reach::SIGHTS) {
        let c = (anchor / BIT).floor().as_ivec2();
        let mut stems = Vec::new();
        for z in c.y - 8..=c.y + 8 {
            for x in c.x - 8..=c.x + 8 {
                crate::varld::ecology::scatter(false, x, z, |p| {
                    if p.pos.y < 150.
                        && p.obstacle().is_some()
                        && !matches!(p.kind, Kind::Log | Kind::Stump)
                    {
                        stems.push(p);
                    }
                });
            }
        }
        let [a, b] = pass.shelves();
        let targets = [a, b, HOLLOW, pass.home() + vec2(0.065, 0.)];
        for eye in [pass.point(Vec2::X), pass.point(pass.lip())] {
            let eye_y = ground(eye) + 1.65;
            for target in targets.map(|p| pass.point(p)) {
                let target_y = ground(target) + 0.25;
                if stems.iter().any(|tree| {
                    let p = tree.pos.xz();
                    let t = ((target - eye).dot(p - eye) / (target - eye).length_squared())
                        .clamp(0., 1.);
                    let y = lerp(eye_y, target_y, t);
                    let span = match tree.kind {
                        Kind::Snag => 1.35,
                        Kind::Birch | Kind::Fir => 3.,
                        _ => 4.8,
                    };
                    tree.pos.y + tree.scale * 11. >= y
                        && p.distance(eye.lerp(target, t)) < span * tree.scale
                }) {
                    blocked.push((name, eye, target));
                }
            }
        }
    }
    assert!(
        blocked.is_empty(),
        "{} blocked of 160 rays, first {:?}",
        blocked.len(),
        blocked.first()
    );
}
