//! The abandoned millrace divides the upper workers' court from the
//! old settling yard. Both ends return to the original lamp road.
use super::{Objekt::*, Piece, PORTS, Vec2, vec2};
use crate::brus::{lerp, mjuk};
use crate::varld::segavst;

pub const RIM: [Vec2; 11] = [
    vec2(0., -52.),
    vec2(20., -59.),
    vec2(44., -64.),
    vec2(69., -56.),
    vec2(91., -36.),
    vec2(96., -5.),
    vec2(90., 24.),
    vec2(68., 53.),
    vec2(39., 63.),
    vec2(17., 59.),
    vec2(0., 52.),
];
pub const RACE: [Vec2; 7] = [
    vec2(44., -64.),
    vec2(42., -43.),
    vec2(47., -24.),
    vec2(54., -3.),
    vec2(55., 18.),
    vec2(49., 39.),
    vec2(39., 63.),
];

pub(super) const WORKS: &[Piece] = &[
    (Mur, 28., -43., 1.3),
    (Mur, 29., -36., 1.3),
    (Mur, 28., -29., 1.2),
    (Sten, 34., -37., 1.4),
    (Obelisk, 33., -48., 1.4),
    (Lager, 26., -18., 1.1),
    (Dod, 32., -7., 1.25),
    (Glodlok, 30., 3., 1.3),
    (Kristall, 32., 14., 1.2),
    (Svamptrad, 24., 35., 3.8),
    (Sten, 26., 47., 1.4),
    (Hydda, 72., -30., 1.05),
    (Lager, 74., -17., 1.),
    (Glodlok, 78., -4., 1.4),
    (Stall, 76., 10., 1.1),
    (Sten, 73., 24., 1.4),
    (Glodlok, 67., 33., 1.2),
    (Kristall, 69., 11., 1.3),
    (Obelisk, 105., -44., 1.7),
    (Obelisk, 111., -34., 1.4),
    (Svamptrad, 110., -10., 3.4),
    (Svamptrad, 108., 21., 4.),
    (Sten, 100., 39., 2.1),
    (Glodlok, 87., 52., 1.2),
    (Glodlok, 54., 75., 1.1),
    (Mur, 46., 77., 1.3),
    (Mur, 38., 78., 1.2),
];

pub fn position(q: Vec2) -> Vec2 {
    let site = &super::deep_sites()[3];
    vec2(site.landmark.x, site.landmark.z) + site.direction.perp() * q.x + site.direction * q.y
}

fn local(p: Vec2) -> Option<Vec2> {
    let q = super::local(p, PORTS[3]);
    ((0. ..124.).contains(&q.x) && (-82. ..88.).contains(&q.y)).then_some(q)
}

fn distance(q: Vec2, route: &[Vec2]) -> f32 {
    route.windows(2).map(|w| segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
pub(super) fn trail(q: Vec2) -> f32 {
    distance(q, &RIM).min(distance(q, &RACE))
}

pub fn in_yard(p: Vec2) -> bool {
    local(p).is_some_and(|q| trail(q) < 22.)
}
pub(super) fn cleared(p: Vec2) -> bool {
    local(p).is_some_and(|q| trail(q) < 8.)
}

pub(super) fn grade(p: Vec2, ground: f32, base: f32) -> f32 {
    let Some(q) = local(p) else { return ground };
    // Two distinct levels, joined by long inclines at the north and south.
    // Leave the central work lane and its original foundations alone.
    let rise = 12. * mjuk(12., 84., q.x);
    let channel = 4. * mjuk(12., 4., distance(q, &RACE))
        * mjuk(60., 35., q.y.abs());
    let blend = mjuk(25., 7., trail(q)) * mjuk(5., 18., q.x);
    lerp(ground, base + rise - channel, blend)
}
