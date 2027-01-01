//! One town at a time. Follow surveyed junctions, the front steps and
//! the stair landings. An unmarked crossing is never a shortcut here.
//! Costs use millimetres along survey chords, not travel times on terrain.
use super::*;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
pub struct Address {
    pub seed: u32,
    pub floor: u8,
    pub slot: u8,
}

pub(super) type Links = Vec<Vec<(usize, u32)>>;
fn mm(m: f32) -> u32 {
    (1000. * m).round() as u32
}
fn link(graph: &mut Links, a: usize, b: usize, length: f32) {
    graph[a].push((b, mm(length)));
    graph[b].push((a, mm(length)));
}
fn xz(v: Vec3) -> Vec2 {
    vec2(v.x, v.z)
}

#[derive(Default)]
struct Marks {
    points: Vec<Vec3>,
    by_position: HashMap<[u32; 2], usize>,
    cells: HashMap<(i32, i32), Vec<usize>>,
}
fn cell(x: f32) -> i32 {
    (x / 32.).floor() as i32
}
impl Marks {
    fn insert(&mut self, p: Vec3) {
        let i = self.points.len();
        let k = xz(p).to_array().map(f32::to_bits);
        if *self.by_position.entry(k).or_insert(i) == i {
            self.points.push(p);
            self.cells
                .entry((cell(p.x), cell(p.z)))
                .or_default()
                .push(i);
        }
    }

    // At 385 km the smallest XZ increment is 31.25 mm. A shop entrance
    // computed by rotating its local frame may land either side of a cell.
    fn near(&self, a: Vec2, b: Vec2) -> impl Iterator<Item = usize> + '_ {
        let lo = a.min(b) - Vec2::splat(0.06);
        let hi = a.max(b) + Vec2::splat(0.06);
        (cell(lo.x)..=cell(hi.x)).flat_map(move |x| {
            (cell(lo.y)..=cell(hi.y))
                .flat_map(move |z| self.cells.get(&(x, z)).into_iter().flatten().copied())
        })
    }

    fn door(&self, b: &Building) -> Option<usize> {
        let stop = xz(b.world(vec3(0., 0., b.hz + 2.35)));
        let gap = |&i: &usize| xz(self.points[i]).distance_squared(stop);
        self.near(stop, stop)
            .filter(|i| gap(i) < 0.06 * 0.06)
            .min_by(|a, b| gap(a).total_cmp(&gap(b)))
    }

    // A frontage spur often starts partway along an older road. Split
    // there, preserving the short route between neighbouring shops.
    fn segment(&self, graph: &mut Links, a: Vec2, b: Vec2) {
        let axis = b - a;
        let mut stops = vec![];
        for i in self.near(a, b) {
            let p = xz(self.points[i]);
            let t = ((p - a).dot(axis) / axis.length_squared()).clamp(0., 1.);
            if (p - a).distance_squared(axis * t) < 0.06 * 0.06 {
                stops.push((t, i));
            }
        }
        stops.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
        for w in stops.windows(2) {
            let (i, j) = (w[0].1, w[1].1);
            link(graph, i, j, self.points[i].distance(self.points[j]));
        }
    }
}

pub(super) type Source = (u32, Address, usize);

// Each node retains only one nearest work address. A tie always goes
// to the same deed, even after the order of the plots in memory changes.
pub(super) fn nearest(graph: &Links, sources: Vec<Source>) -> Vec<Option<(u32, Address)>> {
    let mut found = vec![None; graph.len()];
    let mut queue: BinaryHeap<_> = sources.into_iter().map(Reverse).collect();
    while let Some(Reverse((cost, work, i))) = queue.pop() {
        if found[i].is_some() {
            continue;
        }
        found[i] = Some((cost, work));
        for &(j, d) in &graph[i] {
            if found[j].is_none() {
                queue.push(Reverse((cost + d, work, j)));
            }
        }
    }
    found
}

