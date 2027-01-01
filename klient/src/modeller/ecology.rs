//! Reusable silhouettes in local metres. The same branch junctions carry
//! all three distance bands. The same wind profile holds across materials.
use crate::bygg::{B, BLAD, GLOD, Nat};
use karna::{Vec3, varld::ecology::Kind, vec3};
use std::f32::consts::TAU;

mod flowers;

const Y: Vec3 = Vec3::Y;
const TURN: f32 = 2.399963;
fn ray(a: f32) -> Vec3 {
    vec3(a.cos(), 0., -a.sin())
}

// Tapered open sections. The two ends are embedded in a fork or a crown.
fn timber(b: &mut B, a: Vec3, z: Vec3, foot: f32, tip: f32, n: usize) {
    let dir = (z - a).normalize();
    let x = dir
        .cross(if dir.y.abs() < 0.8 { Y } else { Vec3::Z })
        .normalize();
    let side = |i: usize| {
        let t = TAU * (i % n) as f32 / n as f32;
        x * t.cos() + dir.cross(x) * t.sin()
    };
    for i in 0..n {
        let (u, v) = (side(i), side(i + 1));
        if tip == 0. {
            b.tri(a + u * foot, a + v * foot, z);
        } else {
            b.fyr(a + u * foot, a + v * foot, z + v * tip, z + u * tip);
        }
    }
}

// Horizontal rings share their seam even at a sudden change in lean.
fn bole(b: &mut B, a: Vec3, z: Vec3, foot: f32, tip: f32, n: usize) {
    let edge = |i: usize| ray(TAU * (i % n) as f32 / n as f32);
    for i in 0..n {
        let (u, v) = (edge(i), edge(i + 1));
        b.fyr(a + u * foot, a + v * foot, z + v * tip, z + u * tip);
    }
}

fn roots(b: &mut B, bark: u32, radius: f32, d: usize) {
    if d > 0 {
        return;
    }
    b.f(bark);
    for j in 0..6 {
        let u = ray(j as f32 * TURN);
        let edge = u.cross(Y) * 0.15;
        let toe = u * radius * (2.1 + 0.33 * (j % 3) as f32) - Y * 0.06;
        let ankle = u * radius * 0.70;
        let crest = ankle + Y * (0.62 + 0.12 * (j % 3) as f32);
        let knee = toe * 0.63 + Y * 0.23;
        b.fyr(ankle - edge, crest, knee, toe);
        b.fyr(toe, knee, crest, ankle + edge);
    }
}

// One folded leaf or a plume of overlapping pinnae. Two faces keep
// the colour readable from underneath and on the descent from an island.
fn leaf(b: &mut B, a: Vec3, z: Vec3, side: Vec3) {
    let middle = a.lerp(z, 0.46) + Y * (side.length() * 0.32);
    b.duk(a, middle + side, z, middle - side);
}

// A low, dark skirt and lit pads with offset summits. Lobes use the
// smaller single ring, so the model spends its triangles on the outline.
fn pad(b: &mut B, centre: Vec3, size: Vec3, colours: [u32; 3], phase: f32, n: usize, full: bool) {
    let top = centre + (Y + ray(phase + 2.) * 0.19) * size;
    let base = centre - Y * size.y * 0.66;
    let ring = |i: usize, upper: bool| {
        let t = phase + (i % n) as f32 * TAU / n as f32;
        let spread = 0.98 + 0.14 * (t * 3. + phase).sin() + 0.09 * (t * 5.).cos();
        let lift = 0.13 * (2. * t - phase).cos();
        centre
            + if upper {
                (ray(t + 0.13) * (0.76 * spread) + Y * (0.69 + lift)) * size
            } else {
                (ray(t) * spread + Y * lift) * size
            }
    };
    b.ton = 0.11;
    let material = if b.led[1] > 0. {
        BLAD
    } else {
        crate::bygg::RAK
    };
    for i in 0..n {
        let (a, z) = (ring(i, false), ring(i + 1, false));
        b.f(colours[0]).mask(material).tri(base, z, a);
        if full {
            let (c, e) = (ring(i, true), ring(i + 1, true));
            b.f(colours[1]).mask(material).fyr(a, z, e, c);
            b.f(colours[2]).mask(material).tri(top, c, e);
        } else {
            b.f(colours[1 + i % 2]).mask(material).tri(top, a, z);
        }
    }
    b.ton = 0.06;
}

