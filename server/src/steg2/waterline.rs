//! Exercise the full controls and the physical landmarks, without plot triggers.
use super::{hall, spelare};
use crate::{
    innehall::{befolkning, ny_bo},
    ipc::{Cell, Op},
    sim::Sim,
};
use karna::{
    DT, Vec3,
    data::Sort,
    kemi::El,
    kropp::{Lage, knapp},
    proto::TillKlient,
    uppdrag::{Spar, arbete, waterline::*},
    varld::{rivers, wards},
    vec2,
};

fn seen(s: &Sim, key: Spar) -> usize {
    s.op.iter()
        .filter(|op| matches!(op, Op::Minne {id: 7, spar} if *spar == key))
        .count()
}

#[test]
fn the_pip_from_a_real_bottle_draw_to_the_apples_in_the_sea() {
    let r = pip();
    let b = records(r.index);
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(r.nodes[0] - Vec3::Y * 0.9, false));
    hall(&mut s, 0, 7);
    assert_eq!(seen(&s, b.spring), 0);
    hall(&mut s, knapp::FYLL, 1);
    assert!(s.v[0].sp.as_ref().unwrap().kit.har(El::Vatten));
    assert_eq!(seen(&s, b.spring), 1);
    for pair in r.nodes.windows(2) {
        let target = pair[1];
        let budget = ((pair[0].distance(target) + 4.) / (DT * 2.)) as usize;
        for _ in 0..budget {
            let d = target - s.v[0].k.pos;
            let turn = vec2(d.x, d.z);
            if turn.length() < 0.65 {
                break;
            }
            s.v[0].ind.dir = turn.normalize();
            hall(&mut s, 0, 1);
            assert_eq!(s.v[0].k.lage, Lage::Sim);
        }
        let d = target - s.v[0].k.pos;
        assert!(vec2(d.x, d.z).length() < 0.7, "lost the current before {target:?}");
    }
    for event in [b.spring, b.below, b.mouth] {
        assert_eq!(seen(&s, event), 1);
    }
    assert_eq!(seen(&s, b.deck) + seen(&s, Spar::Motte(JOB)), 0);
}

#[test]
fn each_river_distinguishes_the_deck_the_current_and_the_cove() {
    let mut facts = Vec::new();
    for r in rivers::all() {
        let b = records(r.index);
        for event in [b.spring, b.below, b.deck, b.mouth] {
            assert!(!facts.contains(&event));
            facts.push(event);
        }
        let deck = wards::all()[r.index].span().unwrap().0;
        assert_eq!(visit(deck, Lage::Glid), None);
        assert_eq!(visit(mouth(r), Lage::Luft), None);
        assert_eq!(draw(mouth(r)), None);
        for (start, event) in [
            (r.nodes[0] - Vec3::Y * 0.9, b.spring),
            (deck + Vec3::Y * 0.1, b.deck),
            (r.nodes[5] - Vec3::Y * 0.9, b.below),
            (mouth(r) - Vec3::Y * 0.9, b.mouth),
        ] {
            let mut s = Sim::ny(1);
            s.lagg_till(spelare(start, false));
            hall(&mut s, 0, 12);
            if event == b.spring {
                let kit = &mut s.v[0].sp.as_mut().unwrap().kit;
                assert!(kit.fyll(El::Vatten, false));
                hall(&mut s, knapp::FYLL, 1);
                assert_eq!(seen(&s, b.spring), 0, "a full bottle cannot take a sample");
                hall(&mut s, 0, 1);
                assert!(s.v[0].sp.as_mut().unwrap().kit.bruka(1.).is_some());
                hall(&mut s, knapp::FYLL, 1);
            }
            assert_eq!(seen(&s, event), 1, "{} {event:?}", r.name);
            for other in [b.spring, b.deck, b.below, b.mouth] {
                if other != event {
                    assert_eq!(seen(&s, other), 0);
                }
            }
        }
    }
}

#[test]
fn hettie_is_in_pearwood_and_will_talk_without_a_promise() {
    let job = arbete(JOB).unwrap();
    let home = befolkning(Cell::vid(0, job.pos))
        .into_iter()
        .find(|b| b.sort == Sort::Ledare && b.nr == u16::from(JOB))
        .expect("orchard keeper");
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(job.pos + Vec3::X, false));
    s.lagg_till(ny_bo(&s, &home));
    hall(&mut s, knapp::ANVAND, 1);
    assert_eq!(seen(&s, Spar::Motte(JOB)), 1);
    assert!(s.till.iter().any(|(id, msg)| *id == 7
        && matches!(msg, TillKlient::Tal {vem, nyckel} if vem == job.namn && nyckel == "arbete_41")));
}
