//! Kharoven regrowth. The old bole ends in a black fork, while living wood
//! arches downwind around it. Both distances share the same branch tips.
use crate::bygg::{B, BLAD};
use karna::{Vec3, vec3};
use std::f32::consts::TAU;

fn wood(b: &mut B, joints: &[(Vec3, f32)], sides: usize) {
    // Transport the first flute round the bend to avoid a twist at the elbow.
    let mut previous = [Vec3::ZERO; 9];
    let mut axis = Vec3::X;
    for (i, &(p, radius)) in joints.iter().enumerate() {
        let next = joints[(i + 1).min(joints.len() - 1)].0;
        let tangent = (next - joints[i.saturating_sub(1)].0).normalize();
        let other = tangent.cross(axis).normalize_or(Vec3::Z);
        axis = other.cross(tangent);
        let mut ring = [p; 9];
        for (k, point) in ring[..sides].iter_mut().enumerate() {
            let a = TAU * k as f32 / sides as f32 + 0.13 * i as f32;
            let r = radius * (0.92 + 0.08 * (a * 3.).cos());
            *point += r * (axis * a.cos() + other * a.sin());
        }
        if i > 0 {
            for k in 0..sides {
                let j = (k + 1) % sides;
                let colour = [0x31252b, 0x503134, 0x392631, 0x231e29, 0x643a32][k % 5];
                b.f(colour).fyr(previous[k], previous[j], ring[j], ring[k]);
            }
        }
        previous = ring;
    }
}

fn fan(b: &mut B, p: Vec3, size: f32, phase: f32, count: usize, veins: bool, upper: bool) {
    let edge = if upper {
        [0xffe682, 0xffcb43, 0xffde60]
    } else {
        [0xffb52b, 0xf9851a, 0xffca42]
    };
    let shade = if upper {
        [0xffad27, 0xfb902a]
    } else {
        [0xdd5a1f, 0xeb7929]
    };
    // A fluted, overlapping spray. The long leeward lobes catch the light,
    // the short windward ones curl up. Veins are inset faces, never decals.
    let start = b.nat.p.len();
    let angle = TAU / count as f32;
    for k in 0..count {
        let a = phase + k as f32 * angle;
        let ray = |t: f32| vec3(t.cos() + 0.28, 0.0, t.sin() * 0.9);
        let shoulder = |t: f32| p + size * (ray(t) * 0.67 + Vec3::Y * (0.17 + 0.14 * t.sin()));
        let left = shoulder(a - angle * 0.68);
        let right = shoulder(a + angle * 0.68);
        let tip = p + size
            * (ray(a) * (1.0 + 0.11 * (3. * a).cos())
                + Vec3::Y * (0.08 - 0.19 * a.cos() + 0.17 * (2. * a).sin()));
        let mut face = |l, r, colour| {
            b.f(colour).mask(BLAD);
            b.tri(p, l, r);
            b.tri(p, r, l);
        };
        if veins {
            let ridge = (p + tip) * 0.5 + Vec3::Y * (size * 0.23);
            let rib = ridge.lerp(right, 0.12);
            // The fan is a folded kite, triangulated at the ridge.
            face(left, ridge, edge[k % 3]);
            face(ridge, rib, 0xbe3819);
            face(rib, right, shade[k % 2]);
            for (l, r, c) in [
                (left, ridge, edge[k % 3]),
                (ridge, rib, 0xd9471b),
                (rib, right, edge[(k + 1) % 3]),
            ] {
                b.f(c).mask(BLAD);
                b.tri(tip, l, r);
                b.tri(tip, r, l);
            }
        } else {
            face(left, tip, edge[k % 3]);
            face(tip, right, shade[k % 2]);
        }
    }
    // Warm sky light filters through to the undersides.
    for normal in &mut b.nat.n[start..] {
        if normal.y < 0.0 {
            *normal = -*normal;
        }
        *normal = (*normal + 0.38 * Vec3::Y).normalize();
    }
}

