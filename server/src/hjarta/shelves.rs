//! Town counters. Prices come from `karna::varld::towns::trade`; this file keeps
//! what travellers moved and settles each unit in the ledger.
use super::*;
use karna::varld::towns::{people::DAY, trade};

#[derive(Default, Serialize, Deserialize)]
pub struct Shelves {
    day: i64,
    moved: BTreeMap<u16, trade::Moved>,
}
impl Shelves {
    fn turn(&mut self, day: i64) {
        let nights = day - self.day;
        if nights <= 0 { return; }
        for m in self.moved.values_mut() { trade::settle(m, nights); }
        self.moved.retain(|_, m| m.iter().any(|n| *n != 0));
        self.day = day;
    }
    fn at(&self, town: usize) -> trade::Moved { self.moved.get(&(town as u16)).copied().unwrap_or_default() }
}

impl Hjarta {
    fn bench(&mut self, seed: u32, floor: u8, pl: &Plats) -> Result<(usize, Vec<usize>), &'static str> {
        if pl.rum != 0 { return Err("for_langt"); }
        if pl.strid { return Err("i_strid"); }
        let (town, room) = trade::counter(seed, floor, pl.pos).ok_or("for_langt")?;
        let day = (self.tid() / DAY).floor() as i64;
        self.shelves.turn(day);
        Ok((town, trade::deals(room)))
    }
    pub(super) fn counter(&mut self, id: u64, seed: u32, floor: u8, pl: &Plats) -> Result<(), &'static str> {
        let (town, goods) = self.bench(seed, floor, pl)?;
        let (moved, day) = (self.shelves.at(town), self.shelves.day);
        let rows = goods.into_iter().map(|g| {
            let (ask, give) = trade::quote(town, g, day, moved[g]);
            let open = |n, price| if trade::shelve(moved[g], n).is_some() { price } else { 0 };
            (trade::GOODS[g], open(-1, ask), open(1, give))
        }).collect();
        self.till(id, TillKlient::Counter { seed, floor, rows });
        Ok(())
    }
    #[allow(clippy::too_many_arguments)]
    pub(super) fn deal(&mut self, id: u64, seed: u32, floor: u8, good: Sak, sell: bool, price: u32, pl: &Plats) -> Result<(), &'static str> {
        let (town, goods) = self.bench(seed, floor, pl)?;
        let g = goods.into_iter().find(|&g| trade::GOODS[g] == good).ok_or("finns_inte")?;
        let mut moved = self.shelves.at(town);
        let (ask, give) = trade::quote(town, g, self.shelves.day, moved[g]);
        if if sell { give < price } else { ask > price } {
            self.counter(id, seed, floor, pl)?;
            return Err("price_moved");
        }
        let (n, cost) = if sell { (1, -i64::from(give)) } else { (-1, i64::from(ask)) };
        moved[g] = trade::shelve(moved[g], n).ok_or(if sell { "shelf_full" } else { "shelf_empty" })?;
        let n = i64::from(n);
        let op = self.op();
        let me = id as i64;
        if !self.bok.flytta(op, "town counter", &[(me, good, -n), (VARLDEN, good, n), (me, Sak::Bris, -cost), (VARLDEN, Sak::Bris, cost)]) {
            return Err(if sell { "har_inte" } else { "har_inte_rad" });
        }
        self.shelves.moved.insert(town as u16, moved);
        self.andrat.insert("shelves");
        self.dealt(id);
        self.andra(id);
        self.rensa_utr(id);
        self.counter(id, seed, floor, pl)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::towns::{RoomUse, StationKind, outer, stations};

    #[test]
    fn a_counter_trades_at_the_shown_price_and_its_shelf_outlives_the_server() {
        let file = std::env::temp_dir().join(format!("veyr-shelves-{}.varld", std::process::id()));
        let path = file.to_str().unwrap().to_string();
        let open = || Hjarta::ny(crate::val(0, path.clone())).unwrap();
        let mut market = None;
        for b in outer().iter().flat_map(|t| &t.buildings) {
            stations(b, |s| if s.room == RoomUse::Market && s.kind == StationKind::Work { market = Some((b.seed, s.floor, b.world(s.stand))) });
            if market.is_some() { break; }
        }
        let (seed, floor, pos) = market.unwrap();
        let here = Plats { pos, ..Default::default() };
        let mut h = open();
        h.shelves.day = (h.tid() / DAY).floor() as i64;
        h.lagg_kar(7, Data::default());
        assert!(h.bok.flytta(1, "purse", &[(7, Sak::Bris, 500), (VARLDEN, Sak::Bris, -500)]));
        let (town, _) = trade::counter(seed, floor, pos).unwrap();
        let wood = trade::GOODS.iter().position(|&g| g == Sak::Tra).unwrap();
        let price = |h: &Hjarta| trade::quote(town, wood, h.shelves.day, h.shelves.at(town)[wood]);
        let (ask, _) = price(&h);
        let buy = |p| Kmd::Deal { seed, floor, good: Sak::Tra, sell: false, price: p };
        let sell = |p| Kmd::Deal { seed, floor, good: Sak::Tra, sell: true, price: p };
        let purse = |h: &Hjarta| (h.bok.har(7, Sak::Bris), h.bok.har(7, Sak::Tra));
        // Too far, in a fight, in another room, or at a price nobody offered.
        h.kmd(7, buy(ask), Plats { pos: pos + Vec3::X * 9., ..here });
        h.kmd(7, buy(ask), Plats { strid: true, ..here });
        h.kmd(7, buy(ask), Plats { rum: 1, ..here });
        h.kmd(7, buy(ask - 1), here);
        h.kmd(7, sell(1), here);
        h.kmd(7, Kmd::Deal { seed, floor, good: Sak::Bris, sell: true, price: 0 }, here);
        assert_eq!(purse(&h), (500, 0));
        h.kmd(7, buy(ask), here);
        assert_eq!(purse(&h), (500 - i64::from(ask), 1));
        let give = price(&h).1;
        h.kmd(7, sell(give + 1), here);
        assert_eq!(purse(&h).1, 1);
        h.kmd(7, sell(give), here);
        assert!(purse(&h).0 < 500 && purse(&h).1 == 0);
        // Empty the shelf, then close and open the world.
        for _ in 0..40 { h.kmd(7, buy(u32::MAX), here); }
        assert_eq!(h.shelves.at(town)[wood], -12);
        assert_eq!(purse(&h).1, 12);
        h.spola();
        drop(h);
        let mut h = open();
        assert_eq!(h.shelves.at(town)[wood], -12);
        let day = h.shelves.day;
        h.shelves.turn(day + 1);
        assert_eq!(h.shelves.at(town)[wood], -6);
        h.shelves.turn(day);
        assert_eq!(h.shelves.at(town)[wood], -6);
        drop(h);
        for end in ["", ".las", "-wal", "-shm"] { let _ = std::fs::remove_file(format!("{path}{end}")); }
    }
}
