//! The species of docs/BESTIARY.md that had no sculpted model. Each one is
//! recognised by its outline first; the comment names the sign it carries.
use super::form::*;
use crate::bygg::{B, BLAD, GLOD};
use crate::kit::{BRONS, PALS, VAV};
use karna::{Vec3, vec3};

fn hooved() -> Beast {
    Beast {
        body: vec3(0.34, 0.38, 0.72),
        height: 1.12,
        legs: (0.20, 0.46, -0.46),
        thick: 0.085,
        paw: 0.,
        head: vec3(0., 1.72, 1.02),
        skull: vec3(0.15, 0.17, 0.22),
        muzzle: (0.24, 0.10),
        neck: 0.17,
        ears: (0.20, 0.06),
        tail: (0.26, 0.05),
        eyes: 0.045,
        top: 0x9a5a34,
        low: 0xf0d9b0,
        mask: 0xf7e8cc,
        hoof: 0x33262b,
        iris: 0xe09a35,
        fur: 0.20,
    }
}
fn small() -> Beast {
    Beast {
        body: vec3(0.17, 0.17, 0.27),
        height: 0.27,
        legs: (0.10, 0.15, -0.16),
        thick: 0.035,
        paw: 0.045,
        head: vec3(0., 0.42, 0.34),
        skull: vec3(0.11, 0.105, 0.12),
        muzzle: (0.09, 0.055),
        neck: 0.085,
        ears: (0.14, 0.045),
        tail: (0.22, 0.05),
        eyes: 0.032,
        top: 0xa9673b,
        low: 0xf2e2c4,
        mask: 0xfaf0dc,
        hoof: 0x3a2b30,
        iris: 0xe7a43c,
        fur: 0.11,
    }
}

/// A sail on the back and a net of loose fibre in the claws.
pub fn kitewife(b: &mut B, fine: bool) {
    bird(b, &Bird {
        body: vec3(0.17, 0.17, 0.31),
        height: 0.42,
        head: vec3(0., 0.66, 0.36),
        skull: 0.105,
        beak: (0.15, 0.036),
        tail: (0.42, 5),
        top: 0x2f7f86,
        low: 0xf4e6c6,
        bill: 0xe0913b,
        iris: 0xf1b440,
    }, fine);
    joint(b, BODY, Y * 0.42);
    let mast = vec3(0., 0.55, 0.10);
    for i in 0..4 {
        let t = i as f32 / 3.;
        let p = |t: f32| vec3(0., 0.56 + 0.62 * (t * 2.6).sin().max(0.), 0.16 - 0.62 * t);
        b.f(if i % 2 == 0 { 0xe8663c } else { 0xf6d9a2 }).mask(VAV);
        fan(b, mast - Z * 0.18 * t, &[p(t * 0.75), p(t * 0.75 + 0.25)]);
        b.f(0x6a4630).ror(mast - Z * 0.12 * t, p(t), 0.011, 0.005, 3);
    }
    for i in 0..if fine { 11 } else { 4 } {
        let a = i as f32 * 2.4;
        let q = vec3(a.sin() * 0.16, 0.10 + 0.05 * (i % 3) as f32, a.cos() * 0.16);
        let r = vec3((a + 2.1).sin() * 0.18, 0.05 + 0.06 * (i % 2) as f32, (a + 2.1).cos() * 0.15);
        b.f([0xc9a56a, 0x8d6e45, 0xe6cf98][i % 3]).ror(q, r, 0.008, 0.005, 3);
    }
    wings(b, &Wing {
        root: vec3(0.13, 0.49, 0.08),
        span: 0.78,
        chord: 0.27,
        feathers: if fine { 8 } else { 4 },
        sweep: 0.05,
        fold: 1.32,
        top: 0x2f7f86,
        tip: 0xf0c46a,
    });
}

/// Copper throat under a dark thimble of a crest.
pub fn thimblejay(b: &mut B, fine: bool) {
    bird(b, &Bird {
        body: vec3(0.075, 0.08, 0.125),
        height: 0.175,
        head: vec3(0., 0.29, 0.115),
        skull: 0.062,
        beak: (0.075, 0.017),
        tail: (0.17, 3),
        top: 0x3a4f9e,
        low: 0xf5e4c8,
        bill: 0x2d2430,
        iris: 0xffc65a,
    }, fine);
    joint(b, HEAD, vec3(0., 0.215, 0.075));
    b.f(0xe07b3c).mask(BRONS).klot(vec3(0., 0.232, 0.128), vec3(0.047, 0.056, 0.040), 0, 0.);
    b.f(0x25305f).mask(PALS).ror(vec3(0., 0.32, 0.105), vec3(0., 0.392, 0.075), 0.052, 0.030, 6);
    b.f(0xe9b266).mask(BRONS).ror(vec3(0., 0.327, 0.102), vec3(0., 0.338, 0.098), 0.054, 0.053, 6);
    wings(b, &Wing {
        root: vec3(0.055, 0.20, 0.03),
        span: 0.27,
        chord: 0.10,
        feathers: if fine { 7 } else { 3 },
        sweep: 0.02,
        fold: 1.35,
        top: 0x3a4f9e,
        tip: 0x8fd0ea,
    });
}

/// Six legs like icicles around a small frosted body.
pub fn hailspinner(b: &mut B, fine: bool) {
    joint(b, BODY, Y * 0.62);
    b.f(0xdcebf7).mask(PALS).klot(vec3(0., 0.64, -0.16), vec3(0.21, 0.19, 0.27), u32::from(fine), 0.03);
    b.f(0x8fb3dd).mask(PALS).klot(vec3(0., 0.62, 0.16), vec3(0.13, 0.11, 0.14), u32::from(fine), 0.02);
    coat(b, vec3(0., 0.64, -0.16), vec3(0.21, 0.19, 0.27), Coat { rows: 4, around: 8, len: 0.15, top: 0xf8fdff, low: 0x86a7dc });
    for s in [-1., 1.] {
        eye(b, vec3(s * 0.065, 0.66, 0.27), vec3(s * 0.4, 0.3, 1.), 0.034, 0x7fe9f2, fine);
        eye(b, vec3(s * 0.112, 0.67, 0.21), vec3(s, 0.3, 0.5), 0.018, 0x7fe9f2, false);
        for i in 0..3 {
            let z = 0.18 - 0.17 * i as f32;
            let d = vec3(s, 0., 0.75 - 0.75 * i as f32).normalize();
            let hip = vec3(s * 0.10, 0.62, z);
            crawl(b, s > 0., i, hip, hip + d * 0.55 + Y * 0.55, (hip + d * 1.18).with_y(0.), 0.026, (0xc4e6f6, GLASS));
        }
    }
    // Hail caught in the last thread it spun.
    joint(b, BODY, Y * 0.62);
    for i in 0..if fine { 7 } else { 3 } {
        let a = i as f32 * 1.9;
        b.f(0xeefaff).mask(GLASS).klot(vec3(a.sin() * 0.13, 0.80 + 0.03 * (i % 2) as f32, -0.18 + a.cos() * 0.16), Vec3::splat(0.028), 0, 0.);
    }
}

