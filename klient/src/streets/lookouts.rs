//! Views attach to actual plot marks, so a change of heading turns the view too.
//! Keep these doorways in the street book even if another shop has as many floors.
use super::*;

struct View {
    mark: u32,
    title: &'static str,
    eye: [f32; 3],
    aim: [f32; 3],
    walk: bool,
    dusk: bool,
}
const VIEWS: &[View] = &[
    View {
        mark: 3_109_000_033,
        title: "Lantern Cut",
        eye: [4.7, 1.65, 8.52],
        aim: [-13., 5.6, 8.45],
        walk: true,
        dusk: true,
    },
    View {
        mark: 3_000_000_034,
        title: "The Cloth Steps",
        eye: [3.9, 6.9, 8.6],
        aim: [-9., 6.7, 7.15],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_209_000_000,
        title: "Copper Exchange",
        eye: [-15., 5., 41.],
        aim: [-3., 25., 0.],
        walk: false,
        dusk: false,
    },
    View {
        mark: 40_000_440,
        title: "Court of Pearl",
        eye: [-23., 12., 39.],
        aim: [0., 9., 0.],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_003_010_027,
        title: "Chandler Row",
        eye: [3., 1.65, 7.74],
        aim: [-10., 5.1, 7.8],
        walk: true,
        dusk: false,
    },
    View {
        mark: 120_800_343,
        title: "The Lookout",
        eye: [-15., 12., 21.],
        aim: [0., 7., 0.],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_101_050_079,
        title: "Needle Lane",
        eye: [3.8, 1.65, 8.24],
        aim: [-11., 4.7, 8.2],
        walk: true,
        dusk: true,
    },
    View {
        mark: 3_001_010_076,
        title: "Weighhouse Street",
        eye: [5., 10., 8.],
        aim: [-8., 9., 6.],
        walk: false,
        dusk: false,
    },
    View {
        mark: 360_000_103,
        title: "The Azure Drum",
        eye: [10., 5., 42.],
        aim: [0., 9., 0.],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_000_000_281,
        title: "Rescue Line",
        eye: [-3.4, 1.66, 8.52],
        aim: [7.8, 6.1, 8.48],
        walk: true,
        dusk: false,
    },
    View {
        mark: 3_401_000_216,
        title: "The Sunseed Court",
        eye: [-4.7, 1.63, 16.0],
        aim: [1.0, 5.3, 1.0],
        walk: true,
        dusk: false,
    },
    View {
        mark: 3_511_000_143,
        title: "Thimble Wood Gardens",
        eye: [10.0, 6.7, -26.0],
        aim: [0.0, 3.8, -5.0],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_402_000_039,
        title: "Steam Court",
        eye: [16.0, 26.0, 30.0],
        aim: [0.0, 6.0, 10.0],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_703_000_721,
        title: "The Flood Measure",
        eye: [3.8, 1.63, 11.3],
        aim: [-8.0, 4.7, 6.5],
        walk: true,
        dusk: false,
    },
    View {
        mark: 3_819_000_033,
        title: "A Last Graft",
        eye: [-13.0, 5.8, -24.0],
        aim: [0.0, 3.0, -4.0],
        walk: false,
        dusk: false,
    },
    View {
        mark: 3_700_002_346,
        title: "Winter Grain",
        eye: [-14.0, 2.0, 18.0],
        aim: [-8.7, 5.3, 5.0],
        walk: true,
        dusk: false,
    },
    View {
        mark: 3_709_003_386,
        title: "Water Above the Stalls",
        eye: [-6.0, 1.65, 20.0],
        aim: [-11.0, 4.65, 6.0],
        walk: true,
        dusk: false,
    },
    View {
        mark: 3_109_000_163,
        title: "The Relay Loft",
        eye: [4.1, 1.65, 8.5],
        aim: [-10.0, 6.5, 8.5],
        walk: true,
        dusk: true,
    },
];

pub(super) fn featured(mark: u32) -> bool {
    VIEWS.iter().any(|v| v.mark == mark)
}

pub(crate) fn tour() -> VarArray {
    let ports: Vec<_> = towns::atlas()
        .filter(|t| t.layer == Layer::Reach && !t.buildings.is_empty())
        .collect();
    VIEWS
        .iter()
        .filter_map(|v| {
            let (place, stop, plot) = ports.iter().enumerate().find_map(|(i, t)| {
                if !t.buildings.iter().any(|b| b.seed == v.mark) {
                    return None;
                }
                choices(t)
                    .into_values()
                    .enumerate()
                    .find(|(_, b)| b.seed == v.mark)
                    .map(|(slot, b)| (i, slot, b))
            })?;
            let eye = plot.world(Vec3::from_array(v.eye));
            let aim = plot.world(Vec3::from_array(v.aim));
            Some(
                varray![
                    place as i32,
                    stop as i32,
                    v.title,
                    v3(eye),
                    v3(aim),
                    v.walk,
                    v.dusk
                ]
                .to_variant(),
            )
        })
        .collect()
}
