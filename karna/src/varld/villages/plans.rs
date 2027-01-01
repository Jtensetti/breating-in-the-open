//! The five plans. Each place takes its shape from its own ground: ovens on a
//! hillside, a market among lagoon channels, a crag climbed in zigzag, a bowl of
//! sandstone terraces and a harbour with two quays. All numbers are metres from `home(i)`.
use super::*;

pub(super) const KETTLE: Plan = Plan {
    streets: &[
        // North gate, bending twice before the square shows.
        (3.4, &[(0., -2.), (-1., -14.), (-7., -29.), (-5., -46.), (0., -66.)]),
        // South, up between the ovens.
        (3.2, &[(0., 2.), (2., 14.), (7., 29.), (4., 46.), (0., 70.)]),
        // East, where the carts from Leth and the lower lane meet.
        (3.2, &[(3., 0.), (16., -2.), (30., -1.), (46., 0.)]),
        // West, under the aqueduct to the foundry.
        (3., &[(-3., 1.), (-14., 8.5), (-27., 17.5), (-44., 28.)]),
        // The bakers' step, a footway behind the ovens.
        (1.3, &[(4., 22.), (-4., 28.5), (-14., 31.), (-21., 25.)]),
    ],
    grades: &[],
    gates: 4,
    square: ((0., -1.), (12.5, 11.)),
    ground: |q| 10. + (4.4 * mjuk(13., 44., q.y) + 2.8 * mjuk(44., 92., q.y)) * mjuk(-50., -25., q.x) - 2.6 * mjuk(-13., -46., q.y),
    hold: |q| mjuk(84., 56., q.length()) * mjuk(-58., -34., q.x),
    tree: Objekt::Lov,
    houses: &[
        (House::Forge, (-23., -3.)),
        (House::Oven, (13.5, 13.5)),
        (House::Oven, (17.5, 25.5)),
        (House::Inn, (-7.8, 19.)),
        (House::Barn, (31., 8.5)),
        (House::Cottage, (-4.3, 38.)),
        (House::Oven, (-16.5, -24.5)),
        (House::Cottage, (3.2, -33.)),
        (House::Cottage, (25.6, -10.6)),
    ],
    more: &[
        (House::Cottage, (17.3, -13.), 10.),
        (House::Oven, (-7.5, 53.), 14.7),
        (House::Cottage, (13.5, 49.), 14.6),
        (House::Cottage, (5.5, -50.5), 7.4),
        (House::Cottage, (-20., 92.), 15.4),
        (House::Oven, (17., 92.), 17.2),
        (House::Cottage, (31., 105.), 16.6),
        (House::Cottage, (-13., 112.), 14.8),
    ],
    spring: Some((-40., 145.)),
    towers: &[((-40., 130.), PIER), ((-40., 114.5), PIER), ((-39., 99.), PIER), ((-38., 84.), PIER), ((-37., 70.), PIER), ((-37., 59.), PIER), ((-36., 48.), PIER), ((-34., 37.), PIER), ((-31., 26.5), PIER), ((-25., 9.), PIER), ((-15.5, 0.), PIER)],
    walls: &[
        // Yard behind the north oven.
        &[(-22., -29.), (-25., -36.), (-20., -41.), (-12., -40.)],
        &[(3.5, -37.5), (4., -43.5), (9., -45.), (13., -39.), (12., -31.)],
        // Terrace wall above the south ovens.
        &[(21.5, 30.), (23., 37.), (18., 44.), (10., 45.)],
        &[(20., 9.), (24.5, 14.), (23.5, 20.)],
        &[(-9.5, 42.5), (-14., 45.5)],
        &[(30.5, -15.), (36., -13.), (38., -6.)],
        &[(36.5, 6.), (40., 12.), (36., 19.), (28., 18.)],
        &[(-27., -9.), (-33., -4.), (-32., 4.)],
    ],
    things: &[
        (Kind::Table, (8.3, 8.6), 0.7), (Kind::Table, (9.5, 17.), 1.25), (Kind::Table, (-10.3, -18.6), 1.9),
        (Kind::Table, (12.1, 21.9), 1.1),
        (Kind::Sacks, (11.2, 6.4), 0.4), (Kind::Sacks, (-12.2, -30.1), 0.2), (Kind::Sacks, (13.4, 31.8), 2.1),
        (Kind::Barrel, (-3.4, 15.2), 0.), (Kind::Barrel, (-3.1, 16.3), 0.), (Kind::Barrel, (21.4, -5.9), 0.),
        (Kind::Barrel, (-16.2, -5.6), 0.), (Kind::Barrel, (9.4, -30.6), 0.),
        (Kind::Logs, (19.9, 15.4), 2.2), (Kind::Logs, (-21.6, -20.6), 0.8), (Kind::Logs, (-28.8, -7.6), 0.9),
        (Kind::Logs, (-10.4, 36.6), 1.5), (Kind::Logs, (23.1, 24.2), 1.4),
        (Kind::Cart, (-10.6, 11.), -0.6), (Kind::Cart, (23.5, 4.3), -0.15),
    ],
    folk: &[(8.9, 5.9), (6.9, 17.9), (-8.6, 9.9), (-10.6, -17.2), (-13.4, -5.2), (14.6, 3.1), (19.4, -6.1), (1.2, -24.4)],
    trees: &[
        ((-29., -22.), 1.5), ((-31., -33.), 1.2), ((-16., -37.), 1.1), ((-13., -50.), 1.5), ((8., -42.), 1.1),
        ((17., -27.), 1.5), ((28., -24.), 1.3), ((34., -19.), 1.1), ((43., -12.), 1.5), ((34., 15.), 1.1),
        ((27., 31.), 1.4), ((29., 42.), 1.6), ((14., 40.), 1.2), ((21., 53.), 1.5), ((-7., 46.), 1.1),
        ((-20., 38.), 1.3), ((-25., 50.), 1.6), ((-13., 58.), 1.4), ((-44., 41.), 1.5), ((-47., 55.), 1.3),
        ((-40., 10.), 1.3), ((-41., -8.), 1.6), ((46., 24.), 1.4), ((12., 62.), 1.5), ((44., 40.), 1.6),
        ((-16., 74.), 1.4), ((-9., 84.), 1.2), ((-28., 84.), 1.5), ((11., 78.), 1.3), ((26., 82.), 1.5), ((24., 98.), 1.2), ((36., 92.), 1.5),
        ((-25., 103.), 1.3), ((-10., 98.), 1.2), ((8., 104.), 1.4), ((20., 112.), 1.5), ((-22., 120.), 1.5), ((40., 112.), 1.3), ((38., 66.), 1.5), ((30., 62.), 1.2),
    ],
};

