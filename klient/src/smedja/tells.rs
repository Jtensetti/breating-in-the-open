//! Skeld's brittle ice and the heaving strata beneath it. The shapes grow
//! with the reported wind-up. The floor and projectile paths are drawn elsewhere.
use super::{B, GLOD, Nat, TAU, Vec3, vec3};
use karna::data::{Form, Sort};

const FLOE: u32 = 960;
const NEEDLES: u32 = 961;
const SHELF: u32 = 962;
const RIB: u32 = 963;

// A fracture picks out one edge in white. Leave the opposite face dark
// against the snow and keep the off-centre peak visible in silhouette.
fn shard(b: &mut B, foot: Vec3, half: Vec3, peak: Vec3) {
    let rim = [Vec3::Z, Vec3::X, Vec3::NEG_Z, Vec3::NEG_X].map(|v| foot + v * half);
    for (i, colour) in [0x438ab1, 0x254872, 0xa2e9fa, 0xe9ffff]
        .into_iter()
        .enumerate()
    {
        let next = (i + 1) % 4;
        b.f(colour);
        if i == 3 {
            b.mask(GLOD);
        }
        b.tri(rim[i], rim[next], peak);
        b.f(0x254872).tri(foot, rim[next], rim[i]);
    }
}

// One continuous stone section with a pale seam exposed between layers.
// The broad sides face the colossus and the edge of the arena.
fn strata(b: &mut B, sections: &[(f32, f32, f32, f32, u32)]) {
    let mut previous = [Vec3::ZERO; 4];
    for (i, &(y, z, width, depth, colour)) in sections.iter().enumerate() {
        let row = [
            vec3(-width, y, z + depth),
            vec3(width, y, z + depth),
            vec3(width, y, z - depth),
            vec3(-width, y, z - depth),
        ];
        b.f(colour);
        if i == 0 {
            b.fyr(row[3], row[2], row[1], row[0]);
        } else {
            if colour == SEAM {
                b.mask(GLOD);
            }
            for j in 0..4 {
                let next = (j + 1) % 4;
                b.fyr(previous[j], previous[next], row[next], row[j]);
            }
        }
        previous = row;
    }
    b.f(0xd3df99)
        .fyr(previous[0], previous[1], previous[2], previous[3]);
}

const SEAM: u32 = 0xffc867;

