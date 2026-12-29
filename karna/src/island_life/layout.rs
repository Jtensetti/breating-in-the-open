//! Lots are surveyed from the ungraded island. Doorsteps, clear approaches,
//! landings and the streambed take priority over a spot for a building.
use super::{Scene, island_story};
use crate::brus::hash;
use crate::varld::{OAR, Obj, Objekt, skargard::o_relief, spring_clear, strandradie, vindbrunn};
use crate::{Vec2, Vec3, vec2, vec3};
use Objekt::*;

fn ground(i: usize, q: Vec2) -> Vec3 {
    let (x, z, y, _) = OAR[i];
    vec3(x + q.x, y + o_relief(i, q), z + q.y)
}
fn local(i: usize, p: Vec3) -> Vec2 {
    vec2(p.x - OAR[i].0, p.z - OAR[i].1)
}
fn building(sort: Objekt) -> bool {
    matches!(sort, Hydda | Smedja | Stall | Torn)
}
fn footprint(o: &Obj) -> f32 {
    match o.sort {
        Andhal => 2.75,
        Lager => 1.65,
        Trade | LostLoom => 1.12,
        _ => o.hinder().map_or(0.55, |h| h.r),
    }
}
fn reserve(lots: &mut Vec<(Vec2, f32)>, q: Vec2, o: &Obj) {
    lots.push((q, footprint(o)));
    if building(o.sort) {
        lots.push((q - q.normalize_or_zero() * (2.15 * o.s + 1.25), 1.25));
    }
}
fn fit(i: usize, q: Vec2, sort: Objekt, size: f32, lots: &[(Vec2, f32)]) -> bool {
    let gap = if building(sort) { 1.45 } else { 0.39 };
    let clearance = |p: Vec2, r: f32| {
        p.length() + r + gap < strandradie(i, p)
            && spring_clear(i, p, r + gap)
            && lots
                .iter()
                .all(|&(other, radius)| p.distance_squared(other) > (r + radius + gap).powi(2))
    };
    clearance(q, size)
        && (!building(sort) || clearance(q - q.normalize_or_zero() * (size + 1.), 1.))
}
fn location(i: usize, o: &Obj, lots: &[(Vec2, f32)], preferred: Vec2) -> Option<Vec2> {
    let size = footprint(o);
    let r = OAR[i].3;
    let seed = o.id as i32;
    let mut best = None;
    let mut score = f32::INFINITY;
    // A jittered spiral samples bays as well as exposed ridges.
    for j in 0..180 {
        let q = if j == 0 {
            preferred
        } else {
            Vec2::from_angle(hash(seed, 7) * 6.2831855 + j as f32 * 2.399963)
                * r
                * (0.24 + 0.59 * hash(seed, j))
        };
        let cost = q.distance_squared(preferred);
        if cost >= score || !fit(i, q, o.sort, size, lots) {
            continue;
        }
        if building(o.sort) || o.sort == Trade {
            let dh = (o_relief(i, q) - o_relief(i, q - q.normalize_or_zero() * (size + 1.))).abs();
            if dh > 0.78 {
                continue;
            }
        }
        best = Some(q);
        score = cost;
        if cost < 0.01 {
            break;
        }
    }
    best
}