/// The water of Brindlewick as capsules: two points and a radius. Both arms
/// open into the Merrowen in the west.
const LAGOON: &[(P, P, f32)] = &[
    ((-100., 27.), (-52., 24.), 13.), ((-52., 24.), (-28., 24.), 9.5), ((-28., 24.), (14., 22.), 8.), ((14., 22.), (25., 19.), 6.5),
    ((-100., -26.), (-50., -24.), 12.), ((-50., -24.), (-27., -22.), 8.), ((-27., -22.), (-17., -21.), 6.),
];
/// Metres from the edge of the lagoon. Negative in the water.
pub(super) fn lagoon(q: Vec2) -> f32 {
    LAGOON.iter().map(|&(a, b, r)| segavst(q, v(a), v(b)) - r).fold(f32::INFINITY, f32::min)
}

/// A market island between two arms of the mere. Stone causeways carry the
/// streets over the water and most houses turn their backs to it.
pub(super) const BRINDLEWICK: Plan = Plan {
    streets: &[
        // North, past the bell and out towards the track to the dungeon.
        (3., &[(0., -2.), (1., -14.), (5., -28.), (-4., -44.), (-26., -62.)]),
        // South over the causeway, then up the lane to the warded house.
        (2.8, &[(0., 2.), (-1., 14.), (-5., 30.), (2., 44.), (0., 66.)]),
        // East to the Common.
        (3.2, &[(3., 0.), (15., 3.), (29., -2.), (46., 0.), (64., 0.)]),
        // West along the spit to the lake road.
        (2.8, &[(-3., 1.), (-15., 2.), (-30., -2.), (-46., 1.), (-66., 0.)]),
        // The net makers' bank.
        (1.4, &[(-4., 33.), (-18., 40.), (-34., 39.5), (-50., 43.)]),
        // Round the eastern pool.
        (1.4, &[(29., -2.), (36., 12.), (28., 33.), (12., 42.), (2., 44.)]),
        // Up the hill behind the nets.
        (1.3, &[(0., 62.), (-12., 62.), (-26., 59.), (-38., 54.), (-44., 41.5)]),
    ],
    grades: &[&[1.9; 5], &[1.9, 1.9, 1.9, 2.1, 6.2], &[1.9; 5], &[1.9, 1.9, 1.9, 1.7, 1.4], &[1.9; 4], &[1.9; 5], &[5.4, 5.7, 5.4, 4.4, 1.9]],
    gates: 4,
    square: ((0., -1.), (13., 13.)),
    ground: |q| lerp(1.9 + 8.1 * mjuk(46., 84., q.y), -2.3, mjuk(0.6, -2.8, lagoon(q))),
    hold: |q| mjuk(84., 66., q.length()),
    houses: &[
        (House::Forge, (-23., 7.6)),
        (House::Oven, (-27., -9.9)),
        (House::Cottage, (-36., 6.4)),
        (House::Inn, (11.2, -21.4)),
        (House::Barn, (-40.5, -8.5)),
        (House::Cottage, (21.4, 9.)),
        (House::Cottage, (22.4, -7.7)),
        (House::Oven, (-7.2, -31.6)),
        (House::Cottage, (7.4, -38.6)),
    ],
    more: &[
        (House::Cottage, (-23.5, 34.), 1.9), (House::Cottage, (-38.5, 34.6), 1.9), (House::Oven, (-11.6, 44.7), 1.9), (House::Cottage, (-29.5, 45.4), 1.9),
        (House::Cottage, (40., 20.7), 1.9), (House::Cottage, (34.6, 32.2), 1.9), (House::Cottage, (17.2, 32.9), 1.9),
        // The newest houses climbed the hill.
        (House::Cottage, (-12.5, 70.), 7.4), (House::Cottage, (9.6, 66.5), 6.9), (House::Oven, (-27., 66.), 6.8),
    ],
    spring: None,
    towers: &[
        ((-16., -14.5), 2.), ((-9.6, 11.4), SMALL), ((4.4, 13.4), SMALL), ((11.2, 9.), SMALL), ((-13.6, 6.6), SMALL), ((3., 31.), SMALL),
        ((-9.8, 28.), SMALL), ((-31.5, -11.), SMALL), ((-45., 8.8), SMALL), ((31.5, 11.6), SMALL), ((-52., 7.), SMALL), ((-52., -7.), SMALL), ((-14.4, 36.), SMALL),
    ],
    walls: &[
        &[(26.5, -13.), (32., -13.5), (34.5, -7.)], &[(26., 13.5), (26.5, 6.5)], &[(13., -30.), (18., -26.), (19., -19.)],
        &[(-6., 50.5), (-12., 52.5), (-18., 50.5)], &[(44.5, 15.), (46., 22.), (43., 27.)],
    ],
    things: &[
        // Fish, greens and rope change hands on the market island.
        (Kind::Table, (9., 5.6), 1.0), (Kind::Table, (-9.4, 7.2), -0.9), (Kind::Table, (-10.6, -4.6), 1.5), (Kind::Table, (9.8, -7.4), -0.9),
        (Kind::Awning, (9.4, 5.9), 1.0), (Kind::Awning, (-9.8, 7.5), -0.9),
        (Kind::Barrel, (-7.2, 10.), 0.), (Kind::Barrel, (-6.3, 10.6), 0.), (Kind::Barrel, (6.2, -18.6), 0.), (Kind::Barrel, (-20.6, -5.6), 0.), (Kind::Barrel, (17.4, 6.4), 0.),
        (Kind::Logs, (-31.2, 10.4), 0.1), (Kind::Logs, (-15.4, 41.2), 1.9), (Kind::Sacks, (11., -2.8), 1.6), (Kind::Sacks, (-5.8, -12.4), 0.3),
        (Kind::Rack, (-20.2, -11.), 1.5), (Kind::Rack, (-33.6, -11.5), 1.5), (Kind::Rack, (-31., 35.6), 0.), (Kind::Cart, (33., -6.4), 0.2),
        // Timber stages out over the water.
        (Kind::Jetty, (7.6, 17.), 1.571), (Kind::Jetty, (-12., 15.6), 1.3), (Kind::Jetty, (-40.5, -18.), 1.571), (Kind::Jetty, (-27., -18.6), 1.571), (Kind::Jetty, (-31., 29.), 1.571), (Kind::Jetty, (24., 14.5), 1.571),
        (Kind::Boat, (10.8, 17.4), 1.5), (Kind::Boat, (4.6, 20.2), 0.5), (Kind::Boat, (-15.4, 18.4), 1.2), (Kind::Boat, (-37.2, -19.5), 1.5), (Kind::Boat, (-23.6, -20.6), 1.9),
        (Kind::Boat, (-28., 27.), 1.2), (Kind::Boat, (-44., 20.), 0.2), (Kind::Boat, (21.2, 19.5), 1.1), (Kind::Boat, (-56., -21.), 0.4), (Kind::Boat, (-66., 26.), 2.3),
        // Roofs of the first village, before the mere rose.
        (Kind::Drowned, (-16., 24.6), 0.25), (Kind::Drowned, (-58., 30.), 0.9), (Kind::Drowned, (-50., 15.8), -0.3), (Kind::Drowned, (-37., -27.2), -0.35), (Kind::Drowned, (-78., 21.), 1.4), (Kind::Drowned, (-76., -32.), 0.4),
        (Kind::Line, (-20.8, 20.), 1.75), (Kind::Line, (15.6, 21.5), 1.2), (Kind::Line, (-33.6, -17.4), 0.1), (Kind::Line, (16., -14.6), 0.6), (Kind::Line, (-31., 41.6), 0.1),
        (Kind::Reeds, (12.6, 29.), 0.), (Kind::Reeds, (19., 26.4), 1.), (Kind::Reeds, (30.4, 24.), 2.), (Kind::Reeds, (28., 13.6), 0.4), (Kind::Reeds, (-12., 30.4), 1.4), (Kind::Reeds, (-19.5, 14.8), 0.2),
        (Kind::Reeds, (-44.5, 32.6), 2.), (Kind::Reeds, (-33., 15.6), 1.1), (Kind::Reeds, (-46., 13.), 0.5), (Kind::Reeds, (-20., -16.), 0.7), (Kind::Reeds, (-34.6, -14.9), 2.3), (Kind::Reeds, (-22., -27.), 0.9),
        (Kind::Reeds, (-47., -15.), 1.7), (Kind::Reeds, (-58., -12.6), 0.1), (Kind::Reeds, (-58., 10.), 0.6), (Kind::Reeds, (-38., -31.), 1.2), (Kind::Reeds, (-66., 12.), 2.1), (Kind::Reeds, (3.6, 27.4), 0.3),
        (Kind::Lilies, (16., 25.), 0.), (Kind::Lilies, (-22., 27.), 1.), (Kind::Lilies, (-39., 19.), 2.), (Kind::Lilies, (-21., -23.5), 0.7), (Kind::Lilies, (-45., -26.), 1.6), (Kind::Lilies, (0.6, 24.5), 2.2), (Kind::Lilies, (-60., 20.), 0.4),
    ],
    folk: &[(7.4, 7.2), (-7.6, 5.4), (-9., -6.6), (8.2, -5.4), (-18.8, -3.4), (17., 7.8), (-4.6, 12.), (3.6, -22.8)],
    tree: Objekt::Alder,
    trees: &[
        ((-18., -27.5), 1.2), ((-13., -40.), 1.4), ((15., -32.), 1.3), ((-20., -44.), 1.5), ((28., -19.), 1.4), ((40., -12.), 1.3), ((48., 9.), 1.5), ((33., 42.), 1.4), ((45., 34.), 1.5),
        ((8., 51.), 1.3), ((-22., 52.), 1.4), ((-43., 50.), 1.5), ((-52., 38.), 1.2), ((-46.5, -13.5), 1.), ((24., 46.), 1.3), ((20., -46.), 1.5), ((10., -52.), 1.4), ((-37., 60.), 1.5), ((16., 62.), 1.5), ((55., -14.), 1.4),
    ],
};

