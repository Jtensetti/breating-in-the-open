//! Sixteen working scenes that tell a traveller what an island lives by.
//! Every scene faces local +Z on ground y = 0. Its feet reach y = -0.48 so
//! they still meet the turf on a slope. Nothing passes 1.08 m sideways or
//! 0.68 m in depth. `height` gives the solid top for the matching collision.
mod dumpling;
mod hem;
mod reedwake;

use crate::bygg::{B, GLOD, M4};
use crate::kit::BRONS;
use karna::island_life::Scene;
use karna::{Vec3, vec3};
use std::f32::consts::{PI, TAU};

/// Woven surface in figur.gdshader that ignores the dye of the instance.
const CANVAS: f32 = 6.;
const FOOT: f32 = -0.48;

const OAK: u32 = 0x663827;
const DARK: u32 = 0x3b2430;
const PINE: u32 = 0xe0b27c;
const CREAM: u32 = 0xf3dfb6;
const SAND: u32 = 0xe3c48f;
const OCHRE: u32 = 0xc67d2c;
const ROPE: u32 = 0xd8b47a;
const COPPER: u32 = 0xc36a39;
const BRASS: u32 = 0xefb85b;
const PATINA: u32 = 0x63a490;
const IRON: u32 = 0x4b5266;
const LEAF: [u32; 3] = [0x4f8a4b, 0x6fa552, 0x3d7350];
const WATER: u32 = 0x8fd0da;

// Jack dyes the whole hawser before it leaves the green. Keep the
// blue on the actual uses, even for a traveller coming from Bowstring.
const HAWSER: u32 = 0x265cbc;
pub(super) fn build(b: &mut B, scene: Scene, accent: u32, island: usize) {
    let line = match island {
        93..=96 | 98 | 101 => HAWSER,
        _ => ROPE,
    };
    match scene {
        Scene::Sail if island == 1 => hem::build(b, accent),
        Scene::Sail => sail(b, accent),
        Scene::Signal => signal(b, accent),
        Scene::Orchard => orchard(b, accent),
        Scene::Forge => forge(b, accent),
        Scene::Stone if island == 23 => sawtooth(b, accent),
        Scene::Stone => stone(b, accent),
        Scene::Jar => jar(b, accent),
        Scene::Cloth if island == 12 => reedwake::build(b, accent),
        Scene::Cloth => cloth(b, accent),
        Scene::Pen => pen(b, accent),
        Scene::Cart => cart(b, accent),
        Scene::Glass => glass(b, accent),
        Scene::Post => letters(b, accent, line),
        Scene::Bake if island == 20 => dumpling::build(b, accent),
        Scene::Bake => bake(b, accent),
        Scene::Rope => rope(b, accent, line),
        Scene::Net => net(b, accent, line),
        Scene::Bell => bell(b, accent, line),
        Scene::Loom => loom(b, accent, line),
    }
}

fn metal(b: &mut B, colour: u32) -> &mut B {
    b.f(colour).mask(BRONS)
}

/// A square post from below the turf up to `top`, slightly tapered.
fn post(b: &mut B, x: f32, z: f32, r: f32, top: f32) {
    b.tapp(vec3(x, FOOT, z), (r, r), (r * 0.82, r * 0.82), top - FOOT);
}

/// A fan facing local +Z.
fn disc(b: &mut B, p: Vec3, r: f32, n: usize) {
    let rim = |k: usize| {
        let (y, x) = (TAU * (k % n) as f32 / n as f32).sin_cos();
        p + vec3(x * r, y * r, 0.)
    };
    for k in 0..n {
        b.tri(p, rim(k), rim(k + 1));
    }
}

fn around(p: Vec3, r: f32, k: usize, n: usize) -> Vec3 {
    let (x, z) = (TAU * (k % n) as f32 / n as f32).sin_cos();
    p + vec3(x * r, 0., z * r)
}

/// A fan facing up: water in a jar or soil in a pot.
fn pool(b: &mut B, p: Vec3, r: f32, n: usize) {
    for k in 0..n {
        b.tri(p, around(p, r, k, n), around(p, r, k + 1, n));
    }
}

/// Turn (radius, height) pairs around a vertical axis through `p`. A profile
/// that rises has its face outwards, one that falls has it inwards.
fn lathe(b: &mut B, p: Vec3, n: usize, profile: &[(f32, f32)]) {
    let q = |(r, y): (f32, f32), k: usize| around(p + Vec3::Y * y, r, k, n);
    for pair in profile.windows(2) {
        for k in 0..n {
            b.fyr(
                q(pair[0], k),
                q(pair[0], k + 1),
                q(pair[1], k + 1),
                q(pair[1], k),
            );
        }
    }
}

/// A flat cord visible from the front and the back.
fn strand(b: &mut B, from: Vec3, to: Vec3, half: f32) {
    let side = (to - from).cross(Vec3::Z).normalize_or_zero() * half;
    b.duk(from - side, from + side, to + side, to - side);
}

// A storm-torn sail laced into its mending frame. The patches bear the accent.
fn sail(b: &mut B, accent: u32) {
    let at = |i: usize, j: usize| {
        let (u, v) = (i as f32 / 5., j as f32 / 4.);
        let half = 0.68 - 0.1 * v;
        vec3(
            (u * 2. - 1.) * half,
            0.4 + 1.44 * v,
            0.02 + 0.2 * (PI * u).sin() * (PI * v).sin(),
        )
    };
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.84 * s, 0., 0.065, 2.08);
        b.ror(
            vec3(0.84 * s, 1.35, -0.03),
            vec3(0.84 * s, FOOT, -0.52),
            0.045,
            0.055,
            4,
        );
        metal(b, COPPER).kon(vec3(0.84 * s, 2.08, 0.), 0.095, 0.03, 0.1, 6);
    }
    b.f(OAK).lada(vec3(0., 1.98, 0.), 0.92, 0.05, 0.05);
    b.f(DARK).lada(vec3(0., 0.27, 0.), 0.86, 0.045, 0.045);
    for i in 0..5 {
        for j in 0..4 {
            let colour = match (i, j) {
                (1, 2) | (2, 2) | (3, 0) => accent,
                (3, 1) => OCHRE,
                (0, 0) | (4, 3) => SAND,
                _ => CREAM,
            };
            b.f(colour)
                .mask(CANVAS)
                .duk(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1));
        }
    }
    // Coarse stitches cross the edges of the largest patch.
    b.f(DARK);
    for (from, to, across) in [
        (at(1, 2), at(2, 2), Vec3::Y),
        (at(2, 2), at(3, 2), Vec3::Y),
        (at(1, 3), at(2, 3), Vec3::Y),
        (at(2, 3), at(3, 3), Vec3::Y),
        (at(1, 2), at(1, 3), Vec3::X),
        (at(3, 2), at(3, 3), Vec3::X),
    ] {
        let p = from.lerp(to, 0.5) + Vec3::Z * 0.012;
        b.ror(p - across * 0.055, p + across * 0.055, 0.016, 0.016, 3);
    }
    b.f(ROPE);
    for j in [0, 2, 4] {
        for (i, s) in [(0, -1.), (5, 1.)] {
            let p = at(i, j);
            strand(b, p, vec3(0.82 * s, p.y + 0.04, 0.03), 0.018);
        }
    }
    for i in 1..5 {
        let p = at(i, 4);
        strand(b, p, vec3(p.x + 0.05, 1.96, 0.05), 0.018);
        let p = at(i, 0);
        strand(b, p, vec3(p.x - 0.04, 0.28, 0.045), 0.018);
    }
}

