//! Cairnfall's inns reuse shuttered hulls above the door and folded ferry
//! canvas under the eaves. Both distances keep the broken toll-ring.
use crate::bygg::B;
use crate::kit::BRONS;
use karna::{varld::Objekt, vec3};
use std::f32::consts::TAU;

pub(crate) const STYLE: u8 = 36;
const OAK: u32 = 0x603829;
const COPPER: u32 = 0xe9a954;

pub(super) fn ridge(b: &mut B, sort: Objekt, near: bool) {
    let clays = match sort {
        Objekt::Smedja => [0x5e4d58, 0x7f6260, 0x463744],
        Objekt::Stall => [0x436962, 0x38766e, 0x2d544e],
        _ => [0xa43e2d, 0xcc5439, 0x933b2f],
    };
    // Broken courses of clay run around the old keel. Eaves sit above the
    // head and the central cap still matches the shared solid roof.
    let segments = if near { 24 } else { 12 };
    for (row, (r, y, top, end)) in [
        (2.76, 2.75, 1.84, 3.04),
        (1.92, 3.01, 1.02, 3.23),
        (1.10, 3.20, 0.49, 3.34),
    ]
    .into_iter()
    .enumerate()
    {
        let point = |j: usize, radius: f32, height: f32| {
            let angle = j as f32 * TAU / segments as f32;
            vec3(angle.sin() * radius, height, angle.cos() * radius)
        };
        for j in 0..segments {
            let l = point(j, r, y);
            let r = point(j + 1, r, y);
            let u = point(j, top, end);
            let v = point(j + 1, top, end);
            b.f(clays[(j + row * 2) % 3]).duk(l, r, v, u);
            if near {
                let edge = |p| p - vec3(0., 0.055, 0.);
                b.f(clays[2]).duk(l, r, edge(r), edge(l));
                if j % 4 == 0 {
                    b.f(COPPER).mask(BRONS).ror(l, u, 0.026, 0.022, 4);
                }
            }
        }
    }
    b.f(OAK).lada(vec3(0., 3.31, 0.), 0.53, 0.09, 0.53);
    // Four stitched cloth panels shelter the open threshold.
    for j in 0..4 {
        let q = |i: i32, out: bool| {
            let x = -1.35 + i as f32 * 0.675;
            let sag = if i % 2 == 0 { 0. } else { 0.055 };
            if out {
                vec3(x, 2.60 - sag, 2.92)
            } else {
                vec3(x, 2.82, 2.02)
            }
        };
        b.f(if j % 2 == 0 { 0xe7be82 } else { clays[1] }).duk(
            q(j, false),
            q(j + 1, false),
            q(j + 1, true),
            q(j, true),
        );
    }
    for sign in [-1., 1.] {
        let x = 1.28 * sign;
        b.f(OAK)
            .ror(vec3(x, 2.09, 2.04), vec3(x, 2.61, 2.90), 0.053, 0.04, 5);
    }
    // A cut in each toll-ring shows how the ferrymen freed the cable.
    let eye = |i: i32| {
        let a = TAU * (i as f32 + 0.5) / 12.;
        vec3(1.37 + a.sin() * 0.22, 1.76 + a.cos() * 0.22, 2.36)
    };
    b.f(OAK).lada(vec3(1.37, 2.05, 2.16), 0.04, 0.04, 0.26);
    for j in 0..11 {
        b.f(COPPER)
            .mask(BRONS)
            .ror(eye(j), eye(j + 1), 0.032, 0.032, 4);
    }
    b.f(OAK)
        .ror(eye(0), vec3(1.37, 2.05, 2.36), 0.022, 0.022, 4);
    if near && sort == Objekt::Hydda {
        // The extra dry roll hangs on the wall, clear of the counter.
        for (x, c) in [(-0.88, 0xad4837), (-0.66, 0xe4bd86)] {
            b.f(c)
                .ror(vec3(x, 1.69, -1.77), vec3(x, 2.16, -1.77), 0.083, 0.09, 7);
            b.f(OAK).kon(vec3(x, 1.88, -1.77), 0.093, 0.093, 0.05, 7);
        }
    }
}

#[test]
fn old_ferry_materials_keep_the_small_house_budget() {
    for sort in [Objekt::Hydda, Objekt::Stall, Objekt::Smedja] {
        for d in [0, 1] {
            let m = super::objekt(sort, STYLE as u32 + d);
            assert!(m.p.iter().all(|p| p.is_finite() && p.y <= 3.401));
            assert!(m.n.iter().all(|n| n.is_normalized()));
            let count = m.p.len() / 3;
            eprintln!("{sort:?} detail {d} {count} triangles");
            assert!(count <= if d == 0 { 950 } else { 3400 });
        }
    }
}
