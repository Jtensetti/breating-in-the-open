//! Twelve residents of Old Kettle who live a whole day each.
//!
//! A resident's place follows from three things: this table, world time and
//! the interruptions saved with the world. Each walk is replayed with the
//! player's own movement step, so rain and slopes cost the same on both sides
//! of the loading distance. A loaded body walks the same road for itself and
//! only leans on its pace, by less than two percent, to keep the appointment.
use crate::sim::{Sim, Spoke, Stat, Varelse};
use karna::data::{Lag, Sort};
use karna::instans::Rum;
use karna::kropp::{self, Indata, Kropp, MANNISKA, Omgivning, knapp};
use karna::proto::{Boende, Syssla, TillKlient};
use karna::strid::Part;
use karna::varld::kettle::{HOMES, KITCHEN, Place, STATIONS, Station, spot};
use karna::varld::{Hinder, Varld, by};
use karna::{DT, Vec2, Vec3, vec2, vec3};
use serde::{Deserialize, Serialize};
use std::collections::VecDeque;
use std::sync::{Arc, OnceLock};

pub const RESIDENTS: usize = 12;
/// Bits 49 to 54 and 62 already belong to other residents and bodies.
const TAG: u64 = 1 << 63 | 1 << 55;
pub const DAY: f64 = 1440.;
/// The client's sky uses the same offset. One game hour is sixty seconds.
const DAWN: f64 = 0.36 * DAY;
/// Slightly below a full WALK. The rest is room to make up a late start.
const PACE: f32 = 0.99;
const LEAN: (f32, f32) = (0.982, 1.);
const ARRIVED: f32 = 0.03;
/// How far a body may stand from its place and still count as being there.
const AT_HAND: f32 = 0.35;
/// One conversation, and all conversations on one walk.
const CHAT: f64 = 8.;
pub const CHAT_CAP: f64 = 20.;

pub struct Person {
    pub name: &'static str,
    pub seed: u32,
    pub sort: Sort,
    pub home: u32,
    pub bed: u8,
    /// What the neighbours call the work. The timetable says where it happens.
    #[cfg_attr(not(test), allow(dead_code))]
    pub job: &'static str,
}
const fn person(name: &'static str, seed: u32, sort: Sort, home: u32, bed: u8, job: &'static str) -> Person {
    Person { name, seed, sort, home, bed, job }
}
/// The order is the permanent identity. Append a person, never reorder.
pub const PEOPLE: [Person; RESIDENTS] = [
    // Two of a family. The same seed on purpose: only the shift and the name tell them apart.
    person("Pask Harrow", 0x51d2_07a4, Sort::Vakt, 2, 0, "day watch"),
    person("Tolly Harrow", 0x51d2_07a4, Sort::Vakt, 2, 1, "night watch"),
    person("Marl Cotter", 0x0b9e_63c1, Sort::Folk, KITCHEN, 0, "cook"),
    person("Corin Thatch", 0x7a40_1f3e, Sort::Folk, 3, 0, "letter reader"),
    person("Tansy Fallow", 0xc613_8d59, Sort::Folk, KITCHEN, 1, "seed keeper"),
    person("Dun Tarrow", 0x2f85_b06a, Sort::Folk, 5, 0, "smith's hand"),
    person("Cass Garrow", 0x94e7_325c, Sort::Folk, 5, 1, "wood splitter"),
    person("Sib Rowe", 0xe85a_4b17, Sort::Folk, 6, 0, "weaver"),
    person("Jem Gorse", 0x3d06_9cf2, Sort::Folk, 6, 1, "washer"),
    person("Posy Tull", 0xa97b_1e80, Sort::Folk, 7, 0, "stable hand"),
    person("Hask Kerrin", 0x18c4_d72b, Sort::Folk, 7, 1, "joiner"),
    person("Greta Marrable", 0x6fb1_50e5, Sort::Folk, 3, 1, "stone carver"),
];

pub fn id(slot: usize) -> u64 {
    TAG | slot as u64
}
pub fn slot(id: u64) -> Option<usize> {
    let s = id ^ TAG;
    (s < RESIDENTS as u64).then_some(s as usize)
}

