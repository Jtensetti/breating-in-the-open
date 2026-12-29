use super::{freight::walk, hall, spelare};
use crate::{
    innehall::{befolkning, ny_bo},
    ipc::{Cell, Op},
    sim::Sim,
};
use karna::{
    data::Sort,
    kemi::{El, Falt},
    kropp::{Lage, knapp},
    proto::TillKlient,
    uppdrag::{SHOAL_ICE, SHOAL_SWIM, Spar},
    varld::{hojd, hojd_under, inkwell, school},
    vec2, vec3,
};

fn seen(s: &Sim, event: Spar) -> usize {
    s.op.iter()
        .filter(|op| matches!(op,Op::Minne{id:7,spar} if *spar==event))
        .count()
}

#[test]
fn school_walk_the_flooded_aisle_from_the_gallery_and_return() {
    for side in [-1., 1.] {
        let mut s = Sim::ny(1);
        let rim = inkwell::position(55., -39.);
        s.lagg_till(spelare(vec3(rim.x, hojd_under(rim.x, rim.y), rim.y), true));
        let go = |sim: &mut Sim, x, z| {
            let p = school::hall(x, z);
            walk(sim, vec2(p.x, p.z), "flooded school");
        };
        go(&mut s, 0., -7.);
        go(&mut s, 0., -3.);
        assert_eq!(seen(&s, Spar::SchoolSeat) + seen(&s, Spar::BellRope), 0);
        let (first, second) = if side > 0. {
            (Spar::BellRope, Spar::SchoolSeat)
        } else {
            (Spar::SchoolSeat, Spar::BellRope)
        };
        for (dir, event) in [(side, first), (-side, second)] {
            go(&mut s, dir * 2.15, if dir > 0. { 0. } else { 0.98 });
            assert_eq!(seen(&s, event), 1);
            assert!(s.v[0].k.pos.y < inkwell::level());
            assert!(s.v[0].k.pos.y > inkwell::level() - 0.59);
            if event == first {
                assert_eq!(seen(&s, second), 0);
            }
            go(&mut s, 0., 0.);
        }
        go(&mut s, 0., -5.);
        walk(&mut s, rim, "return to the gallery");
        assert_eq!(seen(&s, Spar::GateRail), 0);
        assert!(s.v[0].k.pos.y > inkwell::level());
    }
}

#[test]
fn school_observations_require_feet_on_the_ground_and_precede_the_job() {
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(school::GATE + vec3(0., 6., 1.), false));
    hall(&mut s, 0, 9);
    assert_eq!(seen(&s, Spar::GateRail), 0);
    hall(&mut s, 0, 60);
    assert_eq!(seen(&s, Spar::GateRail), 1);
    assert_eq!(seen(&s, Spar::Motte(school::JOB)), 0);
    assert_eq!(seen(&s, Spar::BellRope), 0);
    walk(&mut s, vec2(school::GATE.x, 301.), "leave the gate");
    walk(&mut s, vec2(school::GATE.x, 298.), "return to the gate");
    assert_eq!(seen(&s, Spar::GateRail), 1);
}

#[test]
fn school_register_has_a_real_clerk_reachable_from_the_slip() {
    let clerk = school::clerk();
    let mut s = Sim::ny(1);
    let residents: Vec<_> = befolkning(Cell::vid(0, clerk))
        .into_iter()
        .filter(|b| b.sort == Sort::Ledare && b.nr == u16::from(school::JOB))
        .collect();
    assert_eq!(residents.len(), 1);
    let start = vec3(3072., hojd(3072., 1496.), 1496.);
    s.lagg_till(spelare(start, false));
    s.lagg_till(ny_bo(&s, &residents[0]));
    walk(&mut s, vec2(3072., 1489.), "the Low Ferry");
    walk(&mut s, vec2(3070., 1488.), "Etta's desk");
    hall(&mut s, knapp::ANVAND, 1);
    assert_eq!(seen(&s, Spar::Motte(school::JOB)), 1);
    assert!(s.till.iter().any(|(id, m)| *id == 7
        && matches!(m,TillKlient::Tal{vem,nyckel} if vem=="Etta Brill" && nyckel=="arbete_37")));
    walk(&mut s, vec2(3072., 1496.), "back outside");
}

