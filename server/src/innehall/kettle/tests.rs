//! The timetable by itself, across weather and interruptions. Bodies, clients,
//! handoffs and restarts are covered in `nod/kettle_days.rs` and
//! `tests/kettle_day.rs`.
use super::*;
use karna::kropp::WALK;

fn work(act: Syssla) -> bool {
    !matches!(act, Syssla::Walk | Syssla::Sleep | Syssla::Eat)
}
fn town() -> Varld {
    Varld::ny()
}

#[test]
fn twelve_people_with_their_own_bed_and_only_one_lookalike_pair() {
    let mut beds = std::collections::HashSet::new();
    let mut names = std::collections::HashSet::new();
    let mut seeds = std::collections::HashMap::<u32, Vec<usize>>::new();
    for (i, p) in PEOPLE.iter().enumerate() {
        assert!(beds.insert((p.home, p.bed)), "{} shares a bed", p.name);
        assert!(names.insert(p.name));
        assert!(HOMES.contains(&p.home) && !p.job.is_empty());
        seeds.entry(p.seed).or_default().push(i);
        assert_eq!(slot(id(i)), Some(i));
        assert_eq!(p.sort, if i < 2 { Sort::Vakt } else { Sort::Folk });
    }
    let alike: Vec<_> = seeds.values().filter(|v| v.len() > 1).collect();
    assert_eq!(alike, [&vec![0, 1]]);
    assert_eq!(slot(id(RESIDENTS)), None);
    // Ids already in saves and journals keep their meaning.
    for bit in 49..=54 {
        assert_eq!(slot(1 << 63 | 1 << bit), None);
    }
    for x in -9i16..9 {
        for z in -9i16..9 {
            for b in crate::innehall::befolkning(crate::ipc::Cell { rum: 0, under: false, x, z }) {
                assert_eq!(slot(b.id), None);
            }
        }
    }
}

#[test]
fn commutes_are_forty_to_eighty_metres_and_cross_a_cell_border() {
    let world = town();
    let roads = roads(&world);
    let mut crossings = 0;
    for (i, legs) in roads.legs.iter().enumerate() {
        let who = &PEOPLE[i];
        let mut commutes = 0;
        for l in legs {
            let home = |p| matches!(p, Place::Bed(n, _) | Place::Stove(n) if n == who.home);
            // The cook works both at home and at the larder.
            if !(home(l.from) && !home(l.stop.place) && work(l.stop.act)) {
                continue;
            }
            commutes += 1;
            let m = l.route.length();
            println!("{} to {:?}: {m:.1} m", who.name, l.stop.place);
            assert!((40. ..=80.).contains(&m), "{} walks {m} m", who.name);
            let cells: std::collections::HashSet<_> = (0..=(m * 4.) as i32)
                .map(|s| l.route.at(s as f32 / 4.))
                .map(|p| crate::ipc::Cell::vid(0, vec3(p.x, 10., p.y)))
                .collect();
            crossings += usize::from(cells.len() > 1);
        }
        assert_eq!(commutes, 1, "{}", who.name);
    }
    assert!(crossings >= 1);
    println!("{crossings} commutes cross a cell border");
}

/// Thirty-one consecutive days, so the rain meets every walk.
#[test]
fn every_walk_ends_in_time_in_any_weather_even_after_the_longest_chat() {
    let world = town();
    let first = 1_798_675_200.;
    let mut slowest = (0., String::new());
    for (slot, who) in PEOPLE.iter().enumerate() {
        let legs = &roads(&world).legs[slot];
        for n in 0..legs.len() {
            let next = legs[(n + 1) % legs.len()].stop.leave;
            let room = (next - legs[n].stop.leave).rem_euclid(DAY);
            for d in 0..31 {
                let day0 = first + f64::from(d) * DAY - clock(first);
                let start = day0 + legs[n].stop.leave;
                let mut k = Kettle::default();
                let mut t = start + 1.;
                while k.now(slot, t, &world).act == Syssla::Walk {
                    t += 1.;
                    assert!(t - start < room, "{} never arrives at {:?}", who.name, legs[n].stop.place);
                }
                assert!(k.now(slot, t, &world).place == legs[n].stop.place);
                let took = t - start;
                assert!(took + CHAT_CAP + 20. < room, "{} has no time left", who.name);
                if took > slowest.0 {
                    slowest = (took, format!("{} to {:?}", who.name, legs[n].stop.place));
                }
            }
        }
    }
    println!("Slowest walk: {:.0} s, {}", slowest.0, slowest.1);
}

