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

pub(super) fn walk(s: &mut Sim, to: Vec2, name: &str) {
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
        for pillar in 0..4 { s.saml.vack(pillar); }
        assert!(s.saml.release(s.saml.cykel, i));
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
        assert!(s.saml.gap && s.saml.released == 1 << i);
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
    for q in karna::varld::green_lid::GLADE
        .into_iter()
        .chain(karna::varld::green_lid::RIDGE)
        .chain(karna::varld::green_lid::SALT_RUN)
    {
        let q = karna::varld::green_lid::position(q);
        let point = vec3(q.x, karna::varld::hojd_under(q.x, q.y), q.y);
        assert_eq!(wake(point), regional_lifts()[1].bottom);
    }
    for q in karna::varld::orchard_path() {
        let point = vec3(q.x, karna::varld::hojd_under(q.x, q.y), q.y);
        assert_eq!(wake(point), regional_lifts()[5].bottom);
    }
    let old_survey = vec3(0., karna::varld::hojd_under(0., 0.), 0.);
    assert_eq!(wake(old_survey + Vec3::X * 50.), old_survey);
}

#[test]
fn green_lid_walk_the_low_loop_and_collect_deadwood_above_the_caps() {
    use karna::data::Sak;
    use karna::varld::{
        Objekt,
        green_lid::{GLADE, RIDGE, position},
    };
    let site = deep_sites()[1];
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(site.landmark, true));
    let first_height = site.landmark.y;
    for q in GLADE {
        walk(&mut s, position(q), "low spore rack path");
    }

    // Return by the other side. Take the uphill fork and circle back
    // through the glade without accepting Merrin's job.
    for q in GLADE[3..].iter().rev() {
        walk(&mut s, position(*q), "lower fork");
    }
    for &q in RIDGE.iter().rev() {
        walk(&mut s, position(q), "uphill fork");
        if q != RIDGE[5] {
            continue;
        }
        let here = s.v[0].k.pos;
        assert!(here.y > first_height + 25.);
        let mut snag = None;
        s.varld.objekt_nara(here, 8., |o| {
            if o.sort == Objekt::Dod {
                snag = Some(*o)
            }
        });
        let snag = snag.expect("a standing dead root by the drying hearth");
        let approach = xz(snag.pos) + (xz(here) - xz(snag.pos)).normalize() * 1.1;
        walk(&mut s, approach, "dead root");
        let aim = xz(snag.pos) - xz(s.v[0].k.pos);
        s.v[0].ind.yaw = aim.x.atan2(aim.y);
        for _ in 0..4 {
            hall(&mut s, knapp::SLAG, 1);
            hall(&mut s, 0, HZ as usize);
            if s.borta.contains_key(&snag.id) {
                break;
            }
        }
        assert!(s.borta.contains_key(&snag.id), "missed the dead root");
        assert_eq!(s.borta.len(), 1);
        assert!(
            s.op.iter().any(
                |op| matches!(op, Op::Fynd {till:7,saker,..} if saker.contains(&(Sak::Tra,2)))
            )
        );
        walk(&mut s, position(q), "back to the hearth");
    }
    for q in GLADE[..3].iter().rev() {
        walk(&mut s, position(*q), "back to lamp road");
    }
    walk(&mut s, xz(site.landmark), "grove");
    assert_eq!(s.v[0].k.lage, Lage::Mark);
    eprintln!(
        "Green Lid lower and upper loops with deadwood in {} ticks",
        s.tick
    );
}