// The oil can below the lamp shows what keeps it burning.
fn signal(b: &mut B, accent: u32) {
    let x = -0.28;
    b.f(OAK);
    post(b, x, 0., 0.09, 2.12);
    b.lada(vec3(0.06, 1.99, 0.), 0.46, 0.05, 0.05);
    b.ror(vec3(x, 1.55, 0.), vec3(0.14, 1.95, 0.), 0.04, 0.04, 4);
    b.f(DARK);
    for (dx, dz) in [(-0.46, 0.), (0.42, 0.), (0., -0.44), (0., 0.42)] {
        b.ror(
            vec3(x, 0.5, 0.),
            vec3(x + dx, FOOT + 0.05, dz),
            0.05,
            0.06,
            4,
        );
    }
    metal(b, BRASS).kon(vec3(x, 2.12, 0.), 0.12, 0.02, 0.1, 6);
    metal(b, COPPER).kon(vec3(x, 1.02, 0.), 0.125, 0.12, 0.12, 6);
    // Two code flags. The lower one has frayed to a point.
    b.hung(|b| { b.f(accent).mask(CANVAS).duk(
        vec3(x - 0.07, 1.88, 0.02),
        vec3(x - 0.62, 1.82, 0.1),
        vec3(x - 0.58, 1.5, 0.08),
        vec3(x - 0.07, 1.54, 0.02),
    ); });
    b.hung(|b| { b.f(CREAM).mask(CANVAS).duk(
        vec3(x - 0.07, 1.46, 0.02),
        vec3(x - 0.42, 1.44, 0.09),
        vec3(x - 0.55, 1.23, 0.1),
        vec3(x - 0.07, 1.18, 0.02),
    ); });
    // Lantern with a glowing core, brass cage and a weathered hood.
    let lamp = vec3(0.32, 0., 0.);
    metal(b, BRASS)
        .hjul(lamp + Vec3::Y * 1.9, 0.075, 0.025, 0.018, 6)
        .kon(lamp + Vec3::Y * 1.02, 0.06, 0.24, 0.1, 8)
        .kon(lamp + Vec3::Y * 1.12, 0.27, 0.27, 0.07, 8)
        .kon(lamp + Vec3::Y * 1.58, 0.32, 0.05, 0.26, 8);
    b.f(0xffd071)
        .mask(GLOD)
        .kon(lamp + Vec3::Y * 1.18, 0.18, 0.18, 0.41, 8);
    metal(b, COPPER);
    for k in 0..4 {
        let low = around(lamp + Vec3::Y * 1.17, 0.235, 2 * k + 1, 8);
        b.ror(low, low + Vec3::Y * 0.43, 0.02, 0.02, 4);
    }
    // Oil can on a flat stone.
    b.f(0x8c8791).kon(vec3(0.5, FOOT, 0.2), 0.27, 0.22, 0.56, 6);
    metal(b, COPPER)
        .kon(vec3(0.5, 0.08, 0.2), 0.15, 0.13, 0.2, 8)
        .kon(vec3(0.5, 0.28, 0.2), 0.13, 0.04, 0.1, 8)
        .ror(vec3(0.6, 0.18, 0.22), vec3(0.79, 0.4, 0.26), 0.03, 0.016, 4);
}

// A picked basket beside the young tree that will replace an old one.
fn orchard(b: &mut B, accent: u32) {
    let c = vec3(-0.38, 0.2, 0.06);
    for (x, z) in [(-0.72, -0.2), (-0.04, -0.2), (-0.72, 0.32), (-0.04, 0.32)] {
        b.f(DARK);
        post(b, x, z, 0.045, 0.15);
    }
    b.f(OAK).lada(vec3(c.x, 0.17, c.z), 0.42, 0.035, 0.33);
    b.f(SAND).kon(c, 0.26, 0.36, 0.4, 8);
    b.f(OCHRE).kon(c + Vec3::Y * 0.13, 0.31, 0.325, 0.055, 8);
    b.f(OAK).kon(c + Vec3::Y * 0.36, 0.385, 0.385, 0.06, 8);
    let hoop = |k: usize| {
        let a = PI * k as f32 / 5.;
        c + vec3(-0.35 * a.cos(), 0.4 + 0.42 * a.sin(), 0.)
    };
    for k in 0..5 {
        b.ror(hoop(k), hoop(k + 1), 0.028, 0.028, 3);
    }
    for k in 0..6 {
        b.f(accent).klot(
            around(c + Vec3::Y * 0.46, 0.22, k, 6),
            Vec3::splat(0.13),
            0,
            0.,
        );
    }
    for (x, z) in [(-0.07, 0.05), (0.08, -0.04)] {
        b.klot(c + vec3(x, 0.55, z), Vec3::splat(0.125), 0, 0.);
    }
    b.f(LEAF[1]).duk(
        c + vec3(0.05, 0.6, 0.14),
        c + vec3(0.17, 0.57, 0.16),
        c + vec3(0.25, 0.6, 0.27),
        c + vec3(0.11, 0.6, 0.24),
    );
    let pot = vec3(0.5, 0., 0.);
    metal(b, COPPER)
        .kon(pot + Vec3::Y * FOOT, 0.2, 0.26, 0.8, 8)
        .kon(pot + Vec3::Y * 0.28, 0.3, 0.3, 0.08, 8);
    b.f(DARK);
    pool(b, pot + Vec3::Y * 0.367, 0.25, 8);
    let fork = pot + vec3(-0.03, 1.05, 0.02);
    b.f(OAK)
        .ror(pot + Vec3::Y * 0.34, fork, 0.05, 0.035, 5)
        .ror(fork, pot + vec3(0.02, 1.6, 0.), 0.035, 0.02, 4)
        .ror(fork, pot + vec3(-0.22, 1.3, 0.05), 0.028, 0.016, 4)
        .ror(fork, pot + vec3(0.24, 1.28, 0.), 0.028, 0.016, 4);
    for (i, (p, r)) in [
        (vec3(0.02, 1.62, 0.), 0.27),
        (vec3(-0.23, 1.36, 0.05), 0.23),
        (vec3(0.25, 1.33, -0.02), 0.22),
    ]
    .into_iter()
    .enumerate()
    {
        b.f(LEAF[i]).klot(pot + p, Vec3::splat(r), 0, 0.);
    }
    for p in [vec3(-0.2, 1.27, 0.24), vec3(0.14, 1.48, 0.22)] {
        b.f(accent).klot(pot + p, Vec3::splat(0.075), 0, 0.);
    }
    // Stake and soft tie.
    b.f(PINE).ror(
        pot + vec3(0.13, 0.3, -0.08),
        pot + vec3(0.09, 1.2, -0.06),
        0.022,
        0.022,
        4,
    );
    b.f(accent)
        .lada(pot + vec3(0.035, 0.86, -0.02), 0.1, 0.03, 0.065);
}

// Coals heat the bar, the anvil bears it and the tongs hold its cool end.
fn forge(b: &mut B, accent: u32) {
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.76 * s, -0.4, 0.055, 1.46);
    }
    b.f(OAK).lada(vec3(0., 1.35, -0.4), 0.86, 0.045, 0.045);
    // A scorched leather apron in the smith's own colour.
    b.f(accent).mask(CANVAS).duk(
        vec3(-0.66, 0.55, -0.31),
        vec3(-0.16, 0.5, -0.31),
        vec3(-0.22, 1.08, -0.34),
        vec3(-0.6, 1.08, -0.34),
    );
    b.duk(
        vec3(-0.53, 1.08, -0.34),
        vec3(-0.29, 1.08, -0.34),
        vec3(-0.32, 1.37, -0.345),
        vec3(-0.5, 1.37, -0.345),
    );
    b.f(DARK).tri(
        vec3(-0.3, 0.512, -0.295),
        vec3(-0.17, 0.5, -0.295),
        vec3(-0.21, 0.67, -0.298),
    );
    tongs(b, vec3(0.22, 1.33, -0.31), vec3(0.22, 0.72, -0.31));
    metal(b, COPPER).lada(vec3(0.58, 0.82, -0.33), 0.12, 0.065, 0.065);
    b.f(PINE).ror(
        vec3(0.58, 0.8, -0.33),
        vec3(0.58, 1.33, -0.33),
        0.024,
        0.024,
        4,
    );

    let x = -0.22;
    b.f(OAK).kon(vec3(x, FOOT, 0.1), 0.34, 0.28, 0.94, 8);
    metal(b, COPPER).kon(vec3(x, 0.24, 0.1), 0.315, 0.31, 0.08, 8);
    metal(b, IRON)
        .tapp(vec3(x, 0.46, 0.1), (0.25, 0.17), (0.15, 0.1), 0.1)
        .tapp(vec3(x, 0.56, 0.1), (0.12, 0.08), (0.2, 0.11), 0.12)
        .lada(vec3(x, 0.76, 0.1), 0.28, 0.085, 0.13)
        .ror(
            vec3(x - 0.27, 0.77, 0.1),
            vec3(x - 0.62, 0.81, 0.1),
            0.085,
            0.015,
            6,
        );
    // Hammering keeps the face bright.
    metal(b, 0xa9b3bd).lada(vec3(x, 0.849, 0.1), 0.25, 0.008, 0.11);
    b.f(0xff8a2e)
        .mask(GLOD)
        .lada(vec3(x + 0.03, 0.885, 0.12), 0.16, 0.03, 0.035);
    b.f(0xb5402a)
        .lada(vec3(x + 0.25, 0.885, 0.12), 0.07, 0.029, 0.034);
    tongs(b, vec3(0.62, 0.98, 0.3), vec3(x + 0.27, 0.89, 0.125));

    let pan = vec3(0.56, 0., 0.08);
    metal(b, IRON);
    for k in 0..3 {
        b.ror(
            around(pan + Vec3::Y * 0.38, 0.17, k, 3),
            around(pan + Vec3::Y * FOOT, 0.25, k, 3),
            0.028,
            0.028,
            4,
        );
    }
    b.kon(pan + Vec3::Y * 0.34, 0.16, 0.29, 0.17, 8);
    for k in 0..4 {
        if k % 2 == 0 {
            b.f(0xff6a22).mask(GLOD);
        } else {
            b.f(DARK);
        }
        b.klot(
            around(pan + Vec3::Y * 0.52, 0.13, k, 4),
            vec3(0.14, 0.08, 0.14),
            0,
            0.12,
        );
    }
}

