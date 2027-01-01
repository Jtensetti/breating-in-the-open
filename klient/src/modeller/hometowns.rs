//! W-04 through W-07. The same village objects and collision cylinders
//! are used by the server, the local world and both rendering distances.
//! Styles 0–9 belong to ordinary buildings, the islands and outer ports.
use crate::bygg::{B, GLOD, M4, TYG};
use crate::kit::BRONS;
use karna::varld::villages::{self, House};
use karna::varld::{Obj, Objekt, by};
use karna::{Vec3, vec2, vec3};
use std::f32::consts::{FRAC_PI_4, FRAC_PI_8, TAU};

pub(crate) mod kettle;
mod workshops;

pub(crate) const FIRST: u8 = 10;
const STRIDE: u8 = 6; // Home, second workshop, village landmark. Two LODs each.
const KETTLE: usize = 0;
const BRINDLE: usize = 1;
const CROW: usize = 2;
const REEDLE: usize = 3;
const BRASS: u32 = 0xefb85b;
const COPPER: u32 = 0xc36a39;
const DARK: u32 = 0x352538;
const GLASS: u32 = 0xffc366;
const TIMBER: [u32; 4] = [0x663428, 0x342639, 0x304350, 0x5c3041];
const PLINTH: [u32; 4] = [0x6a4e52, 0x57494b, 0x586783, 0xb77b5c];
const WALL: [u32; 4] = [0xf2d6a5, 0x9a6753, 0xbaccd0, 0xf3c582];

pub(crate) fn style(o: &Obj) -> Option<u8> {
    if !(0. ..=150.).contains(&o.pos.y)
        || !matches!(
            o.sort,
            Objekt::Hydda | Objekt::Stall | Objekt::Smedja | Objekt::Torn
        )
    {
        return None;
    }
    let p = vec2(o.pos.x, o.pos.z);
    if let Some(town) = (KETTLE..=REEDLE).find(|&i| villages::plan(i).is_some() && p.distance_squared(by(i)) < 150. * 150.) {
        // A planned house says what it is for. Its towers carry the aqueduct.
        let first = FIRST + town as u8 * STRIDE;
        if o.sort == Objekt::Torn {
            return (0..).map_while(|n| villages::pier(town, n)).any(|q| q.distance_squared(p) < 0.25).then_some(first);
        }
        return Some(first + match villages::house(p)?.house { House::Inn => 4, House::Cottage => 2, _ => 0 });
    }
    let town = (KETTLE..=REEDLE).find(|&i| p.distance_squared(by(i)) < 44. * 44.)?;
    let q = p - by(town);
    // The inn at the far end of the square and the north-east beacon
    // are both visible past the elder from the first camera position.
    let variant = match o.sort {
        Objekt::Hydda if q.y < -25. => 4,
        Objekt::Hydda if q.x > 0. => 2,
        Objekt::Torn if q.y < -35. && q.x > 10. => 4,
        _ => 0,
    };
    Some(FIRST + (town as u8) * STRIDE + variant)
}

pub(crate) fn town(style: u8) -> usize {
    ((style - FIRST) / STRIDE) as usize
}

/// The object renderer uses Godot yaw. Face local +Z towards the actual
/// fire, independent of which way the placement ring was enumerated.
pub(crate) fn facing(style: u8, o: &Obj) -> f32 {
    if let Some(h) = villages::house(vec2(o.pos.x, o.pos.z)) {
        return h.yaw;
    }
    let towards = by(town(style)) - vec2(o.pos.x, o.pos.z);
    towards.x.atan2(towards.y)
}

