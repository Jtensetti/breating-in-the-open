//! Whole routes with the standard wing. The only control inputs are movement
//! and jump, rounded as they are on the wire. One body and clock survive every
//! approach, walk across the island, rest and return flight.
use super::{FLYGLEDER, OAR, REDERIER, bryggbrunn, fot, prov::landning, strandradie, vindbrunn};
use crate::instans::Rum;
use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, knapp, steg};
use crate::proto::{avkvantisera, kvantisera};
use crate::varld::{ANDETAG, START, Varld, andning, vind};
use crate::{DT, HZ, Vec2, Vec3, vec2, vec3};

fn xz(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}

#[derive(Default)]
struct Stats {
    legs: usize,
    horizontal: f64,
    waiting: u32,
    airborne: u32,
    downhill: usize,
    reused: usize,
    min_stamina: f32,
    impact: f32,
}

struct Journey {
    world: Varld,
    body: Kropp,
    ticks: u32,
    stats: Stats,
}

impl Journey {
    fn new() -> Self {
        Self {
            world: Varld::ny(),
            body: Kropp {
                pos: START,
                ork: MANNISKA.maxork,
                ..Default::default()
            },
            ticks: 0,
            stats: Stats {
                min_stamina: MANNISKA.maxork,
                ..Default::default()
            },
        }
    }

