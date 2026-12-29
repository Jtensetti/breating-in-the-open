//! An uplifted sailcloth town split three ways by the Still Accord.
//! The washing yard kept its spring. The drying field went up with the
//! ridge and the old press sits behind a landslip, beyond the orchard.
use super::{Mark, Objekt, Vec2, mjuk, springs::Spring, vec2};
use crate::brus::lerp;
use crate::varld::segavst;

pub(super) const GATE: usize = 178;
pub(super) const LOOM: usize = 179;
pub(super) const WASH: Spring = Spring {
    center: Vec2::new(37., -12.),
    length: 22.,
    pool: 3.,
    bend: -0.83,
    rise: 1.65,
};

// The wind scooped out two coves north of the broad landing beach.
pub(super) fn coast(a: Vec2) -> f32 {
    let cove = |x, z, width| mjuk(width, 0., a.distance(vec2(x, z)));
    0.81 + 0.18 * a.x * a.x
        - 0.20 * cove(0.7, -0.71, 0.45)
        - 0.17 * cove(-0.74, 0.67, 0.51)
        - 0.14 * cove(-0.53, -0.85, 0.36)
}

fn natural_relief(q: Vec2, rim: f32) -> f32 {
    let hill = |x, z, w, d| mjuk(1., 0., ((q - vec2(x, z)) / vec2(w, d)).length());
    let rise = mjuk(-38., -136., q.y) * mjuk(138., 62., q.x.abs());
    let grain = crate::brus::brus(q.x * 0.036, q.y * 0.052);
    let scarp = 56. * hill(-75., -83., 64., 83.)
        + 43. * hill(85., -91., 48., 68.)
        + 26. * hill(-54., -172., 86., 42.)
        + 53. * hill(26., -204., 44., 48.);
    let orchard = 37. * hill(-158., 45., 67., 47.)
        + 18. * hill(-157., -48., 63., 49.)
        + 12. * hill(-219., -72., 58., 41.)
        + 29. * hill(-89., 96., 63., 103.)
        + 7. * hill(-45., 48., 41., 31.);
    let beach = 44. * hill(143., 99., 83., 88.)
        + 21. * hill(89., 165., 36., 46.)
        + 16. * hill(157., -31., 65., 53.)
        + 22. * hill(224., -92., 52., 75.)
        + 12. * hill(111., 213., 42., 38.);
    let land =
        (38. * rise + (scarp + orchard + beach) * (0.94 + grain * 0.13)) * mjuk(0., 32., rim);
    let land = quarry(q, land, rim);
    // A surviving northern ridge marks the old inspection road from afar.
    let crown = 19. * hill(111., -201., 39., 27.) * mjuk(0., 32., rim);
    // Two inspection houses sit on separate benches on the steep descent.
    if q.y < -115. {
        let ledge = lerp(land + crown, 14., mjuk(18., 5., q.distance(vec2(102., -141.))));
        return lerp(ledge, 30., mjuk(12., 5., q.distance(vec2(85., -150.))));
    }
    // The court was cut into the slope to keep both thresholds clear.
    // A sheltered ramp runs between them to the firing pit.
    if q.y < 150. || q.y > 202. || !(70. ..117.).contains(&q.x) {
        return WASH.carve(q, land + crown);
    }
    let ramp = mjuk(11., 2., segavst(q, vec2(95., 165.), vec2(94., 190.)));
    let pit = lerp(land, 6.5 + 13. * mjuk(191., 162., q.y), ramp);
    let cottage = lerp(pit, 17.5, mjuk(11., 4.5, q.distance(vec2(84., 175.))));
    lerp(cottage, 16., mjuk(13., 4.5, q.distance(vec2(103., 171.))))
}

// Inward stations, in metres from the well. The wash lane forks at the
// downhill houses. Go west to the press, up to the drying field, or back
// along the leeward side of the ridge to the bell and the split yard.
pub(super) const PRESS: [Vec2; 7] = [
    Vec2::ZERO,
    vec2(-28., 2.),
    vec2(-63., 11.),
    vec2(-102., -4.),
    vec2(-139., -9.),
    vec2(-182., -3.),
    vec2(-223., 10.),
];

