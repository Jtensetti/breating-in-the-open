//! Seed pockets on the lee side of the High Drift. Generate one island
//! at a time in its wind frame, then return roots by their owning cell.
use super::{Kind, Plant};
use crate::{
    brus::{brus, hash},
    kemi::Mark,
    varld::expanse::{
        reach,
        sky::{self, Exposure, Isle, Landing},
    },
};
use glam::{IVec2, Vec2, vec2, vec3};
use std::{
    collections::HashMap,
    sync::{LazyLock, OnceLock},
};

struct Grove {
    island: Isle,
    plants: OnceLock<Vec<Plant>>,
}

const BLOCK: f32 = 512.;
fn block(at: Vec2) -> IVec2 {
    (at / BLOCK).floor().as_ivec2()
}
struct Chart {
    extent: f32,
    blocks: HashMap<IVec2, Vec<Grove>>,
}

static GROVES: LazyLock<Chart> = LazyLock::new(|| {
    let mut chart = Chart {
        extent: 0.,
        blocks: HashMap::new(),
    };
    for &island in sky::all() {
        chart.extent = chart.extent.max(island.radius);
        chart
            .blocks
            .entry(block(island.centre))
            .or_default()
            .push(Grove {
                island,
                plants: OnceLock::new(),
            });
    }
    chart
});

fn groves(lo: Vec2, size: f32, mut visit: impl FnMut(&Grove)) {
    let hi = lo + Vec2::splat(size);
    // A ridge may reach across a streaming boundary before the island
    // centre comes into view. Search by extent and clip by the final root.
    let margin = Vec2::splat(GROVES.extent);
    let first = block(lo - margin);
    let last = block(hi + margin);
    for z in first.y..=last.y {
        for x in first.x..=last.x {
            let Some(group) = GROVES.blocks.get(&IVec2::new(x, z)) else {
                continue;
            };
            for g in group {
                let centre = g.island.centre;
                if centre.distance_squared(centre.clamp(lo, hi)) > g.island.radius.powi(2) {
                    continue;
                }
                visit(g);
            }
        }
    }
}

pub(super) fn islands(lo: Vec2, size: f32, mut visit: impl FnMut(Isle)) {
    groves(lo, size, |g| visit(g.island));
}

pub(super) fn scatter(lo: Vec2, size: f32, emit: &mut impl FnMut(Plant)) {
    let hi = lo + Vec2::splat(size);
    groves(lo, size, |g| {
        for &plant in g.plants.get_or_init(|| grow(g.island)) {
            let p = vec2(plant.pos.x, plant.pos.z);
            if p.cmpge(lo).all() && p.cmplt(hi).all() {
                emit(plant);
            }
        }
    });
}

pub(super) struct Shelter {
    wind: Vec2,
    pub(super) landing: Option<Landing>,
    name: Option<usize>,
    radius: f32,
}
impl Shelter {
    pub(super) fn new(o: Isle) -> Self {
        // The arrival bearing looks 0.2 across the wind to expose the crest.
        let view = sky::bearing(o.centre);
        Self {
            wind: (-view - 0.2 * view.perp()).normalize(),
            landing: o.landing(),
            name: reach::SIGHTS.iter().position(|&(_, p)| p == o.centre),
            radius: o.radius,
        }
    }
    fn wind_frame(&self, q: Vec2) -> Vec2 {
        vec2(q.dot(self.wind), q.dot(self.wind.perp()))
    }
    pub(super) fn trail(&self, q: Vec2) -> f32 {
        const SIDE: [Vec2; 5] = [
            vec2(0.48, 0.),
            vec2(0.34, -0.25),
            vec2(0.11, -0.39),
            vec2(-0.17, -0.27),
            vec2(-0.4, -0.05),
        ];
        let local = self.wind_frame(q) / self.radius;
        let clearance = |points: &[Vec2]| {
            points
                .windows(2)
                .map(|p| {
                    let d = p[1] - p[0];
                    local.distance(
                        p[0] + d * ((local - p[0]).dot(d) / d.length_squared()).clamp(0., 1.),
                    )
                })
                .fold(f32::INFINITY, f32::min)
                * self.radius
        };
        // The low road bends with the cargo. A second path climbs the crest.
        let low = self
            .landing
            .as_ref()
            .map_or_else(|| clearance(&SIDE), |way| way.distance(q));
        low.min(clearance(&[SIDE[0], vec2(0.14, 0.), SIDE[4]]))
    }
    fn overlooks(&self, local: Vec2) -> bool {
        // Keep the summit visible above the shoulder from the incoming rim.
        local.x > -0.30
            && local.x < 0.56
            && local.y > 0.
            && local.y < (0.50 - local.x) * 0.66 + 0.026
    }
}