    fn environment(&self) -> Omgivning<'_> {
        Omgivning {
            varld: &self.world,
            rum: &Rum::Varld,
            tid: 45. + self.ticks as f64 / HZ as f64,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        }
    }

    fn step(&mut self, dir: Vec2, jump: bool) {
        self.drive(dir, if jump { knapp::HOPP } else { 0 });
    }

    fn drive(&mut self, dir: Vec2, buttons: u16) {
        let input = Indata {
            dir: dir.clamp_length_max(1.),
            knappar: buttons,
            ..Default::default()
        };
        let input = avkvantisera(&kvantisera(&input));
        let mut next = self.body;
        steg(&mut next, &MANNISKA, &input, &self.environment(), false, DT);
        self.stats.horizontal += xz(next.pos).distance(xz(self.body.pos)) as f64;
        self.stats.min_stamina = self.stats.min_stamina.min(next.ork);
        self.stats.impact = self.stats.impact.max(next.duns);
        assert!(next.duns < 10., "hard landing {next:?}");
        assert!(next.ork > 0., "exhausted {next:?}");
        self.body = next;
        self.ticks += 1;
    }

    fn walk(&mut self, island: usize, target: Vec3) {
        // The Downs have a 153 m approach between the village and the lip.
        let seconds = if island == super::downs::DOWNS { 70 } else { 33 };
        for _ in 0..seconds * HZ {
            let d = xz(target) - xz(self.body.pos);
            if d.length() < 0.2 && self.body.vel.length() < 0.1 {
                return;
            }
            self.step(d, false);
            assert_eq!(fot(self.body.pos).map(|p| p.0), Some(island));
        }
        panic!(
            "island {island}: cannot reach {target} from {:?}",
            self.body
        );
    }

    fn hike(&mut self, island: usize, target: Vec3) {
        for _ in 0..40 * HZ {
            let d = xz(target) - xz(self.body.pos);
            if d.length() < 0.1 && self.body.vel.length() < 0.1 && self.body.lage == Lage::Mark {
                return;
            }
            self.drive(d, knapp::WALK);
            assert_eq!(fot(self.body.pos).map(|p| p.0), Some(island));
            assert_ne!(
                self.body.lage,
                Lage::Klattra,
                "unexpected climb at {:?}",
                self.body.pos
            );
        }
        panic!("blocked on way to {target} at {:?}", self.body);
    }

    fn prepare(&mut self, island: usize, target: Vec3) -> f32 {
        let vent = vindbrunn(island).unwrap();
        if island == 11 {
            // Walk around Little Kettle's hut instead of climbing over its roof.
            let (x, z, y, _) = OAR[island];
            self.walk(island, vec3(x, y, z));
        }
        // The clear southern path lets us glide straight off the lip when
        // the next stop lies far enough below us, even during a lull.
        let (x, z, y, _) = OAR[island];
        let lip = vec3(x, y, z + strandradie(island, Vec2::Y) - 2.);
        let approach_height = |p| target.y + 16. + 0.23 * xz(p).distance(xz(target));
        let downhill =
            approach_height(lip) < y && (xz(target) - xz(lip)).normalize_or_zero().y > 0.45;
        let launch = if downhill { lip } else { vent };
        self.walk(island, launch);
        // Allow 12 m/s of net climb plus a second to open the wing and build speed.
        let approach = approach_height(vent);
        let climb = (approach - vent.y).max(13.);
        let needed = 1. + f64::from(climb) / 12.;
        for _ in 0..66 * HZ {
            self.step(Vec2::ZERO, false);
            self.stats.waiting += 1;
            let time = self.environment().tid;
            assert_eq!(self.body.lage, Lage::Mark);
            assert!(self.body.pos.distance(launch) < 0.5);
            if self.body.ork < MANNISKA.maxork {
                continue;
            }
            if downhill {
                self.stats.downhill += 1;
                return self.body.pos.y;
            }
            // Stay inside the strong part of the current wave or wait for
            // the next one. No skipping ticks or replacing weather.
            if andning(time) == 1. && time.rem_euclid(ANDETAG) + needed < 22. {
                assert!(self.environment().uppvind(self.body.pos) > 14.);
                if andning(time - 1. / HZ as f64) == 1. {
                    self.stats.reused += 1;
                }
                return vent.y + climb;
            }
        }
        panic!("no launch window on island {island}");
    }

    fn fly(&mut self, from: usize, to: usize, miss: Option<usize>) {
        let mut target = miss.map_or_else(
            || landning(to),
            |i| {
                let (x, z, y, _) = OAR[i];
                vec3(x + strandradie(i, Vec2::X) + 3., y - 5., z)
            },
        );
        let top = self.prepare(from, target);
        let start = self.body.pos;
        let mut rising = start.y < top;
        let mut diverted = false;
        for _ in 0..45 * HZ {
            let p = self.body.pos;
            if p.y >= top {
                rising = false;
            }
            if let Some(i) = miss
                && !rising
                && !diverted
                && p.y <= target.y
            {
                let (x, z, y, _) = OAR[i];
                let offset = xz(p) - vec2(x, z);
                let clearance = offset.length() - strandradie(i, offset);
                assert!(clearance > 0. && clearance < 5.);
                assert!(fot(p).is_none() && self.environment().mark(p) < p.y - 100.);
                assert_eq!(self.body.lage, Lage::Glid);
                println!(
                    "Missed {i} by {clearance:.2} m, {:.2} m below the lip at {p}, stamina {:.2}",
                    y - p.y,
                    self.body.ork
                );
                diverted = true;
                target = landning(to);
            }
            let d = xz(if rising { start } else { target }) - xz(p);
            let fold = !rising && d.length() < 5. && p.y > target.y + 17.;
            let drift = if fold {
                Vec2::ZERO
            } else {
                vind(p, self.environment().tid) * (2. / crate::kropp::WING)
            };
            self.step(d * 0.36 - drift, !fold);
            self.stats.airborne += 1;
            if self.body.lage == Lage::Mark {
                assert_eq!(miss.is_some(), diverted);
                assert_eq!(
                    fot(self.body.pos).map(|p| p.0),
                    Some(to),
                    "{from} to {to}: {:?}",
                    self.body
                );
                assert!(
                    self.body.pos.distance(target) < 2.,
                    "{from} to {to}: {:?}",
                    self.body
                );
                // A quiet grate still counts as a grate. Land outside its
                // five-metre column even when the wind has stopped.
                for vent in [vindbrunn(to), bryggbrunn(to)].into_iter().flatten() {
                    assert!(xz(self.body.pos).distance(xz(vent)) > 5., "on vent at {to}");
                }
                assert_eq!(self.environment().uppvind(self.body.pos + Vec3::Y), 0.);
                self.stats.legs += 1;
                return;
            }
            assert!(
                matches!(self.body.lage, Lage::Luft | Lage::Glid),
                "{from} to {to}: {:?}",
                self.body
            );
        }
        panic!("failed to reach {to} from {from}: {:?}", self.body);
    }

    fn home(&mut self, name: &str, begin: u32, legs: usize) {
        self.walk(0, START);
        assert!(self.body.pos.distance(START) < 0.6);
        assert_eq!(self.body.lage, Lage::Mark);
        let s = &self.stats;
        assert_eq!(s.legs, legs);
        let seconds = |ticks| ticks as f64 / HZ as f64;
        println!(
            "{name}: {legs} legs, {:.2} m horizontal, {:.2} s total, {:.2} s airborne, {:.2} s waiting, {} downhill, {} in an active wave, min stamina {:.2}, worst impact {:.2} m/s",
            s.horizontal,
            seconds(self.ticks - begin),
            seconds(s.airborne),
            seconds(s.waiting),
            s.downhill,
            s.reused,
            s.min_stamina,
            s.impact
        );
    }
}

