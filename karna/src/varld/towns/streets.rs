//! A sparse block index for movement, shelter, plant roots and cart tracks.
//! A parcel can overlap several blocks. Its mesh belongs only to its centre.
use super::*;
use crate::{
    kemi::Mark,
    varld::{BIT, Hinder, LOCAL_HALF},
};
use std::{collections::HashMap, sync::OnceLock};

type Key = (Layer, i32, i32);
type Street = (Vec3, Vec3, f32);

#[derive(Default)]
pub struct LayerCell {
    parcels: Vec<usize>,
    lanes: Vec<Street>,
}
struct Parcel {
    house: &'static Building,
    solids: OnceLock<Vec<Hinder>>,
}
#[derive(Default)]
struct Chart {
    blocks: HashMap<Key, LayerCell>,
    lots: Vec<Parcel>,
}
fn cell(x: f32) -> i32 {
    (x / BIT).floor() as i32
}
fn chart() -> &'static Chart {
    static INDEX: OnceLock<Chart> = OnceLock::new();
    INDEX.get_or_init(|| {
        let mut map = Chart::default();
        for t in atlas() {
            for house in &t.buildings {
                let p = house.pos;
                // Include projecting steps, roofs and large crowns next door.
                let d = if fields::garden(house).is_some() {
                    32.
                } else {
                    house.hx.hypot(house.hz)
                        + if house.seed >= 3_400_000_000 {
                            13.
                        } else {
                            10.
                        }
                };
                let id = map.lots.len();
                map.lots.push(Parcel {
                    house,
                    solids: OnceLock::new(),
                });
                for z in cell(p.z - d)..=cell(p.z + d) {
                    for x in cell(p.x - d)..=cell(p.x + d) {
                        map.blocks
                            .entry((t.layer, x, z))
                            .or_default()
                            .parcels
                            .push(id);
                    }
                }
            }
            for &(a, b, w) in &t.lanes {
                // Split long country lanes at the index boundary. This keeps
                // the street paving and vegetation queries local to a block.
                let count = (a.distance(b) / 12.).ceil().max(1.) as usize;
                let mut start = a;
                for step in 1..=count {
                    let end = if step == count {
                        b
                    } else {
                        a.lerp(b, step as f32 / count as f32)
                    };
                    let lo = start.min(end) - Vec3::splat(w + 6.);
                    let hi = start.max(end) + Vec3::splat(w + 6.);
                    for z in cell(lo.z)..=cell(hi.z) {
                        for x in cell(lo.x)..=cell(hi.x) {
                            map.blocks
                                .entry((t.layer, x, z))
                                .or_default()
                                .lanes
                                .push((start, end, w));
                        }
                    }
                    start = end;
                }
            }
        }
        map
    })
}
pub fn district(layer: Layer, x: i32, z: i32) -> Option<&'static LayerCell> {
    if x.abs().max(z.abs()) < (LOCAL_HALF / BIT) as i32 - 1 {
        return None;
    }
    chart().blocks.get(&(layer, x, z))
}
pub fn parcel(p: Vec3) -> Option<&'static LayerCell> {
    district(Layer::at(p), cell(p.x), cell(p.z))
}

fn edge(q: Vec2, (a, b, w): Street) -> f32 {
    let start = vec2(a.x, a.z);
    let span = vec2(b.x, b.z) - start;
    let v = q - start;
    let t = (span.dot(v) / span.length_squared().max(0.001)).clamp(0., 1.);
    (v - span * t).length() - w
}
impl LayerCell {
    pub fn lanes(&self) -> &[Street] {
        &self.lanes
    }
    pub fn houses(&self) -> impl Iterator<Item = &'static Building> + '_ {
        let map = chart();
        self.parcels.iter().map(|&id| map.lots[id].house)
    }
    pub fn reserved(&self, p: Vec3, margin: f32) -> bool {
        let q = vec2(p.x, p.z);
        self.houses().any(|b| {
            let v = b.local(p);
            let d = margin + 0.65;
            fields::garden(b).is_some_and(|g| g.contains(q, d))
                || (v.x.abs() < b.hx + d && v.z.abs() < b.hz + d)
                || (v.x.abs() < b.hx + 8.85 + d
                    && v.z.abs() < b.hz + d
                    && infill::infill(b).is_some_and(|a| {
                        let (x, w) = a.cut(v.z.clamp(a.back, a.front));
                        v.z >= a.back - d && v.z <= a.front + d && (v.x - x).abs() <= w + d
                    }))
                || (v.x.abs() < 3.1 + margin && v.z > b.hz - d && v.z < b.hz + 3.6 + margin)
                || (through_stable(b)
                    && v.x.abs() < 3.1 + margin
                    && v.z < -b.hz + d
                    && v.z > -b.hz - 4.5 - margin)
        }) || self.lanes.iter().any(|&s| edge(q, s) < margin)
    }
}
pub fn reserved(p: Vec3, margin: f32) -> bool {
    fields::reserved(p, margin) || parcel(p).is_some_and(|c| c.reserved(p, margin))
}
pub fn wear(p: Vec3) -> f32 {
    let Some(c) = parcel(p) else { return 0. };
    let d = c
        .lanes
        .iter()
        .map(|&s| edge(vec2(p.x, p.z), s))
        .fold(f32::INFINITY, f32::min);
    crate::brus::mjuk(1.05, -0.45, d)
}

