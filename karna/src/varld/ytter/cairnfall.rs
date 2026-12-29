//! Half a Bridge, east of Vesper Gate. The broken haul road runs east-west.
//! A newer drovers' road circles the head of the fracture. The lower slip
//! follows the far shore to a salvage yard among the flooded foundations.
use super::{Obj, Objekt, Vec2, lerp, mjuk, segavst, vec2, vec3};
use Objekt::*;
use std::f32::consts::{FRAC_PI_2 as N, PI};

// Local distances from the old west abutment, snapped to terrain vertices.
const ORIGIN: Vec2 = vec2(2950., 1310.);
const fn at(x: f32, z: f32) -> Vec2 {
    vec2(ORIGIN.x + x, ORIGIN.y + z)
}

pub const ROAD: [Vec2; 8] = [
    at(0., 1.),
    at(0., -40.),
    at(24., -102.),
    at(84., -128.),
    at(160., -104.),
    at(192., -48.),
    at(172., 0.),
    at(120., 0.),
];
pub const SLIP: [Vec2; 6] = [
    ROAD[6],
    at(208., 46.),
    at(176., 106.),
    at(204., 170.),
    at(146., 192.),
    at(106., 184.),
];
const WEST: [Vec2; 2] = [at(0., 0.), at(40., 0.)];

