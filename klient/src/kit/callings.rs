//! Traveller silhouettes. Choose a head independently of armour and
//! keep both hands free for the actual tool, weapon or climbing animation.
use super::{B, BRONS, PALS, VAV};
use karna::{Vec3, vec3};

/// Apply distance after selecting the outfit. Preserve the 15 existing
/// outfit/tier keys for old and unnamed profiles.
pub fn appearance_key(calling: i32, outfit: u32) -> u32 {
    if (0..4).contains(&calling) && outfit < 15 {
        15 * (calling as u32 + 1) + outfit
    } else {
        outfit
    }
}

/// A body and a bag, both optional. Reuse the five old meshes for
/// established travellers. Guard armour always uses appearance_key.
pub fn traveller_key(ancestry: i32, craft: i32) -> u32 {
    let slot = |i: i32| if (0..4).contains(&i) { i as u32 + 1 } else { 0 };
    let (a, c) = (slot(ancestry), slot(craft));
    if a == c { 15 * a } else { 75 + 5 * a + c }
}

pub(super) const COAT: [u32; 4] = [0x995137, 0x359a9c, 0x61739a, 0xc97437];
pub(super) const CLOTH: [u32; 4] = [0x884433, 0x225d7a, 0x374766, 0x6a3c64];
const INK: u32 = 0x231e2b;
const BONE: u32 = 0xffe6bc;
const GOLD: u32 = 0xf0af45;
const HIDE: u32 = 0x603329;

fn oval(b: &mut B, color: u32, at: Vec3, radii: Vec3) {
    b.f(color).mask(PALS).klot(at, radii, 1, 0.);
}

// Frontal dark outline, warm irises and an offset pin of light.
fn eye(b: &mut B, at: Vec3, radius: f32, iris: u32) {
    let v = |x, y, z| vec3(x, y, z) * radius;
    oval(b, INK, at, v(1., 1.1, 0.6));
    oval(b, iris, at + v(0., 0., 0.25), v(0.82, 0.9, 0.44));
    oval(b, INK, at + v(0., 0., 0.51), v(0.43, 0.58, 0.32));
    b.f(0xfffbed)
        .klot(at + v(-0.2, 0.3, 0.82), Vec3::splat(0.19 * radius), 0, 0.);
}

pub(super) fn dress(b: &mut B, id: usize, travelling: bool, lod: u32) {
    if travelling && lod < 2 {
        // Only dye the base tunic. Equipped gear keeps its own colours.
        for color in &mut b.nat.f {
            for (from, to) in [(0x3a6564, CLOTH[id]), (0x264241, INK)] {
                let rgb = crate::bygg::rgb(from);
                if (0..3).all(|i| (color[i] - rgb[i]).abs() < 0.003) {
                    color[..3].copy_from_slice(&crate::bygg::rgb(to));
                    break;
                }
            }
        }
    }
    b.ben(25, vec3(0., 1.471, 0.), -99.);
    if lod != 0 {
        return profile(b, id, lod == 1);
    }
    let p = vec3(0., 1.615, 0.);
    oval(b, COAT[id], p, vec3(0.153, 0.15, 0.14));
    match id {
        0 => ram(b),
        1 => fins(b),
        2 => owl(b),
        _ => jackal(b),
    }
}

pub(super) fn pack(b: &mut B, id: usize) {
    // A harness replaces the standard pack. The props are not usable
    // inventory and sit against the back, inside the stowed weapon plane.
    b.ben(20, Vec3::ZERO, -99.);
    for s in [-1., 1.] {
        b.f(HIDE).ror(
            vec3(s * 0.114, 1.367, -0.07),
            vec3(s * 0.1, 1.006, -0.15),
            0.033,
            0.025,
            6,
        );
    }
    match id {
        0 => smith(b),
        1 => diver(b),
        2 => scout(b),
        _ => rider(b),
    }
}

