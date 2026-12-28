//! Limewash, repaired masonry and the lantern gallery.
//! The thin courses follow the taper of the wall, including the panes.
use super::{B, BRONS, CEILING, EK, FRAC_PI_2, GLOD, GULD, KALK, M4, Objekt, TAU, Vec3, vec3};

/// Low relief in the plaster, with the older bricks showing through.
pub(super) fn bay(b: &mut B, sort: Objekt, width: f32, z: f32, yaw: f32, wood: u32) {
    let patch = match sort {
        Objekt::Smedja => [0x966d5c, 0xa27b67],
        Objekt::Stall => [0xbb8254, 0xc58a5d],
        _ => [0xd4ac84, 0xe6bf94],
    };
    let side = if yaw.sin() < -0.01 { 1. } else { -1. };
    let x = (width - 0.1) * side;
    for (i, (dx, y, w)) in [
        (0.19, 0.54, 0.17),
        (0.14, 0.71, 0.12),
        (0.45, 0.71, 0.14),
        (0.33, 0.86, 0.11),
    ]
    .into_iter()
    .enumerate()
    {
        let c = vec3(x - side * dx, y, z + 0.009);
        let u = Vec3::X * w;
        let v = Vec3::Y * 0.069;
        b.f(patch[i % 2])
            .fyr(c - u - v, c + u - v, c + u + v, c - u * 0.9 + v);
    }
    // A knee brace under each wall plate, clear of the doorway.
    // The post, wall and ceiling conceal the other three faces.
    for sign in [1., -1.] {
        if sign < 0. && width <= 0.9 {
            continue;
        }
        let x = (width - 0.055) * sign;
        let a = vec3(x, 2.04, z + 0.087);
        let c = vec3(x - sign * 0.6, CEILING, z + 0.087);
        let d = vec3(x - sign * 0.38, CEILING, z + 0.087);
        let e = vec3(x, 2.24, z + 0.087);
        let inset = Vec3::Z * 0.11;
        b.f(wood);
        let (a, c, d, e) = if sign > 0. {
            (a, e, d, c)
        } else {
            (e, a, c, d)
        };
        b.fyr(a, c, d, e);
        b.f(EK).fyr(c, c - inset, d - inset, d);
        b.f(wood).fyr(e, e - inset, a - inset, a);
    }
    // Only the warm side of a home carries a flowering creeper. A few
    // folded leaves and bells hang over the lime, below the eaves.
    if sort != Objekt::Hydda || yaw.cos() < 0.4 {
        return;
    }
    for k in 0..3 {
        for j in 0..[4, 6, 3][k] {
            let t = (k * 13 + j * 9) as f32;
            let c = vec3(
                (k as f32 - 1.) * 0.27 + t.cos() * 0.06,
                2.64 - j as f32 * 0.132,
                z + 0.12 + 0.055 * t.sin(),
            );
            let tip = c + vec3(t.sin() * 0.14, -0.23, 0.047);
            let across = Vec3::X * 0.14;
            let fold = c - Vec3::Z * 0.057;
            let col = if (k + j) % 3 == 2 {
                [0xc73c2b, 0xf56832]
            } else {
                [0x687731, 0xb5ab38]
            };
            b.f(col[0]).tri(c - across, tip, fold);
            b.f(col[1]).tri(fold, tip, c + across);
        }
    }
}