#[test]
fn twelve_harbour_round_trips_with_one_traveller() {
    let mut pilot = Journey::new();
    let mut branches = std::collections::BTreeSet::new();
    for i in [0, 3, 6, 9, 1, 2, 4, 5, 7, 8, 10, 11] {
        let route = FLYGLEDER[i];
        let begin = pilot.ticks;
        pilot.stats = Stats {
            min_stamina: pilot.body.ork,
            ..Default::default()
        };
        assert_eq!(route[0], 0);
        assert!(route.len() >= 18);
        branches.insert(route[1]);
        for w in route.windows(2) {
            pilot.fly(w[0], w[1], None);
        }
        for w in route.windows(2).rev() {
            pilot.fly(w[1], w[0], None);
        }
        pilot.home(REDERIER[i], begin, (route.len() - 1) * 2);
    }
    assert!(branches.len() >= 4);
}

#[test]
fn miss_high_island_divert_to_lower_neighbour_and_carry_on() {
    let mut pilot = Journey::new();
    let route = &FLYGLEDER[0][..7];
    for w in route[..4].windows(2) {
        pilot.fly(w[0], w[1], None);
    }
    pilot.fly(14, 17, Some(16));
    pilot.fly(17, 18, None);
    for w in route.windows(2).rev() {
        pilot.fly(w[1], w[0], None);
    }
    pilot.home("Diversion", 0, 11);
}

#[test]
fn old_wick_to_the_shepherds_west_pass_and_back() {
    use super::downs::{DOWNS, DROVE, WICK};
    use crate::varld::{Objekt, o_relief, strandradie};

    let mut pilot = Journey::new();
    let (x, z, y, _) = OAR[DOWNS];
    let span = |i| strandradie(i, Vec2::X) + strandradie(i, -Vec2::X);
    assert!(span(WICK) < 25. && span(DOWNS) > 370.);
    assert!(o_relief(DOWNS, vec2(-71., -47.)) > 28.);
    let mut tower = 0;
    let (wx, wz, wy, wr) = OAR[WICK];
    pilot.world.objekt_nara(vec3(wx, wy, wz), wr, |obj| {
        if super::super::sky_houses::is_house(obj) {
            assert_eq!(obj.sort, Objekt::Torn);
            tower += 1;
        }
    });
    assert_eq!(tower, 1);

    // Begin at the existing connection. Every movement after this uses
    // quantised player controls, including landing and crossing the brook.
    pilot.body.pos = landning(147);
    pilot.fly(147, WICK, None);
    pilot.fly(WICK, DOWNS, None);
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(DOWNS, q), z + q.y);
    for &q in DROVE[..=3]
        .iter()
        .rev()
        .chain(DROVE.iter().skip(1))
        .chain(DROVE[3..6].iter().rev())
    {
        pilot.walk(DOWNS, at(q));
        assert_eq!(pilot.body.lage, Lage::Mark);
    }
    pilot.fly(DOWNS, WICK, None);
    pilot.fly(WICK, 147, None);
    assert_eq!(pilot.stats.legs, 4);
}

#[test]
fn drovers_cross_the_lee_shelf_and_enter_the_lit_pen() {
    use super::downs::{DOWNS, DROVE, LAMPLIGHT, PEN};
    use crate::varld::{o_relief, sky_houses::FLOOR};

    let mut pilot = Journey::new();
    let (x, z, y, _) = OAR[DOWNS];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(DOWNS, q), z + q.y);
    pilot.body.pos = landning(DOWNS);
    for &q in DROVE[..=3].iter().rev() {
        pilot.walk(DOWNS, at(q));
    }
    for q in LAMPLIGHT {
        pilot.hike(DOWNS, at(q));
        if q == LAMPLIGHT[4] {
            let door = PEN - PEN.normalize() * 4.;
            pilot.hike(DOWNS, at(door));
            pilot.hike(DOWNS, at(PEN));
            assert!((pilot.body.pos.y - at(PEN).y - FLOOR).abs() < 0.02);
            pilot.hike(DOWNS, at(door));
            pilot.hike(DOWNS, at(q));
        }
    }
    pilot.walk(DOWNS, at(DROVE[3]));
}

