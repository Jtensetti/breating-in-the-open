//! Beyond the verges, forage follows soil, snow, shorelines and the
//! contour of a hill. Discover a clearing only when its cell first wakes.
use super::*;

const TAG: u64 = (1 << 63) | (1 << 51);
const SIDE: i16 = 120;
type Paths = Vec<(u8, Round)>;

fn index(c: Cell) -> Option<usize> {
    let edge = SIDE / 2;
    if c.rum != 0 || c.under || !(-edge..edge).contains(&c.x) || !(-edge..edge).contains(&c.z) {
        return None;
    }
    Some(((c.z + edge) * SIDE + (c.x + edge)) as usize)
}

fn cache() -> &'static [OnceLock<Paths>] {
    static ALL: OnceLock<Vec<OnceLock<Paths>>> = OnceLock::new();
    ALL.get_or_init(|| (0..SIDE * SIDE).map(|_| OnceLock::new()).collect())
}

pub(super) fn marked(id: u64) -> bool {
    id & !0x3ffff == TAG
}

pub(super) fn beat(id: u64) -> Option<&'static Round> {
    let i = ((id & 0x3ffff) >> 4) as usize;
    cache()
        .get(i)?
        .get()?
        .iter()
        .find(|(slot, _)| u64::from(*slot) == id & 15)
        .map(|p| &p.1)
}

// Big animals have a broad silhouette and a longer personal space.
// At the water's edge keep the uphill banks available for a second rider.
fn fauna(mark: Mark, y: f32, choice: f32) -> &'static [Sort] {
    match mark {
        Mark::Sand if y < 3. => &[Flotare, Flotare],
        Mark::Sand if choice < 0.24 => &[Sandval],
        Mark::Aska if choice < 0.12 => &[Stenrygg],
        Mark::Aska | Mark::Sten => &[Stenbagge, Stenbagge],
        Mark::Moss => &[Flotare, Flotare],
        Mark::Sno | Mark::Ljung if choice < 0.23 => &[Jattebock, Ragbock],
        Mark::Sno => &[Vindlopare, Vindlopare],
        _ if y > 36. && choice < 0.65 => &[Vindlopare, Vindlopare],
        _ if choice < 0.18 => &[Jattebock],
        _ => &[Ragbock, Ragbock, Ragbock],
    }
}

fn survey(v: &Varld, c: Cell, existing: &[Bo]) -> Paths {
    let (x, z) = (i32::from(c.x), i32::from(c.z));
    let centre = vec2(x as f32 + 0.5, z as f32 + 0.5) * CELL;
    let mut paths = Vec::new();
    let roll = |k: i32| hash(71 * x + 233 * k + 19, 113 * z - 439 * k);
    if centre.length() > VARLD_R + 32. || existing.iter().filter(|b| b.pos.y < 125.).count() >= 6 {
        return paths;
    }
    let mut pack = existing.iter().any(|b| b.sort.def().lag == Lag::Kvav);
    let mut grazing = existing
        .iter()
        .any(|b| b.pos.y < 125. && b.sort.def().lag == Lag::Vild);
    // Search two different clearings. A water margin or a shelf on a
    // hillside can support a group even when the centre is submerged.
    for j in 0..2 {
        if j == 1 && grazing && roll(4) > 0.26 {
            break;
        }
        let seed = 5 + 11 * j;
        let mut best = None;
        for k in 0..4 {
            let p = centre + vec2(roll(seed + k * 2) - 0.5, roll(seed + k * 2 + 1) - 0.5) * 43.;
            let distance = vag_avst(p);
            if distance < 22.
                || p.length() < 80.
                || p.length() > VARLD_R - 25.
                || (0..4).any(|i| by(i).distance(p) < 58. || dungeon(i).distance(p) < 26.)
                || p.distance(LA) < 73.
                || YTTRE.iter().any(|o| o.mitt.distance(p) < 46.)
            {
                continue;
            }
            if existing
                .iter()
                .any(|b| b.pos.y < 125. && flat(b.pos).distance(p) < 16.)
                || paths
                    .iter()
                    .any(|(_, r): &(u8, Round)| r.nearest(p).distance(p) < 18.)
            {
                continue;
            }
            let y = hojd(p.x, p.y);
            if !(0.9..122.).contains(&y) {
                continue;
            }
            let normal = v.normal(p.x, p.y, false);
            if normal.y < 0.93 {
                continue;
            }
            let mark = v.mark(p.x, p.y, false);
            if matches!(mark, Mark::Vatten | Mark::Lava) {
                continue;
            }
            let value = normal.y
                + if y < 3. || matches!(mark, Mark::Moss | Mark::Sno | Mark::Ljung) {
                    0.07
                } else {
                    0.
                };
            if best.is_none_or(|(s, ..): (f32, Vec2, f32, Mark, Vec3)| s < value) {
                best = Some((value, p, y, mark, normal));
            }
        }
        let Some((_, p, y, mark, n)) = best else {
            continue;
        };
        let stalk = !pack
            && vag_avst(p) > 80.
            && zon(0, point(p, y)) == Zon::Ytan
            && YTTRE.iter().all(|o| o.mitt.distance(p) > 170.)
            && (0..4).all(|i| by(i).distance(p) > BY_FRED + 55.)
            && p.distance(LA) > 215.
            && roll(seed + 8) < if grazing { 0.31 } else { 0.12 };
        let party = if stalk {
            match mark {
                Mark::Moss | Mark::Sand => &[Blasare, Kvaving][..],
                Mark::Aska | Mark::Sten => &[Buse, Kvaving],
                _ => &[Kvaving, Kvaving],
            }
        } else {
            fauna(mark, y, roll(seed + 9))
        };
        let angle = std::f32::consts::TAU * roll(seed + 10);
        let contour = flat(n).perp().normalize_or(vec2(angle.cos(), angle.sin()));
        for (i, &sort) in party.iter().enumerate() {
            let origin = p + contour.perp() * [0., 4.3, -4.3][i];
            let work = if stalk { Work::Hunt } else { Work::Range };
            'beat: for d in [
                contour,
                contour.perp(),
                (contour + contour.perp()).normalize(),
            ] {
                for length in [12, 7, 4] {
                    let start = origin - d * (length as f32 * 0.5);
                    let end = origin + d * (length as f32 * 0.5);
                    if ![start, end]
                        .iter()
                        .all(|q| (*q - centre).abs().max_element() < CELL * 0.5 - sort.def().r - 1.)
                    {
                        continue;
                    }
                    if !(0..=length).all(|s| {
                        let q = start + d * s as f32;
                        paths.iter().all(|(_, r)| {
                            r.nearest(q).distance(q) > r.sort.def().r + sort.def().r + 0.85
                        }) && clear_ground(v, q, sort, work)
                    }) {
                        continue;
                    }
                    let ground = |q: Vec2| point(q, v.hojd(q.x, q.y, false));
                    paths.push((
                        (j * 4 + i as i32) as u8,
                        Round {
                            sort,
                            start: ground(start),
                            end: ground(end),
                        },
                    ));
                    if stalk {
                        pack = true;
                    } else {
                        grazing = true;
                    }
                    break 'beat;
                }
            }
        }
    }
    v.glom(point(centre, 0.), 92.);
    paths
}

