//! Reading, reviving and stepping out of the saddle share the use button.
use super::{freight::walk, hall, spelare};
use crate::{ipc::Op, sim::Sim};
use karna::{
    Vec3,
    data::Sort,
    kropp::{Lage, knapp},
    proto::TillKlient,
    varld::rescue::{Site, sites},
    vec2,
};

fn read_count(s: &Sim, site: &Site) -> usize {
    s.op.iter()
        .filter(|op| matches!(op, Op::Minne {id: 7, spar} if *spar == site.event))
        .count()
}

#[test]
fn three_stops_can_be_approached_read_and_left_on_foot() {
    for site in sites() {
        let mut world = Sim::ny(1);
        let mut lane = site.pos + site.facing() * 3.6;
        lane.y = world.med(0, lane, |o| o.mark(lane));
        world.lagg_till(spelare(lane, true));
        hall(&mut world, 0, 10);
        hall(&mut world, knapp::ANVAND, 1);
        assert_eq!(read_count(&world, site), 0);
        walk(
            &mut world,
            vec2(site.approach.x, site.approach.z),
            site.name,
        );
        assert_eq!(read_count(&world, site), 0);
        hall(&mut world, knapp::ANVAND, 15);
        assert_eq!(read_count(&world, site), 1, "{}", site.name);
        assert!(world.till.iter().any(|(id, msg)| *id == 7
            && matches!(msg,
            TillKlient::Tal { vem, nyckel } if vem == site.name && nyckel == site.key)));
        world.v[0].ind.dir = -vec2(site.facing().x, site.facing().z);
        hall(&mut world, knapp::WALK, 25);
        assert!((world.v[0].k.pos - site.pos).dot(site.facing()) > site.radius);
        walk(&mut world, vec2(lane.x, lane.z), site.name);
    }
}

#[test]
fn flying_past_a_post_or_dismounting_beside_it_cannot_count() {
    for site in sites() {
        for riding in [false, true] {
            let mut s = Sim::ny(1);
            let mut player = spelare(site.approach, true);
            if riding {
                let mount = Sort::Stenbagge;
                let sp = player.sp.as_mut().unwrap();
                sp.mer.tam = Some(mount);
                sp.rider = Some((mount, mount.def().hp));
                sp.ridork = mount.def().rid.unwrap().ork;
            } else {
                player.k.pos += Vec3::Y * 0.8;
                player.k.lage = Lage::Luft;
            }
            s.lagg_till(player);
            hall(&mut s, knapp::ANVAND, 35);
            assert!(s.v[0].sp.as_ref().unwrap().rider.is_none());
            assert_eq!(read_count(&s, site), 0, "{}", site.name);
        }
    }
}

#[test]
fn an_injured_traveller_takes_precedence_over_the_signal() {
    for site in sites() {
        let mut s = Sim::ny(1);
        s.lagg_till(spelare(site.approach, true));
        let mut companion = spelare(site.approach + site.facing(), true);
        companion.id = 8;
        companion.k.lage = Lage::Nere;
        companion.hp = 0.;
        companion.sp.as_mut().unwrap().nere = 10.;
        s.lagg_till(companion);
        // A closer bystander must not steal the revive action.
        s.lagg_till(crate::sim::Varelse::ny(9, Sort::Folk, 0, site.approach));
        hall(&mut s, 0, 6);
        assert_eq!(s.v[1].k.lage, Lage::Nere);
        hall(&mut s, knapp::ANVAND, 3);
        assert!(s.v[1].hp > 0., "{}", site.name);
        assert_eq!(read_count(&s, site), 0);
    }
}