// Keep the defining outline in the same triangle allowance as the old
// face and hair. The middle distance still shows eyes and a muzzle.
fn profile(b: &mut B, id: usize, middle: bool) {
    let p = vec3(0., 1.615, 0.);
    b.f(COAT[id]).mask(PALS).klot(p, vec3(0.16, 0.156, 0.15), middle as u32, 0.);
    for s in [-1., 1.] {
        let v = |x: f32, y, z| vec3(s * x, y, z);
        match id {
            0 => {
                let curl = v(0.242, 1.742, -0.084);
                b.f(0x483138).ror(v(0.07, 1.735, 0.08), curl, 0.078, 0.062, 3);
                b.f(0x674338).ror(curl, v(0.26, 1.556, 0.088), 0.07, 0., 3);
            }
            1 => {
                b.f(0x57cfbf).duk(
                    v(0.115, 1.606, 0.033), v(0.238, 1.761, -0.186),
                    v(0.294, 1.612, -0.146), v(0.29, 1.518, -0.112),
                );
            }
            2 => {
                b.f(0x28324d).ror(v(0.068, 1.688, 0.04), v(0.199, 1.862, -0.1), 0.074, 0., 4);
                b.f(0xede8cf).duk(
                    v(0., 1.64, 0.154), v(0.081, 1.723, 0.148),
                    v(0.164, 1.612, 0.123), v(0.069, 1.538, 0.141),
                );
            }
            _ => {
                b.f(INK).ror(v(0.086, 1.69, 0.), v(0.178, 1.956, -0.049), 0.09, 0., 4);
            }
        }
        if middle {
            let z = if id == 2 { 0.153 } else { 0.129 };
            b.f(INK).klot(v(0.071, 1.628, z), Vec3::splat(0.034), 0, 0.);
        }
    }
    match id {
        1 => { b.f(0x185877).ror(p, vec3(0., 1.86, -0.16), 0.082, 0., 4); }
        2 => { b.f(GOLD).ror(vec3(0., 1.602, 0.122), vec3(0., 1.526, 0.224), 0.049, 0., 4); }
        _ if middle => { b.f(BONE).klot(vec3(0., 1.56, 0.147), vec3(0.08, 0.066, 0.092), 0, 0.); }
        _ => {}
    }
    if id == 3 {
        b.ben(27, Vec3::ZERO, -99.);
        let bend = vec3(-0.299, 0.61, -0.326);
        b.f(COAT[id]).ror(vec3(0., 0.831, -0.1), bend, 0.052, 0.09, 3);
        b.f(INK).ror(bend, vec3(-0.368, 0.39, -0.32), 0.092, 0., 3);
    }
}

fn ram(b: &mut B) {
    oval(
        b,
        0xe7be86,
        vec3(0., 1.567, 0.138),
        vec3(0.088, 0.082, 0.078),
    );
    oval(
        b,
        0x462832,
        vec3(0., 1.565, 0.209),
        vec3(0.046, 0.026, 0.013),
    );
    for s in [-1., 1.] {
        let v = |x, y, z| vec3(s * x, y, z);
        eye(b, v(0.073, 1.633, 0.121), 0.03, GOLD);
        b.f(0xd78757).mask(PALS).ror(
            v(0.09, 1.581, -0.01),
            v(0.239, 1.525, 0.038),
            0.047,
            0.005,
            6,
        );
        for i in 0..5 {
            let a = i as f32 * 0.65;
            oval(
                b,
                if i % 2 == 0 { BONE } else { 0xf1ce9b },
                v(0.07 * a.sin(), 1.725 + 0.026 * a.sin(), 0.094 * a.cos()),
                vec3(0.068, 0.058, 0.071),
            );
        }
        // A tightening spiral curls around the ear and turns forward.
        let horn = |i: i32| {
            let t = i as f32 / 15.;
            let a = t * 5.38 - 0.58;
            let r = 0.144 - 0.073 * t;
            (
                v(0.091 + 0.174 * t.sqrt(), 1.658 + r * a.cos(), -r * a.sin()),
                0.057 * (1. - t) + 0.005,
            )
        };
        for i in 0..15 {
            let (a, r) = horn(i);
            let (d, q) = horn(i + 1);
            let c = if i == 10 {
                GOLD
            } else if i % 3 == 0 {
                0x674338
            } else {
                0x483138
            };
            b.f(c).ror(a, d, r, q, 7);
            b.klot(a, Vec3::splat(r * 1.04), 0, 0.);
        }
    }
}