/// Along the climb of Crow's Rest, from the square to the hall.
fn climb(q: Vec2) -> f32 { q.dot(vec2(0.66, -0.75)) }

/// A crag. The street zigzags from the square to the great hall, and timber
/// stages hang out over the drop on both sides of the southern neck.
pub(super) const CROWS_REST: Plan = Plan {
    streets: &[
        // North on the flat, under the crag.
        (3., &[(0., -2.), (-4., -14.), (-14., -28.), (-12., -46.), (-4., -66.), (-1., -88.)]),
        // South over the neck of rock.
        (3., &[(0., 2.), (-1., 14.), (4., 28.), (-2., 44.), (0., 66.)]),
        // The climb, and down the far side to the track to the dungeon.
        (2.8, &[(3., -1.), (16., -7.), (30., -12.), (22., -29.), (36., -38.), (54., -44.), (62., -44.)]),
        // West to the stables and the warded house.
        (3., &[(-3., 1.), (-15., 4.), (-30., 1.), (-46., 0.)]),
    ],
    grades: &[&[10., 10., 10., 10., 10., 12.], &[10., 10., 10., 10., 11.], &[10., 10.3, 13.3, 16., 20., 18.3, 16.8], &[10.; 4]],
    gates: 4,
    square: ((0., -1.), (13., 11.5)),
    ground: |q| {
        let c = climb(q);
        let crag = 10. + 3.3 * mjuk(19., 22., c) + 3.4 * mjuk(34., 37., c) + 3.3 * mjuk(48., 51., c);
        // The neck of the southern street stands between two drops.
        lerp(crag, 4.4, mjuk(15.6, 19.4, q.y + 1.6 * (q.x * 0.31).sin()) * mjuk(7., 11., (q.x - 1.).abs()) * mjuk(72., 58., q.y))
    },
    hold: |q| mjuk(84., 62., q.length()),
    houses: &[
        (House::Forge, (-22., -5.6)),
        (House::Oven, (-19.5, 12.6)),
        (House::Cottage, (26.5, -3.2)),
        (House::Inn, (40.2, -51.8)),
        (House::Barn, (-37., -8.3)),
        (House::Cottage, (32.6, -24.9)),
        (House::Oven, (16.8, -16.2)),
        (House::Cottage, (-14.9, -16.8)),
        (House::Cottage, (-4., -26.7)),
    ],
    more: &[
        (House::Cottage, (22.2, -37.5), 17.), (House::Oven, (48.9, -32.4), 20.), (House::Cottage, (58.6, -51.2), 20.), (House::Cottage, (-2.3, -51.3), 10.),
        (House::Cottage, (-15.8, -56.8), 10.), (House::Cottage, (-36., 7.8), 10.), (House::Cottage, (-22.4, -36.), 10.),
    ],
    spring: None,
    towers: &[
        ((34.5, 9.), 1.5), ((-7.4, 9.8), SMALL), ((9.6, -8.6), SMALL), ((-4.9, 24.), SMALL), ((8.9, 30.), SMALL), ((20.4, -3.6), SMALL), ((34.4, -14.), SMALL), ((17.8, -30.), SMALL),
        ((31.4, -40.8), SMALL), ((46., -46.4), SMALL), ((-9.2, -32.), SMALL),
    ],
    walls: &[
        &[(-29., -13.), (-33., -16.), (-42., -15.5), (-45., -10.)], &[(-44., 8.), (-43., 14.), (-36., 15.)], &[(3.4, -31.), (1., -35.), (-5., -34.5)], &[(-20., -22.), (-25., -24.), (-24., -30.)],
    ],
    things: &[
        // Stages on stilts. They give the crag its level ground.
        (Kind::Stage, (18., 15.6), 0.), (Kind::Stage, (28., 15.2), 0.), (Kind::Stage, (-17., 20.6), 0.), (Kind::Stage, (-28.6, 15.8), 0.25), (Kind::Stage, (29.2, -45.4), 1.2), (Kind::Stage, (17., -39.6), 1.0), (Kind::Stage, (56., -33.6), 0.35),
        (Kind::Mast, (-10.4, 13.), 0.), (Kind::Mast, (28.4, -51.6), 0.),
        (Kind::Banner, (13.4, 11.7), 0.), (Kind::Banner, (23., 11.7), 0.), (Kind::Banner, (33.4, -42.6), -0.32), (Kind::Banner, (40.6, -42.7), -0.32), (Kind::Banner, (-13.6, 8.4), 0.2),
        (Kind::Table, (9.4, 5.8), 0.9), (Kind::Table, (-11.8, -5.6), 1.4), (Kind::Table, (22., 14.4), 0.),
        (Kind::Logs, (-28.4, -8.), 1.5), (Kind::Logs, (-26.2, 10.), 1.5), (Kind::Logs, (23.8, -18.6), 1.1), (Kind::Logs, (-8., -35.6), 1.5), (Kind::Logs, (41., -32.6), 1.25), (Kind::Logs, (31.4, -5.8), 1.2), (Kind::Logs, (-5., -45.6), 0.3),
        (Kind::Barrel, (-16.6, -8.4), 0.), (Kind::Barrel, (-17.2, -7.6), 0.), (Kind::Barrel, (14.2, 13.4), 0.), (Kind::Barrel, (33.6, -44.8), 0.), (Kind::Barrel, (33., -45.6), 0.),
        (Kind::Sacks, (14.8, 5.2), 0.5), (Kind::Sacks, (-31.6, -4.2), 0.2), (Kind::Rack, (-30.6, -13.), 0.2), (Kind::Cart, (-29.6, 5.4), 0.1),
        // Cold stone that the snow does not cover.
        (Kind::Crag, (14.6, 20.6), 0.4), (Kind::Crag, (38.6, 14.6), 1.2), (Kind::Crag, (-9.6, 19.8), 2.), (Kind::Crag, (11.6, 27.6), 0.9), (Kind::Crag, (-34.6, 19.4), 0.2), (Kind::Crag, (25.8, -46.6), 1.4), (Kind::Crag, (12.6, -27.6), 0.6), (Kind::Crag, (41.4, -20.4), 1.9), (Kind::Crag, (53.4, -24.6), 0.3), (Kind::Crag, (16.6, -46.8), 1.1),
    ],
    folk: &[(8., 7.), (-10.2, -3.8), (-8.6, 6.6), (17.6, 12.4), (-16.2, -2.), (9.4, -6.6), (22.4, -5.8), (-7.8, -14.2)],
    tree: Objekt::Gran,
    trees: &[
        ((-28., -20.), 1.2), ((-36., -24.), 1.5), ((-45., -20.), 1.3), ((-30., -46.), 1.6), ((-24., -62.), 1.4), ((8., -40.), 1.3), ((6., -60.), 1.6), ((14., -58.), 1.4), ((24., -60.), 1.5), ((30., -66.), 1.2),
        ((52., -62.), 1.4), ((64., -58.), 1.5), ((66., -34.), 1.3), ((44., -14.), 1.5), ((50., -6.), 1.2), ((46., 4.), 1.4), ((-48., 12.), 1.3), ((-44., 24.), 1.5), ((-24., 30.), 1.6), ((-16., 36.), 1.2), ((20., 32.), 1.5), ((30., 27.), 1.3),
        ((40., 26.), 1.6), ((14., 42.), 1.4), ((-14., 50.), 1.5), ((-56., -12.), 1.4), ((-52., -34.), 1.5), ((56., 18.), 1.4),
    ],
};

