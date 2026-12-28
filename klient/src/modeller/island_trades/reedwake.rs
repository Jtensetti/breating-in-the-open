//! Renn kept Fen's apron out on the frame. Four little burns are still
//! open. The next piece of orange thread hangs through the sail needle.
use super::*;

const LINEN: u32 = 0x34647a;
const SEAM: u32 = 0x8bc4b6;
const CHAR: u32 = 0x43252b;
const BURNS: [(usize, usize); 4] = [(1, 0), (2, 1), (3, 1), (1, 2)];

fn skirt(i: usize, j: usize) -> Vec3 {
    let v = j as f32 / 3.;
    let x = (2. * i as f32 / 5. - 1.) * (0.56 - 0.13 * v);
    let fold = [0., 0.06, -0.035, 0.053, -0.021, 0.][i];
    vec3(
        x,
        0.61 + v * 0.57 + (1. - v) * fold * 0.36,
        0.09 + fold * (1. - v),
    )
}

fn panel(i: usize, j: usize) -> [Vec3; 4] {
    [
        skirt(i, j),
        skirt(i + 1, j),
        skirt(i + 1, j + 1),
        skirt(i, j + 1),
    ]
}

fn apron(b: &mut B, accent: u32) {
    for j in 0..3 {
        for i in 0..5 {
            let outer = panel(i, j);
            if BURNS.contains(&(i, j)) {
                let centre = outer.iter().copied().sum::<Vec3>() / 4.;
                // Two nested seams. Leave the innermost face out altogether.
                let rim = outer.map(|p| centre.lerp(p, 0.39));
                let gap = outer.map(|p| centre.lerp(p, 0.18 + 0.03 * j as f32));
                for (colour, from, to) in [(LINEN, outer, rim), (CHAR, rim, gap)] {
                    b.f(colour).mask(CANVAS);
                    for k in 0..4 {
                        let next = (k + 1) % 4;
                        b.duk(from[k], from[next], to[next], to[k]);
                    }
                }
            } else {
                let [a, c, d, e] = outer;
                let dye = if (i, j) == (3, 0) || (i, j) == (0, 1) {
                    accent
                } else {
                    LINEN
                };
                b.f(dye).mask(CANVAS).duk(a, c, d, e);
            }
        }
    }
    // Thread actually passes through the two replacement squares.
    for (i, j) in [(3, 0), (0, 1)] {
        let q = panel(i, j);
        b.f(CREAM);
        for k in 0..4 {
            let mid = q[k].lerp(q[(k + 1) % 4], 0.5);
            let across = if k % 2 == 0 { Vec3::Y } else { Vec3::X };
            strand(
                b,
                mid - across * 0.026 - Vec3::Z * 0.013,
                mid + across * 0.026 + Vec3::Z * 0.013,
                0.009,
            );
        }
    }
    // A broad sash, scooped sides to the bib, neck loop over the crossbar.
    let top = |s: f32| vec3(s * 0.205, 1.57, 0.115);
    let arm = |s: f32| vec3(s * 0.26, 1.31, 0.13);
    b.f(LINEN)
        .mask(CANVAS)
        .duk(skirt(0, 3), skirt(5, 3), arm(1.), arm(-1.))
        .duk(arm(-1.), arm(1.), top(1.), top(-1.));
    b.f(SEAM)
        .mask(CANVAS)
        .lada(vec3(0., 1.18, 0.09), 0.435, 0.043, 0.018);
    for side in [-1., 1.] {
        let turn = vec3(side * 0.11, 1.874, 0.055);
        let back = vec3(side * 0.11, 1.874, -0.064);
        let tail = vec3(side * 0.16, 1.58, -0.064);
        b.f(SEAM).mask(CANVAS);
        strand(b, top(side), turn, 0.023);
        let edge = Vec3::X * 0.023;
        b.duk(turn - edge, turn + edge, back + edge, back - edge);
        strand(b, back, tail, 0.023);
        strand(
            b,
            vec3(side * 0.43, 1.18, 0.09),
            vec3(side * 0.85, 1.19, 0.),
            0.03,
        );
    }
    // Loose ends droop under their own weight, well clear of the shelf.
    for (i, drop) in [(1, 0.17), (2, 0.24), (4, 0.19)] {
        let start = skirt(i, 0);
        let bend = start + vec3(0.018, -0.06, 0.018);
        b.f(if i == 4 { accent } else { CREAM });
        strand(b, start, bend, 0.007);
        strand(b, bend, start + vec3(0., -drop, 0.025), 0.006);
    }
}

