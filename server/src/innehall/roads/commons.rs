//! Two neighbours walk the inner street, a drover works the outer end.
//! Reserve consecutive pairs after all older road IDs and name slots.
use super::*;

#[cfg(test)]
mod survey;

const STREET: usize = 3760;
const HOME: usize = 3784;
const TRACK: usize = 3800;
pub(super) const FOLD: usize = 3820;
const OUTCROP: usize = 3840;
pub(super) const SALT_STEPS: usize = 3860;
pub(super) const HIGH_MOOR: usize = 3870;
pub(super) const GRAFT: usize = 3880;
// Sites surveyed behind the halls in the ward's local axes. Beamers look
// down from the ice and glass ridges, Bellowers stay on the low banks.
const BEATS: [(f32,f32); 12] = [
    // The Whale Steps pair patrol beyond the High Moor tower, clear of the sledge road.
    (-120.,-164.), (128.,-46.), (157.,-78.), (84.,-125.),
    (-161.,-115.), (128.,-46.), (-161.,-59.), (-108.,-87.),
    (68.,-166.), (-128.,-43.), (-108.,-87.), (155.,-137.),
];
const TRACK_END: usize = TRACK + 12;

pub(super) fn extend(a: &mut Atlas) {
    // A short shift at the outer gate and a messenger on the Common
    // side. Keep the starter tools and the central fire clear.
    for (i, district) in [6, 9, 0, 3].into_iter().enumerate() {
        let home = by(i);
        let outward = home.normalize();
        // Brindlewick's spit and Reedle's terraces are full of houses. Their gates stand further out.
        let gate = if i % 2 == 1 { 60. } else { 37. };
        a.stop(HOME + 2 * i, home + outward * gate, outward, district, Work::Market);
        a.stop(HOME + 2 * i + 1, home - outward * 44., -outward, district, Work::Runner);
    }
    let moor = &wards::all()[0];
    for (j, (x,z,along,work)) in [
        (-104., -43., moor.back, Work::Market),
        (-104., 34., moor.back, Work::Market),
        (-143., 12., moor.back, Work::Pair),
        (-70., 12., moor.back, Work::Grazing),
    ].into_iter().enumerate() {
        a.stop(HIGH_MOOR + j, flat(moor.point(x,z)), along, 0, work);
    }
    let salt = &wards::all()[3];
    for (j, (x,z,along,work)) in [
        (-96., 0., salt.back, Work::Market),
        (-96., -58., salt.right, Work::Market),
        (-96., 68., salt.right, Work::Pair),
        (-137., -5., salt.back, Work::Grazing),
    ].into_iter().enumerate() {
        a.stop(SALT_STEPS + j, flat(salt.point(x,z)), along, 3, work);
    }
    let pear = &wards::all()[8];
    for (j, (x,z,along,work)) in [
        (98., 15., pear.back, Work::Market),
        (98., -25., pear.back, Work::Pair),
        (136., 9., pear.back, Work::Grazing),
    ].into_iter().enumerate() {
        a.stop(GRAFT + j, flat(pear.point(x,z)), along, 8, work);
    }
    for ward in wards::all() {
        let i = ward.index;
        a.stop(FOLD + i, flat(ward.yard()), ward.right, i, Work::Fold);
        let (x,z) = BEATS[i];
        a.stop(OUTCROP + i, flat(ward.point(x,z)), ward.back, i, Work::Hunt);
        let centre = flat(ward.point(0., 0.));
        let approach = flat(ward.point(0., 32.));
        let along = approach - centre;
        a.stop(STREET + 2 * i, centre, along, i, Work::Market);
        a.stop(STREET + 2 * i + 1, approach, along, i, Work::Pair);

        // Across the port, inland of the first workplace. Leave the
        // district, the harbour and the whole spoke clear of ambushes.
        let town = YTTRE[i];
        let leg = town.mal(0) - town.mitt;
        let side = if i % 2 == 0 { -1. } else { 1. };
        let hide = town.mitt + leg * 0.46 + leg.normalize().perp() * side * 111.;
        if a.sites.values().all(|s| s.anchor.distance_squared(hide) > 48. * 48.) {
            a.stop(TRACK + i, hide, leg, i, Work::Hunt);
        }
    }
}

pub(super) fn graft(key: usize) -> bool {
    (GRAFT..GRAFT + 3).contains(&key)
}

pub(super) fn high_moor(key: usize) -> bool {
    (HIGH_MOOR..HIGH_MOOR + 4).contains(&key)
}

