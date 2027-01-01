//! K1 and L4. Build the frames and rails once per room. All moving geometry
//! starts from the same positions as karna::mote, with no clock or collider of its own.
use crate::bygg::{B, GLOD, M4, Nat};
use crate::kit::BRONS;
use karna::instans::Instans;
use karna::mote::{Mote, Vad};
use karna::{Vec3, vec3};
use std::f32::consts::{FRAC_PI_2, TAU};

mod crucible;
mod sparks;
mod tells;
mod charge;

pub const VAGN: u32 = 950;
pub const BROMS: u32 = 951;
pub const REP: u32 = 952;
pub const KNUT: u32 = 953;
pub const LUCKA: u32 = 954;
pub const LINA: u32 = 955;

// UV.y in figur.gdshader. Heat does not depend on burning or frozen.
const HETTA: f32 = 10.;
const DRAG: f32 = 11.;
const VED: u32 = 0x754133;
const BAND: u32 = 0x402e30;
const MALM: u32 = 0x4c4345;
const GULD: u32 = 0xefb85b;
const KOPPAR: u32 = 0xb36a3c;
const LINA_FARG: u32 = 0xd69548;
const STILL: [f32; 4] = [0., 0., 200., 0.];
const VIT: [f32; 4] = [1., 1., 1., 0.3];
const R: f32 = 0.271;
const TAG: Vec3 = vec3(0., 0.96, 0.42);

pub fn nat(k: u32) -> Option<Nat> {
    let mut b = B::ny();
    match k {
        VAGN => vagn(&mut b),
        BROMS => broms(&mut b),
        REP => rep(&mut b, 0.045),
        KNUT => knut(&mut b),
        LUCKA => lucka(&mut b),
        LINA => rep(&mut b, 0.022),
        960..=965 => return tells::mesh(k),
        966..=969 => return sparks::mesh(k),
        970..=972 => return charge::mesh(k),
        _ => return crucible::mesh(k),
    }
    Some(b.nat)
}

/// A hollow sounding bowl with casting seams, verdigris and a clapper. The profile gives
/// both the outer edge and the mouth, so the hole shows from the floor too.
fn klocka(b: &mut B, p: Vec3, r: f32) {
    b.vid(p, |b| {
        let q = |i: usize, y: f32, d: f32| {
            let a = i as f32 * TAU / 24.;
            vec3(d * a.sin(), y, d * a.cos()) * r
        };
        let profil = [
            (0., 0.087),
            (0., 0.36),
            (0.08, 0.505),
            (0.21, 0.556),
            (0.27, 0.585),
            (0.325, 0.573),
            (0.875, 0.647),
            (0.94, 0.708),
            (1.1, 0.768),
            (1.32, 0.892),
            (1.405, 1.),
            (1.47, 1.),
            (1.47, 0.90),
            (1.34, 0.822),
            (0.75, 0.526),
            (0.14, 0.437),
            (0.14, 0.),
        ];
        for (j, pair) in profil.windows(2).enumerate() {
            let (y0, r0) = pair[0];
            let (y1, r1) = pair[1];
            let f = match j {
                3 | 4 | 9 | 10 | 11 => GULD,
                12.. => 0x67412d,
                6 | 8 => 0xcc8d48,
                _ => 0x93603d,
            };
            b.f(f).mask(BRONS);
            for k in 0..24 {
                b.fyr(
                    q(k, -y0, r0),
                    q(k, -y1, r1),
                    q(k + 1, -y1, r1),
                    q(k + 1, -y0, r0),
                );
            }
        }
        for i in (0..24).step_by(2) {
            b.f(if i % 6 == 0 { 0x4d8177 } else { 0xe5b86b })
                .mask(BRONS);
            b.fyr(
                q(i, -0.5, 0.623),
                q(i, -0.84, 0.665),
                q(i + 1, -0.972, 0.751),
                q(i + 1, -0.726, 0.645),
            );
        }
        b.f(0x5a392b).ror(
            Vec3::Y * 0.52,
            Vec3::NEG_Y * r * 1.35,
            0.079 * r,
            0.053 * r,
            9,
        );
        b.f(0xe59a42)
            .mask(BRONS)
            .klot(Vec3::NEG_Y * r * 1.38, vec3(0.13, 0.194, 0.13) * r, 1, 0.);
        b.f(BAND).hjul(Vec3::Y * 0.224, 0.272, 0.095, 0.107, 10);
    });
}

