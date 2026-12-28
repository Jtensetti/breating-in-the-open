//! Mim stitched the rook into the repair once the brood had flown.
use super::*;

const INK: u32 = 0x182035;
const QUILL: u32 = 0x363257;
const SEAM: f32 = 0.19;
const NEST: Vec3 = vec3(0.75, 0.77, 0.383);

pub(super) fn build(b: &mut B, accent: u32) {
    for s in [-1., 1.] {
        let x = 0.85 * s;
        b.f(OAK);
        post(b, x, 0., 0.073, 2.1);
        b.ror(vec3(x, FOOT, -0.51), vec3(x, 1.34, 0.), 0.065, 0.041, 4);
        metal(b, COPPER).kon(vec3(x, 2.06, 0.), 0.095, 0.043, 0.12, 6);
    }
    b.f(OAK).lada(vec3(0., 2., 0.), 0.971, 0.052, 0.062);
    b.f(DARK).lada(vec3(0., 0.255, 0.), 0.92, 0.041, 0.052);

    // Keep the repair taut between the folded side panels. Both sides of
    // the sail share the same patch, right down to the transverse stitches.
    let point = |i: usize, j: usize| {
        let outer = i == 0 || i == 3;
        let edge = j == 0 || j == 3;
        let half = [0.71, 0.69, 0.655, 0.61][j];
        let x = [-half, -0.43, 0.43, half][i];
        let y = [0.42, 0.88, 1.58, 1.85][j];
        let z = if outer {
            0.015
        } else if edge {
            0.07
        } else {
            SEAM
        };
        vec3(x, y, z)
    };
    for i in 0..3 {
        for j in 0..3 {
            let colour = match (i, j) {
                (1, 1) => accent,
                (0, 0) | (2, 2) => OCHRE,
                (2, 0) | (0, 2) => SAND,
                _ => CREAM,
            };
            b.f(colour).mask(CANVAS).duk(
                point(i, j),
                point(i + 1, j),
                point(i + 1, j + 1),
                point(i, j + 1),
            );
        }
    }
    b.f(ROPE);
    for (i, s) in [(0, -1.), (3, 1.)] {
        for j in 0..4 {
            let p = point(i, j);
            strand(b, p, vec3(0.85 * s, p.y + 0.062, 0.036), 0.018);
        }
    }
    for i in 0..4 {
        let p = point(i, 3);
        strand(b, p, vec3(p.x + 0.038, 1.99, 0.041), 0.018);
        let q = point(i, 0);
        strand(b, q, vec3(q.x - 0.038, 0.255, 0.028), 0.018);
    }
    b.f(DARK);
    for side in [-1., 1.] {
        for i in -2..=2 {
            let p = vec3(i as f32 * 0.165, 1.23 + side * 0.35, SEAM);
            let offset = vec3(0.017, 0.039, 0.) * side;
            let fold = if side > 0. { 0.017 } else { 0.010 };
            b.ror(p - offset, p + offset - Vec3::Z * fold, 0.011, 0.011, 3);
        }
        for j in -1..=1 {
            let p = vec3(0.43 * side, 1.23 + j as f32 * 0.19, SEAM);
            let offset = vec3(0.04, 0.02, 0.) * side;
            b.ror(p - offset, p + offset - Vec3::Z * 0.029, 0.011, 0.011, 3);
        }
    }
    rook(b);
    abandoned_nest(b);
}

// The folded wing tips are stitched directly into the red field. The seam
// rises a little along the breast so the profile catches the low sun.
fn rook(b: &mut B) {
    for face in [-1_f32, 1.] {
        let p = |x: f32, y: f32, d: f32| vec3(x, 1.23 + y, SEAM + face * d);
        let rim = [
            (-0.345, -0.118),
            (-0.175, 0.002),
            (-0.237, 0.155),
            (-0.312, 0.25),
            (-0.09, 0.185),
            (0.06, 0.09),
            (0.145, 0.115),
            (0.223, 0.10),
            (0.25, 0.033),
            (0.16, -0.057),
            (0.025, -0.098),
            (-0.128, -0.085),
        ];
        let breast = p(0.003, -0.017, 0.023);
        for i in 0..rim.len() {
            let (x, y) = rim[i];
            let (u, v) = rim[(i + 1) % rim.len()];
            let a = p(x, y, 0.);
            let c = p(u, v, 0.);
            b.f(if (2..=4).contains(&i) { QUILL } else { INK })
                .mask(CANVAS);
            if face > 0. {
                b.tri(breast, c, a)
            } else {
                b.tri(breast, a, c)
            }
        }
        let bill = p(0.346, 0.032, 0.013);
        let upper = p(0.223, 0.10, 0.);
        let lower = p(0.25, 0.033, 0.);
        b.f(BRASS).mask(CANVAS);
        if face > 0. {
            b.tri(upper, lower, bill)
        } else {
            b.tri(upper, bill, lower)
        }
        b.f(CREAM)
            .klot(p(0.176, 0.065, 0.004), vec3(0.018, 0.018, 0.01), 0, 0.);
    }
}