// Stone for the press weights used to come down through the cleft. The
// empty carts took the longer road over the shoulder to stay out of its way.
pub(super) const CUT: [Vec2; 4] = [
    PRESS[4],
    vec2(-132., -35.),
    vec2(-132., -67.),
    vec2(-132., -108.),
];
pub(super) const CART: [Vec2; 6] = [
    CUT[1],
    vec2(-163., -37.),
    vec2(-178., -58.),
    vec2(-176., -78.),
    vec2(-155., -102.),
    CUT[3],
];
const WEST: Vec2 = vec2(-151., -65.);
const EAST_FACE: Vec2 = vec2(-113., -72.);

fn quarry(q: Vec2, land: f32, rim: f32) -> f32 {
    if !(-209. ..-85.).contains(&q.x) || !(-139. ..-15.).contains(&q.y) {
        return land;
    }
    let apron = mjuk(-209., -182., q.x) * mjuk(-85., -108., q.x)
        * mjuk(-139., -111., q.y) * mjuk(-15., -37., q.y) * mjuk(0., 32., rim);
    let shoulder = mjuk(-132., -171., q.x) * mjuk(-21., -67., q.y) * mjuk(-109., -71., q.y);
    let track = 17. * mjuk(-17., -104., q.y) + 13. * shoulder;
    // The quarriers left a pair of tall buttresses carrying the survey
    // stones. Keep their tops flat enough to land on from the air.
    let face = |center: Vec2, size: Vec2| mjuk(1., 0.33, ((q - center) / size).length());
    let west = lerp(track, 55., face(WEST, vec2(16., 21.)));
    let bench = lerp(west, 47., face(EAST_FACE, vec2(15., 24.)));
    lerp(land, bench, apron)
}

pub(super) const CLOTH: [Vec2; 8] = [
    Vec2::ZERO,
    vec2(15., -12.),
    vec2(54., -12.),
    vec2(59., -32.),
    vec2(28., -62.),
    vec2(9., -88.),
    vec2(18., -119.),
    vec2(15., -152.),
];
pub(super) const RETURN: [Vec2; 8] = [
    vec2(15., -152.),
    vec2(-7., -139.),
    vec2(-22., -113.),
    vec2(1., -82.),
    vec2(-4., -58.),
    vec2(-25., -35.),
    vec2(-49., -24.),
    vec2(-63., 11.),
];
pub(super) const EAST: [Vec2; 7] = [
    vec2(54., -12.),
    vec2(83., -1.),
    vec2(112., 25.),
    vec2(140., 34.),
    vec2(164., 28.),
    vec2(196., 8.),
    vec2(232., 6.),
];

// The southern common is a second way between the landing and the ropewalk.
// Its crest hides the coast watch until the traveller leaves the main lane.
pub(super) const COMMON: [Vec2; 11] = [
    vec2(30., 162.), vec2(49., 171.), vec2(77., 158.),
    vec2(102., 147.), vec2(128., 139.), vec2(151., 122.),
    vec2(163., 98.), vec2(180., 70.), vec2(210., 45.),
    vec2(214., 21.), vec2(196., 8.),
];
pub(super) const WATCH: [Vec2; 4] = [
    COMMON[2], vec2(95., 162.), vec2(114., 163.), vec2(118., 175.),
];

// The ridge road connects the drying field to the ropewalk without
// returning to the central washing yard.
pub(super) const RIDGE: [Vec2; 11] = [
    vec2(15., -152.),
    vec2(39., -166.),
    vec2(61., -184.),
    vec2(87., -169.),
    vec2(115., -151.),
    vec2(140., -123.),
    vec2(162., -98.),
    vec2(148., -82.),
    vec2(132., -57.),
    vec2(145., -16.),
    vec2(140., 34.),
];

// The way up from the watch bends round the sheltered side of the ridge.
// An open wing can take the shorter line from the fire to the same landing.
pub(super) const HEADLAND: [Vec2; 7] = [
    WATCH[1],
    vec2(96., 180.),
    vec2(94., 190.),
    vec2(87., 197.),
    vec2(89., 206.),
    vec2(98., 212.),
    vec2(110., 210.),
];