// Surviving trees, pioneers and working traces. A grove has a dominant
// species with a smaller admixture, rather than a new choice at each trunk.
fn canopy(o: Isle, name: Option<usize>, grove: f32, age: f32, water: bool) -> Kind {
    use Kind::*;
    match o.exposure {
        Exposure::Frost => match name {
            Some(0 | 16) if age < 0.17 => Stump, // Timber taken for runners and racks.
            Some(4) if age < 0.28 => Snag,
            Some(8) if age < 0.68 => Fir,
            Some(12) if age < 0.28 => Birch,
            _ if age < 0.09 => Snag,
            _ if grove > 0.55 => Fir,
            _ => Pine,
        },
        Exposure::Dry => match name {
            Some(9 | 13) if age < 0.21 => Stump,
            _ if water && age < 0.81 => Palm,
            _ if age < 0.33 => Snag,
            _ => Pine,
        },
        Exposure::Soot => match name {
            Some(2) if age < 0.38 => Stump,
            Some(10 | 14) if age < 0.63 => Snag,
            Some(18) if age < 0.62 => Birch,
            _ if age < 0.23 => Snag,
            _ if grove < 0.59 => Birch,
            _ => Pine,
        },
        Exposure::Damp => match name {
            Some(11) if age < 0.73 => Fir, // Sky Larch, above the timber road.
            Some(19) if age < 0.68 => Oak, // Apple Pip's old shelter belts.
            Some(3) if age < 0.14 => Stump,
            _ if water || (name == Some(15) && age < 0.79) => Alder,
            _ if age < 0.13 => Log,
            _ if grove < 0.48 => Oak,
            _ => Birch,
        },
    }
}

fn cover(climate: Exposure, ground: Mark, dense: bool, p: f32) -> Kind {
    use Kind::*;
    if matches!(ground, Mark::Lera | Mark::Torv) {
        return if p < 0.62 { Reed } else { Rush };
    }
    match climate {
        Exposure::Frost if dense && p < 0.45 => Needle,
        Exposure::Frost => Heath,
        Exposure::Dry if p < 0.32 => Heath,
        Exposure::Dry => Thistle,
        Exposure::Soot if dense || p < 0.26 => Moss,
        Exposure::Soot => Thistle,
        Exposure::Damp if dense && p < 0.32 => Litter,
        Exposure::Damp if dense => Fern,
        Exposure::Damp if p < 0.60 => Heath,
        Exposure::Damp => Moss,
    }
}