/// The walkable network of one district. The first nodes are the surveyed
/// marks in `points`, then one node for each floor in `floors`.
pub(super) struct Network {
    pub graph: Links,
    pub points: Vec<Vec3>,
    /// Index of the building and its storey.
    pub floors: Vec<(usize, u8)>,
    pub beds: Vec<Source>,
    pub jobs: Vec<Source>,
    pub visits: Vec<Source>,
    pub seats: Vec<Source>,
    /// Doors of shops, inns and halls in the older place the district grew around.
    pub old: Vec<Source>,
}

pub(super) fn survey(town: &Town) -> Result<Network, u32> {
    let old = all()
        .iter()
        .find(|t| t.layer == town.layer && t.centre == town.centre);
    let lanes = || old.into_iter().flat_map(|t| &t.lanes);
    let mut marks = Marks::default();
    for &(a, b, _) in lanes() {
        marks.insert(a);
        marks.insert(b);
    }
    let old_count = marks.points.len();
    for &(a, b, _) in &town.lanes {
        marks.insert(a);
        marks.insert(b);
    }
    let mut graph = vec![vec![]; marks.points.len()];
    for &(a, b, _) in lanes().chain(&town.lanes) {
        marks.segment(&mut graph, xz(a), xz(b));
    }
    let mut connected = vec![false; graph.len()];
    let mut todo: Vec<_> = (0..old_count).collect();
    while let Some(i) = todo.pop() {
        if std::mem::replace(&mut connected[i], true) {
            continue;
        }
        todo.extend(graph[i].iter().map(|&(j, _)| j));
    }

    let old = old.into_iter().flat_map(|t| &t.buildings)
        .filter(|b| matches!(b.kind, Use::Shop | Use::Inn | Use::Hall | Use::Tent))
        .filter_map(|b| Some((0, Address { seed: b.seed, floor: 0, slot: 0 }, marks.door(b)?)))
        .collect();
    let mut beds = vec![];
    let mut jobs = vec![];
    let mut visits = vec![];
    let mut seats = vec![];
    let mut floors = vec![];
    for (index, b) in town.buildings.iter().enumerate() {
        floors.extend((0..b.floors).map(|f| (index, f)));
        let door = marks.door(b).filter(|&i| connected[i]).ok_or(b.seed)?;
        let base = graph.len();
        graph.resize_with(base + b.floors as usize, Vec::new);
        link(&mut graph, door, base, b.hz + b.rise.hypot(2.35));
        let (bottom, top) = stair(b);
        let aisle = |p: Vec3| p.x.abs() + p.z.abs();
        let flight = aisle(bottom) + bottom.distance(top) + aisle(top);
        for i in 1..b.floors as usize {
            link(&mut graph, base + i - 1, base + i, flight);
        }
        stations(b, |s| {
            let id = Address {
                seed: b.seed,
                floor: s.floor,
                slot: s.slot,
            };
            let at = (mm(aisle(s.stand)), id, base + s.floor as usize);
            match s.kind {
                StationKind::Bed => beds.push(at),
                StationKind::Work => jobs.push(at),
                StationKind::Service => visits.push(at),
                StationKind::Seat => seats.push(at),
            }
        });
    }
    Ok(Network { graph, points: marks.points, floors, beds, jobs, visits, seats, old })
}

/// Give one group from outer(). Err(seed) identifies the first entrance
/// without a route to old paving. Each bed gets a nearest workplace and
/// a planned distance in metres, or None if no job can be reached.
/// This does not assign workers. Many neighbours can prefer one bench.
pub fn commutes(
    town: &Town,
    mut emit: impl FnMut(Address, Option<(Address, f32)>),
) -> Result<(), u32> {
    let Network { graph, beds, jobs, .. } = survey(town)?;
    let work = nearest(&graph, jobs);
    for (approach, home, i) in beds {
        emit(
            home,
            work[i].map(|(d, id)| (id, (d + approach) as f32 * 0.001)),
        );
    }
    Ok(())
}

