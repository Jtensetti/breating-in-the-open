//! Local work rounds in the High Drift. A route is just a pair of safe stops.
//! Simulation, environmental effects, taming and movement still use normal bodies.
use super::{Bo, Cell, Sim, Sort, Varelse, Vec2, Vec3, vec2, vec3};
use karna::data::{Hjarna, Lag, Sak};
use karna::island_life::island_story;
use karna::proto::TillKlient;
use karna::varld::*;
use std::collections::HashMap;
use std::sync::OnceLock;

const LOOM: usize = 179;
const DOWNS: usize = 177;
pub(super) fn night_keeper(key: u64) -> bool {
    key == id(DOWNS, 4)
}
pub(super) fn fleece_keeper(key: u64) -> bool {
    key == id(DOWNS, 7)
}

// Natural spawns have bit 63 set. Cell spawns use bits 0..39 and 48.
// Island and slot give a stable identity independent of the order cells load in.
const ISLAND: u64 = (1 << 63) | (1 << 49);
fn id(i: usize, slot: usize) -> u64 {
    ISLAND | ((i as u64) << 8) | slot as u64
}
fn identity(e: &Varelse) -> Option<(usize, usize)> {
    if e.id & !0xff_ffff != ISLAND || e.rum != 0 {
        return None;
    }
    Some((((e.id >> 8) & 0xffff) as usize, (e.id & 255) as usize))
}
pub(crate) fn worker(key: u64) -> Option<usize> {
    let i = (key >> 8 & 0xffff) as usize;
    (i < OAR.len() && key == id(i, 0)).then_some(i)
}
pub(crate) fn on_round(e: &Varelse) -> bool {
    identity(e).is_some() || super::roads::moving(e)
}

fn xz(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}
fn surface(i: usize, q: Vec2) -> Vec3 {
    let (x, z, y, _) = OAR[i];
    vec3(x + q.x, y + o_relief(i, q), z + q.y)
}

#[derive(Clone, Copy, Debug)]
pub(super) struct Round {
    pub(super) sort: Sort,
    pub(super) start: Vec3,
    pub(super) end: Vec3,
}

impl Round {
    pub(super) fn nearest(&self, p: Vec2) -> Vec2 {
        let a = xz(self.start);
        let d = xz(self.end) - a;
        a + d * ((p - a).dot(d) / d.length_squared()).clamp(0., 1.)
    }

    // Stagger deliveries, grazing and stops. A cold cell can reconstruct
    // this same phase directly from world time without ticking distant bodies.
    pub(super) fn at(&self, time: f64, key: u64) -> Vec2 {
        let walk = self.start.distance(self.end) / (self.sort.def().fart * 0.45);
        let half = walk + 3. + (key % 7) as f32;
        let phase = (time + (key % 113) as f64).rem_euclid(2. * half as f64) as f32;
        let t = if phase < half {
            phase / walk
        } else {
            1. - (phase - half) / walk
        };
        xz(self.start).lerp(xz(self.end), t.clamp(0., 1.))
    }
}

fn landmarks(i: usize) -> &'static [Obj] {
    static OBJECTS: OnceLock<Vec<Vec<Obj>>> = OnceLock::new();
    &OBJECTS.get_or_init(|| {
        let objects = fixed_island_objects();
        OAR.iter()
            .enumerate()
            .map(|(i, &(x, z, y, r))| {
                objects
                    .iter()
                    .copied()
                    .filter(|o| {
                        // Upper terrace buildings are as real as the ones in the valley.
                        ((-1. ..15.).contains(&(o.pos.y - y)) || matches!(i, LOOM | DOWNS) && o.pos.y >= y)
                            && xz(o.pos).distance_squared(vec2(x, z)) < (r + 3.).powi(2)
                    })
                    .collect()
            })
            .collect()
    })[i]
}

struct Yard {
    island: usize,
    obstacles: Vec<Hinder>,
    routes: Vec<Round>,
}

