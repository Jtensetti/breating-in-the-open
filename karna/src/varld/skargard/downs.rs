//! Shepherds bring flocks in past Old Wick. The stone drove crosses a saddle
//! between the two western scarps and runs out at the old forge. On the other
//! side of the village a bridge leads to the summer pasture and its watch.
//! When the brook ran high, the flock had to go round by the Last Fold.
use super::{Mark, Objekt, Vec2, mjuk, springs::Spring, vec2};
use crate::varld::segavst;

pub(super) const WICK: usize = 176;
pub(super) const DOWNS: usize = 177;

// Keep bank subdivision local to the village, independent of island size.
pub(super) const BROOK: Spring = Spring {
    center: Vec2::new(29., -22.),
    length: 28.,
    pool: 3.25,
    bend: 1.14,
    rise: 2.8,
};

// A long western headland and two narrower tongues either side of the
// southern approach. Directional cuts stay smooth across the azimuth seam.
pub(super) fn coast(a: Vec2) -> f32 {
    let cove = |x, z, width| mjuk(width, 0., a.distance(vec2(x, z)));
    0.79 + 0.19 * a.x * a.x
        - 0.22 * cove(-0.56, 0.83, 0.49)
        - 0.15 * cove(0.75, -0.66, 0.48)
        - 0.13 * cove(-0.28, -0.96, 0.36)
}

pub(super) fn ridges(q: Vec2) -> f32 {
    let hill = |x, z, w, d| mjuk(1., 0., ((q - vec2(x, z)) / vec2(w, d)).length());
    let west = 32. * hill(-71., -47., 48., 57.)
        + 17. * hill(-42., -84., 41., 31.)
        + 21. * hill(-66., 51., 46., 40.);
    // The exposed outer rib rises behind the old summer watch.
    let east = 17. * hill(115., -72., 14., 25.)
        + 14. * hill(84., -83., 61., 50.)
        + 23. * hill(102., 47., 56., 55.)
        + 8. * hill(51., 73., 23., 38.);
    let saddle = 4.5 * hill(-70., 6., 53., 38.);
    let scree = crate::brus::brus(q.x * 0.077, q.y * 0.095);
    // Both ends of the bridge stand on raised stone approaches. Give the
    // carved banks a shoulder to meet before easing down to the flat drove.
    // The spring still cuts its own channel and sets the deck height.
    let d = (q - BROOK.center).abs();
    let shoulder = (BROOK.deck() - 0.75) * mjuk(12., 7.5, d.x) * mjuk(6., 2., d.y);
    let mut land = (west + east) * (0.91 + 0.16 * scree) + saddle + shoulder;
    // The lee side of the south crag was cut into a long shelf. Keep the
    // old skyline above the cattle track and feather the cut into both ends.
    if q.y > 10. && q.x < -18. {
        let tread = mjuk(10., 64., q.y);
        let width = mjuk(-122., -102., q.x) * mjuk(-18., -45., q.x);
        let bench = width * mjuk(104., 82., q.y) * mjuk(10., 30., q.y)
            * mjuk(45., 65., q.y.max((q.x + 68.).abs() + 30.));
        land += (8.5 * tread - land) * bench;
    }
    if q.y >= -46. || (q.x - 12.).abs() >= 50. {
        return land;
    }
    // A projecting rib hides the refuge from the bridge. The west path
    // climbs in the cleft, the east one skirts the pasture knoll. Leave a
    // level bench behind the rib for the hut, yard and cooking stones.
    let bench = 10. * mjuk(-46., -96., q.y)
        * mjuk(-139., -115., q.y)
        * mjuk(50., 25., (q.x - 12.).abs());
    land + bench + 13. * hill(19., -75., 22., 24.)
}

// The same waypoints drive the terrain material and the walking regression.
pub(super) const DROVE: [Vec2; 7] = [
    Vec2::new(-115., 4.),
    Vec2::new(-69., 7.),
    Vec2::new(-27., 1.),
    Vec2::ZERO,
    Vec2::new(17., -22.),
    Vec2::new(44., -22.),
    Vec2::new(96., -14.),
];

// From the smithy to the west end of the village. The night pen lies
// below the crest, out of sight of the day road through the saddle.
pub(super) const LAMPLIGHT: [Vec2; 10] = [
    DROVE[0],
    vec2(-108., 29.),
    vec2(-103., 52.),
    vec2(-92., 68.),
    vec2(-81., 73.),
    vec2(-63., 73.),
    vec2(-46., 64.),
    vec2(-33., 46.),
    vec2(-32., 25.),
    DROVE[2],
];
pub(super) const PEN: Vec2 = vec2(-81., 81.);