pub(super) fn salt_steps(key: usize) -> bool {
    (SALT_STEPS..SALT_STEPS + 4).contains(&key)
}

pub(super) fn street(key: usize) -> bool {
    (STREET..HOME).contains(&key)
}

pub(super) fn hunts(key: usize) -> bool {
    (TRACK..TRACK_END).contains(&key) || (OUTCROP..OUTCROP + BEATS.len()).contains(&key)
}

pub(super) fn speaker(key: usize, slot: u64) -> Option<(usize, usize)> {
    if !(STREET..HOME + 8).contains(&key) {
        return None;
    }
    let post = key - STREET;
    let role = match (post % 2, slot) {
        (0, 0) => 0,
        (0, 1) => 1,
        (1, 0) => 2,
        _ => return None,
    };
    Some((post / 2, role))
}

// Apply to ordinary random encounters, the old coastal packs and the
// wilderness cache alike. A survey may have picked an old hunting ground
// before the new street was cut through it.
pub(in crate::innehall) fn keep_streets_safe(c: Cell, homes: &mut Vec<Bo>) {
    let middle = vec2(c.x as f32 + 0.5, c.z as f32 + 0.5) * CELL;
    homes.retain(|b| b.sort.def().lag != Lag::Kvav || (!wards::salt_quarter_contains(flat(b.pos)) && !wards::moor_contains(flat(b.pos)) && !wards::graft_contains(flat(b.pos))));
    for ward in wards::all() {
        let centre = ward.centre;
        if centre.distance_squared(middle) < (156. + CELL).powi(2) {
            homes.retain(|b| b.sort.def().lag != Lag::Kvav
                || (flat(b.pos).distance_squared(centre) >= 100. * 100.
                    && flat(b.pos).distance_squared(flat(ward.yard())) > 45. * 45.));
        }
    }
}

#[test]
fn commons_speak_to_the_visitor_and_leave_room_for_the_herd() {
    use crate::{ipc::Op, sim::Sp};
    use karna::{kropp::knapp, proto::TillKlient};
    use std::collections::HashSet;
    let mut heard = HashSet::new();
    let mut herd = HashSet::new();
    for ward in wards::all() {
        let centre = ward.point(0., 0.);
        let cell = Cell::vid(0, centre);
        let mut speakers = 0;
        let mut mounts = 0;
        let mut present = HashSet::new();
        for x in cell.x - 2..=cell.x + 2 {
            for z in cell.z - 2..=cell.z + 2 {
                for b in befolkning(Cell { x, z, ..cell }) {
                    if b.sort.def().lag == Lag::Kvav {
                        assert!(flat(centre).distance(flat(b.pos)) >= 100., "{}", ward.name);
                    }
                    if b.id & !0xffff != ROAD {
                        continue;
                    }
                    let key = (b.id as usize & 0xffff) >> 4;
                    if !street(key) || (key - STREET) / 2 != ward.index {
                        continue;
                    }
                    assert!(present.insert(b.id));
                    let mut sim = Sim::ny(1);
                    let actor = ny_bo(&sim, &b);
                    let path = patrol(&actor).unwrap();
                    assert!(path.start.distance(path.end) >= 2.99);
                    assert_eq!(Cell::vid(0, path.start), Cell::vid(0, path.end));
                    if b.sort != Folk {
                        assert!(b.sort.def().rid.is_some_and(|r| r.tam));
                        assert!(casting_voice(b.id, None).is_none());
                        mounts += 1;
                        herd.insert(b.sort);
                        continue;
                    }
                    let (name, voice) = casting_voice(b.id, None).unwrap();
                    assert_eq!(actor.stat.namn, name);
                    assert!(heard.insert(voice));
                    speakers += 1;
                    let mut visitor = Varelse::ny(7, Spelare, 0, actor.k.pos + Vec3::X);
                    visitor.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                    visitor.nystat(sim.tid);
                    visitor.ind.knappar = knapp::ANVAND;
                    sim.lagg_till(visitor);
                    sim.lagg_till(actor);
                    sim.steg();
                    assert!(sim.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
                        TillKlient::Tal { vem, nyckel } if vem == &name && nyckel == voice
                    )), "{voice}");
                    assert!(!sim.op.iter().any(|op| matches!(op, Op::Minne { .. })));
                }
            }
        }
        assert_eq!((speakers, mounts), (3, 1), "{}", ward.name);
    }
    assert_eq!(heard.len(), 36);
    assert_eq!(herd.len(), 4);
}

