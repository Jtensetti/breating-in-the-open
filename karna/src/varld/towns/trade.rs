//! What the outer towns make, use up and send each other in a day.
//! Every bench and bed counts towards its town's sums, so the trade a resident
//! is seen at is the one that sets the price. Nothing runs between visits: the
//! sums hold for a day at a time and only what travellers moved is remembered.
use super::{Style, Town, outer, stations};
use super::architecture::{RoomUse, StationKind, room_use};
use crate::{brus::Slump, data::{Sak, VARA}, varld::REGION};
use glam::Vec3;
use std::sync::OnceLock;

pub const GOODS: [Sak; 8] = [Sak::Tra, Sak::Sten, Sak::Malm, Sak::Vass, Sak::Frostglas, Sak::Dansten, Sak::Bar, Sak::Soppa];
const BASE: [f32; 8] = [4., 4., 8., 4., 8., 8., 2., 7.];
const TIMBER: usize = 0;
const STONE: usize = 1;
const ORE: usize = 2;
const REED: usize = 3;
const GLASS: usize = 4;
const THUNDER: usize = 5;
const BERRY: usize = 6;
const SOUP: usize = 7;
/// Travellers can empty a shelf or fill it. Each unit moves the price by this much.
const STEP: f32 = 1.04;
const SHELF: std::ops::RangeInclusive<i16> = -12..=24;
pub type Moved = [i16; 8];

/// One bench's day: what it turns out, less what it takes.
fn bench(room: RoomUse) -> &'static [(usize, f32)] {
    use RoomUse::*;
    match room {
        SeedStore => &[(BERRY, 8.)],
        Bakery => &[(BERRY, -4.), (TIMBER, -1.), (SOUP, 2.)],
        Dairy => &[(REED, -1.), (SOUP, 1.5)],
        CiderPress => &[(BERRY, -4.)],
        Smithy => &[(ORE, -2.), (TIMBER, -1.)],
        Cooperage => &[(TIMBER, -3.)],
        NetLoft => &[(REED, -4.)],
        Laundry => &[(TIMBER, -1.)],
        WoolHouse | CountingHouse | Archive => &[(REED, -1.)],
        Kitchen => &[(BERRY, -6.), (TIMBER, -1.), (SOUP, 4.)],
        Market | Home | Dormitory | Barracks | School | Watch | SongHouse | WakeHouse => &[],
    }
}
/// What the land around a town yields beside its benches.
fn land(s: Style) -> [(usize, f32); 2] {
    match s {
        Style::Timber => [(TIMBER, 3.), (BERRY, 1.)],
        Style::Slate => [(STONE, 3.), (ORE, 1.)],
        Style::Salt => [(REED, 3.), (BERRY, 1.)],
        Style::Ochre => [(BERRY, 3.), (STONE, 1.)],
        Style::Frost => [(GLASS, 3.), (TIMBER, 1.)],
        Style::Cinder => [(ORE, 3.), (STONE, 1.)],
        Style::Sail => [(THUNDER, 2.), (REED, 2.)],
        Style::Vault => [(ORE, 2.), (THUNDER, 2.)],
    }
}

/// One town's day.
#[derive(Clone, Debug, Default)]
pub struct Book {
    pub people: u32,
    pub made: [f32; 8],
    pub used: [f32; 8],
    /// Where each good comes from when the town cannot fill its own need.
    pub from: [Option<u16>; 8],
}

pub fn books() -> &'static [Book] {
    static BOOKS: OnceLock<Vec<Book>> = OnceLock::new();
    BOOKS.get_or_init(|| {
        let towns = outer();
        let mut books: Vec<Book> = towns.iter().map(count).collect();
        // The land fills what the world needs, a little over, and no more.
        let share: Vec<[f32; 8]> = towns.iter().map(yields).collect();
        for g in 0..GOODS.len() {
            let want: f32 = books.iter().map(|b| b.used[g] - b.made[g]).sum::<f32>() * 1.05;
            let all: f32 = share.iter().map(|s| s[g]).sum();
            for (b, s) in books.iter_mut().zip(&share) {
                b.made[g] += want.max(0.) * s[g] / all.max(1e-3);
            }
        }
        let over = |b: &Book, g: usize| b.made[g] - b.used[g];
        let links: Vec<[Option<u16>; 8]> = (0..towns.len()).map(|i| std::array::from_fn(|g| {
            if over(&books[i], g) >= 0. { return None; }
            (0..towns.len()).filter(|&j| over(&books[j], g) > 0.).min_by(|&a, &b| haul(i, a).total_cmp(&haul(i, b))).map(|j| j as u16)
        })).collect();
        for (b, l) in books.iter_mut().zip(links) { b.from = l; }
        books
    })
}
/// Metres by road, near enough. A change of layer costs a day at the lifts.
fn haul(a: usize, b: usize) -> f32 {
    let (a, b) = (&outer()[a], &outer()[b]);
    a.centre.distance(b.centre) + if a.layer == b.layer { 0. } else { 20_000. }
}
fn count(t: &Town) -> Book {
    let mut book = Book::default();
    for b in &t.buildings {
        stations(b, |s| match s.kind {
            StationKind::Bed => book.people += 1,
            StationKind::Work => for &(g, n) in bench(s.room) { if n > 0. { book.made[g] += n } else { book.used[g] -= n } },
            StationKind::Service | StationKind::Seat => {}
        });
        // A hearth on every floor somebody lives on, and the roof over it.
        let homes = (0..b.floors).filter(|&f| room_use(b, f).sleeps()).count() as f32;
        for (g, n) in [(TIMBER, 0.3 * homes), (STONE, 0.1), (GLASS, 0.05), (THUNDER, 0.03)] { book.used[g] += n; }
    }
    book.used[SOUP] += 0.4 * book.people as f32;
    book.used[BERRY] += 0.5 * book.people as f32;
    book
}
fn yields(t: &Town) -> [f32; 8] {
    let mut out = [0.; 8];
    // Somebody always keeps a garden and a pot of their own.
    out[BERRY] = 0.3;
    out[SOUP] = 1.;
    let Some(first) = t.buildings.first() else { return out };
    for (g, n) in land(first.style) { out[g] += n; }
    let near = (0..4).max_by(|&a, &b| t.centre.dot(REGION[a].mitt).total_cmp(&t.centre.dot(REGION[b].mitt))).unwrap();
    out[GOODS.iter().position(|&g| g == VARA[near]).unwrap()] += 1.;
    let mut r = Slump(first.seed as u64 ^ 0x1a4d);
    out.map(|n| n * r.mellan(0.6, 1.4) * t.buildings.len() as f32)
}

