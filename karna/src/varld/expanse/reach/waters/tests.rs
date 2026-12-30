use super::*;
use crate::{varld::surface_floor, vec3};

#[test]
fn every_headwater_has_a_finite_descent_and_a_receiving_basin() {
    let graph = runs();
    let mut feeds = vec![0; graph.len()];
    let mut termini = [0; 5];
    let mut sources = [0; 6];
    for (id, r) in graph.iter().enumerate() {
        assert!(r.high > r.low && r.low >= 0. && r.high < 150., "{id} {r:?}");
        assert_eq!(r.next.is_some(), r.outlet == Outlet::Join);
        sources[r.head as usize] += 1;
        termini[r.outlet as usize] += 1;
        if let Some(j) = r.next {
            let below = &graph[j];
            assert_eq!(r.to, below.from);
            assert_eq!(r.low, below.high);
            assert_eq!(
                sample(r.to).unwrap().current,
                below.profile(0., Vec2::ZERO).current
            );
            feeds[j] += 1;
        }
    }
    assert!(sources.into_iter().all(|n| n > 0) && termini.into_iter().all(|n| n > 0));
    // Strict descent precludes a cycle. Check reachable sinks independently.
    let mut seen = vec![false; graph.len()];
    for (id, &count) in feeds.iter().enumerate() {
        assert_eq!(count > 0, graph[id].head == Head::Tributary);
        if count > 0 {
            continue;
        }
        let mut i = id;
        loop {
            if seen[i] {
                break;
            }
            seen[i] = true;
            let r = graph[i];
            if let Some(next) = r.next {
                i = next;
                continue;
            }
            let outlet = sample(r.to).unwrap();
            assert_eq!(outlet.level, r.low);
            match r.outlet {
                Outlet::Sea => {
                    let out = (r.to - r.from).normalize();
                    for k in 0..=35 {
                        let p = r.to + out * (2. * k as f32);
                        assert!(surface_floor(p.x, p.y) < 0., "bar at {i}, {p:?}");
                    }
                }
                Outlet::Fen => assert!(outlet.marsh),
                Outlet::Lake => assert!(r.low - surface_floor(r.to.x, r.to.y) > 1.5),
                Outlet::Crust => assert!(outlet.lava),
                Outlet::Join => unreachable!(),
            }
            break;
        }
    }
    assert!(seen.into_iter().all(|s| s));
}

#[test]
fn surveyed_stops_have_distinct_ice_springs_peat_and_fissures() {
    use crate::{kemi::Mark, varld::thermal};
    for (i, &(name, anchor)) in SIGHTS.iter().enumerate() {
        let r = runs()[i];
        assert!(anchor.distance(r.from) < 1800., "{name}");
        let at = r.from;
        let s = sample(at).unwrap();
        let p = vec3(at.x, s.level - 0.1, at.y);
        assert!(surface_floor(at.x, at.y) < s.level);
        if r.head == Head::Ice {
            let up = at - (r.at(0.001) - at).normalize() * 38.;
            assert!(sample(up).unwrap().glacier, "{name}");
            assert!(surface_floor(up.x, up.y) > s.level, "{name}");
        }
        assert_eq!(thermal(p), if s.hot { Some(Mark::Vatten) } else { None });
        assert_eq!(thermal(p.with_y(330.)), None);
        if r.outlet == Outlet::Fen {
            assert!(sample(r.to).unwrap().marsh);
        }
    }
    for r in runs().iter().filter(|r| r.head == Head::Fissure) {
        let at = r.at(0.42);
        let s = sample(at).unwrap();
        assert_eq!(thermal(vec3(at.x, s.level, at.y)), Some(Mark::Lava));
    }
}