/// A round belly under two spouts, like a kettle that learned to walk.
pub fn potherpot(b: &mut B, fine: bool) {
    let k = Beast {
        body: vec3(0.40, 0.36, 0.42),
        height: 0.52,
        legs: (0.22, 0.19, -0.21),
        thick: 0.072,
        paw: 0.085,
        head: vec3(0., 0.60, 0.50),
        skull: vec3(0.17, 0.15, 0.15),
        muzzle: (0.09, 0.10),
        neck: 0.16,
        ears: (0.12, 0.06),
        tail: (0.16, 0.055),
        eyes: 0.05,
        top: 0xb4532f,
        low: 0xf1b878,
        mask: 0xffe3b8,
        fur: 0.19,
        ..small()
    };
    beast(b, &k, fine);
    joint(b, 51, Y * 0.5);
    for s in [-1., 1.] {
        let a = vec3(s * 0.16, 0.80, -0.05);
        let m = a + vec3(s * 0.12, 0.17, -0.03);
        let e = m + vec3(s * 0.03, 0.15, 0.09);
        b.f(0x7a3a2a).mask(PALS).ror(a, m, 0.085, 0.062, 7).ror(m, e, 0.062, 0.078, 7);
        b.f(0x2a1c22).ror(e, e + Y * 0.004, 0.058, 0.058, 7);
        b.f(0xf4b567).mask(PALS).ror(e - Y * 0.030, e, 0.080, 0.083, 7);
    }
}

/// Snout to the ground and a brush of bristles that never lies down.
pub fn snuffleback(b: &mut B, fine: bool) {
    let k = Beast {
        body: vec3(0.42, 0.42, 0.72),
        height: 0.70,
        legs: (0.25, 0.38, -0.42),
        thick: 0.095,
        paw: 0.10,
        head: vec3(0., 0.50, 0.98),
        skull: vec3(0.22, 0.21, 0.27),
        muzzle: (0.36, 0.13),
        neck: 0.29,
        ears: (0.19, 0.10),
        tail: (0.28, 0.045),
        eyes: 0.045,
        top: 0x5e3b3f,
        low: 0xc98a5e,
        mask: 0xf0c79c,
        fur: 0.26,
        ..small()
    };
    beast(b, &k, fine);
    joint(b, BODY, Y * 0.7);
    for i in 0..if fine { 26 } else { 9 } {
        let t = i as f32 / if fine { 25. } else { 8. };
        let side = ((i % 3) as f32 - 1.) * 0.13;
        let at = vec3(side, 1.05 - 0.10 * t - side.abs() * 0.3, 0.52 - 0.95 * t);
        b.f([0x2c2029, 0xe08a48, 0xf5cf94][i % 3]).mask(PALS);
        tuft(b, at, vec3(side * 0.9, 1., -0.30), vec3(if side < 0. { -1. } else { 1. }, 0., 0.3), 0.42 - 0.18 * t, 0.055);
        tuft(b, at, vec3(side * 0.9, 1., -0.30), vec3(if side < 0. { 1. } else { -1. }, 0., -0.3), 0.42 - 0.18 * t, 0.055);
    }
    joint(b, HEAD, vec3(0., 0.8, 0.5));
    for s in [-1., 1.] {
        b.f(0xfff0d2).ror(vec3(s * 0.13, 0.42, 1.36), vec3(s * 0.20, 0.56, 1.46), 0.026, 0.004, 5);
    }
}

/// Two black ears over a coat the colour of warm ash.
pub fn kiln_hare(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.135, 0.15, 0.23),
        height: 0.24,
        legs: (0.075, 0.14, -0.15),
        paw: 0.042,
        head: vec3(0., 0.42, 0.25),
        skull: vec3(0.095, 0.09, 0.115),
        muzzle: (0.05, 0.055),
        ears: (0., 0.),
        tail: (0.08, 0.05),
        eyes: 0.034,
        top: 0xb99a8d,
        low: 0xf7e7d6,
        iris: 0xd8602c,
        ..small()
    }, fine);
    joint(b, HEAD, vec3(0., 0.33, 0.13));
    for s in [-1., 1.] {
        ear(b, vec3(s * 0.042, 0.49, 0.21), vec3(s * 0.16, 1., -0.30), (0.34, 0.050), 0x1f1a22, 0xb06a5c);
    }
}

/// The brow is a bowl of light held low over the riverbed.
pub fn cresset_eel(b: &mut B, fine: bool) {
    fish(b, &Fish {
        len: 2.5,
        height: 0.,
        hull: &[(0.05, 0.06), (0.17, 0.15), (0.18, 0.17), (0.16, 0.17), (0.14, 0.15), (0.11, 0.13), (0.08, 0.10), (0.03, 0.05)],
        top: 0x3b2634,
        low: 0xc65f36,
        fin: 0xe8893f,
        tail: (0.40, 0.20),
        iris: 0xffc050,
        eye: 0.036,
    }, fine);
    b.ben(BODY, Vec3::ZERO, 2.5);
    let c = vec3(0., 0.17, 0.98);
    b.f(0x53303a).mask(PALS).ror(c - Y * 0.06, c + Y * 0.09, 0.07, 0.17, 8);
    b.f(0xffa63e).mask(GLOD).ror(c + Y * 0.055, c + Y * 0.075, 0.145, 0.145, 8);
    for i in 0..if fine { 12 } else { 5 } {
        let t = i as f32 / if fine { 12. } else { 5. };
        let z = 0.70 - 1.75 * t;
        b.f(mix(0xe8893f, 0x7e2f3c, t)).mask(PALS);
        fan(b, vec3(0., 0.12, z), &[vec3(0., 0.33 - 0.12 * t, z - 0.02), vec3(0., 0.30 - 0.12 * t, z - 0.15), vec3(0., 0.11, z - 0.16)]);
    }
}

/// Wings torn along the leading edge, a bare red throat, a hunch.
pub fn tatterwing(b: &mut B, fine: bool) {
    bird(b, &Bird {
        body: vec3(0.19, 0.22, 0.33),
        height: 0.58,
        head: vec3(0., 0.83, 0.44),
        skull: 0.10,
        beak: (0.20, 0.048),
        tail: (0.40, 4),
        top: 0x3a2f45,
        low: 0x9a6a5b,
        bill: 0xe9c58e,
        iris: 0xff7a36,
    }, fine);
    joint(b, HEAD, vec3(0., 0.69, 0.20));
    b.f(0xc3423a).mask(PALS).ror(vec3(0., 0.66, 0.31), vec3(0., 0.79, 0.41), 0.082, 0.07, 6);
    for i in 0..7 {
        let a = i as f32 * 0.9 - 2.7;
        let out = vec3(a.sin(), a.cos() * 0.5, 0.4).normalize();
        b.f(if i % 2 == 0 { 0xd9c3b4 } else { 0x6b5566 }).mask(PALS);
        tuft(b, vec3(0., 0.68, 0.26) + out * 0.09, out - Z * 0.4, out, 0.18, 0.05);
    }
    wings(b, &Wing {
        root: vec3(0.15, 0.67, 0.10),
        span: 1.35,
        chord: 0.40,
        feathers: if fine { 10 } else { 5 },
        sweep: 0.10,
        fold: 1.30,
        top: 0x3a2f45,
        tip: 0x8a5a58,
    });
    for (bone, s) in [(47, 1.), (48, -1.)] {
        b.ben(bone, vec3(0.15 * s, 0.67, 0.10), 1.30);
        for i in 0..if fine { 7 } else { 3 } {
            let t = 0.2 + i as f32 * 0.12;
            let at = vec3(s * (0.15 + 1.2 * t), 0.67, 0.15 - 0.03 * t);
            let d = vec3(s * 0.5, 0.06, 0.5 + 0.4 * (i % 2) as f32).normalize();
            b.f(0x241d2c).mask(PALS);
            fan(b, at, &[at + d * 0.17, at + vec3(s * 0.10, 0., -0.03)]);
        }
    }
}

