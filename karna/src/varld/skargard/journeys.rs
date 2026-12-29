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
        let input = Indata {
            dir: dir.clamp_length_max(1.),
            knappar: if jump { knapp::HOPP } else { 0 },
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