pub(super) fn build(b: &mut B, sort: Objekt, detail: u32) {
    let id = detail as u8;
    let home = town(id);
    let variant = (id - FIRST) % STRIDE / 2;
    let close = id & 1 != 0;
    if villages::plan(home).is_some() {
        if sort == Objekt::Torn {
            return kettle::pier(b, close);
        }
        let house = match (sort, variant) {
            (Objekt::Smedja, _) => House::Forge,
            (Objekt::Stall, _) => House::Barn,
            (_, 1) => House::Cottage,
            (_, 2) => House::Inn,
            _ => House::Oven,
        };
        // The plan gives one size to each kind, and the model is made in metres.
        let s = villages::scale(house);
        let shrink = M4 { x: Vec3::X / s, y: Vec3::Y / s, z: Vec3::Z / s, o: Vec3::ZERO };
        b.med(shrink, |b| kettle::build(b, house, close));
        return;
    }
    if sort == Objekt::Torn {
        beacon(b, home, variant == 2, close);
        return;
    }
    let wood = TIMBER[home];
    // The octagon presents a flat face at each doorway. The foundation
    // and projecting sill span the whole solid footprint below the eaves.
    b.med(M4::ry(FRAC_PI_8), |b| {
        b.f(PLINTH[home]).kon(-Vec3::Y * 0.76, 2.67, 2.63, 1.18, 8);
        b.f(if variant == 1 {
            WALL[home] - 0x181416
        } else {
            WALL[home]
        })
        .kon(Vec3::Y * 0.41, 2.58, 2.58, 1.78, 8);
        b.f(wood).kon(Vec3::Y * 2.13, 2.63, 2.69, 0.16, 8);
    });
    let rise = if sort == Objekt::Stall {
        0.68
    } else if variant == 1 {
        0.83
    } else {
        1.
    };
    roof(b, home, rise, close);
    let workshop = home != KETTLE;
    if workshop {
        workshops::eaves(b, home, variant == 2, close);
        if close {
            workshops::footing(b, home);
        }
    }
    for face in 0..8 {
        b.med(M4::ry(face as f32 * FRAC_PI_4), |b| {
            if close && workshop {
                workshops::weather(b, home, face);
            }
            if close {
                b.f(wood).lada(vec3(0.98, 1.28, 2.36), 0.075, 0.88, 0.078);
                b.f(PLINTH[home])
                    .lada(vec3(0., 0.38, 2.44), 0.99, 0.07, 0.056);
            }
            if face == 0 {
                entrance(b, sort, home, close);
            } else if face % 2 == 0 {
                window(b, home, close);
            } else if close && face == 1 {
                trade(b, home, variant == 2);
            } else if face == 7 && workshop {
                workshops::bay(b, sort, home, variant == 1, close);
            } else if close {
                b.f(wood).ror(
                    vec3(-0.88, 0.5, 2.4),
                    vec3(0.88, 2.11, 2.4),
                    0.072,
                    0.072,
                    4,
                );
            }
        });
    }
    if sort == Objekt::Smedja {
        stack(b, vec3(-1.72, 2.38, 0.96), 1.02, close);
    } else if variant == 2 {
        // A single conspicuous craft sign on the inn, facing the square.
        match home {
            KETTLE => kettle(b, close),
            BRINDLE => fishing_net(b, close),
            CROW => lookout(b, close),
            _ => pipes(b, vec3(0., 2.15, 2.29), 1.2, close),
        }
    }
}

