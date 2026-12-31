use super::*;
use crate::varld::{self, towns};
use std::collections::{BTreeMap, HashSet};

fn bed(t: &Town, p: Vec3) -> f32 {
    match t.layer {
        Layer::Reach => {
            let y = varld::surface_floor(p.x, p.z);
            assert!(
                y > 0.82 && reach::contact(xz(p)).is_none_or(|s| y > s.level && !s.glacier),
                "{} {p:?}",
                t.name
            );
            y
        }
        Layer::Under => {
            let y = varld::under_floor(p.x, p.z);
            assert!(
                deep::waters::sample(xz(p)).is_none_or(|s| y > s.level),
                "{} {p:?}",
                t.name
            );
            y
        }
        Layer::Drift => {
            let y = sky::support(p.with_y(950.)).unwrap().0;
            assert!(
                sky::water(p.with_y(y)).is_none() && !sky::glacier(p.with_y(y)),
                "{} {p:?}",
                t.name
            );
            y
        }
    }
}

#[test]
fn survey_book_has_unique_plots_and_open_frontages() {
    let mut seeds = HashSet::new();
    let mut names = HashSet::new();
    let mut tally = BTreeMap::new();
    let mut street = 0.;
    let mut levels = 0;
    let mut styles = HashSet::new();
    let mut layers = [0; 3];
    for t in towns::all() {
        assert!(names.insert(t.name));
        assert!(!t.buildings.is_empty(), "{}", t.name);
        for (i, b) in t.buildings.iter().enumerate() {
            assert!(seeds.insert(b.seed), "{b:?}");
            styles.insert(b.style);
            *tally.entry(b.kind).or_insert(0) += 1;
            layers[t.layer as usize] += 1;
            levels += b.floors as usize;
            for other in &t.buildings[..i] {
                assert!(
                    !survey::overlaps(b, other),
                    "{}: {b:?} touches {other:?}",
                    t.name
                );
            }
            if b.kind == Use::Stable {
                assert!(b.rise <= 0.401);
            }
            if b.floors > 1 {
                assert!(b.hx >= 3.9 && b.hz >= 5.);
            }
            assert!(
                t.lanes.iter().any(|&(_, end, _)| {
                    let p = b.local(end);
                    p.x.abs() < 0.1 && (p.z - b.hz - 2.35).abs() < 0.1
                }),
                "{}: no frontage {b:?}",
                t.name
            );
        }
        for &(a, b, w) in &t.lanes {
            assert!(w > 0.8 && a.distance(b) > 0.01 && a.distance(b) < 3.2);
            street += a.distance(b);
        }
    }
    println!(
        "{} sites, {} plots, {levels} storeys, {street:.0} m of lanes, {layers:?}\n{tally:?}",
        names.len(),
        seeds.len()
    );
    assert_eq!(names.len(), 56 + BYWAYS.len());
    assert_eq!(styles.len(), 8);
    assert_eq!(tally.len(), 14);
}

#[test]
fn every_foundation_and_stair_meets_the_collision_surface() {
    for t in towns::all() {
        for b in &t.buildings {
            let foot = b.world(vec3(0., 0., b.hz + 2.4));
            assert!(
                (bed(t, foot) - b.pos.y + b.rise).abs() < 0.045,
                "{} {b:?}",
                t.name
            );
            for x in [-b.hx, 0., b.hx] {
                for z in [-b.hz, 0., b.hz] {
                    let p = b.world(vec3(x, 0., z));
                    let depth = p.y - bed(t, p);
                    assert!(
                        depth >= 0. && depth < b.foundation,
                        "{} {b:?}, {x} {z} depth {depth}",
                        t.name
                    );
                }
            }
        }
        for &(a, b, _) in &t.lanes {
            assert!(
                (bed(t, a) - a.y).abs() < 0.06 && (bed(t, b) - b.y).abs() < 0.06,
                "{} {a:?} {b:?}",
                t.name
            );
        }
    }
}

#[test]
fn the_four_main_streets_and_eight_haul_stops_take_a_bellowram_both_ways() {
    use crate::{
        data::Sort,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        proto::JagLage,
        strid::fysik,
    };
    let world = varld::Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mount = fysik(&JagLage {
        rider: Some(Sort::Jattebock),
        maxork: MANNISKA.maxork,
        orkfaktor: 1.,
        ..Default::default()
    });
    assert!(mount.rider && !mount.klattrar);
    let mut total = 0.;
    let mut blocked = Vec::new();
    for (id, t) in towns::all()
        .iter()
        .enumerate()
        .filter(|(id, _)| *id < 4 || *id >= 56)
    {
        let mut path = districts::streets(id, t).remove(0).path;
        let start = path[0];
        let h = bed(t, vec3(start.x, 0., start.y));
        let mut body = Kropp {
            pos: vec3(start.x, h, start.y),
            ork: mount.maxork,
            ..Default::default()
        };
        path.extend_from_within(..path.len() - 1);
        let turn = path.len() / 2 + 1;
        path[turn..].reverse();
        for &target in &path[1..] {
            let d = target.distance(xz(body.pos));
            let steps = ((4. + 2. * d / mount.ga) / crate::DT).ceil() as usize;
            for _ in 0..steps {
                let delta = target - xz(body.pos);
                if delta.length() < 0.6 {
                    break;
                }
                let input = Indata {
                    dir: delta.normalize(),
                    knappar: 0,
                    ..Default::default()
                };
                steg(&mut body, &mount, &input, &env, false, crate::DT);
                assert!(
                    !matches!(body.lage, Lage::Klattra | Lage::Sim),
                    "{}: {:?}",
                    t.name,
                    body.pos
                );
            }
            if target.distance(xz(body.pos)) >= 0.6 {
                blocked.push((t.name, body.pos, target));
                break;
            }
            total += d;
        }
    }
    println!("Mounted street and verge travel: {total:.1} m");
    assert!(blocked.is_empty(), "{blocked:?}");
}