pub(super) fn build(b: &mut B, near: bool) {
    let fork = vec3(-0.15, 2.24, 0.03);
    let elbow = vec3(0.39, 3.04, -0.17);
    let crown = vec3(0.51, 4.14, 0.11);
    let summit = vec3(1.32, 5.63, -0.32);
    wood(
        b,
        &[
            (-Vec3::Y * 0.48, 0.46),
            (vec3(0.07, 0.49, 0.04), 0.36),
            (vec3(-0.02, 1.42, 0.09), 0.29),
            (fork, 0.27),
            (elbow, 0.22),
            (crown, 0.16),
            (vec3(1.18, 4.95, -0.37), 0.09),
            (summit, 0.025),
        ],
        if near { 9 } else { 5 },
    );
    if near {
        for k in 0..5 {
            let a = TAU * k as f32 / 5.;
            let arm = vec3(a.cos(), 0., a.sin());
            wood(
                b,
                &[
                    (Vec3::Y * 0.62, 0.15),
                    (arm * 0.37 + Vec3::Y * 0.09, 0.12),
                    (arm * (0.66 + 0.12 * a.cos()) - Vec3::Y * 0.24, 0.),
                ],
                4,
            );
        }
    }
    // The broken leader is intentionally bare all the way to its split tip.
    let split = vec3(-0.76, 3.68, -0.05);
    wood(
        b,
        &[
            (fork, 0.19),
            (vec3(-0.69, 2.98, 0.09), 0.14),
            (split, 0.09),
            (vec3(-1.18, 4.07, 0.15), 0.06),
            (vec3(-1.04, 4.65, 0.13), 0.),
        ],
        if near { 6 } else { 3 },
    );
    wood(
        b,
        &[
            (split, 0.07),
            (vec3(-0.69, 4.19, -0.41), 0.045),
            (vec3(-0.16, 4.62, -0.61), 0.),
        ],
        3,
    );
    let sprays = [
        (fork, vec3(-0.94, 2.84, 0.32), vec3(-1.48, 3.63, 0.59), 0.89),
        (elbow, vec3(0.94, 3.14, 0.66), vec3(1.92, 3.76, 0.92), 0.99),
        (
            elbow,
            vec3(0.07, 3.52, -0.96),
            vec3(-0.32, 3.83, -1.47),
            1.04,
        ),
        (elbow, vec3(-0.30, 3.37, 1.05), vec3(0.26, 4.24, 1.38), 1.16),
        (
            crown,
            vec3(1.47, 4.31, -0.17),
            vec3(2.06, 4.82, -0.55),
            1.06,
        ),
        (crown, vec3(0.04, 4.71, 0.28), vec3(0.21, 5.21, 0.55), 1.08),
        (crown, vec3(0.82, 4.6, -0.78), vec3(1.13, 4.85, -1.35), 0.82),
    ];
    for (k, (root, bend, end, r)) in sprays.into_iter().enumerate() {
        wood(
            b,
            &[(root, 0.13), (bend, 0.083), (end, 0.019)],
            if near { 5 } else { 3 },
        );
        let phase = k as f32 * 2.39;
        fan(b, end, r, phase, if near { 7 } else { 5 }, near, false);
        if near {
            let bud = end + vec3(-0.14, 0.27, 0.06) * r;
            b.f(0x573130).ror(bend, bud, 0.037, 0., 3);
            fan(b, bud, r * 0.77, phase + 0.57, 5, false, true);
        }
    }
    fan(b, summit, 1.08, 0.55, if near { 8 } else { 6 }, near, true);
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::modeller::objekt;
    use karna::varld::Objekt;

    #[test]
    fn ember_tree_footprint_canopy_and_budget() {
        let mut bounds = Vec::new();
        for (detail, budget) in [(240, 360), (241, 1300)] {
            let mesh = objekt(Objekt::Lov, detail);
            let mut min = Vec3::splat(f32::INFINITY);
            let mut max = -min;
            let mut gold = 0;
            let mut vein = 0;
            let mut buried = 0;
            for (i, &p) in mesh.p.iter().enumerate() {
                assert!(p.is_finite() && mesh.n[i].is_normalized());
                min = min.min(p);
                max = max.max(p);
                if mesh.uv[i][1] == BLAD {
                    assert!(p.y > 3.0 && mesh.n[i].y > 0.0);
                    let [r, g, b, _] = mesh.f[i];
                    assert!(r > g && g > b);
                    gold += usize::from(g > 0.65);
                    vein += usize::from(r > 0.65 && g < r * 0.34);
                } else if (0.25..2.0).contains(&p.y) {
                    assert!(p.x.hypot(p.z) <= 0.45, "trunk {p:?}");
                } else if p.y < -0.35 {
                    buried += 1;
                }
            }
            eprintln!(
                "Kharoven {detail} triangles {}, gold {gold}, red veins {vein}, bounds {min:?}..{max:?}",
                mesh.p.len() / 3
            );
            assert!(mesh.p.len() <= budget * 3 && buried > 6 && gold > 100);
            if detail == 241 {
                assert!(vein >= 100);
            }
            assert!(min.x < -1.9 && max.x > 3.0 && min.z < -2. && max.z > 2.);
            assert!(max.y > 5.7 && max.y < 6.4);
            bounds.push((min, max));
        }
        let [(a, b), (c, d)] = bounds[..] else {
            unreachable!()
        };
        assert!((a - c).abs().max_element() < 0.4 && (b - d).abs().max_element() < 0.4);
    }
}
