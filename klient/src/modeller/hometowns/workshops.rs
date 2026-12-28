//! W-05 through W-07. Trade fronts for Brindlewick, Crow's Rest and Reedle.
//! Everything leans on a wall or sits on the eaves of an existing building.
//! Old Kettle gets its ovens and chimneys from the southern scenery instead.
use super::{BRASS, BRINDLE, COPPER, CROW, DARK, TIMBER};
use crate::bygg::{B, M4};
use crate::kit::BRONS;
use karna::varld::Objekt;
use karna::{Vec3, vec3};
use std::f32::consts::{PI, TAU};

const IRON: u32 = 0x596273;
const PINE: u32 = 0xe0b27c;
const CREAM: u32 = 0xf3dfb6;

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

/// Boards, drifted snow or sun-dried brick run from the wall into the
/// ground. The doorstep carries the paving colours up to the sill.
pub(super) fn footing(b: &mut B, home: usize) {
    let tones: [u32; 4] = match home {
        BRINDLE => [0x825540, 0xb07653, 0x98684e, 0x5f4a45],
        CROW => [0xe9f4f8, 0xcfe2ea, 0xf4faff, 0xb4cbd9],
        _ => [0xefc584, 0xce8361, 0x884032, 0xe29f68],
    };
    let edge = |k: usize, outer: bool| {
        let k = k % 16;
        let (x, z) = (TAU * k as f32 / 16.).sin_cos();
        let (r, y) = if outer {
            (2.96 + 0.08 * (k * 7 % 3) as f32, -0.07)
        } else if home == CROW && (2..15).contains(&k) {
            // Snow piles against the walls. The door is kept clear.
            (2.38, 0.46 + 0.13 * (k * 5 % 3) as f32)
        } else {
            (2.38, 0.17)
        };
        vec3(x * r, y, z * r)
    };
    for j in 0..16 {
        b.f(tones[(j * 7 + j / 3) % 4]).fyr(
            edge(j, true),
            edge(j + 1, true),
            edge(j + 1, false),
            edge(j, false),
        );
    }
    b.f([0, 0x6b4438, 0x6f6b7a, 0xb8663f][home])
        .lada(vec3(0., 0.1, 2.8), 0.72, 0.07, 0.28);
    // A pale hollow where boots have worn the middle of the step.
    b.f([0, 0xc08d68, 0xa9a7b2, 0xf0c78d][home]).fyr(
        vec3(-0.36, 0.186, 3.02),
        vec3(0.3, 0.186, 3.04),
        vec3(0.24, 0.186, 2.62),
        vec3(-0.28, 0.186, 2.6),
    );
}

/// Rain marks below the wall plate and algae, frost or bare brick at the
/// foot. The marks lie between the windows and the corner posts.
pub(super) fn weather(b: &mut B, home: usize, face: usize) {
    let (run, foot) = match home {
        BRINDLE => (0x5f4144, 0x55745f),
        CROW => (0x819eae, 0xf0f8fb),
        _ => (0xcf955d, 0xb8663f),
    };
    for (i, s) in [-1., 1.].into_iter().enumerate() {
        let x = s * (0.73 + 0.04 * (face % 3) as f32);
        let d = 0.45 + 0.19 * ((face * 3 + i * 2) % 4) as f32;
        b.f(run).tri(
            vec3(x - 0.12, 2.12, 2.405),
            vec3(x, 2.12 - d, 2.405),
            vec3(x + 0.12, 2.12, 2.405),
        );
        b.f(foot).tri(
            vec3(x - 0.22, 0.42, 2.41),
            vec3(x + 0.2, 0.42, 2.41),
            vec3(x + 0.05 * s, 0.6 + d * 0.38, 2.41),
        );
    }
}

/// The large work piece to the left of the door. Both distances keep its
/// outline. Nothing at walking height extends far past the solid wall.
pub(super) fn bay(b: &mut B, sort: Objekt, home: usize, second: bool, close: bool) {
    match (home, second) {
        (BRINDLE, _) if sort == Objekt::Smedja => anchor(b, close),
        (BRINDLE, false) => dinghy(b, close),
        (BRINDLE, true) => fish_rack(b, close),
        (CROW, false) => sled(b, close),
        (CROW, true) => firewood(b, close),
        (_, false) => pipe_rack(b, close),
        (_, true) => drum(b, close),
    }
}

