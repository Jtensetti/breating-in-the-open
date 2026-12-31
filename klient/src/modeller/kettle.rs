//! Old Kettle's six open homes and the ten workplaces around them.
//! The floor plan, the pallets and the solid parts come from karna.
use super::luftgard;
use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use karna::varld::kettle::{BED, KITCHEN, PALLET, STATIONS, STEP, Station, home, station};
use karna::varld::sky_houses::{FLOOR, Plan};
use karna::varld::{Obj, Objekt};
use karna::{Vec3, vec3};
use std::f32::consts::{FRAC_PI_2, TAU};

pub(crate) const HOME: u8 = 46; // The kitchen follows. Two levels of detail each.
const WORK: u8 = 50;
pub(crate) const LAST: u8 = WORK + 2 * STATIONS.len() as u8 - 1;
const OAK: u32 = 0x5f3a2a;
const PINE: u32 = 0xb98552;
const PALE: u32 = 0xd9b27a;
const IRON: u32 = 0x3b3f49;
const BRASS: u32 = 0xe0a647;
const STONE: u32 = 0x8b7a77;
const LINEN: u32 = 0xeee0bf;

pub(crate) fn style(o: &Obj) -> Option<u8> {
    if let Some(s) = station(o) {
        return Some(WORK + 2 * STATIONS.iter().position(|&x| x == s).unwrap() as u8);
    }
    home(o).map(|n| if n == KITCHEN { HOME + 2 } else { HOME })
}

pub(super) fn build(b: &mut B, d: u8) {
    let near = d & 1 != 0;
    if d < WORK {
        house(b, near, d & !1 == HOME + 2);
    } else {
        work(b, STATIONS[usize::from((d - WORK) / 2)], near);
    }
}

fn house(b: &mut B, near: bool, kitchen: bool) {
    luftgard::bygg(b, Objekt::Hydda, near, true);
    let plan = Plan::new(Objekt::Hydda);
    b.f(STONE).lada(vec3(0., STEP / 2. - 0.1, 2.6), plan.opening, STEP / 2. + 0.1, 0.31);
    let (c, h) = BED;
    for side in [-1., 1.] {
        let at = |x: f32, y: f32, z: f32| vec3(side * c.x + x, FLOOR + y, c.y + z);
        // The boards end at the height the feet meet. The bedding is thin.
        b.f(OAK).lada(at(0., PALLET / 2. - 0.01, 0.), h.x, PALLET / 2. - 0.012, h.y);
        b.f(LINEN).lada(at(0., PALLET - 0.012, 0.), h.x - 0.03, 0.013, h.y - 0.03);
        b.f(LINEN).lada(at(0., PALLET + 0.035, -h.y + 0.17), h.x - 0.11, 0.04, 0.12);
        b.f(if side < 0. { 0x9a3f2d } else { 0x3e6d68 })
            .lada(at(0., PALLET + 0.006, 0.42), h.x - 0.01, 0.014, 0.5);
        b.f(OAK).lada(at(0., 0.2, -h.y + 0.02), h.x, 0.2, 0.035);
        if near {
            b.f(BRASS).lada(at(0., PALLET + 0.022, 0.0), h.x - 0.02, 0.006, 0.04);
        }
    }
    if kitchen {
        // An iron stove on the counter. Its fire box is the source of the heat.
        let top = FLOOR + 0.82;
        let z = -1.55;
        b.f(IRON).mask(BRONS).lada(vec3(0., top + 0.13, z), 0.5, 0.13, 0.27);
        b.f(0xff7a2c).mask(GLOD).lada(vec3(0., top + 0.12, z + 0.275), 0.2, 0.055, 0.01);
        b.f(IRON).kon(vec3(-0.17, top + 0.26, z), 0.15, 0.19, 0.17, 10);
        b.f(0xb8653a).kon(vec3(-0.17, top + 0.40, z), 0.17, 0.17, 0.012, 10);
        b.f(BRASS).mask(BRONS).kon(vec3(0.27, top + 0.26, z), 0.1, 0.12, 0.11, 8);
        b.f(IRON).kon(vec3(0.36, top + 0.26, z - 0.17), 0.065, 0.065, 1.45, 7);
        if near {
            for x in [-0.12, 0., 0.12] {
                b.f(IRON).lada(vec3(x, top + 0.12, z + 0.29), 0.012, 0.07, 0.008);
            }
        }
    }
}

