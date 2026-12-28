//! An open toll gate. The pilots must see the road at shoulder height
//! while the follow camera crosses the threshold from either direction.
use crate::bygg::{B, GLOD, TYG};
use crate::kit::BRONS;
use karna::{Vec3, vec3};

const COPPER: u32 = 0xc36a36;
const GILT: u32 = 0xffc265;
const SHALE: u32 = 0x43394a;
const ENAMEL: u32 = 0x1e676b;
const LIGHT: u32 = 0x97ffdf;

pub(super) fn build(b: &mut B, near: bool) {
    for s in [-1., 1.] {
        let post = |y| vec3(0., y, s * 2.45);
        b.f(SHALE).tapp(post(-1.), (0.74, 0.63), (0.57, 0.54), 1.65);
        b.f(0x865047)
            .tapp(post(0.65), (0.46, 0.43), (0.31, 0.32), 3.78);
        b.f(ENAMEL)
            .tapp(post(4.38), (0.65, 0.58), (0.48, 0.42), 0.65);
        b.f(GILT).mask(BRONS).kon(post(5.03), 0.28, 0.03, 0.96, 5);
        for y in [0.64, 4.34] {
            b.f(COPPER)
                .mask(BRONS)
                .lada(post(y), 0.62, 0.54 * 0.16, 0.54);
        }
        // Three narrow capstones step up to a split ridge.
        let a = vec3(0., 4.5, 2.38 * s);
        let m = vec3(0., 5.32, 1.55 * s);
        let t = vec3(0., 5.66, 0.62 * s);
        b.f(ENAMEL)
            .ror(a, m, 0.39, 0.29, 6)
            .ror(m, t, 0.3, 0.245, 6);
        b.f(GILT).mask(BRONS).ror(t, Vec3::Y * 5.72, 0.18, 0.17, 6);
        b.f(LIGHT).mask(GLOD).kon(post(5.06), 0.33, 0.27, 0.13, 6);
        if near {
            for face in [-1., 1.] {
                let x = Vec3::X * face;
                b.f(GILT)
                    .mask(BRONS)
                    .ror(a + x * 0.354, m + x * 0.27, 0.054, 0.05, 5)
                    .ror(m + x * 0.27, t + x * 0.22, 0.05, 0.045, 5);
                let top = post(4.16) + x * 0.409;
                let tip = post(1.37) + x * 0.49;
                let edge = Vec3::Z * 0.23;
                b.f(0xffffff)
                    .mask(TYG)
                    .duk(top - edge, top + edge, tip + edge, tip - edge);
                b.f(GILT).mask(BRONS).duk(
                    tip - edge,
                    tip + edge,
                    tip - Vec3::Y * 0.3,
                    tip - edge - Vec3::Y * 0.1,
                );
                for i in 0..3 {
                    let p = post(2.3 + i as f32 * 0.28) + x * 0.53;
                    b.f(LIGHT)
                        .mask(GLOD)
                        .lada(p, 0.024, 0.039, 0.16 - i as f32 * 0.035);
                }
            }
        }
    }

    // The bright lip reads from both approaches. Keep the clapper overhead.
    let up = Vec3::Y;
    b.f(SHALE).kon(up * 5.27, 0.095, 0.095, 0.5, 6);
    b.f(COPPER)
        .mask(BRONS)
        .kon(up * 4.37, 0.56, 0.35, 0.45, 10)
        .kon(up * 4.82, 0.35, 0.26, 0.36, 10)
        .kon(up * 5.18, 0.26, 0.09, 0.14, 10);
    b.f(GILT).mask(BRONS).kon(up * 4.31, 0.63, 0.58, 0.12, 10);
    b.f(LIGHT).mask(GLOD).kon(up * 4.27, 0.63, 0.63, 0.055, 10);
    b.f(SHALE).kon(up * 4.01, 0.07, 0.07, 0.27, 5);
    b.f(GILT)
        .mask(BRONS)
        .klot(up * 4.01, Vec3::splat(0.14), 1, 0.);
}

#[cfg(test)]
mod tests {
    use karna::varld::Objekt;
    #[test]
    fn bell_gate_preserves_a_clear_view_beneath_the_bell() {
        for detail in 0..=1 {
            let n = super::super::objekt(Objekt::Port, detail);
            assert!(n.p.len() > 300 && n.p.len() < 3600);
            assert!(n.n.iter().all(|v| v.is_finite() && v.is_normalized()));
            for tri in n.p.chunks_exact(3) {
                assert!(
                    tri.iter().all(|v| v.y > 3.8)
                        || tri.iter().all(|v| v.z < -1.75)
                        || tri.iter().all(|v| v.z > 1.75),
                    "{tri:?}"
                );
            }
        }
    }
}