impl Yard {
    fn new(i: usize) -> Self {
        let mut obstacles = vec![];
        for obj in landmarks(i) {
            let r = match obj.sort {
                // Keep at least three metres around the smallest vents.
                Objekt::Andhal if OAR[i].3 < 15. => 2.1,
                Objekt::Andhal => 2.9,
                Objekt::Lager => 1.65,
                _ => 0.55,
            };
            obstacles.push(
                obj.hinder()
                    .unwrap_or_else(|| Hinder::cyl(obj.pos.x, obj.pos.z, r, 0., 0.)),
            );
        }
        let (x, z, y, r) = OAR[i];
        // Leave enough room to talk, take the lift and examine a worksite.
        for p in karna::uppdrag::alla()
            .iter()
            .map(|a| a.pos)
            .chain(hissar().into_iter().map(|(p, _, _)| p))
            .chain([karna::uppdrag::oplats(i as u8)])
            .chain(rescue::sites().iter().map(|site| site.pos))
        {
            if (p.y - y).abs() < 14. && xz(p).distance(vec2(x, z)) < r + 4. {
                obstacles.push(Hinder::cyl(p.x, p.z, 3.2, 0., 0.));
            }
        }
        if i == 0 {
            karna::gard::hinder(vec3(x, y, z), r, &mut obstacles);
            obstacles.push(Hinder::cyl(115., 307., 3., 0., 0.));
            // Leave the dry practice patch beside the landing clear of
            // routine foot traffic. A passing body catches a thrown flask.
            obstacles.push(Hinder::cyl(115., 319., 1.65, 0., 0.));
        }
        Self {
            island: i,
            obstacles,
            routes: vec![],
        }
    }

    fn clear(&self, q: Vec2, body: f32) -> bool {
        let i = self.island;
        let (x, z, _, r) = OAR[i];
        let p = vec2(x, z) + q;
        let edge = |v: f32| (v / super::CELL).fract().abs();
        // Keep the entire walk in one streaming cell, with braking distance.
        if [edge(p.x), edge(p.y)]
            .iter()
            .any(|&a| a.min(1. - a) * super::CELL < 0.7)
            || q.length() + body + 1.6 >= strandradie(i, q)
            || !spring_clear(i, q, body)
            || (i == 0 && (p.y - 307.).abs() < 2. + body)
            || q.distance(vec2(0.05 * r, q.y.max(0.))) < 1.5 + body
            || self
                .obstacles
                .iter()
                .any(|h| h.avst(p.x, p.y).0 < body + 0.55)
            || self
                .routes
                .iter()
                .any(|a| a.nearest(p).distance(p) < body + a.sort.def().r + 0.9)
        {
            return false;
        }
        o_normal(i, q).y > 0.88
    }

    fn add(&mut self, sort: Sort, preferred: Vec2) -> bool {
        let i = self.island;
        let r = OAR[i].3;
        let body = sort.def().r + 0.2;
        let mut sites = vec![];
        let trader = self.routes.is_empty();
        if trader {
            for radius in [2.15, 2.8, 3.4, 4.] {
                for j in 0..20 {
                    let offset = Vec2::from_angle(j as f32 * std::f32::consts::TAU / 20.);
                    sites.push(preferred + offset * radius);
                }
            }
        }
        if (i == LOOM && !trader) || (i == DOWNS && self.routes.len() >= 4) {
            // Give each outlying workshop and field a local round. Sampling
            // only the usual four rings leaves the hamlets empty.
            for x in -2..=2 {
                for z in -2..=2 {
                    sites.push(preferred + vec2(x as f32, z as f32) * 2.);
                }
            }
        }
        // The small inner outcrops only have narrow strips beside the stone.
        if r < 15. {
            for x in -18..=18 {
                for z in -18..=18 {
                    sites.push(vec2(x as f32, z as f32) * 0.45);
                }
            }
        }
        // Start near the matching workstation, graze or watering place.
        for ring in [0.26, 0.43, 0.58, 0.68] {
            for j in 0..32 {
                let q = Vec2::from_angle(j as f32 * std::f32::consts::TAU / 32.) * (r * ring);
                sites.push(q);
            }
        }
        sites.sort_by(|a, b| {
            a.distance_squared(preferred)
                .total_cmp(&b.distance_squared(preferred))
        });
        for a in sites {
            if !self.clear(a, body) {
                continue;
            }
            let mut best = None;
            let mut longest = 0;
            let limit = if trader {
                8
            } else {
                (r * 0.4).clamp(6., 16.) as usize
            };
            let directions = if r < 15. { 24 } else { 12 };
            for k in 0..directions {
                let step =
                    Vec2::from_angle(k as f32 * std::f32::consts::TAU / directions as f32) * 0.5;
                for n in 1..=limit {
                    let b = a + step * n as f32;
                    if !self.clear(b, body) {
                        break;
                    }
                    if n > longest {
                        best = Some(b);
                        longest = n;
                    }
                }
                if longest == limit {
                    break;
                }
            }
            if let Some(b) = best
                && longest >= if r < 15. { 4 } else { 6 }
                && (0..=40).all(|n| self.clear(a.lerp(b, n as f32 / 40.), body))
            {
                self.routes.push(Round {
                    sort,
                    start: surface(i, a),
                    end: surface(i, b),
                });
                return true;
            }
        }
        false
    }
}

