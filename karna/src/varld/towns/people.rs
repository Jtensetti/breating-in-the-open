//! Everyone who sleeps in the outer districts. A bed is a person: its
//! address gives an identity, a family, a body, a trade and a daily round.
//! Where somebody is follows from the shared clock and the surveyed streets,
//! so nobody is simulated while nobody looks, and nobody can vanish, start
//! over or trade places when a traveller leaves and comes back.
use super::errands::{Address, Network, assign, nearest, survey};
use super::*;
use crate::brus::Slump;
use crate::kropp::ground::rain;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};
use std::sync::OnceLock;

/// Seconds of the shared clock in a day, and in one of its hours.
pub const DAY: f64 = 1440.;
pub const HOUR: f32 = 60.;
/// The clock starts at this part of a day, as the sky draws it.
const START: f64 = 0.36 * DAY;
/// The hours when a town lights its windows.
pub fn dark(time: f64) -> bool { !(0.27..0.75).contains(&(time / DAY + 0.36).fract()) }
/// Rain that sends people in, between a drizzle at 0 and a downpour at 1.
pub const SHOWER: f32 = 0.25;
/// Longest walk to a workbench or a neighbour, in seconds.
const LONGEST: f32 = 200.;
/// Longest walk to the older town on a free day, in metres. There and back fits before supper.
const EXCURSION: f32 = 340.;
/// Nobody is ever farther from home than this, in metres.
pub const STRAY: f32 = EXCURSION + 10.;