fn fins(b: &mut B) {
    oval(
        b,
        0xafe8cd,
        vec3(0., 1.555, 0.081),
        vec3(0.109, 0.07, 0.091),
    );
    oval(
        b,
        0x277473,
        vec3(0., 1.545, 0.169),
        vec3(0.035, 0.005, 0.006),
    );
    for s in [-1., 1.] {
        let v = |x, y, z| vec3(s * x, y, z);
        eye(b, v(0.073, 1.623, 0.117), 0.04, 0xffbd51);
        // Scalloped gill fans with trailing, copper-tipped rays.
        let root = v(0.116, 1.611, 0.039);
        let tip = |i: i32| {
            let a = i as f32 * 0.45;
            v(
                0.236 + 0.058 * a.sin(),
                1.563 + 0.198 * a.cos(),
                -0.186 + 0.04 * a,
            )
        };
        for i in 0..5 {
            let a = tip(i);
            b.f(0xe19748).ror(root, a, 0.016, 0.002, 5);
            if i != 4 {
                let d = tip(i + 1);
                b.f(if i % 2 == 0 { 0x57cfbf } else { 0x339dab })
                    .mask(VAV)
                    .duk(root, a, (a + d) * 0.4 + root * 0.2, d);
            }
        }
        for i in 0..3 {
            b.f(BONE).klot(
                v(0.065 + i as f32 * 0.018, 1.583, 0.153 - i as f32 * 0.018),
                Vec3::splat(0.006),
                0,
                0.,
            );
        }
    }
    for i in 0..5 {
        let a = i as f32 * 0.42;
        let root = vec3(0., 1.615 + 0.109 * a.cos(), 0.054 - 0.12 * a.sin());
        let tip = vec3(0., 1.6 + 0.263 * a.cos(), -0.137 - 0.157 * a.sin());
        b.f(if i == 0 { 0x69d9c5 } else { 0x185877 })
            .ror(root, tip, 0.046, 0., 6);
    }
}

fn owl(b: &mut B) {
    for s in [-1., 1.] {
        let v = |x, y, z| vec3(s * x, y, z);
        oval(b, 0x313351, v(0.068, 1.62, 0.092), vec3(0.108, 0.12, 0.068));
        oval(b, 0xede8cf, v(0.068, 1.62, 0.122), vec3(0.094, 0.106, 0.06));
        eye(b, v(0.072, 1.625, 0.168), 0.05, 0xf5a435);
        for i in 0..3 {
            let t = i as f32;
            b.f([0x28324d, 0x93bed4, 0xe5edec][i]).mask(PALS).ror(
                v(0.062, 1.689, 0.096),
                v(0.199 + t * 0.021, 1.862 - t * 0.066, -0.1),
                0.048 - t * 0.006,
                0.,
                5,
            );
            b.f([0xf5ecd1, 0x9cbdd5, 0x465573][i]).mask(PALS).ror(
                v(0.095, 1.555 + t * 0.024, 0.02),
                v(0.171 + t * 0.019, 1.468 + t * 0.029, -0.098),
                0.048,
                0.,
                5,
            );
        }
        b.f(0x414766).ror(
            v(0.01, 1.666, 0.167),
            v(0.16, 1.731, 0.112),
            0.016,
            0.029,
            5,
        );
    }
    b.f(GOLD).ror(
        vec3(0., 1.61, 0.159),
        vec3(0., 1.545, 0.224),
        0.04,
        0.014,
        5,
    );
    b.f(0xba6130)
        .ror(vec3(0., 1.552, 0.218), vec3(0., 1.518, 0.206), 0.019, 0., 5);
}