fn routes(i: usize) -> &'static [Round] {
    static ROUNDS: [OnceLock<Vec<Round>>; OAR.len()] = [const { OnceLock::new() }; OAR.len()];
    ROUNDS[i].get_or_init(|| {
        let mut yard = Yard::new(i);
        let (x, z, _, r) = OAR[i];
        let story = island_story(i);
        let station = landmarks(i)
            .iter()
            .find(|obj| obj.sort == Objekt::Trade && (obj.id >> 8 & 255) == i as u32)
            .or_else(|| {
                landmarks(i)
                    .iter()
                    .find(|obj| obj.ger() == Some(story.material))
            })
            .or_else(|| {
                landmarks(i).iter().find(|obj| match story.material {
                    Sak::Malm | Sak::Frostglas | Sak::Sten => obj.sort == Objekt::Smedja,
                    Sak::Bar => matches!(obj.sort, Objekt::Lov | Objekt::Lager),
                    _ => matches!(obj.sort, Objekt::Stall | Objekt::Hydda),
                })
            });
        let home = station.map_or(vec2(-0.4, 0.2) * r, |o| xz(o.pos) - vec2(x, z));
        if !yard.add(Sort::Folk, home) {
            return vec![];
        }
        let pasture = match story.wildlife {
            Sort::Flotare => island_spring(i).map_or(vec2(-0.32, 0.4) * r, |s| s.center),
            Sort::Stenbagge => vec2(0.39, -0.28) * r,
            Sort::Vindlopare => vec2(-0.33, -0.54) * r,
            _ => vec2(0.4, 0.37) * r,
        };
        yard.add(story.wildlife, pasture);
        if r >= 36. {
            yard.add(story.wildlife, pasture * 0.8);
        }
        if i == 0 {
            for (x, z) in [
                (102., 305.),
                (118., 318.),
                (132., 311.),
                (113., 289.),
                (133., 297.),
                (109., 310.),
                (130., 316.),
                (124., 291.),
                (104., 296.),
            ] {
                yard.add(Sort::Folk, vec2(x - 120., z - 300.));
            }
        } else if i >= 19 && r >= 24. {
            yard.add(Sort::Folk, -home);
        }
        if i == DOWNS {
            // Leave all four older round IDs alone. Nell walks the pen
            // while the Brindlehorns graze between the ridge and the lane.
            yard.add(Sort::Folk, vec2(-87., 72.));
            yard.add(story.wildlife, vec2(-74., 68.));
            yard.add(story.wildlife, vec2(-58., 68.));
            // Never assign the new voice to an older round if a site
            // could not be placed. The new rounds are strictly appended.
            // Walk down from the cottage without crossing the hanging
            // wool. The visitor needs space to inspect it separately.
            if yard.routes.len() == 7 && yard.add(Sort::Folk, vec2(76., -78.)) {
                yard.add(story.wildlife, vec2(61., -84.));
                yard.add(story.wildlife, vec2(60., -112.));
            }
        }
        if i == LOOM {
            for (x,z) in [
                (-31., 6.), (21., -13.), (55., -6.), (86., 10.),
                (-98., -4.), (-215., 11.), (-229., -6.),
                (18., -139.), (8., -149.), (202., 6.), (233., 13.),
                (-19., 133.), (-8., 116.), (32., 195.),
            ] {
                yard.add(Sort::Folk, vec2(x,z));
            }
            for (x,z) in [
                (-104., 30.), (-201., 32.), (-54., 76.), (45., 94.),
                (61., 82.), (157., 41.), (225., 37.), (-85., -19.),
            ] {
                yard.add(story.wildlife, vec2(x,z));
            }
            // Append new rounds after the old residents and animals.
            // Their order determines actor IDs and should stay stable.
            for (x,z) in [(89., 164.), (110., 162.), (219., 55.)] {
                yard.add(Sort::Folk, vec2(x,z));
            }
            for (x,z) in [(65., 140.), (120., 179.)] {
                yard.add(story.wildlife, vec2(x,z));
            }
            // Append the northern ridge inhabitants; older route slots stay put.
            for (x,z) in [(54., -172.), (92., -160.), (172., -100.), (130., -78.)] {
                yard.add(Sort::Folk, vec2(x,z));
            }
            for (x,z) in [(130., -130.), (162., -85.)] {
                yard.add(story.wildlife, vec2(x,z));
            }
            // Keep the loaded track through the cleft and the cart road
            // open. One hand works the fork, the other sorts the stone.
            yard.add(Sort::Folk, vec2(-124., -36.));
            yard.add(Sort::Folk, vec2(-153., -111.));
            // The flat strip east of the blocks leaves space to approach
            // quietly and ride without taking the herd onto either road.
            yard.add(story.wildlife, vec2(-123., -106.));
            yard.add(story.wildlife, vec2(-121., -100.));
        }
        yard.routes
    })
}

