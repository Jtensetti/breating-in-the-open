//! Living outlines shared by every wood: one bent leaf, one drooping bough and
//! the twigs of a tree that lost most of its crown. Leaves have one side here.
//! tree.gdshader draws both, and cuts needles and leaves out of the larger sheets.
use crate::bygg::{B, BLAD, FRAY, NEEDLE, rgb};
use karna::brus::{hash, lerp};
use karna::{Vec3, vec3};
use std::f32::consts::TAU;

const Y: Vec3 = Vec3::Y;
const TURN: f32 = 2.399963;

/// One triangle with a tone in each corner.
fn toned(b: &mut B, [(p, u), (q, v), (r, w)]: [(Vec3, [f32; 3]); 3]) {
    let from = b.nat.p.len();
    b.tri(p, q, r);
    // `tri` turns the order round for the renderer.
    for (f, c) in b.nat.f[from..].iter_mut().zip([u, w, v]) { f[..3].copy_from_slice(&c); }
}
fn shade(c: [f32; 3], k: f32) -> [f32; 3] { c.map(|v| (v * k).min(1.)) }
fn mix(a: [f32; 3], b: [f32; 3], t: f32) -> [f32; 3] { std::array::from_fn(|i| lerp(a[i], b[i], t)) }

/// The same, but the corners marked true dissolve into single leaves or needles.
fn frayed(b: &mut B, t: [(Vec3, [f32; 3]); 3], open: [bool; 3]) {
    let from = b.nat.p.len();
    toned(b, t);
    for (uv, k) in b.nat.uv[from..].iter_mut().zip([0, 2, 1]) { if open[k] { uv[1] += FRAY; } }
}

/// A leaf or petal with a round belly and a bent tip, dark at the stalk. Four
/// triangles, and normals that lean in from both edges, so it looks cupped.
pub(super) fn leaf(b: &mut B, a: Vec3, z: Vec3, side: Vec3) {
    let c = b.farg;
    let lift = Y * (side.length() * 0.42);
    let (p, q) = (a.lerp(z, 0.30) + lift * 0.8, a.lerp(z, 0.68) + lift);
    let rows = [(p - side * 0.82, p + side * 0.82), (q - side * 0.66, q + side * 0.66)];
    let (dark, mid, pale, tip) = (shade(c, 0.70), shade(c, 0.92), shade(c, 1.04), shade(c, 1.14));
    let from = b.nat.p.len();
    let (l, r) = ((rows[0].0, mid), (rows[0].1, mid));
    let (m, s) = ((rows[1].0, pale), (rows[1].1, pale));
    toned(b, [(a, dark), r, l]);
    toned(b, [l, r, s]);
    toned(b, [l, s, m]);
    toned(b, [m, s, (z, tip)]);
    let across = b.m.v(side).normalize_or_zero();
    for i in from..b.nat.p.len() {
        let over = (b.nat.p[i] - b.m.p(a)).dot(across) / side.length().max(1e-4);
        b.nat.n[i] = (b.nat.n[i] - across * (0.45 * over)).normalize_or(Y);
    }
}

/// A conifer's bough. It leaves the trunk, sags under its own needles and lifts
/// its tip again. `fine` bends it in one more place.
fn bough(b: &mut B, root: Vec3, out: Vec3, len: f32, droop: f32, wide: f32, green: [u32; 2], fine: bool) {
    let across = out.cross(Y);
    let (dark, pale) = (rgb(green[0]), rgb(green[1]));
    let spine = |t: f32| root + out * (len * t) + Y * (len * (0.10 * t - droop * t * t + 0.16 * (t - 0.62).max(0.)));
    let hang = |t: f32, w: f32, s: f32| spine(t) + across * (s * w * wide * len) - Y * (0.30 * w * wide * len) - out * (0.07 * len);
    let tone = |t: f32, edge: bool| shade(mix(dark, pale, if edge { 0.35 + 0.65 * t } else { 0.55 * t }), if edge { 0.92 } else { 0.72 + 0.34 * t });
    b.mask(NEEDLE);
    let stops: &[(f32, f32)] = if fine { &[(0.34, 1.), (0.70, 0.72)] } else { &[(0.44, 1.)] };
    for s in [-1., 1.] {
        let face = |b: &mut B, t: [(Vec3, [f32; 3]); 3], o: [bool; 3]| if s > 0. { frayed(b, t, o) } else { frayed(b, [t[0], t[2], t[1]], [o[0], o[2], o[1]]) };
        let mut last = (spine(0.), tone(0., false));
        let mut rim = None;
        for &(t, w) in stops {
            let (c, e) = ((spine(t), tone(t, false)), (hang(t, w, s), tone(t, true)));
            face(b, [last, c, e], [false, false, true]);
            if let Some(rim) = rim { face(b, [last, e, rim], [false, true, true]); }
            (last, rim) = (c, Some(e));
        }
        face(b, [last, (spine(1.), tone(1., true)), rim.unwrap()], [false, true, true]);
    }
}

