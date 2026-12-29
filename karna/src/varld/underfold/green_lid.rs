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

// The Crown Walk climbs past the old drying ledge into a forest of giant
// caps. The lower return meets the old ridge by a different approach.
pub const CROWN_WALK: [Vec2; 15] = [
    vec2(134., 59.),
    vec2(159., 72.),
    vec2(184., 103.),
    vec2(217., 112.),
    vec2(254., 107.),
    vec2(288., 89.),
    vec2(318., 53.),
    vec2(305., 16.),
    vec2(273., -10.),
    vec2(237., -22.),
    vec2(198., -20.),
    vec2(159., -12.),
    vec2(130., -12.),
    vec2(105., -6.),
    vec2(88., 14.),
];

// A direct road through the abandoned pickers' hamlet cuts across the loop.
pub const PICKERS_LANE: [Vec2; 5] = [
    vec2(217., 112.),
    vec2(228., 85.),
    vec2(242., 56.),
    vec2(246., 24.),
    vec2(237., -22.),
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
    // Crown Walk: low lamps, a watchtower and huge caps frame the ridge.
    (Glodlok, 166., 87., 1.3),
    (Svamptrad, 180., 124., 5.3),
    (Svamptrad, 200., 90., 6.6),
    (Svamptrad, 206., 134., 3.8),
    (Kristall, 232., 128., 1.3),
    (Glodlok, 244., 120., 1.5),
    (Svamptrad, 271., 125., 5.1),
    (Torn, 281., 111., 2.4),
    (Sten, 312., 87., 2.2),
    (Svamptrad, 296., 60., 8.2),
    (Svamptrad, 335., 60., 4.7),
    (Glodlok, 327., 28., 1.7),
    (Kristall, 322., 8., 1.8),
    (Svamptrad, 292., -7., 4.1),
    (Glodlok, 284., -25., 1.4),
    (Sten, 257., -40., 2.7),
    (Svamptrad, 224., -41., 5.4),
    (Glodlok, 211., -10., 1.2),
    (Kristall, 187., -35., 1.5),
    (Svamptrad, 165., -34., 4.5),
    (Glodlok, 141., -24., 1.2),
    (Glodlok, 109., -18., 1.2),
    (Hydda, 219., 62., 1.15),
    (Hydda, 220., 38., 1.05),
    (Lager, 231., 48., 1.),
    (Smedja, 265., 55., 1.1),
    (Stall, 268., 29., 1.1),
    (Glodlok, 257., 40., 1.5),
    (Mur, 212., 51., 1.2),
    (Mur, 274., 43., 1.1),
    (Dod, 260., 78., 1.2),
    (Kristall, 263., 7., 1.5),
    (Svamptrad, 203., 48., 5.8),
    (Svamptrad, 282., 42., 6.5),
    (Sten, 204., 24., 2.1),
    (Obelisk, 258., 88., 1.4),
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
    if p.distance_squared(o.mitt) > 540. * 540. {
        return None;
    }
    let (_, end) = super::work_lane(PORTS[1]);
    let offset = p - (end * 0.5).round() * 2.;
    let f = (end - o.mitt).normalize();
    let q = vec2(offset.dot(f.perp()), offset.dot(f));
    ((0. ..372.).contains(&q.x) && (-75. ..171.).contains(&q.y)).then_some(q)
}

pub fn in_yard(p: Vec2) -> bool {
    local(p).is_some_and(|q| {
        ((0. ..166.).contains(&q.x) && (-18. ..126.).contains(&q.y))
            || crown_distance(q) < 43.
            || q.distance(vec2(244., 49.)) < 46.
    })
}

fn crown_distance(q: Vec2) -> f32 {
    CROWN_WALK.windows(2).chain(PICKERS_LANE.windows(2))
        .map(|w| segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

fn trail(q: Vec2) -> f32 {
    GLADE
        .windows(2)
        .chain(RIDGE.windows(2))
        .map(|w| segavst(q, w[0], w[1]))
        .fold(crown_distance(q), f32::min)
}

pub(super) fn cleared(p: Vec2) -> bool {
    local(p).is_some_and(|q| trail(q) < 7. || q.distance(vec2(244., 49.)) < 38.)
}

pub(super) fn grade(p: Vec2, ground: f32, base: f32) -> f32 {
    let Some(q) = local(p) else { return ground };
    let d = trail(q);
    let lip = 4. * mjuk(0., 55., q.x) + 26. * mjuk(54., 128., q.x);
    // The higher woodland climbs by a gentle ramp; the village sits in a
    // broad saddle between the eastern ridge and the old drying ledge.
    let crown = 22. * mjuk(166., 300., q.x);
    let saddle = 9. * mjuk(48., 20., q.distance(vec2(244., 49.)));
    let target = base + lip + crown - saddle;
    // Keep an unbroken ramp through the old lane's shoulder, including
    // the first few metres where background terrain used to intrude.
    let blend = mjuk(28., 9., d) * mjuk(4., 10., q.x);
    let shoulder = mjuk(39., 18., crown_distance(q)) * mjuk(148., 174., q.x);
    let yard = mjuk(52., 36., q.distance(vec2(244., 49.)));
    lerp(ground, target, blend.max(shoulder).max(yard))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{Varld, ar_under, deep_yard};

    #[test]
    fn crown_walk_and_pickers_lane_stay_on_the_pillowbank_floor() {
        let world = Varld::ny();
        for path in [&CROWN_WALK[..], &PICKERS_LANE[..]] {
            for pair in path.windows(2) {
                let a = position(pair[0]);
                let b = position(pair[1]);
                let n = (a.distance(b) / 2.).ceil() as usize;
                let mut last = world.hojd(a.x, a.y, true);
                for i in 1..=n {
                    let p = a.lerp(b, i as f32 / n as f32);
                    let h = world.hojd(p.x, p.y, true);
                    assert!(ar_under(h), "left the Underfold at {p}");
                    assert_eq!(deep_yard(p).map(|site| site.name), Some("The Green Lid"));
                    assert!((h - last).abs() < 1.8, "steep path near {p}");
                    last = h;
                }
            }
        }
    }
}