/// Hangs head down on its own thread. Origin is where the thread is tied.
pub fn gallows_beetle(b: &mut B, fine: bool) {
    joint(b, TAIL, Vec3::ZERO);
    b.f(0xe9dcc4).ror(Vec3::ZERO, -Y * 1.65, 0.008, 0.008, 3);
    let c = -Y * 1.92;
    let sub = u32::from(fine);
    b.f(0x7a2f2c).mask(BRONS).klot(c, vec3(0.17, 0.26, 0.14), sub, 0.01);
    for s in [-1., 1.] {
        b.f(0xc8542f).mask(BRONS);
        b.klot(c + vec3(s * 0.075, 0.02, 0.05), vec3(0.105, 0.245, 0.12), sub, 0.01);
        for i in 0..3 {
            let hip = c + vec3(s * 0.12, 0.10 - 0.11 * i as f32, 0.02);
            let knee = hip + vec3(s * 0.17, 0.10, 0.10);
            b.f(0x2f1d28).ror(hip, knee, 0.018, 0.014, 4).ror(knee, vec3(s * 0.03, knee.y + 0.17, 0.05), 0.014, 0.006, 4);
        }
        eye(b, c + vec3(s * 0.075, -0.27, 0.075), vec3(s * 0.6, -0.6, 0.7), 0.030, 0xffc457, fine);
        b.f(0x2f1d28).ror(c + vec3(s * 0.04, -0.30, 0.05), c + vec3(s * 0.17, -0.47, 0.10), 0.011, 0.004, 3);
    }
    b.f(0x47222a).klot(c + vec3(0., -0.25, 0.03), vec3(0.10, 0.08, 0.09), sub, 0.);
    // An empty cocoon swings on a shorter thread beside it.
    b.f(0xe9dcc4).ror(vec3(0.34, 0., 0.05), vec3(0.34, -0.72, 0.05), 0.006, 0.006, 3);
    b.f(0xf1e2bd).mask(VAV).ror(vec3(0.34, -0.72, 0.05), vec3(0.34, -0.88, 0.05), 0.02, 0.085, 7).ror(vec3(0.34, -0.88, 0.05), vec3(0.34, -1.10, 0.05), 0.085, 0.05, 7);
}

/// Ribs show through the skin and each carries a point of light.
pub fn glimmergill(b: &mut B, fine: bool) {
    fish(b, &Fish {
        len: 0.34,
        height: 0.,
        hull: &[(0.008, 0.012), (0.030, 0.048), (0.032, 0.056), (0.022, 0.040), (0.007, 0.014)],
        top: 0x58c8d6,
        low: 0xd8fbf0,
        fin: 0xaef3ea,
        tail: (0.095, 0.065),
        iris: 0xffe28a,
        eye: 0.012,
    }, fine);
    b.ben(BODY, Vec3::ZERO, 0.34);
    for i in 0..4 {
        let z = 0.075 - 0.045 * i as f32;
        for s in [-1., 1.] {
            b.f(0x3a93b5).ror(vec3(s * 0.029, 0.030, z), vec3(s * 0.027, -0.034, z - 0.012), 0.0028, 0.0018, 3);
            b.f(0xd4fff2).mask(GLOD).klot(vec3(s * 0.034, 0.002, z - 0.005), Vec3::splat(0.0065), 0, 0.);
        }
    }
}

/// A ridge longer than a boat, rising before the head does.
pub fn mournscale(b: &mut B, fine: bool) {
    fish(b, &Fish {
        len: 15.,
        height: 0.,
        hull: &[(0.12, 0.14), (0.62, 0.52), (0.82, 0.82), (1.05, 1.05), (1.0, 1.0), (0.78, 0.82), (0.50, 0.56), (0.26, 0.32), (0.10, 0.14)],
        top: 0x1d3f55,
        low: 0x8fb7b2,
        fin: 0x2a6673,
        tail: (2.3, 1.35),
        iris: 0xbff0d0,
        eye: 0.13,
    }, fine);
    b.ben(BODY, Vec3::ZERO, 15.);
    let n = if fine { 17 } else { 8 };
    for i in 0..n {
        let t = i as f32 / (n - 1) as f32;
        let z = 4.6 - 10.4 * t;
        let h = 0.55 + 1.05 * (t * std::f32::consts::PI).sin().powf(0.7);
        let y = 0.55 + 0.35 * (t * std::f32::consts::PI).sin();
        b.f(mix(0x2b5a70, 0x79c0b4, (i % 3) as f32 * 0.4)).mask(PALS);
        let w = 11. / n as f32;
        fan(b, vec3(0., y - 0.2, z), &[vec3(0., y, z + w * 0.3), vec3(0., y + h, z - w * 0.8), vec3(0., y + 0.1, z - w)]);
    }
}

/// A crooked fringe that covers one eye, claws made for tidy digging.
pub fn grumple(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.31, 0.28, 0.42),
        height: 0.40,
        legs: (0.18, 0.22, -0.25),
        thick: 0.062,
        paw: 0.088,
        head: vec3(0., 0.52, 0.50),
        skull: vec3(0.19, 0.165, 0.18),
        muzzle: (0.13, 0.095),
        neck: 0.18,
        ears: (0.10, 0.075),
        tail: (0.18, 0.08),
        eyes: 0.047,
        top: 0x6f5a86,
        low: 0xe5cfae,
        iris: 0x57c9b0,
        fur: 0.22,
        ..small()
    }, fine);
    joint(b, HEAD, vec3(0., 0.48, 0.28));
    for i in 0..if fine { 9 } else { 5 } {
        let t = i as f32 / if fine { 8. } else { 4. } - 0.5;
        let at = vec3(t * 0.27, 0.665 - t * t * 0.16, 0.56);
        let len = 0.13 + 0.12 * (0.5 - t) + if i % 2 == 0 { 0.03 } else { 0. };
        b.f([0xe59a4b, 0xf3c882, 0x8a4f3e][i % 3]).mask(PALS);
        tuft(b, at, vec3(t * 0.5 + 0.35, -1., 0.45), Z + Y * 0.4, len, 0.040);
    }
    for (bone, s) in [(41, 1.), (42, -1.)] {
        b.ben(bone, vec3(0.2, 0.33, 0.22), 0.16);
        for j in -1..=1 {
            let at = vec3(s * 0.18 + j as f32 * 0.045, 0.035, 0.36);
            b.f(0xf7ead0).ror(at, at + vec3(0., -0.02, 0.09), 0.014, 0.002, 4);
        }
    }
}