/// Two crossed legs from the grips to the jaws, with a copper rivet.
fn tongs(b: &mut B, grip: Vec3, jaw: Vec3) {
    let along = (jaw - grip).normalize_or(Vec3::X);
    let side = along.cross(Vec3::Z).normalize_or(Vec3::X);
    metal(b, IRON);
    for s in [-1., 1.] {
        b.ror(
            grip + side * 0.075 * s,
            jaw - side * 0.035 * s,
            0.018,
            0.018,
            4,
        );
    }
    metal(b, COPPER).klot(grip.lerp(jaw, 0.68), Vec3::splat(0.038), 0, 0.);
}

// The unused bridge blocks still bear the three cuts of the quarry.
// A worn crosscut saw, its fifth tooth broken, fits between the stacks.
fn sawtooth(b: &mut B, accent: u32) {
    for side in [-1., 1.] {
        for row in 0..4 {
            let foot = vec3(
                side * (0.53 - 0.02 * row as f32),
                -0.46 + row as f32 * 0.46,
                0.,
            );
            let shade = [0x997c73, 0xd7b690, 0xc69573, 0xe6c79c][row];
            let w = 0.415 - 0.016 * row as f32;
            b.f(shade).tapp(foot, (w, 0.47), (w - 0.03, 0.435), 0.46);
            for j in -1..=1 {
                let v = foot + vec3(0.097 * j as f32, 0.31, 0.45);
                b.f(0x743c35).lada(v, 0.022, 0.119, 0.013);
            }
        }
        // The jaws sit flush on the two stacks and retain the handle.
        b.f(OAK)
            .lada(vec3(0., 1.425, side * 0.278), 0.65, 0.045, 0.049);
        let grip = vec3(0., 1.475, side * 0.205);
        b.f(accent).lada(grip, 0.064, 0.162, 0.048);
        metal(b, BRASS).lada(grip, 0.071, 0.046, 0.056);
    }
    b.f(DARK).lada(vec3(0., 1.713, 0.), 0.07, 0.087, 0.39);
    metal(b, IRON).lada(vec3(0., 0.679, 0.), 0.038, 0.688, 0.17);
    for j in 0..11 {
        if j == 4 {
            continue;
        }
        let a = vec3(-0.032, 0.136 + j as f32 * 0.11, 0.167);
        let edge = a + vec3(0., -0.019, 0.103);
        let tip = a + Vec3::Y * 0.093;
        let width = Vec3::X * 0.064;
        metal(b, 0xbdc7cb).tri(a, edge, tip);
        b.tri(tip + width, edge + width, a + width);
        b.fyr(edge, edge + width, tip + width, tip);
        b.fyr(a, a + width, edge + width, edge);
    }
}

// Two stacks share one capstone. Daylight and a copper token fill the gap.
fn stone(b: &mut B, accent: u32) {
    for (i, (p, r, parts)) in [
        (vec3(-0.51, -0.12, 0.), vec3(0.4, 0.38, 0.4), 1),
        (vec3(-0.5, 0.42, 0.02), vec3(0.34, 0.31, 0.35), 0),
        (vec3(-0.46, 0.85, 0.), vec3(0.3, 0.29, 0.3), 0),
        (vec3(0.52, -0.12, 0.02), vec3(0.43, 0.46, 0.43), 0),
        (vec3(0.49, 0.44, -0.02), vec3(0.32, 0.31, 0.33), 0),
        (vec3(0.5, 0.86, 0.), vec3(0.33, 0.29, 0.31), 0),
        (vec3(0., 1.2, 0.), vec3(0.83, 0.17, 0.33), 1),
        (vec3(0.1, 1.45, 0.), vec3(0.32, 0.17, 0.23), 0),
        (vec3(-0.02, -0.02, 0.38), vec3(0.17, 0.12, 0.14), 0),
    ]
    .into_iter()
    .enumerate()
    {
        b.f([0xaaa39d, 0x8d8a92, 0xc3b59f, 0x9a908e][i % 4])
            .klot(p, r, parts, 0.07);
    }
    b.f(accent)
        .klot(vec3(0.08, 1.68, 0.), vec3(0.18, 0.14, 0.15), 0, 0.);
    // Lichen marks the weather side.
    b.f(PATINA)
        .klot(vec3(-0.6, 0.56, 0.25), vec3(0.12, 0.09, 0.07), 0, 0.)
        .klot(vec3(0.63, 0.98, 0.21), vec3(0.11, 0.06, 0.07), 0, 0.);
    // Local z runs along the capstone, so this ring wraps around it.
    b.med(
        M4 {
            x: Vec3::Z * -0.375,
            y: Vec3::Y * 0.2,
            z: Vec3::X,
            o: vec3(-0.02, 1.2, 0.),
        },
        |b| {
            b.f(accent).hjul(Vec3::ZERO, 1., 0.12, 0.05, 10);
        },
    );
    b.f(ROPE).ror(
        vec3(-0.02, 1.08, 0.),
        vec3(-0.02, 0.77, 0.),
        0.014,
        0.014,
        3,
    );
    metal(b, COPPER).hjul(vec3(-0.02, 0.67, 0.), 0.11, 0.05, 0.02, 8);
}