fn crown(b: &mut B, c: Vec3, size: Vec3, colour: [u32; 3], angle: f32, d: usize) {
    if d == 2 {
        // Leave the mass of the smaller lobes in the silhouette.
        pad(b, c, size * vec3(1.22, 1., 1.22), colour, angle, 5, false);
        return;
    }
    pad(b, c, size, colour, angle, [8, 6][d], d == 0);
    for j in 0..if d == 0 { 2 } else { 1 } {
        let phase = angle + if j == 0 { 0.72 } else { -0.94 };
        let u = ray(phase);
        let edge = c + (u * 0.79 + Y * (0.15 - 0.31 * j as f32)) * size;
        pad(
            b,
            edge,
            size * vec3(0.54, 0.69, 0.51),
            colour,
            phase,
            5,
            false,
        );
        if d == 0 {
            let start = edge + u * size.x * 0.35;
            for k in -1..=1 {
                let v = ray(phase + 0.49 * k as f32);
                b.f(if k == 1 { colour[1] } else { colour[2] }).mask(BLAD);
                leaf(
                    b,
                    start,
                    start + (v * 0.42 + Y * (k as f32 * 0.16 - 0.05)) * size,
                    v.cross(Y) * size.z * 0.11,
                );
            }
        }
    }
}

fn grove(b: &mut B, k: Kind, d: usize) {
    use Kind::*;
    let (bark, light, colour, split, spread, ext, lean) = match k {
        Birch => (
            0xe4d6b8,
            0xffefcf,
            [0x767a31, 0xb9bc41, 0xe6d854],
            3.72,
            1.22,
            vec3(1.13, 1.62, 1.18),
            0.34,
        ),
        Pine => (
            0x8c4c35,
            0xbd764a,
            [0x1b4037, 0x346955, 0x6a9656],
            5.54,
            1.84,
            vec3(1.53, 0.90, 1.56),
            -0.43,
        ),
        Alder => (
            0x5a4136,
            0x89604b,
            [0xab4622, 0xe28224, 0xf8bb37],
            2.42,
            1.64,
            vec3(1.49, 1.05, 1.31),
            0.62,
        ),
        Fig => (
            0x6d5a4c,
            0x9a836b,
            [0x17402f, 0x2c6a3a, 0x6f9a3c],
            7.1,
            2.9,
            vec3(2.55, 0.92, 2.45),
            0.48,
        ),
        _ => (
            0x54382d,
            0x886047,
            [0x2d5533, 0x668632, 0xa0bc45],
            2.72,
            2.14,
            vec3(1.90, 1.33, 1.8),
            -0.31,
        ),
    };
    let r = match k { Birch => 0.32, Fig => 0.66, _ => 0.41 };
    let radius = if matches!(k, Oak | Fig) { 0.31 } else { 0.21 };
    let fork = vec3(lean * 0.38, split, 0.07);
    let sides = [10, 6, 4][d];
    bole(b.f(bark), -Y * 0.30, fork, r, radius, sides);
    roots(b, bark, r, d);
    if d == 0 {
        for j in 0..if k == Birch { 24 } else { 9 } {
            let u = ray(j as f32 * TURN);
            let across = u.cross(Y);
            let t = 0.11 + 0.83 * (j as f32 * 0.376).fract();
            let at = (-Y * 0.30).lerp(fork, t) + u * (r + (radius - r) * t - 0.008);
            if k == Birch {
                b.f(if j % 4 == 0 { 0x594638 } else { 0x92745f });
                let ridge = at + u * 0.025;
                let mark = across * (0.09 + 0.024 * (j % 5) as f32);
                b.duk(
                    at - mark,
                    ridge + Y * 0.024,
                    at + mark,
                    ridge - Y * if j % 4 == 0 { 0.12 } else { 0.031 },
                );
            } else {
                let base = at - across * 0.035;
                b.f(if j % 3 == 0 { light } else { 0x402e2c });
                b.tri(base, at + Y * 0.68 - u * 0.029, at + across * 0.046);
            }
        }
    }
    // The oak opens above a fork. A pine carries its weight high on a
    // crooked mast, while an alder hangs close to the high-water mark.
    let rise = if k == Birch {
        3.48
    } else if k == Pine {
        2.13
    } else {
        2.66
    };
    let tip = fork + vec3(lean, rise, -0.27);
    bole(b.f(light), fork, tip, radius, 0.088, sides);
    let count = if k == Birch { 4 } else { 5 };
    for j in 0..if d == 2 { 4 } else { count } {
        let angle = [0.35, 3.54, 1.95, 5.08, 2.79][j];
        let u = ray(angle);
        let f = [0.46, 0.77, 0.29, 0.62, 0.95][j];
        let start = fork.lerp(tip, f * 0.54);
        let centre = fork + u * spread * (1.17 - 0.26 * f) + Y * (f * rise + 0.46);
        if d == 0 {
            let elbow = start.lerp(centre, 0.62) - Y * (0.26 + 0.25 * f);
            timber(b.f(bark), start, elbow, 0.17, 0.105, 5);
            timber(b.f(light), elbow.lerp(start, 0.09), centre, 0.109, 0.048, 4);
            timber(
                b.f(bark),
                elbow,
                centre + u.cross(Y) * ext.z * 0.69,
                0.074,
                0.,
                4,
            );
        } else {
            timber(b.f(bark), start, centre, 0.17, 0.06, 3);
        }
        crown(b, centre, ext * (0.76 + f * 0.24), colour, angle, d);
    }
    crown(b, tip + Y * 0.61, ext * 1.14, colour, 4.14, d);
    if k == Fig && d < 2 {
        // Air roots hang from the boughs. The longest nearly reach the ground.
        for j in 0..[7, 3][d] {
            let u = ray(0.35 + TURN * j as f32);
            let top = fork + u * (1.5 + 0.34 * (j % 4) as f32) + Y * 1.1;
            let foot = vec3(top.x * 0.93, [0.5, 2.4, 1.3][j % 3], top.z * 0.93);
            timber(b.f(if j % 2 == 0 { bark } else { 0x4d6a38 }), top, foot, 0.06, 0.035, 3);
        }
    }
    if k == Pine && d == 0 {
        for j in 0..6 {
            let u = ray(TURN * j as f32);
            let base = fork * (0.47 + j as f32 * 0.09);
            timber(
                b.f(0x754533),
                base,
                base + u * (0.57 + 0.22 * (j % 3) as f32) + Y * 0.26,
                0.089,
                0.,
                4,
            );
        }
    }
}