fn jackal(b: &mut B) {
    oval(
        b,
        0xf6c48c,
        vec3(0., 1.566, 0.145),
        vec3(0.077, 0.073, 0.11),
    );
    oval(b, INK, vec3(0., 1.583, 0.242), vec3(0.04, 0.027, 0.021));
    for s in [-1., 1.] {
        let v = |x: f32, y, z| vec3(s * x, y, z);
        oval(
            b,
            0x8c412e,
            v(0.081, 1.629, 0.099),
            vec3(0.066, 0.052, 0.043),
        );
        eye(b, v(0.07, 1.628, 0.135), 0.028, 0x6fcac7);
        b.f(BONE).mask(PALS).ror(
            v(0.082, 1.564, 0.085),
            v(0.202, 1.526, -0.077),
            0.058,
            0.,
            5,
        );
        b.f(0xf2ba6e)
            .mask(PALS)
            .ror(v(0.095, 1.589, 0.06), v(0.217, 1.58, -0.036), 0.045, 0., 5);
        let base = v(0.086, 1.69, 0.);
        let mid = v(0.135, 1.812, -0.025);
        let tip = v(0.178, 1.956, -0.049);
        b.f(0xb96030).mask(PALS).ror(base, mid, 0.071, 0.063, 6);
        b.f(INK).mask(PALS).ror(mid, tip, 0.063, 0., 6);
        b.f(0xf3b282).duk(
            v(0.066, 1.74, 0.063),
            v(0.161, 1.907, -0.014),
            v(0.174, 1.804, 0.033),
            v(0.148, 1.74, 0.043),
        );
    }
    b.f(GOLD)
        .mask(BRONS)
        .hjul(vec3(-0.19, 1.755, 0.), 0.033, 0.009, 0.006, 10);
    b.ben(27, Vec3::ZERO, -99.);
    let hip = vec3(0., 0.831, -0.1);
    let bend = vec3(-0.17, 0.718, -0.297);
    let brush = vec3(-0.321, 0.572, -0.326);
    b.f(0xb96030).mask(PALS).ror(hip, bend, 0.052, 0.085, 8);
    b.f(COAT[3]).mask(PALS).ror(bend, brush, 0.087, 0.09, 8);
    b.f(INK)
        .mask(PALS)
        .ror(brush, vec3(-0.368, 0.39, -0.32), 0.092, 0., 8);
}

fn smith(b: &mut B) {
    // Split leather apron and a small cross-peen hammer under the pack flap.
    b.f(0x59322b).mask(VAV).tapp(
        vec3(0., 0.914, 0.173),
        (0.145, 0.014),
        (0.108, 0.025),
        0.291,
    );
    b.f(0xad542e)
        .mask(VAV)
        .lada(vec3(0., 1.126, 0.196), 0.095, 0.051, 0.009);
    for s in [-1., 1.] {
        b.f(GOLD)
            .mask(BRONS)
            .klot(vec3(s * 0.083, 1.163, 0.208), Vec3::splat(0.009), 0, 0.);
        b.ben(27, Vec3::ZERO, -99.);
        b.f(0x683629).mask(VAV).duk(
            vec3(0., 0.956, 0.195),
            vec3(s * 0.139, 0.956, 0.195),
            vec3(s * 0.178, 0.644, 0.181),
            vec3(s * 0.015, 0.667, 0.19),
        );
        b.ben(20, Vec3::ZERO, -99.);
    }
    b.f(0x813e34)
        .lada(vec3(0., 1.159, -0.163), 0.143, 0.157, 0.036);
    b.f(0xc78643).ror(
        vec3(0.218, 0.94, -0.223),
        vec3(-0.184, 1.365, -0.223),
        0.022,
        0.017,
        7,
    );
    b.f(0x425164).mask(BRONS).ror(
        vec3(-0.262, 1.215, -0.223),
        vec3(-0.082, 1.395, -0.223),
        0.057,
        0.035,
        4,
    );
    b.f(GOLD).mask(BRONS).ror(
        vec3(-0.173, 1.307, -0.223),
        vec3(-0.148, 1.332, -0.223),
        0.05,
        0.05,
        6,
    );
    b.f(HIDE).lada(vec3(0., 1.14, -0.219), 0.062, 0.026, 0.034);
}