fn probe(dense: bool) {
    let mut total = 0;
    let mut metres = 0_f64;
    let mut falls = 0;
    for (i, r) in runs().iter().enumerate() {
        let mut last = r.from;
        let mut previous = r.high;
        let n = if dense {
            (r.length() / if i < 25 { 0.5 } else { 2. }).ceil() as usize
        } else {
            8
        };
        for k in 0..=n {
            let q = r.at(k as f32 / n as f32);
            let s = sample(q).unwrap_or_else(|| panic!("missing channel {i} at {q:?}"));
            assert!(s.level <= previous + 0.001, "uphill {i} at {q:?}");
            assert!(surface_floor(q.x, q.y) < s.level, "dry {i} at {q:?}");
            assert_eq!(s.lava, r.head == Head::Fissure);
            assert!(s.current.is_finite() && s.current.length() <= 2.);
            if dense {
                let direction = match r.next {
                    Some(j) if k == n => runs()[j].at(0.001) - q,
                    _ => q - last,
                };
                assert!(s.current.dot(direction) >= -0.01, "upstream {i} at {q:?}");
            }
            metres += last.distance(q) as f64;
            last = q;
            previous = s.level;
            total += 1;
        }
        if r.has_fall() {
            assert!(sample(r.at(0.54)).unwrap().cascade > 0.);
            falls += 1;
        }
    }
    eprintln!(
        "{} reaches, {falls} drops, {:.1} km, {total} bed contacts",
        runs().len(),
        metres / 1000.
    );
}

#[test]
fn channels_hold_water_across_tile_boundaries() {
    probe(false);
}

#[test]
#[ignore = "Full continental transit, including the vertex of every confluence"]
fn continental_waterlines() {
    probe(true);
}

// Inspect the actual 2 m collision grid off the centreline. A continuous
// water level alone can hide a wall on the seam between two profiles.
#[test]
fn ice_shoulders_confluences_and_tidal_fans_have_no_steps() {
    let mut scans = [0; 3];
    for (i, r) in runs().iter().enumerate() {
        let axis = (r.to - r.from).normalize();
        let mut section = |group: usize, base: Vec2, across: Vec2, half: i32| {
            let at = |j: i32| base + across * (2. * j as f32);
            let floor = |p: Vec2| surface_floor(p.x, p.y);
            let mut last = floor(at(-half - 1));
            for j in -half..=half {
                let p = at(j);
                let h = floor(p);
                assert!(
                    (h - last).abs() <= 2.4,
                    "step on {i} at {p:?}, {last} to {h}"
                );
                last = h;
                scans[group] += 1;
            }
        };
        if r.head == Head::Ice {
            let tangent = (r.at(0.001) - r.from).normalize();
            for back in [10., 30., 55., 70., 85.] {
                section(0, r.from - tangent * back, tangent.perp(), 14);
            }
            section(0, r.from - tangent * 45., tangent, 28);
        }
        if r.outlet == Outlet::Join {
            for along in [-8., 0., 8.] {
                section(1, r.to + axis * along, axis.perp(), 15);
            }
        }
        if r.outlet == Outlet::Sea {
            section(2, r.to, axis.perp(), 34);
            section(2, r.to, axis, 54);
        }
    }
    assert!(scans.into_iter().all(|n| n > 0));
    eprintln!("Off-axis steps checked on ice, joins and fans {scans:?}");
}

#[test]
fn a_traveller_can_exit_each_channel_before_the_drop() {
    for (i, r) in runs().iter().enumerate() {
        let at = r.at(0.36);
        let side = (r.to - r.from).normalize().perp();
        let exit = |sign: f32| {
            let mut previous = surface_floor(at.x, at.y);
            for k in 1..36 {
                let p = at + side * (sign * 2. * k as f32);
                let h = surface_floor(p.x, p.y);
                if (h - previous).abs() > 2.4 {
                    return false;
                }
                if sample(p).is_some_and(|s| h > s.level + 0.20) {
                    return true;
                }
                previous = h;
            }
            false
        };
        assert!(exit(-1.) || exit(1.), "no graded bank on {i} near {at:?}");
    }
}
