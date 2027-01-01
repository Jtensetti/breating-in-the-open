use super::*;
use karna::data::av_fron;

fn building(kind: u8) -> &'static wards::Lot {
    wards::estates().iter().flatten().find(|lot| lot.kind == kind).unwrap()
}

fn visitor(p: Vec3) -> Nod {
    let mut node = Nod::ny("127.0.0.1:0", 0, "", "127.0.0.1");
    let mut e = Varelse::ny(7, Sort::Spelare, 0, p);
    e.sp = Some(Box::new(Sp::ny(JagMer::default(), 1, 1, 11)));
    e.nystat(node.sim.tid);
    node.ny_spelare(e);
    node
}

fn press(node: &mut Nod) {
    node.sim.v[0].ind.knappar = knapp::ANVAND;
    node.sim.steg();
    node.sim.v[0].ind.knappar = 0;
    node.sim.steg();
}

#[test]
fn doors_open_from_both_sides_and_a_remote_occupant_delays_closing() {
    let lot = building(1);
    let mut opener = visitor(lot.point(0., lot.depth + 1.));
    press(&mut opener);
    assert_eq!(opener.sim.borta_nytt, [(lot.id, 9.)]);
    let mut peer = visitor(lot.point(0., lot.depth - 1.));
    peer.fran_mesh(1, Mesh::Fallda(std::mem::take(&mut opener.sim.borta_nytt)));
    assert!(peer.sim.borta.contains_key(&lot.id));

    // The opener has walked away and a different node owns the body in the door.
    opener.sim.v[0].k.pos = lot.point(0., lot.depth + 4.);
    peer.sim.v[0].k.pos = lot.point(0., lot.depth);
    peer.sim.tid = 8.2;
    for _ in 0..5 { peer.sim.steg(); }
    assert_eq!(peer.sim.borta_nytt, [(lot.id, 2.)]);
    opener.sim.tid = peer.sim.tid;
    opener.fran_mesh(2, Mesh::Fallda(std::mem::take(&mut peer.sim.borta_nytt)));
    for _ in 0..25 { opener.sim.steg(); }
    assert!(opener.sim.borta.contains_key(&lot.id));

    peer.sim.v[0].k.pos = lot.point(0., lot.depth - 3.);
    for n in [&mut peer, &mut opener] {
        n.sim.tid = 11.;
        for _ in 0..5 { n.sim.steg(); }
        n.till_grannar();
        assert!(!n.sim.borta.contains_key(&lot.id));
        assert!(n.klienter[&11].ut.iter().any(|m| matches!(m,
            TillKlient::Fallda(v) if v.contains(&(lot.id, false)))));
    }
    peer.sim.borta_nytt.clear();
    peer.sim.v[0].k.pos = lot.point(0., lot.depth - 1.);
    press(&mut peer);
    assert_eq!(peer.sim.borta_nytt, [(lot.id, 9.)]);
    let expiry = peer.sim.borta[&lot.id];
    peer.fran_mesh(1, Mesh::Fallda(vec![(lot.id, 2.)]));
    assert_eq!(peer.sim.borta[&lot.id], expiry, "old renewal shortened a new opening");
}

#[test]
fn stable_rest_requires_peace_and_grants_no_mount() {
    let stable = building(3);
    let mut n = visitor(stable.point(0., 3.1 - stable.depth));
    n.sim.v[0].hp = 8.;
    n.sim.v[0].strid = 5.;
    press(&mut n);
    assert_eq!(n.sim.v[0].hp, 8.);
    assert!(n.sim.till.iter().any(|(_, m)| matches!(m, TillKlient::Nej(k) if k == "i_strid")));
    n.sim.v[0].strid = 0.;
    n.sim.v[0].k.ork = 1.;
    n.sim.v[0].k.trott = 0.9;
    press(&mut n);
    let e = &n.sim.v[0];
    let s = e.sp.as_ref().unwrap();
    assert_eq!(e.hp, e.maxhp);
    assert_eq!(e.k.ork, av_fron(s.mer.fron).2);
    assert_eq!(e.k.trott, 0.);
    assert!(s.mer.tam.is_none() && s.rider.is_none());
    assert!(n.sim.till.iter().any(|(id, m)| *id == 7 && matches!(m,
        TillKlient::Sag { nyckel, arg } if nyckel == "stable_rest" && arg.is_empty())));
}

#[test]
fn workshop_services_and_body_checks_use_the_live_player() {
    let mut n = visitor(building(2).centre);
    assert!(n.plats(7).unwrap().smedja);
    for kind in [5, 6] {
        n.sim.v[0].k.pos = building(kind).centre;
        assert!(n.plats(7).unwrap().lager);
    }
    let shop = building(1);
    let code = shop.trade().unwrap().0;
    n.sim.v[0].k.pos = shop.point(0., 3.1 - shop.depth);
    for invalid in 0..4 {
        let e = &mut n.sim.v[0];
        let s = e.sp.as_mut().unwrap();
        s.nere = if invalid == 0 { 2. } else { 0. };
        s.rider = (invalid == 1).then_some((Sort::Ragbock, 1.));
        e.hp = if invalid == 2 { 0. } else { 20. };
        e.strid = if invalid == 3 { 1. } else { 0. };
        n.klienter.get_mut(&11).unwrap().ut.clear();
        n.kmd(11, 7, Kmd::Barter(code));
        assert!(matches!(n.klienter[&11].ut.last(), Some(TillKlient::Nej(_))));
    }
}

#[test]
fn a_mount_called_across_a_border_retires_the_one_left_behind() {
    let at = vec3(455., karna::varld::hojd(455., 235.) + 0.1, 235.);
    let (mut here, mut there) = (visitor(at), visitor(at));
    let mut left = Varelse::ny(40, Sort::Ragbock, 0, at);
    (left.agare, left.liv) = (7, 45.);
    there.sim.lagg_till(left);
    there.sim.lagg_till(Varelse::ny(41, Sort::Ragbock, 0, at));
    here.sim.v[0].sp.as_mut().unwrap().mer.tam = Some(Sort::Ragbock);
    here.sim.v[0].ind.knappar = knapp::VISSLA;
    here.sim.steg();
    there.fran_mesh(1, Mesh::Mounts(std::mem::take(&mut here.sim.mounts)));
    assert_eq!(here.sim.v.iter().filter(|e| e.agare == 7).count(), 1);
    assert!(!there.sim.ix.contains_key(&40), "two mounts for one owner");
    assert!(there.sim.ix.contains_key(&41), "the wild one stays");
}