// Copper has closed the crack in the tall jar. Both jars hold rainwater.
fn jar(b: &mut B, accent: u32) {
    let tall = vec3(-0.42, 0.14, -0.04);
    let small = vec3(0.24, 0.1, -0.16);
    b.f(0x8c8791)
        .kon(vec3(tall.x, FOOT, tall.z), 0.4, 0.34, 0.62, 8);
    b.f(0xa69c98)
        .kon(vec3(small.x, FOOT, small.z), 0.33, 0.27, 0.58, 7);
    const BODY: [(f32, f32); 4] = [(0.2, 0.), (0.35, 0.25), (0.39, 0.5), (0.35, 0.64)];
    const NECK: [(f32, f32); 4] = [(0.29, 0.75), (0.19, 0.89), (0.25, 1.04), (0.19, 1.03)];
    b.f(0xb8623f);
    lathe(b, tall, 8, &BODY);
    b.f(accent);
    lathe(b, tall, 8, &[BODY[3], NECK[0]]);
    b.f(CREAM);
    lathe(b, tall, 8, &NECK);
    b.f(DARK);
    lathe(b, tall, 8, &[NECK[3], (0.16, 0.9)]);
    b.f(WATER);
    pool(b, tall + Vec3::Y * 0.96, 0.18, 8);
    metal(b, BRASS);
    let front = |(r, y): (f32, f32)| tall + vec3(0., y, r);
    for pair in [[BODY[1], BODY[2]], [BODY[2], BODY[3]], [BODY[3], NECK[0]]] {
        b.ror(front(pair[0]), front(pair[1]), 0.018, 0.018, 3);
    }
    let branch = front(BODY[2]);
    b.ror(
        branch,
        around(tall + Vec3::Y * 0.4, 0.374, 1, 8),
        0.014,
        0.008,
        3,
    );

    b.f(CREAM);
    lathe(b, small, 8, &[(0.16, 0.), (0.27, 0.2), (0.26, 0.36)]);
    b.f(accent);
    lathe(b, small, 8, &[(0.26, 0.36), (0.18, 0.5)]);
    b.f(0xb8623f);
    lathe(
        b,
        small,
        8,
        &[(0.18, 0.5), (0.23, 0.58), (0.17, 0.57), (0.16, 0.46)],
    );
    b.f(WATER);
    pool(b, small + Vec3::Y * 0.52, 0.17, 8);

    // Bowl on an oak stump, with the dipper left in it.
    let bowl = vec3(0.6, 0.24, 0.24);
    b.f(OAK).kon(vec3(bowl.x, FOOT, bowl.z), 0.25, 0.2, 0.72, 7);
    metal(b, COPPER);
    lathe(
        b,
        bowl,
        8,
        &[
            (0.1, 0.),
            (0.23, 0.09),
            (0.29, 0.2),
            (0.26, 0.2),
            (0.2, 0.09),
        ],
    );
    b.f(WATER);
    pool(b, bowl + Vec3::Y * 0.15, 0.235, 8);
    b.f(PINE).ror(
        bowl + vec3(-0.06, 0.13, 0.),
        bowl + vec3(0.24, 0.46, 0.04),
        0.022,
        0.018,
        4,
    );
}

// The rinsing tub catches the drips below the middle cloth.
fn cloth(b: &mut B, accent: u32) {
    let line = |x: f32| 1.72 + 0.1 * (x / 0.86).powi(2);
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.88 * s, 0., 0.06, 1.92);
        b.f(DARK);
        for z in [-0.48, 0.46] {
            b.ror(
                vec3(0.88 * s, 0.6, 0.),
                vec3(0.88 * s, FOOT + 0.04, z),
                0.04,
                0.05,
                4,
            );
        }
        metal(b, COPPER).lada(vec3(0.88 * s, 1.8, 0.), 0.065, 0.035, 0.065);
    }
    b.f(ROPE);
    for k in 0..6 {
        let (from, to) = (-0.86 + k as f32 * 0.2867, -0.86 + (k + 1) as f32 * 0.2867);
        strand(b, vec3(from, line(from), 0.), vec3(to, line(to), 0.), 0.018);
    }
    for (i, (x, long, main, stripe)) in [
        (-0.55, 1.12, accent, CREAM),
        (0., 0.86, CREAM, OCHRE),
        (0.54, 1.24, 0x397c86, accent),
    ]
    .into_iter()
    .enumerate()
    {
        let at = |u: usize, v: usize| {
            let (u, v) = (u as f32 / 3. - 0.5, v as f32 / 5.);
            let px = x + u * (0.46 - 0.05 * v);
            let wave = 0.075 * v * (u * 7. + i as f32 * 1.7 + v * 2.).sin();
            vec3(px, line(px) + 0.015 - long * v, 0.03 + wave)
        };
        for v in 0..5 {
            b.f(if v == 3 { stripe } else { main }).mask(CANVAS);
            for u in 0..3 {
                b.duk(at(u, v + 1), at(u + 1, v + 1), at(u + 1, v), at(u, v));
            }
        }
        for u in [0, 3] {
            let p = at(u, 0) + vec3(if u == 0 { 0.04 } else { -0.04 }, 0., 0.);
            b.f(PINE).lada(p, 0.02, 0.05, 0.03);
        }
    }
    metal(b, COPPER);
    lathe(
        b,
        vec3(0., 0., 0.06),
        8,
        &[
            (0.22, FOOT),
            (0.25, 0.),
            (0.32, 0.3),
            (0.28, 0.3),
            (0.25, 0.18),
        ],
    );
    metal(b, BRASS).kon(vec3(0., 0.08, 0.06), 0.285, 0.295, 0.05, 8);
    b.f(WATER);
    pool(b, vec3(0., 0.23, 0.06), 0.27, 8);
}

// Hay kept dry on sleepers, a filled trough and a blanket for a cold animal.
fn pen(b: &mut B, accent: u32) {
    b.f(OAK);
    for x in [-0.84, 0., 0.84] {
        post(b, x, -0.44, 0.055, 1.18);
    }
    for y in [0.62, 1.02] {
        b.f(PINE).lada(vec3(0., y, -0.38), 0.93, 0.05, 0.025);
    }
    b.f(DARK);
    for x in [-0.66, -0.2] {
        b.lada(vec3(x, -0.21, -0.08), 0.07, 0.27, 0.24);
    }
    for (p, turn) in [
        (vec3(-0.44, 0.24, -0.08), 0.),
        (vec3(-0.4, 0.6, -0.1), 0.12),
    ] {
        b.med(M4::flytt(p).mul(&M4::ry(turn)), |b| {
            b.f(0xe4b55b).lada(Vec3::ZERO, 0.41, 0.18, 0.23);
            for x in [-0.2, 0.2] {
                b.f(OAK).lada(vec3(x, 0., 0.), 0.022, 0.19, 0.24);
            }
            // Loose straw breaks the straight edges.
            b.f(0xf3d27f);
            for k in 0..5 {
                let x = -0.35 + 0.17 * k as f32;
                let y = -0.12 + 0.07 * (k * 2 % 5) as f32;
                b.tri(
                    vec3(x + 0.03, y, 0.232),
                    vec3(x - 0.03, y, 0.232),
                    vec3(x + 0.05, y - 0.13, 0.31),
                );
            }
        });
    }
    // The blanket folds over the upper rail.
    b.f(accent)
        .mask(CANVAS)
        .lada(vec3(0.42, 1.075, -0.38), 0.24, 0.02, 0.055)
        .lada(vec3(0.42, 0.79, -0.335), 0.24, 0.28, 0.014);
    b.f(CREAM)
        .mask(CANVAS)
        .lada(vec3(0.42, 0.64, -0.326), 0.241, 0.04, 0.014);
    // Trough.
    for x in [0.1, 0.8] {
        b.f(DARK);
        post(b, x, 0.12, 0.045, 0.3);
        post(b, x, 0.44, 0.045, 0.3);
        b.f(OAK)
            .tapp(vec3(x, 0.2, 0.28), (0.03, 0.16), (0.03, 0.25), 0.3);
    }
    b.f(OAK).lada(vec3(0.45, 0.22, 0.28), 0.36, 0.03, 0.15);
    for s in [-1., 1.] {
        b.med(
            M4::flytt(vec3(0.45, 0.35, 0.28 + 0.19 * s)).mul(&M4::rx(0.32 * s)),
            |b| {
                b.f(if s > 0. { PINE } else { OAK })
                    .lada(Vec3::ZERO, 0.39, 0.14, 0.022);
            },
        );
    }
    b.f(0xc99a45)
        .klot(vec3(0.45, 0.38, 0.28), vec3(0.38, 0.17, 0.19), 0, 0.06);
    // Hay fork against the rail. The tines form the highest point.
    let head = vec3(0.68, 1.34, -0.3);
    b.f(PINE)
        .ror(vec3(0.68, FOOT, -0.12), head, 0.025, 0.025, 4);
    metal(b, COPPER).lada(head, 0.14, 0.025, 0.025);
    for x in [-0.12, 0., 0.12] {
        b.kon(head + vec3(x, 0., 0.), 0.022, 0., 0.28, 4);
    }
}

