use super::*;
use crate::sim::Sp;
use karna::kropp::{Lage, knapp};
use std::{collections::HashSet, time::Instant};

#[test]
fn island_rounds_have_safe_footing_and_one_cell_owner() {
    let start = Instant::now();
    let mut ids = HashSet::new();
    let mut cells = HashSet::new();
    let traders = OAR.len();
    let mut animals = 0;
    for i in 0..OAR.len() {
        let merchant = routes(i)
            .first()
            .unwrap_or_else(|| panic!("no worker on island {i}"));
        assert_eq!(merchant.sort, Sort::Folk);
        let stall = landmarks(i)
            .iter()
            .find(|o| o.sort == Objekt::Trade && (o.id >> 8 & 255) == i as u32)
            .unwrap_or_else(|| panic!("missing trade prop {i}"));
        assert!(
            merchant.start.distance(stall.pos) <= 4.3,
            "worker too far from stall {i}"
        );
        // Spindle Reach has bare stone, a vent, a stall and no safe pasture.
        if i != 14 {
            assert!(
                routes(i).iter().any(|a| a.sort == island_story(i).wildlife),
                "no grazing on island {i}"
            );
        }
        let yard = Yard::new(i);
        let (x, z, _, _) = OAR[i];
        for (slot, round) in routes(i).iter().enumerate() {
            let key = id(i, slot);
            assert!(ids.insert(key));
            if round.sort != Sort::Folk {
                assert_eq!(round.sort, island_story(i).wildlife);
                animals += 1;
            }
            let cell = Cell::vid(0, round.start);
            cells.insert(cell);
            for k in 0..=40 {
                let p = round.start.lerp(round.end, k as f32 / 40.);
                let q = xz(p) - vec2(x, z);
                assert_eq!(Cell::vid(0, p), cell, "{i}/{slot} at {p}");
                assert!(yard.clear(q, round.sort.def().r), "{i}/{slot} at {p}");
                assert!(
                    o_yta(p.x, p.z).is_some_and(|h| (h - (OAR[i].2 + o_relief(i, q))).abs() < 0.01)
                );
            }
        }
    }
    let mut loaded = HashSet::new();
    for cell in &cells {
        let mut profiles = vec![];
        populate(*cell, &mut profiles);
        for b in profiles {
            assert!(loaded.insert(b.id));
        }
    }
    assert_eq!(ids, loaded);
    println!(
        "{} traders, {} other workers and {} grazing animals, {} cells in {:?}",
        traders,
        ids.len() - traders - animals,
        animals,
        cells.len(),
        start.elapsed()
    );
    assert!(animals >= 165);
}

fn spawn(sim: &mut Sim, island: usize, slot: usize) -> u64 {
    let path = &routes(island)[slot];
    let key = id(island, slot);
    let b = Bo {
        id: key,
        sort: path.sort,
        pos: path.start,
        nr: 0,
        folk: None,
    };
    let e = super::super::ny_bo(sim, &b);
    sim.lagg_till(e);
    key
}

fn visitor(sim: &mut Sim, pos: Vec3) {
    let mut player = Varelse::ny(7, Sort::Spelare, 0, pos);
    player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
    player.nystat(sim.tid);
    sim.lagg_till(player);
}

#[test]
fn island_offer_requires_a_live_conversation_near_the_right_worker() {
    let mut sim = Sim::ny(1);
    let trader = spawn(&mut sim, 23, 0);
    let p = sim.v[sim.ix[&trader]].k.pos;
    visitor(&mut sim, p + Vec3::X);
    let mut offer = Offer::default();
    assert!(!offer.accept(23, &sim, 7));
    sim.v[1].ind.knappar = knapp::ANVAND;
    sim.steg();
    let reply = sim.till.iter().find(|(to,m)| *to == 7 && matches!(m,
            TillKlient::Tal{vem,nyckel} if vem == island_story(23).worker && nyckel == "island_23"
        )).expect("a real Use input must open the named worker's offer").1.clone();
    assert_eq!(sim.v[0].stat.namn, island_story(23).worker);
    let stock = || TillKlient::Tal {
        vem: "Ash".into(),
        nyckel: "tal_folk_0".into(),
    };
    offer.hear(&reply);
    assert!(offer.accept(23, &sim, 7));
    assert!(!offer.accept(23, &sim, 7), "duplicate in the same tick");
    offer.hear(&reply);
    assert!(!offer.accept(24, &sim, 7));
    offer.hear(&reply);
    offer.hear(&stock());
    assert!(!offer.accept(23, &sim, 7));
    offer.hear(&reply);
    sim.v[1].k.pos -= Vec3::Y * 200.;
    assert!(
        !offer.accept(23, &sim, 7),
        "same map position on the ground"
    );
    sim.v[1].k.pos = p + Vec3::X;
    assert!(
        !offer.accept(23, &sim, 7),
        "failed attempts consume the offer"
    );
    offer.hear(&reply);
    sim.v[1].sp.as_mut().unwrap().nere = 3.;
    assert!(!offer.accept(23, &sim, 7), "incapacitated");
    sim.v[1].sp.as_mut().unwrap().nere = 0.;
    offer.hear(&reply);
    sim.v[0].hp = 0.;
    assert!(!offer.accept(23, &sim, 7), "worker gone");
}

