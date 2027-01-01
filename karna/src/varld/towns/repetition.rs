//! Measures how alike neighbouring houses are and how strictly streets follow
//! one grid. The limits were set before the first measurement.
use super::*;
use glam::{Vec2, ivec2};
use std::collections::{HashMap, HashSet};

fn xz(p: Vec3) -> Vec2 {
    Vec2::new(p.x, p.z)
}

/// Share of houses whose nearest neighbours include their own twin.
const TWINS: f32 = 0.02;
/// Share of street length that may follow one pair of right-angled bearings.
const GRID: f32 = 0.8;

/// What a passer-by can tell apart: style, storeys, the size of the house to
/// the nearest metre, its roofs and the number of windows, beams and doors on
/// each side. Colour and signs are left out, so real streets vary more.
fn outside(b: &Building) -> Vec<i32> {
    let m = |x: f32| x.round() as i32;
    let mut key = vec![
        b.style as i32,
        b.front() as i32,
        b.floors as i32,
        m(b.hx * 2.),
        m(b.hz * 2.),
    ];
    let mut sides = [0; 12];
    parts(b, |p| {
        let tag = match p.tag {
            Tag::Window => 0,
            Tag::Beam => 1,
            Tag::Door => 2,
            _ => return,
        };
        let (x, z) = (p.centre.x / b.hx, p.centre.z / b.hz);
        let side = if z.abs() >= x.abs() {
            (z < 0.) as usize
        } else {
            2 + (x < 0.) as usize
        };
        sides[tag * 4 + side] += 1;
    });
    key.extend(sides);
    roofs(b, |r| key.extend([r.kind as i32, m(r.rise)]));
    key
}

/// Twins beside each other, triplets, distinct shells and grid share.
fn measure(t: &Town) -> (usize, usize, usize, f32) {
    let looks: Vec<_> = t.buildings.iter().map(outside).collect();
    let (mut twins, mut triplets) = (0, 0);
    for (i, b) in t.buildings.iter().enumerate() {
        let mut near: Vec<_> = (0..looks.len())
            .filter(|&j| j != i)
            .map(|j| (b.pos.distance(t.buildings[j].pos), j))
            .filter(|n| n.0 < 40.)
            .collect();
        near.sort_by(|a, b| a.0.total_cmp(&b.0));
        let same = near
            .iter()
            .take(2)
            .filter(|n| looks[n.1] == looks[i])
            .count();
        twins += (same > 0) as usize;
        triplets += (same == 2) as usize;
    }
    // Bearings modulo a right angle, one bin per degree, best window of ten.
    let (mut bins, mut total) = ([0f32; 90], 0.);
    for (a, b, _) in &t.lanes {
        let d = *b - *a;
        let l = d.x.hypot(d.z);
        if l > 0.1 {
            bins[(d.x.atan2(d.z).to_degrees().rem_euclid(90.) as usize).min(89)] += l;
            total += l;
        }
    }
    let grid = (0..90)
        .map(|s| (0..10).map(|k| bins[(s + k) % 90]).sum::<f32>())
        .fold(0., f32::max)
        / total.max(1.);
    let distinct = looks.iter().collect::<HashSet<_>>().len();
    (twins, triplets, distinct, grid)
}