#[test]
fn the_two_market_spurs_share_a_short_walk() {
    let mut marks = Marks::default();
    for x in [0., 100., 31.99, 48., 151.] {
        marks.insert(vec3(x, 0., 0.));
    }
    let mut graph = vec![vec![]; 5];
    marks.segment(&mut graph, Vec2::ZERO, vec2(100., 0.));
    let a = Address {
        seed: 12,
        floor: 1,
        slot: 2,
    };
    let b = Address { seed: 14, ..a };
    let work = nearest(&graph, vec![(0, b, 3), (0, a, 3)]);
    assert_eq!(work[2], Some((16_010, a)));
    assert_eq!(work[4], None);
}

#[test]
#[ignore = "Check access to original paving and nearest work from every new bed"]
fn each_new_home_can_reach_a_trade() {
    let mut distances = vec![];
    let mut doors = 0;
    for town in outer() {
        doors += town.buildings.len();
        commutes(town, |home, work| {
            let (job, d) = work.unwrap_or_else(|| panic!("No job near {home:?}"));
            assert!(d.is_finite() && d > 0. && home != job);
            distances.push(d);
        })
        .unwrap_or_else(|seed| panic!("{}: no road from {seed}", town.name));
    }
    assert!(distances.len() >= 230_000);
    distances.sort_unstable_by(f32::total_cmp);
    let n = distances.len();
    let [p50, p90, p95, p99, max] =
        [50, 90, 95, 99, 100].map(|p| distances[(n * p).div_ceil(100) - 1]);
    let near = distances.partition_point(|&d| d <= 100.);
    eprintln!(
        "{doors} doors, {n} beds, {near} within 100 m. Nearest work in metres, p50 {p50:.1}, p90 {p90:.1}, p95 {p95:.1}, p99 {p99:.1}, max {max:.1}"
    );
}

/// Every residential floor has a single route into the street. Search
/// once per household and add the last few metres for each bed later.
const LIMIT: u32 = 430_000;
type Options = Vec<Vec<(u32, u32)>>;
fn candidates(graph: &Links, beds: &[Source], jobs: &[Source]) -> Options {
    let mut at = vec![vec![]; graph.len()];
    for (j, &(walk, _, floor)) in jobs.iter().enumerate() {
        at[floor].push((walk, j as u32));
    }
    let mut choices = vec![vec![]; graph.len()];
    let mut seen = vec![usize::MAX; graph.len()];
    let mut queue = BinaryHeap::new();
    let mut previous = None;
    for &(_, _, start) in beds {
        if previous.replace(start) == Some(start) {
            continue;
        }
        // Reserve one millimetre per rounded leg, including both end
        // aisles, so rounding cannot push a chosen route above the cap.
        queue.push(Reverse((2u32, start)));
        while let Some(Reverse((cost, i))) = queue.pop() {
            if seen[i] == start {
                continue;
            }
            seen[i] = start;
            for &(walk, j) in &at[i] {
                if cost + walk <= LIMIT {
                    choices[start].push((cost + walk, j));
                }
            }
            for &(j, d) in &graph[i] {
                if cost + d + 1 <= LIMIT && seen[j] != start {
                    queue.push(Reverse((cost + d + 1, j)));
                }
            }
        }
        choices[start].sort_unstable();
    }
    choices
}

/// Plan one simultaneous shift on demand. A worker above a shop may
/// take the stairs directly. Unpaired beds are reported with None.
/// No resident identities, occupations or schedule state are mutated.
pub fn pair_workplaces(
    town: &Town,
    emit: impl FnMut(Address, Option<(Address, f32)>),
) -> Result<(), u32> {
    let Network { graph, beds, jobs, .. } = survey(town)?;
    assign(&graph, beds, jobs, emit);
    Ok(())
}