#[test]
fn island_trade_survives_a_cell_boundary_but_requires_recent_sight() {
    let mut owner = Sim::ny(1);
    let key = spawn(&mut owner, 23, 0);
    owner.bygg_syn();
    let speaker = owner.syn[0].s.clone();
    let mut neighbour = Sim::ny(2);
    visitor(&mut neighbour, speaker.pos + Vec3::X);
    neighbour.spoken.insert(key, (speaker, 1, neighbour.tid));
    neighbour.v[0].ind.knappar = knapp::ANVAND;
    neighbour.steg();
    let mut offer = Offer::default();
    for (to, message) in &neighbour.till {
        if *to == 7 {
            offer.hear(message);
        }
    }
    let mut stale = Offer(offer.0);
    assert!(offer.accept(23, &neighbour, 7));
    neighbour.tid += 2.;
    assert!(!stale.accept(23, &neighbour, 7));
}

#[test]
fn island_spring_extinguishes_a_burning_animal() {
    let mut sim = Sim::ny(1);
    let spring = island_spring(23).unwrap();
    let p = surface(23, spring.line(0.61));
    assert!(spring_water(p).is_some_and(|y| y > p.y + 0.04));
    let mut e = Varelse::ny(9, Sort::Flotare, 0, p);
    e.st.brand = 4.;
    sim.lagg_till(e);
    sim.steg();
    assert_eq!(sim.v[0].st.brand, 0.);
    assert!(sim.v[0].st.blot > 5.);
}

#[test]
fn island_simulation_walks_and_grazes_without_leaving_the_ground() {
    let mut sim = Sim::ny(1);
    for i in 0..OAR.len() {
        for slot in 0..routes(i).len() {
            spawn(&mut sim, i, slot);
        }
    }
    let start = sim.v.iter().map(|e| e.k.pos).collect::<Vec<_>>();
    let mut moved = vec![0f32; start.len()];
    let mut slowest = vec![];
    let mut faults = vec![];
    for tick in 0..900 {
        let time = Instant::now();
        sim.steg();
        if tick > 30 {
            slowest.push(time.elapsed().as_secs_f64() * 1000.);
        }
        assert_eq!(sim.v.len(), start.len());
        for (j, e) in sim.v.iter().enumerate() {
            let p = e.k.pos;
            moved[j] = moved[j].max(xz(start[j]).distance(xz(p)));
            if (e.k.lage != Lage::Mark
                || Cell::vid(0, p) != Cell::vid(0, e.hem)
                || o_hojd(p).is_none_or(|ground| (p.y - ground).abs() > 0.03))
                && faults.len() < 5
            {
                faults.push((identity(e), e.sort, tick, p, e.k.lage));
            }
        }
    }
    slowest.sort_by(f64::total_cmp);
    let idle: Vec<_> = moved
        .iter()
        .enumerate()
        .filter(|(_, m)| **m < 1.)
        .map(|(j, _)| identity(&sim.v[j]))
        .collect();
    println!(
        "{} simultaneous island bodies, {} mobile, 900 ticks (30 s), median {:.3} ms, p95 {:.3} ms",
        start.len(),
        start.len() - idle.len(),
        slowest[slowest.len() / 2],
        slowest[slowest.len() * 95 / 100]
    );
    assert!(faults.is_empty(), "lost footing: {faults:?}");
    assert!(idle.is_empty(), "idle: {idle:?}");
}

#[test]
fn island_quarry_brindlehorn_needs_a_quiet_hand_and_a_first_ride() {
    use crate::ipc::Op;

    let mut sim = Sim::ny(1);
    for slot in 37..=40 {
        spawn(&mut sim, LOOM, slot);
    }
    let grazer = id(LOOM, 39);
    let p = sim.v[sim.ix[&grazer]].k.pos;
    visitor(&mut sim, p - Vec3::X * 2.);
    let drive = |sim: &mut Sim, buttons, dir| {
        let player = &mut sim.v[sim.ix[&7]];
        player.ind.knappar = buttons;
        player.ind.dir = dir;
        sim.steg();
    };
    drive(&mut sim, knapp::ANVAND | knapp::SPRING, Vec2::X);
    assert!(sim.v[sim.ix[&7]].jaglage().rider.is_none());
    assert!(sim.till.iter().any(|(id, msg)| *id == 7
        && matches!(msg, TillKlient::Sag { nyckel, .. } if nyckel == "ride_spooked")));

    drive(&mut sim, 0, Vec2::ZERO);
    drive(&mut sim, knapp::WALK | knapp::ANVAND, Vec2::ZERO);
    drive(&mut sim, 0, Vec2::ZERO);
    let rider = sim.v[sim.ix[&7]].jaglage();
    assert_eq!(rider.rider, Some(Sort::Ragbock));
    assert_eq!(rider.tamjer, 1.);
    for _ in 0..65 {
        drive(&mut sim, 0, Vec2::X);
        assert_eq!(sim.v[sim.ix[&7]].k.lage, Lage::Mark);
    }
    assert!(sim.v[sim.ix[&7]].k.pos.x - rider.kropp.pos.x >= 6.);
    assert_eq!(sim.op.iter().filter(|op|
        matches!(op, Op::Tamjd { id: 7, sort: Sort::Ragbock })
    ).count(), 1);
}