// The retired sailcloth carriers' road links the press to the southern
// landing. The long bend hides the old tally tower until the next rise.
pub(super) const TALLY: [Vec2; 13] = [
    PRESS[3],
    vec2(-96., 16.),
    vec2(-100., 45.),
    vec2(-125., 63.),
    vec2(-145., 90.),
    vec2(-145., 119.),
    vec2(-123., 145.),
    vec2(-89., 151.),
    vec2(-61., 143.),
    vec2(-41., 150.),
    vec2(-16., 156.),
    vec2(8., 149.),
    vec2(24., 130.),
];
// Follow the orchard's two shoulders. Tally Rest sits in the hollow
// between them, level with its cottage doors. The last three stations
// share the landing's original flat bench.
const TALLY_HEIGHT: [f32; 13] = [0., 4., 15., 18., 1., 1., 6., 13., 9., 1., 0., 0., 0.];

pub(super) fn relief(q: Vec2, rim: f32) -> f32 {
    let natural = natural_relief(q, rim);
    if !(-153. ..32.).contains(&q.x) || !(-12. ..164.).contains(&q.y) {
        return natural;
    }
    // A bend has two overlapping grades. Blend them across the verge,
    // avoiding a step along the bisector where the nearest leg changes.
    let mut total = 0.;
    let mut grade = 0.;
    let mut cover = 0_f32;
    for (j, leg) in TALLY.windows(2).enumerate() {
        let v = leg[1] - leg[0];
        let t = ((q - leg[0]).dot(v) / v.length_squared()).clamp(0., 1.);
        let d = q.distance(leg[0] + v * t);
        if d >= 8. { continue; }
        let weight = mjuk(8., 0., d);
        total += weight;
        grade += weight * lerp(TALLY_HEIGHT[j], TALLY_HEIGHT[j + 1], t);
        cover = cover.max(mjuk(8., 2.8, d));
    }
    if total == 0. { return natural; }
    let ends = q.distance(TALLY[0]).min(q.distance(TALLY[TALLY.len() - 1]));
    lerp(natural, grade / total, cover * mjuk(0., 9., ends))
}

pub(super) fn surface(q: Vec2, height: f32) -> Mark {
    let track = [
        &PRESS[..], &CLOTH, &EAST, &RETURN, &COMMON, &WATCH, &RIDGE, &HEADLAND, &CUT, &CART, &TALLY,
    ]
        .iter()
        .any(|line| line.windows(2).any(|p| segavst(q, p[0], p[1]) < 2.75));
    if track || segavst(q, Vec2::ZERO, vec2(38., 205.4)) < 3. || height > 58. {
        Mark::Sten
    } else if height > 31. {
        Mark::Ljung
    } else if q.x < -80. {
        Mark::Moss
    } else if q.x > 169. && q.y > -14. {
        Mark::Sand
    } else {
        Mark::Gras
    }
}