#[test]
fn last_fold_over_the_springhead_and_back_by_the_bridge() {
    use super::downs::{DOWNS, DROVE, FIREWOOD, FOLD, HEARTH, REFUGE};
    use crate::data::Sak;
    use crate::kemi::Mark;
    use crate::varld::{Objekt, o_relief, sky_houses::FLOOR};

    let mut pilot = Journey::new();
    let (x, z, y, _) = OAR[DOWNS];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(DOWNS, q), z + q.y);
    pilot.body.pos = landning(DOWNS);
    pilot.walk(DOWNS, at(DROVE[3]));
    pilot.hike(DOWNS, at(FOLD[0]));
    let start = pilot.stats.horizontal;
    // The crag hides the roof until the traveller rounds its shoulder.
    let roof = at(REFUGE) + Vec3::Y * 4.;
    assert!(!pilot.environment().fri_sikt(pilot.body.pos + Vec3::Y * 1.6, roof));
    for &q in &FOLD[1..=4] {
        pilot.hike(DOWNS, at(q));
    }
    assert!(pilot.environment().fri_sikt(pilot.body.pos + Vec3::Y * 1.6, roof));
    let apron = REFUGE - REFUGE.normalize() * 4.;
    pilot.hike(DOWNS, at(apron));
    pilot.hike(DOWNS, at(REFUGE));
    assert!((pilot.body.pos.y - y - 10. - FLOOR * 1.05).abs() < 0.01);
    pilot.hike(DOWNS, at(apron));
    pilot.hike(DOWNS, at(FOLD[4]));

    // Step into the gap in the ring, then reach the split log on foot.
    pilot.hike(DOWNS, at(FOLD[5]));
    pilot.hike(DOWNS, at(HEARTH + Vec2::Y * 1.2));
    assert_eq!(pilot.environment().marktyp(pilot.body.pos), Mark::Sten);
    for offset in [Vec2::ZERO, Vec2::X, -Vec2::X, Vec2::Y, -Vec2::Y] {
        assert_eq!(pilot.environment().marktyp(at(HEARTH + offset * 2.5)), Mark::Sten);
    }
    assert!(pilot.environment().uppvind(pilot.body.pos + Vec3::Y) > 6.);
    pilot.hike(DOWNS, at(FOLD[5]));
    pilot.hike(DOWNS, at(FIREWOOD + Vec2::Y * 1.6));
    let mut timber = None;
    pilot.world.objekt_nara(pilot.body.pos, 2., |obj| {
        if obj.sort == Objekt::Windfall && obj.pos.distance(pilot.body.pos) < 2. {
            timber = obj.ger();
        }
    });
    assert_eq!(timber, Some(Sak::Tra));
    for &q in &FOLD[6..] {
        pilot.hike(DOWNS, at(q));
    }
    assert!(pilot.stats.horizontal - start > 200.);
    pilot.hike(DOWNS, at(FOLD[0]));
    // Repeat uphill from the other bank with the same body and stamina.
    pilot.hike(DOWNS, at(DROVE[5]));
    assert!(pilot.stats.impact < 5.);
}

