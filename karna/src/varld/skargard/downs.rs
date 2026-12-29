//! Shepherds bring flocks in past Old Wick. The stone drove crosses a saddle
//! between the two western scarps and runs out at the old forge. On the other
//! side of the village a bridge leads to the summer pasture and its watch.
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
    let east = 14. * hill(84., -83., 61., 50.)
        + 23. * hill(102., 47., 56., 55.)
        + 8. * hill(51., 73., 23., 38.);
    let saddle = 4.5 * hill(-70., 6., 53., 38.);
    let scree = crate::brus::brus(q.x * 0.077, q.y * 0.095);
    (west + east) * (0.91 + 0.16 * scree) + saddle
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

pub(super) fn surface(q: Vec2, height: f32) -> Mark {
    let lane = DROVE.windows(2).any(|p| segavst(q, p[0], p[1]) < 2.1)
        || segavst(q, Vec2::ZERO, vec2(23.5, 127.4)) < 2.7;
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
}
