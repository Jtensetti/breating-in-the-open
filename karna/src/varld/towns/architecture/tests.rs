use super::super::{all, obstacle};
use super::*;
use crate::{
    DT,
    data::Sort,
    instans::Rum,
    kropp::{Fysik, Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
    varld::Varld,
};
use std::collections::BTreeSet;

#[test]
fn the_survey_matches_the_cut_list() {
    let mut seen = BTreeSet::new();
    let (mut sites, mut windows, mut doors, mut stairs) = (0, 0, 0, 0);
    for b in all().iter().flat_map(|t| &t.buildings) {
        seen.insert(b.kind);
        sites += 1;
        let mut list = Vec::new();
        parts(b, |p| list.push(p));
        let mut replay = list.iter();
        parts(b, |p| assert_eq!(replay.next(), Some(&p)));
        assert_eq!(replay.next(), None);
        for &piece in &list {
            assert!(
                piece.centre.is_finite()
                    && piece.half.is_finite()
                    && piece.half.min_element() > 0.
                    && piece.yaw.is_finite(),
                "{b:?}, {piece:?}"
            );
            if piece.solid {
                continue;
            }
            let at = b.world(piece.centre);
            for &part in &list {
                if let Some(h) = obstacle(b, part) {
                    assert!(
                        at.y <= h.y0 || at.y >= h.y1 || h.avst(at.x, at.z).0 >= 0.,
                        "{b:?} has {part:?} blocking {piece:?}"
                    );
                }
            }
            match piece.tag {
                Tag::Window => windows += 1,
                Tag::Door => doors += 1,
                _ => panic!("Missing solid {piece:?}"),
            }
        }
        let has = |tag| list.iter().any(|p| p.tag == tag);
        if !matches!(b.kind, Use::Ruin | Use::Monument) {
            assert!(has(Tag::Door) && has(Tag::Roof));
            assert!(has(Tag::Window) || b.kind == Use::Tent);
        }
        match b.kind {
            Use::Forge => assert!(has(Tag::Forge) && has(Tag::Anvil) && has(Tag::Trough)),
            Use::Shop => assert!(has(Tag::Shelf) && has(Tag::Counter)),
            Use::Stable => assert!(has(Tag::Stall) && has(Tag::Trough)),
            Use::House | Use::Inn | Use::Tent => assert!(has(Tag::Bed)),
            _ => {}
        }
        stairs += b.floors as usize - 1;
        assert_eq!(
            list.iter()
                .filter(|p| p.tag == Tag::Step && p.centre.z < b.hz)
                .count(),
            (b.floors as usize - 1) * TREADS
        );
    }
    assert_eq!(seen.len(), 14);
    eprintln!("{sites} sites • {windows} open windows • {doors} doorways • {stairs} flights");
}

fn walk(env: &Omgivning, b: &Building, profile: &Fysik) {
    // Begin on the approach, with no free step up to a raised foundation.
    let mut start = b.world(vec3(0., -b.rise, b.hz + 2.86));
    start.y = env.mark(start);
    let mut body = Kropp {
        pos: start,
        ork: profile.maxork,
        ..Default::default()
    };
    let mut route = vec![start, b.pos];
    if through_stable(b) {
        let back = b.world(vec3(0., 0., -b.hz - 3.1));
        route.push(back.with_y(env.mark(back)));
    }
    if b.kind == Use::Dungeon {
        route.push(b.world(vec3(0., 0., -b.hz * 0.56)));
    }
    for floor in 1..b.floors {
        let (base, top) = stair(b);
        let y = Vec3::Y * ((floor - 1) as f32 * STOREY);
        for p in [base.with_x(0.), base, top, top.with_x(0.), Vec3::Y * STOREY] {
            route.push(b.world(p + y));
        }
        if b.kind == Use::Palace && floor == 1 {
            route.push(b.world(vec3(0., STOREY, b.hz + 0.91)));
            route.push(b.world(Vec3::Y * STOREY));
        }
    }
    for &dest in route.iter().skip(1).chain(route.iter().rev().skip(1)) {
        let distance = dest.distance(body.pos);
        let ticks = ((3. + distance * 2. / profile.ga) / DT).ceil() as usize;
        for _ in 0..ticks {
            let d = dest - body.pos;
            if d.with_y(0.).length() < 0.17 {
                break;
            }
            let input = Indata {
                dir: vec2(d.x, d.z).normalize(),
                ..Indata::default()
            };
            steg(&mut body, profile, &input, env, false, DT);
            assert_ne!(
                body.lage,
                Lage::Klattra,
                "Climbed at {:?} in {b:?}",
                b.local(body.pos)
            );
        }
        let pos = b.local(body.pos);
        let target = b.local(dest);
        assert!(
            pos.distance(target) < 0.32,
            "Blocked at {pos:?} towards {target:?} in {b:?} mounted {}",
            profile.rider
        );
    }
}

fn round_trip(full: bool) {
    let world = Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let ram = Sort::Jattebock.def();
    let mount = Fysik {
        r: ram.r,
        h: ram.h,
        ga: ram.rid.unwrap().ga,
        klattrar: false,
        rider: true,
        ..MANNISKA
    };
    let mut seen = BTreeSet::new();
    let (mut walks, mut rides) = (0, 0);
    for b in all().iter().flat_map(|t| &t.buildings) {
        if b.kind == Use::Monument {
            continue;
        }
        if !seen.insert((b.kind, b.floors)) && !full {
            continue;
        }
        walk(&env, b, &MANNISKA);
        walks += 1;
        if b.kind == Use::Stable {
            walk(&env, b, &mount);
            rides += 1;
        }
    }
    assert!(walks >= 13 && rides > 0);
    eprintln!("{walks} walks to the highest floor and back, {rides} Bellowram visits");
}

#[test]
fn enter_each_trade_and_walk_the_upper_floors_both_ways() {
    round_trip(false);
}

#[test]
#[ignore = "Walk every threshold and every flight with the full movement controller"]
fn walk_every_surveyed_threshold() {
    round_trip(true);
}

#[test]
fn the_rear_yards_are_dry_and_level_with_no_drop_or_neighbour_in_the_way() {
    let world = Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut through = 0;
    for t in all() {
        for b in t.buildings.iter().filter(|b| through_stable(b)) {
            through += 1;
            for step in 0..=10 {
                for across in -5..=5 {
                    let p = b.world(vec3(across as f32 * 0.51, 0., -b.hz - step as f32 * 0.50));
                    let h = env.mark(p);
                    assert!(
                        (p.y - h).abs() <= 0.4 && env.vatten(p) < h,
                        "{} rear gate {p:?}",
                        t.name
                    );
                    for other in &t.buildings {
                        if other.seed == b.seed {
                            continue;
                        }
                        let q = other.local(p);
                        assert!(
                            q.x.abs() >= other.hx + 0.60
                                || q.z <= -other.hz - 0.60
                                || q.z >= other.hz + 2.9,
                            "{} rear gate runs into {other:?}",
                            t.name
                        );
                    }
                }
            }
        }
    }
    assert_eq!(through, 9);
}

fn fixture(tag: Tag) -> bool {
    use Tag::*;
    matches!(
        tag,
        Table
            | Bed
            | Shelf
            | Counter
            | Forge
            | Anvil
            | Stall
            | Trough
            | Crate
            | Bench
            | Seat
            | Hearth
    )
}

fn extent(part: &Part) -> Vec3 {
    let (sin, cos) = part.yaw.sin_cos();
    let h = part.half;
    vec3(
        h.x * cos.abs() + h.z * sin.abs(),
        h.y,
        h.x * sin.abs() + h.z * cos.abs(),
    )
}

#[test]
fn fixtures_have_their_own_space() {
    for b in super::super::atlas().flat_map(|t| &t.buildings) {
        let mut list = Vec::new();
        parts(b, |p| {
            if p.solid {
                list.push(p)
            }
        });
        for a in list.iter().filter(|p| fixture(p.tag)) {
            for c in &list {
                if std::ptr::eq(a, c) {
                    continue;
                }
                let overlap = (extent(a) + extent(c)) - (a.centre - c.centre).abs();
                assert!(
                    overlap.min_element() < 0.01,
                    "{b:?} overlaps {a:?} with {c:?}"
                );
            }
        }
    }
}

/// Expand the measured solids by the human radius and flood each floor
/// from the centre reached by the round-trip test. No stepping on beds
/// or crawling across a table to reach the next piece of furniture.
#[test]
#[ignore = "Check every furnished storey on a one-sixth metre grid"]
fn approach_every_fixture() {
    let mut total = 0;
    let grid = |a: f32| (a * 6.).round() as i32;
    let metres = |i: i32| (i as f32) / 6.;
    for b in all().iter().flat_map(|t| &t.buildings) {
        let (n, m) = (grid(b.hx), grid(b.hz));
        let index = |x: i32, z: i32| ((x + n) + (z + m) * (2 * n + 1)) as usize;
        let mut parts_list = vec![];
        parts(b, |p| {
            if p.solid {
                parts_list.push(p)
            }
        });
        for j in 0..b.floors {
            let y = j as f32 * STOREY;
            let mut fixtures = vec![];
            let mut clear = vec![false; ((2 * n + 1) * (2 * m + 1)) as usize];
            let mut blocked = clear.clone();
            for p in &parts_list {
                let c = p.centre;
                let half = extent(p);
                if c.y + half.y < y - 0.01 || c.y - half.y > y + MANNISKA.h {
                    continue;
                }
                let slab = c.y < y && (c.y + half.y - y).abs() < 0.01;
                let margin = if slab { 0. } else { MANNISKA.r + 0.02 };
                for x in grid(c.x - half.x - margin).max(-n)..=grid(c.x + half.x + margin).min(n) {
                    for z in
                        grid(c.z - half.z - margin).max(-m)..=grid(c.z + half.z + margin).min(m)
                    {
                        let edge = distance(metres(x), metres(z), c, half);
                        if slab && edge == 0. {
                            clear[index(x, z)] = true;
                        }
                        if edge < margin {
                            blocked[index(x, z)] = true;
                        }
                    }
                }
                if fixture(p.tag) {
                    fixtures.push(p);
                }
            }
            if fixtures.is_empty() {
                continue;
            }
            let mut reached = vec![false; clear.len()];
            let mut queue = vec![(0, 0)];
            while let Some((x, z)) = queue.pop() {
                if !(-n..=n).contains(&x) || !(-m..=m).contains(&z) {
                    continue;
                }
                let i = index(x, z);
                if !clear[i] || blocked[i] || reached[i] {
                    continue;
                }
                reached[i] = true;
                queue.extend([(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)]);
            }
            for p in fixtures {
                let c = p.centre;
                let half = extent(p);
                let found = (grid(c.x - half.x - 0.60).max(-n)..=grid(c.x + half.x + 0.60).min(n))
                    .any(|x| {
                        (grid(c.z - half.z - 0.60).max(-m)..=grid(c.z + half.z + 0.60).min(m)).any(
                            |z| {
                                reached[index(x, z)]
                                    && distance(metres(x), metres(z), c, half) <= 0.60
                            },
                        )
                    });
                assert!(found, "{b:?} storey {j}: no way to {p:?}");
                total += 1;
            }
        }
    }
    eprintln!("{total} reachable fixtures");
}

fn distance(x: f32, z: f32, c: Vec3, half: Vec3) -> f32 {
    ((x - c.x).abs() - half.x)
        .max(0.)
        .hypot(((z - c.z).abs() - half.z).max(0.))
}

#[test]
fn tower_decks_allow_an_uninterrupted_glider_approach() {
    for b in all()
        .iter()
        .flat_map(|t| &t.buildings)
        .filter(|b| b.front() == Front::Glass)
    {
        roofs(b, |roof| {
            let deck = b.world(roof.centre + Vec3::Y * roof.rise);
            // Reserve a landing with room for a second body next to it.
            glass_crown(b, |part| {
                let wall = obstacle(b, part).unwrap();
                assert!(
                    wall.avst(deck.x, deck.z).0 >= 2. * MANNISKA.r,
                    "{b:?} {part:?}"
                );
            });
            for step in 0..=24 {
                let p = deck + Vec3::Y * (step as f32 * 0.5);
                assert_eq!(super::super::restore(p), p, "{b:?}");
            }
        });
    }
}

#[test]
fn the_silhouette_has_a_matching_solid_at_every_crown_and_pane() {
    let mut families = BTreeSet::new();
    let mut profiles = BTreeSet::new();
    let (mut panes, mut shared, mut contemporary, mut lanterns) = (0, 0, 0, 0);
    for b in all()
        .iter()
        .flat_map(|t| &t.buildings)
        .filter(|b| b.front() != Front::Local)
    {
        families.insert(b.front());
        let y = STOREY * b.floors as f32;
        let mut walls = vec![];
        parts(b, |piece| walls.push(piece));
        let reaches = |local: Vec3| {
            let p = b.world(local);
            walls
                .iter()
                .filter_map(|&part| obstacle(b, part))
                .any(|h| h.y0 < p.y && p.y < h.y1 && h.avst(p.x, p.z).0 < 0.)
        };
        // Loading a location on a floor or landing may never move it to
        // another storey. This uses the same repair path as a saved game.
        for floor in 0..b.floors {
            let at = Vec3::Y * (STOREY * floor as f32);
            assert_eq!(super::super::restore(b.world(at)), b.world(at), "{b:?}");
            if b.floors > 1 {
                let (bot, top) = stair(b);
                for landing in [bot, top.with_y(0.)] {
                    let p = b.world(landing + at);
                    assert_eq!(super::super::restore(p), p, "{b:?}");
                }
            }
        }
        let mut skyline = vec![];
        roofs(b, |r| skyline.push(r));
        assert_eq!(skyline[0].centre.y, y);
        match b.front() {
            Front::Terrace | Front::Neon => {
                shared += 1;
                assert_eq!(skyline[0].half.x, b.hx);
                for p in &walls {
                    assert!(
                        p.centre.x.abs() + extent(p).x <= b.hx + 0.001,
                        "party wall {b:?} {p:?}"
                    );
                    if p.tag == Tag::Window {
                        assert!(p.yaw.sin().abs() < 0.01);
                    }
                    if p.tag == Tag::Step && p.centre.z > b.hz {
                        assert!(p.centre.z + p.half.z <= b.hz + apron_depth(b) + 0.021);
                    }
                }
                if b.front() == Front::Terrace {
                    profiles.insert((stepped_gable(b), italian(b)));
                    if stepped_gable(b) {
                        assert_eq!(
                            walls
                                .iter()
                                .filter(|p| p.tag == Tag::Wall
                                    && p.centre.y > y
                                    && p.centre.z > b.hz)
                                .count(),
                            7
                        );
                    }
                } else {
                    assert_eq!(skyline[0].kind, RoofKind::Flat);
                }
            }
            Front::Glass => {
                contemporary += 1;
                let mut bands = BTreeSet::new();
                for &p in walls.iter().filter(|p| p.tag == Tag::Window) {
                    assert!(p.solid && obstacle(b, p).is_some());
                    assert!(p.half.x > 0.8 && p.half.y > 1.2);
                    bands.insert((p.centre.y / STOREY).floor() as u8);
                    panes += 1;
                }
                assert_eq!(bands.len(), b.floors as usize);
                let mut pieces = vec![];
                glass_crown(b, |p| pieces.push(p));
                assert!(!pieces.is_empty() && pieces.iter().all(|p| walls.contains(p) && p.solid));
            }
            Front::Court => {
                assert_eq!(skyline.len(), 6);
                for x in [-3.07, 3.07] {
                    for floor in 0..b.floors {
                        assert!(reaches(vec3(x, STOREY * floor as f32 + 1., b.hz + 0.34)));
                    }
                    for window in walls.iter().filter(|p| p.tag == Tag::Window && p.yaw == 0.) {
                        assert!((window.centre.x - x).abs() >= window.half.x + 0.28);
                    }
                }
                for r in &skyline[1..] {
                    assert_eq!(r.kind, RoofKind::Spire);
                    assert!(reaches(r.centre + Vec3::Y * (r.rise - 0.03)));
                    assert!(reaches(
                        r.centre + vec3(r.half.x * 0.93, r.rise * 0.285, 0.)
                    ));
                    assert!(!reaches(
                        r.centre + vec3(r.half.x * 1.08, r.rise * 0.285, 0.)
                    ));
                    lanterns += 1;
                }
            }
            Front::Local => unreachable!(),
        }
    }
    assert_eq!(families.len(), 4);
    assert_eq!(profiles.len(), 3);
    assert_eq!(lanterns, 10);
    eprintln!(
        "{shared} attached houses and shops, {contemporary} glazed buildings, {panes} solid panes and {lanterns} domes"
    );
}

#[test]
fn every_new_room_has_measured_approaches_and_a_unique_address() {
    use crate::varld::towns::{destination, outer, parcel};
    let mut seeds: BTreeSet<_> = all()
        .iter()
        .flat_map(|t| t.buildings.iter().map(|b| b.seed))
        .collect();
    let mut total = [0usize; 4];
    let mut homes = [0usize; 5];
    let mut rooms = std::collections::BTreeMap::new();
    for town in outer() {
        for b in &town.buildings {
            assert!(seeds.insert(b.seed), "Duplicate plot {b:?}");
            assert!(parcel(b.pos).unwrap().houses().any(|h| h == b));
            check_stations(b);
            stations(b, |s| {
                assert_eq!(destination(b.seed, s.floor, s.slot), Some((b, s)));
                total[s.kind as usize] += 1;
                if s.kind == StationKind::Bed {
                    homes[(b.seed / 100_000_000 - 34) as usize] += 1;
                }
                if s.slot == 0 {
                    *rooms.entry(s.room).or_insert(0usize) += 1;
                }
            });
        }
    }
    assert!(destination(0, 0, 0).is_none());
    assert!(total[0] >= 230_000 && total[1] >= 230_000 && total[2] > 0 && total[3] > 0);
    assert!(homes.iter().all(|n| *n > 0) && homes[3] < total[0] / 2);
    eprintln!("Beds, work, visitors and pupils {total:?}. Beds by setting {homes:?}. Rooms {rooms:?}");
}

#[test]
fn walk_each_new_kind_of_home_and_trade() {
    use crate::varld::towns::outer;
    let world = Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut count = 0;
    for town in outer() {
        let mut seen = BTreeSet::new();
        for b in &town.buildings {
            if seen.insert((room_use(b, 0), b.floors)) {
                walk(&env, b, &MANNISKA);
                count += 1;
            }
        }
    }
    eprintln!("{count} sampled ground-to-top return walks");
}

#[test]
#[ignore = "Walk every outer threshold to the top floor and back with real collision"]
fn walk_all_outer_thresholds() {
    let groups = super::super::outer();
    // Bound the terrain cache on a full continental walk.
    let index = std::sync::atomic::AtomicUsize::new(0);
    std::thread::scope(|scope| {
        for _ in 0..4 {
            scope.spawn(|| {
                loop {
                    let i = index.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    let Some(town) = groups.get(i) else {
                        break;
                    };
                    for batch in town.buildings.chunks(256) {
                        let world = Varld::ny();
                        let env = Omgivning {
                            varld: &world,
                            rum: &Rum::Varld,
                            tid: 0.,
                            extra: &[],
                            falt: &|_, _| None,
                            borta: &|_| false,
                        };
                        for b in batch {
                            walk(&env, b, &MANNISKA);
                        }
                    }
                    eprintln!("{} • {} return walks", town.name, town.buildings.len());
                }
            });
        }
    });
}