pub(super) fn mesh(key: u32) -> Option<Nat> {
    let mut b = B::ny();
    match key {
        FLOE => {
            shard(
                &mut b,
                Vec3::ZERO,
                vec3(0.52, 0., 0.19),
                vec3(0.23, 0.7, 0.09),
            );
            shard(
                &mut b,
                vec3(-0.49, 0., 0.),
                vec3(0.27, 0., 0.13),
                vec3(-0.72, 0.39, -0.02),
            );
            shard(
                &mut b,
                vec3(0.57, 0., 0.),
                vec3(0.24, 0., 0.11),
                vec3(0.84, 0.26, 0.13),
            );
        }
        NEEDLES => {
            shard(
                &mut b,
                Vec3::ZERO,
                vec3(0.19, 0., 0.37),
                vec3(0.02, 3.5, 0.57),
            );
            shard(
                &mut b,
                vec3(-0.13, 0., -0.17),
                vec3(0.12, 0., 0.29),
                vec3(-0.32, 2.51, -0.49),
            );
            shard(
                &mut b,
                vec3(0.18, 0., 0.11),
                vec3(0.12, 0., 0.24),
                vec3(0.27, 1.27, 0.4),
            );
        }
        SHELF => strata(
            &mut b,
            &[
                (0., -0.11, 0.98, 0.30, 0x453747),
                (0.32, -0.05, 0.95, 0.24, 0x775765),
                (0.46, 0., 0.94, 0.25, SEAM),
                (0.70, 0.09, 0.82, 0.20, 0x62545c),
            ],
        ),
        RIB => strata(
            &mut b,
            &[
                (0., 0., 0.21, 0.36, 0x493844),
                (0.64, -0.20, 0.19, 0.32, 0x624858),
                (0.81, -0.24, 0.20, 0.32, SEAM),
                (1.72, -0.35, 0.16, 0.29, 0x88666a),
                (2.47, -0.17, 0.14, 0.25, 0x64545b),
                (2.65, -0.07, 0.15, 0.25, SEAM),
                (3.15, 0.43, 0.10, 0.15, 0x88705d),
                (3.50, 0.97, 0.04, 0.06, 0xd3df99),
            ],
        ),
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
    let (low, high, outside) = match sort {
        Sort::Isfadern => (FLOE, NEEDLES, 28),
        Sort::Urandan => (SHELF, RIB, 36),
        _ => return,
    };
    let (reach, half) = crate::warning_shape(form);
    let scale = 0.64 + 0.36 * progress.clamp(0., 1.);
    let at = |a: f32, radius: f32| origin + vec3(a.sin(), 0., a.cos()) * radius;
    match form {
        Form::Ring { .. } => {
            // A second broken circle keeps a low cue visible to close fighters.
            for (radius, count) in [(sort.def().r + 1.35, 10), (reach - 0.42, outside)] {
                for i in 0..count {
                    let a = TAU * i as f32 / count as f32;
                    place(low, at(a, radius), a, scale);
                }
            }
        }
        Form::Kon { .. } => {
            // Keep the centre open and leave room for the tip as it sweeps forward.
            let near = sort.def().r + 1.;
            let far = reach - 1.15;
            for side in [-1., 1.] {
                let a = yaw + side * (half - 0.115);
                for i in 0..5 {
                    let radius = near + (far - near) * i as f32 / 4.;
                    place(high, at(a, radius), a, scale);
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
    fn raid_silhouettes_track_the_real_damage_volume() {
        let origin = vec3(48., 0., 46.);
        let body = Sort::Spelare.def().r;
        for sort in [Sort::Isfadern, Sort::Urandan] {
            for attack in sort.def().attacker {
                let form = attack.form;
                let height = match form {
                    Form::Ring { .. } => 0.7,
                    Form::Kon { .. } => 3.5,
                    _ => {
                        emit(sort, form, origin, 0., 1., |_, _, _, _| {
                            panic!("extra projectile cue")
                        });
                        continue;
                    }
                };
                for yaw in [-3.11, -0.2, 1.77] {
                    let mut last = 0.;
                    for progress in [0., 0.5, 1.] {
                        let mut top = 0.0_f32;
                        let mut triangles = 0;
                        emit(
                            sort,
                            form,
                            origin,
                            yaw,
                            progress,
                            |key, pos, angle, scale| {
                                let n = mesh(key).unwrap();
                                let basis = M4::ry(angle);
                                triangles += n.p.len() / 3;
                                for point in n.p {
                                    let p = pos + basis.v(point) * scale;
                                    let foot = vec3(p.x, origin.y, p.z);
                                    assert!(foot.distance(origin) >= sort.def().r + 0.3);
                                    assert!(
                                        i_form(form, origin, yaw, foot, body),
                                        "{sort:?} {form:?} {p}"
                                    );
                                    assert!(p.y >= origin.y);
                                    top = top.max(p.y - origin.y);
                                }
                            },
                        );
                        assert!((1..=2000).contains(&triangles));
                        assert!((top - height * (0.64 + 0.36 * progress)).abs() < 0.0001);
                        assert!(top > last);
                        last = top;
                    }
                    let target = origin + vec3(yaw.sin(), 0., yaw.cos()) * 7.;
                    for (dy, hit) in [(-0.01, true), (0.01, false)] {
                        assert_eq!(
                            i_form(form, origin, yaw, target + Vec3::Y * (last + dy), body),
                            hit
                        );
                    }
                }
            }
        }
    }
}