#[test]
fn off_road_hunters_leave_the_verge_clear_and_resume_their_beats() {
    let sim = Sim::ny(1);
    let mut packs = 0;
    for site in atlas().sites.values().filter(|s| hunts(s.key)) {
        if site.rounds().is_empty() {
            continue;
        }
        packs += 1;
        for &(slot, path) in site.rounds() {
            let id = ROAD | (site.key as u64) << 4 | slot as u64;
            let home = befolkning(Cell::vid(0, path.start))
                .into_iter().find(|b| b.id == id).unwrap();
            let hunter = ny_bo(&sim, &home);
            assert_eq!(hunter.sort.def().lag, Lag::Kvav);
            assert!(patrol(&hunter).is_some());
            for n in 0..=20 {
                let p = path.start.lerp(path.end, n as f32 * 0.05);
                assert!(vag_avst(flat(p)) > 58.);
                assert_eq!(zon(0, p), Zon::Ytan);
            }
        }
    }
    assert!(packs >= 2, "{packs} open hunting grounds");
}

#[test]
fn starting_villages_have_an_open_square_and_two_different_rounds() {
    let mut keys = std::collections::HashSet::new();
    for i in 0..4 {
        let home = by(i);
        for post in 0..2 {
            let key = HOME + 2 * i + post;
            let paths = atlas().sites[&key].rounds();
            assert_eq!(paths.len(), 2 - post, "village {i}, post {post}");
            for &(slot, path) in paths {
                let id = ROAD | (key as u64) << 4 | slot as u64;
                assert_eq!(path.sort, Folk);
                let (_, line) = casting_voice(id, None).unwrap();
                assert!(keys.insert(line));
                assert!(path.nearest(home).distance(home) > 20.);
                assert_eq!(zon(0, path.start), Zon::Fred);
                let cell = Cell::vid(0, path.start);
                assert!(befolkning(cell).into_iter().any(|b| b.id == id));
                assert!(!befolkning(Cell { under: true, ..cell }).into_iter().any(|b| b.id == id));
            }
        }
    }
    assert_eq!(keys.len(), 12);
}

#[test]
fn every_yard_has_a_speaker_and_local_grazers_on_separate_rounds() {
    use std::collections::HashSet;
    let mut names = HashSet::new();
    let mut misses = Vec::new();
    for w in wards::all() {
        let d = wards::district(w.index);
        let key = FOLD + w.index;
        let site = &atlas().sites[&key];
        let pack = &atlas().sites[&(OUTCROP+w.index)];
        assert!(pack.rounds().len() >= 2, "{}",w.name);
        for &(slot,r) in pack.rounds() {
            let hunter = ROAD | ((OUTCROP + w.index) as u64) << 4 | slot as u64;
            let c = Cell::vid(0, r.start);
            let residents = befolkning(c);
            let b = residents.iter().find(|b|b.id==hunter).unwrap();
            assert_eq!(b.sort.def().lag,Lag::Kvav);
            assert!(r.nearest(flat(w.yard())).distance(flat(w.yard())) > 110.);
            assert!(r.nearest(w.centre).distance(w.centre) > 100.);
            for step in 0..=20 {
                let p = flat(r.start.lerp(r.end, step as f32 * 0.05));
                assert!(!wards::moor_contains(p) && !wards::salt_quarter_contains(p),
                    "{} patrol crossed a protected street at {p:?}", w.name);
            }
            println!("{} {:?} patrol from {:?}", w.name, r.sort, r.start);
        }
        if site.rounds().len() != 3 { misses.push(d.yard); }
        for &(slot,r) in site.rounds() {
            let id = ROAD | (key as u64) << 4 | slot as u64;
            let c = Cell::vid(0, r.start);
            let residents = befolkning(c);
            assert_eq!(residents.iter().filter(|b| b.id==id).count(),1);
            let b = residents.iter().find(|b|b.id==id).unwrap();
            assert!(b.folk.is_none());
            if slot == 0 {
                assert_eq!(b.sort,Folk);
                let (name,key)=casting_voice(id,None).unwrap();
                assert!(names.insert(name));
                assert_eq!(key,d.saying);
                assert!(include_str!("../../../../spel/skript/text.gd").contains(&format!(r#""{key}":"#)));
            } else {
                assert_eq!(b.sort,d.mount);
                assert!(b.sort.def().rid.unwrap().tam);
            }
            for p in [r.start,r.end] {
                assert!(w.screen().avst(p.x,p.z).0 > b.sort.def().r+0.5);
            }
        }
    }
    assert!(misses.is_empty(),"Missing yard routes: {misses:?}");
    assert_eq!(names.len(),YTTRE.len());
}