/// Dense dark fur that swallows its own outline. Only the eyes stand out.
pub fn hushling(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.30, 0.29, 0.46),
        height: 0.46,
        legs: (0.16, 0.25, -0.27),
        thick: 0.070,
        paw: 0.080,
        head: vec3(0., 0.66, 0.52),
        skull: vec3(0.18, 0.165, 0.17),
        muzzle: (0.07, 0.075),
        neck: 0.20,
        ears: (0.21, 0.12),
        tail: (0.52, 0.12),
        eyes: 0.060,
        top: 0x1e2136,
        low: 0x3d4468,
        mask: 0x4b5580,
        hoof: 0x161724,
        iris: 0xf6c65e,
        fur: 0.31,
    }, fine);
}

/// The pale tail is lace: every hole is a season at the vents.
pub fn lacefin(b: &mut B, fine: bool) {
    fish(b, &Fish {
        len: 0.62,
        height: 0.,
        hull: &[(0.02, 0.025), (0.060, 0.090), (0.068, 0.120), (0.050, 0.085), (0.016, 0.030)],
        top: 0xd87f8f,
        low: 0xfdebdc,
        fin: 0xf6d3d6,
        tail: (0.12, 0.09),
        iris: 0x5bd0c5,
        eye: 0.024,
    }, fine);
    b.ben(BODY, Vec3::ZERO, 0.62);
    let hub = vec3(0., 0., -0.31);
    for i in 0..6 {
        let a = |k: f32| (k / 6. - 0.5) * 2.0;
        let p = |k: f32, r: f32| hub + vec3(0., a(k).sin() * r, -a(k).cos() * r);
        let (i, len) = (i as f32, if i % 2 == 0 { 0.40 } else { 0.34 });
        b.f(0xfff4ee).mask(PALS);
        fan(b, hub, &[p(i, len * 0.9), p(i + 0.5, len), p(i + 1., len * 0.9)]);
        b.f(0x43364f);
        for (r, s) in [(0.17, 0.014), (0.27, 0.019)] {
            for x in [-0.003, 0.003] {
                let c = p(i + 0.5, r) + X * x;
                let q = |k: usize| {
                    let t = k as f32 * 1.0472;
                    c + vec3(0., t.sin(), t.cos()) * s
                };
                for k in 0..6 {
                    face(b, c, q(k), q(k + 1), X * x);
                }
            }
        }
    }
}

fn branch(b: &mut B, a: Vec3, c: Vec3, r: f32, colour: u32) {
    b.f(colour).ror(a, c, r, r * 0.62, 5);
}

/// Flat palmate antlers, wide enough to shade its own shoulders.
pub fn crag_elk(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.45, 0.50, 0.92),
        height: 1.50,
        legs: (0.27, 0.60, -0.62),
        thick: 0.11,
        head: vec3(0., 2.02, 1.32),
        skull: vec3(0.19, 0.21, 0.27),
        muzzle: (0.33, 0.145),
        neck: 0.27,
        ears: (0.26, 0.08),
        tail: (0.20, 0.08),
        eyes: 0.052,
        top: 0x5d4a56,
        low: 0xc9b59c,
        mask: 0xe9d9bf,
        iris: 0x62c6cf,
        fur: 0.30,
        ..hooved()
    }, fine);
    joint(b, HEAD, vec3(0., 1.65, 0.61));
    for s in [-1., 1.] {
        let a = vec3(s * 0.12, 2.18, 1.24);
        let c = a + vec3(s * 0.34, 0.12, -0.05);
        branch(b, a, c, 0.055, 0xcbb18b);
        let rim: Vec<Vec3> = (0..8)
            .map(|i| {
                let t = i as f32 / 7.;
                let r = if i % 2 == 0 { 0.62 } else { 0.44 };
                let w = 0.25 + 2.1 * t;
                c + vec3(s * w.sin() * r, 0.10 + 0.16 * t + w.cos().max(-0.2) * r * 0.55, 0.36 - 0.86 * t)
            })
            .collect();
        b.f(0xe4d0a8).mask(PALS);
        fan(b, c, &rim);
        for p in rim.iter().step_by(2) {
            branch(b, c.lerp(*p, 0.7), *p + (*p - c) * 0.16, 0.030, 0xf5e8cc);
        }
    }
    // The beard gathers rime on the winter trail.
    for i in 0..4 {
        b.f(if i % 2 == 0 { 0x47384a } else { 0xe6eef4 }).mask(PALS);
        tuft(b, vec3(0., 1.80 - 0.03 * i as f32, 1.42 - 0.11 * i as f32), -Y - Z * 0.2, X * if i % 2 == 0 { 1. } else { -1. }, 0.34, 0.08);
    }
}

/// Tall and light, and each antler ends in a frosted club.
pub fn rimehart(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.31, 0.36, 0.78),
        height: 1.62,
        legs: (0.19, 0.52, -0.54),
        thick: 0.072,
        head: vec3(0., 2.42, 1.06),
        skull: vec3(0.145, 0.16, 0.22),
        muzzle: (0.26, 0.088),
        neck: 0.16,
        ears: (0.27, 0.07),
        top: 0x7f9fc4,
        low: 0xf6fbff,
        mask: 0xffffff,
        hoof: 0x39466c,
        iris: 0x3fc0dd,
        fur: 0.23,
        ..hooved()
    }, fine);
    joint(b, HEAD, vec3(0., 1.73, 0.52));
    for s in [-1., 1.] {
        let mut p = vec3(s * 0.08, 2.55, 1.00);
        for (i, d) in [vec3(0.12, 0.30, -0.12), vec3(0.20, 0.28, -0.08), vec3(0.06, 0.30, 0.10)].into_iter().enumerate() {
            let q = p + vec3(d.x * s, d.y, d.z);
            branch(b, p, q, 0.036 - 0.006 * i as f32, 0xd8c8b8);
            p = q;
        }
        b.f(0xd7f0fa).mask(GLASS).klot(p + Y * 0.05, vec3(0.085, 0.125, 0.085), u32::from(fine), 0.06);
    }
    for i in 0..if fine { 8 } else { 3 } {
        let t = i as f32 / 7.;
        b.f(0xffffff).mask(PALS);
        for s in [-1., 1.] {
            tuft(b, vec3(s * 0.12, 1.92 + 0.40 * t, 0.70 + 0.28 * t), vec3(s * 0.2, -1., -0.1), vec3(s, 0., 0.5), 0.26, 0.05);
        }
    }
}