fn diver(b: &mut B) {
    b.f(0x2d4754)
        .kon(vec3(0., 1.335, 0.), 0.204, 0.192, 0.041, 12);
    b.f(0xdd8645)
        .mask(BRONS)
        .kon(vec3(0., 1.365, 0.), 0.198, 0.186, 0.028, 12);
    for i in 0..7 {
        let a = (i as f32 - 3.) * 0.46;
        b.f(BONE).mask(BRONS).klot(
            vec3(0.19 * a.sin(), 1.38, 0.19 * a.cos()),
            Vec3::splat(0.012),
            0,
            0.,
        );
    }
    let p = vec3(0., 1.105, -0.191);
    b.f(0xe75d36).mask(VAV).hjul(p, 0.188, 0.057, 0.041, 18);
    for i in 0..4 {
        let a = i as f32 * std::f32::consts::FRAC_PI_2;
        let r = vec3(a.sin(), a.cos(), 0.);
        b.f(BONE)
            .mask(VAV)
            .ror(p + r * 0.131, p + r * 0.189, 0.046, 0.046, 7);
    }
}

fn scout(b: &mut B) {
    for s in [-1., 1.] {
        for i in 0..4 {
            let t = i as f32;
            b.f([0x4c5a79, 0x91bad5, 0xeee7c6, 0x54779e][i])
                .mask(PALS)
                .ror(
                    vec3(s * 0.121, 1.379, 0.044 - t * 0.038),
                    vec3(
                        s * (0.39 - 0.022 * t),
                        1.284 - t * 0.054,
                        -0.029 - 0.046 * t,
                    ),
                    0.068,
                    0.,
                    6,
                );
        }
    }
    b.f(0x34445e)
        .mask(VAV)
        .lada(vec3(0., 1.167, -0.144), 0.128, 0.146, 0.037);
    for i in 0..4 {
        b.f(if i % 2 == 0 { 0xbc7740 } else { 0xe5bd73 }).hjul(
            vec3(-0.024, 1.155, -0.2),
            0.159 - i as f32 * 0.026,
            0.024,
            0.015,
            15,
        );
    }
    b.f(HIDE)
        .lada(vec3(-0.024, 1.27, -0.208), 0.021, 0.052, 0.019);
    b.f(GOLD)
        .mask(BRONS)
        .hjul(vec3(0.113, 1.048, -0.218), 0.055, 0.013, 0.011, 8);
}

