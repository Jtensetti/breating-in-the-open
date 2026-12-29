//! Walk-in workshops, homes and beacons in The High Drift.
//! Collision and both mesh detail levels share one floor plan.
mod facade;
mod sail;

use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use karna::varld::sky_houses::{CEILING, FLOOR, HEAD, Part, Plan};
use karna::{Vec3, varld::Objekt, vec3};
use std::f32::consts::{FRAC_PI_2, TAU};

const KALK: u32 = 0xf4ddae;
const EK: u32 = 0x663827;
const GLAS: u32 = 0xffc763;
const GULD: u32 = 0xe6a944;

pub(super) fn bygg(b: &mut B, sort: Objekt, nara: bool, lodge: bool) {
    let plan = Plan::new(sort);
    let wood = match sort {
        Objekt::Smedja => 0x305b60,
        Objekt::Stall => 0xa4552f,
        Objekt::Torn => 0xa33f29,
        _ => 0x863e34,
    };
    let plaster = if lodge {
        0xc2aa89
    } else {
        match sort {
            Objekt::Smedja => 0xb69b87,
            Objekt::Stall => 0xd8a267,
            _ => KALK,
        }
    };

    // The foundation ends at a low, walkable threshold. The eaves
    // are a separate solid cap, leaving the full interior hollow.
    b.f(0x916650).kon(
        -Vec3::Y * 1.5,
        plan.radius,
        plan.radius,
        1.5 + FLOOR - 0.09,
        16,
    );
    b.f(0xa8724b)
        .kon(Vec3::Y * (FLOOR - 0.09), plan.radius, plan.radius, 0.09, 16);
    b.f(EK)
        .kon(Vec3::Y * CEILING, plan.radius, plan.radius, 0.16, 16);
    plan.panels(|panel| {
        let c = panel.center;
        let h = panel.half;
        b.med(M4::ry(panel.yaw), |b| {
            let paint = match panel.kind {
                Part::Wall => plaster,
                Part::Jamb | Part::Lintel => wood,
                Part::Counter => EK,
            };
            b.f(paint).lada(c, h.x, h.y, h.z);
            if !nara {
                return;
            }
            if panel.kind == Part::Wall {
                facade::bay(b, sort, h.x, c.z + h.z, panel.yaw, wood);
                let edge = h.x - 0.045;
                b.f(EK).lada(vec3(edge, c.y, c.z), 0.066, h.y, h.z + 0.055);
                b.f(wood)
                    .lada(vec3(0., FLOOR + 0.15, c.z), h.x, 0.105, h.z + 0.028);
                if h.x > 0.9 && panel.yaw.cos().abs() < 0.1 {
                    // Copper-framed glazing faces both the street and the room.
                    for side in [-1., 1.] {
                        let z = c.z + side * h.z;
                        b.f(EK).lada(vec3(0., 1.57, z), 0.58, 0.64, 0.045);
                        b.f(GLAS).mask(GLOD).lada(
                            vec3(0., 1.57, z + side * 0.05),
                            0.46,
                            0.52,
                            0.018,
                        );
                        b.f(wood)
                            .lada(vec3(0., 1.57, z + side * 0.08), 0.041, 0.55, 0.023);
                        b.lada(vec3(0., 1.7, z + side * 0.08), 0.49, 0.04, 0.023);
                        b.f(0xc39560)
                            .lada(vec3(0., 0.93, z + side * 0.04), 0.66, 0.06, 0.12);
                    }
                }
            } else if panel.kind == Part::Jamb {
                for y in [0.43, 2.31] {
                    b.f(GULD)
                        .mask(BRONS)
                        .lada(vec3(c.x, y, c.z), h.x, 0.061, h.z + 0.03);
                }
            }
        });
    });

    // A brass threshold and open lintel give the room a visible entrance
    // even at the low detail level.
    b.f(GULD).mask(BRONS).lada(
        vec3(0., FLOOR + 0.008, plan.depth),
        plan.opening,
        0.012,
        0.115,
    );
    b.f(EK).lada(
        vec3(0., HEAD + 0.095, plan.depth),
        plan.span + 0.05,
        0.095,
        0.19,
    );
    if nara {
        for s in [-1., 1.] {
            let m = vec3(s * (plan.opening + 0.1), 1.95, plan.depth + 0.105);
            b.f(GULD)
                .mask(BRONS)
                .kon(m - Vec3::Y * 0.12, 0.103, 0.125, 0.07, 6);
            b.f(GLAS)
                .mask(GLOD)
                .kon(m - Vec3::Y * 0.05, 0.077, 0.095, 0.18, 6);
            b.f(EK).kon(m + Vec3::Y * 0.13, 0.133, 0.05, 0.065, 6);
        }
        interior(b, plan, sort, wood);
    }

    if lodge {
        super::lodges::ridge(b, sort, nara);
    } else if sort == Objekt::Torn {
        fyr(b, nara);
    } else {
        tak(b, sort, nara);
    }
}