#[test]
fn cloth_courier_round_trip_from_the_downs_to_the_three_yards() {
    use super::{downs::DOWNS, loom::{CLOTH, EAST, GATE, LOOM, PRESS, RETURN}};
    use crate::varld::{o_relief, sky_houses::FLOOR};
    let mut pilot = Journey::new();
    pilot.body.pos = landning(DOWNS);
    pilot.fly(DOWNS, GATE, None);
    pilot.fly(GATE, LOOM, None);
    let (x,z,y,_) = OAR[LOOM];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(LOOM,q), z + q.y);
    let start = pilot.stats.horizontal;
    // The main press stands at the end of the western cart track.
    // Enter its real doorway, walk back out, then take the other fork.
    for q in [vec2(12., 76.), vec2(5., 23.)].iter().chain(PRESS.iter()) {
        pilot.walk(LOOM, at(*q));
    }
    let forge = vec2(-235.,11.);
    pilot.walk(LOOM, at(forge));
    assert!((pilot.body.pos.y - at(forge).y - FLOOR * 1.2).abs() < 0.01);
    for &q in PRESS.iter().rev()
        .chain(CLOTH[1..3].iter()).chain(EAST[1..].iter())
        .chain(EAST[..6].iter().rev()).chain(CLOTH[3..].iter())
        .chain(RETURN[1..].iter()).chain(PRESS[..2].iter().rev()) {
        pilot.walk(LOOM, at(q));
        assert_eq!(pilot.body.lage, Lage::Mark);
    }
    let yards = pilot.stats.horizontal - start;
    assert!(yards > 1150.);
    assert!(o_relief(LOOM,vec2(-75.,-83.)) > 64.);
    // Head for the south cove in three stretches before stepping off the lip.
    for q in [vec2(4., 70.), vec2(15., 132.), vec2(4., 205.)] {
        pilot.walk(LOOM, at(q));
    }
    pilot.fly(LOOM, GATE, None);
    pilot.fly(GATE, DOWNS, None);
    assert_eq!(pilot.stats.legs, 4);
    eprintln!("The Crooked Loom: {yards:.1} m on the island, {:.1} m total, peak impact {:.1} m/s", pilot.stats.horizontal, pilot.stats.impact);
}

#[test]
fn coast_watch_and_northern_ridge_round_trip_through_ten_doors() {
    use super::loom::{COMMON, EAST, HEADLAND, LOOM, RIDGE, WATCH};
    use crate::varld::{o_relief, sky_houses::FLOOR};
    let (x, z, y, _) = OAR[LOOM];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(LOOM, q), z + q.y);
    let mut pilot = Journey::new();
    pilot.body.pos = landning(LOOM);
    // Keep a single traveller at 5 km/h all the way from the landing.
    let walk = |pilot: &mut Journey, target| pilot.hike(LOOM, target);
    let enter = |pilot: &mut Journey, intersection: Vec2, centre: Vec2, scale: f32| {
        let apron = centre - centre.normalize() * 4.;
        walk(pilot, at(apron));
        walk(pilot, at(centre));
        assert!((pilot.body.pos.y - at(centre).y - FLOOR * scale).abs() < 0.01);
        walk(pilot, at(apron));
        walk(pilot, at(intersection));
    };
    for &q in COMMON[..3].iter().chain(WATCH[1..].iter()) {
        walk(&mut pilot, at(q));
        if q == WATCH[1] {
            enter(&mut pilot, q, vec2(86., 177.), 1.);
            enter(&mut pilot, q, vec2(104., 172.), 1.1);
        }
    }
    enter(&mut pilot, WATCH[3], vec2(118., 187.), 1.15);
    for &q in WATCH[1..3]
        .iter()
        .rev()
        .chain(HEADLAND[1..].iter())
        .chain(HEADLAND[..6].iter().rev())
        .chain(COMMON[2..].iter())
    {
        walk(&mut pilot, at(q));
        if q == COMMON[8] {
            enter(&mut pilot, q, vec2(226., 55.), 1.1);
        }
    }
    // Reach the northern tower via the ropewalk, then retrace the
    // inspection road. Both hill doors face the cut, away from the crest.
    let start_ridge = pilot.stats.horizontal;
    for &q in EAST[3..5].iter().rev().chain(RIDGE[..10].iter().rev()) {
        walk(&mut pilot, at(q));
        if q == RIDGE[6] {
            enter(&mut pilot, q, vec2(174., -110.), 1.14);
            enter(&mut pilot, q, vec2(177., -89.), 1.);
        } else if q == RIDGE[4] {
            let turn = vec2(108., -135.);
            walk(&mut pilot, at(turn));
            enter(&mut pilot, turn, vec2(101., -140.), 1.1);
            walk(&mut pilot, at(q));
        } else if q == RIDGE[3] {
            let turn = vec2(80., -154.);
            walk(&mut pilot, at(turn));
            enter(&mut pilot, turn, vec2(86., -151.), 1.1);
            walk(&mut pilot, at(q));
            enter(&mut pilot, q, vec2(113., -181.), 1.25);
        } else if q == RIDGE[1] {
            enter(&mut pilot, q, vec2(51., -163.), 1.05);
        }
    }
    for &q in RIDGE[1..].iter().chain(EAST[4..6].iter()) {
        walk(&mut pilot, at(q));
    }
    eprintln!(
        "Inspection road and six doorways {:.1} m",
        pilot.stats.horizontal - start_ridge
    );
    assert!(pilot.stats.horizontal - start_ridge > 850.);
    for &q in COMMON.iter().rev() {
        walk(&mut pilot, at(q));
    }
    walk(&mut pilot, landning(LOOM));
    assert!(pilot.stats.horizontal > 1800.);
    assert!(pilot.stats.impact < 5.);
    eprintln!(
        "Coast and ridge round trip {:.1} m in {:.1} s with peak impact {:.1} m/s",
        pilot.stats.horizontal,
        pilot.ticks as f32 / HZ as f32,
        pilot.stats.impact
    );
}

