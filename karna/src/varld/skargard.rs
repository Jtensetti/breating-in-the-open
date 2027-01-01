//! Fixed islands and rest stops in The High Drift. Each index persists.
//! The chart suggests routes. Players can always leave them.
mod downs;
pub mod keel;
mod landforms;
mod loom;
pub mod springs;
use super::{Mark, Obj, Objekt};
use crate::brus::mjuk;
use crate::data::Sak;
use glam::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::sync::OnceLock;

/// Center XZ, base elevation and maximum radius in meters.
pub const OAR: [(f32, f32, f32, f32); 180] = [
    // Kite's End and the first outcrops.
    (120., 300., 330., 34.),   // 0
    (165., 262., 324., 15.),   // 1
    (196., 232., 318., 13.),   // 2
    (232., 214., 312., 18.),   // 3
    (-300., 250., 300., 22.),  // 4
    (-220., -330., 320., 24.), // 5
    (340., -260., 310., 22.),  // 6
    // Above the four pillars.
    (30., 975., 190., 18.),  // 7
    (-975., 30., 180., 18.), // 8
    (30., -975., 260., 18.), // 9
    (975., 30., 180., 18.),  // 10
    // Little Kettle.
    (0., 562., 240., 20.), // 11
    // North of the bell. The first leg descends, the second requires lift.
    (107., 235., 324., 13.),  // 12
    (91., 158., 355., 16.),   // 13
    (38., 111., 347., 10.),   // 14
    (190., 70., 355., 23.),   // 15
    (-86., 10., 416., 22.),   // 16
    (-6., -95., 342., 14.),   // 17
    (135., -179., 404., 12.), // 18
    // The Tiller above Leth.
    (400., 400., 285., 40.),   // 19
    (119., 421., 268., 22.),   // 20
    (-74., 704., 262., 52.),   // 21
    (-25., 834., 224., 23.),   // 22
    (-62., 304., 352., 34.),   // 23
    (-178., 223., 362., 49.),  // 24
    (-402., 149., 358., 37.),  // 25
    (-540., 86., 309., 18.),   // 26
    (-684., 118., 289., 39.),  // 27
    (-821., 54., 258., 23.),   // 28
    (60., -309., 352., 24.),   // 29
    (-57., -416., 322., 35.),  // 30
    (-26., -548., 347., 25.),  // 31
    (49., -697., 270., 24.),   // 32
    (96., -835., 286., 42.),   // 33
    (347., 128., 349., 38.),   // 34
    (495., 97., 335., 19.),    // 35
    (632., 32., 326., 34.),    // 36
    (772., 77., 298., 48.),    // 37
    (864., -38., 253., 17.),   // 38
    (312., 312., 291., 16.),   // 39
    (224., 410., 341., 27.),   // 40
    (191., -70., 371., 25.),   // 41
    (253., -97., 344., 23.),   // 42
    (226., -257., 365., 31.),  // 43
    (-141., -148., 365., 32.), // 44
    (-310., -157., 342., 30.), // 45
    (-344., -11., 331., 21.),  // 46
    // Northern passage from the pillar to the coast.
    (-24., -1119., 277., 55.), // 47
    (-31., -1262., 285., 41.), // 48
    (-15., -1404., 295., 50.), // 49
    (-31., -1548., 299., 30.), // 50
    (-75., -1691., 306., 73.), // 51
    (-89., -1834., 310., 59.), // 52
    (-52., -1976., 316., 30.), // 53
    (-12., -2118., 298., 17.), // 54
    (-11., -2261., 271., 20.), // 55
    (-19., -2404., 251., 33.), // 56
    (16., -2546., 229., 50.),  // 57
    // Sailmaker's Loft.
    (67., -2688., 193., 44.), // 58
    // Northwestern branch.
    (-205., -1774., 326., 46.),  // 59
    (-303., -1914., 329., 55.),  // 60
    (-422., -2017., 348., 73.),  // 61
    (-572., -2063., 352., 34.),  // 62
    (-700., -2150., 338., 34.),  // 63
    (-822., -2247., 299., 34.),  // 64
    (-985., -2271., 268., 34.),  // 65
    (-1146., -2297., 241., 17.), // 66
    // The Snow Sieve.
    (-1286., -2362., 197., 60.), // 67
    // Northeastern branch.
    (37., -1801., 318., 55.),   // 68
    (169., -1860., 329., 24.),  // 69
    (307., -1906., 339., 46.),  // 70
    (428., -1994., 347., 21.),  // 71
    (545., -2090., 324., 21.),  // 72
    (684., -2134., 325., 16.),  // 73
    (836., -2145., 299., 30.),  // 74
    (975., -2190., 304., 34.),  // 75
    (1103., -2259., 263., 28.), // 76
    (1248., -2288., 230., 30.), // 77
    // Fern Basket.
    (1402., -2294., 197., 61.), // 78
    // Eastern passage from the pillar to the coast.
    (1118., 23., 202., 50.),  // 79
    (1260., 60., 225., 45.),  // 80
    (1402., 113., 254., 33.), // 81
    (1544., 126., 270., 59.), // 82
    (1688., 100., 269., 16.), // 83
    (1831., 92., 288., 55.),  // 84
    (1973., 124., 280., 28.), // 85
    (2115., 145., 261., 59.), // 86
    (2258., 117., 264., 21.), // 87
    (2402., 71., 231., 33.),  // 88
    (2545., 63., 216., 20.),  // 89
    // Rain Jar.
    (2688., 67., 205., 57.), // 90
    // Northeastern branch.
    (1751., -25., 286., 20.),   // 91
    (1860., -128., 294., 20.),  // 92
    (1972., -229., 315., 47.),  // 93
    (2032., -356., 326., 73.),  // 94
    (2069., -494., 329., 59.),  // 95
    (2141., -615., 321., 16.),  // 96
    (2228., -728., 302., 16.),  // 97
    (2269., -864., 290., 30.),  // 98
    (2274., -1017., 258., 34.), // 99
    (2309., -1156., 228., 34.), // 100
    // Bowstring.
    (2362., -1286., 201., 59.), // 101
    // Southeastern branch.
    (1806., 204., 289., 30.),  // 102
    (1865., 335., 297., 41.),  // 103
    (1925., 465., 308., 34.),  // 104
    (2032., 574., 335., 59.),  // 105
    (2116., 693., 317., 73.),  // 106
    (2137., 842., 315., 59.),  // 107
    (2169., 985., 275., 21.),  // 108
    (2244., 1108., 256., 55.), // 109
    (2286., 1247., 236., 16.), // 110
    // Stone Kite.
    (2294., 1402., 209., 55.), // 111
    // Southern passage from the pillar to the coast.
    (79., 1121., 209., 16.),  // 112
    (81., 1264., 225., 21.),  // 113
    (60., 1406., 245., 24.),  // 114
    (71., 1550., 271., 30.),  // 115
    (110., 1696., 289., 59.), // 116
    (119., 1839., 286., 59.), // 117
    (76., 1980., 260., 50.),  // 118
    (32., 2121., 254., 34.),  // 119
    (26., 2264., 264., 73.),  // 120
    (29., 2407., 243., 20.),  // 121
    (-11., 2548., 219., 46.), // 122
    // Soot Garden.
    (-67., 2688., 197., 51.), // 123
    // Southeastern branch.
    (236., 1778., 309., 46.),  // 124
    (330., 1917., 314., 28.),  // 125
    (444., 2020., 329., 17.),  // 126
    (591., 2065., 328., 24.),  // 127
    (715., 2152., 333., 45.),  // 128
    (833., 2248., 293., 33.),  // 129
    (992., 2272., 267., 34.),  // 130
    (1150., 2297., 235., 30.), // 131
    // Painted Lip.
    (1286., 2362., 193., 53.), // 132
    // Southwestern branch.
    (-5., 1806., 307., 41.),    // 133
    (-141., 1865., 326., 45.),  // 134
    (-282., 1910., 324., 33.),  // 135
    (-407., 1997., 333., 34.),  // 136
    (-528., 2094., 326., 73.),  // 137
    (-669., 2137., 315., 41.),  // 138
    (-824., 2147., 308., 16.),  // 139
    (-966., 2191., 282., 59.),  // 140
    (-1098., 2260., 270., 55.), // 141
    (-1245., 2289., 230., 50.), // 142
    // Cistern Nine.
    (-1402., 2294., 201., 49.), // 143
    // Western passage from the pillar to the coast.
    (-1118., 32., 206., 41.),   // 144
    (-1259., -10., 230., 33.),  // 145
    (-1399., -68., 233., 17.),  // 146
    (-1541., -86., 268., 50.),  // 147
    (-1686., -65., 275., 21.),  // 148
    (-1829., -62., 266., 33.),  // 149
    (-1970., -99., 286., 45.),  // 150
    (-2112., -125., 274., 28.), // 151
    (-2256., -102., 263., 17.), // 152
    (-2402., -61., 243., 46.),  // 153
    (-2545., -58., 221., 21.),  // 154
    // The Upper House.
    (-2688., -67., 209., 45.), // 155
    // Southwestern branch.
    (-1758., 68., 289., 20.),   // 156
    (-1882., 175., 307., 17.),  // 157
    (-1994., 288., 322., 34.),  // 158
    (-2044., 432., 321., 17.),  // 159
    (-2098., 574., 327., 21.),  // 160
    (-2195., 694., 294., 45.),  // 161
    (-2262., 829., 296., 46.),  // 162
    (-2272., 993., 259., 55.),  // 163
    (-2303., 1147., 231., 28.), // 164
    // The Wicker Ark.
    (-2362., 1286., 205., 47.), // 165
    // Northwestern branch.
    (-1804., -173., 290., 21.),  // 166
    (-1863., -307., 299., 59.),  // 167
    (-1923., -441., 309., 16.),  // 168
    (-2031., -554., 319., 59.),  // 169
    (-2115., -677., 336., 45.),  // 170
    (-2136., -828., 307., 41.),  // 171
    (-2169., -975., 299., 17.),  // 172
    (-2244., -1102., 260., 30.), // 173
    (-2286., -1244., 238., 24.), // 174
    // Sun Lens.
    (-2294., -1402., 193., 62.), // 175
    // The shepherds' branch north of Marlpit Green.
    (-1504., -224., 305., 12.),  // 176 Old Wick
    (-1504., -448., 340., 196.), // 177 Bellwether Downs
    (-1504., -702., 395., 25.), // 178 Pinchgate
    (-1504., -1056., 456., 316.), // 179 The Crooked Loom
];