fn interior(b: &mut B, plan: Plan, sort: Objekt, wood: u32) {
    // A woven runner between the timber floorboards points to a different
    // working surface for each trade. Keep the centre free to turn around.
    for i in -4i32..=4 {
        let width = plan.span * 0.098;
        let x = i as f32 * width * 2.1;
        b.f(if i % 2 == 0 { 0xbb8758 } else { 0xc49068 }).lada(
            vec3(x, FLOOR + 0.004, 0.05),
            width,
            0.005,
            plan.depth - 0.18,
        );
    }
    b.f(wood)
        .lada(vec3(0., FLOOR + 0.015, 0.42), 0.61, 0.005, 1.08);
    for s in [-1., 1.] {
        b.f(0xf1c576)
            .lada(vec3(s * 0.53, FLOOR + 0.023, 0.42), 0.025, 0.004, 1.06);
    }
    let z = 0.53 - plan.depth;
    let top = FLOOR + 0.82;
    b.f(0xd0975d)
        .lada(vec3(0., top, z), plan.span * 0.78, 0.043, 0.32);
    for side in [-1., 1.] {
        b.f(wood).lada(
            vec3(side * plan.span * 0.36, 0.65, z + 0.33),
            plan.span * 0.32,
            0.22,
            0.019,
        );
        b.f(GULD).mask(BRONS).klot(
            vec3(side * plan.span * 0.38, 0.69, z + 0.38),
            Vec3::splat(0.055),
            0,
            0.,
        );
    }
    match sort {
        Objekt::Smedja => {
            // The hearth sits inside the shop, well away from its entrance.
            b.f(0x493939)
                .tapp(vec3(0., top, z), (0.78, 0.27), (0.52, 0.25), 1.42);
            b.f(0x271f2b)
                .lada(vec3(0., 1.43, z + 0.255), 0.53, 0.34, 0.026);
            b.f(0xfe6827)
                .mask(GLOD)
                .lada(vec3(0., 1.36, z + 0.29), 0.43, 0.21, 0.026);
            for k in -2..=2 {
                b.f(0xffcb57).mask(GLOD).klot(
                    vec3(k as f32 * 0.16, 1.22, z + 0.31),
                    vec3(0.106, 0.09, 0.079),
                    0,
                    0.1,
                );
            }
        }
        Objekt::Stall => {
            b.f(0x7d3920)
                .lada(vec3(0., top + 0.17, z), 0.81, 0.145, 0.28);
            for i in -3..=3 {
                b.f(0xe9b657).klot(
                    vec3(i as f32 * 0.21, top + 0.31, z),
                    vec3(0.18, 0.18, 0.26),
                    0,
                    0.19,
                );
            }
            b.f(EK)
                .hjul(vec3(0., 1.92, z - 0.25), 0.35, 0.065, 0.042, 10);
        }
        Objekt::Torn => {
            // A chart and a sighting ring beneath the large lens.
            b.f(0xffe6aa)
                .lada(vec3(0., top + 0.06, z), 0.57, 0.012, 0.235);
            b.f(GULD)
                .mask(BRONS)
                .hjul(vec3(0., top + 0.43, z), 0.37, 0.048, 0.025, 16);
            b.f(GLAS)
                .mask(GLOD)
                .klot(vec3(0., top + 0.43, z), Vec3::splat(0.105), 1, 0.);
        }
        _ => {
            for s in [-1., 1.] {
                let base = vec3(s * 0.5, top + 0.05, z);
                b.f(if s < 0. { 0x427469 } else { 0xbd6540 })
                    .kon(base, 0.12, 0.19, 0.22, 8)
                    .kon(base + Vec3::Y * 0.22, 0.19, 0.085, 0.12, 8);
                b.f(GULD)
                    .mask(BRONS)
                    .kon(base + Vec3::Y * 0.34, 0.096, 0.11, 0.055, 8);
            }
            b.f(wood).lada(vec3(0., 1.94, z - 0.25), 0.56, 0.38, 0.05);
            b.f(0xf9cd73)
                .hjul(vec3(0., 1.94, z - 0.18), 0.28, 0.04, 0.025, 12);
        }
    }
}

