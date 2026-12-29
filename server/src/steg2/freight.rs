//! Exercise the real use button, terrain, contact and discovery paths without
//! needing a network session. Only the resident and the traveller are present.
use super::{hall, spelare};
use crate::innehall::{befolkning, ny_bo};
use crate::ipc::{Cell, Op};
use crate::sim::Sim;
use karna::data::Sort;
use karna::kropp::{Lage, knapp};
use karna::proto::TillKlient;
use karna::strid::{Zon, zon};
use karna::uppdrag::{Spar, arbete};
use karna::varld::{deep_sites, hiss, regional_lifts, tryckficka};
use karna::{HZ, Vec2, Vec3, vec2, vec3};

fn xz(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}

fn walk(s: &mut Sim, to: Vec2, name: &str) {
    for _ in 0..180 * HZ {
        let delta = to - xz(s.v[0].k.pos);
        if delta.length() < 0.65 {
            s.v[0].ind.dir = Vec2::ZERO;
            hall(s, 0, 9);
            assert_eq!(s.v[0].k.lage, Lage::Mark, "{name}");
            return;
        }
        s.v[0].ind.dir = delta.normalize();
        hall(s, knapp::WALK, 1);
        let traveller = &s.v[0];
        assert!(
            traveller.k.duns < 10. && traveller.hp > 0. && traveller.k.lage != Lage::Klattra,
            "{name} on the way to {to:?}: {:?}",
            traveller.k
        );
    }
    panic!("{name} blocked at {:?} on the way to {to:?}", s.v[0].k.pos);
}

#[test]
fn six_regional_freight_excursions_are_walkable_both_ways() {
    for (i, (lift, site)) in regional_lifts().iter().zip(deep_sites()).enumerate() {
        let mut s = Sim::ny(1);
        let nr = 31 + i as u8;
        let job = arbete(nr).unwrap();
        let camp = xz(site.camp);
        let goal = xz(site.landmark);
        let resident = befolkning(Cell::vid(0, site.camp))
            .into_iter()
            .find(|b| b.sort == Sort::Ledare && b.nr == u16::from(nr))
            .expect("local deep worker");

        s.lagg_till(spelare(lift.top, true));
        s.lagg_till(ny_bo(&s, &resident));
        let full = s.v[0].maxhp;
        hall(&mut s, knapp::ANVAND, 12);
        assert!(s.v[0].k.pos.distance(lift.bottom) < 0.05);
        assert_eq!(zon(0, s.v[0].k.pos), Zon::Fred);
        assert_eq!(s.v[0].maxhp, full);
        assert_eq!(s.spara_nu, [7]);

        walk(&mut s, camp, site.name);
        assert!(hiss(s.v[0].k.pos).is_none());
        hall(&mut s, knapp::ANVAND, 1);
        assert!(s.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
            TillKlient::Tal { vem, nyckel } if vem == job.servernamn() && nyckel == &format!("arbete_{nr}"))),
            "missing conversation at {}", site.name);
        assert!(
            s.op.iter()
                .any(|op| matches!(op, Op::Minne {id: 7, spar: Spar::Motte(n)} if *n == nr))
        );
        assert!(!s.op.iter().any(|op| matches!(
            op,
            Op::Minne {
                spar: Spar::DeepSite(_),
                ..
            }
        )));

        // Follow the shoulder around the old harbour obelisk. Visit the
        // landmark before accepting a job, then retrace the same path.
        let f = (goal - camp).normalize();
        // Easting has a crystal seam on the inside of its bend.
        let side = if site.name == "The Silent Span" {
            -4.
        } else {
            4.
        };
        let shoulder = camp + f.perp() * side;
        let first = shoulder + f * 5.;
        let last = shoulder + f * 25.;
        for waypoint in [first, last, goal] {
            walk(&mut s, waypoint, site.name);
        }
        assert_eq!(zon(0, s.v[0].k.pos), Zon::Under);
        assert!(s.v[0].maxhp < full);
        let remaining = s.v[0].hp;
        assert!(s.v[0].k.pos.distance(site.landmark) < 1.);
        for waypoint in [last, first, camp, xz(lift.bottom)] {
            walk(&mut s, waypoint, site.name);
        }
        assert!(tryckficka(s.v[0].k.pos));
        assert_eq!(s.v[0].maxhp, full);
        assert!(s.v[0].hp <= remaining);
        let discoveries: Vec<_> =
            s.op.iter()
                .filter_map(|op| match op {
                    Op::Minne {
                        id: 7,
                        spar: Spar::DeepSite(n),
                    } => Some(*n),
                    _ => None,
                })
                .collect();
        assert_eq!(discoveries, [i as u8], "{}", site.name);
        hall(&mut s, knapp::ANVAND, 12);
        assert!(s.v[0].k.pos.distance(lift.top) < 0.05);
        assert_eq!(s.v[0].sp.as_ref().unwrap().utepos, lift.top);
        assert_eq!(s.spara_nu, [7, 7]);
        assert!(!s.varld.gap_oppet.get());
        eprintln!(
            "{} to {} and back in {} ticks",
            lift.name, site.name, s.tick
        );
    }
}

#[test]
fn regional_deaths_cannot_skip_to_old_survey() {
    let mut s = Sim::ny(1);
    let mut wake = |point| {
        let mut e = spelare(point, true);
        let mut traveller = e.sp.take().unwrap();
        s.vakna(&mut e, &mut traveller);
        e.k.pos
    };
    for (lift, site) in regional_lifts().iter().zip(deep_sites()) {
        for p in [
            lift.bottom,
            site.camp,
            site.camp.lerp(site.landmark, 0.5),
            site.landmark,
        ] {
            assert_eq!(wake(p), lift.bottom, "{}", site.name);
        }
    }
    // The intake and the opposite shore belong to Ladles, even when
    // the traveller ventured beyond the ordinary lane recovery distance.
    for (across, along) in [(56., 10.), (89., 19.), (76., -29.)] {
        let q = karna::varld::inkwell::position(across, along);
        let point = vec3(q.x, karna::varld::hojd_under(q.x, q.y), q.y);
        assert_eq!(wake(point), regional_lifts()[4].bottom);
    }
    let old_survey = vec3(0., karna::varld::hojd_under(0., 0.), 0.);
    assert_eq!(wake(old_survey + Vec3::X * 50.), old_survey);
}