#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug, PartialOrd, Ord)]
pub enum Race {
    Elves,
    Knytlings,
    Wingfolk,
    Shadowfolk,
    Hornfolk,
    Birdfolk,
    Foxfolk,
    Bearfolk,
}
pub const RACES: [Race; 8] = {
    use Race::*;
    [Elves, Knytlings, Wingfolk, Shadowfolk, Hornfolk, Birdfolk, Foxfolk, Bearfolk]
};
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug, PartialOrd, Ord)]
pub enum Body {
    Woman,
    Man,
    Child,
}
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug, PartialOrd, Ord)]
pub enum Kin {
    Head,
    Partner,
    Child,
    Elder,
    Lodger,
}
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug, PartialOrd, Ord)]
pub enum Doing {
    Sleep,
    Dress,
    Cook,
    Eat,
    Walk,
    Work,
    Talk,
    Shop,
    Play,
    Rest,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Person {
    pub home: Address,
    pub given: &'static str,
    pub family: String,
    pub kin: Kin,
    pub age: u8,
    pub race: Race,
    pub body: Body,
    /// Home region in the order of `varld::REGION`. It never follows from race.
    pub faction: u8,
    /// Sociable, brisk and changeable, each from 0 to 1.
    pub temper: [f32; 3],
    /// Picks one outfit among those that fit.
    pub look: u32,
}
impl Person {
    pub fn id(&self) -> u64 {
        id(self.home)
    }
    pub fn speed(&self) -> f32 {
        let age = match self.age {
            0..=8 => 0.80,
            9..=14 => 0.95,
            65.. => 0.80,
            _ => 1.,
        };
        (1.18 + 0.22 * self.temper[1]) * age
    }
    /// One number from 0 to 1 that sets their build and dyes. Golden steps keep
    /// a family apart even when they wear the same cut.
    pub fn own(&self) -> f32 {
        (self.look as f64 * 0.618_034).fract() as f32
    }
    fn works(&self) -> bool {
        (15..70).contains(&self.age)
    }
}
/// Below 2^48, so it also survives a script's double.
pub fn id(a: Address) -> u64 {
    (a.seed as u64) << 16 | (a.floor as u64) << 8 | a.slot as u64
}
pub fn address(id: u64) -> Option<Address> {
    let seed = u32::try_from(id >> 16).ok()?;
    Some(Address { seed, floor: (id >> 8) as u8, slot: id as u8 })
}

const GIVEN: [&str; 72] = [
    "Abel", "Alda", "Anse", "Arlo", "Bettin", "Birk", "Bram", "Brisa", "Cade", "Cass", "Clove", "Corin",
    "Dace", "Darra", "Della", "Doran", "Edda", "Ellis", "Emmer", "Esk", "Fenn", "Fern", "Finch", "Garrick",
    "Gilly", "Greta", "Hale", "Hazel", "Hollis", "Ida", "Ines", "Isak", "Jory", "Juna", "Kell", "Kerrin",
    "Lark", "Leda", "Linden", "Lorne", "Mab", "Maren", "Marl", "Milo", "Nell", "Nessa", "Noll", "Odd",
    "Olla", "Oswin", "Perrin", "Petra", "Quill", "Rafe", "Reed", "Rilla", "Rowan", "Sable", "Senna", "Silas",
    "Sorrel", "Tansy", "Teasel", "Thea", "Tilde", "Ulf", "Vera", "Vinn", "Wilf", "Willa", "Yarrow", "Zeb",
];
const FRONT: [&str; 40] = [
    "Alder", "Ash", "Barley", "Bell", "Birch", "Bramble", "Brass", "Bristle", "Candle", "Clay", "Copper", "Crock",
    "Elder", "Ember", "Flax", "Frost", "Gale", "Gravel", "Hemp", "Hollow", "Kettle", "Lamp", "Larch", "Mill",
    "Moss", "Oat", "Pebble", "Pitch", "Reed", "Rope", "Rush", "Salt", "Slate", "Soot", "Stone", "Tallow",
    "Thistle", "Thread", "Wattle", "Weather",
];
const BACK: [&str; 32] = [
    "bank", "beck", "bridge", "brook", "by", "combe", "croft", "dale", "er", "fell", "field", "ford",
    "gate", "hand", "hay", "holt", "hook", "ley", "lock", "man", "mark", "mere", "ridge", "shaw",
    "smith", "stead", "step", "wain", "ward", "well", "wick", "wright",
];

fn beds(b: &Building, floor: u8) -> usize {
    let mut n = 0;
    if room_use(b, floor).sleeps() {
        stations(b, |s| n += usize::from(s.floor == floor && s.kind == StationKind::Bed));
    }
    n
}

/// The family on one domestic floor, in the order of their beds.
pub fn household(town: &Town, b: &Building, floor: u8) -> Vec<Person> {
    let mut r = Slump((b.seed as u64) << 8 | floor as u64);
    let family = format!("{}{}", FRONT[r.n(FRONT.len())], BACK[r.n(BACK.len())]);
    let near = (0..4u8)
        .max_by(|&i, &j| {
            let toward = |i: u8| town.centre.dot(crate::varld::REGION[i as usize].mitt);
            toward(i).total_cmp(&toward(j))
        })
        .unwrap();
    let faction = |r: &mut Slump| if r.f() < 0.72 { near } else { r.n(4) as u8 };
    let kinship = faction(&mut r);
    let head_age = 22 + r.n(42) as u8;
    let family_floor = room_use(b, floor) == RoomUse::Home;
    let couple = r.f() < 0.78 && family_floor;
    let mut races = [RACES[r.n(8)]; 2];
    if couple && r.f() < 0.15 {
        races[1] = RACES[r.n(8)];
    }
    let head = if r.f() < 0.5 { Body::Woman } else { Body::Man };
    let mut used = vec![];
    let wardrobe = r.nasta() as u32;
    (0..beds(b, floor) as u8)
        .map(|slot| {
            let roll = r.f();
            let kin = match slot {
                _ if !family_floor => Kin::Lodger,
                0 => Kin::Head,
                1 if couple => Kin::Partner,
                _ if roll < 0.62 && head_age < 58 => Kin::Child,
                _ if roll < 0.80 && head_age < 50 => Kin::Elder,
                _ => Kin::Lodger,
            };
            let age = match kin {
                Kin::Head => head_age,
                Kin::Partner => head_age.saturating_sub(5).max(20) + r.n(10) as u8,
                Kin::Child => 3 + r.n((head_age as usize - 20).clamp(2, 24)) as u8,
                Kin::Elder => head_age + 20 + r.n(14) as u8,
                Kin::Lodger => 17 + r.n(50) as u8,
            };
            let grown = if r.f() < 0.5 { Body::Woman } else { Body::Man };
            let body = match kin {
                _ if age < 15 => Body::Child,
                Kin::Head => head,
                Kin::Partner if r.f() < 0.92 => [Body::Man, Body::Woman][head as usize],
                Kin::Partner => head,
                _ => grown,
            };
            let mut name = r.n(GIVEN.len());
            while used.contains(&name) {
                name = (name + 1) % GIVEN.len();
            }
            used.push(name);
            let lodger = kin == Kin::Lodger;
            Person {
                home: Address { seed: b.seed, floor, slot },
                given: GIVEN[name],
                family: if lodger {
                    format!("{}{}", FRONT[r.n(FRONT.len())], BACK[r.n(BACK.len())])
                } else {
                    family.clone()
                },
                kin,
                age,
                race: match kin {
                    Kin::Head | Kin::Elder => races[0],
                    Kin::Partner => races[1],
                    Kin::Child => races[r.n(2)],
                    Kin::Lodger => RACES[r.n(8)],
                },
                body,
                faction: if lodger { faction(&mut r) } else { kinship },
                temper: [r.f(), r.f(), r.f()],
                // Neighbouring numbers, so a family does not dress alike.
                look: wardrobe.wrapping_add(slot as u32),
            }
        })
        .collect()
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Spot {
    pub at: Vec3,
    /// Horizontal unit direction.
    pub facing: Vec2,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Now {
    pub at: Spot,
    pub doing: Doing,
    /// On the street the height follows the survey, not each stone.
    pub indoors: bool,
    /// Where this person is headed or already is, and what for.
    pub goal: Spot,
    pub plan: Doing,
    /// On the way back from a shop, with both arms full.
    pub laden: bool,
}

/// Marks from the middle of one floor to the middle of another.
#[derive(Clone, Debug, Default)]
struct Route {
    points: Vec<Vec3>,
    street: std::ops::Range<usize>,
}
#[derive(Clone, Debug)]
struct Path {
    points: Vec<Vec3>,
    walked: Vec<f32>,
    street: (f32, f32),
}
impl Path {
    /// Keep to the right in the street. Bends share one offset, so nobody
    /// jumps sideways where two chords meet.
    fn new(mut points: Vec<Vec3>, street: std::ops::Range<usize>, side: f32) -> Self {
        let old = points.clone();
        for i in street.clone() {
            let way = |a: Vec3, b: Vec3| (b - a).with_y(0.).normalize_or_zero();
            let before = way(old[i.saturating_sub(1)], old[i]);
            let after = way(old[i], old[(i + 1).min(old.len() - 1)]);
            let d = (before + after).normalize_or_zero();
            points[i] += vec3(-d.z, 0., d.x) * side;
        }
        let mut walked = vec![0.; points.len()];
        for i in 1..points.len() {
            walked[i] = walked[i - 1] + points[i].distance(points[i - 1]);
        }
        let street = if street.is_empty() { (f32::MAX, f32::MAX) } else { (walked[street.start], walked[street.end - 1]) };
        Path { points, walked, street }
    }
    fn length(&self) -> f32 {
        *self.walked.last().unwrap()
    }
    fn at(&self, s: f32) -> (Spot, bool) {
        let i = self.walked.partition_point(|&d| d <= s).clamp(1, self.points.len() - 1);
        let (a, b) = (self.points[i - 1], self.points[i]);
        let t = (s - self.walked[i - 1]) / (self.walked[i] - self.walked[i - 1]).max(1e-4);
        let facing = vec2(b.x - a.x, b.z - a.z).normalize_or(Vec2::Y);
        // Far from the origin a.lerp(b) loses centimetres. The chord does not.
        (Spot { at: a + (b - a) * t.clamp(0., 1.), facing }, !(self.street.0..=self.street.1).contains(&s))
    }
}

/// Where in the day's round. The first four share the floor at home.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Place {
    Bed,
    Bedside,
    Table,
    Hearth,
    Gate,
    Bench,
    Outing,
    /// Outside a shop or an inn in the older town.
    Abroad,
}
/// Walk the path, then stay until the given second after getting up.
#[derive(Clone, Debug)]
struct Leg {
    start: f32,
    path: Path,
    spot: Spot,
    doing: Doing,
    outside: bool,
}

/// A person with the places and streets of their day worked out.
#[derive(Clone, Debug)]
pub struct Life {
    pub person: Person,
    pub work: Option<(Address, RoomUse)>,
    /// A shop counter for a grown person, the neighbours for everyone else.
    pub outing: Option<Address>,
    /// A shop or an inn in the older town, for grown people on a free day.
    pub abroad: Option<Address>,
    /// Nobody in this house is ever farther from it, in metres.
    pub reach: f32,
    /// Mouth of the hearth on their floor.
    pub hearth: Vec3,
    home: &'static Building,
    /// In the order of `Place`. Routes begin with the gate.
    spots: [Option<(&'static Building, Spot)>; 8],
    routes: [Option<Route>; 4],
    today: Option<(i64, Vec<Leg>)>,
}

/// Getting up, meals and evenings differ between the home regions.
/// Hours added to the morning, and the pull of an evening out.
const CUSTOM: [(f32, f32); 4] = [(-0.4, 0.40), (0.1, 0.30), (-0.8, 0.15), (0.8, 0.55)];

impl Life {
    /// How hard the day's work is on cloth, from 0 to 1. Ledgers pay for a new
    /// coat, a forge burns holes in the old one.
    pub fn toil(&self) -> f32 {
        use RoomUse::*;
        match self.work.map(|w| w.1) {
            Some(CountingHouse | Archive | School | SongHouse | WakeHouse) => 0.1,
            Some(Market | Watch) => 0.3,
            Some(Bakery | Dairy | SeedStore | WoolHouse | Kitchen) => 0.5,
            Some(Laundry | CiderPress | NetLoft) => 0.7,
            Some(Smithy | Cooperage) => 0.9,
            Some(Home | Dormitory | Barracks) | None => 0.45,
        }
    }
    /// Second of the day at which this person gets up.
    fn wake(&self) -> f32 {
        let p = &self.person;
        let mut r = Slump(p.id() ^ 0x5eed);
        let (custom, _) = CUSTOM[p.faction as usize];
        let usual = r.mellan(5., 7.2) + custom;
        let odd = r.f();
        let hour = match self.work {
            Some((_, RoomUse::School)) => usual,
            // Lamps, ovens and ledgers need hands while the street sleeps.
            Some(_) if odd < 0.09 => r.mellan(15., 18.),
            Some(_) if odd < 0.20 => r.mellan(9., 12.),
            Some((_, RoomUse::Bakery | RoomUse::Dairy | RoomUse::Kitchen)) => usual - 2.,
            Some(_) => usual,
            None => usual + r.mellan(0.5, 2.),
        };
        hour * HOUR
    }
    fn spot(&self, p: Place) -> (&'static Building, Spot) {
        self.spots[p as usize].unwrap()
    }
    fn path(&self, from: Place, to: Place) -> Path {
        let across = |p: Place| {
            // The aisle down the middle of a floor is always clear.
            let (b, spot) = self.spot(p);
            let q = b.local(spot.at);
            let floor = b.local(self.spot(if p == Place::Bed { Place::Bedside } else { p }).1.at).y;
            [b.world(vec3(0., floor, q.z)), spot.at]
        };
        let away = |p: Place| (p as usize).checked_sub(Place::Gate as usize);
        let side = 0.35 + 0.4 * self.person.temper[2];
        if from == to {
            let at = self.spot(to).1.at;
            return Path::new(vec![at, at], 0..0, 0.);
        }
        let Some(k) = away(from).or(away(to)) else {
            let (a, b) = (self.spot(from).1.at, self.spot(to).1.at);
            if matches!((from, to), (Place::Bed, Place::Bedside) | (Place::Bedside, Place::Bed)) {
                return Path::new(vec![a, b], 0..0, 0.);
            }
            let [m, _] = across(from);
            let [n, _] = across(to);
            return Path::new(vec![a, m, n, b], 0..0, 0.);
        };
        let route = self.routes[k].as_ref().unwrap();
        let mut points = route.points.clone();
        let mut street = route.street.clone();
        let back = away(from).is_some();
        if back {
            points.reverse();
            street = points.len() - street.end..points.len() - street.start;
        }
        let mut whole = vec![self.spot(from).1.at];
        let open = |p| matches!(p, Place::Gate | Place::Abroad);
        if !open(from) {
            whole.push(across(from)[0]);
        }
        let shift = whole.len();
        whole.extend(points);
        if !open(to) {
            whole.push(across(to)[0]);
        }
        whole.push(self.spot(to).1.at);
        Path::new(whole, street.start + shift..street.end + shift, side)
    }
    fn plan(&self, day: i64) -> Vec<Leg> {
        use Doing::*;
        let p = &self.person;
        let mut r = Slump(p.id().wrapping_mul(31) ^ day as u64);
        let mut legs: Vec<Leg> = vec![];
        let (mut now, here) = (0., std::cell::Cell::new(Place::Bed));
        let trip = self.outing.map_or(0., |_| 2. * self.path(Place::Table, Place::Outing).length() / p.speed());
        let away = self.abroad.map(|_| 2. * self.path(Place::Table, Place::Abroad).length() / p.speed());
        // The clock everybody shares, when this person's day began.
        let dawn = day as f64 * DAY - START + self.wake() as f64;
        let mut go = |mut stay: f32, mut doing, mut to: Place| {
            let mut path = self.path(here.get(), to);
            // Nobody stands about in a shower. They stay in when one is less than
            // 70 seconds off, and go home when it finds them outside.
            if matches!(to, Place::Gate | Place::Abroad) {
                let there = dawn + (now + path.length() / p.speed()) as f64;
                let at = self.spot(to).1.at;
                let dry = (0..stay.max(70.) as u32).step_by(2).find(|&s| rain(at, there + s as f64) > SHOWER);
                match dry {
                    Some(s) if s < 70 && here.get() != to => {
                        (doing, to) = (Rest, Place::Table);
                        path = self.path(here.get(), to);
                    }
                    Some(s) => stay = stay.min(s as f32),
                    None => {}
                }
            }
            let start = now;
            now += path.length() / p.speed() + stay;
            here.set(to);
            legs.push(Leg { start, path, spot: self.spot(to).1, doing, outside: matches!(to, Place::Gate | Place::Abroad) });
            now
        };
        // Whoever has the first bed keeps the fire.
        let cooks = p.home.slot == 0;
        go(r.mellan(12., 25.), Dress, Place::Bedside);
        if cooks {
            go(r.mellan(18., 30.), Cook, Place::Hearth);
        }
        let fed = go(r.mellan(25., 45.), Eat, Place::Table);
        let free = (day + p.look as i64).rem_euclid(6) == 0;
        let grown = p.age >= 15;
        let errand = if p.works() { Shop } else { Talk };
        let bedtime = DAY as f32 - r.mellan(430., 500.);
        if self.work.is_some() && !free {
            let shift = r.mellan(145., 180.);
            go(shift, Work, Place::Bench);
            go(r.mellan(25., 40.), Talk, Place::Bench);
            go(shift, Work, Place::Bench);
        } else {
            let mut spent = 0.;
            // Off to the older town, if there is time to be home for supper.
            if free && away.is_some_and(|w| fed + w + 130. + 45. + 130. < bedtime) {
                go(r.mellan(40., 70.), Shop, Place::Abroad);
                go(r.mellan(30., 60.), Talk, here.get());
                spent = go(r.mellan(25., 45.), Eat, Place::Table);
            }
            // The longest round below, then supper and the walk to bed.
            while spent == 0. || spent + trip + 330. + 130. < bedtime {
                if self.outing.is_some() {
                    go(r.mellan(45., 100.), errand, Place::Outing);
                    go(r.mellan(15., 40.), Rest, Place::Table);
                }
                go(r.mellan(60., 110.), if grown { Talk } else { Play }, Place::Gate);
                spent = go(r.mellan(25., 45.), Eat, Place::Table);
            }
        }
        if cooks {
            go(r.mellan(18., 30.), Cook, Place::Hearth);
        }
        let mut evening = go(r.mellan(35., 55.), Eat, Place::Table);
        if self.outing.is_some() && !free && r.f() < CUSTOM[p.faction as usize].1 + 0.5 * p.temper[0] {
            if evening + trip + 60. < bedtime {
                go(40., errand, Place::Outing);
                evening = go(0., Rest, Place::Table);
            }
        }
        go((bedtime - evening).max(5.), Rest, Place::Table);
        go(20., Dress, Place::Bedside);
        go(0., Sleep, Place::Bed);
        legs
    }
    /// Where the shared clock puts this person.
    pub fn at(&mut self, clock: f64) -> Now {
        let t = clock + START - self.wake() as f64;
        let day = t.div_euclid(DAY) as i64;
        let t = t.rem_euclid(DAY) as f32;
        if self.today.as_ref().is_none_or(|d| d.0 != day) {
            self.today = Some((day, self.plan(day)));
        }
        let legs = &self.today.as_ref().unwrap().1;
        let i = legs.partition_point(|l| l.start <= t).max(1) - 1;
        let leg = &legs[i];
        let s = (t - leg.start) * self.person.speed();
        let (at, indoors, doing) = if s < leg.path.length() {
            let (at, indoors) = leg.path.at(s);
            (at, indoors, Doing::Walk)
        } else {
            (leg.spot, !leg.outside, leg.doing)
        };
        Now { at, doing, indoors, goal: leg.spot, plan: leg.doing, laden: doing == Doing::Walk && i > 0 && legs[i - 1].doing == Doing::Shop }
    }
    /// The bench they stand at just now, for whoever wants to trade.
    pub fn bench(&self, now: &Now) -> Option<Address> {
        self.work.filter(|w| !super::trade::deals(w.1).is_empty() && now.indoors && matches!(now.doing, Doing::Work | Doing::Talk)).map(|w| w.0)
    }
    pub fn home(&self) -> &'static Building {
        self.home
    }
    pub fn workplace(&self) -> Option<&'static Building> {
        self.spots[Place::Bench as usize].map(|s| s.0)
    }
}

/// One outer district with its streets, homes and jobs.
pub struct District {
    pub town: &'static Town,
    net: Network,
    first: Vec<usize>,
    work: HashMap<Address, Address>,
    shops: Vec<Option<(u32, Address)>>,
    older: Vec<Option<(u32, Address)>>,
}
impl District {
    fn new(town: &'static Town) -> Self {
        let mut net = survey(town).unwrap_or_else(|seed| panic!("{}: no road from {seed}", town.name));
        let mut first = vec![0; town.buildings.len()];
        for (i, &(b, floor)) in net.floors.iter().enumerate() {
            if floor == 0 {
                first[b] = net.points.len() + i;
            }
        }
        let (mut works, mut pupils) = (HashMap::new(), HashSet::new());
        for (b, floor) in net.floors.iter().map(|&(b, f)| (&town.buildings[b], f)) {
            for p in household(town, b, floor) {
                works.insert(p.home, p.works());
                if (6..15).contains(&p.age) {
                    pupils.insert(p.home);
                }
            }
        }
        let (grown, small): (Vec<_>, _) = std::mem::take(&mut net.beds).into_iter().partition(|s| works[&s.1]);
        let mut work = HashMap::new();
        let small = small.into_iter().filter(|s| pupils.contains(&s.1)).collect();
        assign(&net.graph, small, std::mem::take(&mut net.seats), |home, seat| {
            if let Some((seat, _)) = seat.filter(|s| s.1 < LONGEST * 0.94) {
                work.insert(home, seat);
            }
        });
        assign(&net.graph, grown, std::mem::take(&mut net.jobs), |home, job| {
            // The slowest walker covers 0.94 metres in a second.
            if let Some((job, _)) = job.filter(|j| j.1 < LONGEST * 0.94) {
                work.insert(home, job);
            }
        });
        let shops = nearest(&net.graph, std::mem::take(&mut net.visits));
        let older = nearest(&net.graph, std::mem::take(&mut net.old));
        District { town, net, first, work, shops, older }
    }
    fn building(&self, seed: u32) -> Option<&'static Building> {
        self.town.buildings.get(seed as usize % 1_000_000).filter(|b| b.seed == seed)
    }
    pub fn employed(&self) -> usize {
        self.work.len()
    }
    fn node(&self, a: Address) -> usize {
        self.first[a.seed as usize % 1_000_000] + a.floor as usize
    }
    /// The shop or inn in the older town that this house can walk to.
    fn older(&self, b: &Building) -> Option<Address> {
        self.older[self.first[b.seed as usize % 1_000_000]].filter(|o| o.0 < (EXCURSION * 1000.) as u32).map(|o| o.1)
    }
    /// How far anybody in this house strays from it, in metres.
    pub fn reach(&self, b: &Building) -> f32 {
        if self.older(b).is_some() { STRAY } else { LONGEST }
    }
    fn route(&self, from: usize, to: usize, limit: f32) -> Option<Route> {
        let limit = (limit * 1000.) as u32;
        let mut came: HashMap<usize, usize> = HashMap::new();
        let mut best = HashMap::from([(from, 0u32)]);
        let mut queue = BinaryHeap::from([Reverse((0u32, from))]);
        while let Some(Reverse((cost, i))) = queue.pop() {
            if i == to {
                break;
            }
            if cost > best[&i] {
                continue;
            }
            for &(j, d) in &self.net.graph[i] {
                let c = cost + d;
                if c <= limit && best.get(&j).is_none_or(|&old| c < old) {
                    best.insert(j, c);
                    came.insert(j, i);
                    queue.push(Reverse((c, j)));
                }
            }
        }
        best.get(&to)?;
        let mut nodes = vec![to];
        while let Some(&i) = came.get(nodes.last().unwrap()) {
            nodes.push(i);
        }
        nodes.reverse();
        let marks = self.net.points.len();
        let mut points = vec![];
        let mut street = 0..0;
        for (k, &i) in nodes.iter().enumerate() {
            let floor = |i: usize| i.checked_sub(marks).map(|i| self.net.floors[i]);
            let Some((b, level)) = floor(i) else {
                if street.is_empty() {
                    street.start = points.len();
                }
                points.push(self.net.points[i]);
                street.end = points.len();
                continue;
            };
            let b = &self.town.buildings[b];
            let hub = |level: u8| b.world(Vec3::Y * (level as f32 * STOREY));
            let threshold = b.world(vec3(0., 0., b.hz + 0.5));
            let before = k.checked_sub(1).map(|k| nodes[k]);
            match before.map(floor) {
                None => {}
                Some(None) => points.push(threshold),
                Some(Some((_, last))) => {
                    let (foot, head) = stair(b);
                    let y = Vec3::Y * (last.min(level) as f32 * STOREY);
                    // Level on the landings. Only the run between them climbs.
                    let edge = |p: Vec3| p.with_z(p.z.signum() * RUN * 0.5);
                    let mut flight = [foot.with_x(0.), foot, edge(foot), edge(head), head, head.with_x(0.)];
                    if level < last {
                        flight.reverse();
                    }
                    points.extend(flight.map(|p| b.world(p + y)));
                }
            }
            points.push(hub(level));
            if nodes.get(k + 1).is_some_and(|&n| n < marks) {
                points.push(threshold);
            }
        }
        Some(Route { points, street })
    }
    /// Everybody on one floor of a house. Shops and halls have no beds.
    pub fn family(&self, b: &'static Building, floor: u8) -> Vec<Life> {
        household(self.town, b, floor).into_iter().map(|p| self.life(b, p)).collect()
    }
    fn life(&self, b: &'static Building, person: Person) -> Life {
        let Address { floor, slot, .. } = person.home;
        let (mut spots, mut routes) = ([None; 8], [const { None }; 4]);
        let mut put = |p: Place, b: &'static Building, at: Vec3, toward: Vec3| {
            let d = b.world(toward) - b.world(at);
            spots[p as usize] = Some((b, Spot { at: b.world(at), facing: vec2(d.x, d.z).normalize_or(Vec2::Y) }));
        };
        stations(b, |s| {
            if (s.floor, s.slot) == (floor, slot) {
                put(Place::Bedside, b, s.stand, s.fixture.centre);
                // The pillow lies against the outer wall.
                let c = s.fixture.centre;
                put(Place::Bed, b, c + Vec3::Y * s.fixture.half.y, c + vec3(0., 0., c.z - s.stand.z));
            }
        });
        let (mut table, mut hearth) = (None, None);
        fittings(b, floor, |p| match p.tag {
            Tag::Table => table = Some(p),
            Tag::Hearth => hearth = Some(p),
            _ => {}
        });
        let (table, hearth) = (table.unwrap(), hearth.unwrap());
        let y = floor as f32 * STOREY;
        // Three to a bench on either side.
        let seat = |slot: u8| {
            let end = if slot & 1 == 0 { -1.08 } else { 1.08 };
            let along = (slot / 2) as f32 - 1.;
            table.centre.with_y(y) + vec3(along * (table.half.x - 0.24), 0., end)
        };
        let q = seat(slot);
        put(Place::Table, b, q, q.with_z(table.centre.z));
        let side = -hearth.centre.x.signum();
        let mouth = b.world(hearth.centre + vec3(side * (hearth.half.z + 0.08), 0., 0.));
        put(Place::Hearth, b, vec3(hearth.centre.x + side * (hearth.half.z + 0.45), y, hearth.centre.z), hearth.centre);
        let gate = |slot: u8, floor: u8| vec3((slot as f32 - 2.5) * 0.75, -b.rise, b.hz + 2.35 + 0.65 * floor as f32);
        put(Place::Gate, b, gate(slot, floor), gate(slot, floor) + vec3(2.5 - slot as f32, 0., 0.7));

        let from = self.node(person.home);
        let door = |b: &Building| {
            let i = self.first[b.seed as usize % 1_000_000];
            self.net.graph[i].iter().map(|n| n.0).find(|&n| n < self.net.points.len()).unwrap()
        };
        routes[0] = self.route(from, door(b), LONGEST);
        let work = self.work.get(&person.home).and_then(|&job| {
            let at = self.building(job.seed)?;
            let mut room = None;
            stations(at, |s| {
                if (s.floor, s.slot) == (job.floor, job.slot) {
                    put(Place::Bench, at, s.stand, s.fixture.centre);
                    room = Some(s.room);
                }
            });
            routes[1] = self.route(from, self.node(job), LONGEST);
            routes[1].is_some().then_some((job, room?))
        });
        let outing = if person.works() {
            self.shops[from].and_then(|(_, shop)| {
                let at = self.building(shop.seed)?;
                stations(at, |s| {
                    if (s.floor, s.slot) == (shop.floor, shop.slot) {
                        // shortcut: four places in a queue, give counters a ledger when players can jump one
                        let turn = 1. - 0.26 * (slot & 3) as f32;
                        let q = s.stand * vec3(turn, 1., 1.);
                        put(Place::Outing, at, q, s.fixture.centre);
                    }
                });
                routes[2] = self.route(from, self.node(shop), LONGEST);
                routes[2].is_some().then_some(shop)
            })
        } else {
            // The houses on either side of a party line keep each other company.
            let other = self.town.buildings.get((b.seed as usize % 1_000_000) ^ 1).filter(|o| room_use(o, 0) == RoomUse::Home && beds(o, 0) > 0);
            other.and_then(|o| {
                let mut top = None;
                fittings(o, 0, |p| if p.tag == Tag::Table { top = Some(p) });
                let t = top?;
                let q = vec3(t.centre.x.signum() * 0.55, 0., (slot as f32 - 2.5) * 0.6);
                put(Place::Outing, o, q, t.centre);
                let to = Address { seed: o.seed, floor: 0, slot: 0 };
                routes[2] = self.route(from, self.node(to), LONGEST).filter(|r| {
                    r.points.windows(2).map(|w| w[0].distance(w[1])).sum::<f32>() < LONGEST * 0.45
                });
                routes[2].is_some().then_some(to)
            })
        };
        let abroad = self.older(b).filter(|_| person.age >= 15).and_then(|shop| {
            let old = all().iter().find(|t| t.layer == self.town.layer && t.centre == self.town.centre)?;
            let at = old.buildings.iter().find(|o| o.seed == shop.seed)?;
            // Room for a small crowd on this side of the street, clear of stalls and walls.
            let mut r = Slump(person.id() ^ 0x01d);
            let clear = |q: Vec3| {
                let (p, mut near) = (at.world(q), vec![]);
                obstacles(p, 1.2, &mut near);
                near.iter().all(|h| h.avst(p.x, p.z).0 > 0.4 || h.y1 < p.y + 0.25 || h.y0 > p.y + 2.3)
            };
            let q = (0..12)
                .map(|_| vec3(r.mellan(-5., 5.), -at.rise, at.hz + r.mellan(2.2, 4.2)))
                .find(|&q| clear(q) && clear(q.lerp(vec3(0., q.y, at.hz + 2.35), 0.5)))
                .unwrap_or(vec3(0., -at.rise, at.hz + 2.35));
            put(Place::Abroad, at, q, vec3(0., 0., at.hz));
            let mark = self.net.points.iter().position(|p| {
                let door = at.world(vec3(0., 0., at.hz + 2.35));
                vec2(p.x - door.x, p.z - door.z).length() < 0.06
            })?;
            routes[3] = self.route(from, mark, EXCURSION + 60.);
            routes[3].is_some().then_some(shop)
        });
        let reach = self.reach(b);
        Life { person, work, outing, abroad, reach, hearth: mouth, home: b, spots, routes, today: None }
    }
}