/// The top beam lies above playable height. Leave both the gates and
/// the low wall free, also when the cart stands across the walkway.
pub fn inred(b: &mut B, i: &Instans) {
    let Some(m) = Mote::ny(i) else { return };
    b.kropp();
    if let Vad::Vagn(v) = m.vad {
        let mitt = (v.fran + v.till) * 0.5;
        let halva = v.fran.distance(v.till) * 0.5;
        b.vid(mitt, |b| {
            for j in -8..=8 {
                b.f(if j % 2 == 0 { 0x764131 } else { 0x5c392e }).lada(
                    vec3(0., 0.009, j as f32 * 0.68),
                    0.988,
                    0.015,
                    0.121,
                );
            }
            for s in [-1., 1.] {
                b.f(MALM)
                    .lada(vec3(s * 0.775, 0.024, 0.), 0.083, 0.024, halva + 1.18);
                b.f(0xc89155).mask(BRONS).lada(
                    vec3(s * 0.775, 0.054, 0.),
                    0.066,
                    0.006,
                    halva + 1.17,
                );
            }
        });
        b.f(VED)
            .ror(v.post, v.post + Vec3::Y * 1.827, 0.143, 0.123, 9);
        for y in [0., 0.18, 1.41, 1.76] {
            b.f(if y < 0.5 { MALM } else { KOPPAR }).mask(BRONS).kon(
                v.post + Vec3::Y * y,
                0.183,
                0.163,
                0.103,
                9,
            );
        }
    }
    let raid = i.mall == 4;
    for &rad in if raid {
        &[3, 8, 16][..]
    } else {
        &[4, 10, 17, 25][..]
    } {
        let fri = |k| i.ruta(k, rad) != b'#';
        let Some(v) = (0..i.w).find(|&k| fri(k)) else {
            continue;
        };
        let h = (v..i.w).rev().find(|&k| fri(k)).unwrap();
        let mitt = (i.mitt(v, rad) + i.mitt(h, rad)) * 0.5;
        let halv = (h - v + 1) as f32 * karna::instans::T * 0.5;
        let stag = if raid { 0x553435 } else { 0x744132 };
        let takhojd = if raid { 8.73 } else { 7.87 };
        let c = vec3(mitt.x, takhojd, mitt.z);
        for s in [-1., 1.] {
            let start = c + Vec3::X * (s * (halv + 0.12));
            let slut = c + Vec3::X * (s * (halv - 4.1));
            b.f(stag).ror(start - Vec3::Y * 3.25, slut, 0.324, 0.261, 7);
            b.f(MALM).lada(start - Vec3::Y * 2.88, 0.27, 0.48, 0.478);
            b.f(KOPPAR)
                .mask(BRONS)
                .lada(start - Vec3::Y * 2.77, 0.287, 0.107, 0.495);
            // Keep the open sky above Orrek.
            if raid {
                b.f(0x5b4741)
                    .lada(start - Vec3::X * s * 2.15, 2.55, 0.32, 0.327);
                for k in 0..3 {
                    let kant = start - Vec3::X * s * (1. + k as f32 * 1.382);
                    b.f(0x4f3e43).kon(kant, 0.65, 0.432, 1.15, 9);
                    b.f(0xb97342)
                        .mask(BRONS)
                        .kon(kant + Vec3::Y * 1.11, 0.562, 0.562, 0.16, 9);
                    b.f(0xff8238)
                        .mask(GLOD)
                        .kon(kant + Vec3::Y * 1.27, 0.39, 0.372, 0.24, 9);
                }
                klocka(b, slut - Vec3::Y * 0.49, 1.28);
            }
        }
        if !raid {
            b.f(stag).lada(c, halv + 0.72, 0.252, 0.252);
            for k in [-1., 0., 1.] {
                let t = c + Vec3::X * (k * halv * 0.493);
                for s in [-1., 1.] {
                    b.f(MALM)
                        .lada(t + Vec3::X * (s * 0.56), 0.091, 0.294, 0.286);
                }
                klocka(b, t - Vec3::Y * 0.52, if k == 0. { 1.286 } else { 0.815 });
            }
        }
    }
    b.kropp();
}