// The painted wheel has lost part of its rim. Pale oak is ready for repairs.
fn cart(b: &mut B, accent: u32) {
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.76 * s, -0.33, 0.06, 1.5);
        b.f(DARK).ror(
            vec3(0.76 * s, 0.9, -0.33),
            vec3(0.76 * s, FOOT, 0.1),
            0.04,
            0.045,
            4,
        );
    }
    b.f(OAK).lada(vec3(0., 1.08, -0.25), 0.88, 0.055, 0.05);
    b.f(DARK).lada(vec3(-0.2, -0.2, 0.), 0.3, 0.28, 0.17);
    b.med(
        M4::flytt(vec3(-0.2, 0.62, -0.02)).mul(&M4::rx(-0.16)),
        |b| {
            for k in 0..10 {
                b.med(M4::rz(TAU * k as f32 / 12.), |b| {
                    b.f(if k == 4 { PINE } else { OAK }).lada(
                        vec3(0., 0.6, 0.),
                        0.165,
                        0.055,
                        0.05,
                    );
                    metal(b, IRON).lada(vec3(0., 0.668, 0.), 0.178, 0.016, 0.056);
                });
            }
            for k in 0..8 {
                b.med(M4::rz(TAU * k as f32 / 8.), |b| {
                    if k == 7 {
                        b.f(PINE)
                            .ror(Vec3::Y * 0.08, vec3(0.03, 0.34, 0.), 0.038, 0., 4);
                    } else {
                        b.f(accent)
                            .ror(Vec3::Y * 0.08, Vec3::Y * 0.57, 0.045, 0.035, 3);
                    }
                });
            }
            b.f(OAK).ror(Vec3::Z * -0.1, Vec3::Z * 0.12, 0.14, 0.12, 8);
            metal(b, COPPER).ror(Vec3::Z * 0.12, Vec3::Z * 0.17, 0.09, 0.055, 6);
        },
    );
    for (x, top, colour) in [(0.52, 1.36, PINE), (0.68, 1.24, 0xc58f5a)] {
        b.f(colour).ror(
            vec3(x, FOOT, 0.3),
            vec3(x + 0.05, top, -0.17),
            0.075,
            0.075,
            4,
        );
    }
    // Squared timber on sleepers, with the broken piece of rim on top.
    for x in [-0.55, 0.45] {
        b.f(DARK).lada(vec3(x, -0.2, 0.42), 0.06, 0.28, 0.17);
    }
    b.f(PINE).lada(vec3(-0.05, 0.14, 0.35), 0.76, 0.06, 0.065);
    b.f(0xc58f5a).lada(vec3(-0.02, 0.14, 0.5), 0.7, 0.06, 0.065);
    b.med(M4::flytt(vec3(0.26, 0.245, 0.43)).mul(&M4::ry(0.35)), |b| {
        b.f(OAK).lada(Vec3::ZERO, 0.17, 0.045, 0.055);
        metal(b, IRON).lada(vec3(0., 0., 0.066), 0.18, 0.05, 0.012);
    });
}

// Opaque facets stand in for polished glass. The lens reflects and never glows.
fn glass(b: &mut B, accent: u32) {
    let c = vec3(0., 1.05, -0.08);
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.68 * s, c.z, 0.06, 1.28);
        b.f(DARK).ror(
            vec3(0.68 * s, 0.7, c.z),
            vec3(0.68 * s, FOOT, -0.54),
            0.04,
            0.05,
            4,
        );
        metal(b, BRASS).ror(
            vec3(0.5 * s, c.y, c.z),
            vec3(0.79 * s, c.y, c.z),
            0.05,
            0.065,
            6,
        );
    }
    b.f(OAK).lada(vec3(0., 0.3, c.z), 0.7, 0.05, 0.05);
    metal(b, BRASS).hjul(c, 0.53, 0.075, 0.065, 16);
    metal(b, BRASS).kon(vec3(0., 1.55, c.z), 0.065, 0., 0.15, 6);
    let rim = |k: usize, r: f32, z: f32| {
        let (y, x) = (TAU * (k % 16) as f32 / 16.).sin_cos();
        c + vec3(x * r, y * r, z)
    };
    for k in 0..16 {
        let tone = [0x9ed9df, 0xc4ecea, 0x83c5d2, 0xb1e2e4][k * 3 % 4];
        b.f(if k % 8 == 5 { accent } else { tone });
        b.fyr(
            rim(k, 0.47, 0.),
            rim(k + 1, 0.47, 0.),
            rim(k + 1, 0.27, 0.07),
            rim(k, 0.27, 0.07),
        );
        b.f(tone)
            .tri(c - Vec3::Z * 0.08, rim(k + 1, 0.47, 0.), rim(k, 0.47, 0.));
    }
    b.f(0xd8f4ef);
    disc(b, c + Vec3::Z * 0.07, 0.27, 16);
    // Reflected skylight.
    b.f(0xffffff).fyr(
        c + vec3(-0.17, 0.02, 0.078),
        c + vec3(-0.11, -0.02, 0.078),
        c + vec3(0.07, 0.19, 0.078),
        c + vec3(0.01, 0.21, 0.078),
    );
    // Sorted shards stand in a sand tray.
    for (x, z) in [(-0.56, 0.24), (0.56, 0.24), (-0.56, 0.5), (0.56, 0.5)] {
        b.f(DARK);
        post(b, x, z, 0.04, 0.3);
    }
    b.f(OAK).lada(vec3(0., 0.32, 0.37), 0.66, 0.045, 0.2);
    b.f(SAND).lada(vec3(0., 0.37, 0.37), 0.6, 0.012, 0.155);
    for (i, (x, z, h, lean)) in [
        (-0.46, 0.36, 0.28, 0.2),
        (-0.24, 0.42, 0.2, -0.25),
        (-0.02, 0.35, 0.33, -0.08),
        (0.22, 0.41, 0.23, 0.28),
        (0.45, 0.36, 0.3, -0.18),
    ]
    .into_iter()
    .enumerate()
    {
        b.med(M4::flytt(vec3(x, 0.36, z)).mul(&M4::rz(lean)), |b| {
            b.f([accent, 0xe7a83d, 0x59b5a4, accent, 0xb75578][i]).tapp(
                Vec3::ZERO,
                (0.09, 0.03),
                (0.025, 0.012),
                h,
            );
        });
    }
}

