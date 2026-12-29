//! Optional cartography snapshot. The height grid uses local coordinates.
//! All other points are world [x, z] in metres, including the river mouth.
//! VEYR_SURVEY=wards.json cargo test --frozen -p server --bin server export_ward_survey -- --ignored --nocapture
use super::*;
use serde_json::{Value, json};

const RADIUS: i32 = 240;
const STEP: usize = 2;

fn xz(p: Vec3) -> [f32; 2] {
    flat(p).to_array()
}

fn corners(at: Vec2, across: Vec2, along: Vec2) -> [[f32; 2]; 4] {
    [
        at - across - along,
        at + across - along,
        at + across + along,
        at - across + along,
    ].map(|p| p.to_array())
}

// The English voice catalogue uses quoted string pairs. Only request the
// lines assigned to speakers by the server, preserving punctuation and escapes.
fn line(key: &str) -> String {
    let tag = format!(r#""{key}":"#);
    let text = include_str!("../../../../../spel/skript/text.gd")
        .lines()
        .find_map(|s| s.trim().strip_prefix(&tag))
        .unwrap_or_else(|| panic!("Missing line for {key}"));
    serde_json::from_str(text.trim().trim_end_matches(','))
        .unwrap_or_else(|e| panic!("Invalid dialogue for {key}: {e}"))
}

fn population(sim: &Sim, i: usize) -> Vec<Value> {
    let mut actors = Vec::new();
    // Visit stops in a stable order. Resolve each proposed path through
    // the owning cell, including the final population and safety filters.
    for (key, site) in [
        (STREET + 2 * i, "street"),
        (STREET + 2 * i + 1, "street"),
        (FOLD + i, "yard"),
        (OUTCROP + i, "outcrop"),
    ] {
        for &(slot, proposed) in atlas().sites[&key].rounds() {
            let id = ROAD | (key as u64) << 4 | slot as u64;
            let home = befolkning(Cell::vid(0, proposed.start))
                .into_iter().find(|b| b.id == id)
                .unwrap_or_else(|| panic!("Missing actor in ward {i}, stop {key}, slot {slot}"));
            let actor = ny_bo(sim, &home);
            let path = patrol(&actor).expect("A ward actor has no active route");
            let species = actor.sort.def().namn[1];
            let (kind, role, name, voice) = if actor.sort == Folk {
                let (name, voice) = casting_voice(id, None).expect("Missing local speaker");
                assert_eq!(name, actor.stat.namn);
                let role = match speaker(key, slot as u64) {
                    Some((_, 0)) => "Market hand",
                    Some((_, 1)) => "Neighbour",
                    Some((_, 2)) => "Drover",
                    None if key == FOLD + i => "Yard drover",
                    _ => panic!("Unknown speaker at {key}"),
                };
                ("person", role, name, voice)
            } else if actor.stat.lag == Lag::Kvav {
                ("enemy", "Outcrop patrol", species.into(), "")
            } else {
                assert!(actor.sort.def().rid.is_some_and(|r| r.tam));
                ("mount", "Grazer", species.into(), "")
            };
            actors.push(json!({
                "name": name, "kind": kind, "role": role, "site": site,
                "a": xz(path.start), "b": xz(path.end),
                "sayingKey": voice, "saying": if voice.is_empty() { String::new() } else { line(voice) },
            }));
        }
    }
    actors
}

fn survey(sim: &Sim, w: &wards::Ward) -> Value {
    let i = w.index;
    let district = wards::district(i);
    let town = YTTRE[i];
    let people = REGION[district.people as usize];
    let mut heights = Vec::new();
    // Sample the same triangulated floor as a footstep. A deck stays a
    // separate polygon above the valley and never fills in the river bed.
    for z in (-RADIUS..=RADIUS).step_by(STEP) {
        for x in (-RADIUS..=RADIUS).step_by(STEP) {
            let p = w.point(x as f32, z as f32);
            let h = sim.varld.hojd(p.x, p.z, false);
            assert!(h.is_finite(), "Invalid floor in {} at ({x}, {z})", w.name);
            heights.push((h * 100.).round() as i32);
        }
    }
    let lane: Vec<_> = (0..=216).step_by(STEP).map(|t| {
        let z = t as f32;
        xz(w.point(w.lane(z), z))
    }).collect();
    let river = rivers::all().iter().find(|r| r.index == i);
    let water: Vec<_> = river.into_iter().flat_map(|r| r.nodes.iter().copied()).map(xz).collect();
    let stages: Vec<_> = river.into_iter().flat_map(|r| r.nodes.iter()).map(|p| p.y).collect();
    let seconds = river.map(|r| r.drift_times()).unwrap_or_default();
    let span = w.span();
    assert_eq!(river.is_some(), span.is_some());
    let bridge = span.map(|(at, _, _)| xz(at));
    let deck = span.map(|(at, dx, dz)| corners(flat(at), w.right * dx, w.back * dz));
    let screen = w.screen();
    let across = vec2(screen.rot.cos(), screen.rot.sin());
    let load = corners(vec2(screen.x, screen.z), across * screen.hx, across.perp() * screen.hz);
    let estates = &wards::estates()[i];
    let hall = estates.iter().find(|lot| lot.kind == 0).unwrap().name();
    let lots: Vec<_> = estates.iter().map(|lot| {
        let poly = corners(flat(lot.centre), -lot.back.perp() * lot.width, lot.back * lot.depth);
        let door = lot.point(0., lot.depth);
        assert!(lot.threshold(door));
        json!({"name": lot.name(), "poly": poly, "door": xz(door), "height": lot.height})
    }).collect();
    json!({
        "i": i, "name": w.name, "land": town.land, "port": town.ort, "portAt": town.mitt.to_array(),
        "yard": district.yard, "hall": hall,
        "start": w.centre.to_array(), "axis": w.back.to_array(), "side": w.right.to_array(),
        "heights": heights, "lane": lane, "water": water,
        "river": river.map_or("", |r| r.name), "source": river.map_or("", |r| r.source),
        "mouth": river.map_or("", |r| r.mouth),
        "levels": stages, "elapsed": seconds,
        "bridge": bridge, "bridgePoly": deck, "load": load, "cargo": format!("{:?}", district.screen),
        "lots": lots, "actors": population(sim, i), "bird": format!("{:?}", district.flock),
        "mount": district.mount.def().namn[1], "saying": line(district.saying),
        "sayingKey": district.saying, "people": people.folk[1], "peopleCode": district.people,
    })
}

#[test]
#[ignore = "Offline developer export. Set VEYR_SURVEY to the destination JSON file."]
fn export_ward_survey() {
    let path = std::env::var_os("VEYR_SURVEY").filter(|p| !p.is_empty())
        .expect("Set VEYR_SURVEY to an explicit output filename");
    let sim = Sim::ny(1);
    let mut output = vec![b'['];
    let mut actors = 0;
    for (index, w) in wards::all().iter().enumerate() {
        assert_eq!(index, w.index);
        let data = survey(&sim, w);
        actors += data["actors"].as_array().unwrap().len();
        if index != 0 { output.push(b','); }
        serde_json::to_writer(&mut output, &data).unwrap();
        sim.varld.retain_ground(|_, _| false);
    }
    output.push(b']');
    std::fs::write(&path, &output).expect("Cannot write the ward survey");
    println!("{} wards, {actors} actors, {} bytes at {path:?}", wards::all().len(), output.len());
}