// The nest sits on a braced shelf. Its dark lining and the last flight
// feather can be seen when gliding over the front of the frame.
fn abandoned_nest(b: &mut B) {
    b.f(OAK).lada(vec3(0.75, 0.73, 0.31), 0.262, 0.04, 0.31);
    b.f(DARK).ror(
        vec3(0.85, 0.29, 0.),
        vec3(0.85, 0.707, 0.55),
        0.039,
        0.032,
        4,
    );
    b.f(OAK);
    lathe(
        b,
        NEST,
        10,
        &[
            (0.123, 0.),
            (0.194, 0.064),
            (0.237, 0.155),
            (0.179, 0.146),
            (0.122, 0.052),
        ],
    );
    b.f(DARK);
    pool(b, NEST + Vec3::Y * 0.052, 0.122, 10);
    for j in 0..10 {
        let p = around(NEST + Vec3::Y * 0.10, 0.211, j, 10);
        let q = around(
            NEST + Vec3::Y * (0.174 + 0.021 * (j % 2) as f32),
            0.256,
            j + 1,
            10,
        );
        b.f(if j % 2 == 0 { OCHRE } else { PINE })
            .ror(p, q, 0.019, 0.009, 3);
    }
    let root = NEST + vec3(0.079, 0.047, 0.04);
    let tip = NEST + vec3(-0.302, 0.224, 0.159);
    let rib = vec3(0.025, 0., 0.046);
    for side in [-1., 1.] {
        let a = root.lerp(tip, 0.24);
        let c = root.lerp(tip, 0.67) + rib * side;
        let d = root.lerp(tip, 0.39) + rib * (0.74 * side);
        b.f(if side > 0. { INK } else { QUILL }).duk(a, tip, c, d);
    }
    b.f(SAND).ror(root, tip, 0.009, 0.002, 3);
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::rgb;

    #[test]
    fn mim_keeps_the_rook_on_both_faces_and_the_nest_empty() {
        let story = karna::island_life::island_story(1);
        assert_eq!((story.name, story.worker), ("The Hem", "Mim"));
        let mut b = B::ny();
        b.ton = 0.;
        build(&mut b, story.accent);
        let n = &b.nat;
        assert!(n.p.len() <= 900 * 3);
        assert!(n.n.iter().all(|v| v.is_normalized()));
        assert!(
            n.p.iter()
                .all(|p| p.is_finite() && p.x.abs() <= 1.08 && p.z.abs() <= 0.68)
        );
        assert!(
            (n.p.iter().map(|p| p.y).fold(f32::NEG_INFINITY, f32::max) - story.scene.height())
                .abs()
                < 1e-5
        );
        let dyed = |id: usize, c: u32| n.f[id][..3] == rgb(c);
        for side in [-1., 1.] {
            assert!(n.p.iter().enumerate().any(|(i, p)| dyed(i, INK)
                && p.y > 1.
                && (p.z - SEAM) * side > 0.02
                && n.n[i].z * side > 0.8));
            assert!(
                n.p.iter()
                    .enumerate()
                    .any(|(i, p)| dyed(i, story.accent) && p.z == SEAM && n.n[i].z * side > 0.99)
            );
        }
        assert!(
            n.p.iter()
                .enumerate()
                .any(|(i, p)| dyed(i, INK) && p.z > 0.5 && p.y < 1.)
        );
        assert!(n.p.iter().enumerate().any(|(i, p)| dyed(i, DARK)
            && p.distance(NEST + Vec3::Y * 0.052) < 1e-5
            && n.n[i].y > 0.99));
        assert!(
            !n.p.iter()
                .any(|&p| (p - NEST).with_y(0.).length() < 0.04 && p.y > NEST.y + 0.06)
        );
    }
}