fn fir(b: &mut B, d: usize) {
    timber(
        b.f(0x51362f),
        -Y * 0.24,
        Y * 8.15,
        0.42,
        0.055,
        [8, 5, 4][d],
    );
    roots(b, 0x52382d, 0.41, d);
    let colours = [0x23524a, 0x286050, 0x316c56, 0x39765a, 0x467e5c, 0x63986a];
    // The tips sweep down before curling back up. Alternate longer boughs
    // and shortened gaps keep light between the staggered tiers.
    for (j, &green) in colours.iter().enumerate() {
        if d == 2 && ![0, 2, 5].contains(&j) {
            continue;
        }
        let y = 1.84 + j as f32 * 1.12;
        let r = 2.24 - j as f32 * 0.31;
        let n = [18, 10, 8][d];
        let head = Y
            * (y + if d == 2 && j < 5 {
                4.22
            } else {
                1.70 + r * 0.42
            });
        let inside = Y * (y + 0.38);
        let rim = |i: usize| {
            let a = (i % n) as f32 * TAU / n as f32 + j as f32 * 1.31;
            let reach = if i % 2 == 0 {
                1.0 + 0.11 * (3. * a).cos()
            } else {
                0.56
            };
            ray(a) * (reach * r) + Y * (y + r * (0.43 - 0.64 * reach))
        };
        for i in 0..n {
            let (a, z) = (rim(i), rim(i + 1));
            b.f(green).mask(BLAD).tri(head, a, z);
            b.f(0x173b38).mask(BLAD).tri(inside, z, a);
            if d == 0 && i % 2 == 0 {
                let u = a.with_y(0.).normalize();
                let side = u.cross(Y);
                let turn = a.lerp(head, 0.30);
                timber(b.f(0x48322e), inside - Y * 0.04, a, 0.059, 0., 3);
                b.f(if j < 3 { 0x35705a } else { 0x578763 }).mask(BLAD);
                let tip = a + u * (0.13 * r) - side * 0.05 + Y * 0.08;
                leaf(b, turn, tip, side * (0.105 * r));
            }
        }
    }
}

