//! Small working parties and Copperjaw herds in clearings on larger islands.
//! They use the ordinary wandering brain, which picks a spot up to seven
//! metres from home on each axis and walks straight there. A party therefore
//! needs a whole clearing that is safe to cross, or it is left out.
//!
//! Brindlehorns, Gullumps and Skerricks bolt from visitors in a straight line.
//! Without the surveyed rounds in `islands` they would run over the cliff, so
//! only Copperjaws graze here.
use super::*;
use karna::island_life::island_story;
use std::sync::OnceLock;

// Bits 49, 50 and 51 mark island rounds, road parties and roadside wildlife.
const NEIGHBOUR: u64 = 1 << 63 | 1 << 52;
const STEP: f32 = 1.4;
/// Clearing half-width in steps: seven metres of wandering, plus the
/// largest offset below.
const REACH: i32 = 6;
const OFFSETS: [Vec2; 3] = [vec2(-1.1, -0.6), vec2(1.1, -0.6), vec2(0., 1.2)];

fn id(i: usize, slot: usize) -> u64 {
    NEIGHBOUR | (i as u64) << 8 | slot as u64
}

fn surface(i: usize, q: Vec2) -> Vec3 {
    let (x, z, y, _) = OAR[i];
    vec3(x + q.x, y + o_relief(i, q), z + q.y)
}

/// Kite's End keeps its surveyed rounds: its lanes, brook and practice patch
/// leave no safe clearing. Small islands and some larger ones stay quiet.
fn settled(i: usize) -> bool {
    i != 0 && OAR[i].3 >= 34. && (i % 4 != 3 || island_spring(i).is_some())
}

fn party(i: usize) -> &'static [Sort] {
    if island_story(i).wildlife == Sort::Stenbagge {
        &[Sort::Stenbagge, Sort::Stenbagge, Sort::Folk]
    } else {
        &[Sort::Folk, Sort::Folk]
    }
}

/// Built once, when the first eligible island wakes.
fn objects() -> &'static [Obj] {
    static OBJECTS: OnceLock<Vec<Obj>> = OnceLock::new();
    OBJECTS.get_or_init(fixed_island_objects)
}

struct Survey {
    island: usize,
    /// Places to keep free: centre and radius, local to the island.
    reserved: Vec<(Vec2, f32)>,
    /// Trees and loose rocks. A walker can go round one.
    scenery: Vec<Vec2>,
    stall: Vec2,
}

impl Survey {
    fn new(i: usize) -> Self {
        let (x, z, y, r) = OAR[i];
        let local = |p: Vec3| vec2(p.x - x, p.z - z);
        let here = |p: Vec3| (p.y - y).abs() < 15. && local(p).length() < r + 3.;
        let mut survey = Self {
            island: i,
            reserved: vec![],
            scenery: vec![],
            stall: Vec2::ZERO,
        };
        for o in objects().iter().filter(|o| here(o.pos)) {
            use Objekt::*;
            let q = local(o.pos);
            match o.sort {
                Lov | Gran | Dod | Palm | Svamptrad | Sten | Stubbe | Askvaxt => {
                    survey.scenery.push(q)
                }
                Hydda | Stall | Smedja | Torn => {
                    survey.reserved.push((q, 2.6 * o.s + 1.));
                    // Doors face local +Z, as in sky_houses.
                    let door = vec2(-o.rot.sin(), o.rot.cos());
                    survey.reserved.push((q + door * (2.1 * o.s + 1.3), 2.4));
                }
                Trade => {
                    survey.reserved.push((q, 2.6));
                    if (o.id >> 8 & 255) as usize == i {
                        survey.stall = q;
                    }
                }
                Andhal => survey.reserved.push((q, 3.8)),
                Lager => survey.reserved.push((q, 2.8)),
                _ => survey.reserved.push((q, 1.8 * o.s.max(1.))),
            }
        }
        // Room to talk to a resident, inspect a worksite or take a lift.
        for p in karna::uppdrag::alla()
            .iter()
            .map(|a| a.pos)
            .chain(hissar().into_iter().map(|(p, _, _)| p))
            .chain([karna::uppdrag::oplats(i as u8)])
            .filter(|&p| here(p))
        {
            survey.reserved.push((local(p), 3.4));
        }
        survey
    }