/// The four cells that meet in the village.
pub fn near(c: crate::ipc::Cell) -> bool {
    let at = crate::ipc::Cell::vid(0, vec3(by(0).x, 10., by(0).y));
    c.rum == 0 && !c.under && (at.x - 1..=at.x).contains(&c.x) && (at.z..=at.z + 1).contains(&c.z)
}

/// Seconds since midnight in the world's own day.
pub fn clock(tid: f64) -> f64 {
    (tid + DAWN).rem_euclid(DAY)
}
const fn at(hour: u32, minute: u32) -> f64 {
    (hour * 60 + minute) as f64
}

/// Leave for `place` at `leave` and do `act` there until the next line.
#[derive(Clone, Copy, Debug)]
pub struct Stop {
    pub leave: f64,
    pub place: Place,
    pub act: Syssla,
}

/// The incoming watch leaves early enough for heavy rain and a long chat.
/// The outgoing watch stays until well after that.
pub fn day(slot: usize) -> Vec<Stop> {
    use Syssla::*;
    let who = &PEOPLE[slot];
    let s = |leave: f64, place, act| Stop { leave, place, act };
    let bed = Place::Bed(who.home, who.bed);
    let meal = Place::Meal(slot as u8);
    let shift = |job: Station, act, late: f64| {
        vec![
            s(at(5, 40) + late, Place::Work(job), act),
            s(at(12, 0) + late, meal, Eat),
            s(at(13, 20) + late, Place::Work(job), act),
            s(at(18, 10) + late, bed, Sleep),
        ]
    };
    match slot {
        0 => vec![
            s(at(4, 50), Place::Post(0), Guard),
            s(at(18, 50), meal, Eat),
            s(at(20, 20), bed, Sleep),
        ],
        1 => vec![
            s(at(6, 50), meal, Eat),
            s(at(8, 20), bed, Sleep),
            s(at(16, 50), Place::Post(1), Guard),
        ],
        2 => vec![
            s(at(5, 0), Place::Stove(who.home), Cook),
            s(at(7, 10), Place::Work(Station::Larder), Store),
            s(at(9, 50), Place::Stove(who.home), Cook),
            s(at(12, 10), meal, Eat),
            s(at(13, 30), Place::Stove(who.home), Cook),
            s(at(19, 40), bed, Sleep),
        ],
        3 | 4 => {
            let side = Place::Talk(slot as u8 - 3);
            let late = (slot - 3) as f64 * 5.;
            vec![
                s(at(7, 0) + late, side, Talk),
                s(at(12, 5) + late, meal, Eat),
                s(at(13, 40) + late, side, Talk),
                s(at(18, 30) + late, bed, Sleep),
            ]
        }
        5 => shift(Station::Anvil, Hammer, 0.),
        6 => shift(Station::Block, Chop, 7.),
        7 => shift(Station::Loom, Weave, 14.),
        8 => shift(Station::Trough, Wash, 21.),
        9 => shift(Station::Manger, Feed, 3.),
        10 => shift(Station::Bench, Saw, 10.),
        _ => shift(Station::Stone, Carve, 17.),
    }
}

/// A conversation on the road, saved with the world. The walk stands still
/// between the two times.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Hold {
    pub slot: u8,
    pub from: f64,
    pub to: f64,
}
/// Merge a hold into a list. Receiving the same one twice changes nothing.
pub fn note(list: &mut Vec<Hold>, new: Hold) {
    if new.slot as usize >= RESIDENTS || !(new.from.is_finite() && new.to.is_finite() && new.to > new.from) {
        return;
    }
    let mut new = new;
    list.retain(|h| {
        let apart = h.slot != new.slot || h.to < new.from || h.from > new.to;
        if !apart {
            new.from = new.from.min(h.from);
            new.to = new.to.max(h.to);
        }
        apart
    });
    list.push(new);
}
/// Once the walk is over the hold has done its work.
pub fn forget(list: &mut Vec<Hold>, tid: f64) {
    list.retain(|h| h.to + 600. > tid);
}