// The box is full enough for one letter to stick out of the slot.
fn letters(b: &mut B, accent: u32, line: u32) {
    let x = -0.3;
    b.f(OAK);
    post(b, x, 0., 0.085, 1.);
    b.lada(vec3(x, 0.95, 0.), 0.3, 0.05, 0.22);
    b.ror(vec3(x, 0.55, 0.), vec3(x + 0.26, 0.92, 0.), 0.04, 0.04, 4);
    b.ror(vec3(x, 0.55, 0.), vec3(x - 0.26, 0.92, 0.), 0.04, 0.04, 4);
    b.f(accent).lada(vec3(x, 1.22, 0.), 0.33, 0.23, 0.24);
    b.f(DARK).lada(vec3(x, 1.34, 0.242), 0.21, 0.03, 0.01);
    metal(b, BRASS)
        .lada(vec3(x, 1.385, 0.25), 0.25, 0.018, 0.022)
        .lada(vec3(x, 1.12, 0.246), 0.15, 0.1, 0.012);
    // A folded letter stamped into the brass door.
    b.f(DARK);
    for s in [-1., 1.] {
        strand(
            b,
            vec3(x, 1.1, 0.262),
            vec3(x + 0.13 * s, 1.2, 0.262),
            0.012,
        );
    }
    b.med(
        M4::flytt(vec3(x + 0.05, 1.335, 0.28)).mul(&M4::rx(0.35)),
        |b| {
            b.f(CREAM).lada(Vec3::ZERO, 0.12, 0.01, 0.075);
        },
    );
    // Copper roof with a green, rain-worn edge.
    let (w, d, low, top) = (0.43, 0.32, 1.44, 1.66);
    let p = |sx: f32, sz: f32| vec3(x + w * sx, low, d * sz);
    let ridge = |sz: f32| vec3(x, top, d * sz);
    metal(b, COPPER);
    b.fyr(p(1., 1.), p(1., -1.), ridge(-1.), ridge(1.));
    b.fyr(p(-1., -1.), p(-1., 1.), ridge(1.), ridge(-1.));
    b.tri(p(-1., 1.), p(1., 1.), ridge(1.));
    b.tri(p(1., -1.), p(-1., -1.), ridge(-1.));
    b.fyr(p(-1., -1.), p(1., -1.), p(1., 1.), p(-1., 1.));
    metal(b, BRASS).ror(ridge(-1.05), ridge(1.05), 0.04, 0.04, 4);
    metal(b, PATINA);
    for s in [-1., 1.] {
        b.lada(vec3(x + w * s, low, 0.), 0.022, 0.022, d + 0.01);
    }
    // Raised flag: there is post to collect.
    metal(b, BRASS)
        .lada(vec3(x + 0.35, 1.27, 0.08), 0.014, 0.15, 0.018)
        .lada(vec3(x + 0.36, 1.36, 0.14), 0.014, 0.055, 0.08);

    // Sorting shelf and a bundle tied for the next boat.
    for (px, z) in [(0.25, -0.2), (0.77, -0.2), (0.25, 0.24), (0.77, 0.24)] {
        b.f(DARK);
        post(b, px, z, 0.04, 0.54);
    }
    b.f(PINE).lada(vec3(0.51, 0.56, 0.02), 0.34, 0.035, 0.29);
    b.f(OAK).lada(vec3(0.51, 0.15, 0.02), 0.27, 0.025, 0.21);
    for i in 0..6 {
        let shift = 0.018 * ((i * 3 % 5) as f32 - 2.);
        b.f([CREAM, SAND, 0xfff2d7][i % 3]).lada(
            vec3(0.5 + shift, 0.622 + 0.05 * i as f32, 0.04 - shift),
            0.2,
            0.021,
            0.14,
        );
    }
    b.f(if line == HAWSER { line } else { accent })
        .lada(vec3(0.5, 0.75, 0.04), 0.022, 0.157, 0.185)
        .lada(vec3(0.5, 0.75, 0.04), 0.245, 0.157, 0.02);
    b.klot(vec3(0.5, 0.92, 0.04), vec3(0.06, 0.035, 0.05), 0, 0.);
    // Rolled charts wait on the lower shelf.
    for (i, z) in [-0.07, 0.1].into_iter().enumerate() {
        b.f([SAND, CREAM][i])
            .ror(vec3(0.28, 0.24, z), vec3(0.74, 0.24, z), 0.065, 0.065, 6);
    }
}

// Fresh loaves on a board. The peel beside the table has a burnt edge.
fn bake(b: &mut B, accent: u32) {
    for s in [-1., 1.] {
        b.f(OAK);
        for z in [-1., 1.] {
            b.ror(
                vec3(0.58 * s, 0.68, 0.12 * z),
                vec3(0.66 * s, FOOT, 0.34 * z),
                0.05,
                0.055,
                4,
            );
        }
        b.lada(vec3(0.6 * s, 0.3, 0.), 0.035, 0.04, 0.24);
    }
    b.f(DARK).lada(vec3(0., 0.3, 0.), 0.6, 0.03, 0.035);
    b.f(OAK).lada(vec3(0., 0.7, 0.), 0.8, 0.045, 0.37);
    // Cloth over the front edge.
    b.f(accent)
        .mask(CANVAS)
        .lada(vec3(-0.12, 0.752, 0.05), 0.42, 0.008, 0.335)
        .lada(vec3(-0.12, 0.56, 0.386), 0.42, 0.2, 0.01);
    b.f(CREAM)
        .mask(CANVAS)
        .lada(vec3(-0.12, 0.42, 0.392), 0.421, 0.025, 0.01);
    b.f(PINE)
        .lada(vec3(-0.12, 0.785, 0.02), 0.53, 0.025, 0.25)
        .lada(vec3(-0.72, 0.785, 0.02), 0.09, 0.024, 0.065);
    // Round loaf with a floured cross, a long loaf and two cut slices.
    let round = vec3(-0.34, 0.9, 0.);
    b.f(0xb96a2d).klot(round, vec3(0.25, 0.17, 0.21), 1, 0.03);
    b.f(CREAM)
        .lada(round + Vec3::Y * 0.165, 0.11, 0.012, 0.018)
        .lada(round + Vec3::Y * 0.166, 0.018, 0.012, 0.1);
    b.f(0xd08a3d)
        .klot(vec3(0.14, 0.89, -0.09), vec3(0.28, 0.12, 0.11), 1, 0.03);
    b.f(CREAM);
    for k in 0..3 {
        b.med(
            M4::flytt(vec3(0.02 + 0.12 * k as f32, 1.003, -0.085)).mul(&M4::ry(0.6)),
            |b| {
                b.lada(Vec3::ZERO, 0.018, 0.012, 0.06);
            },
        );
    }
    for (i, x) in [0.08, 0.24].into_iter().enumerate() {
        b.med(
            M4::flytt(vec3(x, 0.815, 0.14))
                .mul(&M4::ry(0.2 * i as f32))
                .mul(&M4::rx(-0.35)),
            |b| {
                b.f(0xb96a2d)
                    .tapp(Vec3::ZERO, (0.08, 0.018), (0.06, 0.018), 0.15);
                b.f(0xffe7b5).tapp(
                    vec3(0., 0.015, 0.012),
                    (0.064, 0.012),
                    (0.046, 0.012),
                    0.118,
                );
            },
        );
    }
    // Copper jug.
    let jug = vec3(0.62, 0.745, -0.04);
    metal(b, COPPER);
    lathe(
        b,
        jug,
        6,
        &[
            (0.09, 0.),
            (0.13, 0.1),
            (0.075, 0.23),
            (0.1, 0.3),
            (0.07, 0.29),
            (0.06, 0.2),
        ],
    );
    b.f(DARK);
    pool(b, jug + Vec3::Y * 0.22, 0.07, 6);
    metal(b, BRASS)
        .ror(
            jug + vec3(0.08, 0.26, 0.),
            jug + vec3(0.19, 0.2, 0.),
            0.018,
            0.018,
            4,
        )
        .ror(
            jug + vec3(0.19, 0.2, 0.),
            jug + vec3(0.12, 0.08, 0.),
            0.018,
            0.018,
            4,
        );
    b.f(PINE)
        .ror(
            vec3(0.42, FOOT, -0.45),
            vec3(0.42, 1.25, -0.45),
            0.032,
            0.032,
            5,
        )
        .tapp(vec3(0.42, 1.16, -0.45), (0.1, 0.022), (0.21, 0.02), 0.13)
        .lada(vec3(0.42, 1.44, -0.45), 0.21, 0.15, 0.02);
    b.f(DARK).lada(vec3(0.42, 1.615, -0.45), 0.2, 0.025, 0.021);
    b.f(accent)
        .lada(vec3(0.42, 1.05, -0.45), 0.045, 0.06, 0.045);
}

// A mooring line comes off the front of the reel and ends in a loose coil.
fn rope(b: &mut B, accent: u32, line: u32) {
    let y = 0.82;
    for s in [-1., 1.] {
        b.f(OAK);
        for z in [-0.46, 0.42] {
            b.ror(
                vec3(0.68 * s, 0.92, 0.),
                vec3(0.68 * s, FOOT, z),
                0.055,
                0.065,
                4,
            );
        }
        b.lada(vec3(0.68 * s, 0.26, -0.01), 0.035, 0.045, 0.24);
        b.f(accent)
            .ror(vec3(0.45 * s, y, 0.), vec3(0.53 * s, y, 0.), 0.48, 0.48, 12);
        metal(b, COPPER).ror(vec3(0.53 * s, y, 0.), vec3(0.57 * s, y, 0.), 0.17, 0.14, 6);
    }
    b.f(DARK).lada(vec3(0., 0.24, -0.24), 0.68, 0.04, 0.04);
    metal(b, IRON).ror(vec3(-0.78, y, 0.), vec3(0.8, y, 0.), 0.045, 0.045, 6);
    for k in 0..5 {
        let x = -0.45 + 0.18 * k as f32;
        b.f([line, if line == HAWSER { 0x508ed4 } else { 0xc29555 }][k % 2])
            .ror(
                vec3(x, y, 0.),
                vec3(x + 0.18, y, 0.),
                [0.36, 0.39][k % 2],
                [0.39, 0.36][k % 2],
                8,
            );
    }
    // Crank at the right-hand end.
    metal(b, COPPER).lada(vec3(0.8, y - 0.12, 0.), 0.022, 0.17, 0.035);
    b.f(PINE).ror(
        vec3(0.8, y - 0.25, 0.),
        vec3(0.97, y - 0.25, 0.),
        0.035,
        0.035,
        5,
    );
    // The loose end reaches the turf and curls in front of the reel.
    b.f(line);
    let end = [
        vec3(-0.14, 0.93, 0.38),
        vec3(-0.14, 0.72, 0.43),
        vec3(-0.12, 0.36, 0.43),
        vec3(-0.06, 0.07, 0.45),
        vec3(0.1, 0.04, 0.58),
        vec3(0.3, 0.035, 0.57),
        vec3(0.4, 0.035, 0.43),
        vec3(0.28, 0.035, 0.3),
        vec3(0.1, 0.05, 0.34),
        vec3(0.08, 0.08, 0.46),
        vec3(0.24, 0.09, 0.48),
    ];
    for pair in end.windows(2) {
        b.ror(pair[0], pair[1], 0.04, 0.04, 3);
    }
    // Whipping stops the cut end from fraying.
    b.f(accent).ror(
        end[9].lerp(end[10], 0.6),
        vec3(0.28, 0.092, 0.485),
        0.045,
        0.045,
        5,
    );
}

