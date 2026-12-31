//! Local growth forms. Broken outlines and two-sided leaves read both from
//! ankle height and from the air. Only the pale tips emit light in the caves.
use super::{B, BLAD, GLOD, Kind, TAU, TURN, Vec3, Y, leaf, ray, timber, vec3};
use Kind::*;

const FOOT: Vec3 = vec3(0., -0.09, 0.);
fn green(b: &mut B, colour: u32) -> &mut B {
    b.f(colour).mask(BLAD)
}

// Closed seed, berry or bud. The wider ring is just above the middle.
fn bud(b: &mut B, base: Vec3, top: Vec3, width: f32, sides: usize) {
    let v = (top - base).normalize();
    let side = v
        .cross(if v.x.abs() < 0.8 { Vec3::X } else { Vec3::Z })
        .normalize();
    let ring = |i: usize| {
        let t = TAU * (i % sides) as f32 / sides as f32;
        base.lerp(top, 0.54) + (side * t.cos() + v.cross(side) * t.sin()) * width
    };
    for i in 0..sides {
        let (a, z) = (ring(i), ring(i + 1));
        b.tri(base, z, a);
        b.tri(top, a, z);
    }
}

fn rosette(b: &mut B, centre: Vec3, n: usize, reach: f32, rise: f32, wide: f32, colour: [u32; 2]) {
    for j in 0..n {
        let u = ray(TURN * j as f32);
        let t = (0.37 * j as f32).fract();
        leaf(
            green(b, colour[j % 2]),
            centre,
            centre + u * (reach * (1. - 0.42 * t)) + Y * rise * (0.6 + t),
            u.cross(Y) * wide,
        );
    }
}

// Long, tapered flower spike above yellow-green lanceolate leaves.
fn willowherb(b: &mut B, d: usize) {
    let top = vec3(0.13, 1.14, -0.05);
    timber(green(b, 0x76513a), FOOT, top, 0.017, 0.007, 3);
    for j in 0..[11, 7, 3][d] {
        let t = j as f32 / [11., 7., 3.][d];
        let u = ray(j as f32 * TURN);
        let p = FOOT.lerp(top, 0.15 + 0.46 * t);
        leaf(
            green(b, if j % 2 == 0 { 0x5d773d } else { 0x849f43 }),
            p,
            p + u * (0.32 - 0.15 * t) + Y * 0.135,
            u.cross(Y) * 0.041,
        );
    }
    for j in 0..[12, 7, 4][d] {
        let t = j as f32 / [12., 7., 4.][d];
        let u = ray(j as f32 * TURN);
        let p = FOOT.lerp(top, 0.61 + 0.39 * t);
        let tip = p + u * (0.14 - 0.117 * t) + Y * 0.086;
        let v = u.cross(Y) * (0.073 - 0.040 * t);
        leaf(
            green(b, if j % 2 == 0 { 0xcb4176 } else { 0xf695b9 }),
            p,
            tip,
            v,
        );
        if d == 0 {
            leaf(
                green(b, 0xffcbce),
                p.lerp(tip, 0.52),
                tip + u * 0.024 - Y * 0.036,
                v * 0.56,
            );
        }
    }
}

fn bluebells(b: &mut B, d: usize) {
    rosette(
        b,
        FOOT,
        [10, 6, 3][d],
        0.26,
        0.24,
        0.042,
        [0x31654a, 0x59903f],
    );
    for j in 0..[3, 2, 1][d] {
        let u = ray(j as f32 * TURN);
        let a = u * 0.047 + Y * (0.39 - j as f32 * 0.058);
        let z = a + u * 0.134 - Y * 0.043;
        timber(green(b, 0x286649), FOOT, a, 0.012, 0.007, 3);
        timber(b, a, z, 0.008, 0.004, 3);
        for k in 0..if d == 0 { 2 } else { 1 } {
            let neck = z.lerp(a, 0.66 * k as f32);
            let throat = neck + u * 0.027 - Y * 0.058;
            let n = [6, 5, 4][d];
            let rim = |i: usize| ray((i % n) as f32 * TAU / n as f32);
            for i in 0..n {
                let (p, q) = (rim(i), rim(i + 1));
                let a = throat + p * 0.048;
                let btm = throat + q * 0.048;
                green(b, if i % 2 == 0 { 0x5367cf } else { 0x768ceb }).tri(neck, a, btm);
                let lip = throat + (p + q) * 0.038 - Y * 0.039;
                green(b, 0xb0beff).tri(a, lip, btm);
                green(b, 0x504087).tri(throat + Y * 0.009, btm, a);
            }
        }
    }
}