/// Whorl over whorl of boughs, no two alike, from the skirt to the leader.
/// `height` counts from the ground and `low` is where the skirt begins.
pub(super) fn spruce(b: &mut B, (low, height): (f32, f32), reach: f32, (whorls, boughs): (usize, usize), green: [u32; 2], salt: i32, fine: bool) {
    // Old needles round the trunk, so no sky shows between the whorls.
    b.f(green[0]).mask(NEEDLE).ror(Y * (low + 0.3), Y * (height - 0.6), reach * 0.40, 0., 5);
    let mut turn = 0.;
    for j in 0..whorls {
        let t = j as f32 / (whorls - 1).max(1) as f32;
        // Lower whorls stand further apart than the ones near the leader.
        let y = low + (height - low - 0.5) * (1. - (1. - t).powf(1.25));
        let n = ((boughs as f32 * (1. - 0.45 * t)).round() as usize).max(4);
        for k in 0..n {
            let (u, v) = (hash(salt + k as i32, j as i32), hash(j as i32 * 7 + 3, salt + k as i32 * 5));
            let a = turn + (k as f32 + 0.5 * (u - 0.5)) * TAU / n as f32;
            let out = vec3(a.cos(), 0., a.sin());
            // Now and then one broke off in a storm.
            let len = reach * (1. - 0.84 * t) * (0.84 + 0.38 * u) * if v > 0.93 { 0.55 } else { 1. };
            bough(b, out * 0.04 + Y * (y + 0.24 * (v - 0.5)), out, len, 0.56 - 0.36 * t + 0.20 * v, 0.50 + 0.10 * v, green, fine);
        }
        turn += TURN * 0.5;
    }
    // The leader, three narrow blades.
    for k in 0..3 {
        let out = vec3((k as f32 * 2.094).cos(), 0., (k as f32 * 2.094).sin());
        let c = (rgb(green[1]), shade(rgb(green[1]), 1.15));
        b.mask(NEEDLE);
        toned(b, [(Y * (height - 0.9) + out * 0.24, c.0), (Y * height, c.1), (Y * (height - 0.8) + out.cross(Y) * 0.2, c.0)]);
    }
}

/// Sprays of leaves that root inside a mass and end in the open. They fray at
/// the tip, so a crown has leaves for an outline and not the edge of a face.
pub(super) fn tufts(b: &mut B, at: Vec3, half: Vec3, tone: [u32; 2], n: usize, salt: i32) {
    for i in 0..n {
        let roll = |k: i32| hash(salt + k * 53, i as i32 * 29 + k);
        let y = 0.94 - 1.45 * (i as f32 + 0.5) / n as f32;
        let a = i as f32 * TURN + salt as f32;
        let out = vec3(a.cos() * (1. - y * y).sqrt(), y, a.sin() * (1. - y * y).sqrt());
        let (u, v) = out.any_orthonormal_pair();
        let spin = roll(1) * TAU;
        let across = u * spin.cos() + v * spin.sin();
        let (wide, far) = (0.46 + 0.26 * roll(2), 1.16 + 0.26 * roll(3));
        let c = rgb(tone[(y + 0.5 * roll(4) > 0.35) as usize]);
        let tip = out * far + Y * (0.12 * (roll(5) - 0.6));
        b.mask(BLAD);
        frayed(b, [out * 0.42, tip - across * wide, tip + across * wide].map(|p| (at + p * half, c)), [false, true, true]);
    }
}