fn entrance(b: &mut B, sort: Objekt, home: usize, close: bool) {
    let wood = TIMBER[home];
    b.f(wood).lada(vec3(0., 1.06, 2.42), 0.83, 1.08, 0.072);
    match sort {
        Objekt::Smedja => {
            b.f(0x302438)
                .tapp(vec3(0., 0.4, 2.48), (0.80, 0.07), (0.52, 0.07), 1.39);
            b.f(0xff6a26)
                .mask(GLOD)
                .tapp(vec3(0., 0.72, 2.56), (0.55, 0.03), (0.27, 0.03), 0.79);
            b.f(0x5f4853).lada(vec3(0., 0.64, 2.59), 0.76, 0.11, 0.19);
            if close {
                for j in -2..=2 {
                    let x = j as f32 * 0.18;
                    b.f(0xffd953).mask(GLOD).tapp(
                        vec3(x, 0.76, 2.61),
                        (0.1, 0.025),
                        (0., 0.),
                        0.48 - 0.65 * x.abs(),
                    );
                }
                b.f(0x342737).lada(vec3(0., 0.85, 2.67), 0.62, 0.035, 0.024);
            }
        }
        Objekt::Stall => {
            b.f(DARK).lada(vec3(0., 1.16, 2.51), 0.73, 0.79, 0.04);
            b.f(0xb86c43)
                .tapp(vec3(0., 0.36, 2.55), (0.62, 0.13), (0.77, 0.22), 0.47);
            if close {
                for i in -2..=2 {
                    let x = i as f32 * 0.29;
                    b.f(wood).lada(vec3(x, 1.46, 2.57), 0.032, 0.49, 0.025);
                    b.f(0xe9b657)
                        .klot(vec3(x, 0.86, 2.62), vec3(0.24, 0.18, 0.15), 0, 0.16);
                }
            }
        }
        _ => {
            for s in [-1., 1.] {
                b.f(if home == BRINDLE { 0x347e7d } else { 0x964530 }).lada(
                    vec3(0.33 * s, 1.05, 2.5),
                    0.31,
                    0.93,
                    0.034,
                );
            }
            if close {
                for y in [0.42, 1.69] {
                    b.f(wood).lada(vec3(0., y, 2.55), 0.67, 0.057, 0.035);
                }
                b.f(BRASS)
                    .mask(BRONS)
                    .hjul(vec3(0.12, 1., 2.58), 0.107, 0.032, 0.028, 9);
            }
        }
    }
    // A cloth valance carries the local dye. Two independent rescue
    // eyes flank every door in Crow's Rest, including the stable hatch.
    b.f(0xfdeac6)
        .mask(TYG)
        .tapp(vec3(0., 2.03, 2.53), (0.97, 0.21), (0.76, 0.06), 0.18);
    if home == CROW {
        for s in [-1., 1.] {
            let p = vec3(s * 0.81, 1.28, 2.51);
            if close {
                b.f(0x777e87).lada(p, 0.13, 0.23, 0.06);
                b.f(BRASS)
                    .mask(BRONS)
                    .hjul(p + Vec3::Z * 0.11, 0.152, 0.05, 0.04, 9);
            } else {
                b.f(BRASS).mask(BRONS).lada(p, 0.13, 0.18, 0.10);
            }
        }
    }
}

fn window(b: &mut B, home: usize, close: bool) {
    let wood = TIMBER[home];
    let p = vec3(0., 1.39, 2.43);
    if home == BRINDLE {
        b.f(GLASS)
            .mask(GLOD)
            .ror(p, p + Vec3::Z * 0.09, 0.42, 0.42, 9);
        if close {
            b.f(BRASS)
                .mask(BRONS)
                .hjul(p + Vec3::Z * 0.11, 0.48, 0.09, 0.052, 12);
            // Echo the pierced sounding boards on the quay.
            for j in -2..=2 {
                let q = vec3(j as f32 * 0.29, 0.68, 2.396);
                let rim = |k: usize| {
                    let (y, x) = (TAU * (k % 8) as f32 / 8.).sin_cos();
                    q + vec3(0.09 * x, 0.09 * y, 0.)
                };
                for k in 0..8 {
                    b.f(DARK).tri(q, rim(k), rim(k + 1));
                }
            }
        }
    } else {
        b.f(wood).lada(p, 0.56, 0.59, 0.07);
        b.f(GLASS)
            .mask(GLOD)
            .lada(p + Vec3::Z * 0.1, 0.45, 0.48, 0.03);
        if close {
            b.f(wood).lada(p + Vec3::Z * 0.14, 0.04, 0.5, 0.042).lada(
                p + vec3(0., 0.1, 0.15),
                0.48,
                0.035,
                0.038,
            );
            b.f(PLINTH[home])
                .lada(p + vec3(0., -0.58, 0.1), 0.61, 0.071, 0.13);
        }
    }
}

// Pin the top edge of each streamer. The loose edge alone uses the
// existing cloth motion in the figure shader, with no extra mesh nodes.
fn pennant(b: &mut B, p: Vec3, width: f32, drop: f32) {
    let first = b.nat.p.len();
    let x = Vec3::X * width;
    let end = p - Vec3::Y * drop + Vec3::Z * 0.06;
    b.f(0xffebce)
        .mask(TYG)
        .duk(p - x, p + x, end + x * 0.55, end - x * 0.8);
    for i in first..b.nat.p.len() {
        if b.nat.p[i].y < p.y - 0.01 {
            b.nat.uv[i][0] = 6.;
        }
    }
}