/// Islands above the harbors, clockwise from the north per W-09.
pub const REDERIER: [&str; 12] = [
    "Sailmaker's Loft",
    "Fern Basket",
    "Bowstring",
    "Rain Jar",
    "Stone Kite",
    "Painted Lip",
    "Soot Garden",
    "Cistern Nine",
    "The Wicker Ark",
    "The Upper House",
    "Sun Lens",
    "The Snow Sieve",
];

/// The first twelve routes connect Kite's End to the harbor islands.
/// Additional routes connect the inner branches.
pub const FLYGLEDER: &[&[usize]] = &[
    &[
        0, 12, 13, 14, 16, 17, 18, 29, 30, 31, 32, 33, 9, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56,
        57, 58,
    ],
    &[
        0, 12, 13, 14, 16, 17, 18, 29, 30, 31, 32, 33, 9, 47, 48, 49, 50, 51, 68, 69, 70, 71, 72,
        73, 74, 75, 76, 77, 78,
    ],
    &[
        0, 1, 2, 3, 34, 35, 36, 37, 38, 10, 79, 80, 81, 82, 83, 91, 92, 93, 94, 95, 96, 97, 98, 99,
        100, 101,
    ],
    &[
        0, 1, 2, 3, 34, 35, 36, 37, 38, 10, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90,
    ],
    &[
        0, 1, 2, 3, 34, 35, 36, 37, 38, 10, 79, 80, 81, 82, 83, 102, 103, 104, 105, 106, 107, 108,
        109, 110, 111,
    ],
    &[
        0, 20, 11, 21, 22, 7, 112, 113, 114, 115, 116, 124, 125, 126, 127, 128, 129, 130, 131, 132,
    ],
    &[
        0, 20, 11, 21, 22, 7, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123,
    ],
    &[
        0, 20, 11, 21, 22, 7, 112, 113, 114, 115, 116, 133, 134, 135, 136, 137, 138, 139, 140, 141,
        142, 143,
    ],
    &[
        0, 23, 24, 4, 25, 26, 27, 28, 8, 144, 145, 146, 147, 148, 156, 157, 158, 159, 160, 161,
        162, 163, 164, 165,
    ],
    &[
        0, 23, 24, 4, 25, 26, 27, 28, 8, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155,
    ],
    &[
        0, 23, 24, 4, 25, 26, 27, 28, 8, 144, 145, 146, 147, 148, 166, 167, 168, 169, 170, 171,
        172, 173, 174, 175,
    ],
    &[
        0, 12, 13, 14, 16, 17, 18, 29, 30, 31, 32, 33, 9, 47, 48, 49, 50, 51, 59, 60, 61, 62, 63,
        64, 65, 66, 67,
    ],
    &[3, 39, 19, 40, 20],
    &[15, 13],
    &[15, 3],
    &[15, 41, 18],
    &[15, 42, 6],
    &[6, 43, 18],
    &[16, 44, 5],
    &[5, 30],
    &[5, 45, 46, 25],
    &[14, 15],
    &[12, 1],
    &[0, 2],
    &[147, downs::WICK, downs::DOWNS, loom::GATE, loom::LOOM],
];

