//! Stable growth across the outer chart. The host and client share roots.
//! Only active harvests need a persistent record.
use super::{BIT, HALF_WORLD, Hinder, LOCAL_HALF};
use glam::{Vec2, Vec3, vec2};
mod coppice;
mod drift;
mod mosaic;
pub use coppice::location;
mod reach;
pub(crate) use reach::stand;
mod roots;
pub mod tillage;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Kind {
    Oak,
    Birch,
    Fir,
    Pine,
    Alder,
    Palm,
    Snag,
    Stump,
    Log,
    Rush,
    Fern,
    Heath,
    Litter,
    Cap,
    Glow,
    Reed,
    Thistle,
    Moss,
    Needle,
    Willowherb,
    Bluebell,
    Bracken,
    Bramble,
    Sedge,
    Lily,
    Lotus,
    Agave,
    Heather,
    CottonGrass,
    Iceflower,
    SulphurBloom,
    ShelfFungus,
    GlowFern,
    CrystalFan,
    Fig,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Plant {
    pub kind: Kind,
    pub pos: Vec3,
    pub scale: f32,
    /// Godot Y rotation, so local X points along (cos(yaw), -sin(yaw)).
    pub yaw: f32,
}
impl Plant {
    pub fn obstacle(self) -> Option<Hinder> {
        use Kind::*;
        let s = self.scale;
        let p = self.pos;
        let cyl = |r, h| Some(Hinder::cyl(p.x, p.z, r * s, p.y - 0.42, p.y + h * s));
        match self.kind {
            Oak => cyl(0.45, 5.),
            Fig => cyl(0.72, 9.),
            Birch | Alder => cyl(0.34, 4.7),
            Fir | Pine => cyl(0.39, 6.1),
            Palm | Snag => cyl(0.35, 4.5),
            Cap => cyl(0.5, 3.8),
            Stump => cyl(0.48, 0.6),
            Log => Some(Hinder::lada(
                p.x,
                p.z,
                2.45 * s,
                0.45 * s,
                -self.yaw,
                p.y - 0.16,
                p.y + 0.9 * s,
            )),
            _ => None,
        }
    }
}

/// A half-open cell owns the base even where the crown crosses a seam.
pub fn scatter(below: bool, cx: i32, cz: i32, emit: impl FnMut(Plant)) {
    scatter_view(below, cx, cz, true, emit);
}

/// Distant workers can skip the low ground cover that their meshes omit.
/// Canopy decisions use independent rolls and always match the actor cache.
pub fn scatter_view(
    below: bool,
    cx: i32,
    cz: i32,
    ground_cover: bool,
    mut emit: impl FnMut(Plant),
) {
    let lo = vec2(cx as f32, cz as f32) * BIT;
    let centre = (lo + Vec2::splat(BIT * 0.5)).abs().max_element();
    if centre <= LOCAL_HALF || centre >= HALF_WORLD {
        return;
    }
    let mut emit = |plant:Plant|{
        let margin=match plant.kind {
            Kind::Log=>plant.scale*2.6,
            Kind::Stump=>0.7,
            _ if plant.obstacle().is_some()=>plant.scale*2.8,
            _=>0.35,
        };
        if !super::towns::reserved(plant.pos,margin){ emit(plant); }
    };
    if below {
        roots::scatter(lo, BIT, &mut emit);
    } else {
        reach::scatter(lo, BIT, ground_cover, &mut emit);
        drift::scatter(lo, BIT, &mut emit);
    }
}

/// Fine cover belongs to near terrain only. Never allocate its geometry or
/// its samples in the server's movement and gathering cache.
pub fn accents(below: bool, cx: i32, cz: i32, mut emit: impl FnMut(Plant)) {
    let lo = vec2(cx as f32, cz as f32) * BIT;
    let centre = (lo + Vec2::splat(BIT * 0.5)).abs().max_element();
    if centre > LOCAL_HALF && centre < HALF_WORLD {
        mosaic::scatter(below, lo, BIT, &mut |plant:Plant| {
            if !super::towns::reserved(plant.pos,0.25) { emit(plant); }
        });
    }
}

impl super::Varld {
    /// Cache only cells reached by actors. Mesh workers never touch the cache.
    pub fn plants_near(&self, p: Vec3, r: f32, mut add: impl FnMut(&Plant)) {
        let q = vec2(p.x, p.z);
        if q.abs().max_element() + r < LOCAL_HALF {
            return;
        }
        let below = super::ar_under(p.y);
        let cells = |x: f32| ((x - r) / BIT).floor() as i32..=((x + r) / BIT).floor() as i32;
        for z in cells(p.z) {
            for x in cells(p.x) {
                let bit = self.bit(below, x, z);
                let plants = bit.growth.get_or_init(|| {
                    let mut out = Vec::new();
                    scatter(below, x, z, |plant| out.push(plant));
                    out
                });
                for plant in plants {
                    if (plant.pos.y > 150.) == (p.y > 150.)
                        && q.distance_squared(vec2(plant.pos.x, plant.pos.z)) <= r * r
                    {
                        add(plant);
                    }
                }
            }
        }
    }
}

#[cfg(test)]
mod tests;