fn work(b: &mut B, s: Station, near: bool) {
    let h = s.size();
    let legs = |b: &mut B, c: u32, w: f32, d: f32, top: f32| {
        for x in [-1., 1.] {
            for z in [-1., 1.] {
                b.f(c).lada(vec3(x * w, top / 2. - 0.1, z * d), 0.055, top / 2. + 0.1, 0.055);
            }
        }
    };
    match s {
        Station::Anvil => {
            b.f(OAK).kon(-Vec3::Y * 0.1, 0.25, 0.22, 0.62, 9);
            b.f(IRON).mask(BRONS).tapp(vec3(0., 0.52, 0.), (0.2, 0.1), (0.3, 0.12), 0.16);
            b.f(IRON).mask(BRONS).lada(vec3(0., 0.75, 0.), 0.32, 0.07, 0.12);
            b.f(IRON).mask(BRONS).ror(vec3(0.3, 0.75, 0.), vec3(0.45, 0.78, 0.), 0.065, 0.015, 7);
            b.f(0xff8a3a).mask(GLOD).lada(vec3(-0.08, 0.84, 0.), 0.13, 0.018, 0.025);
        }
        Station::Block => {
            b.f(OAK).kon(-Vec3::Y * 0.1, 0.36, 0.33, 0.68, 11);
            b.f(PALE).kon(Vec3::Y * 0.58, 0.32, 0.32, 0.02, 11);
            for i in 0..if near { 7 } else { 4 } {
                let a = i as f32 * 1.7;
                let p = vec3(a.cos() * 0.85, 0.09, -0.35 - a.sin().abs() * 0.5);
                b.f(if i % 2 == 0 { PINE } else { OAK }).ror(p, p + vec3(0.32, 0.02, 0.16), 0.08, 0.08, 6);
            }
        }
        Station::Loom => {
            for x in [-1., 1.] {
                b.f(OAK).lada(vec3(x * h.x, h.y / 2. - 0.1, 0.), 0.06, h.y / 2. + 0.1, 0.07);
            }
            for y in [0.55, h.y - 0.08] {
                b.f(PINE).ror(vec3(-h.x, y, 0.), vec3(h.x, y, 0.), 0.06, 0.06, 7);
            }
            for (i, c) in [0xb5452f, 0xe3b04b, 0x3f7b74, 0xf0d9a8, 0xb5452f].into_iter().enumerate() {
                b.f(c).lada(vec3(0., 0.68 + i as f32 * 0.15, 0.), 0.7, 0.073, 0.02);
            }
            let n = if near { 14 } else { 5 };
            for i in 0..n {
                let x = -0.66 + 1.32 * i as f32 / (n - 1) as f32;
                b.f(LINEN).ror(vec3(x, 1.35, 0.), vec3(x, h.y - 0.1, 0.), 0.008, 0.008, 3);
            }
        }
        Station::Trough => {
            legs(b, OAK, 0.68, 0.26, 0.4);
            b.f(PINE).lada(vec3(0., 0.4, 0.), h.x, 0.06, h.z);
            for (x, z, w, d) in [(0., 0.33, h.x, 0.04), (0., -0.33, h.x, 0.04), (0.77, 0., 0.04, h.z), (-0.77, 0., 0.04, h.z)] {
                b.f(PINE).lada(vec3(x, 0.52, z), w, 0.12, d);
            }
            b.f(0x5fb6c4).lada(vec3(0., 0.55, 0.), h.x - 0.08, 0.02, h.z - 0.07);
            b.f(LINEN).duk(vec3(0.2, 0.63, 0.37), vec3(0.62, 0.63, 0.37), vec3(0.6, 0.2, 0.4), vec3(0.24, 0.24, 0.4));
        }
        Station::Manger => {
            legs(b, OAK, 0.82, 0.27, 0.5);
            b.f(OAK).lada(vec3(0., 0.5, 0.), h.x, 0.05, h.z);
            for z in [-1., 1.] {
                b.f(PINE).lada(vec3(0., 0.64, z * 0.32), h.x, 0.13, 0.035);
            }
            for i in -3..=3 {
                b.f(if i % 2 == 0 { 0xe2b953 } else { 0xc99a3f })
                    .klot(vec3(i as f32 * 0.25, 0.68, 0.), vec3(0.18, 0.12, 0.25), 0, 0.2);
            }
        }
        Station::Bench => {
            legs(b, OAK, 0.8, 0.27, 0.74);
            b.f(PINE).lada(vec3(0., 0.79, 0.), h.x, 0.05, h.z);
            b.f(PALE).lada(vec3(0.1, 0.87, 0.12), 0.72, 0.03, 0.1);
            b.f(IRON).mask(BRONS).lada(vec3(-0.5, 0.88, -0.15), 0.2, 0.01, 0.06);
            b.f(OAK).lada(vec3(-0.74, 0.89, -0.15), 0.06, 0.03, 0.05);
        }
        Station::Stone => {
            b.f(STONE).lada(vec3(0., 0.22, 0.), h.x, 0.32, h.z);
            b.f(0xb3a29a).tapp(vec3(0., 0.5, 0.), (0.42, 0.33), (0.3, 0.25), 0.22);
            for i in 0..if near { 6 } else { 3 } {
                let a = i as f32 * 1.05;
                b.f(0x6d5c5b).ror(
                    vec3(a.cos() * 0.1, 0.73, a.sin() * 0.1),
                    vec3(a.cos() * 0.2, 0.73, a.sin() * 0.2),
                    0.015,
                    0.01,
                    4,
                );
            }
        }
        Station::Larder => {
            b.f(OAK).lada(vec3(0., h.y / 2., -0.02), h.x, h.y / 2., h.z - 0.05);
            for (i, x) in [-0.62, 0., 0.62].into_iter().enumerate() {
                b.f(PINE).lada(vec3(x, 0.8, -h.z), 0.28, 0.66, 0.035);
                b.f(BRASS).mask(BRONS).klot(vec3(x + 0.18, 0.85, -h.z - 0.05), Vec3::splat(0.035), 0, 0.);
                b.f([0xb5452f, 0x3f7b74, 0xe3b04b][i]).lada(vec3(x, 1.3, -h.z - 0.02), 0.2, 0.035, 0.03);
            }
            b.f(0x8d3b2b).tapp(vec3(0., h.y, 0.), (h.x + 0.12, h.z + 0.14), (h.x - 0.2, 0.06), 0.3);
        }
        Station::Settle => {
            legs(b, OAK, 0.92, 0.2, 0.42);
            b.f(PINE).lada(vec3(0., 0.45, 0.02), h.x, 0.04, 0.26);
            b.f(PINE).lada(vec3(0., 0.74, -0.24), h.x, 0.2, 0.035);
            b.f(0x9a3f2d).lada(vec3(-0.45, 0.51, 0.02), 0.32, 0.03, 0.2);
        }
        Station::Bell => {
            b.f(OAK).lada(vec3(0., h.y / 2. - 0.1, 0.), 0.12, h.y / 2. + 0.1, 0.12);
            b.f(OAK).lada(vec3(0., h.y - 0.1, 0.24), 0.07, 0.07, 0.36);
            b.f(BRASS).mask(BRONS).kon(vec3(0., 2.2, 0.48), 0.21, 0.1, 0.34, 11);
            b.f(IRON).klot(vec3(0., 2.18, 0.48), Vec3::splat(0.055), 0, 0.);
            b.f(0x8d3b2b).med(M4::ry(FRAC_PI_2 / 2.), |b| {
                b.kon(vec3(0., h.y, 0.), 0.4, 0.05, 0.3, 4);
            });
            if near {
                for i in 0..6 {
                    let a = i as f32 * TAU / 6.;
                    b.f(0x9c6a2b).lada(vec3(a.cos() * 0.17, 2.3, 0.48 + a.sin() * 0.17), 0.015, 0.03, 0.015);
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::Nat;

    fn build_one(d: u8) -> Nat {
        let mut b = B::ny();
        b.kropp();
        build(&mut b, d);
        b.nat
    }

    #[test]
    fn every_place_has_two_meshes_and_the_solid_part_covers_the_work() {
        for d in HOME..=LAST {
            let mesh = build_one(d);
            assert!(!mesh.p.is_empty() && mesh.p.iter().all(|p| p.is_finite()));
            if d >= WORK {
                let s = STATIONS[usize::from((d - WORK) / 2)];
                let tall = mesh.p.iter().map(|p| p.y).fold(0., f32::max);
                assert!((tall - s.size().y).abs() < 0.36, "{s:?} is drawn {tall} m tall");
            }
        }
    }

    #[test]
    fn the_door_stands_open_and_the_bedding_lies_below_the_sleeper() {
        for d in HOME..HOME + 4 {
            let mesh = build_one(d);
            let top = FLOOR + PALLET;
            for tri in mesh.p.chunks_exact(3) {
                let c = (tri[0] + tri[1] + tri[2]) / 3.;
                // Where the feet and the back rest.
                for side in [-1., 1.] {
                    let q = c - vec3(side * BED.0.x, 0., BED.0.y);
                    if q.x.abs() < 0.3 && (-0.6..0.9).contains(&q.z) && c.y < 1.5 {
                        assert!(c.y < top + 0.03, "bedding at {c}");
                    }
                }
                let door = c.x.abs() < 0.8 && (1.9..2.9).contains(&c.z) && (0.3..2.3).contains(&c.y);
                assert!(!door, "something in the doorway at {c}");
            }
        }
    }
}