// ---- Roads ----
#[derive(Clone, Debug)]
pub struct Route {
    points: Vec<Vec2>,
    along: Vec<f32>,
}
impl Route {
    fn new(points: Vec<Vec2>) -> Self {
        let mut along = vec![0.];
        for w in points.windows(2) {
            along.push(along[along.len() - 1] + w[0].distance(w[1]));
        }
        Route { points, along }
    }
    pub fn length(&self) -> f32 {
        self.along[self.along.len() - 1]
    }
    pub fn end(&self) -> Vec2 {
        self.points[self.points.len() - 1]
    }
    fn at(&self, s: f32) -> Vec2 {
        for i in 1..self.points.len() {
            if s <= self.along[i] {
                let d = (self.along[i] - self.along[i - 1]).max(1e-6);
                return self.points[i - 1].lerp(self.points[i], ((s - self.along[i - 1]) / d).max(0.));
            }
        }
        self.end()
    }
    /// Distance walked and distance from the road.
    pub fn progress(&self, p: Vec2) -> (f32, f32) {
        let mut best = (0., self.points[0].distance(p));
        for i in 1..self.points.len() {
            let (a, d) = (self.points[i - 1], self.points[i] - self.points[i - 1]);
            let t = ((p - a).dot(d) / d.length_squared().max(1e-9)).clamp(0., 1.);
            let off = (a + d * t).distance(p);
            if off < best.1 {
                best = (self.along[i - 1] + d.length() * t, off);
            }
        }
        best
    }
    /// One step of the walk. Both the timetable and the visible body use it.
    fn steer(&self, p: Vec2, pace: f32) -> Indata {
        let (s, _) = self.progress(p);
        let left = self.end().distance(p);
        let aim = if self.length() - s < 0.45 { self.end() } else { self.at(s + 0.45) };
        let dir = (aim - p).normalize_or_zero() * if left < ARRIVED { 0. } else { (left / 0.35).min(pace) };
        Indata { dir, yaw: dir.x.atan2(dir.y), knappar: knapp::WALK, ..Default::default() }
    }
}