// The torn lower corner has new twine in the accent colour.
fn net(b: &mut B, accent: u32, line: u32) {
    const COLUMNS: usize = 8;
    const ROWS: usize = 6;
    let at = |i: usize, j: usize| {
        let (u, v) = (i as f32 / COLUMNS as f32, j as f32 / ROWS as f32);
        let sag = 0.11 * (PI * u).sin();
        vec3(
            (u * 2. - 1.) * (0.76 - 0.06 * v),
            1.7 - sag - (1.28 - 0.4 * sag) * v,
            0.06 + 0.24 * v * v + 0.03 * (u * 11.).sin() * v,
        )
    };
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.86 * s, 0., 0.06, 1.9);
        b.f(DARK).ror(
            vec3(0.86 * s, 1.1, 0.),
            vec3(0.86 * s, FOOT, -0.5),
            0.04,
            0.05,
            4,
        );
        metal(b, COPPER).lada(vec3(0.86 * s, 1.7, 0.), 0.065, 0.035, 0.065);
    }
    b.f(OAK).lada(vec3(0., 1.81, 0.), 0.94, 0.045, 0.045);
    b.f(DARK).lada(vec3(0., 0.22, -0.02), 0.86, 0.04, 0.04);
    for i in 0..COLUMNS {
        for j in 0..ROWS {
            let mended = i >= 5 && j >= 3 && i + j >= 9;
            if (i, j) == (7, 4) {
                continue;
            }
            b.f(if mended { accent } else { 0x2f6f76 });
            let (from, to) = if (i + j) % 2 == 0 {
                (at(i, j), at(i + 1, j + 1))
            } else {
                (at(i + 1, j), at(i, j + 1))
            };
            strand(b, from, to, if mended { 0.018 } else { 0.014 });
        }
        b.f(line);
        strand(
            b,
            at(i, 0),
            at(i + 1, 0),
            if line == HAWSER { 0.042 } else { 0.022 },
        );
        b.f(ROPE);
        strand(b, at(i, ROWS), at(i + 1, ROWS), 0.018);
    }
    for (i, s) in [(0, -1.), (COLUMNS, 1.)] {
        b.f(line)
            .ror(at(i, 0), vec3(0.85 * s, 1.72, 0.04), 0.02, 0.02, 3);
    }
    for i in [1, 3, 5, 7] {
        b.f(if i % 4 == 1 { accent } else { CREAM }).klot(
            at(i, 0) + Vec3::Z * 0.03,
            vec3(0.1, 0.085, 0.085),
            0,
            0.,
        );
        metal(b, COPPER).tapp(
            at(i, ROWS) - Vec3::Y * 0.09,
            (0.045, 0.04),
            (0.03, 0.025),
            0.1,
        );
    }
    // One large float rests by the post until the net is whole.
    b.f(OAK).kon(vec3(-0.52, FOOT, 0.34), 0.2, 0.16, 0.54, 6);
    b.f(accent)
        .klot(vec3(-0.52, 0.2, 0.34), Vec3::splat(0.19), 0, 0.);
    b.f(CREAM)
        .kon(vec3(-0.52, 0.175, 0.34), 0.188, 0.188, 0.05, 7);
}

// A small bronze bell. Its yoke is worn pale where the pull rope chafes.
fn bell(b: &mut B, accent: u32, line: u32) {
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.62 * s, 0., 0.075, 1.43);
        b.f(DARK);
        for z in [-0.46, 0.46] {
            b.ror(
                vec3(0.62 * s, 0.75, 0.),
                vec3(0.62 * s, FOOT, z),
                0.045,
                0.06,
                4,
            );
        }
        b.f(OAK).ror(
            vec3(0.62 * s, 1.08, 0.),
            vec3(0.34 * s, 1.43, 0.),
            0.04,
            0.04,
            4,
        );
        metal(b, COPPER).lada(vec3(0.5 * s, 1.5, 0.), 0.04, 0.1, 0.1);
    }
    b.f(OAK).lada(vec3(0., 1.5, 0.), 0.78, 0.085, 0.085).tapp(
        vec3(0., 1.585, 0.),
        (0.42, 0.08),
        (0.16, 0.06),
        0.145,
    );
    b.f(PINE).lada(vec3(0.29, 1.5, 0.082), 0.055, 0.07, 0.01);
    metal(b, IRON).lada(vec3(0., 1.4, 0.), 0.05, 0.05, 0.1);
    let mouth = vec3(0., 0.8, 0.);
    b.f(DARK);
    lathe(b, mouth, 10, &[(0., 0.42), (0.17, 0.4), (0.28, 0.)]);
    metal(b, BRASS);
    lathe(b, mouth, 10, &[(0.28, 0.), (0.34, 0.), (0.32, 0.07)]);
    b.f(accent);
    lathe(b, mouth, 10, &[(0.32, 0.07), (0.27, 0.16)]);
    metal(b, BRASS);
    lathe(
        b,
        mouth,
        10,
        &[(0.27, 0.16), (0.22, 0.38), (0.17, 0.5), (0., 0.56)],
    );
    metal(b, IRON).ror(vec3(0., 1.2, 0.), vec3(0.03, 0.8, 0.), 0.018, 0.018, 4);
    metal(b, COPPER).klot(vec3(0.03, 0.77, 0.), Vec3::splat(0.075), 0, 0.);
    b.f(line)
        .ror(
            vec3(0.29, 1.56, 0.11),
            vec3(0.31, 1., 0.36),
            0.018,
            0.018,
            4,
        )
        .ror(vec3(0.31, 1., 0.36), vec3(0.3, 0.52, 0.38), 0.018, 0.018, 4);
    b.f(accent)
        .klot(vec3(0.3, 0.52, 0.38), Vec3::splat(0.05), 0, 0.)
        .kon(vec3(0.3, 0.32, 0.38), 0.07, 0.035, 0.17, 6);
    // Flat threshold stone, hollowed by those who ring.
    b.f(0x9a908e)
        .tapp(vec3(0., FOOT, 0.12), (0.46, 0.4), (0.4, 0.34), 0.55);
    b.f(0xc3b59f).fyr(
        vec3(-0.22, 0.076, 0.36),
        vec3(0.2, 0.076, 0.38),
        vec3(0.25, 0.076, 0.12),
        vec3(-0.17, 0.076, 0.1),
    );
}

// Half a blanket on the warp. The pattern names the weaver's family.
// The headland still has the dyer's pattern, bleached on its exposed face.
// The torn ends distinguish the abandoned frame from the working one.
pub(super) fn lost_loom(b: &mut B) {
    loom(b, 0x67988b, ROPE);
    for (i, length) in [0.24, 0.13, 0.31, 0.22, 0.11].into_iter().enumerate() {
        let start = vec3(-0.49 + 0.23 * i as f32, 0.38, 0.114);
        let end = start + vec3(0.10, -length, 0.14);
        b.f(if i % 2 == 0 { OCHRE } else { CREAM }).mask(CANVAS)
            .duk(start, start + Vec3::X * 0.065, end + Vec3::X * 0.025, end);
    }
}