#[test]
fn the_post_is_never_empty_even_when_the_relief_is_stopped_as_long_as_allowed() {
    let world = town();
    let first = 1_798_675_200.;
    for d in 0..31 {
        let day0 = first + f64::from(d) * DAY - clock(first);
        let mut k = Kettle::default();
        for slot in 0..2 {
            for l in &roads(&world).legs[slot] {
                if l.stop.act == Syssla::Guard {
                    let from = day0 + l.stop.leave + 9.;
                    k.learn(Hold { slot: slot as u8, from, to: from + CHAT_CAP });
                }
            }
        }
        let (mut least, mut both) = (2, 0);
        for s in 0..DAY as i32 {
            let on = (0..2).filter(|&g| k.now(g, day0 + f64::from(s), &world).act == Syssla::Guard).count();
            least = least.min(on);
            both += usize::from(on == 2);
        }
        assert!(least >= 1, "post empty on day {d}");
        assert!(both >= 10, "no handover on day {d}");
    }
}

#[test]
fn a_replayed_walk_does_not_depend_on_when_anyone_looks() {
    let world = town();
    let start = 1_798_675_200.;
    let (mut often, mut hold) = (Kettle::default(), Kettle::default());
    let h = Hold { slot: 7, from: 0., to: 0. };
    let day0 = start - clock(start) + DAY;
    let h = Hold { from: day0 + at(5, 54) + 12., to: day0 + at(5, 54) + 20., ..h };
    hold.learn(h);
    for tick in 0..(DAY / 0.5) as i32 {
        let t = start + f64::from(tick) * 0.5;
        for slot in 0..RESIDENTS {
            let a = often.now(slot, t, &world);
            if tick % 97 == 0 {
                let b = Kettle::default().now(slot, t, &world);
                assert_eq!((a.act, a.k.pos), (b.act, b.k.pos));
            }
        }
        // News of a stop can reach a worker after it has replayed the moment.
        let early = hold.now(7, t, &world);
        if tick % 53 == 0 {
            let mut late = Kettle::default();
            late.now(7, t, &world);
            late.learn(h);
            late.learn(h);
            assert_eq!(late.now(7, t, &world).k.pos, early.k.pos);
        }
    }
}

#[test]
fn a_chat_stops_the_walk_and_has_a_limit() {
    let world = town();
    let t0 = 1_798_675_200.;
    let start = t0 - clock(t0) + DAY + at(5, 54);
    let mut k = Kettle::default();
    let mut t = start + 10.;
    let before = k.now(7, t, &world);
    assert_eq!(before.act, Syssla::Walk);
    k.chat(7, t, &before);
    assert!(k.news.len() == 1 && k.now(7, t + 1., &world).held);
    t += 6.;
    let still = k.now(7, t, &world);
    assert!(still.k.pos.distance(before.k.pos) < 0.4);
    // Keep asking. The walk still goes on in the end.
    let mut stood = 0;
    for _ in 0..90 {
        let now = k.now(7, t, &world);
        stood += usize::from(now.held);
        k.chat(7, t, &now);
        t += 1.;
    }
    assert!((10..=16).contains(&stood), "stood {stood} s");
    let total: f64 = k.holds.iter().map(|h| h.to - h.from).sum();
    assert!(total <= CHAT_CAP + 1e-6);
    // Someone at work has nothing to interrupt.
    k.news.clear();
    let at_work = k.now(7, start + 300., &world);
    assert_eq!(at_work.act, Syssla::Weave);
    k.chat(7, start + 300., &at_work);
    assert!(k.news.is_empty());
}