#[test]
fn drovers_follow_the_lamps_to_two_brindlehorns_on_the_lee_side() {
    let (x, z, _, _) = OAR[DOWNS];
    let pen = vec2(x - 81., z + 81.);
    let paths = routes(DOWNS);
    for (slot, kind) in [(4, Sort::Folk), (5, Sort::Ragbock), (6, Sort::Ragbock)] {
        let path = paths[slot];
        assert_eq!(path.sort, kind);
        assert!(xz(path.start).distance(pen) < 33., "{path:?}");
        assert!(xz(path.end).distance(pen) < 40., "{path:?}");
    }
    let mut sim = Sim::ny(1);
    let key = spawn(&mut sim, DOWNS, 4);
    let pos = sim.v[sim.ix[&key]].k.pos;
    assert_eq!(sim.v[sim.ix[&key]].stat.namn, "Nell");
    visitor(&mut sim, pos + Vec3::X);
    sim.v[1].ind.knappar = knapp::ANVAND;
    sim.steg();
    assert!(sim.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
        TillKlient::Tal { vem, nyckel } if vem == "Nell" && nyckel == "downs_lamp"
    )));
}

#[test]
fn white_fleece_has_its_own_speaker_and_two_live_brindlehorns() {
    let (x, z, _, _) = OAR[DOWNS];
    let rounds = routes(DOWNS);
    let centre = vec2(x, z);
    // The first seven ids belong to existing saves. More residents can
    // follow these ten without renumbering Nell, Mara or either herd.
    const FIRST_ID: u64 = 0x8002_0000_0000_b100;
    for (slot, kind) in [
        Sort::Folk, Sort::Ragbock, Sort::Ragbock, Sort::Folk, Sort::Folk,
        Sort::Ragbock, Sort::Ragbock, Sort::Folk, Sort::Ragbock, Sort::Ragbock,
    ].into_iter().enumerate() {
        let path = rounds[slot];
        assert_eq!(path.sort, kind);
        let mut homes = Vec::new();
        populate(Cell::vid(0, path.start), &mut homes);
        let key = FIRST_ID + slot as u64;
        assert_eq!(id(DOWNS, slot), key);
        let home = homes.iter().find(|h| h.id == key).unwrap();
        assert_eq!(home.sort, kind);
        assert_eq!(night_keeper(key), slot == 4);
        assert_eq!(fleece_keeper(key), slot == 7);
    }

    let tower = centre + vec2(99., -77.);
    assert!(landmarks(DOWNS).iter().any(|o|
        o.sort == Objekt::Torn && xz(o.pos).distance(tower) < 0.01
    ));
    let wool = xz(rescue::sites()[1].pos);
    let pasture = [vec2(76., -78.), vec2(61., -84.), vec2(60., -112.)];
    for (path, site) in rounds[7..10].iter().zip(pasture) {
        assert!((xz(path.start) - centre).distance(site) < 6., "{path:?}");
        assert!((xz(path.end) - centre).distance(site) < 14., "{path:?}");
        assert!(path.nearest(wool).distance(wool) > 4., "{path:?}");
    }
    let keeper = rounds[7];
    assert_eq!(keeper.start, surface(DOWNS, vec2(76., -78.)));
    assert_eq!(keeper.end, surface(DOWNS, vec2(84., -78.)));
    let mut sim = Sim::ny(1);
    let mara = spawn(&mut sim, DOWNS, 7);
    for slot in 8..10 {
        let animal = spawn(&mut sim, DOWNS, slot);
        assert_eq!(sim.v[sim.ix[&animal]].sort, Sort::Ragbock);
    }
    let pos = sim.v[sim.ix[&mara]].k.pos;
    assert_eq!(sim.v[sim.ix[&mara]].stat.namn, "Mara Selvedge");
    visitor(&mut sim, pos + Vec3::X);
    sim.v[sim.ix[&7]].ind.knappar = knapp::ANVAND;
    sim.steg();
    assert!(sim.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
        TillKlient::Tal { vem, nyckel } if vem == "Mara Selvedge" && nyckel == "white_fleece"
    )));
}
