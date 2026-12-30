use super::super::traverse::traverse;
use super::*;
use crate::varld::{Varld, surface_floor};

fn ground(p: Vec2) -> f32 {
    surface_floor(p.x, p.y)
}

// The height difference is linear inside each collision triangle. Test the
// three families of edges, including the x+z diagonal of every two-metre cell.
// Use f64 to calculate crossings near the edge of the chart.
fn visible(eye: Vec2, y: f32, target: Vec2) -> bool {
    let end = ground(target) + 0.25;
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
                .all(|d| visible(eye, y, p + self.side * d) == yes)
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
            .map(|p| visible(eye, ground(eye) + 1.65, self.point(p)))
    }
}

#[test]
fn silhouette_hides_the_foot_and_flanks_across_the_approach() {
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
            assert_eq!(pass.second_view(eye), [true; 4], "{name} from {eye}");
        }
    }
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