#[test]
fn holds_merge_expire_and_reject_nonsense() {
    let mut v = vec![];
    let h = |slot, from, to| Hold { slot, from, to };
    for x in [h(3, 10., 18.), h(3, 15., 23.), h(3, 10., 18.), h(4, 12., 13.)] {
        note(&mut v, x);
    }
    assert_eq!(v, [h(3, 10., 23.), h(4, 12., 13.)]);
    for x in [h(12, 0., 9.), h(1, 5., 5.), h(1, f64::NAN, 3.), h(1, 0., f64::INFINITY)] {
        note(&mut v, x);
    }
    assert_eq!(v.len(), 2);
    let saved = serde_json::to_string(&v).unwrap();
    assert_eq!(serde_json::from_str::<Vec<Hold>>(&saved).unwrap(), v);
    forget(&mut v, 700.);
    assert!(v.is_empty());
}

#[test]
fn steady_walking_matches_a_player_holding_walk_on_the_same_road() {
    // Walk every commute twice under the same sky: once by the timetable,
    // once as a player with WALK and the stick held all the way forward.
    let world = town();
    let day0 = 1_798_675_200. - clock(1_798_675_200.);
    let (mut worst, mut step) = (0f32, 0f32);
    for slot in 0..RESIDENTS {
        for l in &roads(&world).legs[slot] {
            if l.route.length() < 40. {
                continue;
            }
            let start = day0 + l.stop.leave;
            let mut k = Kettle::default();
            let mut player = Kropp { pos: spot(l.from).0, ork: 100., ..Default::default() };
            let mark = |p: Vec3| l.route.progress(flat(p)).0;
            // Skip the first two and the last two metres.
            let (from, to) = (2., l.route.length() - 2.);
            let mut time = [[0f64; 2]; 2];
            for n in 1..60 * 90 {
                let t = start + f64::from(n) * f64::from(DT);
                let ind = l.route.steer(flat(player.pos), 1.);
                let before = player.pos;
                kropp::steg(&mut player, &MANNISKA, &ind, &air(&world, t - f64::from(DT)), false, DT);
                step = step.max(flat(player.pos).distance(flat(before)));
                for (i, p) in [k.now(slot, t, &world).k.pos, player.pos].into_iter().enumerate() {
                    for (j, m) in [from, to].into_iter().enumerate() {
                        if time[i][j] == 0. && mark(p) >= m {
                            time[i][j] = t;
                        }
                    }
                }
            }
            let speed = |i: usize| (to - from) / (time[i][1] - time[i][0]) as f32;
            let off = (speed(0) / speed(1) - 1.).abs();
            worst = worst.max(off);
            assert!(off < 0.02, "{} differs {:.2}%", PEOPLE[slot].name, off * 100.);
        }
    }
    // The reference really is a player's walk, no faster and no slower.
    let top = step / DT;
    assert!((top / WALK - 1.).abs() < 0.002, "reference walks at {top} m/s");
    println!("Largest difference from a walking player: {:.2}%", worst * 100.);
}

#[test]
fn every_line_a_resident_can_say_is_written() {
    let text = include_str!("../../../../spel/skript/text.gd");
    for slot in 0..RESIDENTS {
        for doing in ["walk", "eat", "work"] {
            assert!(text.contains(&format!("\"kettle_{slot}_{doing}\":")), "{slot} {doing}");
        }
    }
    assert!(text.contains("\"kettle_sleep\":") && text.contains("\"kettle_rest\":"));
}