// Glazed bell-shaped tile courses, an upturned tarred hull, a snowbound
// ridge and a pleated travelling canopy all share the same climb height.
fn roof(b: &mut B, home: usize, rise: f32, close: bool) {
    let sides = if close { 24 } else { 12 };
    let point = |j: usize, ring: usize| {
        let (x, z) = (TAU * (j % sides) as f32 / sides as f32).sin_cos();
        let pleat = (j * 12 / sides) % 2 == 0;
        let (rx, rz, h) = match home {
            KETTLE => [
                (2.94, 2.94, 0.0),
                (2.32, 2.32, 0.35),
                (1.72, 1.72, 0.81),
                (1.16, 1.16, 1.08),
            ][ring],
            BRINDLE => [
                (2.79, 3.01, 0.1 * z * z),
                (2.54, 2.87, 0.27 + 0.18 * z * z),
                (1.72, 2.77, 0.65 + 0.16 * z * z),
                (0.19, 2.66, 0.89 + 0.18 * z * z),
            ][ring],
            CROW => [
                (2.97, 2.97, 0.),
                (2.55, 2.77, 0.19),
                (1.32, 2.66, 0.71),
                (0.17, 2.35, 1.06),
            ][ring],
            _ => {
                let sag = if pleat { 0. } else { 0.24 };
                [
                    (3., 3., 0.25 - sag),
                    (2.16, 2.16, 0.28 - sag * 0.42),
                    (1., 1., 0.65),
                    (0.33, 0.33, 1.06),
                ][ring]
            }
        };
        vec3(x * rx, 2.27 + h * rise, z * rz)
    };
    for j in 0..sides {
        for ring in 0..3 {
            let (col, mask) = match (home, ring) {
                (KETTLE, 0) => (0xc54227, 0.),
                (KETTLE, 1) => (0x963735, 0.),
                (KETTLE, _) => (COPPER, BRONS),
                (BRINDLE, 0) => (0x174c57, 0.),
                (BRINDLE, 1) => (0x286d76, 0.),
                (BRINDLE, _) => (0x449a94, 0.),
                (CROW, 0) => (0x41607e, 0.),
                (CROW, _) => (0xe2f3fa, 0.),
                _ if (j * 12 / sides) % 2 == 0 => (0xffe7ac, 0.),
                _ => (0xffdabf, TYG),
            };
            let (a, c, d, e) = (
                point(j, ring),
                point(j + 1, ring),
                point(j + 1, ring + 1),
                point(j, ring + 1),
            );
            b.f(col).mask(mask).fyr(a, c, d, e);
            if close && (home == KETTLE || home == BRINDLE) && ring < 2 {
                b.f(TIMBER[home])
                    .fyr(e - Vec3::Y * 0.06, d - Vec3::Y * 0.06, d, e);
            }
            if close && j % 4 == 0 && home != CROW {
                b.f(if home == BRINDLE { TIMBER[home] } else { BRASS })
                    .mask(BRONS)
                    .ror(a, e, 0.04, 0.033, 4);
            }
        }
        let (a, c) = (point(j, 0), point(j + 1, 0));
        b.f(TIMBER[home])
            .fyr(a - Vec3::Y * 0.12, c - Vec3::Y * 0.12, c, a);
        b.tri(Vec3::Y * 2.18, c - Vec3::Y * 0.12, a - Vec3::Y * 0.12);
        b.f(if home == CROW { 0xf3f7ff } else { BRASS })
            .mask(if home == CROW { 0. } else { BRONS })
            .tri(Vec3::Y * (2.27 + 1.12 * rise), point(j, 3), point(j + 1, 3));
        if close && home == CROW && j % 3 != 1 {
            b.f(0xc3e6ee)
                .ror(a, a - Vec3::Y * (0.2 + 0.09 * (j % 3) as f32), 0.056, 0., 5);
        }
    }
}

fn stack(b: &mut B, base: Vec3, height: f32, close: bool) {
    let n = if close { 8 } else { 4 };
    let top = base + Vec3::Y * height;
    b.f(0x5e4650).kon(base, 0.41, 0.31, height - 0.09, n);
    b.f(COPPER)
        .mask(BRONS)
        .kon(top - Vec3::Y * 0.16, 0.36, 0.41, 0.14, n);
    b.f(DARK).kon(top - Vec3::Y * 0.03, 0.29, 0.29, 0.03, n);
    if close {
        b.f(0xff8234)
            .mask(GLOD)
            .kon(top - Vec3::Y * 0.28, 0.34, 0.34, 0.047, n);
    }
}

