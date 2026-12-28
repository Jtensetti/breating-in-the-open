//! Each island has a named witness, a local trade and the physical trace
//! of an incident. The map, scenery, dialogue and barter use the same row.
mod layout;
use crate::data::{Sak, Sort};
use crate::varld::OAR;
pub(crate) use layout::dress;
use std::sync::OnceLock;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Scene {
    Sail,
    Signal,
    Orchard,
    Forge,
    Stone,
    Jar,
    Cloth,
    Pen,
    Cart,
    Glass,
    Post,
    Bake,
    Rope,
    Net,
    Bell,
    Loom,
}

impl Scene {
    pub fn height(self) -> f32 {
        match self {
            Scene::Sail => 2.18,
            Scene::Signal => 2.22,
            Scene::Orchard => 1.85,
            Scene::Forge => 1.46,
            Scene::Stone => 1.80,
            Scene::Jar => 1.18,
            Scene::Cloth => 1.92,
            Scene::Pen => 1.62,
            Scene::Cart => 1.50,
            Scene::Glass => 1.70,
            Scene::Post => 1.70,
            Scene::Bake => 1.64,
            Scene::Rope => 1.30,
            Scene::Net => 1.90,
            Scene::Bell => 1.73,
            Scene::Loom => 1.90,
        }
    }
}

pub struct Story {
    pub name: &'static str,
    pub worker: &'static str,
    pub work: &'static str,
    pub line: &'static str,
    pub material: Sak,
    pub wildlife: Sort,
    pub scene: Scene,
    pub accent: u32,
}

const BOOKS: [&str; 5] = [
    include_str!("island_life/inner.txt"),
    include_str!("island_life/north.txt"),
    include_str!("island_life/east.txt"),
    include_str!("island_life/south.txt"),
    include_str!("island_life/west.txt"),
];

fn read(id: usize, row: &'static str) -> Story {
    use Scene::*;
    let mut fields = row.split('|');
    let [index, name, worker, work, motif, tint, line] =
        std::array::from_fn(|_| fields.next().expect("incomplete island story"));
    assert_eq!(index.parse::<usize>().unwrap(), id);
    assert!(fields.next().is_none());
    let accent = u32::from_str_radix(tint, 16).unwrap();
    let scene = match motif {
        "Sail" => Sail,
        "Signal" => Signal,
        "Orchard" => Orchard,
        "Forge" => Forge,
        "Stone" => Stone,
        "Jar" => Jar,
        "Cloth" => Cloth,
        "Pen" => Pen,
        "Cart" => Cart,
        "Glass" => Glass,
        "Post" => Post,
        "Bake" => Bake,
        "Rope" => Rope,
        "Net" => Net,
        "Bell" => Bell,
        "Loom" => Loom,
        _ => panic!("Unknown scene on island {id}"),
    };
    let material = match scene {
        Forge | Bell => Sak::Malm,
        Glass | Signal => Sak::Frostglas,
        Orchard | Bake | Pen => Sak::Bar,
        Post | Cart => Sak::Tra,
        Stone | Jar => Sak::Sten,
        Sail | Net | Cloth | Loom | Rope => Sak::Vass,
    };
    let wildlife = match scene {
        Stone | Forge | Bell | Glass => Sort::Stenbagge,
        Jar | Net | Rope => Sort::Flotare,
        Sail | Signal | Post | Cloth | Cart => Sort::Vindlopare,
        _ => Sort::Ragbock,
    };
    Story {
        name,
        worker,
        work,
        line,
        material,
        wildlife,
        scene,
        accent,
    }
}

pub fn island_story(i: usize) -> &'static Story {
    static ALL: OnceLock<Vec<Story>> = OnceLock::new();
    &ALL.get_or_init(|| {
        let v: Vec<_> = BOOKS
            .iter()
            .flat_map(|b| b.lines())
            .enumerate()
            .map(|(i, row)| read(i, row))
            .collect();
        assert_eq!(v.len(), OAR.len());
        v
    })[i]
}

#[test]
fn stories_match_the_chart_and_every_named_stop() {
    use crate::varld::{FLYGLEDER, REDERIER};
    use std::collections::HashSet;
    let (mut names, mut workers, mut lines) = (HashSet::new(), HashSet::new(), HashSet::new());
    for i in 0..OAR.len() {
        let s = island_story(i);
        assert!(
            names.insert(s.name) && workers.insert(s.worker) && lines.insert(s.line),
            "duplicate in row {i}"
        );
        assert!(!s.work.is_empty() && (45..=165).contains(&s.line.chars().count()));
        assert!(crate::proto::barter_terms(i).is_some());
        if let Some(name) = crate::uppdrag::island_name(i as u8) {
            assert_eq!(s.name, name);
        }
    }
    for (route, name) in FLYGLEDER.iter().zip(REDERIER) {
        assert_eq!(island_story(*route.last().unwrap()).name, name);
    }
}
