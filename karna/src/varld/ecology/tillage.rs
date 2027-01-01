//! Open fields around the towns of the wet west. Every block has a hedge, and its
//! strips change hands from year to year. Trees stay in the hedges.
use super::{Kind, reach as growth};
use crate::{brus::hash, kemi::Mark, varld::expanse::reach};
use glam::{Vec2, vec2};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Crop {
    Rye,
    Beans,
    Roots,
    Fallow,
}
#[derive(Clone, Copy, Debug)]
pub struct Strip {
    pub crop: Crop,
    /// Signed metres to the middle of the nearest row, across the furrow.
    pub row: f32,
    /// Direction across the rows.
    pub across: Vec2,
    pub hedge: bool,
}
const BLOCK: Vec2 = vec2(96., 63.);
const WIDTH: f32 = 15.5;
pub const ROW: f32 = 1.25;

/// A working day's walk from a town gate, past the view it keeps open.
const RING: std::ops::Range<f32> = 430. ..1700.;

/// `road` is the distance to the nearest road, which every caller has at hand.
pub fn strip(p: Vec2, road: f32, m: Mark) -> Option<Strip> {
    if road < 9.
        || !matches!(m, Mark::Gras | Mark::Moss | Mark::Ljung | Mark::Jord)
        || p.abs().max_element() <= crate::varld::LOCAL_HALF
    {
        return None;
    }
    let across = vec2(0.28, 0.96);
    let q = vec2(p.dot(across.perp()), p.dot(across));
    let block = (q / BLOCK).floor();
    // A whole block is either under the plough or left to the wood.
    let middle = (block + 0.5) * BLOCK;
    let centre = across.perp() * middle.x + across * middle.y;
    let town = reach::SIGHTS.iter().skip(3).step_by(4).map(|s| s.1.distance(centre)).fold(f32::INFINITY, f32::min);
    // Near the gate nearly every block is ploughed, and fewer farther out.
    if !RING.contains(&town) || growth::field(centre, 610.) < 0.30 + 0.24 * town / RING.end {
        return None;
    }
    let local = q - block * BLOCK;
    let edge = local.min(BLOCK - local).min_element();
    let n = (local.y / WIDTH).floor();
    let crop = match hash(block.x as i32 * 7 + n as i32, block.y as i32 * 13 - n as i32 * 3) {
        r if r < 0.38 => Crop::Rye,
        r if r < 0.60 => Crop::Beans,
        r if r < 0.82 => Crop::Roots,
        _ => Crop::Fallow,
    };
    Some(Strip {
        crop,
        row: (local.y + ROW * 0.5).rem_euclid(ROW) - ROW * 0.5,
        across,
        hedge: edge < 2.6,
    })
}
/// What grows in a hedge, sparse enough to step through.
pub(super) fn hedge(t: f32, s: f32) -> Option<Kind> {
    use Kind::*;
    (t < 0.72).then_some(match s {
        s if s < 0.20 => Alder,
        s if s < 0.30 => Birch,
        s if s < 0.72 => Bramble,
        _ => Willowherb,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{self, expanse::reach::ground, woodland::Stand};

    /// Walk a coarse grid of the outer chart. Each region needs room of its own.
    #[test]
    fn the_chart_has_farm_country_and_a_jungle_belt() {
        let (mut land, mut jungle, mut tilled, mut warm) = (0, 0, 0, 0);
        let mut found = vec![];
        for x in -60..=60 {
            for z in -60..=60 {
                let p = vec2(x as f32, z as f32) * 6400. + vec2(137., -411.);
                let y = varld::surface_floor(p.x, p.y);
                if y < 0.5 { continue; }
                land += 1;
                let m = ground(p, y, 1.).material;
                if super::super::stand(p, y, m) == Some(Stand::Jungle) {
                    jungle += 1;
                    found.push(p);
                }
            }
        }
        for &(name, at) in reach::SIGHTS.iter().skip(3).step_by(4) {
            let mut here = 0;
            for x in -60..=60 {
                for z in -60..=60 {
                    let p = at + vec2(x as f32, z as f32) * 28.;
                    let road = varld::vag_avst(p);
                    let y = varld::surface_floor(p.x, p.y);
                    if !(0.5..115.).contains(&y) || !RING.contains(&p.distance(at)) { continue; }
                    warm += 1;
                    if strip(p, road, ground(p, y, 1.).material).is_some_and(|s| !s.hedge) {
                        here += 1;
                        if here % 250 == 1 { println!("field near {name} at {p}"); }
                    }
                }
            }
            tilled += here;
        }
        println!("{jungle} of {land} land samples in jungle, {tilled} of {warm} samples around the towns tilled");
        for p in found.iter().step_by(found.len() / 12 + 1) { println!("jungle at {p}"); }
        assert!(jungle * 100 > land && tilled * 20 > warm);
    }

    #[test]
    fn no_tree_stands_in_a_crop() {
        let mut blocks = 0;
        for &(_, at) in reach::SIGHTS.iter().skip(3).step_by(4) {
            for x in -40..40 {
                for z in -40..40 {
                    let lo = ((at + vec2(x as f32, z as f32) * 48.) / 32.).floor() * 32.;
                    if !RING.contains(&(lo + 16.).distance(at)) { continue; }
                    growth::scatter(lo, 32., true, &mut |plant| {
                        let p = vec2(plant.pos.x, plant.pos.z);
                        let m = growth::root(p).unwrap().1;
                        if let Some(s) = strip(p, varld::vag_avst(p), m) {
                            blocks += 1;
                            assert!(s.hedge || plant.obstacle().is_none(), "{plant:?}");
                        }
                    });
                }
            }
        }
        assert!(blocks > 50, "{blocks}");
    }
}