fn trade(b: &mut B, home: usize, inn: bool) {
    let p = vec3(0., 0.38, 2.51);
    b.f(TIMBER[home]).lada(p, 0.85, 0.09, 0.18);
    match home {
        KETTLE => {
            // Flour bags cinched below the neck. One was left open.
            for i in [-1, 0, 1] {
                let x = i as f32 * 0.53;
                let q = p + vec3(x, 0.36, 0.);
                b.f(0xe4c897).klot(q, vec3(0.31, 0.38, 0.255), 0, 0.12);
                b.f(0xb28152).kon(q + Vec3::Y * 0.24, 0.14, 0.18, 0.11, 7);
                if i == 0 {
                    b.f(0xffedc4)
                        .klot(q + Vec3::Y * 0.34, vec3(0.16, 0.061, 0.16), 0, 0.);
                }
            }
            if inn {
                pennant(b, vec3(-0.45, 2.08, 2.55), 0.21, 0.79);
            }
        }
        BRINDLE => {
            // Copper tide gauge, a marker at the high-water line and a
            // string of brightly painted floats hung to dry.
            b.f(COPPER)
                .mask(BRONS)
                .lada(p + vec3(-0.61, 0.92, 0.), 0.083, 0.79, 0.04);
            for j in 0..6 {
                b.f(if j == 4 { GLASS } else { 0xeed4b3 }).lada(
                    p + vec3(-0.56, 0.31 + 0.23 * j as f32, 0.06),
                    0.1,
                    0.019,
                    0.026,
                );
            }
            for i in 0..3 {
                let q = p + vec3(-0.2 + i as f32 * 0.4, 0.65 + 0.16 * i as f32, 0.);
                b.f(0xdaae76).ror(q, vec3(q.x, 2.19, 2.5), 0.018, 0.018, 4);
                b.f([0xd65c38, 0xeed795, 0x68c8ac][i])
                    .klot(q, vec3(0.13, 0.18, 0.13), 0, 0.);
            }
        }
        CROW => {
            // Rescue coil and a folded ladder.
            for i in 0..3 {
                b.f([0xe3b174, 0xb87e43, 0xe3b174][i]).hjul(
                    vec3(-0.31, 1.35, 2.49 + 0.06 * i as f32),
                    0.459,
                    0.076,
                    0.031,
                    9,
                );
            }
            b.f(BRASS)
                .mask(BRONS)
                .lada(vec3(-0.31, 1.84, 2.54), 0.055, 0.17, 0.1);
            for x in [0.34, 0.74] {
                b.f(0x845447).lada(vec3(x, 1.26, 2.47), 0.04, 0.82, 0.051);
            }
            for i in 0..4 {
                b.f(0xd19c68)
                    .lada(vec3(0.54, 0.7 + i as f32 * 0.35, 2.53), 0.24, 0.041, 0.038);
            }
        }
        _ => {
            // Leather saddle, fleece pad, two suspended stirrups.
            b.f(DARK).lada(vec3(0., 1.22, 2.5), 0.6, 0.09, 0.18);
            b.f(0xf4dca8)
                .klot(vec3(0., 1.35, 2.5), vec3(0.65, 0.23, 0.23), 0, 0.05);
            b.f(0x8c4031)
                .tapp(vec3(0., 1.37, 2.5), (0.52, 0.24), (0.43, 0.14), 0.21);
            for x in [-0.38, 0.38] {
                b.f(0x562b34).lada(vec3(x, 1.19, 2.69), 0.043, 0.37, 0.045);
                b.f(BRASS)
                    .mask(BRONS)
                    .hjul(vec3(x, 0.8, 2.69), 0.168, 0.045, 0.029, 8);
            }
        }
    }
}