/// The vent marks the center of the updraft. The air column still
/// reaches the center of each island north of the bell.
pub fn vindbrunn(i: usize) -> Option<Vec3> {
    let &(x, z, y, _) = OAR.get(i)?;
    let (dx, dz) = match i {
        0 => (23., -5.),
        11 => (6., -9.),
        12 | 13 => (0., 0.),
        14 => (0., -3.4),
        _ => match i % 4 {
            0 => (3.9, -1.6),
            1 => (-3.8, -1.8),
            2 => (-1.9, -3.8),
            _ => (1.3, -4.1),
        },
    };
    Some(vec3(x + dx, y, z + dz))
}

/// A second vent near the southern coast lets travelers take off
/// without crossing the settlement on large islands.
pub fn bryggbrunn(i: usize) -> Option<Vec3> {
    let &(x, z, y, r) = OAR.get(i)?;
    if i < 19 || r < 30. {
        return None;
    }
    Some(vec3(x + 0.12 * r, y, z + 0.65 * r))
}

// Preserve the measured shores of the first landing strip, the docks
// and the first two gliding trials. The other chains follow their own
// rock strike. Cliff meshes, footing, sight lines and settlements use
// the same coastline.
pub fn strandradie(i: usize, q: Vec2) -> f32 {
    let r = OAR[i].3;
    if i <= 13 {
        return r;
    }
    let a = q.normalize_or(Vec2::X);
    if i == downs::WICK {
        return r * (0.90 + 0.08 * a.x * a.x - 0.02 * a.y);
    }
    if i == downs::DOWNS {
        return r * downs::coast(a);
    }
    if i == loom::LOOM { return r * loom::coast(a); }
    if i == loom::GATE {
        // Pinchgate's surveyed notch above the shepherds' branch.
        return r * (0.85 + 0.078 * (2. * a.y * a.y - 1.)
            + 0.046 * a.y * (4. * a.y * a.y - 3.) + 0.026 * a.x);
    }
    r * landforms::coast(i, a)
}

/// The oldest quays, market and brook on Kite's End follow surveyed
/// ground. Rise behind them in broken ridges, keeping their feet level.
fn orchard_ridges(q: Vec2) -> f32 {
    let knoll = |x, z, width| mjuk(width, 0., q.distance(vec2(x, z)));
    // Nothing rises behind the bell. It stands against the open sky.
    let mut h = knoll(-25., -12., 10.) * 3.8
        + knoll(19., -20., 13.) * 5.7
        + knoll(25., 14., 10.) * 4.1
        + knoll(11., 25., 10.) * 2.8;
    if h <= 0. { return 0.; }
    h *= mjuk(3., 7., (q.y - 7.).abs()) * mjuk(3.4, 6., q.distance(vec2(23., -5.)));
    // The path forks beyond the bell. One branch runs due north to the
    // bridge, the other west of the orchard to the departure shelf.
    if q.y < -3. {
        let fork = (q.y + 3.) * (5. / 19.);
        let lane = ((q.x + 5.).abs() - fork.abs()).abs();
        h *= mjuk(2.3, 7.5, lane);
    }
    for &(kind, x, z, _, size) in crate::gard::PLATS {
        let d = q - vec2(x - 120., z - 300.);
        if d.length_squared() > 49. { continue; }
        let foot = size * match kind { "mill" => 2.65, "market" => 1.65, _ => 0.8 };
        h *= mjuk(foot, foot + 3.4, d.length());
    }
    h
}