/// All spring and no tail: a white thread follows every leap.
pub fn spindlefox(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.145, 0.155, 0.34),
        height: 0.44,
        legs: (0.085, 0.23, -0.24),
        thick: 0.032,
        paw: 0.040,
        head: vec3(0., 0.62, 0.46),
        skull: vec3(0.115, 0.10, 0.12),
        muzzle: (0.17, 0.050),
        neck: 0.09,
        ears: (0.21, 0.070),
        tail: (0., 0.),
        eyes: 0.034,
        top: 0xe8eef8,
        low: 0x9db4dd,
        mask: 0xffffff,
        hoof: 0x37406b,
        iris: 0xffab3d,
        fur: 0.14,
    }, fine);
    joint(b, TAIL, vec3(0., 0.50, -0.32));
    let mut p = vec3(0., 0.50, -0.32);
    for i in 0..5 {
        let t = i as f32 / 5.;
        let q = p + vec3(0., 0.13 * (t * 5.).cos(), -0.17);
        b.f(mix(0xcfdcf2, 0x4a63a8, t)).mask(PALS).ror(p, q, 0.014 - 0.002 * i as f32, 0.012 - 0.002 * i as f32, 4);
        p = q;
    }
    b.f(0xf08a3a).mask(PALS).klot(p, vec3(0.022, 0.022, 0.045), 0, 0.);
}

/// Hollow horns hang beside the jaw and strike each other as it walks.
pub fn chime_ox(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.60, 0.62, 1.02),
        height: 1.28,
        legs: (0.34, 0.62, -0.66),
        thick: 0.15,
        head: vec3(0., 1.42, 1.36),
        skull: vec3(0.27, 0.27, 0.30),
        muzzle: (0.26, 0.20),
        neck: 0.36,
        ears: (0.26, 0.09),
        tail: (0.52, 0.06),
        eyes: 0.055,
        top: 0x7b4a3a,
        low: 0xe7cda6,
        mask: 0xf6e6cb,
        iris: 0x4bb7a6,
        fur: 0.40,
        ..hooved()
    }, fine);
    joint(b, HEAD, vec3(0., 1.47, 0.67));
    for s in [-1., 1.] {
        let a = vec3(s * 0.22, 1.63, 1.30);
        let c = a + vec3(s * 0.34, 0.06, 0.02);
        branch(b, a, c, 0.075, 0xd8bd8f);
        for (i, (x, len)) in [(0.10, 0.44), (0.22, 0.56), (0.33, 0.38)].into_iter().enumerate() {
            let p = a + vec3(s * x, 0., 0.02);
            b.f(0x3a2a30).ror(p, p - Y * 0.10, 0.012, 0.012, 3);
            b.f([0xe9b45c, 0xf3d38b, 0xcf8a45][i]).mask(BRONS).ror(p - Y * 0.10, p - Y * (0.10 + len), 0.030, 0.062, 6);
        }
    }
    joint(b, BODY, Y * 1.28);
    for i in 0..if fine { 16 } else { 6 } {
        let s = if i % 2 == 0 { 1. } else { -1. };
        let z = 0.75 - 0.20 * (i / 2) as f32;
        b.f(mix(0x5c342f, 0xe7cda6, (i % 5) as f32 * 0.25)).mask(PALS);
        tuft(b, vec3(s * 0.56, 1.08, z), vec3(s * 0.1, -1., -0.25), vec3(s, 0.1, 0.), 0.62, 0.15);
    }
}

/// A shell clear enough to read the snow through.
pub fn sleepglass(b: &mut B, fine: bool) {
    joint(b, BODY, Vec3::ZERO);
    for i in 0..6 {
        let t = i as f32 / 5.;
        let w = 0.10 * (0.45 + (t * 2.6 + 0.35).sin());
        b.f(mix(0xb9e2ea, 0xf1e6ff, t)).mask(PALS).klot(vec3(0., 0.045, 0.26 - 0.52 * t), vec3(w, 0.050, 0.085), u32::from(fine), 0.);
    }
    let c = vec3(0., 0.22, -0.05);
    for i in 0..if fine { 24 } else { 10 } {
        let a = i as f32 * if fine { 0.50 } else { 1.0 };
        let r = 0.150 * (-a * 0.15).exp();
        let p = c + vec3(0.012 * a, a.cos() * r, a.sin() * r);
        b.f(mix(0xeafcff, 0x8fd2ee, (i % 2) as f32 * 0.7)).mask(GLASS).klot(p, Vec3::splat(r * 0.46 + 0.012), u32::from(fine && i < 9), 0.03);
    }
    joint(b, HEAD, vec3(0., 0.06, 0.24));
    for s in [-1., 1.] {
        let e = vec3(s * 0.055, 0.19, 0.34);
        b.f(0xb9e2ea).mask(PALS).ror(vec3(s * 0.025, 0.07, 0.27), e, 0.014, 0.010, 5);
        eye(b, e, vec3(s * 0.3, 0.2, 1.), 0.021, 0x6bd3e8, fine);
    }
}

/// Dances in a skirt of ripe husks.
pub fn petticoat(b: &mut B, fine: bool) {
    bird(b, &Bird {
        body: vec3(0.12, 0.14, 0.17),
        height: 0.36,
        head: vec3(0., 0.60, 0.13),
        skull: 0.078,
        beak: (0.075, 0.024),
        tail: (0.22, 5),
        top: 0xd2694a,
        low: 0xfff0cf,
        bill: 0xe2a03c,
        iris: 0x4fbcae,
    }, fine);
    joint(b, 51, Y * 0.36);
    for ring in 0..if fine { 3 } else { 2 } {
        let n = 12 - ring * 2;
        for i in 0..n {
            let a = (i as f32 + 0.5 * ring as f32) / n as f32 * std::f32::consts::TAU;
            let out = vec3(a.sin(), 0.32, a.cos()).normalize();
            let at = vec3(a.sin() * 0.095, 0.36 - 0.035 * ring as f32 + 0.05, a.cos() * 0.115);
            b.f([0xf3d58c, 0xe5a956, 0xfbeec2][(i + ring) % 3]).mask(PALS);
            tuft(b, at, vec3(a.sin(), -0.75 - 0.25 * ring as f32, a.cos()), out, 0.23, 0.045);
            tuft(b, at, vec3(a.sin(), -0.75 - 0.25 * ring as f32, a.cos()), -out, 0.23, 0.045);
        }
    }
    joint(b, HEAD, vec3(0., 0.46, 0.08));
    for i in -1..=1 {
        let t = i as f32;
        b.f(0x9c3a42).mask(PALS);
        tuft(b, vec3(t * 0.025, 0.665, 0.12), vec3(t * 0.5, 1., -0.35), Z, 0.13, 0.022);
    }
    wings(b, &Wing {
        root: vec3(0.10, 0.41, 0.03),
        span: 0.28,
        chord: 0.12,
        feathers: if fine { 6 } else { 3 },
        sweep: 0.02,
        fold: 1.2,
        top: 0xd2694a,
        tip: 0xffdf9e,
    });
}