pub(super) fn assign(
    graph: &Links,
    mut beds: Vec<Source>,
    mut jobs: Vec<Source>,
    mut emit: impl FnMut(Address, Option<(Address, f32)>),
) {
    beds.sort_unstable_by_key(|s| s.1);
    jobs.sort_unstable_by_key(|s| s.1);
    let choices = candidates(graph, &beds, &jobs);
    let options: Vec<_> = beds
        .iter()
        .map(|&(walk, _, floor)| {
            let v = &choices[floor];
            &v[..v.partition_point(|&(d, _)| d + walk <= LIMIT)]
        })
        .collect();
    let mut held = vec![None; jobs.len()];
    let mut assigned = vec![None; beds.len()];
    let mut next = vec![0; beds.len()];

    // Widen the search a short street at a time. A remote household
    // should not take the only nearby job before its neighbours apply.
    for radius in (20_000..LIMIT).step_by(20_000).chain([LIMIT]) {
        for (i, &(walk, _, _)) in beds.iter().enumerate() {
            if assigned[i].is_some() {
                continue;
            }
            while let Some(&(cost, j)) = options[i].get(next[i]) {
                if walk + cost > radius {
                    break;
                }
                next[i] += 1;
                if held[j as usize].is_none() {
                    held[j as usize] = Some(i);
                    assigned[i] = Some((j, walk + cost));
                    break;
                }
            }
        }
    }

    // One exchange can free a post for a household with no alternative.
    // Taken slots remain taken, so a skipped option never needs revisiting.
    for (i, &(walk, _, _)) in beds.iter().enumerate() {
        if assigned[i].is_some() {
            continue;
        }
        for &(cost, j) in options[i] {
            let prev = held[j as usize].unwrap();
            let row = options[prev];
            while next[prev] < row.len() && held[row[next[prev]].1 as usize].is_some() {
                next[prev] += 1;
            }
            if let Some(&(other, k)) = row.get(next[prev]) {
                held[k as usize] = Some(prev);
                held[j as usize] = Some(i);
                assigned[prev] = Some((k, beds[prev].0 + other));
                assigned[i] = Some((j, walk + cost));
                break;
            }
        }
    }
    for ((_, home, _), slot) in beds.into_iter().zip(assigned) {
        emit(
            home,
            slot.map(|(j, d)| (jobs[j as usize].1, d as f32 / 1000.)),
        );
    }
}

#[test]
#[ignore = "Pair distinct work and sleep stations across the entire outer survey"]
fn a_shift_has_individual_beds_and_benches() {
    use std::collections::BTreeSet;
    let mut beds = BTreeSet::new();
    let mut jobs = BTreeSet::new();
    let mut distances = vec![];
    for town in outer() {
        let before = jobs.len();
        let mut available = BTreeSet::new();
        let mut homes = BTreeSet::new();
        for b in &town.buildings {
            stations(b, |s| {
                let address = Address {
                    seed: b.seed,
                    floor: s.floor,
                    slot: s.slot,
                };
                match s.kind {
                    StationKind::Bed => assert!(homes.insert(address)),
                    StationKind::Work => assert!(available.insert(address)),
                    StationKind::Service | StationKind::Seat => {}
                }
            });
        }
        pair_workplaces(town, |home, work| {
            assert!(homes.remove(&home) && beds.insert(home));
            if let Some((job, d)) = work {
                assert!(available.remove(&job) && jobs.insert(job));
                assert!(d > 0. && d <= 430.);
                distances.push(d);
            }
        })
        .unwrap();
        assert!(homes.is_empty());
        eprintln!("{}: {} pairs", town.name, jobs.len() - before);
    }
    let n = distances.len();
    distances.sort_unstable_by(f32::total_cmp);
    let [p50, p90, p95, p99, max] =
        [50, 90, 95, 99, 100].map(|p| distances[(n * p).div_ceil(100) - 1]);
    let near = distances.partition_point(|&d| d <= 100.);
    eprintln!(
        "{n} distinct pairs, {} spare beds, {near} within 100 m. Walking metres, p50 {p50:.1}, p90 {p90:.1}, p95 {p95:.1}, p99 {p99:.1}, max {max:.3}",
        beds.len() - n
    );
    assert!(n >= 230_000);
}
