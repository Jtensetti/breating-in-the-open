//! Survey positions in the live terrain. Never duplicate a water height in UI code.
use godot::prelude::*;
use karna::{
    Vec2,
    varld::expanse::{
        deep,
        reach::{self, waters},
        sky,
    },
};

// Old names survive in work songs from each shore, load road or timber yard.
const NAMES: [&str; 20] = [
    "Wickwater",
    "Sailcloth Run",
    "The Scald",
    "Keelhauler's Beck",
    "Bellwater",
    "The Spare Mast",
    "The Black Kettle",
    "Lantern Wash",
    "Harpstring",
    "The Dye Pan",
    "Axlewater",
    "The Log Pool",
    "Stepwater",
    "Brine Mirror",
    "The Soot Baths",
    "Wispwater",
    "Anvil Tarn",
    "The Crown Well",
    "Hookwater",
    "Pipseed Mere",
];

pub(super) fn stops(index: usize, station: Option<usize>) -> VarArray {
    let point =
        |name: &str, at: Vec2, y: f32| varray![name, Vector3::new(at.x, y, at.y)].to_variant();
    let graph = waters::runs();
    let course = graph[index];
    let at = |r: &waters::Run, t: f32, label: &str| {
        let q = r.at(t);
        point(
            label,
            q,
            waters::sample(q).expect("surveyed waterline").level,
        )
    };
    let mut surface = vec![at(
        &course,
        0.,
        match course.head {
            waters::Head::Ice => "Glacier toe",
            waters::Head::Hot => "Hot spring",
            waters::Head::Rain => "Rain pool",
            _ => "Spring",
        },
    )];
    if course.has_fall() {
        surface.push(at(&course, 0.54, "Falls"));
    } else {
        surface.push(at(&course, 0.5, "Channel"));
    }
    surface.push(at(
        &course,
        1.,
        match course.outlet {
            waters::Outlet::Sea => "Estuary",
            waters::Outlet::Fen => "Wetland",
            _ => "Lake",
        },
    ));
    if let Some(fissure) = graph
        .iter()
        .find(|r| r.head == waters::Head::Fissure && r.from.distance(course.from) < 1200.)
    {
        surface.push(at(fissure, 0.45, "Lava channel"));
    }
    let surface: VarArray = surface.into_iter().collect();
    let mut high = VarArray::new();
    if let Some(isle) = sky::all()
        .iter()
        .find(|o| o.centre == reach::SIGHTS[index].1)
        && let Some(r) = isle.run()
    {
        for (t, label) in [(sky::Run::HEAD, "Seep"), (sky::Run::SINK, "Perched pool")] {
            high.push(&point(
                label,
                isle.centre + r.spine(t),
                isle.base + r.level(t),
            ));
        }
    }
    let mut low = VarArray::new();
    if let Some(i) = station {
        let seam = &deep::waters::courses()[i];
        let head = if seam.lava {
            "Fissure"
        } else if seam.hot {
            "Hot spring"
        } else {
            "Seep"
        };
        for (t, label) in [
            (0., head),
            (
                1.,
                if seam.lava {
                    "Basalt fan"
                } else {
                    "Cavern pool"
                },
            ),
        ] {
            let at = seam.at(t);
            let level = deep::waters::sample(at).expect("surveyed gallery").level;
            low.push(&point(label, at, level));
        }
    }
    varray![&surface, &high, &low, NAMES[index]]
}
