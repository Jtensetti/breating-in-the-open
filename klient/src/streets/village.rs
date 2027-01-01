//! What stands between the houses of a planned home village: flagstones, yard
//! walls, chimneys, bread tables and the aqueduct. `villages.rs` owns where.
use super::*;
use karna::varld::villages::{self, Kind, Piece};
use modeller::hometowns::kettle::{loaf, masonry};
use std::f32::consts::{PI, TAU};

const FLAG: [u32; 7] = [0xa8927a, 0x98826f, 0xb39f86, 0x8b7768, 0x9f8c78, 0x80706a, 0xab9b84];
const STONE: [u32; 5] = [0x85756c, 0x786a65, 0x948375, 0x675b5f, 0x9d8c7c];
const WOOD: [u32; 3] = [0x7a5136, 0x8a5f3f, 0x6b4630];

fn pick<const N: usize>(of: [u32; N], a: i32, b: i32) -> u32 { of[((hash(a, b) * N as f32) as usize).min(N - 1)] }

/// Whether any part of a planned village reaches this 32 m block.
pub(super) fn here(x: i32, z: i32) -> bool {
    let p = (vec2(x as f32, z as f32) + Vec2::splat(0.5)) * BIT;
    (0..4).any(|i| villages::plan(i).is_some() && karna::varld::by(i).distance_squared(p) < 176. * 176.)
}

pub(super) fn draw(b: &mut B, world: &Varld, origin: Vec3, x: i32, z: i32, lod: u8) {
    for piece in villages::pieces().iter().filter(|p| owns(x, z, p.at)) {
        b.med(M4::flytt(piece.at - origin).mul(&M4::ry(-piece.rot)), |b| stand(b, piece, lod == 0));
    }
    if lod < 2 { flags(b, world, origin, lod == 0); }
}

/// Irregular flags with open joints, thinning out where the street meets the yard.
fn flags(b: &mut B, world: &Varld, origin: Vec3, near: bool) {
    const SIDE: f32 = 16. / 15.;
    let n = (BIT / SIDE).round() as i32;
    let (ox, oz) = ((origin.x / SIDE).round() as i32, (origin.z / SIDE).round() as i32);
    // Neighbouring stones share their corners, and the joint is cut from both.
    let corner = |i: i32, j: i32| {
        let (u, w) = (hash(i * 7 + 3, j * 13) - 0.5, hash(i * 11, j * 5 + 9) - 0.5);
        vec2(i as f32 + 0.56 * u, j as f32 + 0.56 * w) * SIDE
    };
    for j in oz..oz + n {
        for i in ox..ox + n {
            let q = [corner(i, j), corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j)];
            let mid = (q[0] + q[1] + q[2] + q[3]) * 0.25;
            let off = villages::off_street(mid);
            if off > 0.9 || off > -0.5 && hash(i * 3, j * 31) < (off + 0.5) / 1.4 { continue; }
            let lift = if near { 0.045 + 0.03 * hash(i, j) } else { 0.04 };
            let tilt = 0.02 * (hash(i + 5, j) - 0.5);
            let seat = |p: Vec2, y: f32| vec3(p.x, world.hojd(p.x, p.y, false) + y, p.y) - origin;
            let inset = |k: usize, d: f32| { let p = q[k]; p + (mid - p).normalize_or_zero() * d };
            let top: [Vec3; 4] = std::array::from_fn(|k| seat(inset(k, 0.075), lift + if k < 2 { tilt } else { -tilt }));
            // A draught pulls flour from the south oven to the lift. It whitens the stones.
            let (a, c) = (vec2(12.5, 577.5), vec2(12., 562.));
            let t = ((mid - a).dot(c - a) / (c - a).length_squared()).clamp(0., 1.);
            let flour = a.lerp(c, t).distance(mid) < 1.3;
            b.f(if flour { 0xc8baa2 } else { pick(FLAG, i * 5, j * 3) }).fyr(top[0], top[1], top[2], top[3]);
            if near {
                // A worn rim, cool where the light does not reach.
                b.f(0x7b6a70);
                for k in 0..4 {
                    let m = (k + 1) % 4;
                    b.fyr(seat(inset(k, 0.02), -0.05), seat(inset(m, 0.02), -0.05), top[m], top[k]);
                }
            }
        }
    }
}

