//! The outer reaches. Beyond the home waters every surface cell is surveyed
//! when it first wakes: mounts to win over where their forage grows, hunting
//! packs far from any town, and one great creature in each climate.
//! The climate that lays the ground also chooses who walks on it.
use super::{Bo, Cell, Sort, Vec2, Vec3, vec2, vec3};
use crate::ipc::CELL;
use karna::brus::hash;
use karna::kemi::Mark;
use karna::varld::{HALF_WORLD, LOCAL_HALF, expanse, mark_typ, surface_floor, towns};
use std::sync::OnceLock;

const TAG: u64 = (1 << 63) | (1 << 55);
const GREAT: u64 = (1 << 63) | (1 << 56);

#[derive(Clone, Copy, Debug)]
pub(crate) struct Great {
    pub name: &'static str,
    pub sort: Sort,
    pub pos: Vec3,
}

/// Dry, open and nearly level ground for a body of this radius.
fn footing(p: Vec2, r: f32) -> Option<(Vec3, Mark)> {
    let y = surface_floor(p.x, p.y);
    if y < 0.9 {
        return None;
    }
    let rise = |d: Vec2| surface_floor(p.x + d.x, p.y + d.y) - y;
    let around = [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y].map(|d| rise(d * r.max(2.)));
    if around.iter().any(|h| h.abs() > 0.32 * r.max(2.)) {
        return None;
    }
    let ny = 1. / (1. + ((around[0] - around[2]) / (2. * r.max(2.))).powi(2)).sqrt();
    let mark = mark_typ(p.x, p.y, y, ny);
    let wet = [Vec2::ZERO, Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y].into_iter().any(|d| {
        let q = p + d * r;
        expanse::reach::contact(q).is_some_and(|w| w.lava || surface_floor(q.x, q.y) < w.level)
    });
    if wet || matches!(mark, Mark::Vatten | Mark::Lava) || towns::reserved(vec3(p.x, y, p.y), r + 3.) {
        return None;
    }
    Some((vec3(p.x, y, p.y), mark))
}

/// No lane or parcel within the radius, sampled block by block.
fn lonely(p: Vec2, radius: f32) -> bool {
    let n = (radius / 24.).ceil() as i32;
    (-n..=n).all(|x| {
        (-n..=n).all(|z| {
            let q = p + vec2(x as f32, z as f32) * 24.;
            towns::parcel(vec3(q.x, 0., q.y)).is_none()
        })
    })
}

/// One of each great creature, in the deepest part of its own climate and a
/// good walk from the nearest door. Found once from fixed bearings.
pub(crate) fn great() -> &'static [Great] {
    static ALL: OnceLock<Vec<Great>> = OnceLock::new();
    ALL.get_or_init(|| {
        [
            ("Old Nine Winters", Sort::Isfadern),
            ("The Glasswright", Sort::Glodfodd),
            ("The Slag Reeve", Sort::Slaggfadern),
            ("Mother Verdigris", Sort::Gnistmodern),
        ]
        .into_iter()
        .enumerate()
        .filter_map(|(i, (name, sort))| {
            // Walk outward from the towns of that climate, so that a road
            // leads most of the way and rumour has somewhere to start.
            towns::atlas()
                .filter(|t| t.layer == towns::Layer::Reach && t.centre.abs().max_element() > LOCAL_HALF)
                .filter(|t| expanse::reach::climate(t.centre).to_array()[i] > 0.7)
                .find_map(|t| {
                    (0..240).find_map(|k| {
                        let k = k as f32;
                        let (s, c) = (k * 2.4).sin_cos();
                        let p = t.centre + vec2(s, c) * (420. + k * 9.);
                        let (pos, _) = footing(p, 13.)?;
                        lonely(p, 130.).then_some(Great { name, sort, pos })
                    })
                })
        })
        .collect()
    })
}
/// The index of a great creature by its natural ID.
pub(crate) fn named(id: u64) -> Option<&'static Great> {
    (id & !7 == GREAT).then(|| great().get((id & 7) as usize)).flatten()
}

/// Every fourth hunting pack follows an old one. It bears a shield, takes more
/// beating and leaves deepglow behind. Who it is can be read from the ID alone.
pub(crate) fn elder(id: u64, sort: Sort) -> Option<(&'static str, u8)> {
    if id & (TAG | GREAT) != TAG || id & 7 != 0 || sort.def().lag != karna::data::Lag::Kvav {
        return None;
    }
    let part = |by: u32| (id >> by & 0x3fff) as i32 - 8192;
    let old = match sort {
        Sort::Buse => ("Elder Grudgeback", 2),
        Sort::Blasare => ("Drowned Bellower", 1),
        Sort::Stralare => ("Rimed Beamer", 0),
        _ => return None,
    };
    (roll(part(17), part(3), 22) < 0.25).then_some(old)
}
fn roll(x: i32, z: i32, k: i32) -> f32 {
    hash(97 * x + 241 * k + 11, 131 * z - 457 * k)
}