/// How far a bearing belongs to the terraces of Reedle. They close round the
/// square in the east and leave the west open to the grass.
fn bench(q: Vec2) -> f32 { mjuk(-0.42, -0.1, q.x / q.length().max(1.)) }
/// The risers between the terraces: radius from the square, and height.
pub(super) const RISERS: [(f32, f32); 3] = [(20.5, 2.8), (34., 3.), (48., 3.2)];

/// A bowl. Three terraces of sandstone ring the well and the wind stays above.
pub(super) const REEDLE: Plan = Plan {
    streets: &[
        // North through the cutting to the warded house.
        (3., &[(0., -2.), (-3., -14.), (1., -30.), (0., -48.), (0., -66.)]),
        // South west to Leth.
        (3., &[(-1., 3.), (-3., 14.), (-8., 30.), (-18., 46.), (-26., 60.)]),
        // East under the mesas.
        (3., &[(3., 0.), (16., 3.), (31., -1.), (46., 1.), (64., 0.), (86., 0.)]),
        // West to the Common.
        (3., &[(-3., -2.), (-15., -5.), (-30., -2.), (-46., 1.), (-64., 0.)]),
        // South east to the track to the dungeon.
        (2.8, &[(1., 3.), (5., 14.), (14., 27.), (26., 42.), (35., 56.), (47., 75.)]),
        // The stair of the terraces.
        (1.6, &[(14., 0.), (22., -9.), (23., -18.), (14., -26.), (20., -34.), (33., -24.), (42., -20.), (48., -29.), (40., -42.)]),
    ],
    grades: &[&[10.; 5], &[10., 10., 10.4, 11., 12.], &[10., 10., 10., 10., 9.4, 9.7], &[10., 10., 9.7, 8.8, 6.8], &[10., 10., 10.5, 11.4, 12.4, 12.], &[10., 12., 12.8, 12.8, 15.8, 15.8, 16.6, 19., 19.]],
    gates: 5,
    square: ((0., -1.), (13., 12.)),
    ground: |q| {
        let r = q.length();
        // The western edge runs out into the plain.
        let plain = lerp(10., 7.4, mjuk(-34., -66., q.x));
        plain + RISERS.iter().map(|&(at, tall)| tall * mjuk(at - 0.9, at + 0.9, r)).sum::<f32>() * bench(q)
    },
    hold: |q| mjuk(84., 64., q.length()),
    houses: &[
        (House::Forge, (-21., -11.3)),
        (House::Oven, (-20.5, 3.6)),
        (House::Cottage, (-8.4, -21.6)),
        (House::Inn, (32.4, -9.5)),
        (House::Barn, (-13.2, 19.6)),
        (House::Cottage, (25.6, 7.8)),
        (House::Cottage, (14.7, -17.8)),
        (House::Cottage, (29.8, -33.4)),
        (House::Oven, (15.8, 16.1)),
    ],
    more: &[
        (House::Cottage, (48.8, -38.6), 19.), (House::Cottage, (-19., 34.2), 10.7), (House::Oven, (-6.4, 42.2), 10.7), (House::Cottage, (14.5, 39.), 11.), (House::Inn, (26.7, 29.2), 11.),
        (House::Oven, (40., 8.), 10.), (House::Cottage, (47., -6.2), 10.), (House::Cottage, (-36., -8.2), 9.4), (House::Cottage, (-33.4, 5.3), 9.5), (House::Cottage, (8.6, -36.2), 10.),
    ],
    spring: None,
    towers: &[
        ((34., -48.5), 1.6), ((57., -30.), 1.6), ((45., 27.), 1.6), ((9.6, 8.), CHIME), ((-9.4, -14.4), CHIME), ((-9.6, 10.6), CHIME), ((-26.6, -6.6), CHIME), ((17.6, -9.8), CHIME), ((21., 22.5), CHIME),
        ((37.6, 4.6), CHIME), ((-4.6, -32.), CHIME), ((-13.6, 30.6), CHIME),
    ],
    walls: &[
        &[(-29., 9.), (-28., 15.), (-21., 18.)], &[(-28., -15.), (-31., -19.), (-26., -21.)], &[(-42., -12.), (-48., -9.), (-52., -5.)], &[(-46., 6.), (-52., 8.), (-54., 14.)], &[(-26., 30.), (-29., 38.)],
    ],
    things: &[
        (Kind::Well, (-8.4, 3.6), 0.),
        // The copper smith's bench and the cloth that shades it.
        (Kind::Table, (-13.8, -11.6), 0.2), (Kind::Awning, (-13.8, -11.9), 0.2), (Kind::Table, (9.6, -8.4), -0.8), (Kind::Awning, (9.9, -8.7), -0.8), (Kind::Table, (9.8, 5.2), 1.1), (Kind::Awning, (10.2, 5.4), 1.1),
        (Kind::Awning, (-13.6, 4.2), 1.571), (Kind::Table, (-13.5, 4.2), 1.571), (Kind::Awning, (-27.4, 4.6), 1.4), 
        (Kind::Sacks, (-26.4, 6.6), 1.5), (Kind::Sacks, (11.8, -5.4), 0.6), (Kind::Barrel, (-15.8, -7.9), 0.), (Kind::Barrel, (7.2, 24.), 0.), (Kind::Barrel, (26.2, -3.8), 0.),
        (Kind::Cart, (-41., -4.), 0.1), (Kind::Logs, (-26.6, -12.4), 1.6), (Kind::Rack, (-34.6, 10.), 0.3), (Kind::Rack, (-18.4, 24.6), 1.2),
        (Kind::Ring, (59., -62.), 0.82),
    ],
    folk: &[(8., 6.6), (-6.2, 6.2), (-12.2, -9.6), (8., -7.), (-11.4, 2.6), (17.4, 8.6), (-4.4, -18.6), (6.8, 9.4)],
    tree: Objekt::Gran,
    trees: &[
        ((-15., -18.), 1.1), ((-28., -24.), 1.3), ((6., -23.), 1.2), ((22.6, -27.2), 1.), ((37., -33.), 1.2), ((39.6, -47.6), 1.3), ((52., -46.), 1.2), ((26., -44.), 1.3), ((17., -42.), 1.2), ((30., 15.), 1.2), ((34., 18.), 1.), ((36., 36.), 1.3),
        ((40., 44.), 1.2), ((21., 46.), 1.1), ((4., 34.), 1.2), ((2., 48.), 1.3), ((-26., 24.), 1.2), ((-34., 30.), 1.1), ((-10., 54.), 1.3), ((54., 10.), 1.2), ((56., -12.), 1.3), ((-45., -16.), 1.1), ((-14., -42.), 1.3), ((-12., -52.), 1.2), ((11., -52.), 1.3), ((52., 20.), 1.1),
    ],
};

