//! Breathing in the open: reglerna.
//! No code here knows about the network, files or graphics (except `nat` and `session`).
pub mod adress;
pub mod back;
pub mod brus;
pub mod data;
pub mod gard;
pub mod hjarna;
pub mod horisont;
pub mod kust;
pub mod instans;
pub mod island_life;
pub mod kemi;
pub mod kropp;
pub mod mote;
pub mod nat;
pub mod proto;
pub mod samhalle;
pub mod session;
pub mod strid;
pub mod uppdrag;
pub mod varld;
pub mod verktyg;

pub use glam::{Vec2, Vec3, vec2, vec3};

/// The rate of the simulation. Client and server count in exactly the same step.
pub const HZ: u32 = 30;
pub const DT: f32 = 1.0 / HZ as f32;