fn loom(b: &mut B, accent: u32, line: u32) {
    for s in [-1., 1.] {
        b.f(OAK);
        post(b, 0.78 * s, 0., 0.07, 1.9);
        b.f(DARK).ror(
            vec3(0.78 * s, 1.2, 0.),
            vec3(0.78 * s, FOOT, -0.52),
            0.045,
            0.055,
            4,
        );
        for y in [0.34, 1.72] {
            metal(b, COPPER).ror(
                vec3(0.84 * s, y, 0.02),
                vec3(0.92 * s, y, 0.02),
                0.1,
                0.08,
                6,
            );
        }
    }
    b.f(OAK)
        .ror(
            vec3(-0.86, 1.72, 0.02),
            vec3(0.86, 1.72, 0.02),
            0.075,
            0.075,
            6,
        )
        .ror(
            vec3(-0.86, 0.34, 0.02),
            vec3(0.86, 0.34, 0.02),
            0.075,
            0.075,
            6,
        );
    b.f(CREAM);
    for k in 0..15 {
        let x = -0.56 + 0.08 * k as f32;
        strand(b, vec3(x, 0.96, 0.08), vec3(x, 1.74, 0.09), 0.011);
    }
    const BANDS: [(f32, f32); 6] = [
        (0.36, 0.45),
        (0.45, 0.51),
        (0.51, 0.75),
        (0.75, 0.81),
        (0.81, 0.91),
        (0.91, 0.98),
    ];
    for (i, (low, high)) in BANDS.into_iter().enumerate() {
        b.f([accent, CREAM, 0x397c86, CREAM, accent, OCHRE][i])
            .mask(CANVAS)
            .duk(
                vec3(-0.6, low, 0.105),
                vec3(0.6, low, 0.105),
                vec3(0.6, high, 0.105),
                vec3(-0.6, high, 0.105),
            );
    }
    for k in 0..5 {
        let c = vec3(-0.46 + 0.23 * k as f32, 0.63, 0.113);
        for (colour, w, h, z) in [(CREAM, 0.1, 0.105, 0.), (accent, 0.055, 0.06, 0.008)] {
            b.f(colour).mask(CANVAS).fyr(
                c + vec3(-w, 0., z),
                c + vec3(0., -h, z),
                c + vec3(w, 0., z),
                c + vec3(0., h, z),
            );
        }
    }
    // Heddle bar, and a shuttle paused halfway through the last row.
    b.f(PINE)
        .ror(vec3(-0.7, 1.3, 0.13), vec3(0.7, 1.3, 0.13), 0.032, 0.032, 6);
    metal(b, BRASS)
        .ror(
            vec3(0.12, 1.03, 0.14),
            vec3(0.28, 1.03, 0.14),
            0.035,
            0.035,
            5,
        )
        .ror(vec3(0.28, 1.03, 0.14), vec3(0.39, 1.03, 0.14), 0.035, 0., 5)
        .ror(vec3(0.12, 1.03, 0.14), vec3(0.01, 1.03, 0.14), 0.035, 0., 5);
    b.f(accent);
    strand(b, vec3(0.03, 1.03, 0.14), vec3(-0.58, 0.985, 0.115), 0.012);
    // Thread basket within reach of the weaver.
    let basket = vec3(0.4, 0., 0.42);
    b.f(SAND).kon(basket + Vec3::Y * FOOT, 0.15, 0.22, 0.66, 8);
    b.f(OAK).kon(basket + Vec3::Y * 0.13, 0.235, 0.235, 0.05, 8);
    for (i, (x, z)) in [(-0.1, 0.04), (0.1, 0.05), (0., -0.09)]
        .into_iter()
        .enumerate()
    {
        b.f([accent, OCHRE, 0x397c86][i]).klot(
            basket + vec3(x, 0.23, z),
            Vec3::splat(0.105),
            0,
            0.,
        );
    }
    if line == HAWSER {
        // Rope tied to the feet keeps Hilda’s loom from walking.
        for side in [-1., 1.] {
            let foot = vec3(side * 0.78, 0.23, 0.);
            b.f(line).kon(foot, 0.118, 0.113, 0.13, 6);
            b.ror(
                foot + Vec3::Y * 0.055,
                foot + vec3(0.18 * side, -0.29, 0.27),
                0.038,
                0.038,
                4,
            );
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::rgb;

    const ALL: [Scene; 16] = [
        Scene::Sail,
        Scene::Signal,
        Scene::Orchard,
        Scene::Forge,
        Scene::Stone,
        Scene::Jar,
        Scene::Cloth,
        Scene::Pen,
        Scene::Cart,
        Scene::Glass,
        Scene::Post,
        Scene::Bake,
        Scene::Rope,
        Scene::Net,
        Scene::Bell,
        Scene::Loom,
    ];

    #[test]
    fn first_landings_show_the_workers_own_history() {
        for id in [1, 12, 20, 23] {
            let story = karna::island_life::island_story(id);
            let mut plain = B::ny();
            build(&mut plain, story.scene, story.accent, usize::MAX);
            let seen = super::super::objekt(karna::varld::Objekt::Trade, id as u32);
            assert_ne!(seen.p, plain.nat.p, "{}", story.name);
            let peak = seen.p.iter().map(|p| p.y).fold(0., f32::max);
            assert!((peak - story.scene.height()).abs() < 0.02);
            assert!(seen.p.len() <= 2700 && seen.n.iter().all(|n| n.is_normalized()));
            println!(
                "{} · {} triangles · height {:.2} m",
                story.name,
                seen.p.len() / 3,
                peak
            );
        }
    }

    #[test]
    fn jacks_blue_hawser_can_be_traced_in_either_direction() {
        let [r, g, blue] = rgb(HAWSER);
        for id in 0..karna::varld::OAR.len() {
            let place = karna::island_life::island_story(id);
            let mut b = B::ny();
            b.ton = 0.;
            build(&mut b, place.scene, place.accent, id);
            let dyed = b.nat.f.iter().any(|f| f[0..3] == [r, g, blue]);
            assert_eq!(
                dyed,
                [93, 94, 95, 96, 98, 101].contains(&id),
                "{}",
                place.name
            );
            assert!(b.nat.p.len() <= 900 * 3);
            assert!(
                b.nat
                    .p
                    .iter()
                    .all(|p| p.x.abs() <= 1.08 && p.z.abs() <= 0.68)
            );
        }
    }

    #[test]
    fn scenes_fit_their_footprint_budget_and_collision() {
        const ACCENT: u32 = 0xff00ff;
        let mut total = 0;
        for (i, scene) in ALL.into_iter().enumerate() {
            let mut b = B::ny();
            b.ton = 0.;
            build(&mut b, scene, ACCENT, 0);
            let mesh = &b.nat;
            let count = mesh.p.len() / 3;
            let (mut low, mut high) = (Vec3::splat(9.), Vec3::splat(-9.));
            for p in &mesh.p {
                assert!(p.is_finite(), "Scene {i}: {p}");
                low = low.min(*p);
                high = high.max(*p);
            }
            eprintln!("Scene {i}: {count} triangles, {low} to {high}");
            assert!(low.x >= -1.08 && high.x <= 1.08, "Scene {i}: {low} {high}");
            assert!(low.z >= -0.68 && high.z <= 0.68, "Scene {i}: {low} {high}");
            assert!((-0.6..=-0.45).contains(&low.y), "Scene {i}: {low}");
            assert!((0.85..=2.4).contains(&high.y), "Scene {i}: {high}");
            assert!((high.y - scene.height()).abs() < 0.02, "Scene {i}: {high}");
            assert!(count <= 900, "Scene {i}: {count}");
            assert!(mesh.n.iter().all(|n| n.is_normalized()));
            let [r, g, blue] = rgb(ACCENT);
            assert!(mesh.f.iter().any(|f| *f == [r, g, blue, 1.]), "Scene {i}");
            total += count;
        }
        assert!(total <= 16 * 525, "Average {}", total / 16);
    }
}