fn mane(b: &mut B, from: Vec3, to: Vec3, n: usize, len: f32, colours: [u32; 3]) {
    for i in 0..n {
        let t = i as f32 / (n - 1).max(1) as f32;
        let s = if i % 2 == 0 { 1. } else { -1. };
        let uneven = 0.65 + 0.5 * ((i * 7 % 5) as f32 / 4.);
        b.f(colours[i % 3]).mask(PALS);
        let at = from.lerp(to, t);
        tuft(b, at, vec3(s * 0.55, 0.15 - 0.6 * uneven, -0.55), vec3(s, 0.6, 0.), len * uneven, len * 0.24);
        tuft(b, at, vec3(s * 0.25, 0.75, -0.55), vec3(s, 0.1, 0.), len * 0.55 * uneven, len * 0.18);
        tuft(b, at, vec3(s * 0.25, 0.75, -0.55), vec3(-s, 0.1, 0.), len * 0.55 * uneven, len * 0.18);
    }
}

/// Small, sturdy and always due for a comb.
pub fn gallopenny(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.35, 0.37, 0.66),
        height: 0.98,
        legs: (0.20, 0.42, -0.42),
        thick: 0.090,
        head: vec3(0., 1.55, 0.92),
        skull: vec3(0.15, 0.17, 0.20),
        muzzle: (0.27, 0.115),
        neck: 0.20,
        ears: (0.16, 0.052),
        tail: (0.72, 0.11),
        eyes: 0.050,
        top: 0xc67a3f,
        low: 0xf4d7a4,
        mask: 0xfff3dd,
        iris: 0x3f9fa4,
        fur: 0.15,
        ..hooved()
    }, fine);
    joint(b, HEAD, vec3(0., 1.09, 0.44));
    mane(b, vec3(0., 1.76, 0.82), vec3(0., 1.32, 0.30), if fine { 9 } else { 4 }, 0.34, [0xfff0cb, 0x7b3f2c, 0xf1be74]);
}

/// Sits on its haunches with coin-hard knuckles and one ear that shines.
pub fn giltjack(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.17, 0.23, 0.22),
        height: 0.46,
        legs: (0.13, 0.17, -0.12),
        thick: 0.034,
        paw: 0.058,
        head: vec3(0., 0.80, 0.22),
        skull: vec3(0.125, 0.115, 0.12),
        muzzle: (0.10, 0.052),
        neck: 0.095,
        ears: (0., 0.),
        tail: (0.50, 0.042),
        eyes: 0.042,
        top: 0x46705f,
        low: 0xf1dcae,
        iris: 0xf6b73c,
        fur: 0.15,
        ..small()
    }, fine);
    joint(b, HEAD, vec3(0., 0.53, 0.14));
    ear(b, vec3(-0.075, 0.88, 0.19), vec3(-0.55, 1., -0.2), (0.17, 0.055), 0x46705f, 0xf1dcae);
    let e = vec3(0.075, 0.88, 0.19);
    b.f(0xffce58).mask(BRONS);
    fan(b, e, &[e + vec3(0.03, 0.17, -0.02), e + vec3(0.12, 0.31, -0.05), e + vec3(0.19, 0.17, -0.02), e + vec3(0.09, 0.01, 0.)]);
    joint(b, BODY, Y * 0.46);
    b.f(0xffce58).mask(BRONS).ror(vec3(0.05, 0.46, 0.27), vec3(0.05, 0.46, 0.285), 0.045, 0.045, 8);
    b.f(0x8b4a33).ror(vec3(0.05, 0.50, 0.26), vec3(0.10, 0.66, 0.16), 0.008, 0.008, 3);
}

/// Eyeless. The jaw is wider than the shoulders that push it through stone.
pub fn thrummaw(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(1.15, 1.02, 1.85),
        height: 1.55,
        legs: (0.86, 1.15, -1.20),
        thick: 0.34,
        paw: 0.46,
        head: vec3(0., 1.50, 2.35),
        skull: vec3(1.05, 0.62, 0.72),
        muzzle: (0., 0.),
        neck: 0.98,
        ears: (0., 0.),
        tail: (1.2, 0.26),
        eyes: 0.,
        top: 0x57485f,
        low: 0xb58f86,
        mask: 0xd9a98f,
        hoof: 0x2c232f,
        iris: 0,
        fur: 0.62,
    }, fine);
    joint(b, HEAD, vec3(0., 1.6, 1.4));
    let n = if fine { 13 } else { 7 };
    for (up, y, tone) in [(true, 1.36, 0x6d5568), (false, 0.92, 0x8c6672)] {
        let rim = |i: usize, r: f32| {
            let a = (i as f32 / (n - 1) as f32 - 0.5) * 2.9;
            vec3(a.sin() * 1.28 * r, y, 2.30 + a.cos() * 0.98 * r)
        };
        for i in 0..n - 1 {
            let lift = if up { 0.34 } else { -0.24 };
            b.f(tone).mask(PALS);
            let (p, q) = (rim(i, 1.), rim(i + 1, 1.));
            let (s, t) = (rim(i, 0.72) + Y * lift, rim(i + 1, 0.72) + Y * lift);
            let out = (p + q) * 0.5 - vec3(0., y - lift, 2.3);
            face(b, p, q, t, out);
            face(b, p, t, s, out);
            face(b, vec3(0., y + lift * 1.15, 2.2), s, t, Y * lift);
            b.f(0x3a1e2b);
            face(b, vec3(0., y, 2.1), p, q, -Y * lift);
        }
        for i in 0..n {
            let p = rim(i, 0.95);
            b.f(0xfff0d0).ror(p, p + Y * if up { -0.27 } else { 0.24 } * (0.7 + 0.3 * (i % 2) as f32), 0.070, 0.008, 5);
        }
    }
    // Feelers read the floor in place of eyes.
    for s in [-1., 1.] {
        for i in 0..3 {
            let p = vec3(s * (0.35 + 0.28 * i as f32), 1.62, 3.0 - 0.18 * i as f32);
            b.f(0xe7b6a0).ror(p, p + vec3(s * 0.22, 0.10, 0.42), 0.030, 0.010, 4);
        }
    }
}