#[test]
fn watch_hearth_can_lift_a_wing_to_the_lost_loom() {
    use super::loom::{HEADLAND, LOOM};
    use crate::varld::o_relief;
    let (x, z, y, _) = OAR[LOOM];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(LOOM, q), z + q.y);
    let mut pilot = Journey::new();
    let fire = at(HEADLAND[2]);
    let target = at(HEADLAND[6]);
    // A normal jump cannot make this height. The watch fire gives lift
    // without waiting for a wave or having to use the main grate.
    assert!(target.y - fire.y > 5.);
    assert!(pilot.environment().uppvind(fire + Vec3::Y) > 6.);
    assert_eq!(pilot.environment().uppvind(fire + vec3(3., 1., 0.)), 0.);
    let mut frame = None;
    pilot.world.objekt_nara(target, 5., |obj| {
        if obj.sort == crate::varld::Objekt::LostLoom {
            frame = Some(obj.pos);
        }
    });
    let frame = frame.expect("missing the old frame");
    let facing = (fire - frame).with_y(0.).normalize();
    // Aim just in front of the top rail, outside its collision cylinder.
    let top = frame + Vec3::Y * 1.72 + facing;
    for eye in [
        fire + Vec3::Y * 1.6,
        fire + Vec3::Y * 10.,
        target + Vec3::Y * 1.6,
    ] {
        assert!(pilot.environment().fri_sikt(eye, top));
    }
    pilot.body.pos = fire;
    pilot.step(Vec2::ZERO, false);
    let mut rising = true;
    let mut peak = fire.y;
    for _ in 0..15 * HZ {
        let p = pilot.body.pos;
        peak = peak.max(p.y);
        if p.y > fire.y + 11. {
            rising = false;
        }
        let d = xz(if rising { fire } else { target }) - xz(p);
        let drift = vind(p, pilot.environment().tid) * (2. / crate::kropp::WING);
        pilot.step(d * 0.36 - drift, true);
        if pilot.body.lage == Lage::Mark {
            break;
        }
    }
    eprintln!(
        "The watch fire lifted the wing {:.2} m, landed {:.2} m from the aim point",
        peak - fire.y,
        pilot.body.pos.distance(target)
    );
    assert!(!rising && pilot.body.lage == Lage::Mark);
    assert!(pilot.body.pos.distance(target) < 1.);
    assert!(pilot.stats.impact < 5.);
}

#[test]
fn crooked_loom_split_haul_roads_reach_the_same_stone() {
    use super::loom::{CART, CUT, LOOM, PRESS};
    use crate::data::Sak;
    use crate::kemi::Mark;
    use crate::varld::{Objekt, o_relief};

    let (x, z, y, _) = OAR[LOOM];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(LOOM, q), z + q.y);
    let mut pilot = Journey::new();
    pilot.body.pos = at(PRESS[3]);
    pilot.hike(LOOM, at(CUT[0]));
    pilot.hike(LOOM, at(CUT[1]));
    let fork = pilot.stats.horizontal;
    for &q in &CART[1..=3] {
        pilot.hike(LOOM, at(q));
        assert_eq!(pilot.environment().marktyp(pilot.body.pos), Mark::Sten);
    }
    let shoulder = pilot.body.pos;
    for &q in &CART[4..] {
        pilot.hike(LOOM, at(q));
    }
    let yard = pilot.stats.horizontal;

    // Check an existing saved harvest and the first newly appended block.
    for (p, id) in [(at(vec2(-112., 9.)), 0xd700_b312), (pilot.body.pos, 0xd700_b3dc)] {
        let mut block = None;
        pilot.world.objekt_nara(p, 2., |obj| {
            if obj.sort == Objekt::Sten && obj.pos.distance(p) < 2. {
                block = Some((obj.id, obj.ger()));
            }
        });
        assert_eq!(block, Some((id, Some(Sak::Sten))));
    }

    pilot.hike(LOOM, at(CUT[2]));
    let low = pilot.body.pos;
    assert!(shoulder.y - low.y > 10.);
    let eye = Vec3::Y * 1.6;
    assert!(!pilot.environment().fri_sikt(low + eye, shoulder + eye));
    pilot.hike(LOOM, at(CUT[1]));
    let short = pilot.stats.horizontal - yard;
    assert!(yard - fork > short + 50.);
    pilot.hike(LOOM, at(CUT[0]));
    assert!(pilot.stats.impact < 5.);
    eprintln!(
        "Quarry cart road {:.1} m, cleft {short:.1} m, difference in elevation {:.1} m",
        yard - fork,
        shoulder.y - low.y,
    );
}