pub(super) fn populate(cell: Cell, out: &mut Vec<Bo>) {
    static CELLS: OnceLock<HashMap<Cell, Vec<usize>>> = OnceLock::new();
    let cells = CELLS.get_or_init(|| {
        let mut map = HashMap::<_, Vec<_>>::new();
        for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
            let a = Cell::vid(0, vec3(x - r, y, z - r));
            let b = Cell::vid(0, vec3(x + r, y, z + r));
            for x in a.x..=b.x {
                for z in a.z..=b.z {
                    map.entry(Cell { x, z, ..a }).or_default().push(i);
                }
            }
        }
        map
    });
    let Some(indices) = cells.get(&cell) else {
        return;
    };
    for &i in indices {
        for (slot, round) in routes(i).iter().enumerate() {
            if Cell::vid(0, round.start) == cell {
                out.push(Bo {
                    id: id(i, slot),
                    pos: round.start,
                    sort: round.sort,
                    nr: (i + slot) as u16,
                    folk: None,
                });
            }
        }
    }
}

pub(super) fn resume(e: &mut Varelse, time: f64) {
    if let Some((i, slot)) = identity(e) {
        let p = routes(i)[slot].at(time, e.id);
        e.k.pos = vec3(p.x, o_yta(p.x, p.y).unwrap_or(e.hem.y), p.y);
    }
}

pub(crate) fn steer(sim: &Sim, e: &mut Varelse) -> bool {
    let round = if let Some((i, slot)) = identity(e) {
        &routes(i)[slot]
    } else if let Some(round) = super::roads::patrol(e) {
        if super::roads::react(sim, e) {
            return false;
        }
        round
    } else {
        return false;
    };
    let p = e.k.pos;
    let mut target = round.at(sim.tid, e.id);
    let mut closest = None;
    let mut distance = if e.sort == Sort::Folk { 3.6 } else { 5. };
    // Keep grazing on the surveyed path when someone walks up quietly.
    // Filter before choosing the closest threat so a second runner still counts.
    let grazing = e.sort.def().lag == Lag::Vild && e.sort.def().hjarna == Hjarna::Skygg
        && e.st.brand <= 0. && e.vakt <= 0. && e.strid <= 0.;
    sim.nara(0, p, distance, |x| {
        if x.s.sort == Sort::Spelare && x.s.hp > 0. && !(grazing && x.s.quiet) {
            let d = p.distance(x.s.pos);
            // The same cargo that screens a quiet approach also conceals
            // a runner on the far side. A burning animal still flees.
            if d < distance && (!grazing || sim.med(e.rum, p, |o| {
                o.fri_sikt(p + Vec3::Y, x.s.pos + Vec3::Y)
            })) {
                distance = d;
                closest = Some(x.s.pos);
            }
        }
    });
    if let Some(q) = closest {
        if e.sort == Sort::Folk {
            let look = xz(q) - xz(p);
            e.yaw = look.x.atan2(look.y);
            target = xz(p);
        } else if e.sort.def().hjarna == Hjarna::Skygg || e.st.brand > 0. {
            // Flee along a checked path rather than running straight over the cliff.
            target = xz(if q.distance(round.start) > q.distance(round.end) {
                round.start
            } else {
                round.end
            });
        } else if e.vakt > 0. && e.mal != 0 && distance < 2.5 {
            return false; // Ordinary close-range retaliation.
        }
    }
    let dir = target - xz(p);
    e.ind.knappar = 0;
    e.ind.dir = if dir.length_squared() > 0.25 * 0.25 {
        dir.normalize() * if closest.is_some() { 0.65 } else { 0.46 }
    } else {
        Vec2::ZERO
    };
    true
}