fn vagn(b: &mut B) {
    // All four wheels fit over the two running surfaces of the rails. 17 is rolling
    // about X. The turn comes from the real distance driven in metres.
    for z in [-0.541, 0.541] {
        let p = vec3(0., R + 0.06, z);
        b.f(MALM)
            .ror(p - Vec3::X * 0.841, p + Vec3::X * 0.841, 0.067, 0.067, 7);
        for s in [-1., 1.] {
            let centrum = p + Vec3::X * (s * 0.775);
            b.ben(17, centrum, -99.);
            b.med(M4::flytt(centrum).mul(&M4::ry(FRAC_PI_2)), |b| {
                b.f(MALM).hjul(Vec3::ZERO, R, 0.064, 0.078, 16);
                b.f(KOPPAR)
                    .mask(BRONS)
                    .hjul(Vec3::ZERO, R - 0.034, 0.026, 0.086, 16);
                for j in 0..6 {
                    let a = j as f32 * TAU / 6.;
                    b.f(VED).ror(
                        Vec3::ZERO,
                        vec3(a.cos(), a.sin(), 0.) * 0.233,
                        0.038,
                        0.027,
                        6,
                    );
                }
                b.f(0xc09061)
                    .mask(BRONS)
                    .ror(Vec3::Z * (-0.101), Vec3::Z * 0.101, 0.087, 0.087, 8);
            });
            b.kropp();
        }
    }
    b.f(VED).lada(vec3(0., 0.488, 0.), 0.664, 0.129, 0.88);
    for s in [-1., 1.] {
        b.f(BAND)
            .lada(vec3(0., 0.578, s * 0.794), 0.83, 0.084, 0.076);
        b.f(0xbd8353)
            .mask(BRONS)
            .lada(vec3(s * 0.744, 0.661, 0.), 0.042, 0.062, 0.85);
        for t in [-1., 1.] {
            let p = vec3(s * 0.348, 0.597, t * 0.387);
            b.f(if s == t { 0xc6a783 } else { 0xd4ba96 }).tapp(
                p,
                (0.34, 0.378),
                (0.332, 0.372),
                0.485,
            );
            b.tapp(p + Vec3::Y * 0.484, (0.332, 0.372), (0.289, 0.326), 0.063);
        }
        // Dense courses up to the beam's heat shield. The leather strap runs
        // over both stones, also when the cart starts to roll.
        let o = vec3(0., 1.129, s * 0.387);
        b.f(if s < 0. { 0xbf9573 } else { 0xd4b48a });
        b.tapp(o, (0.685, 0.378), (0.678, 0.371), 0.368);
        b.tapp(o + Vec3::Y * 0.367, (0.678, 0.371), (0.615, 0.315), 0.08);
        b.f(BAND)
            .lada(vec3(s * 0.442, 1.583, 0.), 0.043, 0.012, 0.778);
        for t in [-1., 1.] {
            b.f(BAND)
                .lada(vec3(s * 0.442, 1.09, t * 0.771), 0.043, 0.495, 0.018);
            b.f(GULD)
                .mask(BRONS)
                .lada(vec3(s * 0.442, 1.284, t * 0.793), 0.07, 0.057, 0.014);
        }
    }
    let a = vec3(0., 0.8, 0.);
    b.f(KOPPAR)
        .mask(HETTA)
        .ror(a - Vec3::X * 0.878, a + Vec3::X * 0.878, 0.112, 0.112, 10);
    for s in [-1., 1.] {
        b.f(MALM).mask(BRONS).ror(
            a + Vec3::X * (s * 0.702),
            a + Vec3::X * (s * 0.766),
            0.151,
            0.151,
            10,
        );
    }
    // The front and back show the same temperature as the ends of the axle.
    for s in [-1., 1.] {
        b.f(KOPPAR)
            .mask(HETTA)
            .lada(a + Vec3::Z * (s * 0.78), 0.28, 0.042, 0.032);
    }
}

fn rep(b: &mut B, r: f32) {
    // One continuous rope. The shader lays it between the fixing points.
    b.ben(19, Vec3::ZERO, -99.);
    for i in 0..16 {
        let p = Vec3::Z * (i as f32 / 16.);
        b.f(if i % 2 == 0 { 0xebc787 } else { 0xd19751 })
            .ror(p, p + Vec3::Z / 16., r, r, 6);
    }
}

fn knut(b: &mut B) {
    for k in -2..=2 {
        b.f(LINA_FARG)
            .kon(Vec3::Y * (0.047 * k as f32), 0.153, 0.154, 0.042, 9);
    }
    b.f(0xf8ce88)
        .hjul(vec3(0., -0.083, -0.193), 0.103, 0.033, 0.026, 8);
    b.f(0xbd6732).ror(
        vec3(0., 0., -0.17),
        vec3(-0.104, -0.376, -0.21),
        0.043,
        0.035,
        6,
    );
}