/// Breeze for one unit today: what the town asks and what it gives.
pub fn quote(town: usize, g: usize, day: i64, moved: i16) -> (u32, u32) {
    let b = &books()[town];
    let need = ((b.used[g] + 1.) / (b.made[g] + 1.)).sqrt().clamp(0.6, 1.7);
    let mood = Slump((town as u64) << 32 | (g as u64) << 24 ^ day as u64).mellan(0.92, 1.08);
    let mid = BASE[g] * need * mood * STEP.powi(-moved as i32);
    (((mid * 1.12).ceil() as u32).max(2), ((mid * 0.88) as u32).max(1))
}
/// Half of what travellers moved is used up or refilled overnight.
pub fn settle(moved: &mut Moved, nights: i64) {
    for m in moved { *m = if nights > 8 { 0 } else { *m / (1 << nights.max(0)) }; }
}
/// The shelf after a sale to the town (+) or from it (-), if there is room.
pub fn shelve(moved: i16, n: i16) -> Option<i16> {
    moved.checked_add(n).filter(|m| SHELF.contains(m))
}
/// What the people in this room deal in. A market takes everything.
pub fn deals(room: RoomUse) -> Vec<usize> {
    if room == RoomUse::Market { (0..GOODS.len()).collect() } else { bench(room).iter().map(|b| b.0).collect() }
}
/// Which book covers this house.
pub fn town(seed: u32) -> Option<usize> {
    outer().iter().position(|t| t.buildings.get(seed as usize % 1_000_000).is_some_and(|b| b.seed == seed))
}
/// The town and trade of the floor a traveller stands on, close to a bench.
pub fn counter(seed: u32, floor: u8, p: Vec3) -> Option<(usize, RoomUse)> {
    let town = town(seed)?;
    let b = &outer()[town].buildings[seed as usize % 1_000_000];
    let mut near = None;
    stations(b, |s| if s.floor == floor && s.kind != StationKind::Bed && b.world(s.stand).distance(p) < 4.5 { near = Some((town, s.room)) });
    near
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_towns_feed_each_other_and_want_different_things() {
        let t = std::time::Instant::now();
        let books = books();
        eprintln!("{} towns counted in {:?}", books.len(), t.elapsed());
        let sum = |f: fn(&Book) -> [f32; 8]| books.iter().map(f).fold([0.; 8], |a, b| std::array::from_fn(|g| a[g] + b[g]));
        let (made, used) = (sum(|b| b.made), sum(|b| b.used));
        for g in 0..GOODS.len() {
            assert!(made[g] >= used[g] * 0.999, "{}: {} made, {} used", GOODS[g].namn()[1], made[g], used[g]);
            let short = books.iter().filter(|b| b.from[g].is_some()).count();
            assert!(short > 0 && short < books.len(), "{}: {short} of {} towns are short", GOODS[g].namn()[1], books.len());
            let prices: Vec<u32> = (0..books.len()).map(|t| quote(t, g, 7, 0).0).collect();
            assert!(prices.iter().max() > prices.iter().min(), "{} costs the same everywhere", GOODS[g].namn()[1]);
        }
        for (i, b) in books.iter().enumerate() {
            for g in 0..GOODS.len() {
                match b.from[g] {
                    Some(j) => assert!(j as usize != i && books[j as usize].made[g] > books[j as usize].used[g]),
                    None => assert!(b.made[g] >= b.used[g]),
                }
            }
        }
    }

    #[test]
    fn nobody_earns_by_standing_still_at_a_counter() {
        for town in 0..books().len() {
            for g in 0..GOODS.len() {
                for day in [0, 9, 400] {
                    for m in SHELF {
                        let (ask, give) = quote(town, g, day, m);
                        assert!(ask > give && give > 0);
                        // Buying one and selling it back to the changed shelf loses too.
                        if let Some(after) = shelve(m, -1) { assert!(quote(town, g, day, after).1 <= ask); }
                    }
                }
            }
        }
        assert_eq!(shelve(24, 1), None);
        assert_eq!(shelve(-12, -1), None);
        let mut m = [24, -12, 1, -1, 0, 0, 0, 0];
        settle(&mut m, 1);
        assert_eq!(m, [12, -6, 0, 0, 0, 0, 0, 0]);
        settle(&mut m, 90);
        assert_eq!(m, [0; 8]);
    }
}
