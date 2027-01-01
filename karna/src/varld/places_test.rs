//! `docs/PLACES.md` gives every named place a past and a present use.
use super::{REGION, YTTRE, expanse::reach::SIGHTS};
use crate::instans::MALLAR;

#[test]
fn every_named_place_has_a_past_and_a_use() {
    let book = include_str!("../../../docs/PLACES.md").replace('’', "'");
    let rows: Vec<Vec<&str>> = book
        .lines()
        .filter(|l| l.starts_with("| ") && !l.starts_with("| Place "))
        .map(|l| l.trim_matches('|').split('|').map(str::trim).collect())
        .collect();
    assert!(rows.iter().all(|r| r.len() == 4 && r.iter().all(|c| c.len() > 3)));
    let names = SIGHTS.iter().map(|s| s.0)
        .chain(REGION.iter().map(|r| r.namn[0]))
        .chain(MALLAR.iter().map(|m| m.namn[0]))
        .chain(YTTRE.iter().flat_map(|o| [o.ort, o.leder[0], o.leder[1]]))
        .chain(["Kite's End", "Leth", "Old Kettle", "Brindlewick", "Crow's Rest", "Reedle"]);
    for name in names {
        let n = rows.iter().filter(|r| r[0] == name).count();
        assert_eq!(n, 1, "{name} has {n} rows");
    }
}