fn kettle(b: &mut B, close: bool) {
    let p = vec3(0., 2.52, 2.64);
    b.f(TIMBER[KETTLE])
        .lada(p - Vec3::Y * 0.24, 0.62, 0.08, 0.12);
    b.f(COPPER)
        .mask(BRONS)
        .kon(p - Vec3::Y * 0.17, 0.31, 0.48, 0.22, 10)
        .kon(p + Vec3::Y * 0.05, 0.48, 0.31, 0.27, 10)
        .ror(
            p + vec3(0.36, 0.11, 0.),
            p + vec3(0.65, 0.37, 0.),
            0.127,
            0.073,
            6,
        );
    b.f(BRASS).mask(BRONS).hjul(
        p + Vec3::Y * 0.32,
        0.4,
        0.064,
        0.056,
        if close { 14 } else { 8 },
    );
    if close {
        for (x, y, z, dx, dy, dz) in [
            (-0.08, -0.158, 0.34, 0.034, 0.063, 0.49),
            (0.034, 0.063, 0.49, -0.086, 0.15, 0.43),
            (-0.086, 0.15, 0.43, 0.03, 0.32, 0.33),
        ] {
            b.f(DARK)
                .ror(p + vec3(x, y, z), p + vec3(dx, dy, dz), 0.036, 0.026, 4);
        }
    }
}

fn fishing_net(b: &mut B, close: bool) {
    let end = |x: f32| vec3(x, 3.24, 2.52);
    for s in [-1., 1.] {
        b.f(TIMBER[BRINDLE])
            .ror(vec3(0.78 * s, 2.16, 2.5), end(s), 0.065, 0.045, 5);
    }
    let n = if close { 8 } else { 4 };
    let knot = |i: i32, j: i32| {
        let t = i as f32 / n as f32;
        let x = 2. * t - 1.;
        let v = j as f32 / 4.;
        vec3(
            x * (1. - 0.24 * v),
            3.24 - 0.22 * (1. - x * x) - 0.58 * v,
            2.52 + 0.3 * v,
        )
    };
    for i in 0..n {
        b.f(0xecd08a)
            .ror(knot(i, 0), knot(i + 1, 0), 0.034, 0.034, 4);
        b.f(0xf79346).klot(knot(i, 0), Vec3::splat(0.083), 0, 0.);
        if close {
            for j in 0..4 {
                let (a, c, d, e) = (
                    knot(i, j),
                    knot(i + 1, j),
                    knot(i + 1, j + 1),
                    knot(i, j + 1),
                );
                for (u, v) in [(a, d), (c, e)] {
                    b.f(0xf3daaa).duk(
                        u - Vec3::X * 0.014,
                        u + Vec3::X * 0.014,
                        v + Vec3::X * 0.014,
                        v - Vec3::X * 0.014,
                    );
                }
            }
        }
    }
}

fn lookout(b: &mut B, close: bool) {
    b.f(TIMBER[CROW])
        .kon(vec3(0., 2.19, 2.67), 0.088, 0.052, 1.2, 6)
        .lada(vec3(0., 2.89, 2.71), 0.9, 0.05, 0.063);
    // Paired cut-out crow wings are a sign above the rescue house.
    for s in [-1., 1.] {
        b.f(0x222334).duk(
            vec3(0., 2.81, 2.79),
            vec3(0.4 * s, 3.25, 2.79),
            vec3(0.86 * s, 3.32, 2.76),
            vec3(0.53 * s, 3.08, 2.8),
        );
        if close {
            pennant(b, vec3(0.77 * s, 2.88, 2.79), 0.096, 0.5);
        }
    }
    b.f(0x232231)
        .klot(vec3(0., 2.98, 2.78), vec3(0.15, 0.22, 0.13), 0, 0.);
}

fn pipes(b: &mut B, p: Vec3, height: f32, close: bool) {
    let n = if close { 12 } else { 6 };
    for j in -1..=1 {
        let q = p + vec3(j as f32 * height * 0.28, 0., 0.);
        let h = height * (1. - (j as f32).abs() * 0.22);
        let r = height * 0.082;
        b.f(0x6a3645).kon(q, r, r * 0.77, h * 0.79, 6);
        b.f(BRASS)
            .mask(BRONS)
            .kon(q + Vec3::Y * h * 0.76, r * 1.1, r * 1.12, h * 0.039, 6);
        let rim = |k: usize| {
            let (x, z) = (TAU * (k % n) as f32 / n as f32).sin_cos();
            let d = if k % 2 == 0 { 1.6 } else { 1.15 };
            q + vec3(x * r * d, h, z * r * d)
        };
        let centre = q + Vec3::Y * h;
        for i in 0..n {
            b.f(if i % 2 == 0 { COPPER } else { BRASS })
                .mask(BRONS)
                .tri(centre - Vec3::Y * h * 0.22, rim(i + 1), rim(i));
            b.f(DARK).tri(centre, rim(i), rim(i + 1));
        }
    }
}

