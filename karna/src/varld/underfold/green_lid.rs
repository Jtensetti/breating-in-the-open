//! Two walking routes from the lamp road below Pillowbank. Spore pickers
//! lashed the drying racks to a ledge high enough to look across the caps.
use super::{Objekt::*, PORTS, Piece, Vec2, YTTRE, vec2};
use crate::brus::{lerp, mjuk};
use crate::varld::segavst;

pub const GLADE: [Vec2; 6] = [
    vec2(0., 35.),
    vec2(22., 47.),
    vec2(47., 58.),
    vec2(55., 35.),
    vec2(28., 22.),
    vec2(0., 15.),
];

// Follow the lifted lip around the sinkhole or stay under the canopy
// between GLADE[2] and GLADE[3].
pub const RIDGE: [Vec2; 10] = [
    GLADE[2],
    vec2(63., 82.),
    vec2(80., 96.),
    vec2(118., 83.),
    vec2(134., 59.),
    vec2(132., 39.),
    vec2(120., 19.),
    vec2(88., 14.),
    vec2(74., 22.),
    GLADE[3],
];

// Appended after the existing fourteen glade slots. The only bare snag on
// the upper path supplies Merrin's timber without cutting a living cap.
pub(super) const LEDGE: &[Piece] = &[
    (Dod, 137., 40., 1.15),
    (Lager, 126., 45., 1.),
    (Mur, 143., 51., 1.45),
    (Mur, 143., 39., 0.8),
    (Glodlok, 120., 50., 1.6),
    (Glodlok, 58., 88., 1.5),
    (Glodlok, 91., 85., 1.3),
    (Glodlok, 109., 26., 1.7),
    (Glodlok, 82., 8., 1.4),
    (Svamptrad, 76., 77., 5.2),
    (Svamptrad, 92., 56., 7.6),
    (Svamptrad, 98., 41., 4.2),
    (Svamptrad, 109., 63., 4.3),
    (Svamptrad, 69., 97., 3.4),
    (Svamptrad, 87., 27., 4.5),
    (Kristall, 107., 78., 1.25),
    (Kristall, 119., 8., 1.6),
    (Sten, 126., 87., 2.),
    (Sten, 132., 18., 2.8),
    (Sten, 113., 88., 1.3),
];

pub fn position(q: Vec2) -> Vec2 {
    let site = &super::deep_sites()[1];
    let origin = vec2(site.landmark.x, site.landmark.z);
    origin + site.direction.perp() * q.x + site.direction * q.y
}

// Never call deep_sites() while sampling the ground. It depends on us.
// Match the same two metre vertex used by the original glade props.
fn local(p: Vec2) -> Option<Vec2> {
    let o = YTTRE[PORTS[1]];
    if p.distance_squared(o.mitt) > 360. * 360. {
        return None;
    }
    let (_, end) = super::work_lane(PORTS[1]);
    let offset = p - (end * 0.5).round() * 2.;
    let f = (end - o.mitt).normalize();
    let q = vec2(offset.dot(f.perp()), offset.dot(f));
    ((0. ..166.).contains(&q.x) && (-18. ..126.).contains(&q.y)).then_some(q)
}

pub fn in_yard(p: Vec2) -> bool {
    local(p).is_some()
}

fn trail(q: Vec2) -> f32 {
    GLADE
        .windows(2)
        .chain(RIDGE.windows(2))
        .map(|w| segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

pub(super) fn cleared(p: Vec2) -> bool {
    local(p).is_some_and(|q| trail(q) < 7.)
}

pub(super) fn grade(p: Vec2, ground: f32, base: f32) -> f32 {
    let Some(q) = local(p) else { return ground };
    let d = trail(q);
    let lip = 4. * mjuk(0., 55., q.x) + 26. * mjuk(54., 128., q.x);
    // Keep an unbroken ramp through the old lane's shoulder, including
    // the first few metres where background terrain used to intrude.
    let blend = mjuk(28., 9., d) * mjuk(4., 10., q.x);
    lerp(ground, base + lip, blend)
}