/// Signs and birds in front of the raised gable, below its loft window.
pub(super) fn eaves(b: &mut B, home: usize, inn: bool, close: bool) {
    match home {
        CROW => {
            roost(b, -0.5, 1., close);
            roost(b, 0.61, -1., close);
        }
        _ if inn => {}
        BRINDLE => fish_sign(b, close),
        _ => copper_fan(b, close),
    }
}

// A boat stands on its transom to dry, keel outwards. One pale plank is new.
fn dinghy(b: &mut B, close: bool) {
    const HULL: [(f32, f32, f32); 6] = [
        (0.2, 0.39, 0.25),
        (0.56, 0.53, 0.37),
        (0.95, 0.58, 0.41),
        (1.36, 0.51, 0.36),
        (1.76, 0.31, 0.25),
        (2.11, 0.03, 0.08),
    ];
    let across: &[(f32, f32)] = if close {
        &[(-1., 0.), (-0.66, 0.68), (-0.1, 1.), (0.1, 1.), (0.66, 0.68), (1., 0.)]
    } else {
        &[(-1., 0.), (0., 1.), (1., 0.)]
    };
    let point = |row: usize, col: usize| {
        let (y, w, d) = HULL[row];
        let (x, z) = across[col];
        vec3(x * w, y, 2.42 + z * d)
    };
    for row in 0..HULL.len() - 1 {
        for col in 0..across.len() - 1 {
            let tint = match (close, col) {
                (true, 0 | 4) => CREAM,
                (true, 2) => DARK,
                (true, 3) if row == 1 => PINE,
                _ => 0xcf4f32,
            };
            b.f(tint).fyr(
                point(row, col),
                point(row, col + 1),
                point(row + 1, col + 1),
                point(row + 1, col),
            );
        }
    }
}

// Split fish dry by the tail above a gutting tub.
fn fish_rack(b: &mut B, close: bool) {
    let wood = TIMBER[BRINDLE];
    b.f(wood).lada(vec3(0., 1.98, 2.72), 0.84, 0.05, 0.05);
    for i in 0..5 {
        let x = (i as f32 - 2.) * 0.29;
        let long = [0.79, 0.67, 0.84, 0.7, 0.76][i];
        b.f([0xdce8e2, 0xf0a47c, 0xb9d6dc, 0xf2e6c4, 0xdce8e2][i])
            .fyr(
                vec3(x, 1.8, 2.79),
                vec3(x - 0.13, 1.5, 2.73),
                vec3(x, 1.87 - long, 2.79),
                vec3(x + 0.13, 1.5, 2.73),
            );
        if close {
            b.tri(
                vec3(x - 0.1, 1.95, 2.78),
                vec3(x, 1.76, 2.78),
                vec3(x + 0.1, 1.95, 2.78),
            );
        }
    }
    if close {
        for s in [-1., 1.] {
            b.f(wood).lada(vec3(0.77 * s, 1.07, 2.72), 0.05, 0.91, 0.05);
        }
        b.f(0x327879)
            .kon(vec3(-0.27, 0.07, 2.7), 0.23, 0.29, 0.44, 7);
    }
}

fn anchor(b: &mut B, close: bool) {
    b.f(IRON)
        .mask(BRONS)
        .lada(vec3(0., 1.16, 2.6), 0.065, 0.8, 0.05);
    for s in [-1., 1.] {
        let tip = vec3(0.61 * s, 0.87, 2.62);
        b.f(IRON)
            .mask(BRONS)
            .ror(vec3(0., 0.4, 2.6), tip, 0.09, 0.055, 4)
            .duk(
                tip + vec3(-0.2 * s, 0.02, 0.05),
                tip + vec3(0.02 * s, -0.17, 0.05),
                tip + vec3(0.12 * s, 0.05, 0.05),
                tip + vec3(0.02 * s, 0.28, 0.05),
            );
    }
    if close {
        b.f(PINE).lada(vec3(0., 1.68, 2.63), 0.46, 0.06, 0.065);
        b.f(COPPER)
            .mask(BRONS)
            .hjul(vec3(0., 2.0, 2.6), 0.14, 0.045, 0.035, 7);
    }
}