/// Wind-scoured spines, saddles and shelves rise either side of the
/// landing. The same profile serves footsteps, sight lines and drawing.
pub fn o_relief(i: usize, q: Vec2) -> f32 {
    let r = OAR[i].3;
    let shaped = if i == 0 { crate::back::garden(q) } else { 0. };
    if q.length_squared() <= 49. { return shaped; }
    let a = q / r;
    let d = q.length();
    let rim = strandradie(i, q) - d;
    if rim <= 0. { return 0.; }
    if i == downs::DOWNS {
        let hill = downs::ridges(q) * mjuk(0., 26., rim);
        return downs::BROOK.carve(q, hill);
    }
    if i == loom::LOOM { return loom::relief(q, rim); }
    let hill = |x, z, width| mjuk(width, 0., a.distance(vec2(x, z)));
    let side = if i % 2 == 0 { 1. } else { -1. };
    let high = if i == 0 {
        orchard_ridges(q)
    } else if i <= 13 {
        let flank = if i == 11 { -1. } else { side };
        let crown = hill(0.50 * flank, -0.44, 0.49)
            + hill(-0.56, 0.29, 0.42) * 0.66
            + hill(-0.27 * flank, -0.68, 0.32) * 0.75;
        // Little Kettle has a surveyed lift platform west of its bell.
        let path = if i == 11 {
            mjuk(0., -0.20, a.x) * mjuk(1.9, 5.2, q.y.abs())
        } else { 1. };
        r * 0.205 * crown * path
    } else {
        let crown = if i == downs::WICK || i == loom::GATE {
            let peaks = if i == downs::WICK {
                hill(-0.46, 0.18, 0.58) + hill(0.13, -0.54, 0.40) * 0.70
            } else {
                hill(-0.14, -0.51, 0.49) + hill(0.49, 0.08, 0.41) * 0.84
            };
            let shoulder = hill(-0.18, -0.61, 0.32) + hill(-0.50, 0.03, 0.45);
            r * 0.207 * (peaks + 0.24 * shoulder)
        } else {
            landforms::crown(i, a)
        };
        // Leave the entire southern path clear between the two vents.
        let path = mjuk(0.155, 0.365, (a.x - 0.07).abs().max(0.1 - a.y));
        crown * path
    };
    let mut land = 0.;
    if high > 0. {
        let vein = crate::brus::brus(a.x * 5.3 + i as f32 * 2.1, a.y * 6.7);
        let shelf = (vein - 0.5).abs() * 0.54 + 0.85;
        land = high * shelf * mjuk(7., (r * 0.42).max(10.3), d) * mjuk(0., r * 0.21, rim);
    }
    if let Some(s) = springs::island_spring(i) {
        land = s.carve(q, land) * mjuk(7., 8., d) * mjuk(0., 1.35, rim);
    }
    land + shaped
}

pub fn o_normal(i: usize, q: Vec2) -> Vec3 {
    let h = |x, z| super::o_relief(i, q + vec2(x, z));
    vec3(h(-0.25, 0.) - h(0.25, 0.), 0.5, h(0., -0.25) - h(0., 0.25)).normalize()
}

/// Snow, ash and sand have different sliding friction. Each climate
/// follows the coast below, with sheltered greenery at rest stops.
pub fn o_marktyp(i: usize, q: Vec2) -> Mark {
    let (x, z, _, r) = OAR[i];
    if i == 0 && crate::back::pool_bank(q) < 0.45 { return Mark::Grus; }
    if let Some(s) = springs::island_spring(i) {
        if s.wet(q) { return Mark::Vatten; }
        if s.crossing(q) { return Mark::Sten; }
        // Keep the crossing bed firm. Broken fragments settle near the
        // spring eye and the slowing outflow leaves a mud rim downstream.
        let bank = s.bank(q);
        if bank < 1.24 {
            if s.along(q) > 0.49 { return Mark::Lera; }
            if s.along(q) < -0.43 { return Mark::Grus; }
            if bank < 0.78 { return Mark::Sten; }
        }
    }
    if i == downs::DOWNS {
        return downs::surface(q, o_relief(i, q));
    }
    if i == loom::LOOM { return loom::surface(q, o_relief(i,q)); }
    if i == downs::WICK {
        return Mark::Sten;
    }
    if i <= 13 {
        let height = o_relief(i, q);
        return if height > r * 0.126 { Mark::Sten }
            else if height > r * 0.066 { Mark::Ljung } else { Mark::Gras };
    }
    let d = q.length();
    if d < 3. || d < r * 0.24 {
        return Mark::Gras;
    }
    if i == 14 || o_relief(i, q) > 0.105 * r {
        return Mark::Sten;
    }
    let skydd = q.x + 0.3 * q.y > r * 0.42;
    if z < -860. && !skydd {
        Mark::Sno
    } else if z > 860. && !skydd {
        Mark::Aska
    } else if x > 860. && !skydd {
        Mark::Sand
    } else if x < -860. && !skydd {
        Mark::Moss
    } else if i % 5 == 1 && q.x < 0. {
        Mark::Ljung
    } else {
        Mark::Gras
    }
}

// Movement and chemistry share an immutable spatial index.
// Each cell lists overlapping islands with a margin for climbers.
const SIDA: f32 = 128.;
const MARGINAL: f32 = 8.;
fn ruta(x: f32) -> i32 {
    (x / SIDA).floor() as i32
}
pub(crate) fn nara(p: Vec3, marginal: f32, mut f: impl FnMut(usize)) {
    if marginal > MARGINAL {
        for i in 0..OAR.len() {
            f(i);
        }
        return;
    }
    static FACK: OnceLock<HashMap<(i32, i32), Vec<usize>>> = OnceLock::new();
    let map = FACK.get_or_init(|| {
        let mut v = HashMap::<_, Vec<_>>::new();
        for (i, &(x, z, _, r)) in OAR.iter().enumerate() {
            let d = r + MARGINAL;
            for k in ruta(x - d)..=ruta(x + d) {
                for j in ruta(z - d)..=ruta(z + d) {
                    v.entry((k, j)).or_default().push(i);
                }
            }
        }
        v
    });
    if let Some(ix) = map.get(&(ruta(p.x), ruta(p.z))) {
        for &i in ix {
            f(i);
        }
    }
}

