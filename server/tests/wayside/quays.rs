//! Opt-in load regression. Only ever seed the private, stopped Fixture.
//! Run with an open-file limit large enough for one socket per traveller.
use super::*;
use karna::samhalle::Samhalle;
use karna::varld::{freight_quay, outer_lifts, regional_lifts, tryckficka};
use std::collections::HashSet;

fn crowd(host: &Server<'_>, n: usize) -> Vec<Session> {
    let terrain = Rc::new(Varld::ny());
    let addr = format!("127.0.0.1:{}", host.port);
    let mut group: Vec<_> = (0..n)
        .map(|i| {
            let name = format!(
                "Traveller{}{}",
                (b'A' + (i / 26) as u8) as char,
                (b'A' + (i % 26) as u8) as char
            );
            Session::ny(&addr, &name, "wayside-test", terrain.clone()).unwrap()
        })
        .collect();
    until(&mut group, "crowd login", |c| {
        c.iter()
            .all(|s| s.har && s.fas == Fas::Inne && s.mer.namn == s.namn)
    });
    group
}

fn prepare(world: &Fixture, names: &[String], tops: &[Vec3]) {
    let mut db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
    let tx = db.transaction().unwrap();
    let cycle = Samhalle {
        gap: true,
        released: 8191,
        vackta: [true; 4],
        ..Default::default()
    };
    tx.execute(
        "INSERT OR REPLACE INTO kv(nyckel,data) VALUES ('samhalle',?1)",
        [serde_json::to_string(&cycle).unwrap()],
    )
    .unwrap();
    for (name, p) in names.iter().zip(tops) {
        let p = serde_json::to_string(p).unwrap();
        assert_eq!(tx.execute("UPDATE kar SET data=json_set(data,'$.pos',json(?1),'$.mer.valt',json('true')) WHERE namn=?2",[p.as_str(),name.as_str()]).unwrap(),1);
    }
    tx.commit().unwrap();
}

fn descend(group: &mut [Session], bottoms: &[Vec3], count: usize) -> Vec<(u64, Vec3)> {
    let n = group.len();
    let health: Vec<_> = group.iter().map(|s| s.jag.hp).collect();
    let mut times = vec![None; n];
    let start = Instant::now();
    let mut frame = 0;
    let mut first_tick = None;
    loop {
        // Same input burst for every traveller. No position edits or server
        // controls while the host is running, even if a client arrives late.
        for s in group.iter_mut() {
            s.steg(Indata {
                knappar: if frame < 5 { knapp::ANVAND } else { 0 },
                ..Default::default()
            });
        }
        frame += 1;
        thread::sleep(Duration::from_secs_f32(frame as f32 * DT).saturating_sub(start.elapsed()));
        for (i, s) in group.iter_mut().enumerate() {
            s.las();
            assert!(
                s.nekad.is_empty() && s.fas == Fas::Inne && s.omlogg == 0,
                "{} disconnected",
                s.namn
            );
            let p = s.jag.kropp.pos;
            let at_quay = p.distance(bottoms[i]) < 12. && freight_quay(p) && tryckficka(p);
            if times[i].is_none() && at_quay {
                times[i] = Some(start.elapsed().as_millis());
            }
            if times[i].is_some() {
                assert!(at_quay, "{} displaced to {p}", s.namn);
                assert!(
                    s.jag.hp >= health[i],
                    "{} HP dropped from {} to {}",
                    s.namn,
                    health[i],
                    s.jag.hp
                );
            }
        }
        if first_tick.is_none() {
            if times.iter().all(Option::is_some) {
                let mut ms: Vec<_> = times.iter().flatten().copied().collect();
                ms.sort_unstable();
                println!(
                    "N={n} shafts={count} first_ms={} p95_ms={} last_ms={}",
                    ms[0],
                    ms[(n * 95).div_ceil(100) - 1],
                    ms[n - 1]
                );
                first_tick = group.iter().map(|s| s.tick).max();
            } else {
                assert!(
                    start.elapsed() < Duration::from_secs(10),
                    "{} missing arrivals",
                    times.iter().filter(|t| t.is_none()).count()
                );
            }
        }
        if let Some(tick) = first_tick
            && group.iter().all(|s| s.tick >= tick + 60 * karna::HZ)
        {
            break;
        }
        assert!(
            start.elapsed() < Duration::from_secs(120),
            "one minute of simulation did not finish"
        );
    }
    let positions: HashSet<_> = group
        .iter()
        .map(|s| {
            let p = s.jag.kropp.pos;
            (p.x.to_bits(), p.z.to_bits())
        })
        .collect();
    let low = group.iter().map(|s| s.jag.hp).fold(f32::INFINITY, f32::min);
    println!(
        "N={n} shafts={count} idle_seconds=60 min_hp={low} standing_positions={}",
        positions.len()
    );
    assert_eq!(positions.len(), n);
    group.iter().map(|s| (s.id, s.jag.kropp.pos)).collect()
}

