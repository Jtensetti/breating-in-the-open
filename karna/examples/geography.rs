//! Run with cargo run --frozen -p karna --example geography.
//! Sample the playable square on the collision grid without building actors.
use karna::{Vec2, varld::*};
use std::collections::VecDeque;

const STEP: usize = 16;
const N: usize = 8000 / STEP;
fn main() {
    let mut surface = Vec::with_capacity(N * N);
    let mut deep = Vec::with_capacity(N * N);
    for z in 0..N {
        for x in 0..N {
            let pos = |v: usize| (v * STEP + STEP / 2) as f32 - 4000.;
            let (x, z) = (pos(x), pos(z));
            let (above, below) = (hojd(x, z), hojd_under(x, z));
            assert!(
                above.is_finite()
                    && above < 150.
                    && above > -100.
                    && ar_under(below)
                    && below.is_finite(),
                "layer overlap at {x},{z}: {above}, {below}"
            );
            surface.push(above);
            deep.push(below);
        }
    }
    for (name, grid) in [("Surface", &surface), ("Underfold", &deep)] {
        let min = grid.iter().copied().fold(f32::INFINITY, f32::min);
        let max = grid.iter().copied().fold(f32::NEG_INFINITY, f32::max);
        println!(
            "{name} sampled elevations {min:.2}..{max:.2} m, {} samples at {STEP} m",
            grid.len()
        );
    }
    // Ground above sea level is a geometric measure only. This deliberately
    // excludes bridges and does not infer a walkable route over a cliff.
    let mut labels = vec![0usize; N * N];
    let mut areas = vec![0usize];
    for start in 0..N * N {
        if labels[start] != 0 || surface[start] <= 0. {
            continue;
        }
        let tag = areas.len();
        areas.push(0);
        let mut queue = VecDeque::from([start]);
        labels[start] = tag;
        while let Some(k) = queue.pop_front() {
            areas[tag] += 1;
            assert!(
                k % N > 0 && k % N < N - 1 && k >= N && k < N * N - N,
                "dry ground at survey edge"
            );
            for next in [k - 1, k + 1, k - N, k + N] {
                if labels[next] == 0 && surface[next] > 0. {
                    labels[next] = tag;
                    queue.push_back(next);
                }
            }
        }
    }
    let land = |p: Vec2| {
        let at = |x: f32| ((x + 4000.) / STEP as f32) as usize;
        let id = labels[at(p.x) + N * at(p.y)];
        assert_ne!(id, 0, "submerged settlement {p:?}");
        id
    };
    let inner = land(LA);
    assert_eq!(inner, land(YTTRE[0].mitt), "disconnected mainland");
    for i in 0..4 {
        assert_eq!(land(by(i)), inner);
    }
    for port in &YTTRE {
        assert_eq!(land(port.mitt), inner, "{}", port.ort);
    }
    let area = |cells: usize| cells as f32 * (STEP * STEP) as f32 / 1e6;
    println!(
        "Emergent ground {:.2} km², connected ground containing all arrivals {:.2} km²",
        area(areas.iter().sum()),
        area(areas[inner])
    );
    for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
        for j in 0..32 {
            let d = Vec2::from_angle(j as f32 * std::f32::consts::TAU / 32.);
            let rim = strandradie(i, d);
            for k in 0..=10 {
                let q = d * rim * (k as f32 * 0.1);
                let top = y + o_relief(i, q);
                assert!(
                    top > 150. && top.is_finite() && top > hojd(x + q.x, z + q.y),
                    "island {i} {q:?}"
                );
            }
        }
    }
    println!(
        "{} islands, {} radial samples, 4 homes, 12 ports, 1 common capital",
        OAR.len(),
        OAR.len() * 32 * 11
    );
}
