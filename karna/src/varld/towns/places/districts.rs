//! Street plans, measured in metres. Commissions are in order of precedence:
//! a crowded wharf can lose a cottage without losing its working shop.
//! The existing pass, loading track, landing and deep gallery keep their surfaces.
use super::{survey::Street, *};
use crate::varld::expanse::{landings, prospect};
use Style::*;
use Use::*;

pub(super) fn streets(id: usize, t: &Town) -> Vec<Street> {
    let c = t.centre;
    let mut list = vec![];
    if id >= 56 {
        let (_, index, station) = BYWAYS[id - 56];
        let road = deep::roads()[index];
        let (style, tenants, start, end): (Style, &'static [Use], f32, f32) = match id {
            56 => (Slate, &[Stable, Inn, House, Forge], -38., 52.),
            57 => (Sail, &[Shop, Tent, Tent, Barn, House], -81., 34.),
            58 => (Cinder, &[Forge, Tent, Monument], -27., 48.),
            59 => (Timber, &[Barn, House, Shop, Stable], -78., 52.),
            60 => (Frost, &[Ruin, Tent, Tent, Inn], -55., 18.),
            61 => (Salt, &[Hall, Shop, Barn, House], -22., 81.),
            62 => (Vault, &[Ruin, Forge, Tent], -41., 17.),
            _ => (Timber, &[Barn, Shop, House, Barn, Tent], -50., 69.),
        };
        let path = (0..=4)
            .map(|k| road.point(station + (start + (end - start) * k as f32 / 4.) / road.length()))
            .collect();
        return vec![Street {
            path,
            tenants,
            style,
            width: 6.8,
            existing: true,
        }];
    }
    if t.layer == Layer::Drift {
        // All twenty windward approaches differ. The high road is left
        // open for a straight landing. Build against the lower cargo turns.
        let o = sky::all().iter().find(|o| o.centre == c).unwrap();
        let way = o.landing().unwrap().points.map(|q| c + q);
        let (style, tenants): (Style, &'static [Use]) = match id {
            20 => (Frost, &[Tower, Inn, Shop, House]),
            21 => (Sail, &[Shop, Tent, Tent, House, Monument]),
            22 => (Cinder, &[Forge, Tower, House, Barn]),
            23 => (Timber, &[Barn, House, Shop, Inn]),
            24 => (Slate, &[Tent, Tent, Monument, Ruin]),
            25 => (Sail, &[Tent, Shop, House, Tent, Tent]),
            26 => (Cinder, &[Ruin, Tower, Ruin]),
            27 => (Ochre, &[Tower, House, Shop]),
            28 => (Frost, &[Inn, House, Tent, Shop]),
            29 => (Salt, &[Monument, Ruin, Ruin, Tent]),
            30 => (Cinder, &[Ruin, Tent, Monument]),
            31 => (Timber, &[Barn, Shop, House, House, Tower]),
            32 => (Frost, &[Tent, House, Inn, Tent]),
            33 => (Salt, &[Shop, Monument, House]),
            34 => (Slate, &[Tower, Ruin, Tent]),
            35 => (Sail, &[Tent, Tent, House, Tent]),
            36 => (Slate, &[Forge, House, Tower, Tent]),
            37 => (Ochre, &[Monument, Tent, Tent, Ruin]),
            38 => (Cinder, &[House, Forge, Tent]),
            _ => (Timber, &[Barn, House, Shop, House]),
        };
        return vec![Street {
            path: way.to_vec(),
            tenants,
            style,
            width: 1.55,
            existing: true,
        }];
    }
    let axis = match id {
        0..4 => c.normalize(),
        4..20 => prospect::bearing(id),
        _ => deep::chamber_bearing(id - 40),
    };
    let mut lane = |style: Style, width: f32, tenants: &'static [Use], points: &[(i16, i16)]| {
        let path = points
            .iter()
            .map(|&(x, y)| c + axis * x as f32 + axis.perp() * y as f32)
            .collect();
        list.push(Street {
            path,
            width,
            style,
            tenants,
            existing: false,
        });
    };
    match id {
        0 => {
            // Candlewick. A keep at the rescue bend, nested sled streets and
            // winter stores on an outer spur beyond the broken buoy line.
            lane(
                Slate,
                4.2,
                &[Castle, Tower, Stable, Forge, House, Inn, House, Tower],
                &[
                    (0, 0),
                    (-7, -57),
                    (10, -124),
                    (5, -191),
                    (32, -261),
                    (78, -303),
                ],
            );
            lane(
                Frost,
                3.8,
                &[Hall, Shop, Inn, Shop, Monument, House, Shop, House],
                &[
                    (-47, -151),
                    (10, -124),
                    (67, -114),
                    (123, -132),
                    (148, -163),
                ],
            );
            lane(
                Timber,
                2.1,
                &[Barn, House, Barn, Forge, House, Shop],
                &[(-62, -206), (5, -191), (68, -181), (90, -202)],
            );
            lane(
                Slate,
                3.1,
                &[Tower, House, Forge, House, Shop, House, Inn, House],
                &[
                    (10, -124),
                    (48, -64),
                    (94, -78),
                    (123, -132),
                    (123, -229),
                    (78, -303),
                ],
            );
            lane(
                Frost,
                2.7,
                &[Inn, Stable, Shop, House, House, Monument, House],
                &[
                    (32, -261),
                    (90, -202),
                    (123, -229),
                    (201, -236),
                    (231, -161),
                ],
            );
            lane(
                Timber,
                1.8,
                &[House, Shop, House, Barn, House, House],
                &[
                    (148, -163),
                    (176, -192),
                    (231, -161),
                    (244, -101),
                    (194, -78),
                ],
            );
            lane(
                Frost,
                2.3,
                &[Monument, House, Ruin, House, House, Shop],
                &[(0, 0), (-24, 50), (-13, 99), (35, 143), (99, 161)],
            );
            lane(
                Slate,
                2.8,
                &[Tower, House, Stable, Inn, House],
                &[(35, 143), (10, 198), (-4, 276), (-48, 311)],
            );
        }
        1 => {
            // Pelican's Table. The palace faces a long processional route.
            // Silk shops fan into the seed market. The travelling court
            // occupies a crescent of tents between the two store streets.
            lane(
                Ochre,
                6.1,
                &[
                    Palace, Monument, Hall, Tower, Shop, Shop, Inn, Monument, House,
                ],
                &[(0, 0), (11, 58), (14, 118), (34, 192), (55, 247)],
            );
            lane(
                Salt,
                3.4,
                &[Hall, Shop, Shop, House, Inn, Shop, Shop, Monument],
                &[(-56, 63), (11, 58), (82, 64), (159, 85), (218, 147)],
            );
            lane(
                Sail,
                2.2,
                &[Tent, Tent, Shop, Tent, Stable, Tent, Tent, Shop],
                &[
                    (-74, 125),
                    (-36, 146),
                    (14, 118),
                    (71, 100),
                    (115, 113),
                    (148, 148),
                ],
            );
            lane(
                Ochre,
                3.1,
                &[Tower, Shop, House, Monument, House, House],
                &[
                    (-36, 146),
                    (-51, 205),
                    (-11, 247),
                    (55, 247),
                    (129, 220),
                    (148, 148),
                    (159, 85),
                ],
            );
            lane(
                Salt,
                2.5,
                &[Stable, Barn, Shop, Barn, House, Shop],
                &[(34, 192), (94, 165), (148, 148), (186, 184), (184, 242)],
            );
            lane(
                Ochre,
                2.6,
                &[House, House, Inn, Shop, House, House],
                &[
                    (82, 64),
                    (94, 165),
                    (129, 220),
                    (184, 242),
                    (253, 212),
                    (218, 147),
                ],
            );
            lane(
                Sail,
                2.4,
                &[Tent, Shop, House, Stable, Tent, Tent],
                &[(0, 0), (-42, -53), (-44, -129), (-9, -166), (73, -148)],
            );
            lane(
                Salt,
                3.1,
                &[Forge, House, Shop, House, Barn, Stable],
                &[(-42, -53), (7, -71), (50, -103), (73, -148), (134, -174)],
            );
        }
        2 => {
            // Ovenbird. The main firing run ends at the original vents.
            // A broad gap separates animal stalls from the furnace courts.
            lane(
                Cinder,
                4.0,
                &[Forge, Forge, House, Hall, Shop, Forge, House, Tower],
                &[(0, 0), (8, 76), (22, 112), (63, 163), (79, 241), (52, 319)],
            );
            lane(
                Slate,
                3.2,
                &[Castle, Tower, Forge, House, Barn, House],
                &[(-65, 112), (22, 112), (80, 88), (156, 89), (218, 115)],
            );
            lane(
                Cinder,
                2.1,
                &[Shop, House, Forge, Shop, House, Shop],
                &[(-28, 173), (8, 167), (63, 163), (113, 131), (156, 89)],
            );
            lane(
                Ochre,
                2.7,
                &[House, Shop, Inn, Monument, House, House],
                &[(79, 241), (139, 210), (195, 144), (218, 115), (281, 126)],
            );
            lane(
                Slate,
                2.9,
                &[Barn, Shop, House, House, Barn, House, Inn],
                &[
                    (113, 131),
                    (139, 210),
                    (127, 296),
                    (52, 319),
                    (-15, 325),
                    (-42, 270),
                ],
            );
            lane(
                Cinder,
                1.9,
                &[Ruin, House, Shop, Ruin, Tower, House],
                &[(127, 296), (191, 252), (240, 243), (281, 194), (281, 126)],
            );
            lane(
                Timber,
                3.5,
                &[Stable, Barn, House, Inn, House, Stable],
                &[(0, 0), (-24, -62), (-8, -114), (57, -157), (135, -190)],
            );
            lane(
                Ochre,
                2.2,
                &[Shop, House, Shop, House, House, Hall],
                &[(-8, -114), (-45, -175), (0, -226), (87, -233), (135, -190)],
            );
        }
        3 => {
            // Split Quay. Waterfront plots leave the old bridge clear.
            // Long timber moves in line along two straight hauling ways.
            lane(
                Timber,
                4.4,
                &[Hall, Shop, Barn, Stable, House, Barn, Shop, Inn],
                &[(0, 0), (5, -91), (7, -178), (26, -282), (20, -329)],
            );
            lane(
                Slate,
                3.3,
                &[Castle, Tower, House, Forge, House, House],
                &[(-67, -70), (5, -91), (82, -108), (152, -151), (223, -174)],
            );
            lane(
                Timber,
                2.3,
                &[Barn, Shop, House, Barn, House, Shop, House],
                &[(-69, -179), (7, -178), (77, -172), (152, -151), (185, -102)],
            );
            lane(
                Sail,
                2.0,
                &[Shop, Tent, Shop, House, Inn, Shop, Tent],
                &[(-87, -217), (-40, -242), (48, -237), (77, -172), (82, -108)],
            );
            lane(
                Timber,
                3.2,
                &[Stable, House, Barn, House, Shop, Barn],
                &[
                    (26, -282),
                    (102, -286),
                    (152, -256),
                    (223, -174),
                    (281, -163),
                ],
            );
            lane(
                Slate,
                2.6,
                &[Monument, Shop, House, House, House, Tower],
                &[(48, -237), (111, -209), (180, -217), (239, -259)],
            );
            lane(
                Timber,
                2.4,
                &[House, House, Inn, House, Shop, Barn],
                &[
                    (0, 0),
                    (-43, 44),
                    (-25, 110),
                    (-41, 195),
                    (1, 234),
                    (80, 227),
                ],
            );
            lane(
                Sail,
                2.1,
                &[Shop, House, House, Tent, Shop, House],
                &[(-25, 110), (21, 142), (80, 154), (80, 227), (133, 258)],
            );
        }
        4 => lane(
            Frost,
            1.5,
            &[Tent, Monument, Tent, Tent],
            &[(0, 0), (-13, 29), (-44, 51)],
        ),
        5 => lane(
            Sail,
            2.,
            &[Shop, Tent, Tent, House],
            &[(0, 0), (-31, -22), (-24, -57)],
        ),
        6 => lane(
            Cinder,
            1.7,
            &[Ruin, Tower, Ruin],
            &[(0, 0), (-33, 28), (-76, 33)],
        ),
        7 => lane(
            Slate,
            1.9,
            &[Tower, Monument, House],
            &[(0, 0), (-17, 41), (14, 82)],
        ),
        8 => {
            lane(
                Frost,
                3.,
                &[Castle, Tower, Inn, Stable, House, House],
                &[(0, 0), (-39, 38), (-89, 44), (-171, 24)],
            );
            lane(
                Slate,
                2.3,
                &[Forge, House, Shop, House, House],
                &[(-89, 44), (-88, 95), (-54, 134), (32, 118)],
            );
        }
        9 => {
            lane(
                Salt,
                4.,
                &[Palace, Hall, Monument, Shop, House],
                &[(0, 0), (-72, 4), (-140, 39), (-202, 28)],
            );
            lane(
                Ochre,
                2.6,
                &[Shop, Shop, Inn, House, House, Stable],
                &[(-72, 4), (-92, 74), (-140, 106), (-171, 87), (-140, 39)],
            );
            lane(
                Sail,
                1.8,
                &[Tent, Tent, Shop, Tent, Barn],
                &[(-140, 39), (-124, -12), (-175, -66), (-222, -61)],
            );
        }
        10 => lane(
            Cinder,
            2.2,
            &[Dungeon, Ruin, Forge, Tent, Ruin],
            &[(0, 0), (-29, 45), (-54, 110), (-124, 124)],
        ),
        11 => {
            lane(
                Timber,
                3.2,
                &[Barn, House, Stable, House, Shop, House],
                &[(0, 0), (-41, -21), (-111, -34), (-185, -46)],
            );
            lane(
                Slate,
                2.,
                &[Inn, House, Forge, House, House],
                &[(-111, -34), (-123, -89), (-105, -131), (-56, -153)],
            );
        }
        12 => lane(
            Frost,
            1.8,
            &[Tower, Tent, Inn, Tent, Monument],
            &[(0, 0), (-29, -25), (-12, -79), (-23, -122)],
        ),
        13 => lane(
            Salt,
            2.6,
            &[Stable, Shop, House, Barn, House],
            &[(0, 0), (-38, 32), (-87, 34), (-122, 72)],
        ),
        14 => lane(
            Cinder,
            1.5,
            &[Tent, Tent, Ruin, Tent],
            &[(0, 0), (-44, -24), (-70, -18), (-93, 8)],
        ),
        15 => lane(
            Timber,
            2.2,
            &[Barn, House, House, Shop, Monument],
            &[(0, 0), (-23, 52), (-66, 87), (-151, 71)],
        ),
        16 => lane(
            Slate,
            2.8,
            &[Castle, Tower, Forge, House, Tower],
            &[(0, 0), (-65, -22), (-88, -78), (-167, -113)],
        ),
        17 => lane(
            Ochre,
            3.6,
            &[Ruin, Monument, Dungeon, Ruin, Ruin],
            &[(0, 0), (-55, 9), (-91, 50), (-53, 109), (9, 81)],
        ),
        18 => lane(
            Cinder,
            2.2,
            &[Tower, Ruin, Tent, Dungeon],
            &[(0, 0), (-49, 31), (-84, 90), (-144, 116)],
        ),
        19 => {
            lane(
                Timber,
                2.4,
                &[Barn, House, Stable, House, Barn],
                &[(0, 0), (-51, 19), (-122, 3), (-189, 15)],
            );
            lane(
                Timber,
                1.6,
                &[Ruin, House, Barn, House],
                &[(-122, 3), (-123, -48), (-165, -98)],
            );
        }
        _ => {
            let (style, tenants, turns): (Style, &'static [Use], &[(i16, i16)]) = match id - 40 {
                0 => (
                    Slate,
                    &[Inn, House, Stable, House],
                    &[(0, 0), (-35, 22), (-101, 35)],
                ),
                1 => (
                    Salt,
                    &[Shop, House, Dungeon, Tent],
                    &[(0, 0), (-52, -29), (-94, -16)],
                ),
                2 => (
                    Cinder,
                    &[Forge, Ruin, House, Shop],
                    &[(0, 0), (-51, 39), (-119, 62)],
                ),
                3 => (
                    Timber,
                    &[Barn, House, Shop, House],
                    &[(0, 0), (-65, -18), (-103, -67)],
                ),
                4 => (
                    Slate,
                    &[Ruin, Tent, Dungeon, Ruin],
                    &[(0, 0), (-20, -49), (-84, -86)],
                ),
                5 => (
                    Vault,
                    &[Monument, Ruin, Hall],
                    &[(0, 0), (-47, 39), (-113, 21)],
                ),
                6 => (
                    Cinder,
                    &[Dungeon, Forge, Ruin],
                    &[(0, 0), (-58, 23), (-118, 32)],
                ),
                7 => (
                    Timber,
                    &[Barn, Tent, House, Barn],
                    &[(0, 0), (-62, -47), (-140, -28)],
                ),
                8 => (
                    Vault,
                    &[Tent, Ruin, Tent],
                    &[(0, 0), (-54, -33), (-60, -86)],
                ),
                9 => (Salt, &[Shop, Barn, House], &[(0, 0), (-28, 52), (-72, 104)]),
                10 => (
                    Cinder,
                    &[Forge, Tent, Dungeon],
                    &[(0, 0), (-52, -9), (-96, -69)],
                ),
                11 => (
                    Vault,
                    &[House, Shop, Monument],
                    &[(0, 0), (-21, 51), (-36, 99)],
                ),
                12 => (Slate, &[Hall, Inn, Tent], &[(0, 0), (-44, 46), (-101, 43)]),
                13 => (
                    Vault,
                    &[Dungeon, Ruin, Monument],
                    &[(0, 0), (-74, 37), (-111, 76)],
                ),
                14 => (
                    Cinder,
                    &[Ruin, Dungeon, Tent],
                    &[(0, 0), (-56, -38), (-98, -95)],
                ),
                _ => (
                    Timber,
                    &[Barn, House, Inn],
                    &[(0, 0), (-21, -47), (-79, -102)],
                ),
            };
            lane(style, 2.4, tenants, turns);
        }
    }
    // Keep distinct public spaces. The width is the clear half-span.
    // Pelican's open square straddles the silk and seed markets. At the
    // other ports leave space to wheel a sled, strip a hot casting or
    // turn a spar at the end of the drag.
    match id {
        0 => lane(Slate, 8.5, &[], &[(3, -125), (18, -122)]),
        1 => lane(Salt, 15., &[], &[(-2, 118), (29, 118)]),
        2 => lane(Cinder, 9., &[], &[(70, 210), (79, 241), (101, 230)]),
        3 => lane(Timber, 8., &[], &[(7, -178), (26, -282)]),
        19 => lane(Timber, 7.5, &[], &[(-126, 0), (-110, 4)]),
        _ => (),
    }
    if id < 4 {
        let tenants: &'static [Use] = match id {
            0 => &[House, Shop, House, Inn],
            1 => &[Tent, Shop, Shop, House],
            2 => &[House, Forge, Shop, House],
            _ => &[Barn, House, Shop, House],
        };
        list.push(Street {
            path: landings::tracks()[id].clone(),
            tenants,
            style: [Frost, Sail, Cinder, Timber][id],
            width: 4.7,
            existing: true,
        });
    }
    list
}
