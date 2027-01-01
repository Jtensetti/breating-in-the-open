//! What stands between the houses of a planned home village: flagstones, yard
//! walls, chimneys, bread tables and the aqueduct. `villages.rs` owns where.
use super::*;
use karna::varld::villages::{self, House, Kind, Piece};
use modeller::hometowns::gabled::{self, STONE as WALLS, blocks, climber, streamer};
use modeller::hometowns::kettle::{arch, loaf, masonry, panel};
use std::f32::consts::{PI, TAU};

const FLAG: [[u32; 7]; villages::COUNT] = [
    [0xa8927a, 0x98826f, 0xb39f86, 0x8b7768, 0x9f8c78, 0x80706a, 0xab9b84],
    [0xa89c7e, 0x98906f, 0xb8a985, 0x8b8a68, 0xa3946f, 0x868366, 0xb0a47e],
    [0x85828c, 0x74727d, 0x94919a, 0x696772, 0x7f7c87, 0x62606b, 0xa3a3ae],
    [0xdcc098, 0xcfae82, 0xe6cda6, 0xc4a277, 0xd8b98e, 0xbf9d76, 0xe0c69c],
    [0xd3c4a8, 0xc4b399, 0xddcfb4, 0xb7a794, 0xcbb99c, 0xaf9f90, 0xd8c8a8],
];
const STONE: [u32; 5] = [0x85756c, 0x786a65, 0x948375, 0x675b5f, 0x9d8c7c];
const WOOD: [u32; 3] = [0x7a5136, 0x8a5f3f, 0x6b4630];

fn pick<const N: usize>(of: [u32; N], a: i32, b: i32) -> u32 { of[((hash(a, b) * N as f32) as usize).min(N - 1)] }

/// Whether any part of a planned village reaches this 32 m block.
pub(super) fn here(x: i32, z: i32) -> bool {
    let p = (vec2(x as f32, z as f32) + Vec2::splat(0.5)) * BIT;
    (0..villages::COUNT).any(|i| villages::home(i).distance_squared(p) < 176. * 176.)
}

pub(super) fn draw(b: &mut B, world: &Varld, origin: Vec3, x: i32, z: i32, lod: u8) {
    for piece in villages::pieces().iter().filter(|p| owns(x, z, p.at)) {
        // Nothing small shows from the next hill.
        if lod > 1 && matches!(piece.kind, Kind::Sacks | Kind::Barrel | Kind::Lilies | Kind::Reeds | Kind::Table | Kind::Rack | Kind::Logs) { continue; }
        b.med(M4::flytt(piece.at - origin).mul(&M4::ry(-piece.rot)), |b| stand(b, world, piece, lod == 0));
    }
    if lod < 2 { flags(b, world, origin, lod == 0); }
}