fn fish_sign(b: &mut B, close: bool) {
    let z = 3.02;
    b.f(BRASS)
        .mask(BRONS)
        .duk(
            vec3(-0.9, 2.72, z),
            vec3(-0.2, 2.46, z),
            vec3(0.5, 2.72, z),
            vec3(-0.2, 2.98, z),
        )
        .duk(
            vec3(0.5, 2.72, z),
            vec3(0.87, 2.49, z),
            vec3(0.74, 2.72, z),
            vec3(0.87, 2.97, z),
        );
    if close {
        b.f(TIMBER[BRINDLE])
            .lada(vec3(-0.1, 2.7, 2.78), 0.05, 0.05, 0.23);
        // Eye and gill are cut-outs that show the dark tar behind.
        b.f(DARK);
        disc(b, vec3(-0.61, 2.75, z + 0.02), 0.052, 5);
        b.fyr(
            vec3(-0.44, 2.64, z + 0.02),
            vec3(-0.39, 2.64, z + 0.02),
            vec3(-0.33, 2.82, z + 0.02),
            vec3(-0.38, 2.82, z + 0.02),
        );
    }
}

// Curled runners up, a red blanket already lashed on for the next call.
fn sled(b: &mut B, close: bool) {
    b.f(0xc83a2c)
        .lada(vec3(0., 1.02, 2.75), 0.31, 0.24, 0.1);
    if !close {
        b.f(PINE).lada(vec3(0., 1.05, 2.61), 0.41, 0.84, 0.035);
        return;
    }
    for s in [-1., 1.] {
        let x = 0.35 * s;
        let bend = vec3(x, 1.7, 2.55);
        b.f(TIMBER[CROW])
            .ror(vec3(x, 0.14, 2.6), bend, 0.055, 0.055, 4)
            .ror(bend, vec3(x, 2.06, 2.8), 0.055, 0.04, 4);
    }
    for i in 0..5 {
        b.f([PINE, 0xc58f5a][i % 2])
            .lada(vec3(0., 0.4 + 0.31 * i as f32, 2.63), 0.45, 0.075, 0.03);
    }
    for s in [-1., 1.] {
        b.f(CREAM)
            .lada(vec3(0.17 * s, 1.02, 2.76), 0.028, 0.26, 0.105);
    }
}

// Split logs, pale at the cut, below a crust of snow.
fn firewood(b: &mut B, close: bool) {
    if close {
        for row in 0..3 {
            let count = 4 - row % 2;
            for i in 0..count {
                let x = (i as f32 - (count - 1) as f32 * 0.5) * 0.3;
                let end = vec3(x, 0.3 + 0.26 * row as f32, 2.84 - 0.03 * (i % 2) as f32);
                b.f([0x6c4437, 0x573a3b][(i + row) % 2])
                    .ror(vec3(x, end.y, 2.42), end, 0.145, 0.145, 6);
                b.f([PINE, 0xcf9560, 0xefca95][(i * 2 + row) % 3]);
                disc(b, end + Vec3::Z * 0.012, 0.113, 6);
            }
        }
        for s in [-1., 1.] {
            b.f(TIMBER[CROW])
                .lada(vec3(0.68 * s, 0.62, 2.7), 0.05, 0.56, 0.05);
        }
        // The axe rests upright in the top row.
        b.f(PINE).ror(
            vec3(0.18, 0.98, 2.66),
            vec3(0.36, 1.72, 2.6),
            0.032,
            0.032,
            4,
        );
        b.f(0xc83a2c)
            .mask(BRONS)
            .lada(vec3(0.27, 1.63, 2.63), 0.17, 0.085, 0.04);
    } else {
        b.f(0x9b6a4b).lada(vec3(0., 0.56, 2.62), 0.6, 0.4, 0.21);
    }
    b.f(0xf4faff)
        .tapp(vec3(0., 0.95, 2.62), (0.65, 0.24), (0.49, 0.13), 0.12);
}