#[test]
fn neighbours_differ_and_streets_leave_the_grid() {
    let (mut twins, mut triplets, mut houses) = (0, 0, 0);
    let mut grids = vec![];
    let mut bad = vec![];
    let mut across = HashMap::<Vec<i32>, usize>::new();
    for t in atlas() {
        let (w, r, distinct, grid) = measure(t);
        println!(
            "{:24} {:5?} houses {:5} twins {w:4} triplets {r:3} shells {distinct:5} grid {:3.0}% lanes {}",
            t.name,
            t.layer,
            t.buildings.len(),
            grid * 100.,
            t.lanes.len()
        );
        twins += w;
        triplets += r;
        houses += t.buildings.len();
        for b in &t.buildings {
            *across.entry(outside(b)).or_default() += 1;
        }
        // A hamlet's lanes are pieces of its one road, which has no crossings.
        if t.buildings.len() >= 10 {
            grids.push(grid);
            if grid > GRID {
                bad.push((t.name, grid));
            }
        }
    }
    grids.sort_by(f32::total_cmp);
    println!(
        "REPETITION {houses} houses, {} shells, {twins} beside a twin, {triplets} beside two, grid median {:.0}% worst {:.0}%, over the limit {bad:?}",
        across.len(),
        grids[grids.len() / 2] * 100.,
        grids[grids.len() - 1] * 100.
    );
    assert!(twins as f32 <= TWINS * houses as f32, "{twins} of {houses}");
    // Three market tents of one cut at Larkwood's Roots. No house has two.
    assert!(triplets <= 1, "{triplets}");
    assert!(bad.is_empty(), "{bad:?}");
}

/// A street has houses along it. Both limits were set before the first
/// measurement: a wall within 10 m of the middle of the lane on at least half
/// of its sides, inside 600 m of the centre of a port ward.
const REACH: f32 = 10.;
const FRONTED: f32 = 0.5;

/// Sides of the lane with a wall, both sides with a wall, and all sides.
fn fronted(t: &Town) -> (usize, usize, usize) {
    let key = |p: Vec2| (p / 20.).floor().as_ivec2();
    let mut near = HashMap::<_, Vec<&Building>>::new();
    let mut doors = HashMap::<_, Vec<Vec2>>::new();
    for b in &t.buildings {
        near.entry(key(xz(b.pos))).or_default().push(b);
        let stop = xz(b.world(vec3(0., 0., b.hz + 2.35)));
        doors.entry(key(stop)).or_default().push(stop);
    }
    let around = |p: Vec2| {
        let k = key(p);
        (-1..=1).flat_map(move |x| (-1..=1).map(move |y| k + ivec2(x, y)))
    };
    let (mut walls, mut both, mut sides) = (0, 0, 0);
    for &(a, c, _) in &t.lanes {
        let (a, c) = (xz(a), xz(c));
        let l = a.distance(c);
        let path = around(c)
            .filter_map(|k| doors.get(&k))
            .flatten()
            .any(|d| d.distance(c) < 0.5);
        if path || l < 4. || a.lerp(c, 0.5).distance(t.centre) > 600. {
            continue;
        }
        let side = (c - a).perp() / l;
        for i in 0..(l / 4.) as usize {
            let p = a.lerp(c, (i as f32 + 0.5) * 4. / l);
            let wall = |s: f32| {
                (4..=(REACH * 2.) as usize).any(|d| {
                    let q = p + side * s * d as f32 * 0.5;
                    around(q).filter_map(|k| near.get(&k)).flatten().any(|b| {
                        let m = b.local(vec3(q.x, b.pos.y, q.y));
                        m.x.abs() <= b.hx && m.z.abs() <= b.hz
                    })
                })
            };
            let (left, right) = (wall(-1.), wall(1.));
            walls += left as usize + right as usize;
            both += (left && right) as usize;
            sides += 2;
        }
    }
    (walls, both, sides)
}

#[test]
fn port_wards_have_houses_along_their_streets() {
    let mut bad = vec![];
    for t in outer() {
        let (walls, both, sides) = fronted(t);
        let port = all()[..4]
            .iter()
            .chain([&all()[9], &all()[13]])
            .any(|p| p.centre == t.centre);
        println!(
            "STREETS {:20} port {port:5} walled sides {:3}% both {:3}% of {} m",
            t.name,
            walls * 100 / sides.max(1),
            both * 200 / sides.max(1),
            sides * 2
        );
        if port && (walls as f32) < FRONTED * sides as f32 {
            bad.push(t.name);
        }
    }
    assert!(bad.is_empty(), "{bad:?}");
}
