//! Sparse harvest persistence in the existing world book. A cut expires
//! on the world's own clock, which pauses with a private save.
use super::*;

pub(super) type Ledger = BTreeMap<u64, f64>;

pub(super) fn restore(book: &Bok, now: f64) -> std::io::Result<Ledger> {
    let mut entries: Ledger = book
        .las("coppice_v1")
        .map(|s| serde_json::from_str(&s))
        .transpose()
        .map_err(std::io::Error::other)?
        .unwrap_or_default();
    entries.retain(|_, t| *t > now);
    Ok(entries)
}

impl Hjarta {
    pub(super) fn remember_cuts(&mut self, from: u32, batch: Vec<(u64, f64)>) {
        let now = self.tid();
        let mut changes = vec![];
        for (root, until) in batch {
            if !until.is_finite()
                || until <= now
                || self.cuts.get(&root).is_some_and(|&old| old >= until)
            {
                continue;
            }
            self.cuts.insert(root, until);
            changes.push((root, until));
        }
        if changes.is_empty() {
            return;
        }
        self.andrat.insert("coppice_v1");
        for &peer in self.noder.keys().filter(|&&id| id != from) {
            self.ut.push((peer, FranHjarta::Coppice(changes.clone())));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn harvest_survives_a_world_restart_and_ignores_shorter_replays() {
        let path = std::env::temp_dir().join(format!("veyr-coppice-{}.db", slump64()));
        let mut val = crate::val(0, path.to_string_lossy().into());
        val.starttid = Some(20000.);
        let mut game = Hjarta::ny(val).unwrap();
        assert!(game.cuts.is_empty());
        let expiry = game.tid().ceil() + 420.;
        let id = u64::MAX - 76;
        game.fran_nod(3, TillHjarta::Coppice(vec![(id, expiry)]));
        game.fran_nod(4, TillHjarta::Coppice(vec![(id, expiry - 150.), (34, 0.)]));
        game.spola();
        game.bok.klar();
        drop(game);
        let mut val = crate::val(0, path.to_string_lossy().into());
        val.starttid = Some(expiry - 40.);
        let game = Hjarta::ny(val).unwrap();
        assert_eq!(game.cuts, Ledger::from([(id, expiry)]));
        assert!(restore(&game.bok, expiry).unwrap().is_empty());
        drop(game);
        for suffix in ["", ".las", "-wal", "-shm"] {
            let _ = std::fs::remove_file(format!("{}{suffix}", path.display()));
        }
    }
}