fn roost(b: &mut B, angle: f32, s: f32, close: bool) {
    b.med(M4::ry(angle), |b| {
        let p = vec3(0., 2.54, 2.83);
        b.f(0x20202d).klot(p, vec3(0.24, 0.15, 0.13), 0, 0.);
        if close {
            b.klot(p + vec3(0.2 * s, 0.16, 0.), vec3(0.11, 0.105, 0.095), 0, 0.);
            b.duk(
                p + vec3(-0.15 * s, 0.07, 0.),
                p + vec3(-0.15 * s, -0.05, 0.),
                p + vec3(-0.47 * s, -0.13, 0.),
                p + vec3(-0.47 * s, -0.03, 0.),
            );
            b.f(BRASS).ror(
                p + vec3(0.28 * s, 0.16, 0.),
                p + vec3(0.44 * s, 0.12, 0.),
                0.042,
                0.,
                4,
            );
        }
    });
}

// Tuned lengths wait for their pleated caps. The stepped top reads as a
// single slope from across the square.
fn pipe_rack(b: &mut B, close: bool) {
    if !close {
        b.f(0x96403a).fyr(
            vec3(-0.62, 0.2, 2.64),
            vec3(0.62, 0.2, 2.64),
            vec3(0.62, 1.2, 2.64),
            vec3(-0.62, 2.06, 2.64),
        );
        return;
    }
    for i in 0..5 {
        let p = vec3((i as f32 - 2.) * 0.265, 0.12, 2.62);
        let h = 1.88 - 0.22 * i as f32;
        b.f([0x96403a, 0x6a3645][i % 2])
            .kon(p, 0.12, 0.108, h, 6);
        b.f(BRASS)
            .mask(BRONS)
            .kon(p + Vec3::Y * (h - 0.02), 0.128, 0.138, 0.08, 6);
        let mouth = p + vec3(0., h - 0.38, 0.13);
        b.f(DARK).fyr(
            mouth + vec3(-0.045, 0., 0.),
            mouth + vec3(0.045, 0., 0.),
            mouth + vec3(0.045, 0.14, 0.),
            mouth + vec3(-0.045, 0.14, 0.),
        );
    }
    for y in [0.37, 0.71] {
        b.f(PINE).lada(vec3(0., y, 2.745), 0.67, 0.045, 0.025);
    }
}

// Hide laced in a hoop, with its beater left against the frame.
fn drum(b: &mut B, close: bool) {
    let p = vec3(0., 1.24, 2.6);
    let n = if close { 12 } else { 6 };
    b.f(CREAM);
    disc(b, p + Vec3::Z * 0.02, 0.72, n);
    b.f(0xb8432f);
    disc(b, p + Vec3::Z * 0.035, 0.31, n);
    if !close {
        return;
    }
    b.f(CREAM);
    disc(b, p + Vec3::Z * 0.05, 0.14, 8);
    b.f(TIMBER[3]).hjul(p, 0.79, 0.1, 0.08, 12);
    for k in 0..8 {
        b.med(
            M4::flytt(p + Vec3::Z * 0.05).mul(&M4::rz(TAU * k as f32 / 8.)),
            |b| {
                b.f(DARK).tri(
                    vec3(0.5, 0., 0.),
                    vec3(0.71, -0.05, 0.),
                    vec3(0.71, 0.05, 0.),
                );
            },
        );
    }
    for s in [-1., 1.] {
        b.f(TIMBER[3])
            .lada(vec3(0.45 * s, 0.36, 2.6), 0.06, 0.3, 0.07);
    }
    let head = vec3(0.5, 0.78, 2.79);
    b.f(PINE)
        .ror(vec3(0.68, 0.08, 2.84), head, 0.032, 0.032, 4);
    b.f(0xf4dca8).klot(head, Vec3::splat(0.12), 0, 0.);
}

// The local pipe cap, opened flat as a half sun over the door.
fn copper_fan(b: &mut B, close: bool) {
    let p = vec3(0., 2.42, 2.84);
    let rim = |k: usize| {
        let (y, x) = (PI * k as f32 / 8.).sin_cos();
        p + vec3(x * 0.76, y * 0.76, 0.08 * (k % 2) as f32)
    };
    for k in 0..8 {
        if k % 2 == 0 {
            b.f(BRASS).mask(BRONS);
        } else {
            b.f(0x96352d);
        }
        b.tri(p, rim(k), rim(k + 1));
        b.tri(p, rim(k + 1), rim(k));
    }
    if close {
        b.f(COPPER)
            .mask(BRONS)
            .klot(p + vec3(0., 0.08, 0.06), vec3(0.17, 0.17, 0.09), 0, 0.);
    }
}
