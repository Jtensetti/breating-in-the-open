//! Run with cargo run --frozen -p karna --example geography.
//! Survey the shared square and the original home chart without building actors.
use karna::{Vec2, kemi::Mark, varld::*};
use std::collections::VecDeque;

const STEP: usize = 16;
const N: usize = 2 * LOCAL_HALF as usize / STEP;
fn main() {
    let width = 2 * HALF_WORLD as usize / 1000;
    let mut dry = [0; 4];
    let mut range = [(f32::MAX, f32::MIN); 2];
    for j in 0..width {
        for i in 0..width {
            let metre = |k| (k as f32 + 0.5) * 1000. - HALF_WORLD;
            let (x, z) = (metre(i), metre(j));
            let floors = [hojd(x, z), hojd_under(x, z)];
            assert!(floors[0] > -100. && floors[0] < 150. && ar_under(floors[1]));
            for ((low, high), h) in range.iter_mut().zip(floors) {
                assert!(h.is_finite());
                *low = low.min(h);
                *high = high.max(h);
            }
            if floors[0] > 0. {
                dry[(i >= width / 2) as usize + 2 * (j >= width / 2) as usize] += 1;
            }
        }
    }
    let land = dry.iter().sum::<usize>();
    println!(
        "Shared square {width} x {width} km, {} one-kilometre cells, {land} dry, {} wet. Dry by quadrant {dry:?}",
        width * width,
        width * width - land
    );
    println!("Sampled height ranges (Reach, Underfold) {range:?}");
    println!(
        "Outer sights {}, remote islands {}, deep sites {}",
        expanse::reach::SIGHTS.len(),
        expanse::sky::all().len(),
        expanse::deep::SIGHTS.len()
    );
    dry_trails();
    work_routes();
    println!("Home chart:");

    let mut surface = Vec::with_capacity(N * N);
    let mut deep = Vec::with_capacity(N * N);
    for z in 0..N {
        for x in 0..N {
            let pos = |v: usize| (v * STEP + STEP / 2) as f32 - LOCAL_HALF;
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
        let at = |x: f32| ((x + LOCAL_HALF) / STEP as f32) as usize;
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

/// Sample the ground every half metre along each unbridged centreline.
/// Gaps on either side of a tile boundary must not turn a trail into soft ground.
fn dry_trails() {
    let mut length = 0_f64;
    let mut points = 0;
    let mut count = 0;
    let mut check = |name: &str, path: &[Vec2]| {
        count += 1;
        for pair in path.windows(2) {
            let [a, b] = [pair[0], pair[1]];
            let span = a.distance(b);
            let steps = (span * 2.).ceil() as usize;
            length += f64::from(span);
            for i in 1..=steps {
                let p = a.lerp(b, i as f32 / steps as f32);
                let h = surface_floor(p.x, p.y);
                assert!(vag_avst(p) < 0.1, "trail gap at {name} {p:?}");
                assert!(
                    h > 0.4 && !matches!(mark_typ(p.x, p.y, h, 1.), Mark::Vatten | Mark::Lava),
                    "trail needs a crossing at {name} {p:?}"
                );
                points += 1;
            }
        }
    };
    for (i, &(name, _)) in expanse::reach::SIGHTS.iter().enumerate() {
        check(name, &expanse::prospect::trail(i));
        check(name, expanse::prospect::work_path(i));
    }
    for (cut, path) in vaults::CUTS.iter().zip(vaults::approaches()) {
        check(cut.name, path);
    }
    println!("{count} dry trails, {length:.1} horizontal metres, {points} samples");
}

#[derive(Default)]
struct Survey {
    routes: usize,
    metres: f64,
    samples: usize,
}

impl Survey {
    fn trace(&mut self, path: &[Vec2], mut check: impl FnMut(Vec2)) {
        assert!(path.len() >= 2);
        self.routes += 1;
        for w in path.windows(2) {
            let span = w[0].distance(w[1]);
            assert!(span.is_finite() && span > 0.);
            let steps = (span * 2.).ceil() as usize;
            self.metres += f64::from(span);
            self.samples += steps;
            for k in 1..=steps {
                check(w[0].lerp(w[1], k as f32 / steps as f32));
            }
        }
    }

    fn report(self, label: &str) {
        println!(
            "{} {label}, {:.1} horizontal metres, {} samples",
            self.routes, self.metres, self.samples
        );
    }
}

fn work_routes() {
    use expanse::{deep, landings, reach, sky};

    let mut shore = Survey::default();
    let tracks = landings::tracks();
    assert_eq!(tracks.len(), 5);
    let deck = landings::gangway();
    let mid = Vec2::new(deck.x, deck.z);
    let axis = Vec2::from_angle(deck.rot);
    assert!(axis.dot(reach::SIGHTS[3].1.normalize().perp()).abs() > 0.999);
    assert!(surface_floor(mid.x, mid.y) < 0.);
    for bank in [mid - axis * deck.hx, mid + axis * deck.hx] {
        assert!((surface_floor(bank.x, bank.y) - deck.y1).abs() < 0.05);
    }
    for (i, path) in tracks.iter().enumerate() {
        let mut crossed = false;
        shore.trace(path, |p| {
            assert!(vag_avst(p) < 0.1, "lost harbour track {i} at {p}");
            if deck.avst(p.x, p.y).0 <= 0. {
                assert_eq!(i, 3, "unexpected gangway on track {i}");
                crossed |= p.distance(mid) < 0.3;
            } else {
                assert!(surface_floor(p.x, p.y) > 0., "wet track {i} at {p}");
            }
        });
        assert_eq!(crossed, i == 3, "Split Quay crossing on track {i}");
    }
    shore.report("harbour work tracks");

    let mut drift = Survey::default();
    for &isle in sky::all() {
        let Some(way) = isle.landing() else { continue };
        assert_eq!(isle.centre + way.points[0], sky::approach(isle.centre));
        drift.trace(&way.points, |q| {
            let p = isle.centre + q;
            let local = p - isle.centre;
            let (height, normal) = isle.deck(local).expect("low way off island");
            assert_eq!(o_yta(p.x, p.y), Some(height));
            assert!(
                normal.y > 0.9 && way.wear(local) >= 0.59,
                "lost low way at {p}"
            );
        });
    }
    assert_eq!(drift.routes, sky::SIGHTS.len());
    drift.report("sky low ways");

    let mut below = Survey::default();
    for (i, trail) in deep::trails().iter().enumerate() {
        let (name, junction) = deep::SIGHTS[i];
        let bearing = deep::chamber_bearing(i);
        let end = trail.path[4] - junction;
        assert_eq!(trail.path[0], junction);
        assert!(
            end.dot(bearing) > 0. && end.perp_dot(bearing).abs() < 0.05,
            "wrong chamber at {name}"
        );
        below.trace(&trail.path, |p| {
            assert!(ar_under(under_floor(p.x, p.y)), "{name} at {p}");
            // The through gallery deliberately remains bare at the junction.
            if p.distance(junction) >= 10. {
                assert!(trail.wear(p) >= 0.5 && deep::packed(p), "{name} at {p}");
            }
        });
    }
    below.report("Underfold branches");
    let mut aprons = Survey::default();
    for (i,a) in deep::aprons().iter().enumerate() {
        let start = YTTRE[a.port].mitt;
        assert_eq!(a.path[0],start);
        assert_eq!(a.path[8],deep::roads()[4+i].point(0.));
        aprons.trace(&a.path, |p|{
            if p.distance(start)>10. && p.distance(a.path[8])>0.5 {
                assert!(deep::packed(p), "lost {} exit at {p}",YTTRE[a.port].ort);
            }
        });
    }
    aprons.report("Lower quay approaches");

    // Sum the curved alignment in short chords. A two metre spacing
    // limits f32 rounding on the far chart and matches the collision grid.
    let mut total = 0.;
    for road in deep::roads() {
        let (from, start) = (road.from, road.point(0.));
        let (to, end) = (road.to, road.point(1.));
        let count = (road.length() / 2.).ceil() as usize;
        let mut last = start;
        let mut metres = 0.;
        for k in 1..=count {
            let at = road.point(k as f32 / count as f32);
            metres += f64::from(last.distance(at));
            if at.distance(start).min(at.distance(end)) > 12. {
                assert!(deep::packed(at), "lost road from {from} to {to} at {at}");
            }
            last = at;
        }
        total += metres;
        println!("{from} to {to} {:.2} km", metres / 1000.);
    }
    println!("Underfold main roads {:.2} km in plan", total / 1000.);
}
