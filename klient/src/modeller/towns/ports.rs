//! Local houses outside the shared terraces. The first four survey books
//! correspond to Candlewick, Pelican's Table, Ovenbird and the Split Quay.
use super::rows::plate;
use super::*;

fn port(h: &Building) -> u32 {
    if h.front() == Front::Local {
        h.seed / 40_000_000
    } else {
        u32::MAX
    }
}

pub(super) fn swept(h: &Building) -> bool {
    let district = port(h);
    matches!(district, 2 | 3)
        && match h.kind {
            Use::Hall | Use::Inn | Use::Tower => true,
            Use::Shop | Use::House => district == 3 || (h.seed.wrapping_mul(47) >> 6) % 3 == 0,
            _ => false,
        }
}

pub(super) fn paint(h: &Building, p: &mut Pigment) {
    if !matches!(
        h.kind,
        Use::House | Use::Shop | Use::Inn | Use::Hall | Use::Tower
    ) {
        return;
    }
    let s = h.seed.wrapping_mul(0x9e37_79b9).rotate_right(5);
    let choose = |a: &[u32], k: u32| a[(s.rotate_left(k) as usize) % a.len()];
    let civic = matches!(h.kind, Use::Hall | Use::Tower | Use::Inn);
    let kiln = if swept(h) {
        p.beam = if civic {
            0xa3301d
        } else {
            choose(&[0x842b1d, 0x51302a, 0x35212a, 0x5b3226], 9)
        };
        p.trim = if civic { 0xffbf55 } else { 0xe6b379 };
        p.dye = choose(&[0xc13625, 0x273b5f, 0x244348, 0xa33930], 2);
        p.lime = choose(&[0xf4deaf, 0xecc88a, 0xffe6c6, 0xe5d6b3], 4);
        choose(&[0x314553, 0x294a4d, 0x3e474e, 0x3c465d, 0x2d5a58], 16)
    } else {
        match port(h) {
            0 => {
                p.lime = mix(
                    p.lime,
                    choose(&[0xf1ba56, 0xf5ebcf, 0xda7655, 0xf8cca7, 0xb1bdad], 7),
                    142,
                );
                choose(&[0x38596f, 0x834445, 0xa35637, 0x51475c, 0x525068], 13)
            }
            1 => {
                p.lime = mix(
                    p.lime,
                    choose(&[0xffded0, 0xffebbc, 0xf79168, 0xe99550, 0xe9ca96], 11),
                    138,
                );
                p.dye = choose(&[0x236972, 0x973b35, 0x3c516f, 0x277057, 0x904537], 6);
                choose(&[0xa04d3c, 0xb8522a, 0xaf773c, 0x4f8285], 18)
            }
            2 => {
                p.beam = mix(p.beam, 0x37222e, 121);
                p.lime = mix(
                    p.lime,
                    choose(&[0xc79679, 0xdb7752, 0xa75e43, 0xe6ba83], 22),
                    135,
                );
                choose(&[0x963831, 0x344653, 0x434658, 0x763934], 9)
            }
            _ => return,
        }
    };
    p.roof = mix(kiln, p.roof, 42);
}

pub(super) fn facade(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    if !swept(h) {
        return;
    }
    let civic = matches!(h.kind, Use::Hall | Use::Tower | Use::Inn);
    let n = if civic { 4 } else { 1 };
    for k in 0..n {
        b.med(M4::ry(k as f32 * FRAC_PI_2), |b| {
            let (x, z) = if k % 2 == 0 {
                (h.hx, h.hz)
            } else {
                (h.hz, h.hx)
            };
            for storey in 1..=h.floors {
                let v = Z * z + Y * (STOREY * storey as f32);
                if storey < h.floors && civic {
                    let points = [-1., -0.93, -0.73, 0., 0.73, 0.93, 1.];
                    let edge = |u: f32| v + vec3((x + 0.36) * u, -0.115 + 0.292 * u.powi(8), 0.36);
                    for pair in points.windows(2) {
                        let (a, c) = (edge(pair[0]), edge(pair[1]));
                        let fold = Y * 0.326 - Z * 0.397;
                        b.f(p.roof).duk(a, c, c + fold, a + fold);
                        b.f(p.trim).fyr(a - Y * 0.087, c - Y * 0.087, c, a);
                    }
                }
                if lod != 0 {
                    continue;
                }
                let c = v + Z * 0.203 - Y * 0.251;
                plate(b.f(p.beam), c, x, 0.121);
                for i in -3..=3 {
                    let bracket = c + X * (x * 0.291 * i as f32) + Z * 0.046;
                    plate(b.f(p.trim), bracket, 0.174, 0.044);
                    plate(b.f(p.beam), bracket - Y * 0.093, 0.079, 0.094);
                }
            }
        });
    }
    if lod != 0 {
        return;
    }
    let y = if civic { 2.95 } else { 2.83 };
    for s in [-1., 1.] {
        let at = vec3(s * (h.hx - 0.48), y, h.hz + 0.29);
        b.f(p.beam).lada(at - Y * 0.042, 0.051, 0.054, 0.314);
        if civic || h.kind == Use::Shop || (h.seed & 4 == 0 && s < 0.) {
            neon::paper_lamp(
                b,
                at,
                if civic || h.seed & 128 == 0 {
                    0xff481b
                } else {
                    0xffad48
                },
            );
        }
    }
    // A projecting ridge cap with turned-up cheek boards on timber gables.
    if r.kind == RoofKind::Gable {
        let end = vec3(0., r.centre.y + r.rise, h.hz + 0.36);
        for s in [-1., 1.] {
            let at = vec3(s * (h.hx + 0.36), r.centre.y, h.hz + 0.36);
            let peak = at.lerp(end, 0.21);
            b.f(p.roof).tri(at, peak, at + Y * 0.376);
            b.f(p.roof).tri(at + Y * 0.376, peak, at);
            line(
                b.f(p.trim),
                at + Y * 0.376 + Z * 0.028,
                peak + Z * 0.028,
                0.049,
            );
        }
    }
}