// The old high track connects opposite banks above the springhead.
pub(super) const FOLD: [Vec2; 11] = [
    DROVE[4],
    vec2(10., -41.),
    vec2(-2., -59.),
    vec2(-7., -86.),
    vec2(5., -103.),
    vec2(16., -105.),
    vec2(24., -103.),
    vec2(39., -91.),
    vec2(45., -69.),
    vec2(42., -44.),
    DROVE[5],
];
pub(super) const REFUGE: Vec2 = vec2(6., -111.);
pub(super) const HEARTH: Vec2 = vec2(16., -109.);
pub(super) const FIREWOOD: Vec2 = vec2(22., -110.);

// The bleached wool road follows the eastern shoulder. A lower lane
// cuts back to the old Fold rather than forcing a return over the crest.
pub(super) const BLEACHED: [Vec2; 8] = [
    vec2(70., -18.),
    vec2(86., -30.),
    vec2(87., -48.),
    vec2(85., -66.),
    vec2(85., -83.),
    vec2(75., -100.),
    vec2(58., -107.),
    vec2(39., -91.),
];
pub(super) const LOW_LANE: [Vec2; 5] = [
    vec2(85., -66.),
    vec2(75., -58.),
    vec2(66., -69.),
    vec2(56., -78.),
    vec2(45., -69.),
];

pub(super) fn surface(q: Vec2, height: f32) -> Mark {
    let lane = BLEACHED.windows(2).any(|p| segavst(q, p[0], p[1]) < 2.1)
        || LOW_LANE.windows(2).any(|p| segavst(q, p[0], p[1]) < 1.8)
        || DROVE.windows(2).any(|p| segavst(q, p[0], p[1]) < 2.1)
        || q.x < -24. && q.y > 0. && (LAMPLIGHT.windows(2).any(|p| segavst(q, p[0], p[1]) < 2.)
            || segavst(q, LAMPLIGHT[4], PEN) < 1.8)
        || segavst(q, Vec2::ZERO, vec2(23.5, 127.4)) < 2.7
        || q.y < -20.
            && q.y > -113.
            && (-9. ..47.).contains(&q.x)
            && (FOLD.windows(2).any(|p| segavst(q, p[0], p[1]) < 1.9)
                || segavst(q, FOLD[4], REFUGE) < 1.5
                || q.distance_squared(HEARTH) < 2.9 * 2.9
                || segavst(q, FOLD[5], FIREWOOD) < 1.5);
    if lane || height > 16. {
        Mark::Sten
    } else if height > 6. {
        Mark::Ljung
    } else if q.x > 16. && q.y < -4. {
        Mark::Moss
    } else {
        Mark::Gras
    }
}

