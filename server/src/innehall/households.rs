//! Eight residents in each starting square. Home, clothing and family
//! relationships do not constrain the body assigned to a resident.
use super::{Cell, Sort, resident_id, vakter, vec3};
use std::{collections::HashMap, sync::OnceLock};

type Resident = (&'static str, &'static str);
const HOMES: [[Resident; 8]; 4] = [
    [
        ("Mina Loam", "neighbour_0_0"),
        ("Lio Loam", "neighbour_0_1"),
        ("Dot Tern", "neighbour_0_2"),
        ("Quin Tern", "neighbour_0_3"),
        ("Rusk Bale", "neighbour_0_4"),
        ("Clem Bale", "neighbour_0_5"),
        ("Nim Hake", "neighbour_0_6"),
        ("Eve Hake", "neighbour_0_7"),
    ],
    [
        ("Ila Weir", "neighbour_1_0"),
        ("Oona Weir", "neighbour_1_1"),
        ("Pell Rooke", "neighbour_1_2"),
        ("Dory Rooke", "neighbour_1_3"),
        ("Moss Kelp", "neighbour_1_4"),
        ("Sil Kelp", "neighbour_1_5"),
        ("May Dace", "neighbour_1_6"),
        ("Holl Dace", "neighbour_1_7"),
    ],
    [
        ("Kitt Latch", "neighbour_2_0"),
        ("Tom Latch", "neighbour_2_1"),
        ("Rue Brack", "neighbour_2_2"),
        ("Fia Brack", "neighbour_2_3"),
        ("Hett Wisp", "neighbour_2_4"),
        ("Jen Pikelet", "neighbour_2_5"),
        ("Tam Wisp", "neighbour_2_6"),
        ("Orrin Thimble", "neighbour_2_7"),
    ],
    [
        ("Una Sill", "neighbour_3_0"),
        ("Pip Sill", "neighbour_3_1"),
        ("Ebb Tallow", "neighbour_3_2"),
        ("Cora Tallow", "neighbour_3_3"),
        ("Wren Barley", "neighbour_3_4"),
        ("Hob Barley", "neighbour_3_5"),
        ("Kit Sedge", "neighbour_3_6"),
        ("Sol Sedge", "neighbour_3_7"),
    ],
];

pub(super) fn resident(id: u64) -> Option<Resident> {
    static FAMILIES: OnceLock<HashMap<u64, Resident>> = OnceLock::new();
    FAMILIES.get_or_init(|| {
        // Original population starts with vakter, in cell order. Count
        // leaders and guards too. No positional lookup after a worker moves.
        let mut entries = Vec::new();
        vakter(&mut entries);
        let mut slots = [0; HOMES.len()];
        let mut cells = HashMap::new();
        let mut families = HashMap::new();
        for (sort, p, faction, _) in entries {
            let cell = Cell::vid(0, vec3(p.x, 0., p.y));
            let ordinal = cells.entry(cell).or_insert(0);
            let key = resident_id(cell, *ordinal);
            *ordinal += 1;
            if let (Sort::Folk, Some(f)) = (sort, faction) {
                let i = usize::from(f);
                if let Some(&member) = HOMES[i].get(slots[i]) {
                    families.insert(key, member);
                }
                slots[i] += 1;
            }
        }
        families
    }).get(&id).copied()
}

#[test]
fn the_same_household_speaks_from_either_side_of_a_cell_border() {
    use crate::{innehall::{befolkning, casting_voice, ny_bo}, sim::Sim};
    use std::collections::HashSet;
    let sim = Sim::ny(1);
    let mut names = HashSet::new();
    let mut voices = HashSet::new();
    let mut entries = vec![];
    vakter(&mut entries);
    let cells: HashSet<_> = entries.iter()
        .map(|(_, p, _, _)| Cell::vid(0, vec3(p.x, 0., p.y))).collect();
    for cell in cells {
        for b in befolkning(cell) {
            if b.sort != Sort::Folk || b.folk.is_none() {
                assert!(resident(b.id).is_none());
                continue;
            }
            let (who, line) = casting_voice(b.id, None).unwrap();
            assert_eq!(ny_bo(&sim, &b).stat.namn, who);
            assert!(line.starts_with(&format!("neighbour_{}_", b.folk.unwrap())));
            assert!(voices.insert(line));
            assert!(names.insert(who));
        }
    }
    assert_eq!(names.len(), 32);
}