/// A loose cloud of leaves. `n` sprays break its outline.
pub(super) fn wisp(b: &mut B, at: Vec3, half: Vec3, tone: [u32; 2], salt: i32, n: usize) {
    b.f(tone[0]).mask(BLAD).ton = 0.14;
    let core = half * if n > 0 { 0.58 } else { 1. };
    b.sphere(0, &|q| at + q * core * (0.82 + 0.5 * hash((q.x * 40.).round() as i32 + salt, (q.y * 40.).round() as i32 * 131 + (q.z * 40.).round() as i32)));
    tufts(b, at, half, tone, n, salt);
    b.ton = 0.06;
}

/// An old tree the ash or the salt has thinned. Bent limbs fork twice and carry
/// what leaves they have left at the ends.
pub(super) fn thinned(b: &mut B, bark: u32, leaves: [u32; 3], near: bool) {
    let (n, twig) = if near { (7, 4) } else { (4, 3) };
    let bends = [(-Y * 0.3, 0.36), (vec3(0.10, 0.9, 0.04), 0.27), (vec3(0.27, 2.0, 0.12), 0.22), (vec3(0.12, 3.1, 0.24), 0.14), (vec3(-0.16, 4.1, 0.3), 0.06)];
    b.f(bark);
    for w in bends.windows(2) { b.ror(w[0].0, w[1].0, w[0].1, w[1].1, n); }
    for j in 0..6 {
        let roll = |k: i32| hash(31 * j as i32 + k, 17);
        let a = j as f32 * TURN + 0.5;
        let out = vec3(a.cos(), 0., a.sin());
        let t = 1.55 + 0.42 * j as f32;
        let root = Y * t + vec3(0.2, 0., 0.13);
        let long = 1.5 - 0.13 * j as f32 + 0.3 * roll(1);
        let elbow = root + out * (long * 0.48) + Y * (0.22 + 0.2 * roll(2)) + out.cross(Y) * (0.25 * (roll(3) - 0.5));
        let end = elbow + out * (long * 0.42) + Y * (0.55 + 0.35 * roll(4));
        b.f(bark).ror(root, elbow, 0.12 - 0.01 * j as f32, 0.07, twig).ror(elbow, end, 0.07, 0., twig);
        if near {
            for s in [-1., 1.] {
                let from = elbow.lerp(end, 0.35 + 0.15 * s);
                let tip = from + out * 0.34 + out.cross(Y) * (s * (0.42 + 0.2 * roll(5))) + Y * (0.26 + 0.3 * roll(6));
                b.ror(from, tip, 0.038, 0., 3);
            }
        }
        if near || j % 2 == 0 {
            let size = (0.62 + 0.26 * roll(7)) * if near { 1. } else { 1.35 };
            wisp(b, end - out * 0.12, vec3(1.05, 0.55, 1.) * size, [leaves[j % 3], leaves[(j + 1) % 3]], j as i32 * 9, if near { 11 } else { 0 });
        }
    }
    wisp(b, bends[4].0, vec3(0.85, 0.55, 0.85), [leaves[1], leaves[2]], 77, if near { 9 } else { 0 });
}

#[test]
fn a_spruce_has_separate_boughs_and_a_leaf_stays_on_its_stalk() {
    let mut b = B::ny();
    spruce(&mut b, (1., 6.), 2., (6, 8), [0x204739, 0x498164], 3, false);
    let skirt = b.nat.p.iter().filter(|p| p.y < 2.).map(|p| p.x.hypot(p.z)).fold(0., f32::max);
    let crown = b.nat.p.iter().filter(|p| p.y > 5.).map(|p| p.x.hypot(p.z)).fold(0., f32::max);
    assert!(skirt > 1.5 && crown < 0.8, "{skirt} {crown}");
    // A smooth cone has one length for all its boughs. A tree has none alike.
    let trunk = 3 * 10;
    let ends: Vec<f32> = b.nat.p[trunk..].chunks(12).take(8).map(|t| t.iter().map(|p| p.x.hypot(p.z)).fold(0., f32::max)).collect();
    let (lo, hi) = ends.iter().fold((9f32, 0f32), |(l, h), &v| (l.min(v), h.max(v)));
    assert!(hi - lo > 0.2, "{ends:?}");
    let mut b = B::ny();
    leaf(&mut b, Vec3::ZERO, vec3(1., 0., 0.), vec3(0., 0., 0.2));
    assert_eq!(b.nat.p.len(), 12);
    assert!(b.nat.p.contains(&Vec3::ZERO) && b.nat.n.iter().all(|n| n.y > 0.5), "{:?}", b.nat.n);
}
