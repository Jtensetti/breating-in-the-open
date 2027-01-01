//! Shared survey marks. A building's origin is the centre of its finished ground floor.
//! All local measurements are metres. Positive Z faces the street.
use glam::{Vec2, Vec3, vec2, vec3};
pub mod architecture;
pub mod errands;
pub mod fields;
pub mod infill;
pub mod people;
#[cfg(test)]
mod repetition;
mod places;
pub mod spans;
pub mod trade;
pub use architecture::*;
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Use {
    House,
    Shop,
    Forge,
    Stable,
    Barn,
    Inn,
    Hall,
    Tower,
    Castle,
    Palace,
    Ruin,
    Monument,
    Tent,
    Dungeon,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Layer {
    Reach,
    Drift,
    Under,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Style {
    Timber,
    Slate,
    Salt,
    Ochre,
    Frost,
    Cinder,
    Sail,
    Vault,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Building {
    pub kind: Use,
    pub style: Style,
    pub seed: u32,
    pub pos: Vec3,
    pub yaw: f32,
    pub hx: f32,
    pub hz: f32,
    pub floors: u8,
    /// Depth to the lowest corner below the finished floor, including a footing margin.
    pub foundation: f32,
    /// Height from the ground at the approach to the finished floor.
    pub rise: f32,
}
impl Building {
    pub fn world(&self, p: Vec3) -> Vec3 {
        let (s, c) = self.yaw.sin_cos();
        self.pos + vec3(c * p.x + s * p.z, p.y, c * p.z - s * p.x)
    }
    pub fn local(&self, p: Vec3) -> Vec3 {
        let q = p - self.pos;
        let (s, c) = self.yaw.sin_cos();
        vec3(c * q.x - s * q.z, q.y, c * q.z + s * q.x)
    }
}
#[derive(Clone, Debug)]
pub struct Town {
    pub name: &'static str,
    pub layer: Layer,
    pub centre: Vec2,
    pub buildings: Vec<Building>,
    pub lanes: Vec<(Vec3, Vec3, f32)>,
}
pub fn all() -> &'static [Town] {
    static TOWNS: std::sync::OnceLock<Vec<Town>> = std::sync::OnceLock::new();
    TOWNS.get_or_init(places::build)
}

mod streets;
pub use streets::{
    LayerCell, across, district, obstacle, obstacles, parcel, reserved, restore, wear,
};
impl Layer {
    pub fn at(p: Vec3) -> Self {
        if super::ar_under(p.y) {
            Self::Under
        } else if p.y > 150. {
            Self::Drift
        } else {
            Self::Reach
        }
    }
    pub const fn id(self) -> usize {
        match self {
            Self::Reach => 0,
            Self::Drift => 1,
            Self::Under => 2,
        }
    }
}

/// Frontage contracts shared by the architect, the street index and the client.
/// The high part of a surveyed address reserves a family of construction details.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Ord, PartialOrd)]
pub enum Front {
    Local,
    Terrace,
    Neon,
    Glass,
    Court,
}
impl Building {
    pub fn front(&self) -> Front {
        match self.seed / 100_000_000 {
            30 => Front::Terrace,
            31 => Front::Neon,
            32 => Front::Glass,
            _ if self.kind == Use::Palace => Front::Court,
            _ => Front::Local,
        }
    }
}

/// Indexed after the original atlas so the original landing and island
/// ordinals, local camera stops and saved property keys remain intact.
pub fn outer() -> &'static [Town] {
    static OUTER: std::sync::OnceLock<Vec<Town>> = std::sync::OnceLock::new();
    OUTER.get_or_init(places::outer_book)
}

pub fn atlas() -> impl Iterator<Item = &'static Town> {
    all().iter().chain(outer())
}

/// A family shares (seed, floor). Workbenches and beds have individual slots.
pub fn destination(seed: u32, floor: u8, slot: u8) -> Option<(&'static Building, Station)> {
    let district = seed / 1_000_000 % 100;
    let town = outer().iter().find(|t| {
        t.buildings
            .first()
            .is_some_and(|b| b.seed / 1_000_000 % 100 == district)
    })?;
    let b = town.buildings.get((seed % 1_000_000) as usize)?;
    if b.seed != seed || floor >= b.floors {
        return None;
    }
    let mut found = None;
    stations(b, |s| {
        if s.floor == floor && s.slot == slot {
            found = Some((b, s));
        }
    });
    found
}