pub(crate) fn dress(i: usize, first: usize, v: &mut Vec<(bool, Obj)>) {
    let r = OAR[i].3;
    let mut lots = vec![(Vec2::ZERO, 2.1), (local(i, vindbrunn(i).unwrap()), 2.8)];
    // The short approach to the vent and the longer southern launch lane.
    for k in 0..=(r as usize / 2) {
        lots.push((vec2(0.04 * r, k as f32 * 2.), 1.85));
    }
    match i {
        0 => {
            // The bell hanger keeps a sample by the orchard market.
            v.push((
                false,
                Obj {
                    sort: Trade,
                    pos: ground(0, vec2(12., 8.85)),
                    s: 1.,
                    rot: std::f32::consts::FRAC_PI_2,
                    id: 0xd702_0000,
                },
            ));
            return;
        }
        1..=10 => lots.push((vec2(0.5, 0.35) * r, 1.05)),
        11 => lots.extend([
            (vec2(-12., 0.), 2.9),
            (vec2(12., 8.), 1.),
            (vec2(1., 2.), 1.5),
            (vec2(8., 5.), 2.),
            (vec2(5., 3.), 2.),
        ]),
        12..=18 => {
            lots.extend([(vec2(-0.57, 0.18) * r, 0.8), (vec2(0.42, -0.36) * r, 0.7)]);
            if i % 2 == 1 {
                lots.push((vec2(-0.28, -0.58) * r, 0.8));
            }
            if i == 13 {
                lots.push((vec2(0.47, 0.39) * r, 1.7));
            }
        }
        52 => lots.push((vec2(r * 0.48 - 3.3, r * 0.19), 2.)),
        68 => lots.push((vec2(-r * 0.46 + 3.3, r * 0.21), 2.)),
        117 => lots.push((vec2(5., 4.), 3.)),
        133 => lots.push((vec2(-5., 4.), 3.)),
        _ => {}
    }
    let mut moved = vec![];
    for (j, (_, o)) in v[first..].iter().enumerate() {
        let q = local(i, o.pos);
        if o.sort != Andhal && !spring_clear(i, q, footprint(o) + 0.4) {
            moved.push(first + j);
        } else {
            reserve(&mut lots, q, o);
        }
    }
    for j in moved {
        let o = &mut v[j].1;
        let desired = local(i, o.pos);
        if let Some(q) = location(i, o, &lots, desired) {
            o.pos = ground(i, q);
            o.rot = q.x.atan2(-q.y);
            reserve(&mut lots, q, o);
        }
    }
    let s = island_story(i);
    let (x, z, _, _) = OAR[i];
    let tall = if z < -860. {
        Gran
    } else if x < -860. {
        Palm
    } else if x > 860. {
        Svamptrad
    } else {
        Lov
    };
    let has_fire = i == 11 || i == 13 || v[first..].iter().any(|(_, o)| o.sort == Lager);
    let old_houses = v[first..].iter().filter(|(_, o)| building(o.sort)).count();
    let mut place = |slot: u32, sort: Objekt, scale: f32, desired: Vec2| {
        let mut o = Obj {
            sort,
            pos: Vec3::ZERO,
            rot: 0.,
            s: scale,
            id: 0xd702_0000 | ((i as u32) << 8) | slot,
        };
        if let Some(q) = location(i, &o, &lots, desired) {
            o.pos = ground(i, q);
            o.rot = q.x.atan2(-q.y);
            reserve(&mut lots, q, &o);
            v.push((false, o));
            true
        } else {
            false
        }
    };
    let hand = if i % 2 == 0 { -1. } else { 1. };
    let frontage = vec2(hand * 5.3, 4.7);
    place(0, Trade, 1., frontage);
    let occupation = match s.scene {
        Scene::Forge | Scene::Bell | Scene::Glass => Smedja,
        Scene::Signal => Torn,
        Scene::Cart | Scene::Pen | Scene::Orchard => Stall,
        _ => Hydda,
    };
    // Small stops face the landing. The long ridges make room for a high
    // signal house, a second frontage and shelter on the lee side.
    let target: usize = if r >= 50. {
        7
    } else if r >= 34. {
        5
    } else if r >= 23. {
        3
    } else if r >= 16. {
        2
    } else {
        1
    };
    let buildings = [occupation, Hydda, Torn, Hydda, Stall, Hydda, Smedja];
    let heading = (s.accent & 255) as f32 * 0.0246;
    for (j, &kind) in buildings
        .iter()
        .take(target.saturating_sub(old_houses))
        .enumerate()
    {
        let mut kind = kind;
        if j == 0 && matches!(i, 1 | 3 | 12 | 14 | 20 | 23) {
            kind = Hydda;
        }
        if j == 1 && matches!(i, 3 | 20 | 23) {
            kind = Torn;
        }
        let q = if j == 0 {
            vec2(0.52 * hand, -0.23) * r
        } else {
            Vec2::from_angle(heading + j as f32 * 2.15)
                * r
                * (0.43 + 0.12 * hash(i as i32, j as i32))
        };
        place(
            1 + j as u32,
            kind,
            if r < 21. {
                0.92
            } else {
                0.95 + hash(i as i32, j as i32) * 0.20
            },
            q,
        );
    }
    if !has_fire
        && (matches!(
            s.scene,
            Scene::Bake | Scene::Forge | Scene::Glass | Scene::Bell | Scene::Pen
        ) || r >= 35.)
    {
        place(12, Lager, 0.94, vec2(-hand * 4.5, 4.7));
    }
    // Clusters, gaps and windbreaks, with harvestable timber and stone.
    let orchard = s.scene == Scene::Orchard;
    let count = ((r * 0.24) as u32).clamp(3, 14) + if orchard { 4 } else { 0 };
    for k in 0..count {
        let group = (k / 3) as f32;
        let dir = Vec2::from_angle(heading + group * 2.39);
        let q = dir * (r * 0.58 - hash(k as i32, i as i32) * 2.5)
            + dir.perp() * (k as f32 % 3. - 1.) * 3.1;
        let kind = if orchard {
            Lov
        } else if k % 4 == 3 {
            Sten
        } else if k % 3 == 1 && matches!(s.scene, Scene::Stone | Scene::Forge | Scene::Cart) {
            Dod
        } else if k % 3 == 2 {
            Askvaxt
        } else {
            tall
        };
        place(
            20 + k,
            kind,
            0.69 + hash(i as i32, k as i32 + 440) * 0.61,
            q,
        );
    }
}

#[test]
fn every_story_has_a_physical_trace_and_the_bridge_stays_clear() {
    use std::collections::BTreeSet;
    let mut ids = BTreeSet::new();
    let mut objects = vec![];
    let mut totals = [0; 7];
    crate::varld::skargard::utrusta(&mut objects);
    let mut trades = [0; OAR.len()];
    let mut fires = BTreeSet::new();
    let mut missing = vec![];
    let mut clashes = vec![];
    for (_, o) in objects {
        assert!(ids.insert(o.id));
        let id = (o.id >> 8 & 255) as usize;
        let slot = (o.id >> 16) & 255;
        if slot == 1 {
            continue;
        }
        let q = local(id, o.pos);
        if o.sort != Andhal && !spring_clear(id, q, footprint(&o)) {
            clashes.push((id, o.sort, q));
        }
        if o.sort == Trade {
            trades[id] += 1;
        }
        if o.sort == Lager {
            fires.insert(id);
        }
        match o.sort {
            Hydda => totals[0] += 1,
            Smedja => totals[1] += 1,
            Stall => totals[2] += 1,
            Torn => totals[3] += 1,
            Lov | Gran | Palm | Svamptrad | Dod => totals[4] += 1,
            Lager => totals[5] += 1,
            Trade => totals[6] += 1,
            _ => {}
        }
    }
    for (i, n) in trades.into_iter().enumerate() {
        if n != 1 {
            missing.push(i);
        }
    }
    eprintln!(
        "Island buildings and details {totals:?}, {} islands with new or charted fires",
        fires.len()
    );
    assert!(
        missing.is_empty(),
        "Missing or duplicate story on {missing:?}"
    );
    assert!(clashes.is_empty(), "Spring conflicts {clashes:?}");
}