fn palm(b: &mut B, d: usize) {
    let centre = |t: f32| vec3(0.70 * t * t - 0.28 * t, 6.17 * t - 0.32, 0.25 * t);
    let sections = [10, 5, 2][d];
    for j in 0..sections {
        let t = j as f32 / sections as f32;
        let radius = 0.39 - 0.17 * t;
        let a = centre(t);
        let z = centre((j + 1) as f32 / sections as f32);
        bole(
            b.f(if j % 3 == 0 { 0x80502e } else { 0x976441 }),
            a,
            z,
            radius,
            0.39 - 0.17 * ((j + 1) as f32 / sections as f32),
            [7, 5, 3][d],
        );
        if d == 0 {
            timber(
                b.f(0xc28b50),
                z - Y * 0.078,
                z,
                radius + 0.036,
                radius + 0.05,
                7,
            );
        }
    }
    let base = centre(1.);
    for j in 0..[11, 9, 7][d] {
        let angle = j as f32 * TURN;
        let (u, side) = (ray(angle), ray(angle).cross(Y));
        let reach = 2.84 + 0.42 * (angle * 4.).sin();
        let top = if j < 5 { 1.45 } else { 0.63 };
        let spine = |t: f32| {
            base + u * (reach * t)
                + Y * (top * (t * 2.7).sin() - t * t * (0.58 + 0.42 * (j % 3) as f32))
        };
        b.f([0x568b44, 0x437039, 0x94a639, 0x386841][j % 4])
            .mask(BLAD);
        if d == 0 {
            for k in 0..6 {
                let t = k as f32 / 6.;
                let (a, z) = (spine(t), spine(t + 1. / 6.));
                let spread = 0.11 + 0.49 * (TAU * t * 0.49).sin();
                let edge = z + u * 0.12 - Y * (spread * 0.43);
                b.duk(
                    a,
                    z,
                    edge + side * spread,
                    a + side * spread * 0.57 - Y * (spread * 0.32),
                );
                b.duk(
                    z,
                    a,
                    a - side * spread * 0.57 - Y * (spread * 0.35),
                    edge - side * spread,
                );
            }
        } else {
            let rib = spine(0.46);
            b.duk(base, rib + side * 0.68, spine(1.), rib - side * 0.68);
        }
    }
    if d < 2 {
        for j in 0..if d == 0 { 5 } else { 2 } {
            b.f(0xab702f).klot(
                base + ray(j as f32 * TURN) * 0.27 - Y * (0.11 + j as f32 * 0.05),
                vec3(0.165, 0.26, 0.18),
                0,
                0.08,
            );
        }
    }
}

