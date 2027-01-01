//! Residents remember a traveller. The note lives with the character: when they
//! last spoke and how often goods changed hands.
use super::*;
use karna::varld::towns::people::{self, DAY};

/// The oldest face fades when somebody new comes along.
const FACES: usize = 200;

#[derive(Clone, Copy, Default, Serialize, Deserialize)]
pub struct Met { day: i64, deals: u32 }

impl Hjarta {
    // shortcut: checks the home, not where its owner stands this minute. Ask the register when greetings are worth cheating for
    pub(super) fn greet(&mut self, id: u64, who: u64, pl: &Plats) -> Result<(), &'static str> {
        if pl.rum != 0 || !people::in_reach(who, pl.pos) { return Err("for_langt"); }
        let day = (self.tid() / DAY).floor() as i64;
        let k = self.kar.get_mut(&id).ok_or("finns_inte")?;
        k.spoke = who;
        let met = &mut k.d.met;
        let before = met.get(&who).copied();
        if before.is_some_and(|m| m.day >= day) { return Ok(()); }
        if before.is_none() && met.len() >= FACES {
            let oldest = met.iter().min_by_key(|(_, m)| (m.deals > 0, m.day)).map(|(&w, _)| w);
            oldest.map(|w| met.remove(&w));
        }
        met.insert(who, Met { day, ..before.unwrap_or_default() });
        k.smutsig = true;
        if let Some(m) = before {
            self.till(id, TillKlient::Known { who, days: (day - m.day) as u32, deals: m.deals });
        }
        Ok(())
    }
    /// Goods moved over the bench of whoever the traveller last spoke with.
    pub(super) fn dealt(&mut self, id: u64) {
        if let Some(k) = self.kar.get_mut(&id) {
            if let Some(m) = k.d.met.get_mut(&k.spoke) { m.deals = m.deals.saturating_add(1); k.smutsig = true; }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::towns::outer;

    #[test]
    fn a_resident_remembers_a_traveller_and_the_note_is_bounded() {
        let mut h = Hjarta::ny(crate::val(0, String::new())).unwrap();
        h.lagg_kar(7, Data::default());
        let people: Vec<_> = outer()[1].buildings.iter().flat_map(|b| (0..b.floors).flat_map(|f| people::household(&outer()[1], b, f)).map(move |p| (p.id(), b.pos))).take(FACES + 5).collect();
        assert_eq!(people.len(), FACES + 5);
        let (who, pos) = people[0];
        let here = Plats { pos, ..Default::default() };
        // Too far away, or nobody at all.
        h.kmd(7, Kmd::Greet(who), Plats { pos: pos + Vec3::X * 9000., ..here });
        h.kmd(7, Kmd::Greet(u64::MAX), here);
        h.kmd(7, Kmd::Greet(who | 0xff), here);
        assert!(h.kar[&7].d.met.is_empty());
        h.kmd(7, Kmd::Greet(who), here);
        h.dealt(7);
        h.kmd(7, Kmd::Greet(who), here);
        let met = h.kar[&7].d.met[&who];
        assert_eq!(met.deals, 1);
        // The note survives the save file.
        let saved = las_kar(&serde_json::to_string(&h.kar[&7].d).unwrap()).unwrap();
        assert_eq!((saved.met[&who].day, saved.met[&who].deals), (met.day, 1));
        h.kar.get_mut(&7).unwrap().d.met.get_mut(&who).unwrap().day -= 3;
        h.kmd(7, Kmd::Greet(who), here);
        assert_eq!((h.kar[&7].d.met[&who].day, h.kar[&7].d.met[&who].deals), (met.day, 1));
        for &(w, pos) in &people[1..] { h.kmd(7, Kmd::Greet(w), Plats { pos, ..here }); }
        assert_eq!(h.kar[&7].d.met.len(), FACES);
        assert!(h.kar[&7].d.met.contains_key(&who), "a customer is not forgotten first");
    }
}