/// Four upswept corners with hammered metal seams. Each building
/// has its own canvas color so pilots can recognize it from above.
fn tak(b: &mut B, sort: Objekt, nara: bool) {
    let palett = match sort {
        Objekt::Smedja => [0x254655, 0x346766, 0x519385],
        Objekt::Stall => [0xbc632d, 0xdc8933, 0xe6ad46],
        _ => [0x982e2b, 0xc54631, 0xe76144],
    };
    let n = if nara { 24 } else { 12 };
    let p = |j: usize, k: usize| {
        let a = (j % n) as f32 * TAU / n as f32;
        let v = (a * 2.).cos().powi(4);
        let (r, y) = match k {
            0 => (2.85 + 0.46 * v, 2.81 + 0.27 * v),
            1 => (1.95 + 0.1 * v, 2.95 + 0.12 * v),
            2 => (1.16, 3.16),
            _ => (0.48, 3.32),
        };
        vec3(r * a.sin(), y, r * a.cos())
    };
    for j in 0..n {
        for k in 0..3 {
            b.f(palett[(j + k) % 3])
                .duk(p(j, k), p(j + 1, k), p(j + 1, k + 1), p(j, k + 1));
            if nara && j % 3 == 0 {
                b.f(GULD)
                    .mask(BRONS)
                    .ror(p(j, k), p(j, k + 1), 0.048, 0.037, 4);
            }
        }
        if nara {
            b.f(EK).ror(p(j, 0), p(j + 1, 0), 0.057, 0.057, 4);
        }
    }
    b.f(GULD)
        .mask(BRONS)
        .kon(Vec3::Y * 3.23, 0.62, 0.54, 0.17, 8);
}

/// The door and ground-floor gallery are shared with the other buildings.
/// A tapered lantern drum carries the brass gallery and sail crown.
fn fyr(b: &mut B, nara: bool) {
    facade::tower(b, nara);
    sail::crown(b, nara);
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::Nat;
    use karna::instans::Rum;
    use karna::kropp::Omgivning;
    use karna::varld::{OAR, Varld};

    // Intersect the actual triangle soup, including both faces of trim,
    // lanterns and curtains. A decorative panel can also seal a doorway.
    fn ray(mesh: &Nat, origin: Vec3, direction: Vec3) -> f32 {
        let mut first = f32::INFINITY;
        for tri in mesh.p.chunks_exact(3) {
            let (a, b) = (tri[1] - tri[0], tri[2] - tri[0]);
            let p = direction.cross(b);
            let det = a.dot(p);
            if det.abs() < 1e-8 {
                continue;
            }
            let d = origin - tri[0];
            let u = d.dot(p) / det;
            let q = d.cross(a);
            let v = direction.dot(q) / det;
            let t = b.dot(q) / det;
            if u >= 0. && v >= 0. && u + v <= 1. && t >= 0. {
                first = first.min(t);
            }
        }
        first
    }

    #[test]
    fn both_meshes_have_a_passable_entrance_floor_and_roof() {
        for sort in [Objekt::Hydda, Objekt::Smedja, Objekt::Stall, Objekt::Torn] {
            let plan = Plan::new(sort);
            let lodge = crate::modeller::lodges::STYLE as u32;
            let details: &[u32] = if sort == Objekt::Torn {
                &[2, 3]
            } else {
                &[2, 3, lodge, lodge + 1]
            };
            for &detail in details {
                let mesh = crate::modeller::objekt(sort, detail);
                for x in [-0.75, 0., 0.75] {
                    for y in [0.33, 1.2, 1.85, 2.45] {
                        assert!(
                            ray(&mesh, vec3(x, y, 0.), Vec3::Z).is_infinite(),
                            "closed entrance on {sort:?} at {x},{y}, level {detail}"
                        );
                    }
                }
                let eye = vec3(0.13, 1.3, -0.17);
                let floor = eye.y - ray(&mesh, eye, -Vec3::Y);
                let roof = eye.y + ray(&mesh, eye, Vec3::Y);
                assert!((floor - FLOOR).abs() < 0.035);
                assert!((roof - CEILING).abs() < 0.002);
                let wall = eye.x + ray(&mesh, eye, Vec3::X);
                assert!((wall - (plan.depth - 0.21)).abs() < 0.15);
            }
        }
    }

    #[test]
    fn uploaded_godot_basis_faces_the_physical_door() {
        let world = Varld::ny();
        let scene = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut checked = std::collections::BTreeSet::new();
        for &(x, z, y, r) in &OAR {
            let mut buildings = vec![];
            world.objekt_nara(vec3(x, y, z), r, |o| {
                if o.pos.y > 150.
                    && matches!(
                        o.sort,
                        Objekt::Hydda | Objekt::Stall | Objekt::Smedja | Objekt::Torn
                    )
                    && checked.insert(o.id)
                {
                    buildings.push(*o);
                }
            });
            for o in buildings {
                let mut m = vec![];
                crate::rita::plats(&mut m, o.pos, -o.rot, o.s);
                let plan = Plan::new(o.sort);
                let forward = vec3(m[2], m[6], m[10]);
                let side = vec3(m[0], m[4], m[8]);
                let eye = o.pos + Vec3::Y * 1.6 * o.s;
                let street = eye + forward * (plan.depth + 0.5);
                for offset in [-0.5, 0., 0.5] {
                    assert_eq!(
                        scene.fri_sikt(eye, street + side * offset),
                        !karna::varld::sky_houses::locked_beacon(&o),
                        "{o:?}"
                    );
                }
                assert!(
                    !scene.fri_sikt(eye, eye + side * (plan.depth + 0.5)),
                    "{o:?}"
                );
            }
        }
        assert!(checked.len() >= 220);
    }
}
