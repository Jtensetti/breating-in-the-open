//! Measures how alike neighbouring houses are and how strictly streets follow
//! one grid. The limits were set before the first measurement.
use super::*;
use std::collections::{HashMap, HashSet};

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