fn lancet(b: &mut B, near: bool) {
    // All four windows sit on flat faces of the twelve-sided drum.
    let p = |x, y, d| vec3(x, y, 1.832 - (y - 2.92) * 0.154 + d);
    let arch = |b: &mut B, w: f32, y: f32, top: f32, d: f32| {
        let a = p(-w, top - 0.32, d);
        let m = p(0., top, d);
        let c = p(w, top - 0.32, d);
        b.fyr(p(-w, y, d), p(w, y, d), c, a);
        b.tri(a, c, m);
        b.tri(a, m, p(-w * 0.68, top - 0.12, d));
        b.tri(m, c, p(w * 0.68, top - 0.12, d));
    };
    arch(b.f(0x9b6946), 0.418, 3.3, 4.76, 0.025);
    arch(b.f(0x432c2e), 0.33, 3.34, 4.65, 0.041);
    if !near {
        return;
    }
    // Copper tracery divides a cool sky reflection from the amber light.
    for sign in [-1., 1.] {
        let x = 0.15 * sign;
        let w = 0.094;
        b.f(0x507279).fyr(
            p(x - w, 3.42, 0.06),
            p(x + w, 3.42, 0.06),
            p(x + w, 4.28, 0.06),
            p(x - w, 4.28, 0.06),
        );
        b.f(0xe4a04a).mask(GLOD).fyr(
            p(x - w, 3.83, 0.076),
            p(x + w, 3.83, 0.076),
            p(x + w, 4.17, 0.076),
            p(x - w, 4.17, 0.076),
        );
        b.f(GULD)
            .mask(BRONS)
            .tri(p(x - w, 4.28, 0.06), p(x + w, 4.28, 0.06), p(x, 4.43, 0.06));
    }
    b.f(0xbd8154)
        .tapp(vec3(0., 3.2, 1.78), (0.34, 0.075), (0.505, 0.167), 0.13);
    b.f(0xf4ca80).lada(vec3(0., 3.345, 1.78), 0.52, 0.033, 0.17);
}

/// Short, connected courses. No buried end caps between bands.
pub(super) fn tower(b: &mut B, near: bool) {
    let base = (1.91, CEILING + 0.16);
    let mut last = base;
    let mut course = |radius: f32, y: f32, colour: u32| {
        let point = |k: usize, (r, y): (f32, f32)| {
            let a = (k as f32 - 0.5) * TAU / 12.;
            vec3(a.sin() * r, y, a.cos() * r)
        };
        let next = (radius, y);
        for k in 0..12 {
            b.f(colour);
            if colour == GULD {
                b.mask(BRONS);
            }
            b.fyr(
                point(k, last),
                point(k + 1, last),
                point(k + 1, next),
                point(k, next),
            );
        }
        last = next;
    };
    if near {
        course(1.95, 3.04, 0xbb7449);
        course(1.89, 3.09, 0xf4c26c);
    }
    course(1.60, 4.84, KALK);
    if near {
        course(1.74, 4.87, EK);
        course(1.76, 4.98, 0xcd6a39);
    }
    course(2.14, 5.41, 0xa5382b);
    course(2.18, 5.54, GULD);
    // The decagonal timber deck fits just inside the twelve-sided lip.
    course(1.97, 5.555, GULD);
    for j in 0..4 {
        b.med(M4::ry(j as f32 * FRAC_PI_2), |b| {
            lancet(b, near);
            if near {
                for s in [-1., 1.] {
                    b.med(M4::ry(s * TAU / 12.), |b| {
                        b.f(EK)
                            .ror(vec3(0., 4.51, 1.54), vec3(0., 5.36, 2.035), 0.085, 0.114, 4);
                        b.f(GULD)
                            .mask(BRONS)
                            .lada(vec3(0., 5.37, 2.045), 0.12, 0.061, 0.11);
                    });
                }
            }
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exterior_detail_is_bounded_at_both_distances() {
        for sort in [Objekt::Hydda, Objekt::Smedja, Objekt::Stall, Objekt::Torn] {
            for (detail, limit) in [(2, 1150), (3, 3600)] {
                let mesh = crate::modeller::objekt(sort, detail);
                let triangles = mesh.p.len() / 3;
                eprintln!("{sort:?} LOD {detail}: {triangles} triangles");
                assert!(triangles <= limit);
                assert!(mesh.n.iter().all(|n| n.is_normalized()));
            }
        }
    }
}