fn broms(b: &mut B) {
    b.f(MALM)
        .tapp(Vec3::ZERO, (0.424, 0.506), (0.332, 0.386), 0.242);
    let nav = vec3(0., 0.377, 0.);
    for s in [-1., 1.] {
        b.f(VED)
            .lada(nav + Vec3::X * (s * 0.195), 0.069, 0.18, 0.206);
        b.f(GULD).mask(BRONS).ror(
            nav + Vec3::X * (s * 0.128),
            nav + Vec3::X * (s * 0.314),
            0.099,
            0.099,
            8,
        );
    }
    b.ben(18, nav, 2.);
    b.f(LINA_FARG).mask(BRONS).ror(nav, TAG, 0.072, 0.053, 9);
    b.f(0xf7b74b).mask(DRAG).ror(
        TAG - Vec3::X * 0.247,
        TAG + Vec3::X * 0.247,
        0.059,
        0.059,
        9,
    );
    for s in [-1., 1.] {
        b.f(BAND)
            .klot(TAG + Vec3::X * (s * 0.247), Vec3::splat(0.078), 1, 0.);
    }
    b.kropp();
}

/// Two hinges give an open and a closed hatch different outlines.
/// The glowing strip on the dampers follows the real draught, on low graphics too.
fn lucka(b: &mut B) {
    b.f(MALM).kon(Vec3::ZERO, 1.147, 1.065, 0.086, 16);
    b.f(0x33505c)
        .mask(DRAG)
        .kon(Vec3::Y * 0.087, 0.91, 0.91, 0.024, 16);
    for s in [-1., 1.] {
        let led = vec3(0., 0.132, s * 0.693);
        b.ben(18, led, -s);
        b.f(0x704132)
            .lada(led - Vec3::Z * (s * 0.337), 0.649, 0.048, 0.322);
        for x in [-0.5, 0., 0.5] {
            b.f(KOPPAR)
                .mask(BRONS)
                .lada(led + vec3(x, 0.06, -s * 0.337), 0.037, 0.018, 0.32);
        }
        b.f(0xffbe5b)
            .mask(DRAG)
            .lada(led + vec3(0., 0.063, -s * 0.605), 0.62, 0.021, 0.021);
        b.kropp();
        b.f(GULD)
            .mask(BRONS)
            .ror(led - Vec3::X * 0.72, led + Vec3::X * 0.72, 0.056, 0.056, 9);
    }
    b.f(VED).ror(
        vec3(0.91, 0., 0.42),
        vec3(0.91, 0.96, 0.42),
        0.128,
        0.092,
        8,
    );
    b.f(MALM).ror(TAG, TAG + Vec3::X * 0.965, 0.055, 0.054, 8);
    b.f(KOPPAR)
        .mask(BRONS)
        .hjul(TAG + Vec3::X * 0.51, 0.296, 0.059, 0.04, 12);
    for k in 0..6 {
        let a = k as f32 * TAU / 6.;
        let centrum = TAG + Vec3::X * 0.51;
        b.f(GULD).mask(BRONS).ror(
            centrum,
            centrum + vec3(a.cos(), a.sin(), 0.) * 0.267,
            0.034,
            0.029,
            6,
        );
    }
    b.f(0xf7b74b)
        .mask(DRAG)
        .klot(TAG, Vec3::splat(0.106), 1, 0.);
    crucible::stem(b);
}