fn rider(b: &mut B) {
    // Rolled saddle cloth with striped selvage, paired stirrups on leathers.
    let p = vec3(0., 1.242, -0.18);
    b.f(0x804377)
        .mask(VAV)
        .ror(p - Vec3::X * 0.234, p + Vec3::X * 0.234, 0.091, 0.091, 10);
    for s in [-1., 1.] {
        let x = Vec3::X * s;
        for (c, d, w) in [
            (0xf5c371, 0.217, 0.015),
            (0x32b5a6, 0.188, 0.025),
            (HIDE, 0.104, 0.041),
        ] {
            b.f(c)
                .mask(VAV)
                .ror(p + x * d, p + x * (d + w), 0.095, 0.095, 10);
        }
        let foot = vec3(s * 0.145, 0.947, -0.204);
        b.f(HIDE)
            .ror(p + x * 0.123, foot + Vec3::Y * 0.06, 0.019, 0.016, 5);
        for t in [-1., 1.] {
            b.f(GOLD).mask(BRONS).ror(
                foot + Vec3::X * t * 0.054,
                foot + Vec3::Y * 0.088,
                0.011,
                0.013,
                5,
            );
        }
        b.f(GOLD).mask(BRONS).lada(foot, 0.061, 0.012, 0.024);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::kit::{GREPP, SJAL, TYG, nat, sida};

    #[test]
    fn a_different_trade_changes_the_pack_and_never_the_head() {
        let mut keys = std::collections::BTreeSet::new();
        for ancestry in -1..4 {
            let face = |craft| {
                let mesh = nat(traveller_key(ancestry, craft)).unwrap();
                mesh.p.iter().zip(&mesh.uv).filter_map(|(&p, u)| (u[0] == 25.).then_some(p))
                    .collect::<Vec<_>>()
            };
            let head = face(-1);
            assert!(!head.is_empty());
            assert_eq!(traveller_key(ancestry, ancestry), appearance_key(ancestry, 0));
            for craft in -1..4 {
                assert!(keys.insert(traveller_key(ancestry, craft)));
                assert_eq!(face(craft), head);
            }
        }
        assert_eq!(keys.len(), 25);
        assert_eq!(traveller_key(i32::MAX, i32::MIN), 0);
    }

    #[test]
    fn distant_profiles_keep_their_outline_without_adding_triangles() {
        for lod in [1000, 2000] {
            let mut profiles = Vec::new();
            for calling in 0..4 {
                let mut head = Vec::new();
                for outfit in 0..15 {
                    let m = nat(lod + appearance_key(calling, outfit)).unwrap();
                    let base = nat(lod + outfit).unwrap();
                    assert!(m.p.len() <= base.p.len());
                    assert!(m.p.iter().all(|p| p.is_finite() && p.y < 2.));
                    assert!(m.n.iter().all(|n| n.is_finite()));
                    let face: Vec<_> = (0..m.p.len())
                        .filter(|&i| m.uv[i][0] == 25.)
                        .map(|i| m.p[i])
                        .collect();
                    if outfit == 0 {
                        assert!(!face.is_empty() && !profiles.contains(&face));
                        head = face;
                    } else {
                        assert_eq!(face, head);
                    }
                }
                profiles.push(head);
            }
        }
    }

    #[test]
    fn four_callings_keep_personal_silhouettes_with_any_armour() {
        let mut keys = std::collections::BTreeSet::new();
        let mut faces = Vec::new();
        let head = |m: &crate::bygg::Nat| {
            (0..m.p.len())
                .filter(|&i| m.uv[i][0] == 25.)
                .map(|i| m.p[i])
                .collect::<Vec<_>>()
        };
        for calling in 0..4 {
            let preview = nat(appearance_key(calling, 0)).unwrap();
            let face = head(&preview);
            assert!(!faces.contains(&face));
            for outfit in 0..15 {
                let key = appearance_key(calling, outfit);
                assert!(keys.insert(key) && (15..=74).contains(&key));
                let m = nat(key).unwrap();
                assert_eq!(face, head(&m));
                assert!(m.p.iter().all(|p| p.is_finite() && p.y < 2.0));
                assert!(m.n.iter().all(|n| n.is_finite()));
                assert!(m.p.len() / 3 < 8500);
                assert!(m.uv.iter().any(|u| u[1] == SJAL));
                assert!(m.uv.iter().any(|u| u[1] == TYG));
                for (bone, sign) in [(33., 1.), (34., -1.)] {
                    assert!(
                        (0..m.p.len()).any(
                            |i| m.uv[i][0] == bone && m.p[i].distance(sida(GREPP, sign)) < 0.06
                        )
                    );
                }
            }
            faces.push(face);
        }
        for outfit in [0, 14, 1000, 2012] {
            for id in [-1, 4, 99] {
                assert_eq!(appearance_key(id, outfit), outfit);
            }
        }
        assert_eq!(appearance_key(2, 1014), 1014);
    }
}