    /// Room for the widest body here, a Copperjaw with a radius of 1.1 metres.
    fn clear(&self, q: Vec2) -> bool {
        let (i, r) = (self.island, OAR[self.island].3);
        q.length() + 2.8 < strandradie(i, q)
            // The central landing and the southern path to the launch grate.
            && q.length() > 4.
            && q.distance(vec2(0.05 * r, q.y.max(0.))) > 2.6
            && spring_clear(i, q, 1.4)
            && self.reserved.iter().all(|&(p, room)| p.distance(q) > room)
            && !islands::near_worker_path(i, surface(i, q))
            && o_normal(i, q).y > 0.86
    }

    fn clearing(&self) -> Option<Vec2> {
        let (x, z, _, r) = OAR[self.island];
        let n = (r / STEP) as i32;
        let width = 2 * n + 1;
        let at = |a: i32, b: i32| vec2(a as f32, b as f32) * STEP;
        let index = |a: i32, b: i32| ((b + n) * width + a + n) as usize;
        let mut free = vec![false; (width * width) as usize];
        for b in -n..=n {
            for a in -n..=n {
                free[index(a, b)] = self.clear(at(a, b));
            }
        }
        let half = REACH as f32 * STEP;
        let cell = |q: Vec2| Cell::vid(0, vec3(x + q.x, OAR[self.island].2, z + q.y));
        let mut best: Option<(f32, Vec2)> = None;
        for b in -n + REACH..=n - REACH {
            for a in -n + REACH..=n - REACH {
                let q = at(a, b);
                // The entire clearing stays with one cell owner.
                if !free[index(a, b)]
                    || cell(q - Vec2::splat(half)) != cell(q + Vec2::splat(half))
                    || self.scenery.iter().any(|p| p.distance(q) < 3.2)
                    || !(-REACH..=REACH)
                        .all(|v| (-REACH..=REACH).all(|u| free[index(a + u, b + v)]))
                {
                    continue;
                }
                let trees = self
                    .scenery
                    .iter()
                    .filter(|&&p| (p - q).abs().max_element() < half + 1.)
                    .count();
                // Prefer open ground a short walk from the island's trade.
                let score = trees as f32 * 6. + (q.distance(self.stall) - 14.).abs();
                if best.is_none_or(|(old, _)| score < old) {
                    best = Some((score, q));
                }
            }
        }
        best.map(|(_, q)| q)
    }
}

fn clearing(i: usize) -> Option<Vec2> {
    static SITES: [OnceLock<Option<Vec2>>; OAR.len()] = [const { OnceLock::new() }; OAR.len()];
    *SITES[i].get_or_init(|| {
        if settled(i) {
            Survey::new(i).clearing()
        } else {
            None
        }
    })
}