// The grove attaches bracket fungi only while this snag stands.
fn snag(b: &mut B, d: usize) {
    let fork = vec3(0.08, 3.55, -0.17);
    let snap = vec3(-0.54, 5.87, 0.19);
    let n = [10, 6, 4][d];
    b.f(0x50403a).ror(-Y * 0.24, fork, 0.46, 0.27, n);
    b.f(0xa08263).ror(fork, snap, 0.28, 0.18, n);
    roots(b, 0x423431, 0.42, d);
    for j in 0..[5, 3, 2][d] {
        let u = ray(0.66 + j as f32 * TURN);
        let start = if j % 2 == 0 {
            fork - Y * 0.72
        } else {
            fork.lerp(snap, 0.40)
        };
        let end = start + u * (1.60 - 0.18 * j as f32) + Y * (1.04 + 0.26 * j as f32);
        let bend = start.lerp(end, 0.53) + u * 0.4 - Y * 0.35;
        timber(b.f(0x695447), start, bend, 0.17, 0.085, [6, 4, 3][d]);
        timber(
            b.f(0xb39772),
            bend.lerp(start, 0.1),
            end,
            0.088,
            0.,
            [5, 4, 3][d],
        );
        if d == 0 {
            timber(
                b.f(0xa78163),
                bend,
                bend + Y * 0.69 - u * 0.29,
                0.053,
                0.,
                4,
            );
            let near = snap + u * 0.095;
            timber(
                b.f(0xdac098),
                near - Y * 0.07,
                near + u * 0.08 + Y * (0.17 + 0.10 * j as f32),
                0.08,
                0.,
                4,
            );
        }
    }
}

// Pleated gills radiate from a pale central stem. The smaller ground
// clusters retain the same rolled lip and quiet, luminous underside.
fn fungus(b: &mut B, base: Vec3, r: f32, h: f32, d: usize, tall: bool) {
    let n = if tall { [18, 9, 6][d] } else { [6, 4, 3][d] };
    let stem = if tall { 0.40 } else { r * 0.43 };
    let core = base + Y * (0.76 * h) + Vec3::X * (0.14 * r);
    timber(
        b.f(0xc0ad95),
        base - Y * stem * 0.56,
        core,
        stem,
        stem * 0.61,
        if tall { n / 2 } else { 3 },
    );
    let apex = base + Y * h - Vec3::Z * (0.1 * r);
    let edge = |i: usize| {
        let a = (i % n) as f32 * TAU / n as f32;
        core + ray(a) * r * (1. + 0.08 * (3. * a).cos()) + Y * (0.12 + 0.05 * (4. * a).sin()) * r
    };
    for i in 0..n {
        let (a, z) = (edge(i), edge(i + 1));
        b.f(if tall { 0x754580 } else { 0x56cdc1 })
            .mask(if tall { 0. } else { GLOD })
            .tri(apex, a, z);
        let low = core - Y * (0.17 * r);
        if tall && d < 2 {
            let hem = Y * (0.084 * r);
            b.f(0xb87bad).fyr(a - hem, z - hem, z, a);
            b.f(if i % 2 == 0 { 0x8be4c4 } else { 0x448c94 })
                .mask(GLOD)
                .tri(low, z - hem, a - hem);
            if d == 0 {
                b.f(0x503b59).tri(low, a - hem, a - hem * 1.92);
                let spot = apex.lerp(a, 0.45 + 0.16 * (i % 3) as f32) + Y * 0.012;
                let axis = ray(i as f32 * TAU / n as f32);
                b.f(0xb29bca);
                leaf(b, spot, spot + (a - apex) * 0.085, axis.cross(Y) * 0.045);
            }
        } else {
            b.f(0x629eab).mask(GLOD).tri(low, z, a);
        }
    }
}