const STEP: f32 = 0.25;
const HALF: i32 = 188;
const SIDE: usize = (HALF * 2 + 1) as usize;
struct Town {
    open: Vec<bool>,
}
fn flat(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}
fn cell(p: Vec2) -> (i32, i32) {
    let q = (p - by(0)) / STEP;
    (q.x.round() as i32, q.y.round() as i32)
}
fn point(c: (i32, i32)) -> Vec2 {
    by(0) + vec2(c.0 as f32, c.1 as f32) * STEP
}
fn index(c: (i32, i32)) -> Option<usize> {
    (c.0.abs() <= HALF && c.1.abs() <= HALF).then(|| (c.1 + HALF) as usize * SIDE + (c.0 + HALF) as usize)
}
fn air(varld: &Varld, tid: f64) -> Omgivning<'_> {
    Omgivning { varld, rum: &Rum::Varld, tid, extra: &[], falt: &|_, _| None, borta: &|_| false }
}
fn places() -> impl Iterator<Item = Place> {
    HOMES
        .into_iter()
        .flat_map(|n| [Place::Bed(n, 0), Place::Bed(n, 1)])
        .chain([Place::Stove(KITCHEN), Place::Talk(0), Place::Talk(1), Place::Post(0), Place::Post(1)])
        .chain(STATIONS[..8].iter().map(|&s| Place::Work(s)))
        .chain((0..RESIDENTS as u8).map(Place::Meal))
}
impl Town {
    fn survey(varld: &Varld) -> Self {
        let c = by(0);
        let mut open = vec![false; SIDE * SIDE];
        for z in -HALF..=HALF {
            for x in -HALF..=HALF {
                open[index((x, z)).unwrap()] = vec2(x as f32, z as f32).length() * STEP < 46.5;
            }
        }
        let mut near: Vec<Hinder> = vec![];
        air(varld, 0.).hinder(vec3(c.x, 10.2, c.y), 48., &mut near);
        let mut close = |at: Vec2, reach: f32, shut: &dyn Fn(Vec2) -> bool| {
            let (m, n) = (cell(at), (reach / STEP) as i32 + 2);
            for z in m.1 - n..=m.1 + n {
                for x in m.0 - n..=m.0 + n {
                    if let Some(i) = index((x, z)) && shut(point((x, z))) {
                        open[i] = false;
                    }
                }
            }
        };
        for h in &near {
            // Doorsteps and pallets are stepped over. A lintel is overhead.
            let wall = h.y0 < 10.18 + MANNISKA.h && h.y1 > 10.55;
            let pallet = (10.25..10.35).contains(&h.y1);
            if wall || pallet {
                let reach = h.r.max(h.hx.hypot(h.hz)) + 0.5;
                let room = if wall { MANNISKA.r + 0.06 } else { 0.1 };
                close(vec2(h.x, h.z), reach, &|p| h.avst(p.x, p.y).0 < room);
            }
        }
        // The fire, the elder, the wet practice ground and the moving lifts.
        for (at, r) in [
            (vec2(0., 0.), 2.6),
            (vec2(4., 3.), 1.1),
            (vec2(-5., -5.), 2.6),
            (vec2(5., -5.), 2.6),
            (vec2(1., -13.), 2.6),
            (vec2(-12., -8.), 4.6),
            (vec2(12., -8.), 4.6),
        ] {
            close(c + at, r, &|p| p.distance(c + at) < r);
        }
        // Leave room for whoever is standing at their work.
        for place in places() {
            let at = flat(spot(place).0);
            close(at, 0.6, &|p| p.distance(at) < 0.6);
        }
        Town { open }
    }
    fn free(&self, c: (i32, i32), ends: [Vec2; 2]) -> bool {
        index(c).is_some_and(|i| self.open[i]) || ends.iter().any(|e| e.distance(point(c)) < 0.62)
    }
    fn clear(&self, a: Vec2, b: Vec2, ends: [Vec2; 2]) -> bool {
        let n = (a.distance(b) / 0.1).ceil().max(1.) as i32;
        (0..=n).all(|i| self.free(cell(a.lerp(b, i as f32 / n as f32)), ends))
    }
    /// A* over eight neighbours. The octile bound never overestimates.
    fn route(&self, a: Vec2, b: Vec2) -> Option<Route> {
        use std::cmp::Reverse;
        use std::collections::BinaryHeap;
        let (start, goal, ends) = (cell(a), cell(b), [a, b]);
        if start == goal {
            return Some(Route::new(vec![a, b]));
        }
        let guess = |c: (i32, i32)| {
            let (x, z) = ((c.0 - goal.0).unsigned_abs(), (c.1 - goal.1).unsigned_abs());
            10 * x.max(z) + 4 * x.min(z)
        };
        let mut cost = vec![u32::MAX; SIDE * SIDE];
        let mut from = vec![u32::MAX; SIDE * SIDE];
        let mut heap = BinaryHeap::new();
        cost[index(start)?] = 0;
        index(goal)?;
        heap.push(Reverse((guess(start), start)));
        while let Some(Reverse((f, c))) = heap.pop() {
            let i = index(c)?;
            if c == goal {
                break;
            }
            if f > cost[i] + guess(c) {
                continue;
            }
            for (x, z) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
                let d = (c.0 + x, c.1 + z);
                let Some(j) = index(d) else { continue };
                if !self.free(d, ends) || !self.free((c.0 + x, c.1), ends) || !self.free((c.0, c.1 + z), ends) {
                    continue;
                }
                let g = cost[i] + if x != 0 && z != 0 { 14 } else { 10 };
                if g < cost[j] {
                    cost[j] = g;
                    from[j] = i as u32;
                    heap.push(Reverse((g + guess(d), d)));
                }
            }
        }
        let mut i = index(goal)?;
        if cost[i] == u32::MAX {
            return None;
        }
        let mut way = vec![b];
        while from[i] != u32::MAX {
            i = from[i] as usize;
            way.push(point(((i % SIDE) as i32 - HALF, (i / SIDE) as i32 - HALF)));
        }
        *way.last_mut().unwrap() = a;
        way.reverse();
        // Pull the string tight between corners.
        let (mut tight, mut k) = (vec![a], 0);
        while k + 1 < way.len() {
            let mut far = k + 1;
            for m in k + 2..way.len() {
                if self.clear(way[k], way[m], ends) {
                    far = m;
                }
            }
            tight.push(way[far]);
            k = far;
        }
        Some(Route::new(tight))
    }
}