pub(crate) fn near_worker_path(i: usize, p: Vec3) -> bool {
    let Some(route) = routes(i).first() else {
        return false;
    };
    let q = route.nearest(xz(p));
    o_yta(q.x, q.y).is_some_and(|y| vec3(q.x, y, q.y).distance(p) < 3.5)
}

#[derive(Default)]
pub(crate) struct Offer(Option<u16>);

impl Offer {
    pub(crate) fn hear(&mut self, message: &TillKlient) {
        if let TillKlient::Tal { nyckel, .. } = message {
            self.0 = nyckel.strip_prefix("island_").and_then(|n| n.parse().ok());
        }
    }

    pub(crate) fn accept(&mut self, i: u16, sim: &Sim, player: u64) -> bool {
        // Consume on the first attempt, before the next packet or tick.
        if self.0.take() != Some(i) || i as usize >= OAR.len() {
            return false;
        }
        let Some(&j) = sim.ix.get(&player) else {
            return false;
        };
        let e = &sim.v[j];
        if e.rum != 0 || e.hp <= 0. || !e.sp.as_ref().is_some_and(|s| s.nere <= 0.) {
            return false;
        }
        let worker_id = id(i as usize, 0);
        // Prefer live local state to the spatial grid from the previous tick.
        // On a cell boundary the other owner sends a timestamped sighting.
        let (sort, hp, pos) = if let Some(&j) = sim.ix.get(&worker_id) {
            let resident = &sim.v[j];
            (resident.sort, resident.hp, resident.k.pos)
        } else if let Some((s, _, seen)) = sim.spoken.get(&worker_id) {
            if sim.tid - seen >= 1.5 {
                return false;
            }
            (s.sort, s.hp, s.pos)
        } else {
            return false;
        };
        sort == Sort::Folk && hp > 0. && pos.distance(e.k.pos) < 3.
    }
}

#[cfg(test)]
mod tests;

#[test]
fn loom_hamlets_keep_their_own_work_rounds() {
    let (x, z, y, _) = OAR[LOOM];
    let rounds = routes(LOOM);
    for hamlet in [vec2(-220., 8.), vec2(228., 8.), vec2(14., -145.), vec2(-15., 128.)] {
        let local: Vec<_> = rounds.iter().filter(|round|
            round.sort == Sort::Folk && (xz(round.start) - vec2(x,z)).distance(hamlet) < 30.
        ).collect();
        assert!(local.len() >= 2, "empty hamlet at {hamlet:?}");
        if hamlet.y < -100. {
            assert!(local.iter().all(|round| round.start.y > y + 30.));
        }
    }
    assert!(rounds.iter().filter(|round| round.sort == Sort::Ragbock).count() >= 8);
    // Keep all 26 original slots, then five coast and six ridge rounds.
    // A failed placement would otherwise silently shift IDs.
    let (old, quarry) = rounds.split_last_chunk::<4>().expect("missing quarry rounds");
    assert_eq!(old.len(), 37);
    for (slot, kind, post) in [
        (26, Sort::Folk, vec2(89., 164.)),
        (27, Sort::Folk, vec2(110., 162.)),
        (28, Sort::Folk, vec2(219., 55.)),
        (29, Sort::Ragbock, vec2(65., 140.)),
        (30, Sort::Ragbock, vec2(120., 179.)),
        (31, Sort::Folk, vec2(54., -172.)),
        (32, Sort::Folk, vec2(92., -160.)),
        (33, Sort::Folk, vec2(172., -100.)),
        (34, Sort::Folk, vec2(130., -78.)),
        (35, Sort::Ragbock, vec2(130., -130.)),
        (36, Sort::Ragbock, vec2(162., -85.)),
    ] {
        let round = &rounds[slot];
        assert_eq!(round.sort, kind);
        assert!(
            (xz(round.start) - vec2(x, z)).distance(post) < 8.,
            "away from the coast or ridge: {round:?}"
        );
    }
    // A fallback to a distant pasture would leave the quarry empty.
    // Pin both ends of each eight-metre run beside the roads.
    for (round, (kind, post)) in quarry.iter().zip([
        (Sort::Folk, vec2(-124., -36.)),
        (Sort::Folk, vec2(-153., -111.)),
        (Sort::Ragbock, vec2(-123., -106.)),
        (Sort::Ragbock, vec2(-121., -100.)),
    ]) {
        assert_eq!(round.sort, kind);
        assert_eq!(round.start, surface(LOOM, post));
        assert_eq!(round.end, surface(LOOM, post + Vec2::X * 8.));
    }
    eprintln!("The Crooked Loom has {} working and grazing rounds", rounds.len());
}