fn understory(b: &mut B, kind: Kind, d: usize) {
    use Kind::*;
    let n = [10, 5, 3][d];
    for j in 0..n {
        let u = ray(j as f32 * TURN);
        let side = u.cross(Y);
        let length = 0.56 + 0.11 * ((j * 3 + 2) % 5) as f32;
        let foot = u * 0.14 - Y * 0.04;
        match kind {
            Fern => {
                let tip = foot + (Y * (0.39 + 0.09 * (j % 3) as f32) + u * 0.83) * length;
                b.f([0x759637, 0x437a38, 0x9dab37][j % 3]).mask(BLAD);
                let ridge = foot.lerp(tip, 0.55) + Y * 0.23;
                if d == 0 {
                    b.duk(foot, ridge + side * 0.063, tip, ridge - side * 0.063);
                    for k in 0..3 {
                        let base = foot.lerp(ridge, 0.4 + 0.28 * k as f32);
                        let point = base + u * 0.21 + Y * (0.20 - 0.064 * k as f32);
                        for sign in [-1., 1.] {
                            let end = point + side * (sign * 0.17);
                            b.tri(base, end, point);
                            b.tri(point, end, base);
                        }
                    }
                } else {
                    b.duk(foot, ridge + side * 0.16, tip, ridge - side * 0.16);
                }
            }
            Rush | Reed => {
                let tip = foot + (Y * 1.14 + u * 0.41) * length;
                if j == 0 && d == 2 {
                    b.f(if kind == Rush { 0x86462b } else { 0xe4c783 })
                        .mask(BLAD);
                    leaf(b, foot, foot + Y * 1.48 + u * 0.17, side * 0.07);
                }
                b.f([0x668149, 0x97a34d, 0xc0ad57][j % 3]).mask(BLAD);
                let bend = foot.lerp(tip, 0.7) - u * 0.12;
                b.duk(foot, bend + side * 0.076, tip, bend - side * 0.076);
                if (d == 0 && j < 3) || (d == 1 && j == 0) {
                    let head = foot + u * 0.19 + Y * (1.15 + 0.13 * j as f32);
                    timber(b.f(0xa6a85b).mask(BLAD), foot, head, 0.022, 0.015, 3);
                    if kind == Rush {
                        b.f(0x86462b)
                            .mask(BLAD)
                            .ror(head, head + Y * 0.22, 0.051, 0.039, 4);
                    } else {
                        for v in [u, side, -u, -side] {
                            b.f(0xe4c783).mask(BLAD);
                            leaf(
                                b,
                                head - Y * 0.053,
                                head + Y * 0.16 + v * 0.11,
                                v.cross(Y) * 0.041,
                            );
                        }
                    }
                }
            }
            Heath | Thistle => {
                let thorn = kind == Thistle;
                let tip = foot + (u * 0.39 + Y * if thorn { 0.38 } else { 0.56 }) * length;
                b.f(if thorn { 0x609674 } else { 0x657432 }).mask(BLAD);
                leaf(b, foot, tip, side * 0.11);
                if j == 0 && thorn && d == 2 {
                    let head = Y * 0.83;
                    timber(b.f(0x686b39).mask(BLAD), foot, head, 0.038, 0.024, 3);
                    b.f(0xbe73a7).mask(BLAD).kon(head, 0.111, 0., 0.19, 4);
                }
                if j < (if thorn { 1 } else { 3 }) && d != 2 {
                    let head = if thorn { Y * 0.86 } else { tip + Y * 0.035 };
                    timber(b.f(0x686b39).mask(BLAD), foot, head, 0.028, 0.013, 3);
                    b.f(if thorn { 0x844775 } else { 0xb7618a })
                        .mask(BLAD)
                        .klot(head, vec3(0.083, 0.125, 0.092), 0, 0.13);
                    if d == 0 {
                        for i in 0..4 {
                            let v = ray(TURN * i as f32);
                            b.f(if thorn { 0xe79ed6 } else { 0xe69d9b }).mask(BLAD);
                            leaf(
                                b,
                                head + Y * 0.036,
                                head + v * 0.079 + Y * 0.185,
                                v.cross(Y) * 0.041,
                            );
                        }
                    }
                }
            }
            _ => unreachable!(),
        }
    }
}