// Arched fronds carry opposing leaflets. A glow fern has terminal
// luminous sori while its spine and shadow stay dark.
fn fronds(b: &mut B, d: usize, glow: bool) {
    let palette = if glow {
        [0x0d525c, 0x298b86, 0x52d0b1]
    } else {
        [0x3c662b, 0x75943a, 0xadc74d]
    };
    for j in 0..[5, 3, 2][d] {
        let u = ray(j as f32 * TURN);
        let across = u.cross(Y);
        let height = (if glow { 0.96 } else { 0.80 }) * (1. - 0.38 * (j as f32 * 0.42).fract());
        let arch = |t: f32| FOOT + u * (0.78 * t * t) + Y * (height * t * (2.76 - 1.83 * t));
        let steps = [4, 3, 2][d];
        for i in 0..steps {
            let t = i as f32 / steps as f32;
            let p = arch(t);
            let q = arch((i + 1) as f32 / steps as f32);
            green(b, palette[0]).duk(
                p - across * 0.017,
                q - across * 0.01,
                q + across * 0.01,
                p + across * 0.017,
            );
            if i == 0 && d == 0 {
                continue;
            }
            for side in [-1., 1.] {
                let tip = p.lerp(q, 0.86) + across * side * (0.245 - 0.137 * t) + u * 0.039;
                let mid = p.lerp(q, 0.25);
                if d == 0 {
                    leaf(
                        green(b, palette[1 + i % 2]),
                        mid,
                        tip,
                        (q - p).normalize() * 0.061,
                    );
                } else {
                    green(b, palette[1 + i % 2]).tri(p, tip, q);
                    b.tri(q, tip, p);
                }
                if glow && i + 1 == steps {
                    let light = tip + across * side * 0.044;
                    bud(
                        b.f(0x5effcd).mask(GLOD),
                        tip.lerp(mid, 0.12),
                        light,
                        0.024,
                        3,
                    );
                }
            }
        }
    }
}

fn bramble(b: &mut B, d: usize) {
    for j in 0..[4, 3, 2][d] {
        let u = ray(TURN * j as f32);
        let across = u.cross(Y);
        let a = u * 0.24 + Y * (0.71 - 0.04 * j as f32);
        let z = u * 0.62 + Y * 0.36;
        timber(green(b, 0x583f37), FOOT, a, 0.031, 0.019, 3);
        timber(b, a, z, 0.020, 0.011, 3);
        rosette(
            b,
            a - Y * 0.042,
            [5, 3, 1][d],
            0.33,
            0.09,
            0.12,
            [0x2a553b, 0x6a843b],
        );
        rosette(b, z, [4, 2, 1][d], 0.18, 0.12, 0.084, [0x2d523a, 0x718e45]);
        if d == 0 {
            let spur = FOOT.lerp(a, 0.57);
            timber(
                green(b, 0xd3986b),
                spur,
                spur + across * 0.106 + Y * 0.059,
                0.026,
                0.,
                3,
            );
        }
        let p = a.lerp(z, 0.49);
        for i in 0..[4, 1, 1][d] {
            let q = p + across * ((i as f32 - 1.) * 0.044);
            bud(
                green(b, [0xaa2948, 0xda4841, 0x742543, 0x402248][i]),
                q,
                q - Y * (0.084 + 0.024 * (i % 2) as f32),
                0.053,
                3,
            );
        }
    }
}

fn sedge(b: &mut B, d: usize, cotton: bool) {
    for j in 0..[14, 8, 4][d] {
        let u = ray(j as f32 * TURN);
        let side = u.cross(Y);
        let reach = (j as f32 * 0.446).fract();
        let knee = u * (0.16 + 0.08 * reach) + Y * (0.42 - 0.11 * reach);
        let tip = u * (0.23 + 0.31 * reach) + Y * (0.63 - 0.46 * reach);
        let root = FOOT + u * 0.062;
        green(b, [0x507839, 0x879a3b, 0xb0b749][j % 3]).duk(
            root,
            knee + side * 0.035,
            tip,
            knee - side * 0.035,
        );
    }
    for j in 0..[5, 3, 2][d] {
        let u = ray(j as f32 * TURN);
        let base = FOOT + u * 0.065;
        let p = u * (0.14 + 0.047 * j as f32) + Y * (0.675 - 0.039 * j as f32);
        timber(green(b, 0x6f8035), base, p, 0.012, 0.008, 3);
        let z = p + (Y + u * 0.44) * if cotton { 0.119 } else { 0.162 };
        if cotton {
            bud(green(b, 0xfff1cd), p, z, 0.071, [6, 4, 3][d]);
            if d == 0 {
                for i in 0..3 {
                    let v = ray(TURN * i as f32);
                    leaf(green(b, 0xfffdf0), p, z + v * 0.062, v.cross(Y) * 0.046);
                }
            }
        } else {
            bud(green(b, 0xa65e2a), p, z, 0.031, 4);
        }
    }
}