#[test]
fn tally_rest_is_a_walkable_return_road_from_the_southern_landing() {
    use super::loom::{LOOM, TALLY};
    use crate::varld::o_relief;
    let (x, z, y, _) = OAR[LOOM];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(LOOM, q), z + q.y);
    let mut pilot = Journey::new();
    let landing = landning(LOOM);
    pilot.body.pos = landing;
    for &q in TALLY.iter().rev().chain(TALLY.iter().skip(1)) {
        pilot.hike(LOOM, at(q));
        assert!(pilot.body.pos.distance(at(q)) < 0.2);
    }
    pilot.hike(LOOM, landing);
    assert!(pilot.body.pos.distance(landing) < 0.2);
    assert!(pilot.stats.horizontal > 685. && pilot.stats.impact < 5.);
}

#[test]
fn white_fleece_is_a_two_way_walk_between_the_drove_and_the_old_fold() {
    use super::downs::{BLEACHED, DOWNS, DROVE, FOLD, LOW_LANE};
    use crate::varld::{o_relief, rescue, sky_houses::FLOOR};

    let (x, z, y, _) = OAR[DOWNS];
    let at = |q: Vec2| vec3(x + q.x, y + o_relief(DOWNS, q), z + q.y);
    let mut pilot = Journey::new();
    pilot.body.pos = landning(DOWNS);
    for &q in &DROVE[3..6] {
        pilot.walk(DOWNS, at(q));
    }
    let entry = pilot.stats.horizontal;
    for &q in &BLEACHED {
        pilot.hike(DOWNS, at(q));
        if q == BLEACHED[4] {
            let fork = &rescue::sites()[1];
            let eye = Vec3::Y * 1.45;
            let face = fork.pos + fork.facing() * (fork.radius + 0.06);
            assert!(pilot.environment().fri_sikt(pilot.body.pos + eye, face + Vec3::Y));
            pilot.hike(DOWNS, fork.approach);
            let site = rescue::readable(pilot.body.pos, |a, b| pilot.environment().fri_sikt(a, b));
            assert_eq!(site.unwrap().event, fork.event);
            pilot.hike(DOWNS, at(q));
        }
    }
    // Visit the cottage on the way back from the ridge via the lower lane.
    pilot.hike(DOWNS, at(FOLD[8]));
    for &q in LOW_LANE.iter().rev() {
        pilot.hike(DOWNS, at(q));
        if q == LOW_LANE[2] {
            let cottage = vec2(69., -85.);
            let door = cottage - cottage.normalize() * 4.5;
            pilot.hike(DOWNS, at(door));
            pilot.hike(DOWNS, at(cottage));
            assert!((pilot.body.pos.y - at(cottage).y - FLOOR * 1.12).abs() < 0.02);
            pilot.hike(DOWNS, at(door));
            pilot.hike(DOWNS, at(q));
        }
    }
    // Opposite direction on the same body, without a jump or lost footing.
    for &q in LOW_LANE[1..].iter().chain(BLEACHED.iter().rev()) {
        pilot.hike(DOWNS, at(q));
    }
    assert!(pilot.stats.horizontal - entry > 350.);
    assert!(pilot.stats.impact < 5.);
    for &q in DROVE[3..6].iter().rev() {
        pilot.walk(DOWNS, at(q));
    }
}
