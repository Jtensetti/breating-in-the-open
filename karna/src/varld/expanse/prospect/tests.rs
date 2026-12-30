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
    fn first_view(&self, offset: f32, boom: f32) -> [bool; 4] {
        let step = self.start + self.side * offset;
        let eye =
            step - self.axis * (4.45 * 0.18_f32.cos() * boom) + self.axis.perp() * 0.38 * boom;
        let y = ground(step) + lerp(1.65, 1.82 + 4.45 * 0.18_f32.sin(), boom);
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
            for boom in [0., 1.] {
                assert_eq!(
                    pass.first_view(d, boom),
                    [true; 4],
                    "{name} lateral {d}, boom {boom}"
                );
            }
        }
        for eye in [pass.point(Vec2::X), pass.point(LIP)] {
            let view = pass.second_view(eye);
            if view != [true; 4] {
                failures.push((name, eye, view));
            }
        }
    }
    assert!(failures.is_empty(), "{failures:?}");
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
