//! The Sparkmother's seven lights and the Emberborn's scorched seed heads.
//! The floor is shared with the other fights. These silhouettes rise from
//! inside its perimeter and leave the middle open for the party.
use super::{B, GLOD, Nat, TAU, Vec3, vec3};
use karna::data::{Form, Sort};

const LINK: u32 = 966;
const FORK: u32 = 967;
const LEFT: u32 = 968;
const RIGHT: u32 = 969;

pub(super) fn mesh(key: u32) -> Option<Nat> {
    let mut b = B::ny();
    match key {
        LINK => {
            // A mooring link in violet discharge. Keep the centre hollow
            // around the same pearl that caps each tine on her crown.
            let elbow = vec3(-0.31, 0.88, 0.12);
            let throat = vec3(0.06, 1.53, 0.);
            let crown = vec3(0., 3.19, 0.);
            b.f(0x9264ff)
                .mask(GLOD)
                .ror(Vec3::Y * 0.04, elbow, 0.09, 0.05, 4)
                .ror(elbow, throat, 0.053, 0.08, 4);
            for side in [-1., 1.] {
                let loop_edge = vec3(0.59 * side, 2.36, 0.23 * side);
                b.f(0xd58bff)
                    .mask(GLOD)
                    .ror(throat, loop_edge, 0.075, 0.044, 4)
                    .ror(loop_edge, crown, 0.046, 0.068, 4);
            }
            b.f(0xfff0ff)
                .mask(GLOD)
                .klot(Vec3::Y * 2.36, vec3(0.14, 0.23, 0.14), 0, 0.)
                .ror(crown, vec3(0.25, 4., -0.07), 0.083, 0., 4);
        }
        FORK => {
            let foot = vec3(0.16, 0.04, 0.);
            let split = vec3(-0.18, 1.07, 0.);
            b.f(0x906aff).mask(GLOD).ror(foot, split, 0.085, 0.052, 4);
            for side in [-1., 1.] {
                let kink = vec3(0.39 * side, 1.52, -0.18 * side);
                b.f(0xe5acff)
                    .mask(GLOD)
                    .ror(split, kink, 0.062, 0.045, 4)
                    .ror(
                        kink,
                        vec3(0.23 * side, 2.33 + 0.34 * side, 0.),
                        0.048,
                        0.,
                        4,
                    );
            }
        }
        LEFT | RIGHT => {
            // Two banks curl into the cleave, with the loose husks carried
            // forward. Each one faces inward on its own side of the sweep.
            let inward = if key == LEFT { 1. } else { -1. };
            let heel = vec3(0.13 * inward, 0.05, -0.21);
            let neck = vec3(0., 1.31, 0.);
            let bend = vec3(0.52 * inward, 2.75, 0.14);
            b.f(0xe94418)
                .mask(GLOD)
                .ror(heel, neck, 0.155, 0.071, 5)
                .ror(neck, bend, 0.076, 0.103, 5);
            b.f(0xffd04a)
                .mask(GLOD)
                .ror(bend, vec3(0.92 * inward, 3.5, 0.36), 0.105, 0., 5);
            for i in 0..4 {
                let t = 0.14 + i as f32 * 0.22;
                let stem = neck.lerp(bend, t);
                let lean = if i % 2 == 0 { 0.39 } else { -0.23 };
                let seed = stem + vec3(lean * inward, 0.37, 0.16);
                b.f(0xff8726).mask(GLOD).ror(stem, seed, 0.071, 0.035, 4);
                b.f(0xffec93).mask(GLOD).ror(
                    seed,
                    seed + vec3(0.09 * inward, 0.23, 0.11),
                    0.082,
                    0.,
                    5,
                );
            }
        }
        _ => return None,
    }
    Some(b.nat)
}

pub(super) fn emit(
    sort: Sort,
    form: Form,
    origin: Vec3,
    yaw: f32,
    progress: f32,
    mut place: impl FnMut(u32, Vec3, f32, f32),
) {
    let scale = 0.64 + 0.36 * progress.clamp(0., 1.);
    let (reach, half) = crate::warning_shape(form);
    let mut at = |key, angle: f32, radius: f32| {
        let p = origin + vec3(angle.sin(), 0., angle.cos()) * radius;
        place(key, p, angle, scale);
    };
    match (sort, form) {
        (Sort::Gnistmodern, Form::Cirkel { .. }) => {
            // A radial attack does not turn with the creature's gaze.
            for i in 0..7 {
                let bearing = i as f32 * TAU / 7.;
                at(LINK, bearing, reach - 0.39);
                at(FORK, bearing + TAU / 14., reach - 0.39);
            }
        }
        (Sort::Glodfodd, Form::Kon { .. }) => {
            for (key, side) in [(LEFT, -1.), (RIGHT, 1.)] {
                for fraction in [0.41, 0.57, 0.73, 0.90] {
                    at(key, yaw + side * (half - 0.075), reach * fraction);
                }
            }
        }
        _ => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::M4;
    use karna::strid::i_form;

    #[test]
    fn both_crowns_stay_within_the_hit_and_rise_to_its_height() {
        let p = vec3(-13.8, 1.6, 42.);
        let body = Sort::Spelare.def().r;
        for (sort, height, count) in [(Sort::Gnistmodern, 4., 14), (Sort::Glodfodd, 3.5, 8)] {
            let form = sort
                .def()
                .attacker
                .iter()
                .find(|a| matches!(a.form, Form::Cirkel { .. } | Form::Kon { .. }))
                .unwrap()
                .form;
            for yaw in [-2.4, 0., 1.75] {
                for progress in [0., 0.25, 0.5, 0.75, 1.] {
                    let mut top = 0.0_f32;
                    let mut triangles = 0;
                    let mut copies = 0;
                    emit(sort, form, p, yaw, progress, |key, at, angle, scale| {
                        copies += 1;
                        let n = mesh(key).unwrap();
                        let rotation = M4::ry(angle);
                        triangles += n.p.len() / 3;
                        for v in n.p {
                            let q = at + rotation.v(v) * scale;
                            assert!(q.y >= p.y);
                            assert!(vec3(q.x, p.y, q.z).distance(p) > sort.def().r + 0.2);
                            top = top.max(q.y - p.y);
                            assert!(
                                i_form(form, p, yaw, vec3(q.x, p.y, q.z), body),
                                "{sort:?} vertex {q:?} outside strike"
                            );
                        }
                    });
                    assert_eq!(copies, count);
                    assert!(triangles <= 2000);
                    assert!((top - height * (0.64 + progress * 0.36)).abs() < 0.0001);
                }
                let target = p + vec3(yaw.sin(), 0., yaw.cos()) * 4.;
                assert!(i_form(
                    form,
                    p,
                    yaw,
                    target + Vec3::Y * (height - 0.01),
                    body
                ));
                assert!(!i_form(
                    form,
                    p,
                    yaw,
                    target + Vec3::Y * (height + 0.01),
                    body
                ));
            }
        }
    }

    #[test]
    fn projectiles_and_unrelated_creatures_leave_no_crown() {
        for sort in (0..Sort::ANTAL as u8).map(Sort::fran) {
            for attack in sort.def().attacker {
                if matches!(
                    (sort, attack.form),
                    (Sort::Glodfodd, Form::Kon { .. }) | (Sort::Gnistmodern, Form::Cirkel { .. })
                ) {
                    continue;
                }
                emit(sort, attack.form, Vec3::ZERO, 0., 0.5, |_, _, _, _| {
                    panic!("{sort:?}")
                });
            }
        }
    }
}