fn stand(b: &mut B, piece: &Piece, near: bool) {
    let (w, d, h) = (piece.half.x, piece.half.y, piece.tall);
    let salt = (piece.at.x * 7.) as i32 ^ (piece.at.z * 13.) as i32;
    match piece.kind {
        Kind::Chimney => {
            // Stout at the roof, drawn in towards a corbelled lip and a tiled cowl.
            let open = |_: f32, _: f32| false;
            masonry(b, (w, 2.), (w * 0.78, h - 0.75), 0.8 * w.min(1.1), near, &open);
            masonry(b, (w * 0.86, h - 0.75), (w * 0.98, h - 0.35), 0.8 * w.min(1.1), near, &open);
            b.f(0x5c4a50).kon(Vec3::Y * (h - 0.35), w * 0.86, w * 0.74, 0.3, 10);
            b.f(0x2b2026).kon(Vec3::Y * (h - 0.06), w * 0.56, w * 0.5, 0.06, 10);
            if near && w > 0.9 { b.f(0xb87840).mask(crate::kit::BRONS).kon(Vec3::Y * h * 0.68, w * 0.93, w * 0.92, 0.12, 14); }
        }
        Kind::Wall => {
            if !near { b.f(pick(STONE, salt, 1)).lada(Vec3::Y * (h * 0.5 - 0.3), w, h * 0.5 + 0.3, d); return; }
            b.f(0x54464c).lada(Vec3::Y * (h * 0.4 - 0.3), w, h * 0.4 + 0.3, d * 0.7);
            for c in 0..3 {
                let n = (w * 2. / 0.52).round().max(1.) as i32;
                for k in 0..n {
                    let j = |m: i32| hash(salt + k * 5 + m, c * 7 + m) - 0.5;
                    let x = -w + 2. * w * (k as f32 + 0.5 + 0.24 * (c % 2) as f32 * if k + 1 < n { 1. } else { 0. }) / n as f32;
                    b.f(pick(STONE, salt + k, c)).tapp(vec3(x, c as f32 * 0.29 - 0.06, 0.03 * j(1)), (w / n as f32 * 1.02, d * (1. + 0.14 * j(2))), (w / n as f32 * 0.9, d * (0.9 + 0.1 * j(3))), 0.285);
                }
            }
            for k in 0..3 {
                let x = (k as f32 - 1.) * w * 0.66;
                b.f(pick(STONE, salt + 3, k)).tapp(vec3(x, h - 0.22, 0.), (w * 0.325, d * 1.24), (w * 0.3, d * 1.1), 0.15 + 0.05 * hash(salt, k));
            }
            if salt & 3 == 0 {
                for k in 0..7 { b.f([0xf2c4bf, 0x6f8f4c, 0xe58c96, 0x5f7f45][k % 4]).klot(vec3((hash(salt, k as i32) - 0.5) * 1.6 * w, h - 0.1 - 0.5 * hash(k as i32, salt), d * 1.1), vec3(0.16, 0.12, 0.08), 0, 0.25); }
            }
        }
        Kind::Table => {
            for s in [-1., 1.] { for t in [-1., 1.] { b.f(WOOD[2]).tapp(vec3(s * (w - 0.14), -0.5, t * (d - 0.1)), (0.05, 0.05), (0.06, 0.06), h + 0.42); } }
            for k in -1..=1 { b.f(WOOD[(k + 1) as usize]).lada(vec3(0., h - 0.045, k as f32 * d * 0.66), w, 0.045, d * 0.32); }
            b.f(0xf1e5cf).lada(vec3(w * 0.62, h + 0.004, 0.), w * 0.3, 0.006, d * 1.01);
            if !near { b.f(0xc98742).lada(vec3(-w * 0.2, h + 0.09, 0.), w * 0.6, 0.09, d * 0.7); return; }
            // The cloth hangs over the front with its two red stripes.
            b.hung(|b| {
            b.fyr(vec3(w * 0.32, h - 0.42, d * 1.06), vec3(w * 0.92, h - 0.36, d * 1.06), vec3(w * 0.92, h, d * 1.02), vec3(w * 0.32, h, d * 1.02));
            b.f(0xb2392f);
            for x in [0.38, 0.84] { b.fyr(vec3(w * x, h - 0.40, d * 1.065), vec3(w * (x + 0.04), h - 0.40, d * 1.065), vec3(w * (x + 0.04), h, d * 1.03), vec3(w * x, h, d * 1.03)); }
            });
            for k in 0..8 { loaf(b, vec3(w * (-0.82 + 0.3 * (k % 4) as f32), h + if k > 5 { 0.14 } else { 0. }, if k < 4 { -0.2 } else { 0.18 }), 0.19, salt + k); }
        }
        Kind::Barrel => {
            let n = if near { 12 } else { 7 };
            b.f(WOOD[1]).kon(Vec3::ZERO, w * 0.8, w, h * 0.5, n).kon(Vec3::Y * h * 0.5, w, w * 0.8, h * 0.5, n);
            b.f(0x5a4a50).mask(crate::kit::BRONS);
            for y in [0.14, 0.34, 0.62, 0.82] { b.kon(Vec3::Y * h * y, w * (0.87 + 0.5 * y * (1. - y)), w * (0.87 + 0.5 * y * (1. - y)), 0.05, n); }
            b.f(WOOD[2]).kon(Vec3::Y * (h - 0.03), w * 0.72, w * 0.72, 0.035, n);
        }
        Kind::Logs => {
            let rows = if near { 5 } else { 1 };
            if !near { b.f(WOOD[0]).lada(Vec3::Y * h * 0.5, w, h * 0.5, d); return; }
            for r in 0..rows { for k in 0..(9 - r % 2) {
                let p = vec3(-w + 0.14 + 0.27 * (k as f32 + 0.5 * (r % 2) as f32), 0.13 + 0.235 * r as f32, 0.);
                b.f(pick(WOOD, salt + k, r)).ror(p - Vec3::Z * d, p + Vec3::Z * d, 0.13, 0.125, 6);
                b.f(0xd8b180).ror(p + Vec3::Z * d, p + Vec3::Z * (d + 0.012), 0.105, 0.1, 6);
            } }
        }
        Kind::Sacks => for k in 0..4 {
            let p = vec3((k as f32 - 1.5) * 0.42 + if k == 3 { -0.62 } else { 0. }, if k == 3 { 0.62 } else { 0.29 }, 0.08 * (k % 2) as f32);
            b.f([0xe4c897, 0xd8b985, 0xecd5aa, 0xdfc290][k]).klot(p, vec3(0.3, 0.33, 0.26), if near { 1 } else { 0 }, 0.05);
            if near { b.f(0xa97c50).kon(p + Vec3::Y * 0.27, 0.07, 0.13, 0.12, 6); }
        },
        Kind::Cart => {
            let bed = 0.78;
            for k in -2..=2 { b.f(WOOD[(k + 2) as usize % 3]).lada(vec3(0., bed, k as f32 * d * 0.38), w, 0.045, d * 0.18); }
            for s in [-1., 1.] {
                b.f(WOOD[1]).lada(vec3(0., bed + 0.24, s * d * 0.94), w, 0.1, 0.03);
                b.f(WOOD[2]).ror(vec3(w, bed - 0.06, s * d * 0.6), vec3(w + 1.5, 0.35, s * d * 0.5), 0.05, 0.04, 5);
                b.med(M4::flytt(vec3(-0.25, 0.56, s * (d + 0.08))), |b| {
                    b.f(0x54392c).hjul(Vec3::ZERO, 0.56, 0.09, 0.045, if near { 14 } else { 8 });
                    b.f(WOOD[0]).ror(-Vec3::Z * 0.08, Vec3::Z * 0.08, 0.1, 0.1, 6);
                    if near { for k in 0..8 { let a = k as f32 * 0.785; b.ror(Vec3::ZERO, vec3(a.cos(), a.sin(), 0.) * 0.5, 0.03, 0.026, 4); } }
                });
            }
            if near { for k in 0..9 { loaf(b, vec3(-w * 0.7 + 0.4 * (k % 4) as f32, bed + 0.05 + 0.15 * (k / 8) as f32, -0.38 + 0.36 * (k / 4) as f32), 0.21, salt + k); } }
        }
        Kind::Basin => {
            let n = if near { 14 } else { 9 };
            for k in 0..n {
                let a = TAU * k as f32 / n as f32;
                b.med(M4::ry(a), |b| {
                    let half = w * (TAU / n as f32 * 0.5).tan() * 0.97;
                    b.f(pick(STONE, k, 5)).tapp(vec3(0., -0.5, w - 0.2), (half, 0.24), (half * 0.96, 0.2), h + 0.4);
                    b.f(pick(STONE, k, 8)).lada(vec3(0., h - 0.06, w - 0.16), half, 0.07, 0.28);
                });
            }
        }
        Kind::Deck => aqueduct(b, piece, near),
    }
}