struct Leg {
    stop: Stop,
    from: Place,
    route: Route,
}
struct Roads {
    town: Town,
    legs: Vec<Vec<Leg>>,
}
static ROADS: OnceLock<Roads> = OnceLock::new();
fn roads(varld: &Varld) -> &'static Roads {
    ROADS.get_or_init(|| {
        let town = Town::survey(varld);
        let legs = (0..RESIDENTS)
            .map(|slot| {
                let day = day(slot);
                let last = day[day.len() - 1].place;
                let before = [last].into_iter().chain(day.iter().map(|s| s.place));
                before
                    .zip(&day)
                    .map(|(from, &stop)| {
                        let (a, b) = (flat(spot(from).0), flat(spot(stop.place).0));
                        let route = town.route(a, b).unwrap_or_else(|| panic!("no road from {from:?} to {stop:?}"));
                        Leg { stop, from, route }
                    })
                    .collect()
            })
            .collect();
        Roads { town, legs }
    })
}
/// Survey the town away from the simulation thread.
pub fn prepare() {
    if ROADS.get().is_none() {
        std::thread::spawn(|| {
            roads(&Varld::ny());
        });
    }
}

// ---- Where everyone is ----
/// One replayed walk. It only ever moves forward, one movement step at a time.
#[derive(Clone)]
struct Walk {
    leg: usize,
    start: f64,
    steps: u32,
    k: Kropp,
    done: bool,
}
#[derive(Clone, Copy, Debug)]
pub struct Now {
    pub k: Kropp,
    pub yaw: f32,
    /// Walk until the replayed walk has reached its place.
    pub act: Syssla,
    pub place: Place,
    pub held: bool,
    start: f64,
    leg: usize,
}
#[derive(Default)]
pub struct Kettle {
    pub holds: Vec<Hold>,
    /// Interruptions this worker has granted and not yet told the heart.
    pub news: Vec<Hold>,
    walks: [Option<Walk>; RESIDENTS],
    detours: [Option<(f64, Route)>; RESIDENTS],
    relay: [Relay; RESIDENTS],
}
/// Steps of a body on a neighbouring worker, waiting to be shown here.
/// They can arrive bunched after a pause. Showing the newest at once would
/// make a steady walk lurch, so each tick shows the next one.
#[derive(Default)]
struct Relay {
    steps: VecDeque<(Spoke, u32)>,
    since: u8,
    last: Option<Vec3>,
    shown: Option<f32>,
}
/// A backlog shrinks by one step in this many ticks.
const EASE: u8 = 6;
/// Two workers' clocks can differ by a tick or so, and the body then covers
/// that many steps at once as it changes hands. A longer gap is a new sighting.
const MISSED: f32 = 4.;
impl Relay {
    fn push(&mut self, s: Spoke, node: u32) {
        let step = kropp::WALK * DT;
        if let Some(from) = self.last.replace(s.pos) {
            let gap = flat(from).distance(flat(s.pos)) / step;
            if gap > 1.5 && gap <= MISSED {
                let n = gap.round() as u32;
                for i in 1..n {
                    let mut between = s.clone();
                    between.pos = from.lerp(s.pos, i as f32 / n as f32);
                    self.steps.push_back((between, node));
                }
            }
        }
        self.steps.push_back((s, node));
    }
    fn next(&mut self) -> Option<(Spoke, u32)> {
        self.since = self.since.saturating_add(1);
        // Nobody hurries on a stair. The drop and two steps at once would show as a hop.
        let level = |h: f32| self.steps.iter().take(2).all(|s| (s.0.pos.y - h).abs() < 0.02);
        if self.steps.len() > 1 && self.since >= EASE && self.shown.is_none_or(level) {
            self.steps.pop_front();
            self.since = 0;
        }
        let next = self.steps.pop_front();
        if let Some(s) = &next {
            self.shown = Some(s.0.pos.y);
        }
        next
    }
}
impl Kettle {
    pub fn learn(&mut self, h: Hold) {
        if self.holds.iter().any(|x| x.slot == h.slot && x.from <= h.from && x.to >= h.to) {
            return;
        }
        note(&mut self.holds, h);
        // News from another worker can concern a moment already replayed.
        if let Some(w) = self.walks.get_mut(h.slot as usize)
            && w.as_ref().is_some_and(|w| h.from < w.start + f64::from(w.steps) * f64::from(DT))
        {
            *w = None;
        }
    }
    fn held(&self, slot: usize, t: f64) -> bool {
        self.holds.iter().any(|h| h.slot as usize == slot && h.from <= t && t < h.to)
    }
    pub fn now(&mut self, slot: usize, tid: f64, varld: &Varld) -> Now {
        let legs = &roads(varld).legs[slot];
        let c = clock(tid);
        let leg = legs.iter().rposition(|l| l.stop.leave <= c).unwrap_or(legs.len() - 1);
        let l = &legs[leg];
        let start = tid - (c - l.stop.leave).rem_euclid(DAY);
        let (goal, yaw) = spot(l.stop.place);
        let want = ((tid - start) / f64::from(DT)) as u32;
        let fits = |w: &Walk| w.leg == leg && (w.start - start).abs() < 0.01 && w.steps <= want + 3;
        let mut w = self.walks[slot].take().filter(fits).unwrap_or_else(|| {
            let (pos, yaw) = spot(l.from);
            Walk { leg, start, steps: 0, k: Kropp { pos, yaw, ork: 100., ..Default::default() }, done: false }
        });
        while w.steps < want && !w.done {
            let t = w.start + f64::from(w.steps) * f64::from(DT);
            w.steps += 1;
            let p = flat(w.k.pos);
            let ind = if self.held(slot, t) { Indata::default() } else { l.route.steer(p, PACE) };
            kropp::steg(&mut w.k, &MANNISKA, &ind, &air(varld, t), false, DT);
            w.done = flat(w.k.pos).distance(l.route.end()) < ARRIVED && flat(w.k.vel).length() < 0.2;
        }
        let mut k = w.k;
        if w.done {
            k = Kropp { pos: goal, yaw, ork: 100., ..Default::default() };
        }
        let now = Now {
            k,
            yaw: k.yaw,
            act: if w.done { l.stop.act } else { Syssla::Walk },
            place: l.stop.place,
            held: !w.done && self.held(slot, tid),
            start,
            leg,
        };
        self.walks[slot] = Some(w);
        now
    }
    /// Stop a walking resident for a few words. The rest of the day absorbs it.
    fn chat(&mut self, slot: usize, tid: f64, now: &Now) {
        if now.act != Syssla::Walk {
            return;
        }
        let used: f64 = self
            .holds
            .iter()
            .filter(|h| h.slot as usize == slot)
            .map(|h| (h.to.min(tid) - h.from.max(now.start)).max(0.))
            .sum();
        let h = Hold { slot: slot as u8, from: tid, to: tid + CHAT.min(CHAT_CAP - used) };
        if h.to > h.from + 0.5 {
            self.learn(h);
            self.news.push(h);
        }
    }
}