pub(in crate::innehall) fn populate(c: Cell, out: &mut Vec<Bo>) {
    let Some(i) = index(c) else {
        return;
    };
    let paths = cache()[i].get_or_init(|| SURVEY.with(|v| survey(v, c, out)));
    out.extend(paths.iter().map(|(slot, r)| Bo {
        id: TAG | (i as u64) << 4 | u64::from(*slot),
        sort: r.sort,
        pos: r.start,
        folk: None,
        nr: 0,
    }));
}

#[test]
fn live_wildlife_keeps_its_footing_on_active_cells() {
    use std::{collections::HashSet, time::Instant};
    let mut cset = HashSet::new();
    let mut sim = Sim::ny(1);
    // Several independent 5 x 5 patches as woken by players. Include
    // coastal, inland, marsh, snow and ridge terrain in the same process.
    for q in [
        vec2(-520., 182.),
        vec2(297., -1094.),
        vec2(696., 132.),
        vec2(-658., 1020.),
    ]
    .into_iter()
    .chain(
        YTTRE
            .iter()
            .map(|town| town.mitt + town.mitt.normalize().perp() * 244.),
    ) {
        let centre = Cell::vid(0, point(q, 0.));
        for x in centre.x - 2..=centre.x + 2 {
            for z in centre.z - 2..=centre.z + 2 {
                let c = Cell { x, z, ..centre };
                if !cset.insert(c) {
                    continue;
                }
                for b in befolkning(c) {
                    if marked(b.id) {
                        sim.lagg_till(ny_bo(&sim, &b));
                    }
                }
            }
        }
    }
    let initial = sim.v.iter().map(|e| e.k.pos).collect::<Vec<_>>();
    let mut moved = vec![0f32; initial.len()];
    let mut costs = vec![];
    let mut faults = HashMap::new();
    for tick in 0..900 {
        let start = Instant::now();
        sim.steg();
        if tick > 30 {
            costs.push(start.elapsed().as_secs_f64() * 1000.);
        }
        assert_eq!(initial.len(), sim.v.len());
        for (j, e) in sim.v.iter().enumerate() {
            let p = e.k.pos;
            moved[j] = moved[j].max(flat(initial[j]).distance(flat(p)));
            if Cell::vid(0, p) != Cell::vid(0, e.hem)
                || (p.y - sim.varld.hojd(p.x, p.z, false)).abs() > 0.05
            {
                faults.entry(e.id).or_insert((e.sort, tick, p, e.k.lage));
            }
        }
    }
    let idle = moved
        .iter()
        .enumerate()
        .filter(|(_, m)| **m < 1.)
        .map(|(i, _)| (sim.v[i].sort, sim.v[i].hem))
        .collect::<Vec<_>>();
    costs.sort_by(f64::total_cmp);
    eprintln!(
        "{} cells, {} new wilderness bodies, {} moved, p95 {:.3}ms, {} footing faults",
        cset.len(),
        initial.len(),
        initial.len() - idle.len(),
        costs[costs.len() * 95 / 100],
        faults.len()
    );
    assert!(
        faults.is_empty(),
        "{:?}",
        faults.iter().take(6).collect::<Vec<_>>()
    );
    assert!(idle.is_empty(), "{idle:?}");
}
