//! Seized lift pump. Keep the open drive wheel legible across the flooded yard.
//! Dimensions from design/veyr-models/inkwell.sculta, Godot Y up.
use crate::bygg::{B, GLOD};
use crate::kit::BRONS;
use karna::{vec3, Vec3};
use std::f32::consts::TAU;

pub(crate) const STYLE: u8 = 38;
const BRASS: u32 = 0xd89044;
const GREEN: u32 = 0x397d75;
const IRON: u32 = 0x3c3942;
const OPAL: u32 = 0x86efd7;

pub(super) fn build(b: &mut B, near: bool) {
    let n = if near { 12 } else { 8 };
    b.f(0x454954).kon(-Vec3::Y * 0.52, 2.12, 2.12, 1.20, n);
    b.f(0x9a5033).kon(Vec3::Y * 0.68, 1.47, 1.47, 2.25, n);
    b.f(GREEN)
        .mask(BRONS)
        .kon(Vec3::Y * 0.68, 1.65, 1.65, 0.18, n);
    b.f(BRASS)
        .mask(BRONS)
        .kon(Vec3::Y * 2.18, 1.62, 1.62, 0.18, n)
        .kon(Vec3::Y * 2.93, 1.72, 1.72, 0.24, n);
    let centre = Vec3::Y * 5.63;
    for side in [-1., 1.] {
        b.f(GREEN)
            .mask(BRONS)
            .lada(vec3(0., 4.585, side * 0.68), 0.34, 1.415, 0.17);
        b.f(OPAL).mask(GLOD).ror(
            centre + Vec3::Z * side * 1.1,
            centre + Vec3::Z * side * 1.2,
            0.31,
            0.31,
            8,
        );
    }
    b.f(IRON).ror(
        centre - Vec3::Z * 1.1,
        centre + Vec3::Z * 1.1,
        0.22,
        0.22,
        n,
    );
    b.f(BRASS).mask(BRONS).hjul(centre, 1.91, 0.33, 0.17, n * 2);
    for j in 0..6 {
        let a = TAU * j as f32 / 6.;
        let direction = vec3(a.sin(), a.cos(), 0.);
        b.f(BRASS).mask(BRONS).ror(
            centre,
            centre + direction * 1.69,
            0.13,
            0.08,
            if near { 5 } else { 4 },
        );
        if near {
            let pin = centre + direction * 1.74;
            b.f(GREEN)
                .mask(BRONS)
                .ror(pin - Vec3::Z * 0.21, pin + Vec3::Z * 0.21, 0.085, 0.085, 6);
            let rib = vec3(a.cos(), 0., a.sin()) * 1.45;
            b.f(IRON).kon(rib + Vec3::Y * 0.86, 0.09, 0.09, 2.07, 6);
        }
    }
}

#[test]
fn the_drive_wheel_keeps_its_open_profile_at_both_distances() {
    for near in [false, true] {
        let m = super::objekt(karna::varld::Objekt::Torn, STYLE as u32 + near as u32);
        let triangles = m.p.len() / 3;
        assert!(
            triangles <= if near { 1000 } else { 520 },
            "near={near} triangles={triangles}"
        );
        assert!(m.p.iter().all(|p| p.x.hypot(p.z) < 2.13 && p.y < 7.55));
        assert!(m.p.iter().any(|p| p.y > 7.5));
        assert!(m.uv.iter().any(|uv| uv[1] == GLOD));
        assert!(m.n.iter().all(|v| v.is_normalized()));
    }
}