fn duff(b: &mut B, kind: Kind, d: usize) {
    if kind == Kind::Moss {
        for j in 0..[6, 3, 1][d] {
            let u = ray(j as f32 * TURN);
            let centre = u * (j as f32 * 0.083) - Y * 0.025;
            pad(
                b,
                centre,
                vec3(0.34, 0.135, 0.27),
                [0x254437, 0x487442, 0x899737],
                j as f32,
                6,
                false,
            );
            if d == 0 && j < 3 {
                let top = centre + Y * 0.175;
                timber(b.f(0xb19d51), centre, top, 0.012, 0.006, 3);
                b.f(0xdac855).mask(BLAD).kon(top, 0.018, 0., 0.049, 3);
            }
        }
        return;
    }
    let needles = kind == Kind::Needle;
    for j in 0..[22, 10, 4][d] {
        let angle = TURN * j as f32;
        let centre = ray(angle) * (0.10 + 0.57 * (j as f32 * 0.415).fract())
            + Y * (0.027 + 0.01 * angle.sin());
        let u = ray(angle * 1.4);
        let side = u.cross(Y);
        if needles {
            b.f([0x8c572f, 0x9c6c34, 0xba8945, 0x78623c][j % 4]);
            for sign in [-1., 1.] {
                b.tri(
                    centre,
                    centre + side * 0.021,
                    centre + u * 0.26 + side * sign * 0.09 + Y * 0.019,
                );
            }
        } else {
            b.f([0xc4752f, 0xab4622, 0xf8bb37, 0x924e27, 0xd39844][j % 5]);
            let axis = u * (0.116 + 0.019 * (j % 4) as f32);
            b.fyr(
                centre - axis,
                centre + side * 0.067 + Y * 0.01,
                centre + axis,
                centre - side * 0.078 + Y * 0.035,
            );
        }
    }
}