#[test]
fn green_lid_hearth_carries_an_open_wing_over_the_caps() {
    use karna::varld::{
        Objekt,
        green_lid::{GLADE, RIDGE, position},
    };
    for weather in [0., 12., 25., 35., 54.] {
        let mut s = Sim::ny(1);
        s.tid = weather;
        let at = position(RIDGE[5]);
        let start = vec3(at.x, s.varld.hojd(at.x, at.y, true), at.y);
        let mut fire = None;
        let mut crown = None;
        s.varld.objekt_nara(start, 55., |o| {
            if o.sort == Objekt::Lager && start.distance(o.pos) < 12. {
                fire = Some(o.pos);
            }
            if o.sort == Objekt::Svamptrad && o.s > 7. {
                crown = Some((o.pos, o.hinder().unwrap().y1));
            }
        });
        let fire = fire.expect("drying fire");
        let (cap, top) = crown.expect("mother cap");
        // Test the physical sight line to the drying fire. The canopy
        // hides it at the fork, but both high approaches reveal it.
        let visible = |q| {
            let at = position(q);
            let eye = vec3(at.x, s.varld.hojd(at.x, at.y, true) + 1.6, at.y);
            s.med(0, eye, |o| o.fri_sikt(eye, fire + Vec3::Y))
        };
        assert!(!visible(GLADE[2]), "early fire");
        assert!(visible(RIDGE[4]), "upper bend");
        assert!(visible(RIDGE[6]), "lower bend");
        s.lagg_till(spelare(start, true));
        walk(&mut s, xz(fire), "ledge fire");
        let mut clearance = f32::INFINITY;
        let mut peak = fire.y;
        let end = position(GLADE[2]);
        for _ in 0..HZ * 36 {
            let p = s.v[0].k.pos;
            let target = if peak < fire.y + 14. { xz(fire) } else { end };
            s.v[0].ind.dir = ((target - xz(p)) / 9.).clamp_length_max(1.);
            hall(&mut s, knapp::HOPP, 1);
            let b = &s.v[0].k;
            peak = peak.max(b.pos.y);
            if xz(b.pos).distance(xz(cap)) < 17.5 {
                clearance = clearance.min(b.pos.y - top);
            }
            if b.lage == Lage::Mark {
                break;
            }
        }
        let b = &s.v[0].k;
        eprintln!(
            "flight rise {:.1} m, cap clearance {:.1} m, touchdown {:?}, target {:?}, impact {:.1} m/s",
            peak - fire.y,
            clearance,
            b.pos,
            end,
            b.duns
        );
        assert!(peak > fire.y + 14. && clearance.is_finite() && clearance > 1.);
        assert_eq!(b.lage, Lage::Mark);
        assert!(xz(b.pos).distance(end) < 2. && b.duns < 4.);
    }
}

#[test]
fn long_cell_orchard_returns_to_white_pippin_both_ways() {
    use karna::varld::orchard_path;
    let lift = regional_lifts()[5];
    let site = deep_sites()[5];
    let mut s = Sim::ny(1);
    for pillar in 0..4 { s.saml.vack(pillar); }
    assert!(s.saml.release(s.saml.cykel, 5));
    s.lagg_till(spelare(lift.top, true));
    let full = s.v[0].maxhp;
    hall(&mut s, knapp::ANVAND, 12);
    assert!(s.v[0].k.pos.distance(lift.bottom) < 0.05);
    let camp = xz(site.camp);
    let goal = xz(site.landmark);
    let f = (goal - camp).normalize();
    let shoulder = camp + f.perp() * 4.;
    let first = shoulder + f * 5.;
    let last = shoulder + f * 25.;
    for q in [camp, first, last, goal] {
        walk(&mut s, q, site.name);
    }
    let path = orchard_path();
    let mut summit = site.landmark.y;
    for q in path.into_iter().chain([goal]).chain(path.into_iter().rev()) {
        walk(&mut s, q, site.name);
        let p = s.v[0].k.pos;
        summit = summit.max(p.y);
        assert_eq!(zon(0, p), Zon::Under);
        assert!(!tryckficka(p) && s.v[0].maxhp < full);
    }
    assert!(summit > site.landmark.y + 7.);
    let remaining = s.v[0].hp;
    for q in [last, first, camp, xz(lift.bottom)] {
        walk(&mut s, q, site.name);
    }
    assert!(tryckficka(s.v[0].k.pos));
    assert_eq!(s.v[0].maxhp, full);
    assert!(s.v[0].hp <= remaining);
    hall(&mut s, knapp::ANVAND, 12);
    assert!(s.v[0].k.pos.distance(lift.top) < 0.05);
    eprintln!(
        "Long Cell orchard from White Pippin, both ways in {} ticks, rise {:.1} m",
        s.tick,
        summit - site.landmark.y
    );
}

#[test]
fn buried_mill_upper_yard_and_dry_race_join_the_old_lamp_road() {
    use karna::varld::buried_mill::{RACE, RIM, position};
    let site = deep_sites()[3];
    let lift = regional_lifts()[3];
    let mut s = Sim::ny(1);
    for pillar in 0..4 { s.saml.vack(pillar); }
    assert!(s.saml.release(s.saml.cykel, 3));
    s.lagg_till(spelare(lift.top, true));
    let full = s.v[0].maxhp;
    hall(&mut s, knapp::ANVAND, 12);
    assert!(s.v[0].k.pos.distance(lift.bottom) < 0.05);
    let camp = xz(site.camp);
    let goal = xz(site.landmark);
    let f = (goal - camp).normalize();
    let shoulder = camp + f.perp() * 4.;
    let first = shoulder + f * 5.;
    let last = shoulder + f * 25.;
    for q in [camp, first, last, goal] {
        walk(&mut s, q, site.name);
    }
    for q in RIM.into_iter().chain(RIM.into_iter().rev()) {
        walk(&mut s, position(q), "Buried Mill upper yard");
        let p = s.v[0].k.pos;
        assert_eq!(zon(0, p), Zon::Under);
        assert!(s.v[0].maxhp < full && !tryckficka(p));
    }
    for q in RIM[..3].iter().copied()
        .chain(RACE).chain(RIM[8..].iter().copied()) {
        walk(&mut s, position(q), "Buried Mill dry race");
    }
    for q in [goal, last, first, camp, xz(lift.bottom)] {
        walk(&mut s, q, "old lamp road");
    }
    assert!(tryckficka(s.v[0].k.pos));
    assert_eq!(s.v[0].maxhp, full);
    assert!(s.v[0].hp > 0.0);
    hall(&mut s, knapp::ANVAND, 12);
    assert!(s.v[0].k.pos.distance(lift.top) < 0.05);
}