fn grazers(land: [f32; 4], mark: Mark, choice: f32) -> &'static [Sort] {
    use Sort::*;
    let [frost, salt, soot, damp] = land;
    if frost > 0.5 {
        return match choice {
            c if c < 0.30 => &[Jattebock, Jattebock],
            c if c < 0.42 => &[Stenrygg],
            _ => &[Vindlopare, Vindlopare, Vindlopare],
        };
    }
    if salt > 0.5 {
        return match choice {
            c if c < 0.22 && mark == Mark::Sand => &[Sandval],
            c if c < 0.45 => &[Jattebock],
            c if c < 0.72 => &[Vindlopare, Vindlopare],
            _ => &[Ragbock, Ragbock, Ragbock],
        };
    }
    if soot > 0.5 {
        return if choice < 0.2 { &[Stenrygg] } else { &[Stenbagge, Stenbagge] };
    }
    if damp > 0.5 {
        return if choice < 0.75 { &[Flotare, Flotare] } else { &[Ragbock, Ragbock] };
    }
    if choice < 0.2 { &[Jattebock] } else { &[Ragbock, Ragbock, Ragbock] }
}
fn hunters(land: [f32; 4]) -> &'static [Sort] {
    use Sort::*;
    let [frost, salt, soot, damp] = land;
    if soot > 0.5 {
        &[Buse, Kvaving]
    } else if damp > 0.5 {
        &[Blasare, Kvaving]
    } else if frost > 0.5 || salt > 0.5 {
        &[Stralare, Kvaving]
    } else {
        &[Kvaving, Kvaving]
    }
}

