//! Shared meshes in local metres. Only flexible growth uses the wind channel.
use super::{B, BLAD, Vec3, vec3};
use std::f32::consts::TAU;

fn radial(a: f32) -> Vec3 {
    vec3(a.cos(), 0., -a.sin())
}

// Thin, staggered discs expose the sapwood, a dark winter ring and the heart.
fn grain(b: &mut B, cut: Vec3, axis: Vec3, near: bool) {
    let tangent = if axis == Vec3::X { Vec3::Y } else { Vec3::X };
    let n = if near { 10 } else { 6 };
    let rings = [(0.335, 0xe9b572), (0.224, 0xa96439), (0.194, 0xd8904b), (0.078, 0x8e472d)];
    for (j, (r, colour)) in rings.into_iter().take(if near { 4 } else { 1 }).enumerate() {
        let c = cut + axis * (0.004 + 0.003 * j as f32) + tangent * (0.007 * j as f32);
        let rim = |i: usize| {
            let a = (i % n) as f32 * TAU / n as f32;
            c + (tangent * a.cos() + axis.cross(tangent) * a.sin()) * r
        };
        b.f(colour);
        for i in 0..n { b.tri(c, rim(i), rim(i + 1)); }
    }
}

pub(super) fn stump(b: &mut B, near: bool) {
    b.f(0x56372e).kon(vec3(0., -0.2, 0.), 0.54, 0.4, 0.72, if near { 10 } else { 6 });
    grain(b, Vec3::Y * 0.52, Vec3::Y, near);
    if near {
        for j in 0..5 {
            let d = radial(j as f32 * 1.257);
            b.f(0x714730).ror(d * 0.29 + Vec3::Y * 0.32, d * 0.85 + Vec3::Y * 0.095, 0.15, 0., 4);
        }
        b.f(0x87964e).klot(vec3(-0.36, 0.42, 0.06), vec3(0.13, 0.13, 0.26), 0, 0.17);
    }
}

pub(super) fn windfall(b: &mut B, near: bool) {
    let root = vec3(-2.45, 0.53, 0.);
    let cut = vec3(2.45, 0.53, 0.);
    b.f(0x563429).ror(root, cut, 0.45, 0.45, if near { 12 } else { 6 });
    grain(b, cut, Vec3::X, near);
    // The broken root fan projects vertically from the heavy end.
    for j in 0..if near { 7 } else { 3 } {
        let a = [0.12f32, 1.26, 2.92, 0.78, 2.2, 3.64, -0.4][j];
        let d = vec3(0., a.sin(), a.cos());
        let joint = root + d * 0.65 + Vec3::X * 0.14;
        b.f(0x72432e).ror(root + Vec3::X * 0.22, joint, 0.205, 0.09, 3);
        if near {
            b.f(0x493128).ror(joint, joint + d * 0.42 - Vec3::X * 0.22, 0.1, 0., 3);
        }
    }
    if !near { return; }
    for j in 0..7 {
        let a = 0.18 + j as f32 * 0.46;
        let d = vec3(0., a.sin(), a.cos());
        let p = vec3(-1.85 + (j % 3) as f32 * 0.47, 0.53, 0.) + d * 0.434;
        b.f(if j == 3 { 0x758444 } else { 0x885738 })
            .ror(p, p + Vec3::X * (2.1 + (j % 4) as f32 * 0.41), 0.065, 0., 4);
    }
    for (x, z) in [(-0.94, 0.42), (1.29, -0.34)] {
        let tip = vec3(x + 0.21, 1.18, z);
        b.f(0x60402f).ror(vec3(x, 0.73, 0.), tip, 0.135, 0.074, 5);
        b.f(0xe4b67a).ror(tip, tip + vec3(0.035, 0.07, 0.), 0.071, 0., 4);
    }
    for j in 0..3 {
        b.f(0xd19661).klot(vec3(0.38 + j as f32 * 0.21, 0.6 + j as f32 * 0.09, 0.43),
            vec3(0.19, 0.045, 0.15), 0, 0.15);
    }
}

pub(super) fn alder(b: &mut B, near: bool) {
    let fork = vec3(0.14, 2.42, -0.09);
    b.f(0xcab697).ror(-Vec3::Y * 0.23, fork, 0.37, 0.23, if near { 8 } else { 4 });
    b.f(0xb3987e).ror(fork, vec3(-0.34, 4.78, 0.07), 0.235, 0.09, if near { 6 } else { 3 });
    if near {
        // Short lenticels break up the pale trunk on both sides.
        for j in 0..9 {
            let t = 0.12 + j as f32 * 0.094;
            let d = radial(j as f32 * 2.4);
            let across = d.cross(Vec3::Y);
            let p = fork * t + d * (0.335 - 0.13 * t);
            b.f(0x695343).ror(p - across * 0.13, p + across * 0.13, 0.025, 0.009, 3);
        }
    }
    b.ton = 0.11;
    for (j, (x, y, z, r, tint)) in [
        (-0.38, 5.26, 0.03, 1.85, 0xf1ba38),
        (1.36, 4.08, 0.52, 1.46, 0xd99122),
        (-1.51, 4.18, -0.42, 1.36, 0xc87c2c),
        (0.39, 3.94, -1.43, 1.24, 0xe9a332),
        (-0.34, 4.32, 1.39, 1.17, 0xe2a831),
        (0.54, 5.82, -0.51, 1.12, 0xffd75a),
        (-1.32, 5.29, 0.93, 0.88, 0xf5c54c),
    ].into_iter().take(if near { 7 } else { 3 }).enumerate() {
        let c = vec3(x, y, z);
        if near && (1..=4).contains(&j) {
            b.f(0xa1866c).ror(fork, c, 0.145, 0.046, 5);
        }
        b.f(tint).mask(BLAD).klot(c, vec3(r, 0.84 * r, r), 0, 0.14);
    }
}

