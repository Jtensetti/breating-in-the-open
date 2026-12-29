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
// A second, higher route follows the old quarry face above the slip.
pub const QUARRY: [Vec2; 7] = [
    SLIP[3],
    at(226., 160.),
    at(236., 138.),
    at(236., 116.),
    at(225., 93.),
    at(216., 70.),
    SLIP[1],
];
// Haulers used to take the straight cut. Two rail ends face across the
// empty trench. The cart road now curves round to a forge on its high lip.
pub const HAUL: [Vec2; 10] = [
    QUARRY[2],
    at(236., 126.),
    at(266., 126.),
    at(294., 118.),
    at(306., 100.),
    at(306., 74.),
    at(286., 62.),
    at(272., 46.),
    at(242., 38.),
    SLIP[1],
];
// Escape through the breach, even without climbing gear or a wing.
pub const BREACH: [Vec2; 4] = [QUARRY[3], at(238., 98.), at(250., 90.), at(266., 90.)];
const FORGE: u32 = 0xe200_4b60;
const BYRE: u32 = FORGE + 1;
// Copperjaw drovers carved an older, steeper spur past the summit.
// Two rows of boarding houses face one another across the old track.
pub const HOSTEL: [Vec2; 6] = [
    ROAD[3],
    at(84., -144.),
    at(110., -160.),
    at(140., -160.),
    at(158., -144.),
    ROAD[4],
];

// The old weighing road bends round the high eastern spur. It stays
// above the lake, connecting both ends of the drovers' descent.
pub const WEIGH: [Vec2; 7] = [
    at(160., -104.),
    at(180., -120.),
    at(204., -126.),
    at(226., -113.),
    at(238., -91.),
    at(224., -64.),
    at(192., -48.),
];

// Local place names appear when a traveller arrives. They create no new
// quest markers, reputation, travel points or network state.
pub const PLACES: [(&str, Vec2, f32); 6] = [
    ("Drovers' Rest", at(124., -160.), 36.),
    ("East Rail Yard", at(154., 0.), 42.),
    ("The Low Ferry", at(118., 180.), 34.),
    ("The Split Quarry", at(236., 128.), 28.),
    ("The Weighing Shelf", at(214., -105.), 25.),
    ("Wedge House", at(306., 88.), 24.),
];

pub fn is_lodge(o: &Obj) -> bool {
    matches!(o.id, 0xe200_4800..=0xe200_4803 | 0xe200_4a00..=0xe200_4a04 | FORGE | BYRE)
        && matches!(o.sort, Hydda | Smedja | Stall)
}

// A sight line can start at either end of the lane or cross on a diagonal.
pub(crate) fn crosses_lodges(a: crate::Vec3, b: crate::Vec3) -> bool {
    let lo = a.min(b);
    let hi = a.max(b);
    if hi.y < 41. || lo.y > 101. {
        return false;
    }
    [
        (at(100., -178.), at(146., -142.)),
        (at(140., -22.), at(186., 26.)),
        (at(290., 74.), at(322., 102.)),
    ]
    .into_iter()
    .any(|(start, end)| lo.x < end.x && hi.x > start.x && lo.z < end.y && hi.z > start.y)
}

const WEST: [Vec2; 2] = [at(0., 0.), at(40., 0.)];

