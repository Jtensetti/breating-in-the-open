use super::{hall, spelare};
use crate::{
    innehall::{befolkning, ny_bo},
    ipc::{Cell, Op},
    sim::Sim,
};
use karna::{
    Vec2, Vec3,
    data::Sort,
    kropp::knapp,
    proto::TillKlient,
    uppdrag::{Spar, arbete, saddle::*},
    varld::{hojd, wards},
    vec2, vec3,
};

fn seen(s: &Sim, key: Spar) -> usize {
    s.op.iter()
        .filter(|op| matches!(op, Op::Minne {id: 7, spar} if *spar == key))
        .count()
}

fn start(at: Vec2, animal: Option<Sort>) -> Sim {
    let mut sim = Sim::ny(1);
    let mut player = spelare(vec3(at.x, hojd(at.x, at.y) + 0.1, at.y), false);
    if let Some(kind) = animal {
        let sp = player.sp.as_mut().unwrap();
        sp.mer.tam = Some(kind);
        sp.rider = Some((kind, kind.def().hp));
        sp.ridork = kind.def().rid.unwrap().ork;
    }
    sim.lagg_till(player);
    hall(&mut sim, 0, 12);
    sim
}

fn ride(sim: &mut Sim, target: Vec2) {
    for _ in 0..700 {
        let p = sim.v[0].k.pos;
        let d = target - vec2(p.x, p.z);
        if d.length() < 1. {
            return;
        }
        sim.v[0].ind.dir = d.normalize();
        hall(sim, knapp::SPRING, 1);
    }
    panic!("stalled at {:?} on the way to {target:?}", sim.v[0].k.pos);
}

#[test]
fn saddle_home_return_needs_a_moving_mount_on_both_legs() {
    for (i, kind) in [
        Sort::Stenbagge,
        Sort::Flotare,
        Sort::Vindlopare,
        Sort::Ragbock,
    ]
    .into_iter()
    .enumerate()
    {
        let (stable, road) = wards::home(i);
        let first = Spar::Worksite(128 + 2 * i as u8);
        let second = Spar::Worksite(129 + 2 * i as u8);
        let origin = stable + road * 10.;
        let mut sim = start(origin, Some(kind));
        for completed in 0..2 {
            ride(&mut sim, stable + road * 71.);
            assert_eq!(seen(&sim, first), 1);
            assert_eq!(seen(&sim, second), completed);
            if completed == 0 {
                assert_eq!(seen(&sim, Spar::Motte(FIRST + i as u8)), 0);
            }
            ride(&mut sim, origin);
            assert_eq!(seen(&sim, second), 1);
        }
        let mut foot = start(origin, None);
        ride(&mut foot, stable + road * 71.);
        ride(&mut foot, origin);
        assert_eq!(seen(&foot, first) + seen(&foot, second), 0);
    }
}

#[test]
fn saddle_outer_passes_are_rideable_and_waiting_does_not_count() {
    for (j, i) in [6, 6, 9, 0, 0, 3, 3, 3].into_iter().enumerate() {
        let event = Spar::Worksite(136 + j as u8);
        let pass = bearing(event).unwrap();
        let p = vec2(pass.point.x, pass.point.z);
        let w = &wards::all()[i];
        let axis = if matches!(j, 1 | 2) { w.right } else { w.back };
        let mut sim = start(p, Some(wards::district(i).mount));
        assert_eq!(seen(&sim, event), 0);
        ride(&mut sim, p - axis * 8.);
        ride(&mut sim, p + axis * 8.);
        assert_eq!(seen(&sim, event), 1, "{}", pass.clue);
    }
}

#[test]
fn saddle_keepers_can_be_met_at_the_real_doors_without_a_pledge() {
    for nr in FIRST..FIRST + 8 {
        let job = arbete(nr).unwrap();
        let mut residents = befolkning(Cell::vid(0, job.pos));
        residents.retain(|b| b.sort == Sort::Ledare && b.nr == u16::from(nr));
        assert_eq!(residents.len(), 1);
        assert!(wards::door_at(job.pos).is_none());
        assert!(wards::inside(job.pos).is_none());
        let mut sim = Sim::ny(1);
        sim.lagg_till(spelare(job.pos + Vec3::X, false));
        sim.lagg_till(ny_bo(&sim, &residents[0]));
        hall(&mut sim, 0, 18);
        assert!((sim.v[0].k.pos.y - job.pos.y).abs() < 0.8, "{}", job.namn);
        hall(&mut sim, knapp::ANVAND, 1);
        assert_eq!(seen(&sim, Spar::Motte(nr)), 1, "{}", job.namn);
        assert!(sim.till.iter().any(|(id, msg)| *id == 7
            && matches!(msg, TillKlient::Tal {vem, nyckel} if vem == job.namn && nyckel == &format!("arbete_{nr}"))));
    }
}