#[test]
#[ignore = "real one-minute idle load per layout with independent client sockets"]
fn freight_crowd_survives_unloading_and_restart() {
    let size: usize = std::env::var("AUDIT_N")
        .unwrap_or_else(|_| "500".into())
        .parse()
        .unwrap();
    assert!((10..=500).contains(&size));
    let lifts: Vec<_> = regional_lifts().iter().chain(outer_lifts()).collect();
    let mut world = Fixture::new();
    let names: Vec<_> = {
        let host = world.start(None);
        crowd(&host, size).into_iter().map(|s| s.namn).collect()
    };
    for sites in [
        &[0usize][..],
        &[0, 2, 3, 5][..],
        &[0, 1, 2, 3, 4, 5, 6, 7, 8, 9][..],
    ] {
        let n = sites.len();
        let lift = |i: usize| lifts[sites[i % n]];
        let tops: Vec<_> = (0..size).map(|i| lift(i).top).collect();
        let bottoms: Vec<_> = (0..size).map(|i| lift(i).bottom).collect();
        prepare(&world, &names, &tops);
        let positions = {
            let host = world.start(None);
            let mut group = crowd(&host, size);
            until(&mut group, "released cycle at the upper levers", |c| {
                c.iter()
                    .zip(&tops)
                    .all(|(s, &p)| s.mer.valt && s.vmer.gap && s.jag.kropp.pos.distance(p) < 0.2)
            });
            for _ in 0..24 {
                tick(&mut group, Indata::default());
            }
            descend(&mut group, &bottoms, n)
        };
        {
            let host = world.start(None);
            let group = crowd(&host, size);
            for (s, (id, p)) in group.iter().zip(positions) {
                assert_eq!(s.id, id);
                assert!(
                    s.jag.kropp.pos.distance(p) < 0.2,
                    "{} moved from {p} to {} on restart",
                    s.namn,
                    s.jag.kropp.pos
                );
            }
            println!("N={size} shafts={n} restored={size}");
        }
        world.audit();
    }
}

/// A closed upper hatch explains its catch. Somebody else draws it from the
/// gallery. Rejoining after a clean restart preserves both the latch and shelter.
#[test]
fn shell_drain_releases_for_a_companion_and_remembers_the_lower_refuge() {
    let c = &karna::varld::passages::cuts()[0];
    let mut world = Fixture::new();
    let names = ["Rigger", "Shellpicker"];
    {
        let host = world.start(None);
        for name in names {
            host.login(name);
        }
    }
    {
        let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
        let mut cycle = Samhalle::default();
        for n in 0..4 {
            cycle.vack(n);
        }
        db.execute(
            "INSERT OR REPLACE INTO kv(nyckel,data) VALUES ('samhalle',?1)",
            [serde_json::to_string(&cycle).unwrap()],
        )
        .unwrap();
        for (name, p) in names.into_iter().zip([c.bottom(), c.top()]) {
            let at = serde_json::to_string(&p).unwrap();
            assert_eq!(db.execute("UPDATE kar SET data=json_set(data,'$.pos',json(?1),'$.mer.valt',json('true')) WHERE namn=?2",[at.as_str(),name]).unwrap(),1);
        }
    }
    let use_key = |clients: &mut [Session]| {
        for _ in 0..6 {
            tick(
                clients,
                Indata {
                    knappar: knapp::ANVAND,
                    ..Default::default()
                },
            );
        }
        for _ in 0..6 {
            tick(clients, Indata::default());
        }
    };
    {
        let host = world.start(None);
        let mut players = [host.login(names[1]), host.login(names[0])];
        until(&mut players, "four pillars", |party| {
            party.iter().all(|s| s.vmer.gap && s.mer.valt)
        });
        use_key(&mut players);
        assert!(players[0].jag.kropp.pos.distance(c.top()) < 0.2 && players[0].vmer.released == 0);
        players.swap(0, 1);
        use_key(&mut players);
        until(&mut players, "one shared catch", |party| {
            party.iter().all(|s| s.vmer.released == 1 << 10)
        });
        assert!(players[0].jag.kropp.pos.distance(c.top()) < 0.2);
    }
    {
        let host = world.start(None);
        let mut s = host.login(names[1]);
        wait(&mut s, "remembered lever", |s| s.vmer.released == 1 << 10);
        use_key(from_mut(&mut s));
        wait(&mut s, "companion below", |s| {
            s.jag.kropp.pos.distance(c.bottom()) < 0.2
        });
        walk(from_mut(&mut s), c.lower[c.lower.len() - 2]);
    }
    {
        let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
        let raw: String = db
            .query_row("SELECT data FROM kar WHERE namn=?1", [names[1]], |r| {
                r.get(0)
            })
            .unwrap();
        let data: serde_json::Value = serde_json::from_str(&raw).unwrap();
        assert_eq!(
            serde_json::from_value::<Vec3>(data["refuge"].clone()).unwrap(),
            c.bottom()
        );
        assert_ne!(data["pos"], data["refuge"]);
    }
    world.audit();
}