pub(super) fn distance(p: Vec2) -> f32 {
    let q = p - ORIGIN;
    if !(-60. ..=366.).contains(&q.x) || !(-190. ..=252.).contains(&q.y) {
        return f32::INFINITY;
    }
    ROAD.windows(2)
        .chain(SLIP.windows(2))
        .chain(HOSTEL.windows(2))
        .chain(QUARRY.windows(2))
        .chain(WEIGH.windows(2))
        .chain(HAUL.windows(2))
        .chain(BREACH.windows(2))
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
    if extent >= 46. && !(x >= 250. && x < 355. && (3. ..160.).contains(&z)) {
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
    let valley = lerp(old, surface, west * mjuk(46., 0., extent));
    // The lee terrace was cut flat for carts. Keep both approaches gradual
    // and leave the main pass at its existing grade.
    let terrace =
        mjuk(77., 102., x) * mjuk(184., 145., x) * mjuk(-119., -145., z) * mjuk(-201., -176., z);
    let shelf = lerp(valley, 94., terrace);
    let yard = mjuk(132., 141., x) * mjuk(201., 185., x) * mjuk(32., 24., z.abs());
    let shelf = lerp(shelf, 59., yard);
    // The former weighing yard was levelled for loaded carts. Feather
    // its edge into the spur and keep the original pass untouched.
    let weigh =
        mjuk(184., 199., x) * mjuk(260., 239., x) * mjuk(-137., -119., z) * mjuk(-76., -93., z);
    let shelf = lerp(shelf, 83., weigh);
    // The level shelf ends before the flooded ferry foundations.
    let quarry =
        mjuk(198., 216., x) * mjuk(270., 252., x) * mjuk(66., 106., z) * mjuk(190., 166., z);
    // Project the climb onto the diagonal of the ramp so carts use the
    // whole run. The old abrupt lip at the ferry end forced a climb.
    let rise = (x - 204.) * 0.62 + (170. - z) * 0.78;
    let ramp = 3. + 20.8 * mjuk(1., 43., rise);
    let cut = lerp(
        shelf,
        ramp,
        quarry * mjuk(0., 14., x - 204. + 0.45 * (170. - z)),
    );
    let outer = mjuk(208., 236., x) * mjuk(355., 323., x) * mjuk(3., 25., z) * mjuk(160., 132., z);
    if outer == 0. {
        return cut;
    }
    let top = mjuk(78., 46., z);
    let east = mjuk(250., 290., x);
    let blend = outer * top.max(mjuk(252., 266., x));
    let haul = 23.8 + 6. * east + 14.2 * mjuk(126., 100., z);
    let shoulder = lerp(haul, 54., top);
    // A fallen section opens a walkable breach to the discarded casting.
    // The east wall remains steep, but the low side drains to the quarry.
    let trench = mjuk(230., 238., x) * mjuk(292., 276., x) * mjuk(67., 81., z) * mjuk(110., 97., z);
    let floor = 23.8 - 11.8 * mjuk(240., 262., x);
    let face = lerp(lerp(cut, shoulder, blend), floor, trench);
    // Flat ledges follow the lost rails and finish before the cart road.
    let ledge = mjuk(252., 258., x) * mjuk(282., 274., x);
    let north = lerp(face, 53., ledge * mjuk(9., 4., (z - 56.).abs()));
    lerp(north, 29., ledge * mjuk(9., 4., (z - 116.).abs()))
}

pub(super) fn clear(p: Vec2) -> bool {
    let q = p - ORIGIN;
    distance(p) < 7.
        || ((-4. ..=206.).contains(&q.x) && q.y.abs() < 23.)
        || ((286. ..=326.).contains(&q.x) && (71. ..=107.).contains(&q.y))
        || ((213. ..=256.).contains(&q.x) && (105. ..=148.).contains(&q.y))
        || ((252. ..=278.).contains(&q.x)
            && ((50. ..=62.).contains(&q.y)
                || (80. ..=100.).contains(&q.y)
                || (110. ..=122.).contains(&q.y)))
        || q.distance_squared(vec2(122., 186.)) < 26. * 26.
        || q.distance_squared(vec2(84., -128.)) < 22. * 22.
        || ((98. ..=150.).contains(&q.x) && (-179. ..=-142.).contains(&q.y))
        || q.distance_squared(vec2(214., -105.)) < 26. * 26.
}

// Slots 0x600–0xbff of Cairnfall's district. The low nibble selects the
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
    put(0x800, Smedja, 148., -12., 1.15, 0.);
    put(0x801, Hydda, 160., -14., 0.98, 0.);
    put(0x802, Hydda, 164., 14., 1.08, PI);
    put(0x803, Stall, 178., 18., 1., PI);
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
    // Drovers' Rest. Guests follow two spare sets of salvaged rails
    // off the high pass. The hearth is shared even in a quiet season.
    put(0xa00, Stall, 108., -170., 1.2, 0.);
    put(0xa01, Hydda, 124., -170., 1.34, 0.);
    put(0xa02, Smedja, 136., -170., 1.1, 0.);
    put(0xa03, Hydda, 118., -150., 1.1, PI);
    put(0xa04, Hydda, 134., -150., 1., PI);
    put(0xa10, Lager, 126., -152., 0.86, 0.);
    put(0xa11, Mur, 126., -148., 1.1, 0.);
    put(0xa12, Mur, 116., -172., 1., 0.);
    put(0xa13, Waypost, 116., -168., 0.95, 0.);
    put(0xa15, Waypost, 144., -166., 1., 0.);
    put(0xa18, Waypost, 110., -150., 1., PI);
    put(0xa20, Glodlok, 94., -144., 1.2, 0.);
    put(0xa21, Glodlok, 102., -148., 1., 0.);
    put(0xa22, Glodlok, 144., -150., 1., 0.);
    put(0xa23, Glodlok, 154., -128., 1.2, 0.);
    put(0xa24, Gran, 112., -174., 1.35, 0.);
    put(0xa25, Gran, 140., -174., 1.12, 0.);
    put(0xa26, Gran, 130., -176., 1.4, 0.);
    put(0xa27, Gran, 104., -174., 1., 0.);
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
    // The broken stone face, cut blocks and empty cargo shelf explain where
    // the bridge material came from. The route itself remains unobstructed.
    put(0xb00, Sten, 250., 132., 1.5, 0.);
    put(0xb01, Sten, 250., 120., 1.4, 0.);
    put(0xb02, Mur, 248., 110., 1., N);
    put(0xb03, Mur, 248., 118., 1., N);
    put(0xb04, Lager, 224., 122., 1., PI);
    put(0xb05, Waypost, 226., 132., 1., N);
    put(0xb06, Obelisk, 248., 142., 1.3, 0.);
    put(0xb07, Glodlok, 228., 142., 1.1, 0.);
    put(0xb08, Glodlok, 226., 110., 1.1, 0.);
    // The weighing yard survives as an open ruin. Missing walls leave
    // two entrances; cargo and the signal stone show its old function.
    put(0xb10, Mur, 202., -112., 1., 0.);
    put(0xb11, Mur, 212., -110., 1., 0.);
    put(0xb12, Mur, 214., -96., 1., 0.);
    put(0xb13, Lager, 222., -98., 0.85, 0.);
    put(0xb14, Glodlok, 206., -100., 1.1, 0.);
    put(0xb15, Waypost, 194., -104., 0.9, 0.);
    put(0xb16, Obelisk, 236., -118., 1.15, 0.);
    put(0xb17, Sten, 240., -108., 1.1, 0.);
    put(0xb18, Glodlok, 208., -74., 1., 0.);
    put(0xb09, Gran, 222., 142., 1.1, 0.);
    // The wedge maker's hearth and the haulers' byre share the high lip.
    // Two matching sets of rails would once have taken the straight line.
    put(FORGE - BASE, Smedja, 318., 88., 1.28, N);
    put(BYRE - BASE, Stall, 294., 84., 1.14, -N);
    put(0xb62, Lager, 318., 96., 0.88, 0.);
    put(0xb63, Glodlok, 312., 96., 1.2, 0.);
    put(0xb64, Glodlok, 300., 76., 1.2, 0.);
    put(0xb65, Gran, 320., 80., 1.25, 0.);
    put(0xb66, Gran, 322., 82., 1.15, 0.);
    put(0xb20, Waypost, 296., 94., 1., -N);
    put(0xb21, Waypost, 316., 80., 1., N);
    put(0xb22, Waypost, 314., 94., 1., N);
    put(0xb28, Waypost, 294., 78., 1., -N);
    put(0xb29, Sten, 294., 90., 1.6, 0.);
    put(0xb2a, Sten, 294., 98., 1.2, 0.);
    put(0xb50, Sten, 266., 96., 1.4, 0.);
    put(0xb51, Sten, 274., 90., 1.2, 0.);
    put(0xb52, Mur, 270., 84., 1., 0.);
    put(0xb53, Waypost, 266., 84., 1., 0.);
    put(0xb54, Glodlok, 260., 96., 1.25, 0.);
    for (i, z) in [56., 116.].into_iter().enumerate() {
        let slot = 0xb30 + 16 * i as u32;
        put(slot, Mur, 262., z, 1., N);
        put(slot + 1, Mur, 270., z, 1., N);
        put(slot + 2, Glodlok, 258., z, 1.5, 0.);
    }
}