/// One arch and its stretch of channel. Local x runs along the water.
fn aqueduct(b: &mut B, piece: &Piece, near: bool) {
    let (w, d, h) = (piece.half.x, piece.half.y, piece.tall);
    let salt = (piece.at.x * 3.) as i32;
    // The pier takes the first metre on each side.
    let (span, rise) = (w - 1.55, 2.5_f32.min(w * 0.55));
    let n = if near { 13 } else { 7 };
    let curve = |k: usize, r: f32| { let a = PI * k as f32 / n as f32; vec3(-a.cos() * (span + r), a.sin() * (rise + r) - rise - 0.12, 0.) };
    for k in 0..n {
        let (p, q) = (curve(k, 0.), curve(k + 1, 0.));
        let (pp, qq) = (curve(k, 0.42), curve(k + 1, 0.42));
        b.f(pick(STONE, k as i32, salt));
        for s in [-1., 1.] {
            let z = Vec3::Z * s * (d + 0.05);
            let wall = Vec3::Z * s * d * 0.96;
            let up = |v: Vec3| v.with_y(0.);
            if s > 0. {
                b.f(pick(STONE, k as i32, salt)).fyr(p + z, q + z, qq + z, pp + z);
                b.f(pick(STONE, k as i32 * 3, salt + 1)).fyr(pp + wall, qq + wall, up(qq) + wall, up(pp) + wall);
            } else {
                b.f(pick(STONE, k as i32, salt)).fyr(q + z, p + z, pp + z, qq + z);
                b.f(pick(STONE, k as i32 * 3, salt + 1)).fyr(qq + wall, pp + wall, up(pp) + wall, up(qq) + wall);
            }
        }
        let z = Vec3::Z * (d + 0.05);
        b.f(0x7b6a70).fyr(p - z, q - z, q + z, p + z);
    }
    // String course, two kerbs and the bed of the channel.
    let blocks = (w * 2. / if near { 1.1 } else { 3. }).round().max(1.) as i32;
    for k in 0..blocks {
        let (x, half) = (-w + 2. * w * (k as f32 + 0.5) / blocks as f32, w / blocks as f32 * 0.985);
        b.f(pick(STONE, k + 9, salt)).lada(vec3(x, 0.12, 0.), half, 0.14, d + 0.14);
        b.f(pick(STONE, k, salt + 4)).lada(vec3(x, 0.45, 0.), half, 0.2, d * 0.98);
        for s in [-1., 1.] { b.f(pick(STONE, k * 2 + s as i32, salt + 6)).lada(vec3(x, h - 0.28, s * (d - 0.14)), half, 0.28, 0.15 + 0.01 * (k % 2) as f32); }
    }
    if !near { return; }
    for k in 0..46 {
        let j = |m: i32| hash(salt + k * 3 + m, k + m * 17);
        let s = if j(1) < 0.6 { -1. } else { 1. };
        // A few climbers, each a trail of leaves with its flowers inside.
        let root = (k / 9) as f32;
        let c = if j(1) * 7. % 1. < 0.6 { [0x5f7f45, 0x71904f, 0x4f6f3e][k as usize % 3] } else { [0xf3cdc8, 0xe9909c][k as usize % 2] };
        let x = (hash(salt, k / 9) * 2. - 1. + 0.16 * (j(2) - 0.5) * root.max(1.)) * w * 0.9;
        b.f(c).klot(vec3(x, h + 0.05 - (k % 9) as f32 * 0.2, s * (d + 0.06)), vec3(1.3, 1., 0.6) * (0.1 + 0.13 * j(5)), 0, 0.3);
    }
}