pub(crate) fn mesh(kind: Kind, detail: u8) -> Nat {
    use Kind::*;
    let d = detail.min(2) as usize;
    let mut b = B::ny();
    // In a grove, CUSTOM0.xy carries sway per metre and the height of
    // the rigid base. Buds, stems and luminous tips move as one plant.
    let (flex, base) = match kind {
        Oak | Pine | Fir | Alder | Fig => (0.023, 1.4),
        Birch | Palm => (0.035, 1.4),
        Bluebell | CottonGrass | Willowherb => (0.155, 0.),
        Reed | Rush | Sedge | Fern | Bracken | GlowFern => (0.105, 0.),
        Thistle | Bramble | Heather | Heath | Iceflower | SulphurBloom => (0.069, 0.),
        Agave => (0.022, 0.),
        Snag | Stump | Log | Litter | Cap | Glow | Moss | Needle | Lily | Lotus | ShelfFungus
        | CrystalFan => (0., 0.),
    };
    b.led = [flex, base, 0., -99.];
    match kind {
        Oak | Pine | Birch | Alder | Fig => grove(&mut b, kind, d),
        Fir => fir(&mut b, d),
        Palm => palm(&mut b, d),
        Snag => snag(&mut b, d),
        Stump if d == 2 => {
            b.f(0x5e4430).kon(-Y * 0.14, 0.51, 0.39, 0.74, 5);
        }
        Stump => {
            b.vid(Y * 0.07, |b| super::woodland::stump(b, d == 0));
        }
        Log if d == 2 => {
            b.f(0x634133)
                .ror(vec3(-2.45, 0.45, 0.), vec3(2.45, 0.45, 0.), 0.45, 0.45, 5);
            timber(
                &mut b,
                vec3(-2.31, 0.55, 0.),
                vec3(-2.36, 1.26, 0.16),
                0.17,
                0.,
                4,
            );
        }
        Log => {
            b.vid(-Y * 0.08, |b| super::woodland::windfall(b, d == 0));
        }
        Cap => fungus(&mut b, Vec3::ZERO, 1.96, 4.14, d, true),
        Glow => {
            for i in 0..[4, 2, 1][d] {
                let u = ray(i as f32 * TURN);
                fungus(
                    &mut b,
                    u * (0.18 + 0.04 * i as f32),
                    0.20,
                    0.67 - 0.099 * i as f32,
                    d,
                    false,
                );
            }
        }
        Litter | Moss | Needle => duff(&mut b, kind, d),
        Fern | Heath | Rush | Reed | Thistle => understory(&mut b, kind, d),
        Willowherb | Bluebell | Bracken | Bramble | Sedge | Lily | Lotus | Agave | Heather
        | CottonGrass | Iceflower | SulphurBloom | ShelfFungus | GlowFern | CrystalFan => {
            flowers::grow(&mut b, kind, d)
        }
    }
    b.nat
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn growth_keeps_attachments_still_and_pads_above_water() {
        use Kind::*;
        for d in 0..3 {
            for k in [ShelfFungus, CrystalFan, Lily, Lotus] {
                let m = mesh(k, d);
                assert!(m.led.iter().all(|l| l[0] == 0.));
                if matches!(k, Lily | Lotus) {
                    assert!(m.p.iter().all(|p| p.y > 0.02));
                }
            }
            for k in [Oak, Palm, Bracken, GlowFern, Sedge, Bluebell, CottonGrass] {
                let m = mesh(k, d);
                assert!(m.led[0][0] > 0.);
                assert!(m.led.iter().all(|l| *l == m.led[0]));
                assert!(m.uv.iter().all(|uv| uv[0] == 0.));
                assert!(m.p.iter().any(|p| p.y <= m.led[0][1]));
            }
        }
    }

    #[test]
    fn growth_retains_scale_and_sheds_triangles() {
        use Kind::*;
        let colonies = [
            Willowherb,
            Bluebell,
            Bracken,
            Bramble,
            Sedge,
            Lily,
            Lotus,
            Agave,
            Heather,
            CottonGrass,
            Iceflower,
            SulphurBloom,
            ShelfFungus,
            GlowFern,
            CrystalFan,
        ];
        for k in [
            Oak, Fig, Birch, Fir, Pine, Alder, Palm, Snag, Stump, Log, Rush, Fern, Heath, Litter, Cap,
            Glow, Reed, Thistle, Moss, Needle,
        ]
        .into_iter()
        .chain(colonies)
        {
            let mut last = usize::MAX;
            let mut peak = 0.;
            for d in 0..3 {
                let m = mesh(k, d);
                let triangles = m.p.len() / 3;
                let h = m.p.iter().map(|p| p.y).fold(0., f32::max);
                if d == 0 {
                    peak = h;
                }
                assert!(!m.p.is_empty() && m.p.len() % 3 == 0);
                assert_eq!(m.p.len(), m.n.len());
                if matches!(k, Cap | Glow | CrystalFan | GlowFern) {
                    assert!(m.uv.iter().any(|uv| uv[1] == GLOD));
                }
                assert!(
                    triangles > 0 && triangles < last && triangles <= [1000, 260, 90][d as usize],
                    "{k:?} at {d}, {triangles} triangles"
                );
                if colonies.contains(&k) {
                    // Dense, short-lived cover is instanced by the hundreds.
                    assert!(triangles <= [336, 120, 60][d as usize], "{k:?} at {d}");
                }
                last = triangles;
                assert!((h - peak).abs() <= 0.25 * peak + 0.14, "{k:?} at {d}");
                assert!(m.p.iter().all(|p| p.is_finite()));
                assert!(m.n.iter().all(|n| n.is_normalized()));
                assert_eq!(m.p.len(), m.uv.len());
                assert_eq!(m.p.len(), m.f.len());
                assert_eq!(m.p.len(), m.led.len());
            }
        }
    }
}