pub(super) fn populate(cell: Cell, out: &mut Vec<Bo>) {
    let low = vec2(cell.x as f32, cell.z as f32) * CELL;
    for (i, &(x, z, _, r)) in OAR.iter().enumerate() {
        let near = vec2(x, z).clamp(low, low + Vec2::splat(CELL));
        if near.distance_squared(vec2(x, z)) > r * r {
            continue;
        }
        let Some(centre) = clearing(i) else { continue };
        for (slot, (&sort, offset)) in party(i).iter().zip(OFFSETS).enumerate() {
            let pos = surface(i, centre + offset);
            if Cell::vid(0, pos) == cell {
                out.push(Bo {
                    id: id(i, slot),
                    sort,
                    pos,
                    folk: None,
                    nr: i as u16,
                });
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::{HashMap, HashSet};

    fn flat(p: Vec3) -> Vec2 {
        vec2(p.x, p.z)
    }

    fn island_cells(i: usize) -> Vec<Cell> {
        let (x, z, y, r) = OAR[i];
        let a = Cell::vid(0, vec3(x - r, y, z - r));
        let b = Cell::vid(0, vec3(x + r, y, z + r));
        (a.x..=b.x)
            .flat_map(|x| (a.z..=b.z).map(move |z| Cell { x, z, ..a }))
            .collect()
    }

    fn everyone() -> Vec<(Cell, Bo)> {
        let cells: HashSet<_> = (0..OAR.len()).flat_map(island_cells).collect();
        let mut cells: Vec<_> = cells.into_iter().collect();
        cells.sort();
        let mut all = vec![];
        for c in cells {
            let mut out = vec![];
            populate(c, &mut out);
            all.extend(out.into_iter().map(|b| (c, b)));
        }
        all
    }

    #[test]
    fn island_neighbours_have_one_owner_and_leave_quiet_islands() {
        let all = everyone();
        let mut ids = HashSet::new();
        let mut parties = HashMap::<usize, usize>::new();
        for (cell, b) in &all {
            assert!(ids.insert(b.id), "duplicate {:x}", b.id);
            assert_eq!(Cell::vid(0, b.pos), *cell);
            assert_eq!(islands::worker(b.id), None, "a named worker was duplicated");
            assert!(matches!(b.sort, Sort::Folk | Sort::Stenbagge));
            *parties.entry((b.id >> 8 & 0xffff) as usize).or_default() += 1;
        }
        println!(
            "{} neighbours on {} islands: {parties:?}",
            all.len(),
            parties.len()
        );
        assert!(
            parties.len() >= 8,
            "too few safe clearings: {}",
            parties.len()
        );
        assert!(parties.len() < OAR.len() / 2, "no wilderness left");
        for (&i, &n) in &parties {
            assert_eq!(n, party(i).len(), "split party on island {i}");
        }
    }

    #[test]
    fn island_neighbours_are_part_of_the_live_population() {
        let (cell, b) = everyone().into_iter().next().expect("no neighbours");
        let live = befolkning(cell);
        assert_eq!(live.iter().filter(|x| x.id == b.id).count(), 1);
        let ids: HashSet<_> = live.iter().map(|x| x.id).collect();
        assert_eq!(ids.len(), live.len());
        let again = befolkning(cell);
        assert!(
            live.iter()
                .zip(&again)
                .all(|(a, b)| a.id == b.id && a.pos == b.pos)
        );
    }

    #[test]
    fn island_neighbour_clearings_keep_doors_paths_and_edges_free() {
        for i in 0..OAR.len() {
            let Some(centre) = clearing(i) else { continue };
            let survey = Survey::new(i);
            for v in -REACH..=REACH {
                for u in -REACH..=REACH {
                    let q = centre + vec2(u as f32, v as f32) * STEP;
                    // Grid coordinates can differ in the last bit, so test
                    // the reserved places with a small tolerance.
                    assert!(q.length() + 2.7 < strandradie(i, q), "edge on island {i}");
                    assert!(spring_clear(i, q, 1.3), "spring on island {i}");
                    for &(p, room) in &survey.reserved {
                        assert!(p.distance(q) > room - 0.01, "blocked place on island {i}");
                    }
                    let p = surface(i, q);
                    assert!(
                        o_yta(p.x, p.z).is_some_and(|y| (y - p.y).abs() < 0.05),
                        "another island covers {i}"
                    );
                }
            }
        }
    }

    #[test]
    fn island_neighbours_wander_without_leaving_their_clearing() {
        let mut sim = Sim::ny(1);
        for (_, b) in everyone() {
            let e = ny_bo(&sim, &b);
            sim.lagg_till(e);
        }
        let start: Vec<_> = sim.v.iter().map(|e| e.k.pos).collect();
        let mut moved = vec![0f32; start.len()];
        for tick in 0..1800 {
            sim.steg();
            assert_eq!(sim.v.len(), start.len());
            for (j, e) in sim.v.iter().enumerate() {
                let p = e.k.pos;
                let away = flat(p) - flat(e.hem);
                moved[j] = moved[j].max(flat(start[j]).distance(flat(p)));
                assert!(
                    away.abs().max_element() < 7.6
                        && Cell::vid(0, p) == Cell::vid(0, e.hem)
                        && o_hojd(p + Vec3::Y).is_some_and(|y| (-0.2..3.5).contains(&(p.y - y))),
                    "{:x} {:?} left its clearing at tick {tick}: {p}",
                    e.id,
                    e.sort
                );
            }
        }
        let walkers = moved.iter().filter(|&&d| d > 1.).count();
        println!("{walkers} of {} neighbours walked", moved.len());
        assert!(walkers * 10 >= moved.len() * 9);
    }
}