// The slit points away from the crown. Each rib carries a slightly
// different height, keeping adjacent pads distinct at grazing angles.
fn pond(b: &mut B, d: usize, flower: bool) {
    for j in 0..[3, 2, 1][d] {
        let angle = j as f32 * TURN - 0.8;
        let c = ray(angle) * (if j == 0 { 0. } else { 0.33 }) + Y * (0.022 + 0.013 * j as f32);
        let r = [0.35, 0.19, 0.15][j];
        let n = [13, 9, 6][d];
        let edge = |i: usize| {
            let a = angle + 0.17 + i as f32 * (TAU - 0.34) / n as f32;
            c + ray(a) * r * (0.93 + 0.08 * (3. * a).sin()) + Y * (0.013 + 0.011 * (5. * a).cos())
        };
        for i in 0..n {
            let (a, z) = (edge(i), edge(i + 1));
            b.f([0x397750, 0x538543, 0x709a45][(i + j) % 3])
                .tri(c, a, z);
            b.f(0x573b4f).tri(c, z, a);
            if d == 0 {
                let vein = c.lerp(a, 0.89) + Y * 0.004;
                b.f(0x95b65d).tri(
                    c + Y * 0.004,
                    vein,
                    vein + ray(angle + 1.6 + i as f32 * 0.46) * 0.012,
                );
            }
        }
    }
    if flower {
        let p = Y * 0.048;
        for i in 0..[15, 9, 6][d] {
            let u = ray(i as f32 * TURN);
            let f = i as f32 / [15., 9., 6.][d];
            let z = p + u * (0.26 - 0.18 * f) + Y * (0.089 + 0.165 * f);
            let edge = u.cross(Y) * (0.092 - 0.026 * f);
            let h = p.lerp(z, 0.49) - Y * 0.023;
            b.f(if i % 2 == 0 { 0xc34a78 } else { 0xed7b91 })
                .duk(p, h + edge, z, h - edge);
            if d == 0 {
                b.f(0xffc7cf).duk(h - Y * 0.017, h + edge, z, h - edge);
            }
        }
        bud(b.f(0xfac23c), p, p + Y * 0.225, 0.074, 5);
    }
}

fn agave(b: &mut B, d: usize) {
    let n = [14, 10, 7][d];
    for j in 0..n {
        let t = j as f32 / n as f32;
        let u = ray(j as f32 * TURN);
        let side = u.cross(Y) * (0.14 - 0.08 * t);
        let a = FOOT + u * 0.052;
        let z = u * (0.81 - 0.72 * t) + Y * (0.28 + 0.67 * t);
        let spine = a.lerp(z, 0.53) + Y * (0.11 - 0.16 * t);
        let ridge = spine - u * 0.062;
        let [l, r] = [spine + side, spine - side];
        b.f(0x386458).duk(a, l, z, ridge);
        b.f(if j % 2 == 0 { 0x599a86 } else { 0x84b39a })
            .duk(a, ridge, z, r);
        if d < 2 {
            timber(
                b.f(0x6a3b2b),
                z,
                z + (z - ridge).normalize() * 0.059,
                0.012,
                0.,
                3,
            );
        }
        if d == 0 {
            b.f(0xe4c464)
                .duk(l, l + side * 0.083, z, l.lerp(z, 0.18) + u * 0.014);
            for sign in [-1., 1.] {
                let s = spine + side * sign;
                for t in [0.09, 0.39] {
                    let p = s.lerp(z, t);
                    let q = s.lerp(z, t + 0.12);
                    let tip = p + side * sign * 0.33 + Y * 0.024;
                    b.f(0x904321).tri(p, q, tip);
                    b.tri(p, tip, q);
                }
            }
        }
    }
}

fn heather(b: &mut B, d: usize) {
    rosette(
        b,
        FOOT,
        [10, 5, 3][d],
        0.33,
        0.20,
        0.062,
        [0x485825, 0x729342],
    );
    for j in 0..[8, 4, 2][d] {
        let u = ray(j as f32 * TURN);
        let z = u * (0.09 + 0.037 * j as f32) + Y * (0.47 - 0.021 * j as f32);
        timber(green(b, 0x573c26), FOOT, z, 0.017, 0.008, 3);
        for i in 0..[4, 3, 2][d] {
            let p = FOOT.lerp(z, 1. - 0.099 * i as f32);
            let v = ray(TURN * i as f32);
            bud(
                green(b, [0xf2a4c7, 0xcd6896, 0x983f82][(i + j) % 3]),
                p,
                p + v * 0.053 - Y * 0.05,
                0.049,
                3,
            );
        }
    }
}