/// Irregular flags with open joints, thinning out where the street meets the yard.
fn flags(b: &mut B, world: &Varld, origin: Vec3, near: bool) {
    const SIDE: f32 = 16. / 15.;
    let n = (BIT / SIDE).round() as i32;
    let home = (0..villages::COUNT).min_by(|&a, &c| { let d = |i: usize| villages::home(i).distance_squared(vec2(origin.x, origin.z)); d(a).total_cmp(&d(c)) }).unwrap();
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
            // The square of Leth has a band of colour for each road that meets there.
            let from = mid - karna::varld::LA;
            let band = from.y.atan2(from.x).rem_euclid(TAU) / TAU * 8.;
            let road = from.length() < 15. && from.length() > 3. && (band.fract() - 0.5).abs() < 0.34 * (1. - from.length() / 17.);
            b.f(if flour { 0xc8baa2 } else if road { [0xb9654a, 0x5b8a8c, 0xcfa255, 0x84667a][band as usize % 4] } else { pick(FLAG[home], i * 5, j * 3) }).fyr(top[0], top[1], top[2], top[3]);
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

fn stand(b: &mut B, world: &Varld, piece: &Piece, near: bool) {
    let (w, d, h) = (piece.half.x, piece.half.y, piece.tall);
    let salt = (piece.at.x * 7.) as i32 ^ (piece.at.z * 13.) as i32;
    let home = piece.home;
    let stone = WALLS[home];
    let none = |_: f32, _: f32| false;
    // The ground below a point of the piece, in its own frame.
    let below = |x: f32, z: f32| { let (s, c) = piece.rot.sin_cos(); world.hojd(piece.at.x + x * c - z * s, piece.at.z + x * s + z * c, false) - piece.at.y };
    match piece.kind {
        Kind::Roof => {}
        Kind::Chimney if home > 0 => {
            let low = h - if home == 3 { 2. } else { 3.4 };
            for k in 0..4 { b.med(M4::ry(k as f32 * PI * 0.5), |b| blocks(b, home, (w, d), (low, h - 0.2), 0.42, near, &none)); }
            b.f(pick(stone, 1, 3)).lada(vec3(0., h - 0.12, 0.), w + 0.1, 0.1, d + 0.1);
            b.f(0x2b2026).lada(vec3(0., h, 0.), w * 0.6, 0.06, d * 0.6);
            if home == 2 { b.f(0xe9f1fb).lada(vec3(0., h - 0.01, 0.), w + 0.1, 0.05, d * 0.2); }
        }
        Kind::Quay => {
            // Long courses with a proud coping. The lowest ones are wet and green.
            let n = if near { 2 } else { 1 };
            for (y0, y1, c) in [(0., h * 0.48, [0x6f7350, 0x62694a]), (h * 0.48, h - 0.18, [stone[1], stone[3]])] {
                let rows = if near { 2 } else { 1 };
                for r in 0..rows { for k in 0..n {
                    let (a, e) = (y0 + (y1 - y0) * r as f32 / rows as f32, (y1 - y0) / rows as f32);
                    let x = -w + 2. * w * (k as f32 + 0.5) / n as f32;
                    b.f(c[((k + r) % 2) as usize]).lada(vec3(x, a + e * 0.5, 0.), w / n as f32 * 0.985, e * 0.485, d * (0.92 + 0.07 * hash(salt + k, r)));
                } }
            }
            for k in 0..n { b.f(pick(stone, salt + k, 8)).lada(vec3(-w + 2. * w * (k as f32 + 0.5) / n as f32, h - 0.08, 0.), w / n as f32 * 0.98, 0.1, d + 0.08); }
        }
        Kind::Arcade if home == villages::TRADE && w < 1.5 => {
            for k in 0..4 { b.med(M4::ry(k as f32 * PI * 0.5), |b| { let (w, d) = if k % 2 == 0 { (w, d) } else { (d, w) }; blocks(b, home, (w, d), (-1.5, h), 1.2, near, &|_, _| false); }); }
            for y in [0.5, h - 2.9] { b.f(stone[2]).lada(Vec3::Y * y, w + 0.18, 0.2, d + 0.18); }
        }
        Kind::Arcade if home == villages::TRADE => {
            // The high quay: vaults for the cargo below, or a mouth of the bridge.
            let bridge = w > 3.;
            let (span, y) = if bridge { (2.55, h - 5.) } else { (1.2, 2.1_f32.min(h * 0.4)) };
            blocks(b, home, (w, d), (-0.8, h - 0.3), 1.15, near, &|x, at| x.abs() < span + 0.2 && at < y + span * 0.9);
            arch(b, span, -0.8, y, d + 0.02, 0.34, near, &stone);
            b.f(if bridge { 0x2c2c38 } else { 0x6b4630 });
            panel(b, span, -0.8, y, d + 0.01, 9);
            if !bridge {
                b.f(0x33232b).lada(vec3(0., (y + span) * 0.5, d + 0.03), 0.03, (y + span) * 0.5, 0.02);
                for k in [0.6, y] { b.lada(vec3(0., k, d + 0.03), span * 0.92, 0.05, 0.02); }
                // A lit room over the vault.
                if h > 7.4 && salt & 1 == 0 { b.med(M4::flytt(vec3(0., 4.1, 0.)), |b| {
                    arch(b, 0.42, 1.2, 1.95, d + 0.03, 0.16, near, &stone);
                    b.f(0xffc878).mask(crate::bygg::LAMP_PANE);
                    panel(b, 0.42, 1.2, 1.95, d + 0.05, 6);
                }); }
                b.f(stone[0]).lada(vec3(0., 4.25_f32.min(h * 0.6), d + 0.05), w, 0.12, 0.1);
            }
            b.f(stone[2]).lada(vec3(0., h - 0.16, 0.06), w + 0.01, 0.17, d + 0.12);
            for s in [-1., 1.] { b.f(pick(stone, salt + 2, 1)).fyr(vec3(s * w, -0.8, -d * s), vec3(s * w, -0.8, d * s), vec3(s * w, h, d * s), vec3(s * w, h, -d * s)); }
            if near && !bridge && salt % 3 == 0 { climber(b, w * 0.72, d + 0.05, h * 0.9, [0x5f7f45, 0x71904f, 0x86a04c, 0x4f6f3e, 0x9fb05a], 18); }
        }
        Kind::Crane => {
            // Frame, platform and winch. The jib and its load belong to `sodra.gd`, which moves them.
            let n = if near { 7 } else { 4 };
            for s in [-1., 1.] { for t in [-1., 1.] {
                b.f(WOOD[2]).ror(vec3(s * 1.5, -0.4, t * 1.5), vec3(s * 0.34, h + 3.2, t * 0.34), 0.2, 0.15, n);
                b.f(WOOD[0]).lada(vec3(s * 1.45, 0.12, 0.), 0.18, 0.18, 1.7).lada(vec3(0., 0.12, t * 1.45), 1.7, 0.18, 0.18);
            } }
            for y in [1.6, 3.4, h] { let r = 1.4 - 0.14 * y; b.f(WOOD[1]); for s in [-1., 1.] { b.lada(vec3(s * r, y, 0.), 0.1, 0.12, r).lada(vec3(0., y, s * r), r, 0.12, 0.1); } }
            b.f(0x5d4232).ror(-Vec3::Y * 0.4, Vec3::Y * (h + 0.2), 0.38, 0.34, n);
            b.f(0xd9a05a).mask(crate::kit::BRONS).kon(Vec3::Y * (h - 0.1), 0.46, 0.46, 0.22, n + 3);
        }
        Kind::Arcade => {
            // A terrace is carried on a blind arch with a cool room behind it.
            blocks(b, home, (w, d - 0.1), (-0.6, h - 0.15), 0.85, near, &|x, y| x.abs() < 1.15 && y < h * 0.8);
            let y = (h * 0.42).min(1.7);
            arch(b, 1.05, -0.3, y, d - 0.05, 0.3, near, &stone);
            b.f(0x8a6650);
            panel(b, 1.05, -0.3, y, d - 0.06, 8);
            b.f(0x4a3038);
            panel(b, 0.86, -0.3, y - 0.08, d - 0.04, 8);
            b.f(0xf2dfba).lada(vec3(0., h - 0.06, 0.), w + 0.02, 0.13, d + 0.1);
            for x in [-1.4, 0., 1.4] { b.f(pick(stone, salt, x as i32)).lada(vec3(x, h + 0.32, d * 0.62), 0.66, 0.26, 0.2); }
            for s in [-1., 1.] { b.f(pick(stone, salt + 2, 1)).fyr(vec3(s * w, -0.6, -d * s), vec3(s * w, -0.6, d * s), vec3(s * w, h, d * s), vec3(s * w, h, -d * s)); }
            if near && salt & 1 == 0 { climber(b, w * 0.7, d - 0.02, h * 0.95, [0x5f7f45, 0x71904f, 0xa9552f, 0x4f6f3e, 0xc06a38], 16); }
        }
        Kind::Jetty | Kind::Stage => {
            let stage = piece.kind == Kind::Stage;
            let n = if near { (w * 2. / 0.34) as i32 } else { 3 };
            for k in 0..n { b.f(pick([0x8a6a4c, 0x7a5c42, 0x96765a, 0x6b4f3a], salt + k, 2)).lada(vec3(-w + 2. * w * (k as f32 + 0.5) / n as f32, h - 0.05, 0.02 * (hash(k, salt) - 0.5)), w / n as f32 * 0.94, 0.05, d + 0.06 * hash(salt, k)); }
            b.f(WOOD[2]);
            for s in [-1., 1.] { b.lada(vec3(0., h - 0.2, s * d * 0.86), w, 0.1, 0.09); }
            let posts = if stage { 4 } else { 3 };
            for k in 0..posts { for s in [-1., 1.] {
                let x = -w * 0.94 + 1.88 * w * k as f32 / (posts - 1) as f32;
                let foot = if stage { below(x, s * d * 0.86) } else { -3.2 };
                b.f(WOOD[2]).ror(vec3(x, foot - 0.4, s * d * 0.86), vec3(x, if stage { h - 0.1 } else { h + 0.55 }, s * d * 0.86), 0.15, 0.13, if near { 7 } else { 4 });
                if stage && foot < -1.4 && k + 1 < posts { let step = 1.88 * w / (posts - 1) as f32; b.ror(vec3(x, (foot * 0.6).max(-3.), s * d * 0.86), vec3(x + step, h - 0.25, s * d * 0.86), 0.08, 0.08, 4).ror(vec3(x + step, (foot * 0.6).max(-3.), s * d * 0.86), vec3(x, h - 0.25, s * d * 0.86), 0.08, 0.08, 4); }
                // A rail wherever there is something to fall down.
                if stage && foot < -0.9 {
                    b.f(WOOD[1]).lada(vec3(x, h + 0.5, s * d * 0.95), 0.07, 0.55, 0.07);
                    if k + 1 < posts { let step = 1.88 * w / (posts - 1) as f32; for y in [0.5, 0.98] { b.lada(vec3(x + step * 0.5, h + y, s * d * 0.95), step * 0.5, 0.05, 0.045); } b.f(0xe9f1fb).lada(vec3(x + step * 0.5, h + 1.05, s * d * 0.95), step * 0.46, 0.025, 0.06); }
                }
            } }
        }
        Kind::Awning => {
            let c = if home == villages::TRADE { [0xa8403a, 0xe9dcc0, 0xd9a24a][(salt & 15) as usize % 3] } else { [0xa8403a, 0xd9a24a, 0xa8403a, 0xd4552f][home] };
            for s in [-1., 1.] { for (z, y) in [(-d, h + 0.05), (d, h - 0.35)] { b.f(WOOD[1]).ror(vec3(s * w, -0.4, z), vec3(s * w * 0.98, y, z), 0.07, 0.055, 5); } }
            gabled::shade(b, (w, d), (h, h - 0.38), c, near);
        }
        Kind::Boat => {
            let n = if near { 9 } else { 5 };
            let at = |k: i32, side: f32, t: f32| {
                let x = -1. + 2. * k as f32 / n as f32;
                let beam = (1. - x.abs().powf(2.6)).max(0.).powf(0.7) * (0.55 + 0.45 * t) + 0.02;
                vec3(x * w * (0.9 + 0.1 * t), 0.02 + (h * (0.8 + 0.34 * x.abs().powi(3)) - 0.02) * t + 0.14 * x * x * (1. - t), side * beam * d)
            };
            for k in 0..n {
                for (t0, t1, c) in [(0., 0.5, 0x6e3a30), (0.5, 0.84, 0xa84a38), (0.84, 1., 0xd9c08a)] {
                    b.f(c);
                    b.fyr(at(k, 1., t0), at(k + 1, 1., t0), at(k + 1, 1., t1), at(k, 1., t1));
                    b.fyr(at(k + 1, -1., t0), at(k, -1., t0), at(k, -1., t1), at(k + 1, -1., t1));
                }
                let inner = |v: Vec3| vec3(v.x * 0.96, v.y, v.z * 0.86);
                b.f(0x7d5a40);
                for s in [-1., 1.] { let (p, q) = if s > 0. { (k + 1, k) } else { (k, k + 1) }; b.fyr(inner(at(p, s, 0.3)), inner(at(q, s, 0.3)), at(q, s, 1.), at(p, s, 1.)); }
                b.f(0x6a4a36).fyr(inner(at(k, 1., 0.3)), inner(at(k + 1, 1., 0.3)), inner(at(k + 1, -1., 0.3)), inner(at(k, -1., 0.3)));
                for s in [-1., 1.] { b.f(0x8d6748).ror(at(k, s, 1.), at(k + 1, s, 1.), 0.045, 0.045, 4); }
            }
            for x in [-0.45, 0.35] { b.f(0x8d6748).lada(vec3(x * w, h * 0.62, 0.), 0.13, 0.03, d * 0.8); }
            b.f(0xa98058).ror(vec3(-0.9, h * 0.85, d * 0.7), vec3(1.5, h * 0.95, -d * 0.55), 0.03, 0.028, 4);
            // Every other boat is laden for the market.
            if salt & 1 == 0 {
                b.f(0x9a7048).lada(vec3(w * 0.02, h * 0.6, 0.), 0.5, 0.16, d * 0.6);
                for k in 0..(if near { 9 } else { 3 }) { b.f([0x6f9a3c, 0x8fb04a, 0xd98a3a, 0x5f8436][k % 4]).klot(vec3(w * 0.02 - 0.34 + 0.34 * (k % 3) as f32, h * 0.84, -0.26 + 0.26 * (k / 3) as f32), vec3(0.19, 0.14, 0.16), 0, 0.15); }
            }
            // Wool in canvas bales, roped down for the crane.
            if home == villages::TRADE && salt % 4 != 0 {
                for (x, y, z) in [(-0.42, 0., 0.3), (-0.42, 0., -0.3), (0., 0., 0.3), (0., 0., -0.3), (0.4, 0., 0.), (-0.2, 1., 0.), (0.18, 1., 0.02)].into_iter().take(if near { 7 } else { 5 }) {
                    let at = vec3(x * w * 1.05, h * 0.62 + y * 0.56, z * d * 1.5);
                    b.f(pick([0xeadcbc, 0xdcc8a0, 0xf1e6cc], (x * 10.) as i32, salt)).klot(at, vec3(w * 0.21, 0.33, 0.4), near as u32, 0.06);
                    if near { b.f(0x8a5f40); for s in [-0.45, 0.45] { b.lada(at + Vec3::X * s * w * 0.21, 0.025, 0.325, 0.38); } }
                }
            }
        }
        Kind::Drowned => {
            // Only the roof is left above the mere.
            b.med(M4::rz(0.03).mul(&M4::rx(0.02)), |b| {
                for k in 0..2 { b.med(M4::ry(k as f32 * PI), |b| {
                    let top = |x: f32| -0.5 + (h + 0.4) * (1. - x.abs() / w) - 0.08;
                    for i in 0..(if near { 14 } else { 4 }) {
                        let n = if near { 14. } else { 4. };
                        let (p, q) = (-w + 2. * w * i as f32 / n, -w + 2. * w * (i + 1) as f32 / n);
                        b.f(pick([0xc2a36c, 0xb39462, 0xcdb07a, 0xa3875a], i, salt)).fyr(vec3(p, -1., d), vec3(q, -1., d), vec3(q, top(q), d), vec3(p, top(p), d));
                    }
                    b.f(0x6a4a33).lada(vec3(0., 0.75, d + 0.06), 0.62, 0.62, 0.05);
                    b.f(0x39464a).lada(vec3(0., 0.75, d + 0.09), 0.5, 0.5, 0.04);
                    b.f(0x6a4a33).lada(vec3(0., 0.75, d + 0.13), 0.03, 0.5, 0.02).lada(vec3(0., 0.8, d + 0.13), 0.5, 0.03, 0.02);
                }); }
                gabled::roof(b, 1, (w, d), (-0.5, h - 0.1), near);
            });
        }
        Kind::Rack => {
            for s in [-1., 1.] { b.f(WOOD[1]).ror(vec3(s * w, -0.3, -d), vec3(s * w * 0.97, h + 0.1, 0.02), 0.05, 0.04, 4).ror(vec3(s * w, -0.3, d), vec3(s * w * 0.97, h + 0.1, -0.02), 0.05, 0.04, 4); }
            b.f(WOOD[0]).ror(vec3(-w - 0.15, h, 0.), vec3(w + 0.15, h, 0.), 0.04, 0.035, 5);
            let n = if near { 8 } else { 3 };
            for k in 0..n {
                let x = -w * 0.85 + 1.7 * w * k as f32 / (n - 1) as f32;
                match home {
                    // Split fish, pelts or dyed wool.
                    1 => { b.f([0xc9b48a, 0xa9b0a4, 0xd8a06a][k % 3]).klot(vec3(x, h - 0.42, 0.), vec3(0.075, 0.34, 0.03), 0, 0.); b.tapp(vec3(x, h - 0.9, 0.), (0.1, 0.012), (0.02, 0.012), 0.18).f(0) }
                    _ => b.hung(|b| { let c = if home == 2 { [0x8a7262, 0xb7a48e, 0x5e5050] } else { [0xc9492e, 0xe0a23c, 0x2f7f86] }; b.f(c[k % 3]).duk(vec3(x - 0.15, h - 0.95 - 0.15 * (k % 2) as f32, 0.05), vec3(x + 0.15, h - 0.9, 0.05), vec3(x + 0.17, h, 0.), vec3(x - 0.17, h, 0.)); }).f(0),
                };
            }
        }
        Kind::Mast if home == villages::TRADE => {
            // A painted pole. Ropes run from its head to the public scale.
            let n = if near { 9 } else { 5 };
            b.f(0x6d4c34).ror(-Vec3::Y * 0.6, Vec3::Y * h, w, w * 0.6, n);
            for (y, c) in [(0.9, 0xb9503a), (1.5, 0xcfa255), (2.1, 0x3d7f83)] { b.f(c).kon(Vec3::Y * y, w * 1.06, w * 1.05, 0.34, n); }
            b.f(0xe2ac5f).mask(crate::kit::BRONS).klot(Vec3::Y * (h + 0.2), vec3(0.24, 0.32, 0.24), 0, 0.);
            b.f(pick(stone, 1, 1)).kon(-Vec3::Y * 0.3, 0.55, 0.46, 0.62, n);
        }
        Kind::Mast => {
            // A ship's mast set in the rock. The long streamer shows the wind to the valley.
            let n = if near { 10 } else { 5 };
            b.f(0x5a4036).ror(-Vec3::Y * 0.8, Vec3::Y * h * 0.55, w, w * 0.72, n).f(0x6b4c3e).ror(Vec3::Y * h * 0.5, Vec3::Y * h, w * 0.66, w * 0.4, n);
            for y in [0.24, 0.5, 0.56] { b.f(0x3b3238).kon(Vec3::Y * h * y, w * 1.06, w * 1.06, 0.16, n); }
            b.f(0x4b3530).lada(vec3(0., 1.55, 0.), 1.15, 0.12, 0.2).lada(vec3(0., 1.55, 0.), 0.2, 0.12, 1.15);
            for k in 0..4 { let (x, z) = (PI * 0.5 * k as f32 + 0.4).sin_cos(); let foot = below(x * 4., z * 4.).clamp(-7., 1.); b.f(0xa98a62).ror(vec3(x * 4., foot, z * 4.), Vec3::Y * h * 0.74, 0.035, 0.03, 3); b.f(0x4b3530).ror(vec3(x * 4., foot - 0.2, z * 4.), vec3(x * 4.1, foot + 0.5, z * 4.1), 0.07, 0.06, 4); }
            b.f(0xe9f1fb).klot(Vec3::ZERO, vec3(1.2, 0.3, 1.1), 0, 0.15);
            streamer(b, vec3(0.1, h - 0.3, 0.), 8.5, 1.7, near);
        }
        Kind::Well => {
            let n = if near { 15 } else { 9 };
            for (row, r) in [(0, w), (1, w - 0.05), (2, w)] {
                for k in 0..n {
                    let y = h / 3. * row as f32;
                    b.med(M4::ry(TAU * (k as f32 + 0.5 * (row % 2) as f32) / n as f32), |b| {
                        let half = r * (TAU / n as f32 * 0.5).tan() * 0.97;
                        b.f(pick(stone, k + row * 5, 6)).tapp(vec3(0., y - if row == 0 { 0.6 } else { 0. }, r - 0.3 + 0.04 * hash(k, row)), (half, 0.34), (half * 0.95, 0.31), h / 3. - 0.02 + if row == 0 { 0.6 } else { 0. });
                    });
                }
            }
            b.f(0x3a2a30).kon(Vec3::Y * 0.1, w - 0.55, w - 0.55, 0.02, 12);
            b.f(0x4d8ba0).kon(Vec3::Y * 0.3, w - 0.58, w - 0.58, 0.02, 12);
            // The bowl that is read after rain.
            b.f(0xc0673a).mask(crate::kit::BRONS).kon(vec3(1.1, h, 1.05), 0.16, 0.36, 0.13, 12);
            b.f(0x7fb4cc).kon(vec3(1.1, h + 0.1, 1.05), 0.31, 0.31, 0.012, 12);
            for s in [-1., 1.] { b.f(WOOD[1]).ror(vec3(s * (w - 0.2), 0.4, 0.), vec3(s * (w - 0.35), 2.9, 0.), 0.1, 0.08, 6); }
            b.f(WOOD[0]).ror(vec3(-w, 2.75, 0.), vec3(w, 2.75, 0.), 0.085, 0.085, 6);
            b.f(0xcbb078).ror(vec3(0.1, 2.7, 0.), vec3(0.1, 1.5, 0.), 0.025, 0.025, 4);
            b.f(0xb8683a).mask(crate::kit::BRONS).kon(vec3(0.1, 1.18, 0.), 0.15, 0.2, 0.32, 9);
        }
        Kind::Ring => {
            // The wind court's stone ring. The gale hums in it before a storm.
            b.f(pick(stone, 1, 2)).lada(vec3(0., h * 0.25 - 1.5, 0.), w, h * 0.25 + 1.5, d * 2.).f(pick(stone, 4, 2)).lada(vec3(0., h * 0.72, 0.), w * 0.72, h * 0.28, d * 1.4);
            let (n, mid, thick) = (if near { 26 } else { 16 }, 5.1, 1.25);
            for k in 0..n {
                b.med(M4::flytt(vec3(0., h + mid + thick - 0.35, 0.)).mul(&M4::rz(TAU * k as f32 / n as f32)), |b| {
                    let (lo, hi) = ((mid - thick) * PI / n as f32, (mid + thick) * PI / n as f32);
                    b.f(pick(stone, k * 3, 9)).tapp(vec3(0., mid - thick, 0.), (lo * 0.985, d * 0.85), (hi * 0.985, d * 0.85), thick * 2.);
                    b.f(pick(stone, k, 4)).tapp(vec3(0., mid - 0.32, 0.), (mid * PI / n as f32 * 0.8, d * 0.93), (mid * PI / n as f32 * 0.84, d * 0.93), 0.64);
                });
            }
        }
        Kind::Crag => {
            for (x, z, r, t) in [(0., 0., 1., 1.), (0.7, 0.35, 0.62, 0.7), (-0.75, -0.2, 0.6, 0.62)] {
                let p = vec3(x * w, h * 0.22 * t, z * d);
                b.f(pick([0x5f5a68, 0x6c6674, 0x544f5e], salt, (x * 9.) as i32)).klot(p, vec3(w * r, h * 0.85 * t, d * r), near as u32, 0.2);
                b.f(0xe9f1fb).klot(p + Vec3::Y * h * 0.42 * t, vec3(w * r * 0.8, h * 0.5 * t, d * r * 0.8), near as u32, 0.1);
            }
        }
        Kind::Banner => {
            b.f(WOOD[2]).ror(vec3(0., -0.4, 0.), vec3(0., h, 0.), 0.09, 0.07, 6).ror(vec3(-w - 0.15, h - 0.25, 0.1), vec3(w + 0.15, h - 0.25, 0.1), 0.05, 0.05, 5);
            b.folds(|b| {
                b.f(0xb5352c).duk(vec3(-w, h - 2.5, 0.14), vec3(w, h - 2.5, 0.14), vec3(w, h - 0.28, 0.12), vec3(-w, h - 0.28, 0.12));
                for s in [-1., 1.] { let (p, q) = (vec3(0., h - 2.5, 0.14), vec3(s * w, h - 2.5, 0.14)); let t = vec3(s * w * 0.5, h - 3., 0.15); b.tri(p, q, t); b.tri(q, p, t); }
                // Two wings and a beak in pale thread.
                b.f(0xe6c27a);
                for z in [0.16, 0.1] { for s in [-1., 1.] { b.duk(vec3(0., h - 1.5, z), vec3(s * 0.38, h - 1.05, z), vec3(s * 0.34, h - 1.25, z), vec3(0., h - 1.75, z)); } }
            });
        }
        Kind::Line => {
            let sag = |x: f32| h - 0.75 * (1. - (x / w).powi(2));
            for s in [-1., 1.] { b.f(WOOD[2]).ror(vec3(s * w, -2.6, 0.), vec3(s * w * 1.01, h + 0.25, 0.), 0.1, 0.07, 6); }
            let n = if near { 10 } else { 4 };
            for k in 0..n { let x = |k: i32| -w + 2. * w * k as f32 / n as f32; b.f(0xcbb078).ror(vec3(x(k), sag(x(k)), 0.), vec3(x(k + 1), sag(x(k + 1)), 0.), 0.02, 0.02, 3); }
            b.hung(|b| for k in 0..9 {
                let x = -w * 0.84 + 1.68 * w * k as f32 / 8.;
                let (half, drop) = (0.3 + 0.12 * hash(salt, k), 0.75 + 0.5 * hash(k, salt));
                b.f(pick([0xf6ead6, 0xe89a86, 0x5b7f92, 0xf0d6c0, 0xcf7462, 0xe9e2d4], salt + k, 1)).duk(vec3(x - half * 0.94, sag(x) - drop, 0.03), vec3(x + half * 0.94, sag(x) - drop * 0.95, 0.03), vec3(x + half, sag(x + half), 0.01), vec3(x - half, sag(x - half), 0.01));
            });
        }
        Kind::Reeds => for k in 0..(if near { 46 } else { 14 }) {
            let j = |m: i32| hash(salt + k * 3 + m, k * 7 + m * 17) - 0.5;
            let (x, z, t) = (j(1) * 2. * w, j(2) * 2. * d, h * (0.62 + 0.7 * (j(3) + 0.5)));
            let (lx, lz, half) = (j(4) * 0.9, j(5) * 0.7, if near { 0.04 } else { 0.09 });
            b.f(pick([0xd8b648, 0xe8c95c, 0xb9a23e, 0x9a9a3c, 0xc79a38], k, salt)).mask(crate::bygg::BLAD);
            let (p, q, tip) = (vec3(x, -0.4, z), vec3(x + lx * 0.3, t * 0.6, z + lz * 0.3), vec3(x + lx, t, z + lz));
            let side = vec3(half, 0., half * 0.4);
            b.duk(p - side, p + side, q + side, q - side);
            b.tri(q - side, q + side, tip);
            b.tri(q + side, q - side, tip);
        },
        Kind::Lilies => for k in 0..8 {
            let j = |m: i32| hash(salt + k * 5 + m, k * 11 + m * 3) - 0.5;
            let (p, r) = (vec3(j(1) * 2. * w, 0.012 * k as f32, j(2) * 2. * d), 0.34 + 0.3 * (j(3) + 0.5));
            let n = if near { 9 } else { 5 };
            b.f([0x8fb045, 0xa9bf4e, 0x6f9a3e][k as usize % 3]);
            // A notch is left open where the stalk meets the leaf.
            for i in 0..n - 1 { let e = |i: i32| { let (s, c) = (TAU * i as f32 / n as f32 + k as f32).sin_cos(); p + vec3(c, 0.02, s) * r }; b.tri(p, e(i + 1), e(i)); }
            if near && k % 4 == 0 { b.f(0xf2c8cf).klot(p + Vec3::Y * 0.1, vec3(0.13, 0.1, 0.13), 0, 0.3); b.f(0xf0c04a).klot(p + Vec3::Y * 0.17, Vec3::splat(0.05), 0, 0.); }
        },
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
            let wall = if home == 0 { [STONE[0], STONE[1], STONE[2], STONE[3], STONE[4], STONE[0]] } else { stone };
            if !near { b.f(pick(wall, salt, 1)).lada(Vec3::Y * (h * 0.5 - 0.3), w, h * 0.5 + 0.3, d); return; }
            b.f(0x54464c).lada(Vec3::Y * (h * 0.4 - 0.3), w, h * 0.4 + 0.3, d * 0.7);
            for c in 0..3 {
                let n = (w * 2. / 0.52).round().max(1.) as i32;
                for k in 0..n {
                    let j = |m: i32| hash(salt + k * 5 + m, c * 7 + m) - 0.5;
                    let x = -w + 2. * w * (k as f32 + 0.5 + 0.24 * (c % 2) as f32 * if k + 1 < n { 1. } else { 0. }) / n as f32;
                    b.f(pick(wall, salt + k, c)).tapp(vec3(x, c as f32 * 0.29 - 0.06, 0.03 * j(1)), (w / n as f32 * 1.02, d * (1. + 0.14 * j(2))), (w / n as f32 * 0.9, d * (0.9 + 0.1 * j(3))), 0.285);
                }
            }
            for k in 0..3 {
                let x = (k as f32 - 1.) * w * 0.66;
                b.f(pick(wall, salt + 3, k)).tapp(vec3(x, h - 0.22, 0.), (w * 0.325, d * 1.24), (w * 0.3, d * 1.1), 0.15 + 0.05 * hash(salt, k));
            }
            if home == 2 { b.f(0xe9f1fb).lada(vec3(0., h + 0.02, 0.), w * 0.97, 0.07, d * 1.15); }
            if salt & 3 == 0 && home != 2 {
                for k in 0..7 { b.f([0xf2c4bf, 0x6f8f4c, 0xe58c96, 0x5f7f45][k % 4]).klot(vec3((hash(salt, k as i32) - 0.5) * 1.6 * w, h - 0.1 - 0.5 * hash(k as i32, salt), d * 1.1), vec3(0.16, 0.12, 0.08), 0, 0.25); }
            }
        }
        Kind::Table => {
            for s in [-1., 1.] { for t in [-1., 1.] { b.f(WOOD[2]).tapp(vec3(s * (w - 0.14), -0.5, t * (d - 0.1)), (0.05, 0.05), (0.06, 0.06), h + 0.42); } }
            for k in -1i32..=1 { b.f(WOOD[(k + 1) as usize]).lada(vec3(0., h - 0.045, k as f32 * d * 0.66), w, 0.045, d * 0.32); }
            if home > 0 { goods(b, home, (w, d, h), salt, near); return; }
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
            for k in -2i32..=2 { b.f(WOOD[(k + 2) as usize % 3]).lada(vec3(0., bed, k as f32 * d * 0.38), w, 0.045, d * 0.18); }
            for s in [-1., 1.] {
                b.f(WOOD[1]).lada(vec3(0., bed + 0.24, s * d * 0.94), w, 0.1, 0.03);
                b.f(WOOD[2]).ror(vec3(w, bed - 0.06, s * d * 0.6), vec3(w + 1.5, 0.35, s * d * 0.5), 0.05, 0.04, 5);
                b.med(M4::flytt(vec3(-0.25, 0.56, s * (d + 0.08))), |b| {
                    b.f(0x54392c).hjul(Vec3::ZERO, 0.56, 0.09, 0.045, if near { 14 } else { 8 });
                    b.f(WOOD[0]).ror(-Vec3::Z * 0.08, Vec3::Z * 0.08, 0.1, 0.1, 6);
                    if near { for k in 0..8 { let a = k as f32 * 0.785; b.ror(Vec3::ZERO, vec3(a.cos(), a.sin(), 0.) * 0.5, 0.03, 0.026, 4); } }
                });
            }
            if near && home > 0 { for k in 0..7 { b.f([[0x6f9a3c, 0xc8693a], [0x8a7262, 0xb7a48e], [0xc36a39, 0xe0a23c], [0xf1e6cc, 0x9c3346]][home - 1][k % 2]).klot(vec3(-w * 0.7 + 0.45 * (k % 4) as f32, bed + 0.2, -0.3 + 0.5 * (k / 4) as f32), vec3(0.24, 0.2, 0.22), 0, 0.2); } }
            else if near { for k in 0..9 { loaf(b, vec3(-w * 0.7 + 0.4 * (k % 4) as f32, bed + 0.05 + 0.15 * (k / 8) as f32, -0.38 + 0.36 * (k / 4) as f32), 0.21, salt + k); } }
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

/// What a bench outside Old Kettle has on it: the catch, winter gear or copper.
fn goods(b: &mut B, home: usize, (w, d, h): (f32, f32, f32), salt: i32, near: bool) {
    let n = if near { 9 } else { 3 };
    for k in 0..n {
        let j = |m: i32| hash(salt + k * 3 + m, k + m * 13) - 0.5;
        let p = vec3(-w * 0.84 + 1.68 * w * k as f32 / (n - 1) as f32, h, d * 0.9 * j(1));
        match home {
            // Wool, dyed yarn and grain.
            villages::TRADE => { b.f([0xf1e6cc, 0x9c3346, 0xe0b552, 0xeadcbc, 0x3d7f83][k as usize % 5]).klot(p + Vec3::Y * 0.14, Vec3::splat(0.19), near as u32, 0.12); }
            1 if k % 3 == 2 => { b.f(0x9a7048).lada(p + Vec3::Y * 0.09, 0.2, 0.09, 0.2); for m in 0..3 { b.f([0x6f9a3c, 0xd98a3a, 0x8fb04a][m]).klot(p + vec3(0.1 * m as f32 - 0.1, 0.2, 0.), Vec3::splat(0.1), 0, 0.1); } }
            1 => { b.f([0xa9b6b0, 0xc7a27a, 0x8ba3a6][k as usize % 3]).klot(p + Vec3::Y * 0.05, vec3(0.06, 0.05, 0.26), 0, 0.); }
            2 if k % 2 == 0 => { b.f([0xb5352c, 0xe4d6c0, 0x5f7188][k as usize / 2 % 3]).lada(p + Vec3::Y * 0.07, 0.15, 0.07, 0.17); }
            2 => { b.f(0xc8a468).mask(crate::bygg::RAK).ror(p + Vec3::Y * 0.02, p + Vec3::Y * 0.12, 0.15, 0.15, 7); }
            _ if k % 3 == 0 => { b.f(0xb8683a).mask(crate::kit::BRONS).kon(p, 0.12, 0.2, 0.13, 8); }
            _ => { b.f([0xc36a39, 0xdd8850][k as usize % 2]).mask(crate::kit::BRONS).ror(p + vec3(-0.06, 0.07, -0.24), p + vec3(0.06, 0.07, 0.26), 0.065, 0.065, if near { 7 } else { 4 }); }
        }
    }
}

/// One arch and its stretch of channel. Local x runs along the water.
fn aqueduct(b: &mut B, piece: &Piece, near: bool) {
    let (w, d, h) = (piece.half.x, piece.half.y, piece.tall);
    let salt = (piece.at.x * 3.) as i32;
    let trade = piece.home == villages::TRADE;
    let stone: [u32; 5] = if trade { std::array::from_fn(|k| WALLS[piece.home][k]) } else { STONE };
    // The pier takes the first metre on each side.
    let (span, rise) = (w - 1.55, if trade { w * 0.75 } else { 2.5_f32.min(w * 0.55) });
    let n = if near { 13 } else { 7 };
    let curve = |k: usize, r: f32| { let a = PI * k as f32 / n as f32; vec3(-a.cos() * (span + r), a.sin() * (rise + r) - rise - 0.12, 0.) };
    for k in 0..n {
        let (p, q) = (curve(k, 0.), curve(k + 1, 0.));
        let (pp, qq) = (curve(k, 0.42), curve(k + 1, 0.42));
        b.f(pick(stone, k as i32, salt));
        for s in [-1., 1.] {
            let z = Vec3::Z * s * (d + 0.05);
            let wall = Vec3::Z * s * d * 0.96;
            let up = |v: Vec3| v.with_y(0.);
            if s > 0. {
                b.f(pick(stone, k as i32, salt)).fyr(p + z, q + z, qq + z, pp + z);
                b.f(pick(stone, k as i32 * 3, salt + 1)).fyr(pp + wall, qq + wall, up(qq) + wall, up(pp) + wall);
            } else {
                b.f(pick(stone, k as i32, salt)).fyr(q + z, p + z, pp + z, qq + z);
                b.f(pick(stone, k as i32 * 3, salt + 1)).fyr(qq + wall, pp + wall, up(pp) + wall, up(qq) + wall);
            }
        }
        let z = Vec3::Z * (d + 0.05);
        b.f(0x7b6a70).fyr(p - z, q - z, q + z, p + z);
    }
    // String course, two kerbs and the bed of the channel.
    let blocks = (w * 2. / if near { 1.1 } else { 3. }).round().max(1.) as i32;
    for k in 0..blocks {
        let (x, half) = (-w + 2. * w * (k as f32 + 0.5) / blocks as f32, w / blocks as f32 * 0.985);
        b.f(pick(stone, k + 9, salt)).lada(vec3(x, 0.12, 0.), half, 0.14, d + 0.14);
        b.f(pick(stone, k, salt + 4)).lada(vec3(x, 0.45, 0.), half, 0.2, d * 0.98);
        for s in [-1., 1.] { b.f(pick(stone, k * 2 + s as i32, salt + 6)).lada(vec3(x, h - 0.28, s * (d - 0.14)), half, 0.28, 0.15 + 0.01 * (k % 2) as f32); }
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
    for (i, h) in (0..villages::COUNT).flat_map(|i| villages::houses(i).iter().map(move |h| (i, h))) {
        if h.at.distance_squared(vec2(p.x, p.z)) > 30. * 30. { continue; }
        // With corners the door is in the gable and the lantern to the right of it.
        let (a, r, side) = if let Some([_, z, ..]) = villages::form(i, h.house) {
            if matches!(h.house, House::Forge) || h.house == House::Barn && i != 2 { continue; }
            (0., z, if i == 2 { 1. } else if i == 3 && h.house == House::Cottage { -0.04 } else if i == villages::TRADE { if h.house == House::Cottage { -0.44 } else { 1.46 } } else { 0.86 })
        } else if let Some((a, r)) = crate::modeller::hometowns::kettle::lantern(h.house) { (a, r, 0.86) } else { continue };
        let (s, c) = (a + h.yaw).sin_cos();
        let q = h.at + vec2(s, c) * (r + 1.) + vec2(c, -s) * side;
        let at = vec3(q.x, h.level + 1.9, q.y);
        lights.push((p.distance(at), at, 0xffb35e, super::LAMP_RANGE));
    }
    // Lanterns on mooring piles, cairns and chime poles.
    for (i, (q, s)) in (1..villages::COUNT).flat_map(|i| villages::towers(i).map(move |t| (i, t))) {
        if s > 1. || q.distance_squared(vec2(p.x, p.z)) > 30. * 30. { continue; }
        let at = vec3(q.x, karna::varld::surface_floor(q.x, q.y).max(0.) + [0., 1.9, 1.7, 1.9, 2.1][i], q.y);
        lights.push((p.distance(at), at, 0xffb35e, super::LAMP_RANGE));
    }
}

/// The fire in every oven and forge near the traveller, and the point in
/// front of the arch from which it lights the street.
pub fn ovens(p: Vec3) -> impl Iterator<Item = (Vec3, Vec3)> {
    (0..villages::COUNT).flat_map(|i| villages::houses(i).iter().map(move |h| (i, h)))
        .filter(move |(i, h)| (h.house == House::Forge || *i == 0 && h.house == House::Oven) && h.at.distance_squared(vec2(p.x, p.z)) < 45. * 45.)
        .map(|(i, h)| {
            let out = vec2(h.yaw.sin(), h.yaw.cos());
            let q = h.at + out * (villages::form(i, h.house).map_or(2.6 * h.s, |f| f[1] + 0.3) - 0.2);
            let fire = vec3(q.x, karna::varld::surface_floor(q.x, q.y) + 1.15, q.y);
            (fire, fire + vec3(out.x * 1.5, 0.75, out.y * 1.5))
        })
}

/// Where smoke leaves and water falls, for the scripts that move them.
pub fn flows(i: usize) -> VarArray {
    let mut smoke = PackedVector3Array::new();
    let mut water = PackedVector3Array::new();
    let home = villages::home(i.min(villages::TRADE));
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
