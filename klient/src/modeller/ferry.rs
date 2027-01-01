//! The port ferries: a square deck on four floats, a landing stage in two-metre
//! lengths and the cloth rotor that turns the chain drum.
use crate::bygg::{B, GLOD, Nat, TYG};
use karna::varld::ferry::{DECK, HALF, STAGE};
use karna::vec3;
use std::f32::consts::TAU;

pub const MAST: f32 = 4.6;
/// Metres of stage in one piece.
pub const PIECE: f32 = 2.;

pub fn raft() -> Nat {
    let mut b = B::ny();
    for s in [-1., 1.] {
        for k in [-1., 1.] {
            b.f(0x6b4633).ror(vec3(s * (HALF - 0.1), 0.05, k * 1.9), vec3(s * 0.15, 0.05, k * 1.9), 0.52, 0.52, 9);
            b.f(0x3f3a44).ror(vec3(s * 1.5, 0.05, k * 1.9), vec3(s * 1.65, 0.05, k * 1.9), 0.55, 0.55, 9);
        }
        b.f(0x573b33).lada(vec3(s * 2.4, DECK - 0.2, 0.), 0.13, 0.09, HALF);
        // A kerb fore and aft. The stage lies along either side.
        b.f(0xa96742).lada(vec3(s * (HALF - 0.09), DECK + 0.07, 0.), 0.09, 0.07, HALF);
    }
    for k in 0..16 {
        let z = (k as f32 + 0.5) * HALF / 8. - HALF;
        b.f([0xa96742, 0xba8454, 0xb5774a, 0x985e3f][k % 4]).lada(vec3(0., DECK - 0.055, z), HALF, 0.055, HALF / 16. - 0.012);
    }
    // Drum and chain, with the lantern a passenger steers by at night.
    b.f(0x463537).ror(vec3(0., DECK, 0.), vec3(0., DECK + 0.95, 0.), 0.42, 0.42, 12);
    for y in [0.2, 0.45, 0.7] { b.f(0x8b8791).ror(vec3(0., DECK + y, 0.), vec3(0., DECK + y + 0.07, 0.), 0.47, 0.47, 12); }
    b.f(0x65443a).ror(vec3(0., DECK + 0.95, 0.), vec3(0., DECK + MAST, 0.), 0.1, 0.07, 6);
    for s in [-1., 1.] { b.f(0x8b8791).ror(vec3(s * 0.4, DECK + 0.45, 0.), vec3(s * (HALF + 1.4), -0.9, 0.), 0.045, 0.045, 4); }
    b.f(0xd19c52).kon(vec3(0., DECK + MAST, 0.), 0.2, 0.05, 0.16, 6);
    b.f(0xffc66b).mask(GLOD).klot(vec3(0., DECK + MAST - 0.16, 0.), vec3(0.14, 0.18, 0.14), 0, 0.);
    b.nat
}
/// Three curved sails around the mast. The client turns them.
pub fn rotor() -> Nat {
    let mut b = B::ny();
    let rim = |a: f32, r: f32, y: f32| vec3(a.sin() * r, DECK + y, a.cos() * r);
    for k in 0..3 {
        let a = TAU * k as f32 / 3.;
        for y in [1.95, MAST - 0.5] { b.f(0x65443a).ror(rim(a, 0.05, y), rim(a, 1.45, y), 0.045, 0.03, 4); }
        for (i, tint) in [0xe7d3a8, 0xc96a49, 0xe7d3a8].into_iter().enumerate() {
            let at = |j: usize, y: f32| { let t = j as f32 / 3.; rim(a + 0.7 * (t * std::f32::consts::PI).sin(), 0.2 + 1.2 * t, y) };
            b.f(tint).mask(TYG).duk(at(i, 1.95), at(i + 1, 1.95), at(i + 1, MAST - 0.5), at(i, MAST - 0.5));
        }
    }
    b.nat
}
pub fn stage() -> Nat {
    let mut b = B::ny();
    for k in 0..6 {
        let x = (k as f32 + 0.5) * PIECE / 6. - PIECE * 0.5;
        b.f([0x94735a, 0xa98362, 0x8c6a52][k % 3]).lada(vec3(x, DECK - 0.05, 0.), PIECE / 12. - 0.012, 0.05, STAGE);
    }
    for s in [-1., 1.] {
        b.f(0x573b33).lada(vec3(0., DECK - 0.2, s * (STAGE - 0.2)), PIECE * 0.5, 0.1, 0.09);
        b.f(0x4a3a38).ror(vec3(0., -3.4, s * (STAGE - 0.2)), vec3(0., DECK + 0.28, s * (STAGE - 0.05)), 0.14, 0.12, 6);
    }
    b.nat
}