fn tools(b: &mut B, accent: u32) {
    // The top face of the shelf is the bearing for both turned bobbins.
    b.f(OAK).lada(vec3(0., 0.24, 0.395), 0.93, 0.045, 0.19);
    for (x, thread) in [(-0.74, SEAM), (-0.46, accent)] {
        let p = vec3(x, 0.285, 0.4);
        b.f(PINE);
        lathe(b, p, 7, &[(0.115, 0.), (0.115, 0.032), (0.081, 0.032)]);
        b.f(thread)
            .mask(CANVAS)
            .kon(p + Vec3::Y * 0.032, 0.085, 0.085, 0.145, 7);
        b.f(PINE).kon(p + Vec3::Y * 0.177, 0.115, 0.115, 0.035, 7);
    }
    b.f(CHAR)
        .mask(CANVAS)
        .klot(vec3(0.60, 0.365, 0.405), vec3(0.211, 0.114, 0.168), 0, 0.);
    let eye = vec3(0.701, 0.9, 0.405);
    metal(b, BRASS).hjul(eye, 0.062, 0.016, 0.013, 8);
    metal(b, IRON).ror(
        eye - Vec3::Y * 0.054,
        vec3(0.58, 0.38, 0.405),
        0.021,
        0.006,
        5,
    );
    // Slip a loop through the eye from behind, then let it fall towards the bench.
    let yarn = [
        vec3(-0.39, 0.419, 0.4),
        vec3(-0.08, 0.342, 0.36),
        vec3(0.21, 0.39, 0.329),
        eye + vec3(0., 0.044, -0.045),
        eye + vec3(0., 0.044, 0.045),
        vec3(0.79, 0.71, 0.47),
        vec3(0.775, 0.49, 0.50),
    ];
    b.f(accent);
    for part in yarn.windows(2) {
        b.ror(part[0], part[1], 0.008, 0.008, 3);
    }
}

pub(super) fn build(b: &mut B, accent: u32) {
    for side in [-1., 1.] {
        let x = side * 0.85;
        b.f(OAK);
        post(b, x, 0., 0.064, 1.92);
        for z in [-0.49, 0.49] {
            b.f(DARK)
                .ror(vec3(x, 0.71, 0.), vec3(x, FOOT + 0.03, z), 0.048, 0.055, 4);
        }
        b.f(DARK).lada(vec3(x, 0.16, 0.246), 0.061, 0.046, 0.299);
        metal(b, COPPER).lada(vec3(x, 1.73, 0.), 0.063, 0.036, 0.063);
    }
    b.f(PINE).lada(vec3(0., 1.816, 0.), 0.948, 0.058, 0.055);
    apron(b, accent);
    tools(b, accent);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn daylight_through_four_burns_but_neither_patch() {
        let story = karna::island_life::island_story(12);
        assert_eq!(story.scene, Scene::Cloth);
        assert_eq!(story.worker, "Renn");
        let mut b = B::ny();
        build(&mut b, story.accent);
        assert!(b.nat.p.len() <= 900 * 3);
        assert!(b.nat.n.iter().all(|n| n.is_normalized()));
        let mut peak = f32::NEG_INFINITY;
        for v in &b.nat.p {
            assert!(v.x.abs() <= 1.08 && v.z.abs() <= 0.68 && v.y >= -0.60);
            peak = peak.max(v.y);
        }
        assert!((peak - story.scene.height()).abs() < 0.001);
        for j in 0..3 {
            for i in 0..5 {
                let q = panel(i, j).into_iter().sum::<Vec3>() / 4.;
                let covered = b.nat.p.chunks_exact(3).any(|t| {
                    let side = |a: Vec3, b: Vec3| (a - q).cross(b - q).z;
                    let edges = [side(t[0], t[1]), side(t[1], t[2]), side(t[2], t[0])];
                    edges.iter().sum::<f32>().abs() > 1e-8
                        && (edges.iter().all(|&d| d >= -1e-7) || edges.iter().all(|&d| d <= 1e-7))
                });
                assert_eq!(!covered, BURNS.contains(&(i, j)), "panel {i}, {j}");
            }
        }
    }
}