/// Built on first use. Ask from a worker thread.
pub fn district(i: usize) -> &'static District {
    static DISTRICTS: OnceLock<Vec<OnceLock<District>>> = OnceLock::new();
    let all = DISTRICTS.get_or_init(|| outer().iter().map(|_| OnceLock::new()).collect());
    all[i].get_or_init(|| District::new(&outer()[i]))
}
fn lookup(a: Address) -> Option<(usize, &'static Building)> {
    let district = |seed: u32| seed / 1_000_000 % 100;
    let i = outer().iter().position(|t| t.buildings.first().is_some_and(|b| district(b.seed) == district(a.seed)))?;
    let b = outer()[i].buildings.get(a.seed as usize % 1_000_000)?;
    (b.seed == a.seed && a.floor < b.floors).then_some((i, b))
}
pub fn find_household(a: Address) -> Vec<Person> {
    lookup(a).map_or(vec![], |(i, b)| household(&outer()[i], b, a.floor))
}
/// Somebody lives under this id, close enough to have walked to `p`.
pub fn in_reach(id: u64, p: Vec3) -> bool {
    let Some(a) = address(id) else { return false };
    lookup(a).is_some_and(|(i, b)| Layer::at(b.pos) == Layer::at(p)
        && vec2(b.pos.x - p.x, b.pos.z - p.z).length() < STRAY + 40.
        && (a.slot as usize) < household(&outer()[i], b, a.floor).len())
}
/// The one person who sleeps in this bed.
pub fn find(id: u64) -> Option<Life> {
    let a = address(id)?;
    let (i, b) = lookup(a)?;
    let person = find_household(a).into_iter().nth(a.slot as usize)?;
    Some(district(i).life(b, person))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::BTreeMap;

    fn everyone(mut f: impl FnMut(&'static Town, Person)) {
        for town in outer() {
            for b in &town.buildings {
                for floor in 0..b.floors {
                    household(town, b, floor).into_iter().for_each(|p| f(town, p));
                }
            }
        }
    }

    #[test]
    fn every_bed_is_somebody() {
        let mut ids = HashSet::new();
        let mut mix: BTreeMap<_, u32> = BTreeMap::new();
        everyone(|_, p| {
            assert!(ids.insert(p.id()));
            assert_eq!(address(p.id()), Some(p.home));
            assert!((3..=98).contains(&p.age) && (p.age < 15) == (p.body == Body::Child), "{p:?}");
            *mix.entry((p.race, p.faction, p.body)).or_default() += 1;
        });
        assert!(ids.len() >= 230_000, "{}", ids.len());
        // Every race lives under every faction, as women, men and children.
        assert_eq!(mix.len(), 8 * 4 * 3);
        assert!(mix.values().all(|&n| n > 300), "{mix:?}");
        eprintln!("{} residents, least common kind {}", ids.len(), mix.values().min().unwrap());
    }

    #[test]
    fn a_family_can_be_told_apart() {
        for d in outer() {
            for b in d.buildings.iter().step_by(40) {
                let own: Vec<f32> = household(d, b, 0).iter().map(Person::own).collect();
                for (i, a) in own.iter().enumerate() {
                    assert!((0. ..=1.).contains(a) && own[..i].iter().all(|b| (a - b).abs() > 0.05), "{own:?}");
                }
            }
        }
    }
    /// A trade is one bench for one person, in the district where they live.
    #[test]
    fn every_trade_has_its_own_bench() {
        let (mut benches, mut hands, mut grown, mut pupils) = (0, 0, 0, 0);
        for i in 0..outer().len() {
            let d = district(i);
            let (mut free, mut seats) = (HashSet::new(), HashSet::new());
            for b in &d.town.buildings {
                stations(b, |s| {
                    if s.kind == StationKind::Work {
                        assert!(free.insert((b.seed, s.floor, s.slot)));
                    }
                    if s.kind == StationKind::Seat {
                        seats.insert((b.seed, s.floor, s.slot));
                    }
                });
                for floor in 0..b.floors {
                    grown += household(d.town, b, floor).iter().filter(|p| p.works()).count();
                }
            }
            benches += free.len();
            for (home, job) in &d.work {
                let p = find_household(*home).into_iter().find(|p| p.home == *home).unwrap();
                if !p.works() {
                    assert!((6..15).contains(&p.age) && seats.remove(&(job.seed, job.floor, job.slot)), "{p:?} at {job:?}");
                    pupils += 1;
                    continue;
                }
                hands += 1;
                assert!(free.remove(&(job.seed, job.floor, job.slot)), "{home:?} shares or lacks a bench at {job:?}");
            }
        }
        assert!(hands <= grown && hands <= benches);
        // Most who could work have somewhere to go.
        assert!(hands * 10 > grown * 6, "{hands} of {grown} at {benches} benches");
        assert!(pupils > 1000, "{pupils}");
        eprintln!("{hands} of {grown} grown residents hold one of {benches} benches, {pupils} pupils have a seat");
    }

    /// Follow people for a whole day and across midnight. They may only walk.
    #[test]
    fn a_day_has_no_gaps() {
        let (mut days, mut seen, mut farthest) = (HashSet::new(), HashSet::new(), 0f32);
        let (mut kinds, mut trades, mut off, mut laden) = (HashSet::new(), HashSet::new(), 0, 0);
        let streets = (0..outer().len()).flat_map(|i| {
            let homes = &district(i).town.buildings;
            homes.iter().step_by(homes.len() / 30).map(move |b| (district(i), b))
        });
        for (d, b) in streets {
            for mut life in d.family(b, b.floors - 1) {
                let p = &life.person;
                kinds.extend([(0, p.race as u8), (1, p.faction as u8), (2, p.body as u8)]);
                let clock = 1440. * 500. + 300.;
                let mut last = life.at(clock);
                let first = last;
                let mut asleep = 0;
                let mut round = vec![];
                for k in 1..=(1500 * 5) {
                    let t = clock + k as f64 * 0.2;
                    let now = life.at(t);
                    let step = now.at.at.distance(last.at.at);
                    assert!(step <= life.person.speed() * 0.2 + 0.07, "{:?} moved {step} at {t}: {last:?} {now:?}", life.person);
                    farthest = farthest.max(now.at.at.distance(first.at.at));
                    asleep += u32::from(now.doing == Doing::Sleep);
                    if now.doing != last.doing {
                        round.push((k / 25, now.doing));
                    }
                    if now.doing != Doing::Walk {
                        assert_eq!(now.at, now.goal, "{:?} stopped on the way", life.person);
                    }
                    if now.doing == Doing::Work {
                        let bench = life.spots[Place::Bench as usize].unwrap().1;
                        assert_eq!(now.at, bench, "{:?} works away from the bench", life.person);
                        trades.insert(format!("{:?}", life.work.unwrap().1));
                    }
                    // Arms are full on the way home from a shop, and only then.
                    assert!(!now.laden || now.doing == Doing::Walk && now.plan != Doing::Shop, "{:?} {now:?}", life.person);
                    laden += u32::from(now.laden && !last.laden);
                    seen.insert(now.doing);
                    last = now;
                }
                assert!(asleep > 330 * 5, "{:?} slept {} s: {round:?}", life.person, asleep / 5);
                // One day in six is free. Every other day a trade is worked.
                off += u32::from(life.work.is_some() && !round.iter().any(|r| r.1 == Doing::Work));
                days.insert(round);
                // Somebody who arrives later finds the same person at the same spot.
                assert_eq!(find(life.person.id()).unwrap().at(clock + 900.), life.at(clock + 900.));
            }
        }
        // All eight races, four factions, and women, men and children were followed.
        assert_eq!(kinds.len(), 8 + 4 + 3);
        assert!(days.len() > 150, "{} different days", days.len());
        assert_eq!(seen.len(), 10, "{seen:?}");
        assert_eq!(trades.len(), 17, "{trades:?}");
        assert!(laden > 50, "{laden} baskets carried home");
        eprintln!("{} trades worked at the bench, {off} on a free day", trades.len());
        eprintln!("{} different days, up to {farthest:.0} m from the first spot", days.len());
    }

    /// A month for eight families in every town, on a young world and on one that
    /// has run for thirty years. Nobody drifts, leaps or is left on the way.
    #[test]
    fn a_month_ends_where_it_began() {
        let (mut people, mut walks) = (0, 0);
        for first in [0., 11_000.] {
            let houses = |i| {
                let d = district(i);
                d.town.buildings.iter().step_by(d.town.buildings.len() / 8).map(move |b| (d, b))
            };
            for (d, b) in (0..outer().len()).flat_map(houses) {
                for mut life in d.family(b, 0) {
                    people += 1;
                    let bed = life.spots[Place::Bed as usize].unwrap().1;
                    let waking = first * DAY - START + life.wake() as f64;
                    let (mut last, mut worked, mut walking) = (life.at(waking), 0, 0);
                    for day in 0..30 {
                        let mut shift = false;
                        for k in 1..=DAY as i32 {
                            let now = life.at(waking + day as f64 * DAY + k as f64);
                            let step = now.at.at.distance(last.at.at);
                            assert!(step <= life.person.speed() + 0.07, "{:?} moved {step} on day {day}", life.person);
                            walking = if now.doing == Doing::Walk { walking + 1 } else { 0 };
                            walks += i32::from(walking == 1);
                            assert!(walking < 720, "{:?} has walked half a day", life.person);
                            shift |= now.doing == Doing::Work;
                            // The last hours of every night are spent in one's own bed.
                            assert!(k < 1240 || (now.at, now.doing) == (bed, Doing::Sleep) || k == DAY as i32, "{:?} {now:?}", life.person);
                            last = now;
                        }
                        worked += i32::from(shift);
                    }
                    assert_eq!(worked, if life.work.is_some() { 25 } else { 0 }, "{:?}", life.person);
                }
            }
        }
        eprintln!("{people} months, {walks} walks begun and ended");
    }

    /// Nobody stands about in a shower. Dry days bring them out again.
    #[test]
    fn a_shower_empties_the_gates() {
        let (mut out, mut kept_in) = (0, 0);
        for d in (0..outer().len()).map(district) {
            for b in d.town.buildings.iter().step_by(d.town.buildings.len() / 8) {
                for mut life in d.family(b, 0) {
                    let gate = life.spots[Place::Gate as usize].unwrap().1.at;
                    for k in 0..(4 * 1440 / 5) {
                        let t = 300. * DAY + k as f64 * 5.;
                        let now = life.at(t);
                        let wet = rain(now.at.at, t);
                        if !now.indoors && now.doing != Doing::Walk {
                            // A shower takes a few seconds to gather.
                            assert!(wet < SHOWER + 0.1, "{:?} stands in {wet}", life.person);
                            out += 1;
                        }
                        kept_in += i32::from(now.indoors && now.doing == Doing::Rest && rain(gate, t) > SHOWER);
                    }
                }
            }
        }
        assert!(out > 5000 && kept_in > 1000, "{out} {kept_in}");
        eprintln!("{} s out of doors, {} s waiting for the rain to pass", out * 5, kept_in * 5);
    }

    /// Some walk to the older town on a free day and are home for supper.
    #[test]
    fn a_free_day_can_be_spent_in_the_older_town() {
        let (mut towns, mut walks, mut farthest) = (0, 0, 0f32);
        for d in (0..outer().len()).map(district) {
            let homes: Vec<_> = d.town.buildings.iter().filter(|b| d.older(b).is_some()).collect();
            towns += usize::from(!homes.is_empty());
            for b in homes.iter().step_by((homes.len() / 8).max(1)) {
                for mut life in d.family(b, 0) {
                    let Some(shop) = life.abroad else { continue };
                    assert!(life.person.age >= 15 && d.building(shop.seed).is_none(), "{shop:?} is in the home district");
                    // The first day in six when this person is free.
                    let free = (0..6).find(|k| (k + life.person.look as i64).rem_euclid(6) == 0).unwrap();
                    let wake = life.wake() as f64 - START;
                    let start = (600 + free) as f64 * DAY + wake;
                    let mut last = life.at(start);
                    let spot = life.spots[Place::Abroad as usize].unwrap().1.at;
                    let mut near = vec![];
                    obstacles(spot, 1.2, &mut near);
                    assert!(near.iter().all(|h| h.avst(spot.x, spot.z).0 > 0.3 || h.y1 < spot.y + 0.25 || h.y0 > spot.y + 2.3), "{:?} stands in a wall", life.person);
                    let (mut there, mut slept) = (0, 0);
                    for k in 1..(DAY * 5.) as i64 {
                        let t = start + k as f64 * 0.2;
                        let now = life.at(t);
                        let step = now.at.at.distance(last.at.at);
                        assert!(step <= life.person.speed() * 0.2 + 0.07, "{:?} moved {step}: {last:?} {now:?}", life.person);
                        let far = now.at.at.distance(b.pos);
                        assert!(far < d.reach(b), "{:?} is {far} m from home", life.person);
                        farthest = farthest.max(far);
                        there += i32::from(now.at == life.spots[Place::Abroad as usize].unwrap().1);
                        slept += i32::from(now.doing == Doing::Sleep);
                        last = now;
                    }
                    assert!(slept > 330 * 5, "{:?} slept {} s", life.person, slept / 5);
                    assert!(there == 0 || there > 60 * 5, "{:?} turned at the door", life.person);
                    walks += i32::from(there > 0);
                }
            }
        }
        assert_eq!(towns, 10);
        assert!(walks > 100, "{walks}");
        eprintln!("{walks} visits to {towns} older towns, up to {farthest:.0} m from home");
    }
}