pub(super) fn fir(b: &mut B, near: bool) {
    b.f(0x4e3632).kon(-Vec3::Y * 0.25, 0.34, 0.11, 6.1, if near { 7 } else { 4 });
    // Interleaved drooping tips with dark undersides, turning between whorls.
    let n = if near { 16 } else { 8 };
    for (j, (y, r, h, green)) in [
        (1.52, 2.09, 2.68, 0x204739),
        (2.61, 1.79, 2.52, 0x265647),
        (3.85, 1.39, 2.28, 0x2d6554),
        (5.01, 1.04, 2.16, 0x32715a),
        (6.15, 0.69, 1.95, 0x498164),
    ].into_iter().enumerate() {
        if !near && (j == 1 || j == 3) { continue; }
        let rim = |i: usize| {
            let a = (i % n) as f32 * TAU / n as f32 + 0.91 * j as f32;
            let tip = i % 2 == 0;
            let reach = if tip { 1. + 0.09 * (3. * a).sin() } else { 0.62 };
            radial(a) * r * reach + Vec3::Y * (y - if tip { 0.23 * r } else { 0. })
        };
        let crown = Vec3::Y * (y + h + if !near && j < 4 { 0.55 } else { 0. });
        let underside = Vec3::Y * (y + 0.38);
        for i in 0..n {
            let (a, c) = (rim(i), rim(i + 1));
            b.f(green).mask(BLAD).tri(crown, a, c);
            b.f(0x183831).mask(BLAD).tri(underside, c, a);
        }
    }
}

pub(super) fn rush(b: &mut B, near: bool) {
    for j in 0..if near { 13 } else { 6 } {
        let d = radial(j as f32 * 2.4);
        let side = d.cross(Vec3::Y) * 0.057;
        let foot = d * (0.12 + (j % 4) as f32 * 0.083);
        let h = 0.79 + (j % 5) as f32 * 0.123;
        let bend = foot + d * 0.18 + Vec3::Y * (0.74 * h);
        let tip = foot + d * 0.48 + Vec3::Y * h;
        b.f([0x587043, 0x7d913f, 0x9ca454][j % 3]).mask(BLAD);
        b.duk(foot - side, foot + side, bend + side * 0.56, bend - side * 0.56);
        b.tri(bend - side * 0.56, bend + side * 0.56, tip);
        b.tri(bend + side * 0.56, bend - side * 0.56, tip);
        if j == 0 || (near && j < 4) {
            let neck = foot + Vec3::Y * (h + 0.36) + d * 0.13;
            b.f(0xa6a558).mask(BLAD).ror(foot, neck, 0.022, 0.014, 3);
            b.f(0x85482d).mask(BLAD).ror(neck, neck + Vec3::Y * 0.27, 0.057, 0.046, 4);
        }
    }
}

pub(super) fn litter(b: &mut B, near: bool) {
    for j in 0..if near { 15 } else { 5 } {
        let a = 2.4 * j as f32;
        let c = radial(a) * (0.16 + 0.055 * j as f32) + Vec3::Y * (0.17 + 0.008 * a.sin());
        let d = radial(1.63 * a + 0.54);
        let side = d.cross(Vec3::Y) * 0.072;
        let vein = d * (0.11 + 0.016 * (j % 4) as f32);
        let tail = c - vein;
        let tip = c + vein + Vec3::Y * 0.036;
        b.f([0xe3a030, 0xb24923, 0xdb6d27, 0x994827, 0xf6b448][j % 5]);
        b.tri(tail, c + side, tip);
        b.tri(tail, tip, c - side);
    }
    if near {
        let fork = vec3(0.13, 0.18, 0.1);
        b.f(0x75462f).ror(vec3(-0.49, 0.169, -0.18), fork, 0.025, 0.018, 3)
            .ror(fork, vec3(0.42, 0.185, 0.39), 0.019, 0., 3)
            .ror(fork, vec3(0.54, 0.176, 0.06), 0.015, 0., 3);
    }
}

#[test]
fn forest_meshes_stay_light_and_keep_their_silhouettes() {
    use karna::varld::Objekt::*;
    for (sort, budget) in [(Alder, 400), (Fir, 200), (Windfall, 400), (Stubbe, 160), (Rush, 200), (Litter, 60)] {
        let far = super::objekt(sort, 0);
        let close = super::objekt(sort, 1);
        assert!(far.p.len() < close.p.len() && far.p.len() <= 300, "{sort:?}");
        assert!(close.p.len() <= budget * 3, "{sort:?}");
        for mesh in [&far, &close] {
            assert!(!mesh.tom() && mesh.p.iter().all(|p| p.is_finite()));
            assert!(mesh.n.iter().all(|v| v.is_normalized()));
            if sort == Windfall {
                for x in [-2.45, 2.45] {
                    assert!(mesh.p.iter().any(|p| p.distance(vec3(x, 0.53, 0.)) < 0.001));
                }
            }
            if sort == Litter {
                assert!(mesh.n[..30].iter().all(|n| n.y > 0.));
                assert!(mesh.p.iter().all(|p| (0.14..0.23).contains(&p.y)));
            }
        }
    }
}