pub(super) fn populate(c: Cell, out: &mut Vec<Bo>) {
    if c.rum != 0 || c.under {
        return;
    }
    let corner = vec2(c.x as f32, c.z as f32) * CELL;
    let centre = corner + Vec2::splat(CELL * 0.5);
    let far = centre.abs().max_element();
    if far < LOCAL_HALF + 2. * CELL || far > HALF_WORLD - 2. * CELL {
        return;
    }
    let mut lair = false;
    for (i, g) in great().iter().enumerate() {
        lair |= vec2(g.pos.x, g.pos.z).distance(centre) < 110.;
        if Cell::vid(0, g.pos) == c {
            out.push(Bo { id: GREAT | i as u64, sort: g.sort, pos: g.pos, folk: None, nr: 0 });
        }
    }
    let (x, z) = (i32::from(c.x), i32::from(c.z));
    let roll = |k: i32| roll(x, z, k);
    let grazing = roll(1) < 0.15;
    let hunting = !grazing && roll(2) < 0.04;
    if lair || !(grazing || hunting) {
        return;
    }
    let Some((p, mark)) = (0..4).find_map(|k| {
        let q = corner + (vec2(roll(3 + 2 * k), roll(4 + 2 * k)) * 0.6 + 0.2) * CELL;
        footing(q, 4.)
    }) else {
        return;
    };
    if hunting && !lonely(vec2(p.x, p.z), 150.) {
        return;
    }
    let land = expanse::reach::climate(vec2(p.x, p.z)).to_array();
    let party = if hunting { hunters(land) } else { grazers(land, mark, roll(20)) };
    let turn = roll(21) * std::f32::consts::TAU;
    let across = vec2(turn.cos(), turn.sin());
    let key = TAG | ((x + 8192) as u64) << 17 | ((z + 8192) as u64) << 3;
    for (i, &sort) in party.iter().enumerate() {
        let gap = 2. * sort.def().r + 2.4;
        let q = vec2(p.x, p.z) + across * gap * [0., 1., -1.][i];
        let Some((pos, _)) = footing(q, sort.def().r) else { continue };
        if Cell::vid(0, pos) == c {
            out.push(Bo { id: key | i as u64, sort, pos, folk: None, nr: 0 });
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::{befolkning, ny_bo};
    use super::*;
    use crate::sim::Sim;
    use karna::{HZ, data::Lag, strid::{Zon, zon}};
    use std::collections::{HashMap, HashSet};

    fn patch(p: Vec2, half: i16) -> impl Iterator<Item = Cell> {
        let c = Cell::vid(0, vec3(p.x, 0., p.y));
        (-half..=half).flat_map(move |x| (-half..=half).map(move |z| Cell { x: c.x + x, z: c.z + z, ..c }))
    }
    const WILDS: [Vec2; 5] = [
        vec2(-20400., -92600.),
        vec2(125600., 20800.),
        vec2(17000., 111500.),
        vec2(-103500., -18200.),
        vec2(-246000., -60000.),
    ];

    #[test]
    fn every_climate_has_its_great_creature_away_from_doors() {
        let all = great();
        assert_eq!(all.len(), 4, "{all:?}");
        for (i, g) in all.iter().enumerate() {
            eprintln!("{} at {}", g.name, g.pos);
            let p = vec2(g.pos.x, g.pos.z);
            assert!(expanse::reach::climate(p).to_array()[i] > 0.5, "{g:?}");
            assert!(lonely(p, 130.) && g.sort.boss() && zon(0, g.pos) == Zon::Ytan, "{g:?}");
            let homes = befolkning(Cell::vid(0, g.pos));
            let mine: Vec<_> = homes.iter().filter(|b| b.id == GREAT | i as u64).collect();
            assert_eq!(mine.len(), 1);
            let e = ny_bo(&Sim::ny(1), mine[0]);
            assert_eq!((e.stat.namn.as_str(), e.stat.lag), (g.name, Lag::Kvav));
            assert!(e.sparr.is_some());
        }
    }

    #[test]
    fn wild_cells_are_stable_unique_and_leave_towns_in_peace() {
        let mut ids = HashSet::new();
        let mut kinds: HashMap<Sort, usize> = HashMap::new();
        for c in WILDS.into_iter().flat_map(|p| patch(p, 12)) {
            let (a, b) = (befolkning(c), befolkning(c));
            assert_eq!(a.len(), b.len());
            for (a, b) in a.iter().zip(&b) {
                assert_eq!((a.id, a.sort, a.pos), (b.id, b.sort, b.pos));
                assert!(ids.insert(a.id), "{:?} twice", a.sort);
                assert_eq!(Cell::vid(0, a.pos), c);
                assert!(!towns::reserved(a.pos, 1.));
                if a.sort.def().lag == Lag::Kvav {
                    assert!(lonely(vec2(a.pos.x, a.pos.z), 90.), "{:?} beside a door", a.sort);
                }
                *kinds.entry(a.sort).or_default() += 1;
            }
        }
        eprintln!("{} bodies in 3125 cells: {kinds:?}", ids.len());
        assert!(kinds.len() >= 9, "{kinds:?}");
        assert!((200..1600).contains(&ids.len()), "{}", ids.len());
    }

    #[test]
    fn some_packs_follow_an_elder() {
        let (mut packs, mut elders) = (0, HashSet::new());
        for c in WILDS.into_iter().flat_map(|p| patch(p, 30)) {
            for b in befolkning(c).iter().filter(|b| b.id & (TAG | GREAT) == TAG && b.sort.def().lag == Lag::Kvav) {
                packs += usize::from(b.id & 7 == 0);
                let Some((name, shield)) = elder(b.id, b.sort) else { continue };
                let e = ny_bo(&Sim::ny(1), b);
                assert_eq!((e.stat.namn.as_str(), e.sparr), (name, Some(shield)));
                assert!(e.hp > 2.5 * b.sort.def().hp && e.hp == e.maxhp);
                elders.insert((b.id, name));
            }
        }
        let names: HashSet<_> = elders.iter().map(|e| e.1).collect();
        eprintln!("{} of {packs} packs follow an elder: {names:?}", elders.len());
        assert!(elders.len() * 8 > packs && elders.len() * 2 < packs && names.len() == 3, "{names:?}");
    }

    #[test]
    fn outer_animals_keep_their_footing() {
        let mut sim = Sim::ny(1);
        for c in WILDS.into_iter().flat_map(|p| patch(p, 3)) {
            for b in befolkning(c) {
                sim.lagg_till(ny_bo(&sim, &b));
            }
        }
        assert!(sim.v.len() > 12, "{}", sim.v.len());
        let n = sim.v.len();
        // Animals may hop. Each one must come down with its feet on the
        // ground during the last three seconds and never sink below it.
        let mut landed = HashSet::new();
        for tick in 0..12 * HZ {
            sim.steg();
            for e in sim.v.iter().filter(|_| tick >= 9 * HZ) {
                let gap = e.k.pos.y - sim.varld.hojd(e.k.pos.x, e.k.pos.z, false);
                assert!(gap > -0.3, "{:?} sank {gap} at {}", e.sort, e.k.pos);
                if e.k.lage == karna::kropp::Lage::Mark && gap < 0.3 {
                    landed.insert(e.id);
                }
            }
        }
        assert_eq!(sim.v.len(), n);
        for e in &sim.v {
            let p = e.k.pos;
            assert!(landed.contains(&e.id), "{:?} never landed, last at {p}", e.sort);
            assert!(p.distance(e.hem) < 30., "{:?} strayed", e.sort);
        }
    }
}