impl crate::Varldsvy {
    fn lina(&mut self, nyckel: u32, fran: Vec3, till: Vec3, brand: bool) {
        let v = till - fran;
        let dist = v.x.hypot(v.z);
        self.grupp(nyckel).lagg(
            fran,
            v.x.atan2(v.z),
            1.,
            VIT,
            [dist, v.y, 200., if brand { 1. } else { 0. }],
        );
    }
    /// The rope goes to the same interpolated body that is drawn, over the network too.
    pub(super) fn dra(&mut self, m: Option<&Mote>, id: u64, p: Vec3, yaw: f32) -> bool {
        let Some(m) = m else { return false };
        let Some(k) = m.haller(id) else { return false };
        let (s, c) = yaw.sin_cos();
        self.lina(
            LINA,
            m.plats[k as usize] + TAG,
            p + vec3(s * 0.42, 1.04, c * 0.42),
            false,
        );
        true
    }
    /// A picture test of the same room, grips and mechanics as in a session.
    pub(super) fn visa_grepp(&mut self, i: &Instans) {
        let Some(mut m) = Mote::ny(i) else { return };
        let raid = i.mall == 4;
        if raid {
            m.knaboj(8);
            self.grupp(300 + karna::data::Sort::Slaggfadern as u32)
                .lagg(i.mitt(11, 12), -1.82, 1., VIT, [0., 0., 10., 0.]);
        }
        for k in 0..if raid { 2 } else { 1 } {
            let p = m.plats[k] - Vec3::Z * 1.35;
            let id = k as u64 + 1;
            if m.anvand(id, p, karna::mote::Grepp::Ta(k as u8)) {
                self.dra(Some(&m), id, p, 0.);
                self.grupp(3 + 3 * k as u32).lagg(
                    p,
                    0.,
                    1.,
                    [0.87, 0.38, 0.17, 0.23],
                    [0., 0., 0., 640.],
                );
            }
        }
        if raid {
            for _ in 0..90 {
                m.steg();
            }
        }
        self.motet(&m, 0.);
    }
    pub(super) fn motet(&mut self, m: &Mote, dt: f32) {
        self.vent_floats(m);
        for k in 0..m.antal() {
            let hand = m.hand[k] != 0;
            let q = m.plats[k];
            let (nyckel, signal) = match m.vad {
                Vad::Vagn(v) => (BROMS, v.hetta),
                Vad::Degel(d) => (LUCKA, d.luft),
            };
            let aktiv = if hand || m.klar { 1. } else { 0. };
            self.grupp(nyckel)
                .lagg(q, 0., 1., VIT, [signal, aktiv, 200., 0.]);
            if hand && m.oppen() && self.moln.s.f() < dt * 22. {
                self.moln.uppvind(q, 0.73, 5.6);
            }
        }
        let Vad::Vagn(v) = m.vad else { return };
        let q = v.pos();
        let brand = v.axel_st.brand > 0.;
        let temp = if brand { 1. } else { v.hetta };
        let axel = q + Vec3::Y * 0.8;
        self.grupp(VAGN)
            .lagg(q, 0., 1., VIT, [q.distance(v.fran) / R, temp, 200., 0.]);
        if v.rep {
            let p = v.post + Vec3::Y * 1.6;
            self.grupp(KNUT).lagg(p, 0., 1., VIT, STILL);
            self.lina(REP, p, axel, v.rep_st.brand > 0.);
            if v.rep_st.brand > 0. && self.moln.s.f() < dt * 18. {
                self.moln.eld(p, 0.17);
            }
        }
        if brand {
            if self.moln.s.f() < dt * 40. {
                self.moln.eld(axel, 0.63);
            }
        } else if temp > 0.6 && self.moln.s.f() < dt * 11. {
            self.moln.anga(axel, 0.44);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn vagn_och_golv() {
        for k in VAGN..=LINA {
            let n = nat(k).unwrap();
            assert!(n.p.len() >= 3 && n.p.len() % 3 == 0);
            assert!(n.p.iter().all(|p| p.is_finite()));
            assert!(n.n.iter().all(|p| p.is_normalized()));
            if k == VAGN {
                let m = Mote::ny(&Instans::ny(0)).unwrap();
                let h = m.hinder().unwrap();
                let y = m.axel().unwrap().0.y - 0.8;
                let topp = n.p.iter().map(|p| p.y).fold(0., f32::max);
                assert!(n.p.iter().all(|p| p.x.abs() <= h.hx
                    && p.z.abs() <= h.hz
                    && p.y + y <= h.y1
                    && p.y >= 0.));
                assert!((h.y1 - y - topp).abs() < 0.015);
                assert!(n.uv.iter().any(|u| u[1] == HETTA));
            }
            eprintln!("{k}: {} trianglar", n.p.len() / 3);
        }
        for mall in [0, 4] {
            let i = Instans::ny(mall);
            let mut b = B::ny();
            inred(&mut b, &i);
            eprintln!("rum {mall}: {} extra trianglar", b.nat.p.len() / 3);
            assert!(!b.nat.tom());
            assert!(b.nat.p.iter().all(|p| p.is_finite()));
            assert!(b.nat.n.iter().all(|p| p.is_normalized()));
        }
    }
}
