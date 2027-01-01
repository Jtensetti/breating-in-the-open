//! Five tools with the same grip point in the outstretched right hand.
//! Local +Z runs from the hand to the tip. The shader moves the tool
//! as a whole so that the neck of the bottle, for one, does not bend at the wrist.
use crate::bygg::{B, GLOD, M4, Nat};
use crate::kit::BRONS;
use karna::kemi::El;
use karna::{Vec3, vec3};

pub const TID: f32 = 0.39;
const FASTE: Vec3 = vec3(-0.328, 1.14, 0.41);
const MESSING: u32 = 0xe9b358;
const KOPPAR: u32 = 0xb65a36;
const JARN: u32 = 0x45535e;
const LADER: u32 = 0x793f2c;
const TRA: u32 = 0xb87b46;
const LACK: u32 = 0x1d665e;

/// Two finishes per tool. Air needs no magazine.
pub fn nyckel(lod: u32, nr: u8, fylld: bool) -> u32 {
    lod + 420 + nr as u32 + if nr != 1 && fylld { 10 } else { 0 }
}

pub fn nat(k: u32) -> Option<Nat> {
    let n = k % 1000;
    if !matches!(n, 421..=425 | 432..=435) {
        return None;
    }
    let el = El::fran((n % 10 - 1) as u8);
    let fylld = n > 430;
    let nara = k < 1000;
    let fjarr = k >= 2000;
    let mut b = B::ny();
    let z = |d| Vec3::Z * d;
    b.m = M4::flytt(FASTE);
    b.ben(37, FASTE, -99.);
    let sidor = if fjarr {
        4
    } else if nara {
        9
    } else {
        6
    };
    b.f(LADER).ror(z(-0.072), z(0.103), 0.027, 0.023, sidor);
    if !fjarr {
        for d in [-0.072, 0.052] {
            b.f(MESSING)
                .mask(BRONS)
                .ror(z(d), z(d + 0.013), 0.03, 0.03, sidor);
        }
    }
    match el {
        El::Luft => {
            // Pleated hide between two lacquered boards. Only the body of
            // the bellows closes on the stroke. The mouth stays still.
            b.ben(38, FASTE, -99.);
            let antal = if nara { 7 } else { 3 };
            for i in 0..antal {
                let t = i as f32 / antal as f32;
                let w = 0.083 - 0.032 * t;
                b.f(if i % 2 == 0 { 0x98432c } else { 0x5f2d22 }).ror(
                    z(0.038 + 0.154 * t),
                    z(0.038 + 0.154 * (t + 1. / antal as f32)),
                    w,
                    w * (if i % 2 == 0 { 0.83 } else { 1.08 }),
                    sidor,
                );
            }
            for s in [-1., 1.] {
                b.f(LACK)
                    .lada(vec3(0., s * 0.066, 0.101), 0.075, 0.011, 0.093);
                if nara {
                    for x in [-0.052, 0.052] {
                        for d in [0.025, 0.179] {
                            b.f(MESSING).mask(BRONS).kon(
                                vec3(x, s * 0.076, d),
                                0.008,
                                0.007,
                                s * 0.007,
                                6,
                            );
                        }
                    }
                }
            }
            b.ben(37, FASTE, -99.);
            b.f(MESSING)
                .mask(BRONS)
                .ror(z(0.172), z(0.27), 0.06, 0.027, sidor);
            if !fjarr {
                b.f(JARN).ror(z(0.269), z(0.271), 0.017, 0.017, sidor);
            }
        }
        El::Eld => {
            // Scissor legs, a moving rivet and jaws with room for a glowing coal.
            for s in [-1., 1.] {
                let a = vec3(s * 0.067, 0., 0.207);
                let d = vec3(-s * 0.036, 0., 0.022);
                b.f(JARN).mask(BRONS).ror(d, a, 0.018, 0.013, sidor);
                b.f(KOPPAR)
                    .mask(BRONS)
                    .ror(a, vec3(s * 0.039, 0., 0.27), 0.023, 0.016, sidor);
            }
            b.f(MESSING)
                .mask(BRONS)
                .kon(vec3(0., -0.027, 0.087), 0.029, 0.029, 0.053, sidor);
            if fylld {
                b.f(0xff7022).mask(GLOD).klot(
                    z(0.216),
                    vec3(0.054, 0.064, 0.057),
                    nara as u32,
                    0.065,
                );
                if nara {
                    for s in [-1., 1.] {
                        b.f(0x592e27).klot(
                            vec3(s * 0.025, 0.029, 0.217),
                            vec3(0.032, 0.03, 0.033),
                            0,
                            0.2,
                        );
                    }
                }
            }
        }
        El::Vatten => {
            // Blue ceramic, a carrying strap and a level window in contrast.
            let f = if fylld { 0x27a9d8 } else { 0x396076 };
            b.f(f)
                .klot(z(0.129), vec3(0.099, 0.113, 0.111), nara as u32, 0.);
            b.f(LACK).ror(z(0.176), z(0.252), 0.06, 0.031, sidor);
            b.f(MESSING)
                .mask(BRONS)
                .ror(z(0.247), z(0.27), 0.044, 0.046, sidor);
            if !fjarr {
                b.f(if fylld { 0x90f4ff } else { 0x15344a }).ror(
                    z(0.267),
                    z(0.271),
                    0.028,
                    0.028,
                    sidor,
                );
                b.f(LADER).hjul(z(0.129), 0.118, 0.022, 0.014, sidor + 4);
            }
            if nara {
                for s in [-1., 1.] {
                    b.f(MESSING).mask(BRONS).klot(
                        vec3(s * 0.114, 0., 0.129),
                        vec3(0.011, 0.018, 0.018),
                        0,
                        0.,
                    );
                    b.f(0xa6e5f1).ror(
                        vec3(s * 0.084, 0.061, 0.105),
                        vec3(s * 0.061, 0.076, 0.076),
                        0.009,
                        0.005,
                        6,
                    );
                }
            }
        }
        El::Kold => {
            // A wide open ice scoop with a wooden back, a reinforced edge and sides.
            b.f(TRA).ror(z(0.027), z(0.15), 0.024, 0.034, sidor);
            b.f(0x6996ac)
                .mask(BRONS)
                .lada(vec3(0., -0.026, 0.178), 0.097, 0.013, 0.091);
            for s in [-1., 1.] {
                b.f(0x416785)
                    .lada(vec3(s * 0.087, 0.003, 0.177), 0.011, 0.037, 0.086);
            }
            for x in [-0.0505, 0.0505] {
                b.f(0xdff3ef)
                    .mask(BRONS)
                    .lada(vec3(x, -0.023, 0.263), 0.0505, 0.016, 0.007);
            }
            if fylld {
                b.f(0x77d6e5)
                    .klot(vec3(0., 0.026, 0.177), vec3(0.074, 0.077, 0.081), 0, 0.09);
                if !fjarr {
                    b.f(0xd9fcff).klot(
                        vec3(-0.034, 0.059, 0.149),
                        vec3(0.04, 0.054, 0.046),
                        0,
                        0.06,
                    );
                }
            }
        }
        El::Blixt => {
            // Copper winding and insulators between two separate contact pins.
            b.f(JARN).ror(z(0.05), z(0.185), 0.073, 0.064, sidor);
            for s in [-1., 1.] {
                let a = vec3(s * 0.061, 0., 0.137);
                b.f(MESSING)
                    .mask(BRONS)
                    .ror(a, vec3(s * 0.039, 0., 0.27), 0.024, 0.015, sidor);
                if !fjarr {
                    b.f(0xe9d9c3)
                        .ror(a + z(0.026), a + z(0.048), 0.032, 0.032, sidor);
                }
            }
            if !fjarr {
                let n = if nara { 6 } else { 3 };
                for i in 0..n {
                    let q = z(0.06 + 0.085 * i as f32 / n as f32);
                    b.f(KOPPAR)
                        .mask(BRONS)
                        .ror(q, q + z(0.009), 0.079, 0.079, sidor);
                }
            }
            b.f(if fylld { 0xaf82ff } else { 0x5e4d7e })
                .mask(if fylld { GLOD } else { BRONS })
                .klot(z(0.196), vec3(0.037, 0.046, 0.072), nara as u32, 0.);
        }
    }
    Some(b.nat)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn fem_spetsar_i_serverns_grepp_och_inom_a07() {
        let p = karna::verktyg::grepp(Vec3::ZERO, Vec3::Z);
        for (lod, budget) in [(0, 18000), (1000, 5000), (2000, 900)] {
            let kropp = (0..15)
                .map(|k| crate::kit::nat(lod + k).unwrap().p.len() / 3)
                .max()
                .unwrap();
            let surf = crate::modeller::surfskold().p.len() / 3;
            for nr in 1..=5 {
                for laddad in [false, true] {
                    let m = nat(nyckel(lod, nr, laddad)).unwrap();
                    assert!(m.p.iter().all(|q| q.is_finite()));
                    assert!(m.p.iter().any(|q| q.distance(FASTE) < 0.09));
                    assert!(m.p.iter().any(|q| q.distance(p) < 0.068));
                    assert!(m.p.iter().all(|q| q.x < -0.15 && q.y < 1.32));
                    assert!(m.p.len() / 3 + kropp + surf <= budget);
                    eprintln!(
                        "verktyg {nr}, lod {lod}, fyllt {laddad}: {} tris",
                        m.p.len() / 3
                    );
                }
            }
        }
    }
}
