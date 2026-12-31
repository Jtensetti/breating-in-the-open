//! Surveyed once, then shared by every host, map worker and renderer.
//! Even a different floating point rounding decision at a coastal cliff
//! must never change which plot the owner of a home receives.
use super::{Building, Layer, Style, Town, Use};
use crate::varld::expanse::{deep, reach, sky};
use glam::vec3;
#[cfg(test)]
use glam::{Vec3, vec2};
#[cfg(test)]
mod districts;
#[cfg(test)]
mod survey;
#[cfg(test)]
mod tests;

const USES: [Use; 14] = {
    use Use::*;
    [
        House, Shop, Forge, Stable, Barn, Inn, Hall, Tower, Castle, Palace, Ruin, Monument, Tent,
        Dungeon,
    ]
};
const STYLES: [Style; 8] = {
    use Style::*;
    [Timber, Slate, Salt, Ochre, Frost, Cinder, Sail, Vault]
};

// Side businesses on the haul roads. The distance is fractional because
// a surveyed bend, not an absolute compass bearing, determines the frontage.
const BYWAYS: [(&str, usize, f32); 8] = [
    ("The Spare Runner", 4, 0.0794),
    ("Three Bobbins", 5, 0.1161),
    ("The Wick Test", 6, 0.0635),
    ("Bent Yoke", 7, 0.1549),
    ("The Split Splint", 0, 0.2473),
    ("Powder Scales", 9, 0.5869),
    ("The Last Firebreak", 14, 0.3921),
    ("Splice Yard", 19, 0.1805),
];
fn empty(id: usize) -> Town {
    let (name, layer, centre) = match id {
        0..20 => (reach::SIGHTS[id].0, Layer::Reach, reach::SIGHTS[id].1),
        20..40 => (sky::SIGHTS[id - 20], Layer::Drift, reach::SIGHTS[id - 20].1),
        40..56 => (
            deep::SIGHTS[id - 40].0,
            Layer::Under,
            deep::SIGHTS[id - 40].1,
        ),
        _ => {
            let (name, road, t) = BYWAYS[id - 56];
            (name, Layer::Under, deep::roads()[road].point(t))
        }
    };
    Town {
        name,
        layer,
        centre,
        buildings: vec![],
        lanes: vec![],
    }
}

// @ follows the three survey indices above. A lane is a half-width and
// a run of X Y Z triples. A plot is one complete Building in field order.
// Coordinates are metres relative to the stop's plan origin, Y is absolute.
pub(super) fn build() -> Vec<Town> {
    let mut towns = Vec::<Town>::new();
    for line in include_str!("places/survey.txt").lines() {
        let mut words = line.split_ascii_whitespace();
        let tag = words.next().unwrap();
        if tag == "@" {
            towns.push(empty(words.next().unwrap().parse().unwrap()));
            continue;
        }
        let town = towns.last_mut().unwrap();
        let at = vec3(town.centre.x, 0., town.centre.y);
        if tag == "-" {
            let width = words.next().unwrap().parse().unwrap();
            let mut last = None;
            let mut points = words.map(|s| s.parse::<f32>().unwrap());
            while let Some(x) = points.next() {
                let p = at + vec3(x, points.next().unwrap(), points.next().unwrap());
                if let Some(q) = last {
                    town.lanes.push((q, p, width));
                }
                last = Some(p);
            }
            continue;
        }
        let kind = USES[tag.parse::<usize>().unwrap()];
        let style = STYLES[words.next().unwrap().parse::<usize>().unwrap()];
        let seed = words.next().unwrap().parse().unwrap();
        let mut n = || words.next().unwrap().parse::<f32>().unwrap();
        town.buildings.push(Building {
            kind,
            style,
            seed,
            pos: at + vec3(n(), n(), n()),
            yaw: n(),
            hx: n(),
            hz: n(),
            floors: n() as u8,
            foundation: n(),
            rise: n(),
        });
    }
    towns
}

#[cfg(test)]
fn xz(p: Vec3) -> glam::Vec2 {
    vec2(p.x, p.z)
}

// An outer district has its own bounds in the survey viewer. Flying over
// the town square should not move the camera a kilometre up into the clouds.
pub(super) fn outer_book() -> Vec<Town> {
    let bytes = include_bytes!("places/growth.bin");
    assert_eq!(&bytes[..4], b"VYR1");
    let mut data = &bytes[4..];
    let mut result = Vec::new();
    fn word(src: &mut &[u8]) -> u32 {
        let (head, tail) = src.split_first_chunk::<4>().unwrap();
        *src = tail;
        u32::from_le_bytes(*head)
    }
    while let Some((&id, tail)) = data.split_first() {
        data = tail;
        let mut town = empty(id as usize);
        town.name = match id {
            0 => "The Ropewalks",
            1 => "Sunseed Ward",
            2 => "The Drying Hills",
            3 => "The Shipbreakers",
            8 => "Tuning Fork Vale",
            9 => "The Calipers",
            11 => "Thimble Wood",
            12 => "The Last Switchback",
            13 => "The White Scales",
            14 => "Flue Country",
            15 => "The Sedge Parishes",
            19 => "The Graftlands",
            _ => unreachable!("Unknown outer district"),
        };
        let houses = word(&mut data);
        let lanes = word(&mut data);
        town.buildings.reserve(houses as usize);
        town.lanes.reserve(lanes as usize);
        for _ in 0..houses {
            let (&[use_id, style_id, floors], tail) = data.split_first_chunk::<3>().unwrap();
            data = tail;
            let seed = word(&mut data);
            let mut n = || f32::from_bits(word(&mut data));
            town.buildings.push(Building {
                kind: USES[use_id as usize],
                style: STYLES[style_id as usize],
                floors,
                seed,
                pos: vec3(n(), n(), n()),
                yaw: n(),
                hx: n(),
                hz: n(),
                foundation: n(),
                rise: n(),
            });
        }
        let mut n = || f32::from_bits(word(&mut data));
        for _ in 0..lanes {
            town.lanes
                .push((vec3(n(), n(), n()), vec3(n(), n(), n()), n()));
        }
        result.push(town);
    }
    result
}