pub fn obstacle(b: &Building, part: Part) -> Option<Hinder> {
    if !part.solid {
        return None;
    }
    let c = b.world(part.centre);
    let h = part.half;
    let mut wall = Hinder::lada(c.x, c.z, h.x, h.z, -b.yaw - part.yaw, c.y - h.y, c.y + h.y);
    use Tag::*;
    wall.surface = match part.tag {
        Base | Rubble | Plinth | Hearth | Forge => Mark::Sten,
        Anvil | Window => Mark::Mineral,
        Wall | Post | Beam | Roof if b.front() == super::Front::Glass => Mark::Mineral,
        Floor | Wall | Step | Roof | Post
            if matches!(
                b.kind,
                Use::Ruin | Use::Dungeon | Use::Castle | Use::Palace | Use::Monument
            ) || matches!(
                b.style,
                Style::Slate | Style::Ochre | Style::Vault | Style::Cinder
            ) =>
        {
            Mark::Sten
        }
        _ => Mark::Tra,
    };
    wall.klattra = matches!(part.tag, Wall | Beam | Post | Base | Plinth | Rubble);
    Some(wall)
}

// A long journey must not keep the furniture of every farm in memory.
// Each simulation thread retains only the recent outer street blocks.
thread_local! {
    static ROOMS: std::cell::RefCell<std::collections::VecDeque<(u32, Vec<Hinder>)>> = const {
        std::cell::RefCell::new(std::collections::VecDeque::new())
    };
}

pub fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    fields::obstacles(p, r, out);
    let layer = Layer::at(p);
    let mut at = |id: usize| {
        let lot = &chart().lots[id];
        let b = lot.house;
        let v = b.local(p);
        if v.x.abs() > b.hx + 8.85 + r || v.z.abs() > b.hz + 5.65 + r {
            return;
        }
        let build = || {
            let mut list = Vec::new();
            parts(b, |part| list.extend(obstacle(b, part)));
            spans::solids(b, &mut list);
            infill::solids(b, &mut list);
            list
        };
        let mut collect = |solids: &[Hinder]| {
            out.extend(solids.iter().copied().filter(|h| h.avst(p.x, p.z).0 < r))
        };
        if b.seed < 3_400_000_000 {
            collect(lot.solids.get_or_init(build));
        } else {
            ROOMS.with_borrow_mut(|rooms| {
                if let Some((_, solids)) = rooms.iter().rev().find(|(seed, _)| *seed == b.seed) {
                    collect(solids);
                } else {
                    if rooms.len() >= 96 {
                        rooms.pop_front();
                    }
                    let solids = build();
                    collect(&solids);
                    rooms.push_back((b.seed, solids));
                }
            });
        }
    };
    if r <= 4. {
        if let Some(c) = parcel(p) {
            for &id in &c.parcels {
                at(id);
            }
        }
    } else {
        let mut ids = Vec::new();
        for z in cell(p.z - r)..=cell(p.z + r) {
            for x in cell(p.x - r)..=cell(p.x + r) {
                if let Some(c) = district(layer, x, z) {
                    ids.extend_from_slice(&c.parcels);
                }
            }
        }
        ids.sort_unstable();
        ids.dedup();
        for id in ids {
            at(id);
        }
    }
}

/// Keep short, fine ray steps for street windows without slowing open-country shots.
pub fn across(a: Vec3, b: Vec3) -> bool {
    let d = (a - b).abs();
    let count = (d.x.max(d.z) / 8.).ceil().max(1.) as usize;
    (0..=count).any(|i| {
        parcel(a.lerp(b, i as f32 / count as f32)).is_some_and(|cell| !cell.parcels.is_empty())
    })
}

/// Resolve a traveller saved before construction. Keep a safe position intact,
/// including a landing, a room upstairs, or a glider above the roof. Raise a
/// buried foot onto its floor first. A wall needs a clear return to the street.
pub fn restore(p: Vec3) -> Vec3 {
    use crate::kropp::MANNISKA as body;
    let Some(block) = parcel(p) else {
        return p;
    };
    let mut list = Vec::new();
    obstacles(p, body.r, &mut list);
    let crosses = |y: f32| {
        list.iter().any(|h| {
            h.y1 > y + 0.005
                && h.y0 < y + body.h - 0.005
                && h.avst(p.x, p.z).0 < body.r - 0.01
                && (h.y1 > y + 0.5 || h.avst(p.x, p.z).0 < 0.)
        })
    };
    if !crosses(p.y) {
        return p;
    }
    let floor = list
        .iter()
        .filter(|h| h.avst(p.x, p.z).0 < 0. && h.y1 > p.y && h.y1 <= p.y + 2.)
        .map(|h| h.y1)
        .min_by(f32::total_cmp);
    if let Some(y) = floor
        && !crosses(y)
    {
        return p.with_y(y);
    }
    let distance = |b: &Building| {
        let v = b.local(p);
        (v.x.abs() - b.hx).max(v.z.abs() - b.hz)
    };
    if let Some(b) = block
        .houses()
        .min_by(|a, b| distance(a).total_cmp(&distance(b)))
    {
        if b.kind != Use::Monument {
            return b.world(vec3(0., 0., b.hz + 0.10));
        }
    }
    // A solid plinth has no front doorway.
    list.iter()
        .filter(|h| h.y1 > p.y && !crosses(h.y1))
        .map(|h| h.y1)
        .min_by(f32::total_cmp)
        .map_or(p, |y| p.with_y(y))
}