fn stars(b: &mut B, d: usize, sulphur: bool) {
    let palette = if sulphur {
        [0x9b4524, 0xe68c1b, 0xffd633]
    } else {
        [0x4d83b6, 0x96e0f3, 0xe0feff]
    };
    rosette(
        b,
        FOOT,
        [11, 6, 4][d],
        0.33,
        0.158,
        0.067,
        if sulphur {
            [0x7d492a, 0x9c6926]
        } else {
            [0x3f6875, 0x658e8e]
        },
    );
    for j in 0..[3, 2, 1][d] {
        let u = ray(TURN * j as f32);
        let z = u * 0.155 + Y * ((if sulphur { 0.42 } else { 0.23 }) - 0.033 * j as f32);
        timber(
            green(b, if sulphur { 0x953929 } else { 0x366978 }),
            FOOT,
            z,
            0.017,
            0.011,
            3,
        );
        let n = [8, 6, 5][d];
        for i in 0..n {
            let v = ray(i as f32 * TAU / n as f32);
            let tip = if sulphur {
                v * 0.10 + Y * (0.14 - 0.055 * (i % 2) as f32)
            } else {
                v * 0.145 + Y * 0.04
            };
            leaf(green(b, palette[1 + i % 2]), z, z + tip, v.cross(Y) * 0.046);
            if d == 0 {
                leaf(
                    green(b, palette[0]),
                    z,
                    z + tip * 0.55 + Y * 0.017,
                    v.cross(Y) * 0.029,
                );
            }
        }
        bud(
            green(b, if sulphur { 0xffefa8 } else { 0xefd86c }),
            z,
            z + Y * 0.097,
            0.051,
            5,
        );
    }
}

// Shelf brackets grow from local +X. The pale underside is slightly
// cupped. Concentric ochre bands register annual deposition on top.
fn shelf(b: &mut B, d: usize) {
    let n = [12, 8, 5][d];
    for j in 0..[3, 2, 1][d] {
        let a = vec3(-0.027, 0.0 - 0.126 * j as f32, [0., -0.083, 0.117][j]);
        let edge = |i: usize| {
            let t = -1.38 + 2.76 * i as f32 / n as f32;
            a + ray(t) * vec3(0.35, 0., 0.265) * (1. + 0.037 * (t * 7.).sin() - j as f32 * 0.12)
                + Y * (0.018 + 0.02 * t.cos())
        };
        for i in 0..n {
            let (p, q) = (edge(i), edge(i + 1));
            let (c, e) = (p - Y * 0.038, q - Y * 0.038);
            b.f(0xebb969).fyr(c, e, q, p);
            b.f(0xd0a76e).tri(a - Y * 0.108, e, c);
            let (l, r) = (a.lerp(p, 0.74) + Y * 0.021, a.lerp(q, 0.74) + Y * 0.021);
            b.f(0xcb6325).fyr(l, p, q, r);
            b.f(0x702d26).tri(a + Y * 0.093, l, r);
        }
    }
}

fn crystals(b: &mut B, d: usize) {
    let n = [5, 4, 3][d];
    for j in 0..[9, 5, 3][d] {
        let u = ray(TURN * j as f32);
        let a = FOOT + u * 0.067;
        let z = u * (0.11 + 0.057 * j as f32) + Y * (0.51 - 0.037 * j as f32);
        let v = (z - a).normalize();
        let sideways = u.cross(Y);
        let rim = |i: usize| {
            let t = TAU * (i % n) as f32 / n as f32;
            (sideways * t.cos() + v.cross(sideways) * t.sin()) * 0.089
        };
        for i in 0..n {
            let (p, q) = (rim(i), rim(i + 1));
            b.f([0x236971, 0x387f89, 0x574b87][(i + j) % 3])
                .fyr(a + p, a + q, z + q, z + p);
            b.f(if i % 2 == 0 { 0x8bcfdf } else { 0x789dd4 })
                .mask(GLOD)
                .tri(z + p, z + q, z + v * 0.168);
        }
    }
}

pub(super) fn grow(b: &mut B, k: Kind, d: usize) {
    match k {
        Willowherb => willowherb(b, d),
        Bluebell => bluebells(b, d),
        Bracken | GlowFern => fronds(b, d, k == GlowFern),
        Bramble => bramble(b, d),
        Sedge | CottonGrass => sedge(b, d, k == CottonGrass),
        Lily | Lotus => pond(b, d, k == Lotus),
        Agave => agave(b, d),
        Heather => heather(b, d),
        Iceflower | SulphurBloom => stars(b, d, k == SulphurBloom),
        ShelfFungus => shelf(b, d),
        CrystalFan => crystals(b, d),
        _ => unreachable!("Only small colony plants use this builder"),
    }
}