/// After dark the door lanterns light the step and the paving before them.
pub fn lanterns(p: Vec3, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
    for h in (0..4).filter_map(villages::houses).flatten() {
        if h.at.distance_squared(vec2(p.x, p.z)) > 30. * 30. { continue; }
        let Some((a, r)) = crate::modeller::hometowns::kettle::lantern(h.house) else { continue };
        let (s, c) = (a + h.yaw).sin_cos();
        let q = h.at + vec2(s, c) * (r + 1.) + vec2(c, -s) * 0.86;
        let at = vec3(q.x, karna::varld::surface_floor(h.at.x, h.at.y) + 1.9, q.y);
        lights.push((p.distance(at), at, 0xffb35e, super::LAMP_RANGE));
    }
}

/// The fire in every oven and forge near the traveller, and the point in
/// front of the arch from which it lights the street.
pub fn ovens(p: Vec3) -> impl Iterator<Item = (Vec3, Vec3)> {
    use karna::varld::villages::House;
    (0..4).filter_map(villages::houses).flatten()
        .filter(move |h| matches!(h.house, House::Oven | House::Forge) && h.at.distance_squared(vec2(p.x, p.z)) < 45. * 45.)
        .map(|h| {
            let out = vec2(h.yaw.sin(), h.yaw.cos());
            let q = h.at + out * (2.6 * h.s - 0.2);
            let fire = vec3(q.x, karna::varld::surface_floor(q.x, q.y) + 1.15, q.y);
            (fire, fire + vec3(out.x * 1.5, 0.75, out.y * 1.5))
        })
}

/// Where smoke leaves and water falls, for the scripts that move them.
pub fn flows(i: usize) -> VarArray {
    let mut smoke = PackedVector3Array::new();
    let mut water = PackedVector3Array::new();
    let home = karna::varld::by(i.min(3));
    for p in villages::pieces().iter().filter(|p| home.distance_squared(vec2(p.at.x, p.at.z)) < 160. * 160.) {
        match p.kind {
            Kind::Chimney => smoke.push(v3(p.at + Vec3::Y * p.tall)),
            // Both ends of every stretch, then the basin below the last one.
            Kind::Deck => for s in [-1., 1.] {
                let (y, x) = p.rot.sin_cos();
                water.push(v3(p.at + vec3(x, 0., y) * s * (p.half.x - 0.6) + Vec3::Y * 0.85));
            },
            Kind::Basin => water.push(v3(p.at + Vec3::Y * (p.tall - 0.14))),
            _ => {}
        }
    }
    varray![&smoke, &water]
}
