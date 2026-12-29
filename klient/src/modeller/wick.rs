//! The lone navigational light at Old Wick. Its tapered, mineral-washed
//! shaft and copper crown follow the Sculta metre-scale form study.
use crate::bygg::{B, GLOD};
use crate::kit::BRONS;
use karna::{Vec3, vec3};
use karna::varld::{Obj, Objekt};
use std::f32::consts::TAU;

pub(crate) const STYLE: u8 = 34; // After the four hometowns' 24 variants.
pub(crate) fn is_beacon(o: &Obj) -> bool {
    o.sort == Objekt::Torn && o.id & 0xffff_ff00 == 0xd700_b000
}
pub(super) fn build(b: &mut B, near: bool) {
    let n = 12;
    b.f(0x454a52).kon(Vec3::Y * -0.10, 2.14, 2.14, 0.75, n);
    b.f(0xc0ad8e).kon(Vec3::Y * 0.65, 1.88, 1.42, 5.80, n);
    b.f(0x557c70).mask(BRONS).kon(Vec3::Y * 6.45, 2.10, 2.10, 0.28, n);
    b.f(0xffc36c).mask(GLOD).kon(Vec3::Y * 6.73, 1.05, 1.05, 1.75, n);
    b.f(0x557c70).mask(BRONS).kon(Vec3::Y * 8.48, 1.36, 0.37, 0.52, n);
    let point = |j: usize, radius: f32, y: f32| {
        let a = TAU * j as f32 / n as f32;
        vec3(a.cos()*radius,y,a.sin()*radius)
    };
    for j in (0..n).step_by(if near { 1 } else { 2 }) {
        b.f(0x38625c).mask(BRONS).ror(point(j,1.08,6.73),point(j,1.08,8.48),0.065,0.065,4);
        if near {
            // Low copper railing and alternating seams around the crown.
            b.f(0x52766d).mask(BRONS).ror(point(j,1.98,6.73),point(j,1.98,7.36),0.035,0.035,4)
                .ror(point(j,1.98,7.36),point(j+1,1.98,7.36),0.045,0.045,4);
        }
    }
    // Stone lintel marks the locked service entrance, not an enterable room.
    b.f(0x493b32).lada(vec3(0.,1.24,1.73),0.48,0.89,0.09);
    b.f(0x886f57).lada(vec3(0.,2.15,1.72),0.62,0.13,0.16);
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn form_stays_inside_tower_collision_and_keeps_emissive_crown() {
        for near in [false,true] {
            let mut b=B::ny(); build(&mut b,near);
            let m=b.nat;
            assert!(m.p.iter().all(|p| p.x.hypot(p.z)<=2.2 && p.y>=-0.11 && p.y<=9.01));
            assert!(m.p.len()/3<1200);
            assert!(m.p.iter().any(|p| p.y>8.9));
            assert!(m.uv.iter().any(|uv| uv[1]==GLOD));
        }
    }
}