#[test]
fn west_mill_roads_reach_both_workers_and_return_to_the_lamp_road() {
    use karna::varld::buried_mill::{WEST_LOWER, WEST_RIM, WEST_TERRACE, position};
    let gate = deep_sites()[3].landmark;
    for (number, first, last, branch) in [
        (45u8, 2, 10, &WEST_LOWER[..]),
        (46u8, 4, 8, &WEST_TERRACE[..]),
    ] {
        let job = arbete(number).unwrap();
        let resident = befolkning(Cell::vid(0, job.pos))
            .into_iter()
            .find(|b| b.sort == Sort::Ledare && b.nr == u16::from(number))
            .expect("mill worker in their own cell");
        let mut s = Sim::ny(1);
        s.lagg_till(spelare(gate, true));
        s.lagg_till(ny_bo(&s, &resident));
        for &q in WEST_RIM[..first].iter().chain(&branch[..=2]) {
            walk(&mut s, position(q), "mill approach");
        }
        let stop = xz(job.pos);
        let side = (position(branch[2]) - stop).normalize();
        walk(&mut s, stop + side * 1.55, "western mill worker");
        hall(&mut s, knapp::ANVAND, 1);
        assert!(s.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
            TillKlient::Tal { vem, nyckel } if vem == job.servernamn() && nyckel == &format!("arbete_{number}"))),
            "missing conversation at {}", job.servernamn());
        for &q in branch[2..].iter().chain(&WEST_RIM[last+1..]).chain(WEST_RIM.iter().rev()) {
            walk(&mut s, position(q), "mill return");
            assert_eq!(zon(0, s.v[0].k.pos), Zon::Under);
        }
        walk(&mut s, xz(gate), "mill lamp road");
        assert!(s.v[0].hp > 0.);
    }
}

#[test]
fn green_lid_salt_run_loops_past_the_seam_and_two_grazing_copperjaws() {
    use karna::varld::green_lid::{CROWN_WALK, HERD, LAMP_KEEPER, SALT_RUN, pen_floor, position};
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(pen_floor(CROWN_WALK[5]), true));
    let high = s.v[0].k.pos.y;
    for q in SALT_RUN {
        walk(&mut s, position(q), "salt run");
        if q == SALT_RUN[5] {
            assert!(high > s.v[0].k.pos.y + 15.);
            // Check the whole seven-metre wandering square, including the
            // corners, rather than only testing the home vertex.
            for home in [LAMP_KEEPER, HERD[0], HERD[1]] {
                let p = pen_floor(home);
                let mut residents = befolkning(Cell::vid(0, p)).into_iter()
                    .filter(|b| b.pos.distance(p) < 0.3);
                let b = residents.next().expect("missing salt meadow resident");
                assert!(residents.next().is_none());
                for x in -7..=7 {
                    for z in -7..=7 {
                        let spot = p + vec3(x as f32, 0., z as f32);
                        assert!(s.varld.normal(spot.x, spot.z, true).y > 0.88, "steep at {spot}");
                        s.varld.objekt_nara(spot, 6., |o| {
                            if let Some(h) = o.hinder() {
                                assert!(h.avst(spot.x, spot.z).0 > b.sort.def().r + 0.3,
                                    "obstacle {:?} at {} near {spot}", o.sort, o.pos);
                            }
                        });
                    }
                }
                if home == LAMP_KEEPER {
                    assert_eq!(b.sort, Sort::Folk);
                    let keeper = ny_bo(&s, &b);
                    assert_eq!(keeper.stat.namn, "Hobb Flint");
                    let stop = xz(p) + (xz(s.v[0].k.pos) - xz(p)).normalize() * 1.5;
                    walk(&mut s, stop, "keeper");
                    s.lagg_till(keeper);
                    hall(&mut s, knapp::ANVAND, 1);
                    assert!(s.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
                        TillKlient::Tal { vem, nyckel } if vem == "Hobb Flint" && nyckel == "lid_salt"
                    )));
                    walk(&mut s, position(q), "return from keeper");
                } else {
                    assert_eq!(b.sort, Sort::Stenbagge);
                }
            }
        }
    }
    walk(&mut s, position(CROWN_WALK[6]), "high road");
    walk(&mut s, position(CROWN_WALK[5]), "upper fork");
}