/// How far below the lawn the solid island starts. The pool on Kite's End is
/// the one bed dug into it.
pub(crate) fn dip(i: usize, q: Vec2) -> f32 {
    if i == 0 && crate::back::pool_bank(q) < 0.5 { 1.2 } else { 0. }
}

pub(crate) fn fot(p: Vec3) -> Option<(usize, Vec2)> {
    if p.y < 150. {
        return None;
    }
    let mut under = None;
    nara(p, 0., |i| {
        let (x, z, y, r) = OAR[i];
        let q = vec2(p.x - x, p.z - z);
        if p.y >= y - 0.5 - dip(i, q)
            && q.length_squared() < r * r
            && q.length_squared() < strandradie(i, q).powi(2)
        {
            under = Some((i, q));
        }
    });
    under
}

// Resource veins use their own range of IDs. Frostglass chills
// the tongs. Deepglow remains exclusive to the Underfold.
const ADER: u32 = 0xd701_0000;
pub(super) fn fynd(obj: &Obj) -> Option<Sak> {
    if obj.id & 0xffff_0000 != ADER {
        return None;
    }
    match obj.sort {
        Objekt::Sten => Some(Sak::Malm),
        Objekt::Kristall => Some(Sak::Frostglas),
        _ => None,
    }
}

fn ader(i: usize) -> Option<Obj> {
    let (x, z, y, r) = OAR[i];
    let (sort, q) = match i {
        downs::DOWNS => (Objekt::Sten, vec2(-0.62, 0.08)),
        13 => (Objekt::Kristall, vec2(0., -0.65)),
        18 => (Objekt::Sten, vec2(-0.49, 0.42)),
        _ if r >= 30. && z < -860. => (Objekt::Kristall, vec2(0.03, -0.61)),
        _ if r >= 30. && z > 860. => (Objekt::Sten, vec2(0.03, -0.61)),
        _ => return None,
    };
    let q = q * r;
    Some(Obj {
        sort,
        pos: vec3(x + q.x, y + o_relief(i, q), z + q.y),
        s: 1.04,
        rot: q.x.atan2(-q.y),
        id: ADER | i as u32,
    })
}