#[test]
fn bunched_relays_never_show_a_lurch_and_the_backlog_drains() {
    use super::*;
    let step = |i: usize| Spoke {
        id: id(0), sort: Sort::Folk, rum: 0, pos: vec3(i as f32, 0., 0.), yaw: 0., hp: 1., flaggor: 0, fas: 0,
        stat: stat(0, Syssla::Walk), blick: 0., quiet: false,
    };
    let mut r = Relay::default();
    let (mut sent, mut shown) = (0, vec![0f32]);
    for tick in 1..=900usize {
        // One step per tick, except that every fiftieth burst is five ticks late.
        if tick % 50 >= 5 {
            while sent < tick {
                sent += 1;
                r.push(step(sent), 1);
            }
        }
        shown.push(r.next().map_or(*shown.last().unwrap(), |s| s.0.pos.x));
        assert!(r.steps.len() <= 5);
    }
    for w in shown.windows(4) {
        assert!((0. ..=4.).contains(&(w[3] - w[0])), "{w:?}");
    }
    assert!(*shown.last().unwrap() >= 895.);
}

#[test]
fn a_body_that_arrives_with_steps_waiting_is_shown_in_order() {
    use super::*;
    let mut sim = Sim::ny(1);
    sim.tid = 1_798_675_200.;
    let mut body = sim.resident_body(7);
    let start = body.k.pos;
    // Four relayed steps are still waiting when the body itself crosses over.
    for i in 1..=4 {
        let mut s = body.spoke();
        s.pos = start + Vec3::X * i as f32;
        sim.relayed(7, s, 2);
    }
    body.k.pos = start + Vec3::X * 5.;
    sim.lagg_till(body);
    let mut shown = 0.;
    for i in 0..60 {
        sim.show_relayed();
        let at = sim.ix[&id(7)];
        sim.v[at].k.pos = start + Vec3::X * (5 + i) as f32;
        sim.bygg_syn();
        sim.ease_arrivals();
        // Whole steps of one metre, less the rounding of a village coordinate.
        let seen = (sim.syn.iter().find(|s| s.s.id == id(7)).unwrap().s.pos.x - start.x).round();
        assert!((1. ..=2.).contains(&(seen - shown)), "step {i}: {shown} to {seen}");
        shown = seen;
    }
    assert_eq!(shown, 64., "the backlog never drained");
}

#[test]
fn a_clock_one_tick_ahead_still_shows_every_step() {
    use super::*;
    let one = kropp::WALK * DT;
    let step = |i: f32| Spoke {
        id: id(0), sort: Sort::Folk, rum: 0, pos: vec3(i * one, 0., 0.), yaw: 0., hp: 1., flaggor: 0, fas: 0,
        stat: stat(0, Syssla::Walk), blick: 0., quiet: false,
    };
    let mut r = Relay::default();
    for i in [1., 2., 4., 5.] {
        r.push(step(i), 1);
    }
    let shown: Vec<_> = r.steps.iter().map(|s| (s.0.pos.x / one).round() as i32).collect();
    assert_eq!(shown, [1, 2, 3, 4, 5]);
    // Someone seen again after a long gap is shown where they are.
    r.push(step(500.), 1);
    assert_eq!(r.steps.len(), 6);
}

#[test]
fn a_backlog_waits_until_the_stair_is_behind() {
    use super::*;
    let one = kropp::WALK * DT;
    let step = |i: usize| Spoke {
        id: id(0), sort: Sort::Folk, rum: 0, pos: vec3(i as f32 * one, if i < 20 { 0.12 } else { 0. }, 0.),
        yaw: 0., hp: 1., flaggor: 0, fas: 0, stat: stat(0, Syssla::Walk), blick: 0., quiet: false,
    };
    // Whatever the phase of the drain, the drop comes with a single step.
    for late in 2..12 {
        let mut r = Relay::default();
        for i in 0..late {
            r.push(step(i), 1);
        }
        let mut shown = r.next().unwrap().0.pos;
        for i in late..80 {
            r.push(step(i), 1);
            let next = r.next().unwrap().0.pos;
            assert!(shown.distance(next) <= 0.13, "{shown} to {next}");
            shown = next;
        }
        assert_eq!(r.steps.len(), 0, "the backlog never drained");
    }
}
