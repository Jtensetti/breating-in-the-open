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

// The old mill's west bank sank when the rescue channels were sealed.
// A lower millstone yard and a higher lodging terrace occupy separate roads.
pub const WEST_RIM: [Vec2; 12] = [
    vec2(0., -52.),
    vec2(-38., -66.),
    vec2(-82., -86.),
    vec2(-132., -84.),
    vec2(-181., -60.),
    vec2(-215., -24.),
    vec2(-230., 22.),
    vec2(-208., 66.),
    vec2(-162., 94.),
    vec2(-111., 91.),
    vec2(-58., 75.),
    vec2(0., 52.),
];
pub const WEST_LOWER: [Vec2; 6] = [
    vec2(-82., -86.),
    vec2(-95., -48.),
    vec2(-112., -10.),
    vec2(-108., 36.),
    vec2(-88., 63.),
    vec2(-58., 75.),
];
pub const WEST_TERRACE: [Vec2; 5] = [
    vec2(-181., -60.),
    vec2(-155., -36.),
    vec2(-148., 8.),
    vec2(-165., 54.),
    vec2(-162., 94.),
];

pub(super) const WEST_WORKS: &[Piece] = &[
    (Glodlok, -38., -79., 1.3),
    (Obelisk, -72., -103., 2.4),
    (Obelisk, -96., -102., 3.2),
    (Sten, -134., -103., 2.4),
    (Glodlok, -164., -85., 1.4),
    (Torn, -201., -67., 3.4),
    (Obelisk, -227., -58., 2.6),
    (Sten, -242., -19., 2.6),
    (Glodlok, -249., 19., 1.4),
    (Obelisk, -246., 54., 3.1),
    (Torn, -224., 80., 2.2),
    (Glodlok, -190., 97., 1.4),
    (Sten, -166., 114., 2.8),
    (Svamptrad, -117., 112., 4.),
    (Glodlok, -71., 96., 1.3),
    (Sten, -38., 85., 1.5),
    (Hydda, -130., -36., 1.15),
    (Lager, -131., -12., 1.2),
    (Smedja, -127., 16., 1.05),
    (Mur, -136., 36., 1.3),
    (Glodlok, -130., 55., 1.4),
    (Kristall, -80., -12., 1.6),
    (Kristall, -73., 19., 1.4),
    (Svamptrad, -66., -29., 3.2),
    (Lager, -181., -26., 1.2),
    (Stall, -189., -5., 1.15),
    (Hydda, -187., 18., 1.1),
    (Hydda, -190., 43., 1.1),
    (Glodlok, -181., 58., 1.35),
    (Dod, -203., 20., 1.2),
    (Kristall, -207., 7., 1.4),
    (Obelisk, -52., -35., 1.7),
    (Glodlok, -60., -53., 1.3),
    (Glodlok, -93., 1., 1.2),
    (Sten, -72., 44., 1.5),
    (Svamptrad, -48., 32., 3.2),
    (Kristall, -55., 12., 1.2),
];

pub(super) fn west_trail(q: Vec2) -> f32 {
    distance(q, &WEST_RIM).min(distance(q, &WEST_LOWER)).min(distance(q, &WEST_TERRACE))
}

fn west_local(p: Vec2) -> Option<Vec2> {
    let q = super::local(p, PORTS[3]);
    ((-290. ..4.).contains(&q.x) && (-155. ..155.).contains(&q.y)).then_some(q)
}

const WEST_RESIDENTS: [Vec2; 2] = [vec2(-120., -8.), vec2(-157., 7.)];
const WEST_HERD: [Vec2; 3] = [vec2(-83., 3.), vec2(-81., 9.), vec2(-78., 15.)];

fn west_apron(q: Vec2) -> f32 {
    q.distance(WEST_RESIDENTS[0]).min(q.distance(WEST_RESIDENTS[1]))
        .min(segavst(q, WEST_HERD[0], WEST_HERD[2]))
}

pub fn west_resident(index: usize) -> crate::Vec3 {
    super::ground(position(WEST_RESIDENTS[index]), true)
}

pub fn west_herd() -> [crate::Vec3; 3] {
    WEST_HERD.map(|q| super::ground(position(q), true))
}

pub(super) fn west_recovery(p: Vec2) -> bool {
    west_local(p).is_some_and(|q| west_trail(q) < 32. || west_apron(q) < 22.)
}

pub(super) fn west_clear(p: Vec2) -> bool {
    west_local(p).is_some_and(|q| west_trail(q) < 9. || west_apron(q) < 14.)
}

pub(super) fn west_grade(p: Vec2, ground: f32, base: f32) -> f32 {
    let Some(q) = west_local(p) else { return ground };
    let x = -q.x;
    let bowl = 14. * mjuk(12., 105., x);
    let rim = 35. * mjuk(130., 232., x);
    let shoulder = 3. * (q.y * 0.018).sin() * mjuk(15., 80., x);
    let edge = mjuk(5., 43., x) * mjuk(290., 258., x) * mjuk(155., 126., q.y.abs());
    let cut = mjuk(46., 11., west_trail(q)).max(mjuk(36., 16., west_apron(q)));
    lerp(ground, base - bowl + rim + shoulder, edge * cut)
}

#[cfg(test)]
mod west_tests {
    use super::*;
    #[test]
    fn west_roads_rejoin_and_keep_the_centre_clear() {
        assert_eq!(WEST_RIM[0], RIM[0]);
        assert_eq!(WEST_RIM[WEST_RIM.len()-1], RIM[RIM.len()-1]);
        assert_eq!(WEST_LOWER[0], WEST_RIM[2]);
        assert_eq!(WEST_LOWER[WEST_LOWER.len()-1], WEST_RIM[10]);
        assert_eq!(WEST_TERRACE[0], WEST_RIM[4]);
        assert_eq!(WEST_TERRACE[WEST_TERRACE.len()-1], WEST_RIM[8]);
        for &(_, x, z, _) in WEST_WORKS {
            assert!(west_trail(vec2(x,z)) > 11.);
        }
        for q in WEST_RIM.into_iter().chain(WEST_LOWER).chain(WEST_TERRACE) {
            assert!(west_recovery(position(q)));
            assert!(crate::varld::ar_under(super::super::hojd_under(position(q).x, position(q).y)));
        }
        for p in [west_resident(0), west_resident(1)].into_iter().chain(west_herd()) {
            assert!(crate::varld::ar_under(p.y));
            assert!(west_recovery(vec2(p.x,p.z)));
        }
    }
}