/// The eave turns at the hip. The tile surface bows very slightly between
/// crest and lip while staying close to the surveyed roof collision.
pub(super) fn cover(b: &mut B, p: &Pigment, r: Roof, lod: u8) {
    let (x, z) = (r.half.x, r.half.y);
    let spire = r.kind == RoofKind::Spire;
    let crest = |a: Vec3| {
        if spire {
            Y * r.rise
        } else if x > z {
            vec3((x - 0.75 * z) * a.x.signum(), r.rise, 0.)
        } else {
            vec3(0., r.rise, (z - 0.75 * x) * a.z.signum())
        }
    };
    let corners = [
        vec3(-x, 0., z),
        vec3(x, 0., z),
        vec3(x, 0., -z),
        vec3(-x, 0., -z),
    ];
    let cuts: &[f32] = match lod {
        0 => &[0., 0.074, 0.219, 0.781, 0.926, 1.],
        1 => &[0., 0.203, 0.797, 1.],
        _ => &[0., 1.],
    };
    let courses: &[f32] = match lod {
        0 => &[0., 0.08, 0.36, 0.71, 0.93, 1.],
        1 => &[0., 0.25, 1.],
        _ => &[0., 1.],
    };
    for j in 0..4 {
        let a = corners[j];
        let c = corners[(j + 1) % 4];
        let u = crest(a);
        let v = crest(c);
        let out = (c - a).cross(Y).normalize();
        let tile = |k: f32, t: f32| {
            let lift = if lod < 2 {
                0.337 * (2. * k - 1.).powi(8) * (1. - t).powi(4) - 0.58 * t * (1. - t)
            } else {
                0.
            };
            a.lerp(c, k).lerp(u.lerp(v, k), t) + Y * lift
        };
        for cut in cuts.windows(2) {
            let (lo, hi) = (cut[0], cut[1]);
            for (i, pair) in courses.windows(2).enumerate() {
                let (d, e) = (pair[0], pair[1]);
                let tint = if i == 0 && lod < 2 {
                    mix(p.roof, 0x101321, 97)
                } else if e == 1. && lod == 0 {
                    mix(p.roof, BRASS, 69)
                } else {
                    mix(p.roof, LINEN, i as u32 * 4)
                };
                b.f(tint)
                    .fyr(tile(lo, d), tile(hi, d), tile(hi, e), tile(lo, e));
            }
            if lod == 2 {
                continue;
            }
            let edge = tile(lo, 0.);
            let end = tile(hi, 0.);
            let lip = Y * 0.105;
            b.f(p.trim).fyr(edge - lip, end - lip, end, edge);
            if lod == 0 {
                let foot = |v: Vec3| v.with_y(-0.19) - out * 0.43;
                b.f(p.beam)
                    .fyr(edge - lip, foot(edge), foot(end), end - lip);
            }
        }
        if lod == 0 {
            for run in courses.windows(2) {
                let q = tile(0., run[0]);
                let t = tile(0., run[1]);
                let w = (c - a).normalize() * 0.093;
                b.f(mix(p.roof, p.trim, 132))
                    .fyr(q + Y * 0.085, q + w, t + w, t + Y * 0.085);
            }
        }
    }
    if spire {
        let at = Y * r.rise;
        b.f(p.trim)
            .mask(BRONS)
            .kon(at - Y * 0.11, 0.181, 0.027, 0.934, 6);
        if lod == 0 {
            for i in 0..4 {
                b.kon(
                    at + Y * (i as f32 * 0.177),
                    0.264 - i as f32 * 0.033,
                    0.148,
                    0.073,
                    7,
                );
            }
        }
    } else if lod < 2 {
        let a = crest(corners[0]);
        let c = crest(corners[2]);
        b.f(p.beam).ror(a, c, 0.165, 0.165, 5);
        for s in [a, c] {
            b.f(p.trim).mask(BRONS).ror(
                s,
                s + (s - Y * r.rise).normalize() * 0.454 + Y * 0.31,
                0.141,
                0.068,
                4,
            );
        }
    }
}