/// A hill that carries its valley with it. Its long back is the landmark.
pub fn pilgrim(b: &mut B, fine: bool) {
    let sub = u32::from(fine);
    joint(b, BODY, Y * 30.);
    b.ton = 0.08;
    for i in 0..9 {
        let t = i as f32 / 8.;
        let z = 58. - 116. * t;
        let h = 9. + 11. * (t * std::f32::consts::PI).sin();
        let w = 11. + 7. * (t * std::f32::consts::PI).sin();
        let y = 30. + 5. * (t * 6.1).sin();
        b.f(mix(0x756e78, 0x9c8a78, (i % 3) as f32 * 0.4)).klot(vec3(0., y, z), vec3(w, h, 10.5), 1 + sub, 0.10);
        b.f(mix(0x5f8a4c, 0x8a9c4a, (i % 2) as f32 * 0.8)).mask(BLAD).klot(vec3(0., y + h * 0.42, z), vec3(w * 0.86, h * 0.66, 9.8), 1, 0.07);
        b.f(0x6a5e68);
        b.tapp(vec3(0., y + h * 0.85, z), (3.4, 5.2), (0.7, 1.6), 8. + 5. * (i % 2) as f32);
    }
    for i in 0..if fine { 46 } else { 16 } {
        let a = i as f32 * 2.399;
        let z = 50. - 100. * ((i * 17 % 46) as f32 / 46.);
        let t = 0.5 - z / 116.;
        let at = vec3(a.sin() * 9., 38. + 9.5 * (t * std::f32::consts::PI).sin(), z);
        b.f(0x5e4034).ror(at, at + Y * 4., 0.45, 0.3, 4);
        b.f([0x3f7a57, 0x6d9a48, 0x2f6358][i % 3]).mask(BLAD).kon(at + Y * 2.4, 2.4, 0., 6.5, 6);
    }
    for (bone, s, z) in [(41, 1., 36.), (42, -1., 36.), (43, 1., -36.), (44, -1., -36.)] {
        leg(b, Leg { bone, hip: vec3(s * 9., 26., z), knee: vec3(s * 12., 13., z + 2.), foot: vec3(s * 11., 0., z), thick: 4.6, colour: 0x766c74, hoof: 0x5c525c, paw: 6. }, fine);
    }
    joint(b, HEAD, vec3(0., 30., 58.));
    b.f(0x81767c).klot(vec3(0., 27., 71.), vec3(8., 7., 11.), 1 + sub, 0.08);
    b.f(0x7d9a4c).mask(BLAD).klot(vec3(0., 30., 69.), vec3(6.8, 5., 9.), 1, 0.06);
    for s in [-1., 1.] {
        eye(b, vec3(s * 6.6, 28., 77.), vec3(s, 0.1, 0.8), 1.0, 0xffdf8c, fine);
    }
    b.ton = 0.06;
}

/// Larger than any horse, and its mane streams against the wind.
pub fn blacktide_courser(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.86, 0.95, 1.85),
        height: 2.75,
        legs: (0.50, 1.18, -1.22),
        thick: 0.20,
        paw: 0.,
        head: vec3(0., 4.35, 2.60),
        skull: vec3(0.34, 0.38, 0.52),
        muzzle: (0.68, 0.23),
        neck: 0.46,
        ears: (0.46, 0.12),
        tail: (2.0, 0.26),
        eyes: 0.10,
        top: 0x171a2c,
        low: 0x3e4a72,
        mask: 0x2b3354,
        hoof: 0x0d0e18,
        iris: 0x8fe3ff,
        fur: 0.52,
    }, fine);
    joint(b, HEAD, vec3(0., 3.03, 1.22));
    for i in 0..if fine { 18 } else { 7 } {
        let t = i as f32 / if fine { 17. } else { 6. };
        let s = if i % 2 == 0 { 1. } else { -1. };
        let at = vec3(0., 4.75, 2.45).lerp(vec3(0., 3.75, 0.70), t);
        b.f([0x0c0e1b, 0x4c6fb0, 0x23305c][i % 3]).mask(PALS);
        let d = vec3(s * 0.22, 0.85, -0.55 + 0.4 * (i % 3) as f32);
        tuft(b, at, d, vec3(s, 0.1, 0.2), 1.25 - 0.3 * t, 0.20);
        tuft(b, at, d, vec3(-s, 0.1, -0.2), 1.25 - 0.3 * t, 0.20);
    }
}

/// Antennae three times its length. It sings with folded, veined wings.
pub fn veil_cricket(b: &mut B, fine: bool) {
    joint(b, BODY, Y * 0.13);
    let sub = u32::from(fine);
    b.f(0x4f7f7c).mask(PALS).klot(vec3(0., 0.13, -0.05), vec3(0.055, 0.055, 0.14), sub, 0.01);
    for s in [-1., 1.] {
        b.f(0xc7f0e4).mask(GLASS);
        let r = vec3(s * 0.025, 0.18, 0.05);
        fan(b, r, &[r + vec3(s * 0.06, -0.02, -0.09), r + vec3(s * 0.05, 0.01, -0.29), r + vec3(0., 0.025, -0.30)]);
        for i in 0..2 {
            let hip = vec3(s * 0.045, 0.11, 0.05 - 0.07 * i as f32);
            crawl(b, s > 0., i, hip, hip + vec3(s * 0.08, 0.05, 0.03), hip + vec3(s * 0.13, -0.11, 0.05), 0.010, (0x2c4a52, PALS));
        }
        let hip = vec3(s * 0.05, 0.12, -0.10);
        crawl(b, s > 0., 1, hip, hip + vec3(s * 0.06, 0.17, -0.10), hip + vec3(s * 0.08, -0.12, -0.24), 0.017, (0x3a6463, PALS));
    }
    joint(b, HEAD, vec3(0., 0.14, 0.08));
    b.f(0x6fa79a).mask(PALS).klot(vec3(0., 0.145, 0.115), vec3(0.050, 0.050, 0.050), sub, 0.);
    for s in [-1., 1.] {
        eye(b, vec3(s * 0.040, 0.165, 0.135), vec3(s, 0.4, 0.6), 0.018, 0xffc76a, fine);
        let mut p = vec3(s * 0.018, 0.185, 0.145);
        for i in 0..5 {
            let q = p + vec3(s * 0.045, 0.075 - 0.026 * i as f32, 0.10);
            b.f(0xe9fff6).ror(p, q, 0.0050, 0.0036, 3);
            p = q;
        }
        b.f(0xc8fff0).mask(GLOD).klot(p, Vec3::splat(0.011), 0, 0.);
    }
}

/// Three rings of mouth, each tuned to its own note.
pub fn knellworm(b: &mut B, fine: bool) {
    let len = 5.2;
    b.ben(BODY, Y * 0.42, len);
    let n = if fine { 15 } else { 8 };
    for i in 0..n {
        let t = i as f32 / (n - 1) as f32;
        let r = 0.44 * (1. - 0.75 * t.powi(2));
        let z = len * (0.45 - t);
        b.f(mix(0xb9626a, 0x5e3b57, (i % 2) as f32 * 0.55 + t * 0.4)).mask(PALS);
        b.ror(vec3(0., r * 0.96, z), vec3(0., r * 0.94, z - len / n as f32 * 1.12), r, r * 0.84, if fine { 9 } else { 6 });
        if fine {
            b.f(0xf0c9a0).mask(BRONS).klot(vec3(0., r * 1.95, z - 0.10), vec3(0.075, 0.05, 0.075), 0, 0.);
        }
    }
    for (r, z, c) in [(0.50, 2.36, 0xf0bf75), (0.37, 2.44, 0xd98046), (0.23, 2.50, 0xfae3a8)] {
        b.f(c).mask(BRONS).med(crate::bygg::M4::flytt(vec3(0., 0.55, z)), |b| {
            b.hjul(Vec3::ZERO, r, 0.065, 0.055, 12);
        });
        for i in 0..if fine { 9 } else { 5 } {
            let a = i as f32 / if fine { 9. } else { 5. } * std::f32::consts::TAU;
            let d = vec3(a.sin(), a.cos(), 0.);
            let p = vec3(0., 0.55, z + 0.05) + d * (r - 0.06);
            b.f(0xfff3d6).ror(p, p - d * 0.10 + Z * 0.05, 0.022, 0.003, 4);
        }
    }
    b.f(0x2b1420).ror(vec3(0., 0.50, 2.32), vec3(0., 0.53, 2.34), 0.40, 0.40, 9);
}