/// The harbour of Leth as capsules, dug from the head under the bridge to the
/// reeds in the south.
pub(super) const CUT: &[(P, P, f32)] = &[((-36., -12.), (-38., 40.), 10.), ((-38., 40.), (-28., 76.), 10.5), ((-24., 84.), (-10., 97.), 13.)];
/// Metres from the edge of the harbour. Negative in the water.
pub(super) fn cut(q: Vec2) -> f32 {
    // The bridge closes the head with a straight wall.
    CUT.iter().map(|&(a, b, r)| segavst(q, v(a), v(b)) - r).fold(f32::INFINITY, f32::min).max(2.2 - q.y)
}

/// A trading city on a shelf between the hill and the wetland. Cargo comes in on
/// the low quay, is lifted to the high one and leaves by three roads.
pub(super) const LETH: Plan = Plan {
    streets: &[
        // North, up through the city to the road for Tavara.
        (3., &[(0., -2.), (2., -14.), (8., -27.), (-3., -40.), (6., -55.), (24., -66.), (34., -88.)]),
        // West, over the head of the harbour.
        (3.2, &[(-3., -1.), (-17., -2.), (-28., -4.), (-46., -4.), (-62., -8.)]),
        // East to the paddocks.
        (2.8, &[(3., 0.), (16., -1.), (30., -3.), (46., 1.), (58., 3.)]),
        // The carters' ramp, round the garden and down to the low quay.
        (2.6, &[(4., 3.), (10., 14.), (16., 28.), (8., 44.), (-4., 58.), (-16., 68.)]),
        // The low quay.
        (2., &[(-16., 68.), (-20.6, 54.), (-24., 40.), (-23.2, 22.), (-22.9, 7.)]),
        // The high quay.
        (3.4, &[(-10.6, 2.), (-11.3, 16.), (-12.6, 34.)]),
        // The wool lane on the far bank.
        (1.8, &[(-62., -8.), (-65., 8.), (-58., 22.), (-54., 36.), (-50., 52.)]),
        // The porters' lane behind the western houses.
        (1.5, &[(-3., -40.), (-18., -36.), (-34., -32.), (-48., -22.), (-50., -5.)]),
    ],
    grades: &[
        &[11., 11., 11.6, 13.5, 16.6, 19.6, 23.2], &[11., 11., 11., 11., 10.6], &[11., 11., 11., 10.8, 10.4], &[11., 11., 10.2, 7.6, 4.7, 1.9], &[1.9; 5], &[11.; 3],
        &[10.6, 8.4, 5.4, 3.2, 1.9], &[13.5, 13.9, 13.8, 12.4, 11.],
    ],
    gates: 2,
    square: ((0., -1.), (17., 14.)),
    ground: |q| {
        let c = cut(q);
        let hill = 11. + 15. * mjuk(-26., -84., q.y) * mjuk(-112., -30., q.x);
        let dry = if q.x > -36. {
            // The quay wall. South of the garden the shelf runs down to the reeds.
            let shelf = lerp(hill, 1.9, mjuk(36., 76., q.y));
            lerp(1.9, shelf, mjuk(7.7, 9.3, c))
        } else {
            lerp(1.9 + 6.1 * mjuk(6., 30., c) * mjuk(80., 50., q.y), hill, mjuk(5., -3., q.y))
        };
        lerp(dry, -2.3, mjuk(1.45, -0.9, c))
    },
    hold: |q| mjuk(98., 76., q.length()).max(mjuk(26., 12., cut(q))) * mjuk(129., 116., q.length()),
    houses: &[
        (House::Oven, (19., -17.5)),
        (House::Inn, (-10., -22.6)),
        (House::Forge, (27., 6.6)),
        (House::Barn, (39., -10.)),
        (House::Cottage, (16.5, -29.)),
        (House::Cottage, (-11.2, -47.6)),
        (House::Forge, (-26., -13.)),
        (House::Barn, (44., 10.3)),
        (House::Cottage, (-40., -12.6)),
        (House::Oven, (9., -43.)),
        (House::Forge, (-63., 31.)),
        (House::Barn, (-60., 46.)),
    ],
    more: &[
        (House::Cottage, (-3.6, -54.6), 15.6), (House::Inn, (10.1, -68.5), 17.4), (House::Cottage, (19., -53.9), 17.), (House::Cottage, (36.1, -73.8), 20.), (House::Oven, (21.2, -80.5), 21.),
        (House::Oven, (-22.5, -43.4), 13.8), (House::Cottage, (-36., -39.4), 13.6), (House::Cottage, (-31.4, -24.6), 13.6), (House::Cottage, (-54.6, -27.), 12.),
        (House::Oven, (20.6, 18.), 11.), (House::Cottage, (19.4, 39.8), 9.), (House::Oven, (9.4, 57.6), 6.), (House::Cottage, (52.4, -8.), 10.6),
        // White houses on the hill, seen from every quay.
        (House::Cottage, (-12., -88.), 25.), (House::Oven, (-31., -85.), 25.), (House::Cottage, (4., -92.), 24.),
        // Wool merchants above the far bank.
        (House::Cottage, (-55.4, 9.6), 6.6), (House::Oven, (-72.6, 15.), 8.2),
    ],
    spring: None,
    towers: &[((-14., -66.), 1.9), ((-55., -66.), 1.9), ((14.6, 5.), SMALL), ((-17.4, 4.6), SMALL), ((-5.4, 13.4), SMALL), ((5.9, -15.6), SMALL), ((-26.9, 10.), SMALL), ((-27.2, 24.), SMALL), ((-27.4, 42.), SMALL), ((-24., 57.), SMALL), ((-32., -0.2), SMALL), ((-44., -7.9), SMALL), ((-1.2, 48.2), SMALL)],
    walls: &[
        // Parapets along the high quay and the bridge.
        &[(-16.2, 16.), (-16.8, 26.), (-18.2, 38.)], &[(-20.6, -0.4), (-51., -0.4)], &[(-31., -7.7), (-35., -7.7)], &[(-44.6, -8.), (-48., -8.)],
        // The garden over the ramp, and yards on the hill.
        &[(-8., 36.8), (-2., 38.), (6., 36.6)], &[(-4., 20.), (-8., 23.), (-9., 29.)],
        &[(23.6, -33.), (27., -29.), (25., -23.)], &[(14.6, -48.6), (20., -45.), (21., -38.)], &[(34., 12.), (36., 17.), (48., 18.), (51., 13.)], &[(-69., 36.), (-71., 42.), (-68., 50.)], &[(-17., -28.), (-20., -21.)],
    ],
    things: &[
        // Masts carry the public scale and the cloth over the square. `sodra.gd` ties its ropes to them.
        (Kind::Mast, (16.6, 7.6), 0.), (Kind::Mast, (-1.5, 15.4), 0.), (Kind::Mast, (-15.3, 8.8), 0.), (Kind::Mast, (-15.6, -9.6), 0.), (Kind::Mast, (-5.4, -16.), 0.), (Kind::Mast, (13.6, -11.6), 0.),
        (Kind::Crane, (-15., 13.), 0.), (Kind::Crane, (-26.3, 33.), 0.),
        // Wool, grain and copper change hands round the square and along the low quay.
        (Kind::Table, (-5.9, 11.), -0.3), (Kind::Awning, (-6., 11.4), -0.3), (Kind::Table, (-12.4, -5.6), 1.3), (Kind::Awning, (-12.7, -5.7), 1.3), (Kind::Table, (11.4, -8.4), -0.8), (Kind::Awning, (11.7, -8.7), -0.8),
        (Kind::Table, (12.8, 3.8), 1.3), (Kind::Table, (-20.5, 14.), 1.57), (Kind::Awning, (-20.3, 14.), 1.57), (Kind::Table, (-21.1, 29.), 1.57), (Kind::Awning, (-20.9, 29.), 1.57),
        (Kind::Sacks, (-3.2, 12.4), 0.4), (Kind::Sacks, (-26.2, 20.), 1.5), (Kind::Sacks, (-26.6, 37.4), 1.5), (Kind::Sacks, (14.4, -4.8), 1.4), (Kind::Sacks, (-22., 60.), 0.6), (Kind::Sacks, (-16.2, 20.), 1.5),
        (Kind::Barrel, (-20.6, 18.), 0.), (Kind::Barrel, (-20.7, 19.2), 0.), (Kind::Barrel, (-20.9, 25.4), 0.), (Kind::Barrel, (-4.8, -14.), 0.), (Kind::Barrel, (19.6, 2.8), 0.), (Kind::Barrel, (-15.4, 17.4), 0.),
        (Kind::Cart, (-8.6, -9.2), 0.5), (Kind::Cart, (-58.4, 4.), 1.9), (Kind::Cart, (34.4, 3.6), 0.1), (Kind::Rack, (-57.4, 16.4), 1.1), (Kind::Logs, (23.2, 1.9), 0.2), (Kind::Logs, (-31.8, -9.), 0.),
        (Kind::Jetty, (-30.6, 46.6), 0.25), (Kind::Jetty, (-42.4, 30.), 0.), (Kind::Jetty, (-38., 60.), 0.3),
        (Kind::Boat, (-29.6, 31.), 1.5), (Kind::Boat, (-29.4, 15.), 1.6), (Kind::Boat, (-41., 12.), 1.4), (Kind::Boat, (-42.6, 33.), 0.3), (Kind::Boat, (-33.8, 49.6), 0.4), (Kind::Boat, (-28., 74.), 0.9), (Kind::Boat, (-14., 92.), 0.5),
        (Kind::Line, (30., -19.), 0.5), (Kind::Line, (-31., -47.6), 0.2), (Kind::Line, (-50.4, 27.), 1.3),
        (Kind::Banner, (-17.6, -5.8), 0.), (Kind::Banner, (-17.6, 1.9), 0.), (Kind::Banner, (-19.6, 9.4), 1.4), (Kind::Banner, (-20.9, 35.), 1.5),
        (Kind::Reeds, (-44., 66.), 0.6), (Kind::Reeds, (-41., 76.), 0.9), (Kind::Reeds, (-34., 86.), 0.9), (Kind::Reeds, (-24., 97.), 0.7), (Kind::Reeds, (-15., 76.), 0.9), (Kind::Reeds, (-5., 84.), 0.9), (Kind::Reeds, (2., 92.), 1.3), (Kind::Reeds, (3., 101.), 1.9), (Kind::Reeds, (-6., 108.), 0.1), (Kind::Reeds, (-18., 105.), 0.5),
        (Kind::Lilies, (-36., 72.), 0.), (Kind::Lilies, (-20., 92.), 1.), (Kind::Lilies, (-4., 98.), 2.), (Kind::Lilies, (-46., 44.), 0.6),
    ],
    folk: &[
        (8.6, 5.2), (-7.6, 6.2), (-10.6, -4.6), (9.6, -6.6), (13., -2.4), (-13.6, 1.4), (-22.4, 14.6), (-22.8, 29.4), (-21., 50.), (-19.4, 60.6), (-57.2, 19.4), (1.6, -11.),
        (-58., -4.2), (-59.4, -10.6), (29.6, -84.4), (36., -84.), (55., -0.4), (55., 6.), (-10.4, 66.6), (-51.4, 50.),
        (40., 24.), (47., 27.), (55., 22.), (60., 14.),
    ],
    tree: Objekt::Gran,
    trees: &[
        ((-3., 30.), 1.2), ((3., 33.6), 1.), ((-6., 32.), 1.1), ((-7., 42.), 1.2), ((-10., 50.), 1.1), ((26., 27.), 1.2), ((28., 36.), 1.3), ((15., 48.6), 1.1), ((17., 64.), 1.2),
        ((27., -20.), 1.2), ((30., -30.), 1.3), ((26.6, -42.), 1.2), ((29., -50.), 1.3), ((31., -60.), 1.1), ((43., -66.), 1.3), ((-3., -73.), 1.3), ((-1., -66.), 1.), ((1., -81.), 1.2), ((-22., -74.), 1.3), ((-30., -58.), 1.2), ((-20., -56.), 1.1), ((-42., -76.), 1.3), ((-44., -50.), 1.2),
        ((-29., -52.), 1.), ((-46.4, -34.), 1.1), ((-61., -20.), 1.2), ((-66., -30.), 1.3), ((-20., -96.), 1.2), ((12., -97.), 1.3), ((30., -98.), 1.2), ((46., -20.), 1.2), ((60., -14.), 1.3), ((62., 30.), 1.2), ((-70., 22.), 1.2), ((-72., 56.), 1.3), ((-54., 60.), 1.1), ((-76., 0.), 1.3),
    ],
};
