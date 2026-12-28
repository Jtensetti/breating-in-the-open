//! A coal bed and a cooking pot slung from a lashed tripod. The profile,
//! bail, pin and shaft share their joints at both levels of detail.
use crate::bygg::{B, GLOD};
use crate::kit::BRONS;
use karna::{Vec3, vec3};
use std::f32::consts::TAU;

const JOINT: Vec3 = vec3(0., 1.88, 0.);
const CROWN: Vec3 = vec3(0., 1.52, 0.);
const IRON: u32 = 0x373245;
const BAND: u32 = 0xd89552;
const BROTH: u32 = 0xd8732c;
const STONES: [u32; 3] = [0x655858, 0x91857e, 0x756969];

fn ring(angle: f32, radius: f32, y: f32) -> Vec3 {
    vec3(radius * angle.sin(), y, radius * angle.cos())
}

pub(super) fn build(b: &mut B, near: bool) {
    for k in 0..9 {
        let a = TAU * k as f32 / 9.;
        b.f(STONES[k % 3])
            .klot(ring(a, 0.84, 0.11), vec3(0.24, 0.205, 0.226), 0, 0.15);
    }
    for k in 0..5 {
        let a = TAU * k as f32 / 5.;
        b.f(if k % 2 == 0 { 0x56372e } else { 0x33262b }).ror(
            ring(a, 0.61, 0.08),
            ring(a, -0.08, 0.57),
            0.09,
            0.069,
            4,
        );
    }
    b.f(0xff781f)
        .mask(GLOD)
        .klot(Vec3::Y * 0.15, vec3(0.4, 0.13, 0.4), 0, 0.1);
    // Keep a silhouette at middle distance. An airborne traveller can see
    // the frame before the copper pins on the pot come into view.
    for k in 0..3 {
        let a = TAU * (k as f32 + 0.5) / 3.;
        let foot = ring(a, 1.37, -0.19);
        let tip = JOINT.lerp(foot, -0.086);
        b.f(0x754830).ror(foot, tip, 0.059, 0.044, 5);
    }
    b.f(0xd4a164)
        .kon(JOINT - Vec3::Y * 0.065, 0.104, 0.09, 0.13, 6);
    b.f(IRON).ror(JOINT, CROWN, 0.022, 0.022, 4);
    let pivot = vec3(0.396, 1.051, 0.);
    for s in [-1., 1.] {
        let end = pivot.with_x(s * pivot.x);
        let bend = vec3(s * 0.378, 1.265, 0.);
        b.f(IRON)
            .ror(end, bend, 0.023, 0.019, 4)
            .ror(bend, CROWN, 0.019, 0.019, 4);
        b.f(BAND).mask(BRONS).ror(
            end.with_x(s * 0.30),
            end.with_x(s * 0.423),
            0.051,
            0.043,
            if near { 6 } else { 4 },
        );
    }
    // Turn the vessel from the soot-black base, over the lip and down
    // the inner wall. The soup lies below the lip, clear of the iron bail.
    let profile = [
        (0.136, 0.745),
        (0.271, 0.795),
        (0.347, 0.94),
        (0.332, 1.095),
        (0.358, 1.118),
        (0.35, 1.156),
        (0.311, 1.145),
        (0.304, 1.054),
    ];
    let n = if near { 14 } else { 8 };
    for k in 0..n {
        let a = TAU * k as f32 / n as f32;
        let z = TAU * ((k + 1) % n) as f32 / n as f32;
        let at = |i: usize, angle| ring(angle, profile[i].0, profile[i].1);
        b.f(0x2d2330).tri(Vec3::Y * 0.745, at(0, z), at(0, a));
        for (i, col) in [0x563938, 0x563c41, IRON, 0x974930, BAND, 0xffcb77, 0x512d2d]
            .into_iter()
            .enumerate()
        {
            b.f(col);
            if i >= 3 {
                b.mask(BRONS);
            }
            b.fyr(at(i, a), at(i, z), at(i + 1, z), at(i + 1, a));
        }
        b.f(BROTH).tri(Vec3::Y * 1.054, at(7, a), at(7, z));
    }
    if near {
        for (k, col) in [0x8db748, 0xe2bf71, 0xab553d, 0x539462]
            .into_iter()
            .enumerate()
        {
            let at = ring(1.7 * k as f32, 0.158, 1.057);
            b.f(col).klot(at, vec3(0.071, 0.025, 0.047), 0, 0.05);
        }
        for y in [1.84, 1.89] {
            b.f(0x8d4737).kon(Vec3::Y * y, 0.108, 0.108, 0.014, 7);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::Objekt;
    #[test]
    fn both_cooking_pots_hang_above_the_fire_and_hold_a_meal() {
        for lod in [0, 1] {
            let mesh = super::super::objekt(Objekt::Lager, lod);
            let low = mesh.p.iter().map(|p| p.y).fold(0., f32::min);
            let high = mesh.p.iter().map(|p| p.y).fold(0., f32::max);
            assert!(low < -0.15 && high > 2. && high < 2.10);
            assert!(mesh.n.iter().all(|n| n.is_normalized()));
            assert!(
                mesh.p.len() / 3 <= if lod == 0 { 610 } else { 900 },
                "{} triangles",
                mesh.p.len() / 3
            );
            // Each brazed end is also the centre of a closed ring in the
            // upright segment. Two ends must meet at the suspension point.
            for (p, n) in [
                (CROWN, 3),
                (JOINT, 1),
                (vec3(0.396, 1.051, 0.), 1),
                (vec3(-0.396, 1.051, 0.), 1),
            ] {
                assert!(mesh.p.iter().filter(|v| v.distance(p) < 0.0001).count() >= n * 4);
            }
            assert!(
                mesh.p
                    .iter()
                    .zip(&mesh.n)
                    .any(|(p, n)| p.distance(Vec3::Y * 1.054) < 0.0001 && n.y > 0.999)
            );
            assert!(
                mesh.p
                    .iter()
                    .zip(&mesh.uv)
                    .filter(|(_, uv)| uv[1] == GLOD)
                    .all(|(p, _)| p.y < 0.36)
            );
            println!("Hearth detail {lod} · {} triangles", mesh.p.len() / 3);
        }
    }
}