#[test]
fn cairnfall_addresses_cover_workrooms_and_do_not_shadow_existing_landings() {
    let v = super::super::Varld::ny();
    for (i, &(name, centre, radius)) in PLACES.iter().enumerate() {
        let y = v.hojd(centre.x, centre.y, false);
        assert!(y > 0. && y < 125., "{name} at {y}");
        for (_, other, r) in &PLACES[..i] {
            assert!(centre.distance(*other) > radius + r);
        }
        for ort in super::YTTRE {
            assert!(centre.distance(ort.mitt) > radius + 100.);
            for road in 0..2 {
                assert!(centre.distance(ort.mal(road)) > radius + 60.);
            }
        }
        for lift in super::super::regional_lifts() {
            assert!(centre.distance(vec2(lift.top.x, lift.top.z)) > radius + 12.);
        }
    }
    let mut objects = vec![];
    place(&mut objects);
    let mut ids = std::collections::HashSet::new();
    for (_, o) in objects {
        assert!(ids.insert(o.id), "duplicate Cairnfall object {:x}", o.id);
        if is_lodge(&o) {
            let (_, centre, radius) = PLACES[match o.id & 0xf00 {
                0xa00 => 0,
                0xb00 => 5,
                _ => 1,
            }];
            assert!(centre.distance(vec2(o.pos.x, o.pos.z)) < radius);
        }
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
        assert_eq!(ground(q), o.pos.y, "{o:?}");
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