fn grow(o: Isle) -> Vec<Plant> {
    let s = Shelter::new(o);
    let run = o.run();
    let mut plants = Vec::new();
    let seed = (o.centre.x.to_bits() ^ o.centre.y.to_bits().rotate_left(11)) as i32;
    let phase = vec2(hash(seed, 7), hash(seed, 23)) * 127.;
    let spacing = (o.radius * 0.075).clamp(2.2, 4.6);
    let radius = (o.radius / spacing).ceil() as i32;
    let heading = (-s.wind.x).atan2(-s.wind.y);
    for j in -radius..=radius {
        for i in -radius..=radius {
            let rand = |n: i32| hash(seed ^ (i * 397 + j * 19331), n);
            let local = vec2(
                i as f32 + 0.68 * (rand(1) - 0.5),
                j as f32 + 0.68 * (rand(2) - 0.5),
            ) * spacing;
            if local.length_squared() >= o.radius.powi(2) {
                continue;
            }
            let world = o.centre + s.wind * local.x + s.wind.perp() * local.y;
            // Keep the actual quantised XZ coordinate of the streamed root.
            let q = world - o.centre;
            let Some((height, n)) = o.deck(q) else {
                continue;
            };
            if n.y < 0.82 || run.is_some_and(|r| r.ice(q)) {
                continue;
            }
            let crust = o.crust(vec3(q.x, height - o.base, q.y), n, s.landing.as_ref());
            let bed = crust.ground;
            if crust.wear > 0.02
                || matches!(bed, Mark::Vatten | Mark::Sten | Mark::Mineral | Mark::Lava)
            {
                continue;
            }
            let trail = s.trail(q);
            if trail < 1.6 {
                continue;
            }
            let w = s.wind_frame(q);
            let near = run.is_some_and(|r| {
                let a = r.spine(0.);
                let d = r.spine(1.) - a;
                let t = ((q - a).dot(d) / d.length_squared()).clamp(0., 1.);
                q.distance(r.spine(t)) < 0.16 * o.radius
            });
            // Wind disperses seed in long tongues. Open glades form across
            // the wind and between pockets held by the previous year's litter.
            let normalized = w / o.radius;
            let grove = brus(phase.x + w.x * 0.036, phase.y + w.y * 0.083);
            let dense = grove > 0.44 + 0.32 * normalized.x;
            let roots = near && matches!(bed, Mark::Grus | Mark::Lera | Mark::Torv);
            let chance = match o.exposure {
                Exposure::Damp => 0.49,
                Exposure::Frost => 0.35,
                Exposure::Dry if near => 0.31,
                Exposure::Dry => 0.085,
                Exposure::Soot => 0.21,
            };
            let wood = trail > 4.0
                && dense
                && !roots
                && n.y > 0.9
                && normalized.x < 0.23
                && o.radius >= 32.
                && !s.overlooks(normalized)
                && rand(3) < chance;
            let kind = if wood {
                canopy(o, s.name, grove, rand(4), near)
            } else {
                if !roots && rand(5) > if dense { 0.64 } else { 0.25 } {
                    continue;
                }
                cover(o.exposure, bed, dense, rand(6))
            };
            let scale = if wood {
                (0.59 + rand(7) * 0.42) * (o.radius / 75.).clamp(0.62, 1.)
            } else {
                0.56 + rand(7) * 0.64
            };
            let mut yaw = heading + (rand(8) - 0.5) * if wood { 0.68 } else { 4.2 };
            if matches!(kind, Kind::Log) {
                yaw += std::f32::consts::FRAC_PI_2;
            }
            plants.push(Plant {
                kind,
                pos: vec3(world.x, height, world.y),
                scale,
                yaw,
            });
        }
    }
    // A fallen trunk needs more space than the root. Where a fall would
    // span a wet hollow, a cargo track or another tree, leave a cut stump.
    for i in 0..plants.len() {
        let log = plants[i];
        if log.kind != Kind::Log {
            continue;
        }
        let centre = vec2(log.pos.x, log.pos.z);
        let axis = vec2(log.yaw.cos(), -log.yaw.sin());
        let radius = 2.45 * log.scale;
        let uneven = [-1., -0.5, 0.5, 1.].into_iter().any(|t| {
            let p = centre + axis * (t * radius);
            let q = p - o.centre;
            let Some((h, _)) = o.deck(q) else { return true };
            (h - log.pos.y).abs() > 0.25 * log.scale
                || s.trail(q) < 2.2
                || sky::water(vec3(p.x, h, p.y)).is_some()
        });
        let crowded = plants.iter().enumerate().any(|(j, other)| {
            if i == j || other.obstacle().is_none() {
                return false;
            }
            let delta = vec2(other.pos.x, other.pos.z) - centre;
            let nearest = axis * delta.dot(axis).clamp(-radius, radius);
            let room = if other.kind == Kind::Log { 2.55 } else { 0.5 };
            delta.distance_squared(nearest) < (0.45 * log.scale + room * other.scale).powi(2)
        });
        if uneven || crowded {
            plants[i].kind = Kind::Stump;
        }
    }
    plants
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::{BTreeMap, HashSet};
    #[test]
    fn each_train_respects_its_landings_ice_and_water() {
        let mut species = BTreeMap::<Kind, usize>::new();
        let mut stands = [0usize; 4];
        let mut bare = Vec::new();
        for &o in sky::all() {
            let frame = Shelter::new(o);
            let growth = grow(o);
            let mut wood = 0;
            let mut signature = BTreeMap::<Kind, usize>::new();
            for plant in &growth {
                let p = plant.pos;
                let q = vec2(p.x, p.z) - o.centre;
                let (h, n) = o.deck(q).unwrap();
                assert_eq!(h, p.y);
                assert!(n.y >= 0.82 && !sky::glacier(p) && sky::water(p).is_none());
                assert!(!matches!(
                    sky::footing(p),
                    None | Some(Mark::Sten | Mark::Vatten | Mark::Mineral)
                ));
                assert!(frame.trail(q) >= 1.6);
                if plant.obstacle().is_some() {
                    wood += 1;
                    assert!(
                        frame.trail(q) > 4. && !frame.overlooks(frame.wind_frame(q) / o.radius)
                    );
                }
                *species.entry(plant.kind).or_default() += 1;
                *signature.entry(plant.kind).or_default() += 1;
            }
            if growth.is_empty() {
                bare.push((o.exposure, o.centre));
            }
            if wood > 0 {
                stands[o.exposure as usize] += 1;
            }
            if let Some(i) = frame.name {
                println!("{} {wood} trees and deadwood {signature:?}", sky::SIGHTS[i]);
                assert!(wood > 0);
                assert!(
                    summit_visible(o, &growth),
                    "Lost the upper silhouette on {}",
                    sky::SIGHTS[i]
                );
            }
        }
        println!(
            "{} outer islands, {} plants, {stands:?} woody islands, {species:?}",
            sky::all().len(),
            species.values().sum::<usize>()
        );
        assert!(bare.is_empty(), "{} bare islands {bare:?}", bare.len());
        assert!(stands.iter().all(|n| *n > 0));
    }
    // A crown can hide a crest without blocking the climb. Test the
    // actual arrival-to-summit sight lines, including a canopy allowance.
    fn summit_visible(island: Isle, growth: &[Plant]) -> bool {
        let start = sky::approach(island.centre) - island.centre;
        let eye = island.deck(start).unwrap().0 + 1.6;
        let frame = Shelter::new(island);
        (0..sky::SIDES)
            .flat_map(|j| (1..sky::STEPS).map(move |k| island.top(j, k)))
            .any(|v| {
                if v.y <= 0.14 * island.radius {
                    return false;
                }
                let peak = vec2(v.x, v.z);
                let w = frame.wind_frame(peak) / island.radius;
                if w.x >= 0.1 || w.y <= 0.1 {
                    return false;
                }
                let ray = peak - start;
                let rise = island.base + v.y - eye;
                let clear = (1..160).all(|n| {
                    let t = n as f32 / 160.;
                    island
                        .deck(start + ray * t)
                        .is_none_or(|(h, _)| eye + rise * t > h)
                });
                clear
                    && growth.iter().all(|tree| {
                        if tree.obstacle().is_none() {
                            return true;
                        }
                        let offset = (vec2(tree.pos.x, tree.pos.z) - island.centre) - start;
                        let t = (offset.dot(ray) / ray.length_squared()).clamp(0., 1.);
                        offset.distance(ray * t) > 2.5 * tree.scale
                            || tree.pos.y + 7. * tree.scale < eye + rise * t
                    })
            })
    }

    #[test]
    fn clipped_cells_reassemble_each_island_including_overhangs() {
        let mut across = 0;
        for &o in sky::all().iter().step_by(13) {
            let a = ((o.centre - Vec2::splat(o.radius)) / 32.)
                .floor()
                .as_ivec2();
            let b = ((o.centre + Vec2::splat(o.radius)) / 32.)
                .floor()
                .as_ivec2();
            let mut seen = HashSet::new();
            for z in a.y..=b.y {
                for x in a.x..=b.x {
                    let lo = vec2(x as f32, z as f32) * 32.;
                    scatter(lo, 32., &mut |plant| {
                        let w = vec2(plant.pos.x, plant.pos.z);
                        assert_eq!((w / 32.).floor().as_ivec2(), IVec2::new(x, z));
                        if w.distance(o.centre) > o.radius {
                            return;
                        }
                        if block(w) != block(o.centre) {
                            across += 1;
                        }
                        assert!(seen.insert((w.x.to_bits(), w.y.to_bits())));
                    });
                }
            }
            assert_eq!(seen.len(), grow(o).len());
        }
        assert!(across > 0);
    }
}