fn stat(slot: usize, act: Syssla) -> Arc<Stat> {
    let who = &PEOPLE[slot];
    Arc::new(Stat {
        look: Default::default(),
        namn: who.name.into(),
        drakt: 0,
        vapen: 0,
        rider: None,
        klan: String::new(),
        klanid: 0,
        part: Some(Part { folk: 0, grupp: 0, klan: 0, styrka: 6., markt: false, duell: 0, id: id(slot) }),
        lag: Lag::Folk(0),
        ver: 1 + act as u32,
        bo: Some(Boende { seed: who.seed, syssla: act }),
    })
}

fn turn(from: f32, to: f32, most: f32) -> f32 {
    let d = (to - from + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
    from + d.clamp(-most, most)
}

impl Sim {
    /// A step reported by the worker that owns the body.
    pub fn relayed(&mut self, slot: usize, s: Spoke, node: u32) {
        self.kettle.relay[slot].push(s, node);
    }
    /// Show the next relayed step of everyone who walks on another worker.
    pub fn show_relayed(&mut self) {
        for slot in 0..RESIDENTS {
            if !self.ix.contains_key(&id(slot)) && let Some((s, node)) = self.kettle.relay[slot].next() {
                self.spoken.insert(id(slot), (s, node, self.tid));
            }
        }
    }
    /// A body can cross to this worker while its last relayed steps still wait.
    /// Viewers see those first, so arriving never skips a piece of the road.
    /// Call this after telling the neighbours where the body really is.
    pub fn ease_arrivals(&mut self) {
        for slot in 0..RESIDENTS {
            if self.kettle.relay[slot].steps.is_empty() || !self.ix.contains_key(&id(slot)) {
                continue;
            }
            let node = self.nod;
            if let Some(real) = self.syn.iter_mut().find(|s| s.egen && s.s.id == id(slot)) {
                let relay = &mut self.kettle.relay[slot];
                relay.push(real.s.clone(), node);
                if let Some((shown, _)) = relay.next() {
                    real.s = shown;
                }
            }
        }
    }
    pub fn resident_now(&mut self, slot: usize) -> Now {
        self.kettle.now(slot, self.tid, &self.varld)
    }
    /// A body for someone who is due in a cell this worker has just loaded.
    pub fn resident_body(&mut self, slot: usize) -> Varelse {
        let now = self.resident_now(slot);
        let mut e = Varelse::ny(id(slot), PEOPLE[slot].sort, 0, now.k.pos);
        e.k = now.k;
        e.yaw = now.yaw;
        e.nr = slot as u16;
        e.hem = spot(Place::Bed(PEOPLE[slot].home, PEOPLE[slot].bed)).0;
        e.stat = stat(slot, now.act);
        e
    }
    pub(crate) fn resident_step(&mut self, e: &mut Varelse, slot: usize) {
        let now = self.resident_now(slot);
        let roads = roads(&self.varld);
        let route = &roads.legs[slot][now.leg].route;
        let p = flat(e.k.pos);
        let (goal, facing) = spot(now.place);
        let mut detour = self.kettle.detours[slot].take().filter(|d| d.0 == now.start);
        // Something outside the timetable moved the body. Walk back, never jump.
        if detour.is_none() && route.progress(p).1 > 1. {
            detour = roads.town.route(p, flat(goal)).map(|r| (now.start, r));
        }
        let way = detour.as_ref().map_or(route, |d| &d.1);
        let gone = way.progress(p).0;
        let due = if detour.is_some() || now.act != Syssla::Walk { way.length() } else { way.progress(flat(now.k.pos)).0 };
        let wait = now.held && gone > due - 0.05;
        let mut ind = Indata { knappar: knapp::WALK, ..Default::default() };
        if !wait {
            ind = way.steer(p, (PACE + (due - gone) * 0.03).clamp(LEAN.0, LEAN.1));
        }
        self.kettle.detours[slot] = detour;
        let mut k = e.k;
        k.ork = 100.;
        self.med(0, k.pos, |o| kropp::steg(&mut k, &MANNISKA, &ind, o, false, DT));
        e.k = k;
        let there = flat(k.pos).distance(flat(goal)) < AT_HAND;
        let act = if now.held {
            Syssla::Talk
        } else if there {
            now.act
        } else {
            Syssla::Walk
        };
        let heading = if now.held {
            let mut near = (9f32, None);
            self.nara(0, k.pos, 4., |x| {
                let d = x.s.pos.distance_squared(k.pos);
                if x.s.sort == Sort::Spelare && d < near.0 {
                    near = (d, Some(flat(x.s.pos - k.pos)));
                }
            });
            near.1.map_or(e.yaw, |d| d.x.atan2(d.y))
        } else if act != Syssla::Walk {
            facing
        } else if ind.dir.length() > 0.2 {
            k.yaw
        } else {
            e.yaw
        };
        e.yaw = turn(e.yaw, heading, 7. * DT);
        if e.stat.bo.is_none_or(|b| b.syssla != act) {
            e.stat = stat(slot, act);
        }
    }
    /// Answer by name. The line follows what the resident is doing.
    pub(crate) fn resident_reply(&mut self, e: &Varelse, slot: usize, to: u64) {
        let now = self.resident_now(slot);
        self.kettle.chat(slot, self.tid, &now);
        let doing = match now.act {
            Syssla::Walk => "walk",
            Syssla::Sleep => "sleep",
            Syssla::Eat => "eat",
            _ => "work",
        };
        let nyckel = if doing == "sleep" { "kettle_sleep".into() } else { format!("kettle_{slot}_{doing}") };
        self.till.push((to, TillKlient::Tal { vem: e.stat.namn.clone(), nyckel }));
    }
}

#[cfg(test)]
mod tests;