pub(super) fn lots(i: usize, mut put: impl FnMut(Objekt, f32, f32, f32)) {
    use Objekt::*;
    if i == GATE {
        put(Trade, -7., 4., 1.);
        put(Hydda, -10., -7., 1.12);
        put(Lager, 8., 4., 1.);
        put(Obelisk, 7., -9., 1.3);
        put(Obelisk, -1., -13., 0.42);
        put(Gran, -12., 9., 1.5);
        put(Gran, -9., 12., 1.1);
        return;
    }
    for (sort, x, z, scale) in [
        // The dyers' row, facing the well. Cloth leaves the yard by the
        // narrow bridge between a furnace house and two cottages.
        (Trade, -6., 6., 1.),
        (Stall, -14., 11., 1.14),
        (Hydda, -26., 14., 1.),
        (Hydda, -39., 18., 1.18),
        (Hydda, -12., -12., 1.),
        (Hydda, -26., -10., 1.13),
        (Lager, -34., -5., 1.),
        (Smedja, 21., -26., 1.21),
        (Hydda, 18., 5., 1.),
        (Hydda, 28., 9., 1.15),
        (Stall, 48., 6., 1.08),
        (Lager, 58., 1., 1.),
        (Hydda, 51., -27., 1.02),
        (Torn, 67., -20., 1.3),
        // The old press, behind the low cut in the western ridge.
        (Sten, -112., 9., 2.5),
        (Sten, -126., 3., 1.6),
        (Dod, -147., 0., 1.32),
        (Sten, -162., -11., 2.1),
        (Obelisk, -187., 8., 0.86),
        (Obelisk, -191., -10., 1.5),
        (Hydda, -205., -12., 1.),
        (Stall, -204., 21., 1.13),
        (Smedja, -235., 11., 1.2),
        (Lager, -220., -1., 1.),
        (Hydda, -232., -14., 1.18),
        (Torn, -246., 29., 1.12),
        // Narrow wash turned to a stepped pasture. Broken markers stand
        // either side of the old line up the slopes, above the bend.
        (Obelisk, 36., -69., 1.7),
        (Obelisk, 22., -50., 0.59),
        (Sten, -4., -96., 1.2),
        (Sten, 28., -106., 1.9),
        (Stall, 34., -138., 1.17),
        (Hydda, 31., -154., 1.),
        (Hydda, 1., -154., 1.),
        (Torn, 14., -167., 1.5),
        (Lager, 24., -141., 1.),
        (Sten, -35., -111., 1.9),
        (Sten, -27., -88., 1.25),
        (Dod, -21., -70., 1.5),
        (Obelisk, -37., -23., 0.8),
        (Sten, -49., -36., 1.4),
        // The eastern ropewalk and its night shelter. The old posts
        // fall out of line at the point where the yard came apart.
        (Stall, 91., 17., 1.1),
        (Lager, 108., 14., 1.),
        (Sten, 149., 11., 1.4),
        (Sten, 150., 16., 1.6),
        (Obelisk, 197., -7., 1.),
        (Obelisk, 210., -8., 1.),
        (Obelisk, 223., -7., 0.9),
        (Sten, 230., -6., 1.6),
        (Dod, 235., -4., 1.1),
        (Hydda, 243., 6., 1.21),
        (Stall, 235., 24., 1.1),
        (Lager, 224., 16., 1.),
        // The outlying landing is inhabited too. A line of dying trees
        // retreats toward the inlet. Leave two straight flight paths.
        (Hydda, -21., 125., 1.1),
        (Stall, -15., 141., 1.1),
        (Torn, -32., 132., 1.25),
        (Lager, -15., 117., 1.),
        (Dod, -36., 163., 1.6),
        (Dod, -47., 172., 1.2),
        (Obelisk, 25., 184., 1.3),
        (Obelisk, 44., 177., 0.99),
    ] {
        put(sort, x, z, scale);
    }

    // Long pollarded rows define field edges. Breaks let the traveller
    // cut between the road, the trees and the next roof on the ridge.
    for (x, z, dx, dz) in [
        (-67., 27., -5., 2.),
        (-72., -18., -5., -4.),
        (-124., 20., -7., 3.),
        (-127., 31., -7., 3.),
        (-175., 21., -4., 6.),
        (-178., -20., -6., -3.),
        (-200., 40., -7., 2.),
        (-201., 51., -7., 2.),
        (-57., 49., 0., 9.),
        (-45., 70., 1., 6.),
        (-11., 85., -2., 4.),
        (-24., 54., -4., 4.),
        (46., 38., 8., 3.),
        (53., 66., 7., 3.),
        (57., 114., 2., 7.),
        (62., 185., 8., 2.),
        (78., -22., 4., -6.),
        (91., -12., 9., 0.),
        (109., 44., 6., 7.),
        (144., 48., 8., 2.),
        (159., -13., 6., -2.),
        (174., 35., 7., -2.),
        (237., 37., -1., 6.),
        (248., -15., 4., -4.),
    ] {
        for (k, size) in [1.4, 0.84, 1.1, 1.6, 1.23].into_iter().enumerate() {
            put(Lov, x + dx * k as f32, z + dz * k as f32, size);
        }
    }

    // Append after the old vegetation: fixed harvest IDs must survive.
    // The common's coast watch stands apart from the dyers' crowded yards.
    for (sort, x, z, scale) in [
        (Hydda, 86., 177., 1.),
        (Stall, 104., 172., 1.1),
        (Torn, 118., 187., 1.15),
        (Lager, 94., 190., 0.9),
        (Obelisk, 135., 166., 1.6),
        (Sten, 138., 181., 1.7),
        (Glodlok, 75., 167., 1.3),
        (Glodlok, 144., 134., 1.1),
        (Dod, 158., 148., 1.1),
        (Obelisk, 158., 79., 1.1),
        (Hydda, 226., 55., 1.1),
        (Lager, 224., 67., 1.),
        (Glodlok, 221., 38., 1.1),
    ] {
        put(sort, x, z, scale);
    }

    // Northern inspection houses and the lone survey tower.
    for (sort, x, z, scale) in [
        (Hydda, 51., -163., 1.05),
        (Lager, 68., -167., 0.9),
        (Stall, 86., -151., 1.1),
        (Hydda, 101., -140., 1.1),
        (Hydda, 174., -110., 1.14),
        (Stall, 177., -89., 1.),
        (Obelisk, 151., -66., 0.9),
        (Glodlok, 122., -38., 1.2),
        (Sten, 152., -25., 0.8),
        (Glodlok, 122., 5., 1.1),
        (Lager, 127., -73., 0.9),
        (Torn, 113., -181., 1.25),
        (Sten, 77., -207., 2.1),
        (Lov, 60., -201., 1.5),
        (Obelisk, 105., -196., 1.5),
        // The dyer's other frame, still carrying the same bands of cloth.
        // Its last upright and a severed base frame the view over the lip.
        (LostLoom, 112., 213., 1.),
        (Obelisk, 105., 217., 1.25),
        (Obelisk, 118., 211., 0.39),
        (Glodlok, 114., 214., 1.2),
        (Sten, 102., 219., 1.4),
        (Dod, 120., 208., 1.1),
        (Dod, 100., 201., 0.85),
        (Glodlok, 84., 200., 1.2),
        // The quarry was surveyed last. Append after every old harvest slot.
        (Sten, -132., -109.75, 0.95),
        (Sten, -137., -113., 1.6),
        (Sten, -142., -110., 1.1),
        (Obelisk, WEST.x, WEST.y, 1.7),
        (Obelisk, EAST_FACE.x, EAST_FACE.y, 0.78),
        (Obelisk, -138., -42., 0.57),
        (Obelisk, -126., -42., 1.1),
        (Lov, -184., -63., 1.4),
        (Lov, -187., -69., 1.),
        (Lov, -181., -81., 1.6),
        (Lov, -161., -87., 0.96),
        // Tally Rest: an abandoned carriers' shelter, stable and watch.
        // Append only: the old quarry and orchard object IDs stay fixed.
        (Hydda, -155., 98., 1.15),
        (Stall, -156., 113., 1.1),
        (Hydda, -136., 105., 1.05),
        (Lager, -131., 121., 1.),
        (Torn, -119., 158., 1.3),
        (Obelisk, -111., 134., 1.1),
        (Lov, -165., 89., 1.5),
        (Lov, -168., 107., 1.2),
        (Dod, -151., 135., 1.3),
        (Sten, -110., 159., 1.4),
        (Glodlok, -78., 159., 1.1),
        (Glodlok, -53., 153., 1.),
    ] {
        put(sort, x, z, scale);
    }
}

#[test]
fn tally_road_connects_press_to_landing_with_room_to_walk() {
    assert_eq!(TALLY[0], PRESS[3]);
    let landing = vec2(38., 205.4);
    assert!(segavst(TALLY[TALLY.len() - 1], Vec2::ZERO, landing) < 1.);
    let mut length = 0.;
    for leg in TALLY.windows(2) {
        length += leg[0].distance(leg[1]);
        for n in 0..=20 {
            let q = leg[0].lerp(leg[1], n as f32 / 20.);
            let rim = super::strandradie(LOOM, q) - q.length();
            assert!(rim > 18.);
            assert!(matches!(surface(q, relief(q, rim)), Mark::Sten));
        }
    }
    assert!((337. ..339.).contains(&length));
}
