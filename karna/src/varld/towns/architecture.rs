//! The surveyor's plan is both the collision shape and the carpenter's cutting list.
//! All centres use the local frame of the finished floor. Street is positive Z.
//! Unfilled apertures guide the joiner. Glazed bays are also solid panels.
use super::{Building, Front, Style, Use};
use glam::{Vec2, Vec3, vec2, vec3};
use std::f32::consts::{FRAC_PI_2, PI};

mod households;
#[cfg(test)]
pub(crate) use households::check_stations;
pub use households::{RoomUse, Station, StationKind, fittings, room_use, stations, works};
mod profile;
pub use profile::{ONION, apron_depth, glass_crown, italian, stepped_gable};
mod roofs;
mod rooms;
mod shell;
pub use roofs::roofs;

pub const STOREY: f32 = 3.4;
const WALL: f32 = 0.26;
const SLAB: f32 = 0.18;
pub const RUN: f32 = 6.;
const TREADS: usize = 22;
const EAVE: f32 = 0.36;
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tag {
    Base,
    Floor,
    Wall,
    Beam,
    Post,
    Step,
    Rail,
    Door,
    Window,
    Roof,
    Table,
    Bed,
    Shelf,
    Counter,
    Forge,
    Anvil,
    Stall,
    Trough,
    Crate,
    Bench,
    Seat,
    Hearth,
    Rubble,
    Plinth,
    Cloth,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Part {
    pub centre: Vec3,
    pub half: Vec3,
    /// Relative to the building yaw. +Z points out of doors and windows.
    pub yaw: f32,
    pub solid: bool,
    pub tag: Tag,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum RoofKind {
    Gable,
    Hip,
    Spire,
    Shed,
    Flat,
    Pavilion,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Roof {
    /// Centre of the underside at the eaves. Half extents include the overhang.
    pub centre: Vec3,
    pub half: Vec2,
    pub rise: f32,
    pub kind: RoofKind,
}

pub fn parts(b: &Building, mut emit: impl FnMut(Part)) {
    let mut plan = Plan { b, emit: &mut emit };
    plan.build();
}

struct Plan<'a> {
    b: &'a Building,
    emit: &'a mut dyn FnMut(Part),
}

impl Plan<'_> {
    fn slab(&mut self, tag: Tag, centre: Vec3, half: Vec3, yaw: f32) {
        (self.emit)(Part {
            tag,
            centre,
            half,
            yaw,
            solid: !matches!(tag, Tag::Door | Tag::Window)
                || (tag == Tag::Window && self.b.front() == Front::Glass),
        });
    }
    /// Half spans in plan, full height from the specified foot.
    fn block(&mut self, tag: Tag, foot: Vec3, x: f32, z: f32, height: f32) {
        self.slab(
            tag,
            foot + Vec3::Y * (height * 0.5),
            vec3(x, height * 0.5, z),
            0.,
        );
    }
}

/// A flight ends clear of the stairwell. Repeat the two points one storey
/// higher, returning along the gallery between flights.
pub fn stair(b: &Building) -> (Vec3, Vec3) {
    let x = side(b) * (b.hx - WALL - width(b) * 0.5);
    let z = direction(b) * (RUN * 0.5 + 0.83);
    (vec3(x, 0., z), vec3(x, STOREY, -z))
}
fn side(b: &Building) -> f32 {
    if b.seed & 4 == 0 { 1. } else { -1. }
}
fn direction(b: &Building) -> f32 {
    if b.seed & 16 == 0 { 1. } else { -1. }
}
fn width(b: &Building) -> f32 {
    (b.hx * 0.36).clamp(1.86, 2.8)
}
#[cfg(test)]
mod tests;

/// Rear gates are surveyed decisions. Keep them independent of tile order,
/// the presence of a tree and platform-specific terrain rounding.
pub fn through_stable(b: &Building) -> bool {
    b.kind == Use::Stable
        && matches!(
            b.seed,
            3_280_642 | 5_600_663 // Candlewick Reach
        | 43_200_662 | 45_640_460 // Pelican's Table
        | 84_800_341 // Ovenbird Harbour
        | 360_840_100 // Copper Basin
        | 440_000_223 // Larkwood
        | 520_000_003 // The Salt Ledge
        | 1_600_000_641 // The Snuffed Wick
        )
}