/// The original harvestable trees retain their IDs in platsobjekt.
/// New IDs depend on the island and slot, independent of other islands.
pub(crate) fn utrusta(v: &mut Vec<(bool, Obj)>) {
    use Objekt::*;
    for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
        let first = v.len();
        if let Some(obj) = ader(i) {
            v.push((false, obj));
        }
        let nav = vec3(x, y, z);
        let mut nr = 0;
        let mut satt = |sort, dx, dz, s| {
            nr += 1;
            let q = vec2(dx, dz) * r;
            let pos = nav + vec3(q.x, o_relief(i, q), q.y);
            v.push((
                false,
                Obj {
                    sort,
                    pos,
                    s,
                    rot: q.x.atan2(-q.y),
                    id: 0xd700_0000 | ((i as u32) << 8) | nr,
                },
            ));
        };
        // Existing grates keep their slots in the original object list.
        if !(11..=18).contains(&i) {
            let b = vindbrunn(i).unwrap() - nav;
            satt(Andhal, b.x / r, b.z / r, 1.);
        }
        if let Some(b) = bryggbrunn(i) {
            satt(Andhal, (b.x - x) / r, (b.z - z) / r, 1.);
            satt(Glodlok, 0.27, 0.57, 1.3);
        }
        if matches!(i, loom::GATE | loom::LOOM) {
            loom::lots(i, |sort, dx, dz, scale| satt(sort, dx / r, dz / r, scale));
            continue;
        }
        if matches!(i, downs::WICK | downs::DOWNS) {
            // The surveyed settlements include their own workstations.
            // Reapplying the standard lots would fill the pass and the rock.
            downs::settlement(i, |sort, dx, dz, scale| satt(sort, dx / r, dz / r, scale));
            continue;
        }
        // Keep the southern landing strip and the courier's position
        // clear of obstacles.
        match i {
            0 => {
                satt(Glodlok, 0.72, -0.23, 1.15);
            }
            1..=6 => {
                satt(if i % 2 == 0 { Lager } else { Sten }, -0.44, 0.29, 1.1);
                satt(if i == 4 { Hydda } else { Lov }, -0.48, -0.39, 1.1);
                satt(Askvaxt, 0.32, -0.39, 0.9);
                if i == 1 || i == 3 {
                    satt(Lager, -0.215, 0.55, 0.92);
                }
            }
            7..=10 => {
                satt([Torn, Hydda, Torn, Stall][i - 7], -0.56, -0.07, 1.);
                satt(Lager, 0.39, -0.47, 1.);
                satt(Gran, -0.2, 0.6, 1.2);
            }
            11 => {
                satt(Hydda, 0.42, 0.01, 1.15);
                satt(Sten, -0.27, -0.58, 1.3);
                satt(Lov, -0.23, 0.46, 0.86);
            }
            12 => {
                satt(Torn, 0.62, 0.02, 0.8);
                satt(Glodlok, -0.44, -0.39, 1.1);
                // Fen's cooking fire sits beside the landing. Even during
                // a lull its smoke rises on the approach from Kite's End.
                satt(Lager, 0.33, 0.51, 1.);
            }
            13 => {
                satt(Smedja, -0.55, -0.25, 1.);
                satt(Sten, 0.62, -0.07, 0.93);
            }
            14 => {
                for (u, w, h) in [(-0.49, -0.43, 1.25), (0.52, 0.15, 1.45), (0.41, 0.44, 0.66)] {
                    satt(Sten, u, w, h);
                }
                satt(Lager, -0.36, 0.49, 0.76);
            }
            15 => {
                satt(Hydda, -0.47, -0.24, 1.16);
                satt(Hydda, 0.43, 0.21, 0.98);
                for k in 0..4 {
                    satt(Lov, -0.4 + 0.18 * k as f32, -0.39, 0.85);
                }
                satt(Lager, -0.23, 0.42, 1.);
            }
            16 => {
                satt(Torn, -0.48, -0.29, 1.45);
                satt(Obelisk, 0.5, 0.16, 0.68);
                satt(Glodlok, 0.33, 0.33, 1.35);
                satt(Glodlok, -0.27, 0.35, 1.35);
            }
            17 => {
                satt(Stall, 0.48, 0.15, 1.);
                satt(Lager, -0.32, 0.42, 0.95);
                satt(Askvaxt, 0.36, 0.43, 1.1);
            }
            18 => {
                satt(Smedja, 0.47, 0.19, 0.92);
                satt(Sten, -0.49, -0.41, 1.14);
                satt(Lager, -0.22, 0.56, 0.95);
            }
            _ => {
                let hamn = FLYGLEDER[..12].iter().any(|led| led.last() == Some(&i));
                let typ = if hamn || i == 19 {
                    0
                } else {
                    (i * 7 + (r as usize / 4)) % 6
                };
                let trad = if z < -860. {
                    Gran
                } else if x < -860. {
                    Palm
                } else if z > 860. {
                    Dod
                } else if x > 860. {
                    Svamptrad
                } else {
                    Lov
                };
                match typ {
                    // Cargo landing, beacon and two sheds.
                    0 => {
                        satt(Torn, -0.49, 0.1, 1.25);
                        satt(Hydda, 0.48, 0.19, 1.);
                        if r >= 30. {
                            satt(Hydda, 0.32, -0.36, 1.2);
                            satt(Stall, -0.35, -0.35, 1.1);
                        }
                        if hamn {
                            satt(Smedja, -0.23, 0.37, 1.);
                        }
                        satt(Lager, 0.3, 0.4, 1.);
                    }
                    // Quarry with a working forge.
                    1 => {
                        satt(Smedja, 0.51, 0.22, 1.);
                        for (j, h) in [1.32, 0.79, 1.01].into_iter().enumerate() {
                            satt(Sten, -0.48, 0.22 - j as f32 * 0.19, h);
                        }
                        satt(Lager, 0.4, -0.3, 0.82);
                    }
                    // Sheltered groves between the houses.
                    2 => {
                        if r >= 24. {
                            satt(Hydda, -0.45, 0.2, 0.93);
                        }
                        for j in 0..4 {
                            satt(trad, 0.46, 0.31 - j as f32 * 0.22, 1. + j as f32 * 0.16);
                        }
                    }
                    3 => {
                        satt(Stall, -0.46, 0.21, 1.);
                        satt(Lager, 0.46, -0.05, 1.);
                        satt(Askvaxt, 0.38, 0.33, 0.86);
                    }
                    // Abandoned station with a row of lights.
                    4 => {
                        satt(Obelisk, 0.4, -0.36, 1.25);
                        for j in 0..3 {
                            satt(
                                Glodlok,
                                -0.42,
                                -0.2 + 0.27 * j as f32,
                                1.3 - j as f32 * 0.21,
                            );
                        }
                    }
                    _ => {
                        satt(trad, 0.44, 0.19, 1.75);
                        satt(Sten, 0.45, -0.31, 1.3);
                        satt(Sten, -0.39, 0.32, 0.8);
                    }
                }
                if r >= 30. {
                    for (j, (u, w)) in [
                        (-0.45, 0.42),
                        (-0.30, 0.49),
                        (-0.24, -0.52),
                        (0.22, -0.52),
                        (0.48, -0.01),
                    ]
                    .into_iter()
                    .enumerate()
                    {
                        satt(
                            if j == 2 && typ == 1 { Sten } else { trad },
                            u,
                            w,
                            0.78 + 0.67 * crate::brus::hash(i as i32, j as i32),
                        );
                    }
                }
                // A place to bake beside Breadboard's supper table.
                if i == 117 {
                    satt(Lager, 0.02, 0.14, 1.);
                }
            }
        }
        crate::island_life::dress(i, first, v);
    }
    // Last, so every older object keeps its place in the list.
    keel::light(v);
}

#[cfg(test)]
mod journeys;