/// Four knuckles under a dome of trapped air.
pub fn umbrella_crab(b: &mut B, fine: bool) {
    let c = Y * 0.48;
    joint(b, BODY, c);
    b.f(0xe8744f).mask(PALS).klot(c - Y * 0.03, vec3(0.26, 0.12, 0.22), u32::from(fine), 0.02);
    let n = if fine { 10 } else { 7 };
    let p = |i: usize, k: usize| {
        let a = (i % n) as f32 / n as f32 * std::f32::consts::TAU;
        let q = k as f32 * 0.46;
        let r = 0.70 * q.sin().max(0.);
        vec3(a.sin() * r, 0.42 + 0.56 * q.cos(), a.cos() * r)
    };
    for k in 0..3 {
        for i in 0..n {
            // Open bays let the crab be seen under its own roof.
            if k > 0 && (i + k) % 2 == 0 {
                continue;
            }
            b.f(if i % 2 == 0 { 0xc9f3f0 } else { 0x9fdde8 }).mask(GLASS);
            let out = (p(i, k + 1) + p(i + 1, k)) * 0.5 - Y * 0.42;
            face(b, p(i, k), p(i, k + 1), p(i + 1, k + 1), out);
            face(b, p(i, k), p(i + 1, k + 1), p(i + 1, k), out);
            b.f(0x4a8fa6);
            face(b, p(i, k), p(i, k + 1), p(i + 1, k + 1), -out);
            face(b, p(i, k), p(i + 1, k + 1), p(i + 1, k), -out);
        }
    }
    for i in 0..n {
        b.f(0xfff0dc).ror(p(i, 3), p(i + 1, 3), 0.016, 0.016, 4);
    }
    for s in [-1., 1.] {
        for i in 0..2 {
            let z = 0.13 - 0.26 * i as f32;
            let hip = vec3(s * 0.20, 0.44, z);
            crawl(b, s > 0., i, hip, hip + vec3(s * 0.24, 0.10, z * 1.1), hip + vec3(s * 0.36, -0.44, z * 1.9), 0.060, (0xe8744f, PALS));
        }
        let e = vec3(s * 0.085, 0.50, 0.33);
        joint(b, HEAD, vec3(0., 0.45, 0.18));
        b.f(0xe8744f).mask(PALS).ror(vec3(s * 0.06, 0.45, 0.17), e, 0.022, 0.016, 4);
        eye(b, e, vec3(s * 0.3, 0.2, 1.), 0.036, 0xffd267, fine);
        b.f(0xf9b28a).mask(PALS).klot(vec3(s * 0.21, 0.35, 0.34), vec3(0.075, 0.052, 0.095), 0, 0.02);
    }
}

/// A flying triangle with hooks along its trailing edge.
pub fn latchwing(b: &mut B, fine: bool) {
    joint(b, BODY, Vec3::ZERO);
    b.f(0x5a3f73).mask(PALS).klot(Vec3::ZERO, vec3(0.10, 0.085, 0.32), u32::from(fine), 0.02);
    coat(b, Vec3::ZERO, vec3(0.10, 0.085, 0.32), Coat { rows: 4, around: 6, len: 0.15, top: 0x7c5aa0, low: 0xe5bfd0 });
    joint(b, HEAD, Z * 0.26);
    b.f(0x7c5aa0).mask(PALS).klot(Z * 0.36, vec3(0.085, 0.080, 0.095), u32::from(fine), 0.);
    for s in [-1., 1.] {
        eye(b, vec3(s * 0.062, 0.025, 0.41), vec3(s, 0.2, 0.8), 0.026, 0xffc152, fine);
        ear(b, vec3(s * 0.05, 0.06, 0.33), vec3(s * 0.7, 1., -0.5), (0.18, 0.05), 0x5a3f73, 0xe5bfd0);
        let root = vec3(s * 0.07, 0., 0.10);
        joint(b, if s > 0. { 47 } else { 48 }, root);
        let (tip, back) = (root + vec3(s * 1.02, 0., -0.30), root + vec3(0., 0., -0.42));
        b.f(0xb56a92).mask(PALS);
        fan(b, root + Z * 0.10, &[tip, tip.lerp(back, 0.35) + Z * 0.06, tip.lerp(back, 0.68) + Z * 0.05, back]);
        for t in [0.0, 0.35, 0.68] {
            b.f(0x3d2a52).ror(root + Z * 0.09, tip.lerp(back, t), 0.017, 0.006, 4);
        }
        let hook = tip.lerp(back, 0.35);
        b.f(0xf6e3c0).ror(hook, hook + vec3(0., -0.10, -0.03), 0.013, 0.003, 4);
    }
    joint(b, TAIL, -Z * 0.28);
    b.f(0x3d2a52).ror(-Z * 0.28, -Z * 0.72, 0.022, 0.006, 4);
}

/// Six lamps in a straight row, carried level through the dark.
pub fn pale_surveyor(b: &mut B, fine: bool) {
    beast(b, &Beast {
        body: vec3(0.27, 0.25, 0.88),
        height: 0.86,
        legs: (0.27, 0.58, -0.60),
        thick: 0.062,
        paw: 0.115,
        head: vec3(0., 1.06, 1.16),
        skull: vec3(0.19, 0.15, 0.26),
        muzzle: (0.12, 0.12),
        neck: 0.16,
        ears: (0., 0.),
        tail: (0.95, 0.075),
        eyes: 0.040,
        top: 0xdfe5ef,
        low: 0xb3a7cf,
        mask: 0xf8f5ff,
        hoof: 0xcfc6e2,
        iris: 0x8e7fd0,
        fur: 0.,
    }, fine);
    joint(b, BODY, Y * 0.86);
    for i in 0..6 {
        let z = 0.62 - 0.25 * i as f32;
        for s in [-1., 1.] {
            let w = 0.27 * (1. - (z / 0.88).powi(2)).sqrt();
            b.f(0x7f77a8).klot(vec3(s * w * 0.98, 0.92, z), Vec3::splat(0.050), 0, 0.);
            b.f(0xcff6ff).mask(GLOD).klot(vec3(s * (w + 0.022), 0.925, z), Vec3::splat(0.036), 0, 0.);
        }
        b.f(0xc4cbe4).mask(PALS);
        for s in [-1., 1.] {
            fan(b, vec3(0., 1.08, z), &[vec3(s * 0.03, 1.21, z - 0.08), vec3(0., 1.07, z - 0.20)]);
        }
    }
}
