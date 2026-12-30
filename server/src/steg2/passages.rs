use super::freight::walk;
use super::*;
use karna::samhalle::Samhalle;
use karna::varld::expanse::deep;

fn go(sim: &mut Sim, path: impl IntoIterator<Item = Vec3>, name: &str) {
    for p in path {
        walk(sim, Vec2::new(p.x, p.z), name);
    }
}

fn enter(sim: &mut Sim, p: Vec3) {
    hall(sim, 0, 7);
    hall(sim, knapp::ANVAND, 12);
    assert!(
        sim.v[0].k.pos.distance(p) < 0.2,
        "expected {p}, got {}",
        sim.v[0].k.pos
    );
    hall(sim, 0, 1);
}

#[test]
fn the_drain_and_both_pits_can_be_walked_in_both_directions() {
    for (i, c) in passages::cuts().iter().enumerate() {
        let mut sim = Sim::ny(1);
        for j in 0..4 {
            sim.saml.vack(j);
        }
        sim.lagg_till(spelare(c.lower[0], true));
        go(&mut sim, c.lower.iter().copied(), c.name);
        enter(&mut sim, c.top());
        assert_eq!(sim.saml.released, 1 << (10 + i));
        go(&mut sim, c.surface.iter().rev().copied(), c.name);
        if i == 0 {
            let at = c.surface[0];
            assert_eq!(sim.varld.mark(at.x, at.z, false), Mark::Sand);
            assert!(surface_floor(at.x - 30., at.z) < 0.);
            let shore = at - Vec3::X * 10.;
            go(&mut sim, [shore], "sand outside the drain");
            assert!(sim.v[0].k.pos.y > 0.);
        }
        go(&mut sim, c.surface.iter().copied(), c.name);
        enter(&mut sim, c.bottom());
        go(&mut sim, c.lower.iter().rev().copied(), c.name);
        assert!(sim.v[0].hp > 0.);
        println!("{} round trip took {} ticks", c.name, sim.tick);
    }
}

#[test]
fn only_an_inside_release_opens_each_local_route_for_this_cycle() {
    let pairs = regional_lifts()
        .iter()
        .chain(outer_lifts())
        .map(|l| (l.top, l.bottom))
        .chain(passages::cuts().iter().map(|c| (c.top(), c.bottom())));
    for (slot, (top, bottom)) in pairs.enumerate() {
        let mut s = Sim::ny(1);
        s.lagg_till(spelare(top, true));
        enter(&mut s, top);
        for i in 0..4 {
            s.saml.vack(i);
        }
        enter(&mut s, top);
        s.v[0].k.pos = bottom;
        enter(&mut s, top);
        let cycle = s.saml.cykel;
        assert!(s.op.iter().any(|op| matches!(op,crate::ipc::Op::Unbolt{cycle:c,slot:i} if *c==cycle && *i as usize==slot)));
        assert_eq!(s.saml.released, 1 << slot);
        // The entire cycle survives a JSON world save. The character
        // also survives the same binary handoff as a migrating worker.
        s.saml = serde_json::from_str(&serde_json::to_string(&s.saml).unwrap()).unwrap();
        enter(&mut s, bottom);
        let payload = postcard::to_allocvec(&s.v[0]).unwrap();
        let other: Varelse = postcard::from_bytes(&payload).unwrap();
        assert_eq!(other.sp.unwrap().refuge, Some(bottom));
        s.saml.utandning_till = 1.;
        for j in 1..=5 {
            s.saml.ticka(10_000. * j as f64, 1.);
        }
        assert!(!s.saml.gap && s.saml.cykel == cycle + 1 && s.saml.released == 0);
        // Never strand a player whose companion took the ladder first.
        s.v[0].sp.as_mut().unwrap().mer.valt = false;
        enter(&mut s, top);
        s.v[0].sp.as_mut().unwrap().mer.valt = true;
        for i in 0..4 {
            s.saml.vack(i);
        }
        assert!(!s.saml.release(cycle, slot));
        enter(&mut s, top);
    }
    let old: Samhalle = serde_json::from_str(&{
        let mut v = serde_json::to_value(Samhalle::default()).unwrap();
        v.as_object_mut().unwrap().remove("released");
        v.to_string()
    })
    .unwrap();
    assert_eq!(old.released, 0);
}

#[test]
fn losses_on_the_haul_roads_recover_at_the_last_visited_stop() {
    let mut s = Sim::ny(1);
    let at = |q: Vec2| vec3(q.x, under_floor(q.x, q.y), q.y);
    let mut count = 0;
    for road in deep::roads() {
        for n in 1..10 {
            let q = road.point(n as f32 / 10.);
            let p = at(q);
            let mut e = spelare(p, true);
            let mut sp = e.sp.take().unwrap();
            s.vakna(&mut e, &mut sp);
            assert_eq!(e.k.pos, p, "legacy rescue on {}", road.to);
            let mut stop = None;
            for k in 0..=200 {
                let t = n as f32 / 10. - k as f32 * 10. / road.length();
                if let Some(home) = passages::refuge(at(road.point(t))) {
                    stop = Some(home);
                    break;
                }
            }
            let home = stop.expect("a staffed bay in the preceding 2 km");
            assert!(tryckficka(home) && home.distance(p) < 2400.);
            sp.refuge = stop;
            e.k.pos = p;
            s.vakna(&mut e, &mut sp);
            assert_eq!(e.k.pos, home);
            assert_eq!(sp.utepos, home);
            assert_eq!(s.saml.released, 0);
            count += 1;
        }
    }
    assert_eq!(count, 180);
    for (_, q) in deep::SIGHTS {
        assert_eq!(passages::refuge(at(*q)), Some(at(*q)));
    }
}

#[test]
fn the_64_m_boundary_does_not_change_the_journey() {
    for apron in deep::aprons() {
        let home = apron.path[0];
        let first = Vec3::new(home.x, under_floor(home.x, home.y), home.y);
        let mut sim = Sim::ny(1);
        sim.lagg_till(spelare(first, true));
        hall(&mut sim, 0, 8);
        assert_eq!(sim.v[0].sp.as_ref().unwrap().refuge, Some(first));
        for d in [63., 65., 72.] {
            let q = home + (apron.path[1] - home).normalize() * d;
            let mut e = sim.v[0].clone();
            let mut sp = e.sp.take().unwrap();
            e.k.pos = vec3(q.x, under_floor(q.x, q.y), q.y);
            sim.vakna(&mut e, &mut sp);
            assert_eq!(e.k.pos, first);
        }
    }
}