pub(super) fn distance(p: Vec2) -> f32 {
    let q = p - ORIGIN;
    if !(-60. ..=270.).contains(&q.x) || !(-190. ..=252.).contains(&q.y) {
        return f32::INFINITY;
    }
    ROAD.windows(2)
        .chain(SLIP.windows(2))
        .chain(WEST.windows(2))
        .map(|w| segavst(p, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

// Restrict changes to one valley. The road follows a continuous grade
// even on the inside of a bend. High shelves hide the low salvage yard.
pub(super) fn relief(p: Vec2, old: f32, rock: f32, grit: f32) -> f32 {
    let q = p - ORIGIN;
    let (x, z) = (q.x, q.y);
    let extent = ((x - 110.).abs() - 142.).max((z - 46.).abs() - 202.);
    if extent >= 46. {
        return old;
    }
    let lane = distance(p);
    let rough = mjuk(9., 34., lane);
    let bench = 59. + 25. * mjuk(34., 114., -z) - 56. * mjuk(18., 172., z);
    let head = mjuk(58., 7., q.distance(vec2(82., -180.)));
    let spur = mjuk(49., 10., q.distance(vec2(148., 88.)));
    let ribs = 14. * (rock - 0.5) + 1.8 * (grit - 0.5);
    let bank = bench + rough * (34. * head + 27. * spur + ribs);
    // A lake fills the fault. The narrow end recedes behind the pass.
    // The eroded, wider southern end leaves room to wade out at the slip.
    let bend = mjuk(10., 130., z);
    let axis = 80. - bend * 18. + (rock - 0.5) * 9.;
    let width = 32. + bend * 4. - 19. * mjuk(165., 233., z);
    let edge = ((x - axis).abs() - width).max((-z - 48.).max(z - 210.));
    let water = mjuk(10., -15., edge) * mjuk(9., 18., lane);
    let mut surface = lerp(bank, -8. - 5. * grit, water);
    // A surviving step of the old landing still bears the second bell.
    surface = lerp(surface, -0.65, mjuk(7., 2., q.distance(vec2(92., 184.))));
    // Two exposed stone teeth along the old line give the span its scale.
    for (x, height) in [(62., 32.), (92., 16.)] {
        let d = q.distance(vec2(x, 0.));
        surface = lerp(surface, height, mjuk(11., 4., d));
    }
    // Preserve the original inn road and square where the two paths meet.
    let west = mjuk(-34., 0., x).max(mjuk(12., 34., z.abs()));
    lerp(old, surface, west * mjuk(46., 0., extent))
}

pub(super) fn clear(p: Vec2) -> bool {
    let q = p - ORIGIN;
    distance(p) < 7.
        || ((-4. ..=206.).contains(&q.x) && q.y.abs() < 23.)
        || q.distance_squared(vec2(122., 186.)) < 26. * 26.
        || q.distance_squared(vec2(84., -128.)) < 22. * 22.
}

// Slots 0x600–0xaff of Cairnfall's district. The low nibble selects the
// cargo mesh only for Waypost. No old stop or procedural ID is reassigned.
const BASE: u32 = 0xe200_4000;

pub(super) fn west_approach(put: &mut impl FnMut(u32, Objekt, Vec2, f32, f32)) {
    put(192, Mur, at(-12., 6.), 1., 0.);
    put(193, Lager, at(2., 10.), 0.85, 0.);
    for (i, (x, z)) in [
        (-8., -6.),
        (-6., 6.),
        (6., -6.),
        (0., 6.),
        (12., -6.),
        (6., 6.),
    ]
    .into_iter()
    .enumerate()
    {
        put(194 + i as u32, Mur, at(x, z), 1., 0.);
    }
}

pub(super) fn place(objects: &mut Vec<(bool, Obj)>) {
    let mut put = |slot, sort, x, z, s, rot| {
        let p = at(x, z);
        let y = super::super::hojd(p.x, p.y);
        objects.push((
            false,
            Obj {
                sort,
                pos: vec3(p.x, y, p.y),
                s,
                rot,
                id: BASE | slot,
            },
        ));
    };
    // Two matching rails. The east side has been picked clean of stone.
    for (i, z) in [-6., 6.].into_iter().enumerate() {
        let slot = 0x600 + (i as u32) * 16;
        for j in 0..4 {
            put(slot + j, Mur, 18. + 6. * j as f32, z, 1., 0.);
        }
        put(slot + 4, Obelisk, 40., z, 1.7, 0.);
        put(slot + 5, Obelisk, 120., z, 1.7, PI);
        put(slot + 6, Mur, 124., z, 1., PI);
        put(slot + 7, Glodlok, 116., z, 1.1, PI);
    }
    put(0x620, Mur, 62., 0., 1., 0.);
    put(0x621, Mur, 92., 0., 1., 0.6);
    put(0x622, Kristall, 62., -2., 1.1, 0.);
    put(0x623, Andhal, 92., 2., 1., 0.);
    put(0x624, Waypost, 32., -4., 1., 0.); // net
    put(0x625, Waypost, 130., 6., 1., PI); // rope
    // Memorial pairs on the climb. The last plinth is bare except for
    // an open vent. The glow points back toward the road after dark.
    for (i, (x, z)) in [
        (-8., -24.),
        (10., -38.),
        (2., -68.),
        (26., -82.),
        (36., -116.),
        (68., -112.),
        (88., -138.),
    ]
    .into_iter()
    .enumerate()
    {
        let slot = 0x700 + i as u32 * 4;
        put(
            slot,
            if i == 6 { Andhal } else { Obelisk },
            x,
            z,
            1. + i as f32 * 0.12,
            0.,
        );
        put(slot + 1, Sten, x + 2., z, 0.85, 0.);
        put(slot + 2, Glodlok, x, z + 2., 1.1, 0.);
    }
    put(0x740, Torn, 78., -136., 1.42, N);
    put(0x741, Lager, 84., -118., 0.85, 0.);
    put(0x74b, Waypost, 96., -136., 1.1, N); // signal
    // The lee side faces the broken span. Salvaged rails flank the
    // hearth. The cart stands by the smith.
    put(0x800, Smedja, 148., -12., 1.15, N);
    put(0x801, Hydda, 160., -14., 0.98, N);
    put(0x802, Hydda, 164., 14., 1.08, -N);
    put(0x803, Stall, 178., 18., 1., -N);
    put(0x804, Torn, 136., 14., 1.25, PI);
    put(0x805, Lager, 148., 12., 0.87, 0.);
    put(0x806, Mur, 142., 12., 1., N);
    put(0x807, Mur, 154., 12., 1., N);
    put(0x808, Mur, 148., 16., 1., 0.);
    put(0x809, Glodlok, 142., 8., 1., 0.);
    put(0x80a, Glodlok, 154., 8., 1., 0.);
    put(0x810, Waypost, 140., -8., 1.12, N);
    put(0x811, Waypost, 156., -8., 1., N);
    put(0x818, Waypost, 172., 12., 1., -N);
    put(0x820, Sten, 134., -8., 1.4, 0.);
    put(0x821, Sten, 136., -10., 0.9, 0.);
    // The old ferry house at lake level is walkable from both the front
    // and a breach. One bell on the bank, its mate in the shallows.
    for (i, (x, z, r)) in [
        (116., 168., 0.),
        (122., 168., 0.),
        (126., 172., N),
        (126., 178., N),
        (112., 172., N),
        (116., 182., 0.),
    ]
    .into_iter()
    .enumerate()
    {
        put(0x900 + i as u32, Mur, x, z, 1., r);
    }
    put(0x910, Lager, 116., 172., 0.82, 0.);
    put(0x911, Glodlok, 126., 182., 1.2, 0.);
    put(0x912, Kristall, 122., 170., 1.2, 0.);
    put(0x913, Waypost, 116., 178., 1., PI);
    put(0x923, Waypost, 92., 184., 1.1, 0.);
    put(0x924, Waypost, 108., 192., 1., 0.);
    put(0x925, Waypost, 116., 194., 1., 0.);
    put(0x930, Dod, 102., 176., 1.46, 0.);
    put(0x931, Dod, 96., 168., 1., 0.);
    put(0x932, Dod, 98., 196., 1.2, 0.);
    for (i, (x, z)) in [
        (206., 28.),
        (190., 60.),
        (186., 104.),
        (186., 146.),
        (192., 184.),
        (166., 176.),
    ]
    .into_iter()
    .enumerate()
    {
        put(0x940 + i as u32, Glodlok, x, z, 1.3, 0.);
    }
}

#[test]
fn cairnfall_flood_line_and_footings() {
    let v = super::super::Varld::ny();
    let ground = |q: Vec2| v.hojd(q.x, q.y, false);
    assert!(ground(at(80., 0.)) < -6.);
    assert!(ground(at(80., 176.)) < -2.);
    assert!(ground(ROAD[3]) > 80.);
    assert!(ground(SLIP[5]) < 4.);
    let mut objects = vec![];
    place(&mut objects);
    for (_, o) in objects {
        let q = vec2(o.pos.x, o.pos.z);
        assert_eq!(ground(q), o.pos.y);
        let r = o.hinder().map_or(0.5, |h| h.r.max(h.hx));
        let variation = [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y]
            .map(|d| (ground(q + d * r) - o.pos.y).abs())
            .into_iter()
            .fold(0., f32::max);
        assert!(variation < 1., "unstable foundation: {o:?}");
        assert!(distance(q) >= 3., "road encroachment: {o:?}");
        match o.id & 0xfff {
            0x923 => assert!((-1. ..0.).contains(&o.pos.y)),
            0x931 => assert!(o.pos.y < 0.),
            _ => assert!(o.pos.y > 0.7, "unexpected water at {o:?}"),
        }
    }
}