// Metres from the vent square. As elsewhere the order is persisted in
// harvest IDs. Append future lots after the last group.
pub(super) fn settlement(i: usize, mut put: impl FnMut(Objekt, f32, f32, f32)) {
    use Objekt::*;
    if i == WICK {
        put(Torn, -5.3, -1.7, 1.24);
        put(Trade, 5.8, 4., 1.);
        return;
    }
    // A sheep pen and two rows of houses, leaving the approach open.
    for (sort, x, z, s) in [
        (Trade, -6., 6., 1.),
        (Stall, -14., 11., 1.13),
        (Hydda, -24., 13., 1.),
        (Hydda, -15., -11., 1.05),
        (Hydda, -4., -16., 1.),
        (Lager, -24., -6., 1.),
        (Hydda, 18., 8., 1.1),
        (Stall, 23., 18., 1.),
        (Hydda, 14., 30., 0.98),
        // The hollow behind the pass. Offcuts follow the exposed ore.
        (Smedja, -125., 4., 1.12),
        (Lager, -115., -3., 1.),
        (Dod, -132., -7., 1.4),
        (Sten, -129., 18., 1.5),
        (Sten, -125., 21., 1.),
        (Sten, -118., 20., 0.8),
        (Obelisk, -87., 13., 1.15),
        (Obelisk, -86., -1., 0.68),
        // The far bank looks across the pasture towards the watch.
        (Stall, 53., -32., 1.1),
        (Hydda, 50., -8., 1.),
        (Hydda, 63., -7., 1.),
        (Torn, 104., -15., 1.35),
        (Lager, 96., -6., 0.92),
        (Sten, 106., -29., 1.35),
        (Sten, 113., -28., 0.78),
    ] {
        put(sort, x, z, s);
    }
    // Pollards mark the two old field boundaries. Leave the gate gaps.
    for (x, z, dx, dz) in [
        (-102., -17., 5., -4.),
        (-56., 22., 4., 3.),
        (43., 32., 1., 6.),
        (57., -44., 5., 1.),
        (-22., 48., -2., 6.),
        (117., 10., 4., -3.),
    ] {
        for (j, scale) in [1.12, 0.78, 1.27, 0.95, 1.18].into_iter().enumerate() {
            put(Lov, x + dx * j as f32, z + dz * j as f32, scale);
        }
    }
    // A pair of broken gateposts above each bank. One side still has
    // timber standing, the other only the stumps of the old windbreak.
    for (sort, x, z, s) in [
        (Obelisk, 19., -29., 0.84),
        (Sten, 11., -27., 0.9),
        (Dod, 13., -47., 1.15),
        (Dod, 9., -51., 0.76),
        (Dod, 8., -55., 0.95),
        (Obelisk, 47., -29., 0.56),
        (Sten, 40., -29., 1.15),
        (Stubbe, 38., -45., 1.27),
        (Stubbe, 37., -50., 1.),
        (Stubbe, 39., -55., 1.18),
        // The last roof and a hearth open on the downhill side. The
        // downed spruce beside the ring is still good for firewood.
        (Hydda, REFUGE.x, REFUGE.y, 1.05),
        (Lager, HEARTH.x, HEARTH.y, 1.),
        (Sten, 14., -108.6, 0.55),
        (Sten, 14.3, -110., 0.68),
        (Sten, 15.6, -111., 0.7),
        (Sten, 17.2, -110.6, 0.62),
        (Sten, 18., -109.3, 0.46),
        (Windfall, FIREWOOD.x, FIREWOOD.y, 1.),
        (Fir, 26., -113., 1.2),
        (Fir, 27., -109., 0.8),
        // A matched pair of lamps at the fork in the drove, then single
        // lights round the blind side. The pen door looks back at the track.
        (Glodlok, -111., 11., 1.2),
        (Glodlok, -116., 12., 1.),
        (Glodlok, -105., 37., 1.2),
        (Glodlok, -98., 54., 1.2),
        (Glodlok, -90., 65., 1.4),
        (Stall, PEN.x, PEN.y, 1.),
        (Glodlok, -78., 78., 1.5),
        (Lager, -88., 76., 1.),
        (Hydda, -92., 79., 0.87),
        (Stubbe, -75., 83., 1.),
        (Alder, -71., 84., 1.25),
        (Alder, -64., 83., 0.96),
        (Windfall, -57., 79., 1.),
        (Glodlok, -46., 59., 1.2),
        (Glodlok, -30., 43., 1.05),
        (Glodlok, -29., 25., 0.95),
        (Glodlok, -31., 8., 1.3),
        // White Fleece: watch, drying shelters and the lower winter fold.
        // Append after the old pen and pollards to preserve harvest IDs.
        (Torn, 99., -77., 1.5),
        (Hydda, 69., -85., 1.12),
        (Stall, 64., -119., 1.1),
        (Hydda, 47., -116., 1.05),
        (Lager, 34., -118., 1.),
        (Glodlok, 95., -45., 1.1),
        (Glodlok, 87., -92., 1.2),
        (Obelisk, 73., -111., 0.8),
        (Sten, 116., -65., 2.1),
        (Sten, 112., -55., 1.5),
        (Fir, 98., -52., 1.4),
        (Fir, 105., -53., 1.1),
        (Fir, 94., -84., 1.25),
        (Windfall, 78., -115., 1.1),
        (Glodlok, 68., -96., 1.),
        (Hydda, 64., -54., 1.),
        (Fir, 55., -89., 1.1),
        (Alder, 55., -56., 0.95),
    ] {
        put(sort, x, z, s);
    }
}

#[test]
fn white_fleece_roads_connect_and_stay_inside_the_shore() {
    assert!(segavst(BLEACHED[0], DROVE[5], DROVE[6]) < 0.01);
    assert_eq!(BLEACHED[BLEACHED.len() - 1], FOLD[7]);
    assert_eq!(LOW_LANE[0], BLEACHED[3]);
    assert_eq!(LOW_LANE[LOW_LANE.len() - 1], FOLD[8]);
    for line in [&BLEACHED[..], &LOW_LANE[..]] {
        for leg in line.windows(2) {
            for i in 0..=32 {
                let q = leg[0].lerp(leg[1], i as f32 / 32.);
                assert!(super::strandradie(DOWNS, q) - q.length() > 20.);
                assert!(BROOK.clearance(q) > 3.);
                assert!(matches!(surface(q, super::o_relief(DOWNS, q)), Mark::Sten));
            }
        }
    }
}