#[test]
fn school_rail_keeps_the_old_bridge_approach_open_both_ways() {
    let a = vec2(110., 311.);
    let b = vec2(108., 271.);
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(vec3(a.x, 330., a.y), false));
    for q in [b, a] {
        walk(&mut s, q, "the Kite's End bridge");
    }
    assert_eq!(
        seen(&s, Spar::GateRail),
        0,
        "the bridge itself should not solve the clue"
    );
}

#[test]
fn shoal_credit_requires_swimming_or_standing_on_real_ice() {
    let water = inkwell::shoal();
    for frozen in [false, true] {
        let mut s = Sim::ny(1);
        s.lagg_till(spelare(water + vec3(0., 5., 0.), true));
        if frozen {
            s.element_pa_mark(0, water, El::Kold, 1, None, 1.);
            assert_eq!(s.med(0, water, |o| o.falt_vid(water.x, water.z)), Some(Falt::Is));
        }
        hall(&mut s, 0, 9);
        assert_eq!(s.v[0].k.lage, Lage::Luft);
        assert_eq!(seen(&s, SHOAL_SWIM) + seen(&s, SHOAL_ICE), 0);
        hall(&mut s, 0, 90);
        if frozen {
            assert_eq!(s.v[0].k.lage, Lage::Mark);
            assert!((s.v[0].k.pos.y - water.y - 0.12).abs() < 0.02);
            assert_eq!(seen(&s, SHOAL_ICE), 1);
            assert_eq!(seen(&s, SHOAL_SWIM), 0);
        } else {
            assert_eq!(s.v[0].k.lage, Lage::Sim);
            assert_eq!(seen(&s, SHOAL_SWIM), 1);
            assert_eq!(seen(&s, SHOAL_ICE), 0);
        }
    }
}

#[test]
fn shoal_keeper_can_be_met_on_the_dry_apron() {
    let bank = inkwell::position(17., -3.);
    let start = inkwell::position(11., -3.);
    let apron = vec3(bank.x, hojd_under(bank.x, bank.y), bank.y);
    assert!(apron.y > inkwell::level());
    let resident = befolkning(Cell::vid(0, apron))
        .into_iter()
        .find(|b| b.sort == Sort::Ledare && b.nr == 38)
        .expect("Orin Plumb on the bank");
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(vec3(start.x, hojd_under(start.x, start.y), start.y), true));
    s.lagg_till(ny_bo(&s, &resident));
    walk(&mut s, bank, "the dry apron");
    hall(&mut s, knapp::ANVAND, 1);
    assert_eq!(seen(&s, Spar::Motte(38)), 1);
    assert!(s.till.iter().any(|(id, m)| *id == 7
        && matches!(m,TillKlient::Tal{vem,nyckel} if vem=="Orin Plumb" && nyckel=="arbete_38")));
    assert_eq!(seen(&s, SHOAL_SWIM) + seen(&s, SHOAL_ICE), 0);
}

#[test]
fn shoal_one_scoop_charge_can_reach_the_fish_without_swim_credit() {
    // The corner of this two-metre cell lies outside the observation radius.
    // Aim back across it so the cast lands under the swimmer's own feet.
    let p = inkwell::shoal() + vec3(3.45, -0.9, 3.45);
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(p, true));
    hall(&mut s, 0, 9);
    assert_eq!(s.v[0].k.lage, Lage::Sim);
    assert!(s.v[0].sp.as_mut().unwrap().kit.fyll(El::Kold, true));
    s.v[0].ind.yaw = -std::f32::consts::FRAC_PI_4;
    s.v[0].ind.pitch = -1.25;
    hall(&mut s, knapp::BRUKA, 1);
    hall(&mut s, 0, 9);
    assert!(!s.v[0].sp.as_ref().unwrap().kit.har(El::Kold));
    assert_eq!(s.falt.len(), 1);
    assert_eq!(s.med(0, p, |o| o.falt_vid(p.x, p.z)), Some(Falt::Is));
    assert_eq!(seen(&s, SHOAL_ICE), 0);
    s.v[0].ind.dir = vec2(-1., -1.).normalize();
    hall(&mut s, 0, 30);
    assert_eq!(s.v[0].k.lage, Lage::Mark);
    assert_eq!(seen(&s, SHOAL_ICE), 1);
    assert_eq!(seen(&s, SHOAL_SWIM), 0);
}
