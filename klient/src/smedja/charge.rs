//! A projectile is aimed on release. Show pressure gathering around the
//! launch height without drawing a false path towards an obsolete target.
use super::{B, GLOD, Nat, TAU, Vec3, vec3};
use karna::data::Sort;

const CORONA: u32 = 970;
const CINDER: u32 = 971;
const RIME: u32 = 972;

pub(super) fn mesh(key: u32) -> Option<Nat> {
    let (outer, core) = match key {
        CORONA => (0x9942ee, 0xeeedff),
        CINDER => (0xef4421, 0xffe48a),
        RIME => (0x218cb2, 0xcaffff),
        _ => return None,
    };
    let mut b = B::ny();
    let pin = vec3(0., 0., 0.12);
    // Opposed points close around a luminous seed. No direction is singled out.
    for side in [-1., 1.] {
        let start = vec3(-0.09 * side, side * 0.68, -0.16);
        let turn = vec3(0.08 * side, side * 0.31, 0.07);
        b.f(outer).mask(GLOD).ror(start, turn, 0.018, 0.095, 5);
        b.f(core).mask(GLOD).ror(turn, pin, 0.095, 0.008, 5);
    }
    b.f(core).mask(GLOD).klot(pin, Vec3::splat(0.127), 0, 0.);
    Some(b.nat)
}

pub(super) fn emit(
    sort: Sort,
    origin: Vec3,
    progress: f32,
    mut place: impl FnMut(u32, Vec3, f32, f32),
) {
    let (key, count) = match sort {
        Sort::Gnistmodern => (CORONA, 7),
        Sort::Glodfodd => (CINDER, 5),
        Sort::Urandan => (RIME, 10),
        _ => return,
    };
    let d = sort.def();
    let centre = origin + Vec3::Y * d.h * 0.75;
    let t = progress.clamp(0., 1.);
    let size = (d.r / 2.6).sqrt() * (0.62 + 0.38 * t);
    for i in 0..count {
        let yaw = TAU * i as f32 / count as f32;
        let radius = d.r + (0.32 + (1. - t) * 0.72) * size;
        place(
            key,
            centre + vec3(yaw.sin(), 0., yaw.cos()) * radius,
            yaw,
            size,
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::data::Form;
    #[test]
    fn charge_closes_in_at_release_height_without_aiming_a_lane() {
        for sort in [Sort::Gnistmodern, Sort::Glodfodd, Sort::Urandan] {
            let origin = vec3(-4., 0.5, 20.);
            let d = sort.def();
            let shot = d
                .attacker
                .iter()
                .find(|a| matches!(a.form, Form::Skott { .. }))
                .unwrap();
            let mut last = f32::INFINITY;
            for step in 0..=10 {
                let progress = step as f32 / 10.;
                let mut floor = vec![];
                crate::warning::project((shot.form, origin, 0., progress), &mut floor);
                assert!(floor.is_empty());
                let mut radius = 0.;
                let mut triangles = 0;
                let mut centre = Vec3::ZERO;
                emit(sort, origin, progress, |key, p, yaw, scale| {
                    let middle = origin + Vec3::Y * d.h * 0.75;
                    assert!((p.y - middle.y).abs() < 1e-5);
                    centre += p - middle;
                    radius = p.distance(middle);
                    let n = super::super::nat(key).unwrap();
                    triangles += n.p.len() / 3;
                    for v in n.p {
                        let spot = p + crate::bygg::M4::ry(yaw).v(v) * scale;
                        assert!((spot - origin).with_y(0.).length() > d.r);
                    }
                });
                assert!(triangles > 0 && triangles <= 1400);
                assert!(centre.length() < 0.0001 && radius < last);
                last = radius;
            }
        }
    }
}