fn beacon(b: &mut B, home: usize, landmark: bool, close: bool) {
    let n = if close { 9 } else { 6 };
    let wood = TIMBER[home];
    let y = if landmark { 5.3 } else { 4.7 };
    b.f(PLINTH[home])
        .kon(-Vec3::Y * 0.9, 2.22, 1.86, y + 0.92, n);
    b.f(wood).kon(Vec3::Y * (y - 0.37), 1.87, 2.18, 0.41, n);
    b.f([0xff7733, 0x90efe4, GLASS, 0xffb051][home])
        .mask(GLOD)
        .kon(Vec3::Y * y, 1.49, 1.41, 0.94, n);
    b.f(BRASS)
        .mask(BRONS)
        .kon(Vec3::Y * (y + 0.92), 2.16, 1.86, 0.19, n);
    if close {
        for i in 0..4 {
            b.med(M4::ry(i as f32 * TAU / 4.), |b| {
                b.f(wood)
                    .tapp(vec3(0., -0.23, 1.83), (0.23, 0.21), (0.16, 0.12), y);
                b.f(wood).lada(vec3(0., y + 0.5, 1.64), 0.12, 0.54, 0.14);
                b.f(BRASS)
                    .mask(BRONS)
                    .lada(vec3(0., 2.94, 2.04), 0.26, 0.16, 0.086);
            });
        }
    }
    let base = Vec3::Y * (y + 1.08);
    let span = 9. - base.y;
    match home {
        KETTLE => {
            b.f(0x983023).kon(base, 1.95, 1.57, 0.61, n);
            for j in -1..=1 {
                stack(
                    b,
                    base + vec3(j as f32 * 0.94, 0.56, 0.),
                    span - 0.56 - (j as f32).abs() * 0.54,
                    close,
                );
            }
        }
        BRINDLE => {
            b.f(0x367d80)
                .tapp(base, (1.69, 1.47), (1.6, 0.23), span * 0.42);
            b.f(wood).kon(base, 0.15, 0.12, span, 5).ror(
                base + Vec3::Y * span * 0.82,
                base + vec3(1.94, span * 0.74, 0.),
                0.136,
                0.094,
                5,
            );
            b.f(BRASS)
                .mask(BRONS)
                .hjul(base + vec3(1.84, span * 0.66, 0.), 0.32, 0.121, 0.095, 7);
        }
        CROW if landmark => {
            b.f(wood).kon(base, 0.23, 0.115, span, 6).lada(
                base + Vec3::Y * span * 0.66,
                1.96,
                0.13,
                0.12,
            );
            for s in [-1., 1.] {
                let p = base + vec3(s * 1.02, span * 0.66 + 0.25, 0.);
                b.f(0x252031).klot(p, vec3(0.41, 0.28, 0.34), 0, 0.);
                b.f(0x252031).duk(
                    p,
                    p + vec3(0.38 * s, 0.42, 0.),
                    p + vec3(0.9 * s, 0.49, 0.09),
                    p + vec3(0.62 * s, 0.18, 0.13),
                );
            }
        }
        CROW => {
            b.f(0x405775).kon(base, 2.18, 1.78, span * 0.36, n);
            b.f(0xd4e8f4)
                .kon(base + Vec3::Y * span * 0.31, 1.91, 0.23, span * 0.69, n);
        }
        _ => pipes(b, base, span, close),
    }
    pennant(
        b,
        vec3(0., y + 0.92, 2.04),
        0.48,
        if landmark { 3. } else { 1.8 },
    );
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::{LA, Varld};

    #[test]
    fn old_rings_face_the_fire_and_stay_under_the_vertex_budget() {
        let world = Varld::ny();
        let mut silhouettes = std::collections::BTreeSet::new();
        for home in (0..4).filter(|&i| villages::plan(i).is_none()) {
            let at = by(home);
            let fire = vec3(at.x, 10., at.y);
            let mut work = [0; 5];
            let mut cost = [0; 2];
            world.objekt_nara(fire, 44., |o| {
                let Some(style) = style(o) else { return };
                assert_eq!(town(style), home);
                let front = M4::ry(facing(style, o)).v(Vec3::Z);
                assert!(
                    front.dot((fire - o.pos).normalize()) > 0.999,
                    "{o:?} {fire:?} {front:?}"
                );
                let landmark = (style - FIRST) % STRIDE == 4;
                match o.sort {
                    Objekt::Hydda if landmark => work[0] += 1,
                    Objekt::Hydda => work[1] += 1,
                    Objekt::Stall => work[2] += 1,
                    Objekt::Smedja => work[3] += 1,
                    Objekt::Torn if landmark => work[4] += 1,
                    _ => {}
                }
                let bound = o.hinder().unwrap();
                let mut count = [0; 2];
                for (lod, n) in count.iter_mut().enumerate() {
                    let mesh = crate::modeller::objekt(o.sort, style as u32 + lod as u32);
                    *n = mesh.p.len() / 3;
                    cost[lod] += *n;
                    assert!(mesh.n.iter().all(|n| n.is_normalized()));
                    for mask in [TYG, BRONS, GLOD] {
                        assert!(
                            mesh.uv.iter().any(|u| u[1] == mask),
                            "{home} {style} {:?} {mask}",
                            o.sort
                        );
                    }
                    let mut heights = [0; 16];
                    for p in mesh.p {
                        let top = o.pos.y + o.s * p.y;
                        let radius = o.s * p.x.hypot(p.z);
                        assert!(
                            p.is_finite() && top <= bound.y1 + 0.001 && radius <= bound.r + 0.6,
                            "{home} {style} {:?} {p}",
                            o.sort
                        );
                        if p.y > 2.25 {
                            let bin = ((p.x.atan2(p.z) / TAU + 0.5) * 16.) as usize % 16;
                            heights[bin] = heights[bin].max((p.y * 20.) as i32);
                        }
                    }
                    if work[0] == 1 && o.sort == Objekt::Hydda && landmark && lod == 1 {
                        assert!(
                            silhouettes.insert(heights),
                            "Repeated square landmark for home {home}"
                        );
                    }
                }
                assert!(count[0] < count[1]);
            });
            assert_eq!(work, [1, 6, 1, 1, 1], "{home}");
            eprintln!("Home {home} triangles across all buildings {cost:?}");
            assert!(cost[0] < 7200 && cost[1] < 24500);
        }
        let leth = vec3(LA.x, 11., LA.y);
        world.objekt_nara(leth, 44., |o| assert!(style(o).is_none()));
    }

    /// The ring locked every door to the fire in the middle. In a planned
    /// village the door belongs to the street in front of it instead.
    #[test]
    fn planned_houses_open_on_their_street_and_keep_their_outline() {
        let world = Varld::ny();
        for home in (0..4).filter(|&i| villages::plan(i).is_some()) {
            let at = by(home);
            let mut seen = [0; 2];
            world.objekt_nara(vec3(at.x, 10., at.y), 150., |o| {
                let Some(style) = style(o) else { return };
                seen[(o.sort == Objekt::Torn) as usize] += 1;
                if o.sort != Objekt::Torn && o.pos.distance(vec3(at.x, 10., at.y)) < 84. {
                    let front = M4::ry(facing(style, o)).v(Vec3::Z) * (o.s * 2.6 + 2.);
                    let door = vec2(o.pos.x + front.x, o.pos.z + front.z);
                    assert!(villages::off_street(door) < 4.5, "{o:?}");
                }
                let bound = o.hinder().unwrap();
                let mesh = |lod: u32| crate::modeller::objekt(o.sort, style as u32 + lod);
                for (lod, most) in [(0, 1500), (1, 9000)] {
                    let m = mesh(lod);
                    assert!(m.p.len() / 3 < most, "{:?} {style} {lod}: {}", o.sort, m.p.len() / 3);
                    assert!(m.n.iter().all(|n| n.is_normalized()));
                    for p in m.p {
                        assert!(
                            o.pos.y + o.s * p.y <= bound.y1 + 0.12 && o.s * p.x.hypot(p.z) <= bound.r + 0.7,
                            "{:?} {style} {lod} {}", o.sort, p * o.s
                        );
                    }
                }
            });
            assert_eq!(seen, [villages::houses(home).unwrap().len(), (0..).map_while(|n| villages::pier(home, n)).count()]);
        }
    }
}