#[cfg(test)]
mod prov {
    use super::*;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, knapp, steg};
    use crate::varld::{Varld, YTTRE, o_hojd, vind};

    pub(super) fn landning(i: usize) -> Vec3 {
        let (x, z, y, r) = OAR[i];
        let (dx, dz) = match i {
            // Clear of the bell gate, ten metres tall on its brow.
            0 => (0., -20.),
            11 => (8., 5.),
            12 | 13 => (0., 7.),
            _ => (0.05 * r, 0.42 * r),
        };
        vec3(x + dx, y, z + dz)
    }

    #[test]
    fn island_cooking_fires_give_local_lift_when_vents_are_quiet() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v, rum: &Rum::Varld, tid: 28., extra: &[],
            falt: &|_, _| None, borta: &|_| false,
        };
        let mut sites = Vec::new();
        for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
            v.objekt_nara(vec3(x, y, z), r, |obj| {
                if obj.sort != Objekt::Lager || fot(obj.pos).map(|p| p.0) != Some(i) { return; }
                let p = obj.pos;
                sites.push(i);
                let centre = o.uppvind(p + Vec3::Y);
                let rim = o.uppvind(p + vec3(2.2 * obj.s, 1., 0.));
                assert!(centre > 6. && centre < 9., "fire {i}: {centre}");
                assert!(rim > 0. && rim < centre, "fire {i}: {rim}");
                assert_eq!(o.uppvind(p + Vec3::Y * 19. * obj.s), 0.);
                assert_eq!(o.uppvind(p - Vec3::Y), 0.);
                assert_eq!(o.uppvind(p.with_y(40.)), 0.);
                assert_eq!(o.uppvind(p + Vec3::X * 3. * obj.s), 0.);
            });
        }
        sites.dedup();
        assert!(sites.len() >= 107, "only {} islands with hearths", sites.len());
        assert!([0, 1, 3, 11, 12, 13, 117].iter().all(|i| sites.contains(i)));
        assert_eq!(o.uppvind(vindbrunn(12).unwrap()), 0.);
    }

    #[test]
    fn reedwake_pot_can_lift_an_open_wing_but_never_a_walker() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v, rum: &Rum::Varld, tid: 28., extra: &[],
            falt: &|_, _| None, borta: &|_| false,
        };
        let p = vindbrunn(12).unwrap() + vec3(4.29, 0., 6.63);
        let mut walker = Kropp { pos: p + Vec3::X, ork: 100., ..Default::default() };
        let mut wing = walker;
        let mut control = walker;
        control.pos = vindbrunn(12).unwrap();
        let open = Indata { knappar: knapp::HOPP, ..Default::default() };
        let mut peak: f32 = 0.;
        for _ in 0..180 {
            steg(&mut walker, &MANNISKA, &Indata::default(), &o, false, crate::DT);
            steg(&mut wing, &MANNISKA, &open, &o, false, crate::DT);
            steg(&mut control, &MANNISKA, &open, &o, false, crate::DT);
            peak = peak.max(wing.pos.y - p.y);
        }
        assert_eq!(walker.lage, Lage::Mark);
        assert_eq!(walker.pos.y, p.y);
        assert!(control.pos.y - p.y < 2.);
        assert_eq!(wing.lage, Lage::Glid);
        assert!((14.5..18.).contains(&peak), "peak {peak}");
    }

    #[test]
    fn tomter_och_brunnar_ryms_pa_oarna() {
        let v = Varld::ny();
        let mut fel = Vec::new();
        for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
            if y - crate::varld::klippdjup(r, i) < 120. {
                fel.push(format!("keel too low on island {i}"));
            }
            let mut hus = vec![];
            v.objekt_nara(vec3(x, y, z), r, |o| {
                if fot(o.pos).map(|p| p.0) != Some(i) {
                    return;
                }
                let radie = match o.sort {
                    Objekt::Andhal => 2.65,
                    _ => {
                        if let Some(h) = o.hinder() {
                            h.r
                        } else {
                            return;
                        }
                    }
                };
                let q = vec2(o.pos.x - x, o.pos.z - z);
                if q.length() + radie > strandradie(i, q) {
                    fel.push(format!(
                        "island {i} {:?} shore {:.2}",
                        o.sort,
                        strandradie(i, q) - q.length() - radie
                    ));
                }
                for &(annan, ref mitt, bredd) in &hus {
                    let d: f32 = q.distance(*mitt) - radie - bredd;
                    if d < 0. {
                        fel.push(format!("island {i} {:?} {:?} {d:.2}", o.sort, annan));
                    }
                }
                hus.push((o.sort, q, radie));
            });
        }
        assert!(fel.is_empty(), "{}", fel.join("\n"));
    }

    #[test]
    fn brunnar_och_bud_star_fritt_pa_marken() {
        let v = Varld::ny();
        for i in 0..OAR.len() {
            for p in [vindbrunn(i), bryggbrunn(i), Some(landning(i))]
                .into_iter()
                .flatten()
            {
                assert_eq!(fot(p).map(|(nr, _)| nr), Some(i));
                assert_eq!(o_hojd(p), Some(p.y), "island {i} at {p}");
                v.objekt_nara(p, 6., |obj| {
                    if let Some(h) = obj.hinder() {
                        if p.y < h.y1 && p.y + MANNISKA.h > h.y0 {
                            assert!(
                                h.avst(p.x, p.z).0 >= MANNISKA.r,
                                "island {i} at {p}, obstacle {obj:?}"
                            );
                        }
                    }
                });
            }
        }
    }

    #[test]
    fn uppdragsgivare_pa_oarna_har_fast_mark_och_plats() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: 12.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut antal = 0;
        for uppdrag in crate::uppdrag::alla() {
            let p = uppdrag.pos;
            if p.y < 150. {
                continue;
            }
            antal += 1;
            assert_eq!(o_hojd(p), Some(p.y), "{}", uppdrag.namn);
            let mut hinder = vec![];
            o.hinder(p, MANNISKA.r, &mut hinder);
            for h in hinder {
                assert!(
                    h.y1 <= p.y || h.y0 >= p.y + MANNISKA.h || h.avst(p.x, p.z).0 >= MANNISKA.r,
                    "{} at {p} inside obstacle {}",
                    uppdrag.namn,
                    h.id
                );
            }
        }
        assert!(antal >= 9);
    }

    #[test]
    fn arbetsplatserna_ger_ratt_ravara_och_fynden_har_egna_nummer() {
        let v = Varld::ny();
        let mut fynd = std::collections::BTreeSet::new();
        let mut malm = 0;
        let mut glas = 0;
        for i in 0..OAR.len() {
            let (x, z, y, r) = OAR[i];
            let mut sten = 0;
            let mut ved = 0;
            v.objekt_nara(vec3(x, y, z), r, |o| {
                if fot(o.pos).map(|p| p.0) != Some(i) {
                    return;
                }
                assert!(fynd.insert(o.id), "duplicate ID on island {i}");
                match o.ger() {
                    Some(Sak::Sten) => sten += 1,
                    Some(Sak::Tra) => ved += 1,
                    Some(Sak::Frostglas) => glas += 1,
                    Some(Sak::Malm) => malm += 1,
                    Some(Sak::Djupglod) => panic!("deepglow on island {i}"),
                    _ => {}
                }
            });
            if i == 14 {
                assert!(sten >= 3);
            }
            if i == 15 {
                assert!(ved >= 4);
            }
        }
        assert!(malm > 12 && glas > 12);
        assert_eq!(ader(13).unwrap().ger(), Some(Sak::Frostglas));
        assert_eq!(ader(18).unwrap().ger(), Some(Sak::Malm));
    }

    // Start rested at the vent with the standard wing. The pilot uses
    // only direction and jump, correcting for wind, gaining altitude,
    // folding the wing for steep descents and braking before landing.
    // Neither the body nor the weather is overridden.
    fn provflyg(v: &Varld, start: Vec3, i: usize) -> Result<(), String> {
        let mal = landning(i);
        let xz = |p: Vec3| vec2(p.x, p.z);
        let hojdmarginal = 16. + 0.23 * xz(start).distance(xz(mal));
        let topp = (mal.y + hojdmarginal).max(start.y + 13.);
        let mut k = Kropp {
            pos: start,
            ork: MANNISKA.maxork,
            ..Default::default()
        };
        let mut lyft = true;
        let mut hogst = start.y;
        for j in 0..30 * 45 {
            let tid = 4. + j as f64 / 30.;
            let o = Omgivning {
                varld: v,
                rum: &Rum::Varld,
                tid,
                extra: &[],
                falt: &|_, _| None,
                borta: &|_| false,
            };
            if k.pos.y >= topp {
                lyft = false;
            }
            let d = xz(if lyft { start } else { mal }) - xz(k.pos);
            let dyk = !lyft && d.length() < 5. && k.pos.y > mal.y + 17.;
            let vinkel = if dyk {
                Vec2::ZERO
            } else {
                vind(k.pos, tid) * (2. / 10.5)
            };
            let ind = Indata {
                dir: (d * 0.36 - vinkel).clamp_length_max(1.),
                knappar: if dyk { 0 } else { knapp::HOPP },
                ..Default::default()
            };
            steg(&mut k, &MANNISKA, &ind, &o, false, crate::DT);
            hogst = hogst.max(k.pos.y);
            if k.lage == Lage::Mark || (!lyft && k.pos.y < mal.y - 0.6) {
                if k.lage == Lage::Mark
                    && k.duns < 10.
                    && k.pos.distance(mal) < 2.
                    && fot(k.pos).map(|p| p.0) == Some(i)
                {
                    return Ok(());
                }
                break;
            }
        }
        Err(format!(
            "from {start} to island {i} at {mal}, peak {hogst:.1}/{topp:.1}, end {} {:?} impact {:.2}",
            k.pos, k.lage, k.duns
        ))
    }

    #[test]
    fn fran_kites_end_nar_man_varje_o_och_tolv_skilda_kusthamnar() {
        let mut nabo = vec![Vec::<usize>::new(); OAR.len()];
        for led in FLYGLEDER {
            assert!(led.len() >= 2);
            for par in led.windows(2) {
                assert_ne!(par[0], par[1]);
                nabo[par[0]].push(par[1]);
                nabo[par[1]].push(par[0]);
            }
        }
        let mut sedd = [false; OAR.len()];
        let mut ko = vec![0];
        while let Some(i) = ko.pop() {
            if sedd[i] {
                continue;
            }
            sedd[i] = true;
            ko.extend_from_slice(&nabo[i]);
        }
        for (i, nadd) in sedd.iter().enumerate() {
            assert!(nadd, "missing route to island {i}");
        }
        let mut slut = std::collections::BTreeSet::new();
        for (i, ort) in YTTRE.iter().enumerate() {
            let led = FLYGLEDER[i];
            assert_eq!(led[0], 0);
            let hamn = *led.last().unwrap();
            assert!(slut.insert(hamn));
            let (x, z, _, _) = OAR[hamn];
            assert!(vec2(x, z).distance(ort.mitt) < 100., "{}", REDERIER[i]);
        }
    }

    #[test]
    fn alla_leder_bar_at_bada_hall_med_vanlig_vinge() {
        let v = Varld::ny();
        let mut par = std::collections::BTreeSet::new();
        let mut fel = Vec::new();
        for led in FLYGLEDER {
            for steg in led.windows(2) {
                for (a, b) in [(steg[0], steg[1]), (steg[1], steg[0])] {
                    if par.insert((a, b)) {
                        if let Err(e) = provflyg(&v, vindbrunn(a).unwrap(), b) {
                            fel.push(format!("island {a} {e}"));
                        }
                    }
                }
            }
        }
        for (n, ort) in YTTRE.iter().enumerate() {
            let p = ort.mitt - vec2(0., 18.);
            let start = vec3(p.x, 8., p.y);
            if let Err(e) = provflyg(&v, start, *FLYGLEDER[n].last().unwrap()) {
                fel.push(format!("harbor {n} {e}"));
            }
        }
        assert!(
            fel.is_empty(),
            "{} failures across {} flight tests\n{}",
            fel.len(),
            par.len() + YTTRE.len(),
            fel.join("\n")
        );
    }
}
