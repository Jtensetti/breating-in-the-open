//! Reproduce with cargo test --frozen -p server --bin server roads::visibility -- --nocapture
//! Compare initial surface anchors on exactly the same journey, allowing a look
//! in any direction. This measures physical sight lines, not camera visibility,
//! visual recognition, or how often a moving animal crosses the road.
use super::*;
use karna::{
    DT,
    data::av_fron,
    instans::Rum,
    kropp::{self, Indata, Kropp, Lage, Omgivning},
    proto::JagLage,
    strid::fysik,
    verktyg::kroppsbas,
};

const RANGE: [f32; 2] = [35., 55.];

#[derive(Default, Clone, Copy)]
struct Gap {
    last_seen: usize,
    last_position: f32,
    peak: usize,
    start: f32,
    end: f32,
    visible_ticks: usize,
}

impl Gap {
    fn sample(&mut self, step: usize, metres: f32, seen: bool) {
        if seen {
            self.last_seen = step;
            self.last_position = metres;
            self.visible_ticks += 1;
        } else if step - self.last_seen > self.peak {
            self.peak = step - self.last_seen;
            self.start = self.last_position;
            self.end = metres;
        }
    }
}

// Use the same human eye and torso heights as the server's sight checks.
// Pre-existing villagers spawn a few cm above the terrain and settle. Put
// all cohorts on the actual collision surface before measuring.
fn anchors(world: &Varld, c: Cell) -> Vec<(Vec3, usize)> {
    befolkning(c)
        .into_iter()
        .filter(|b| {
            b.pos.y < 125.
                && (matches!(b.sort, Folk | Vakt | Ledare) || b.sort.def().lag == Lag::Vild)
        })
        .map(|b| {
            let p = flat(b.pos);
            (
                point(p, world.hojd(p.x, p.y, false) + 1.2),
                if wild::marked(b.id) {
                    2
                } else if b.id & !0xffff == ROAD {
                    if (b.id >> 4 & 4095) as usize >= lanes::FIRST {
                        2
                    } else {
                        1
                    }
                } else {
                    0
                },
            )
        })
        .collect()
}

fn visible(o: &Omgivning<'_>, eye: Vec3, nearby: &[(Vec3, usize)]) -> [[bool; 2]; 3] {
    let mut seen = [[false; 2]; 3];
    for &(target, fresh) in nearby {
        let d = eye.distance_squared(target);
        if d > RANGE[1].powi(2) {
            continue;
        }
        let min = usize::from(d > RANGE[0].powi(2));
        if seen[fresh][min] || !o.fri_sikt(eye, target) {
            continue;
        }
        for cohort in &mut seen[fresh..] {
            cohort[min..].fill(true);
        }
        if seen[0][0] {
            break;
        }
    }
    seen
}

#[test]
fn old_kettle_via_bellfoundry_to_greasewater() {
    // Match the movement benchmark in sim/riding.rs. Exercise every
    // human gait, plus a local Copperjaw and a Brindlehorn at steady pace.
    let world = Varld::ny();
    let mut route = karna::varld::foundry::LANE.to_vec();
    route.extend(INLAND_TRAIL.map(|q| vec2(-q.y, q.x)));
    // Patience is per destination. Add intermediate bearings along the
    // straight causeway for the slower walking gait, without stopping.
    let lighthouse = *route.last().unwrap();
    route.extend((1..=5).map(|k| lighthouse.lerp(YTTRE[6].mitt, k as f32 / 5.)));
    let planned = route.windows(2).map(|w| w[0].distance(w[1])).sum::<f32>();
    let mut cache = HashMap::new();
    for (rider, buttons) in [
        (None, kropp::knapp::WALK),
        (None, 0),
        (None, kropp::knapp::SPRING),
        (Some(Stenbagge), 0),
        (Some(Ragbock), 0),
    ] {
        let body = fysik(&JagLage {
            rider,
            maxork: av_fron(0).2,
            orkfaktor: 1.,
            ..Default::default()
        });
        let mut o = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let p = route[0];
        let mut k = Kropp {
            pos: point(p, world.hojd(p.x, p.y, false)),
            ork: body.maxork,
            ..Default::default()
        };
        let mut last = None;
        let mut nearby = vec![];
        let mut gaps = [[Gap::default(); 2]; 3];
        let mut steps = 0;
        let mut metres = 0.;
        let mut sample = |o: &Omgivning<'_>, p: Vec3, steps: usize, metres: f32| {
            let c = Cell::vid(0, p);
            if last != Some(c) {
                last = Some(c);
                nearby.clear();
                // Both sight distances fit inside one 64 m neighbour cell.
                for x in c.x - 1..=c.x + 1 {
                    for z in c.z - 1..=c.z + 1 {
                        let a = Cell { x, z, ..c };
                        nearby.extend_from_slice(
                            cache.entry(a).or_insert_with(|| anchors(&world, a)),
                        );
                    }
                }
            }
            let seen = visible(o, kroppsbas(p, rider) + Vec3::Y * 1.6, &nearby);
            for (row, flags) in gaps.iter_mut().zip(seen) {
                for (gap, flag) in row.iter_mut().zip(flags) {
                    gap.sample(steps, metres, flag);
                }
            }
        };
        sample(&o, k.pos, steps, metres);
        for &goal in &route[1..] {
            for _ in 0..12000 {
                let before = flat(k.pos);
                let d = goal - before;
                if d.length() < 0.6 {
                    break;
                }
                let input = Indata {
                    dir: d.normalize(),
                    knappar: buttons,
                    ..Default::default()
                };
                kropp::steg(&mut k, &body, &input, &o, false, DT);
                steps += 1;
                metres += before.distance(flat(k.pos));
                o.tid = steps as f64 * DT as f64;
                assert!(matches!(k.lage, Lage::Mark | Lage::Luft));
                sample(&o, k.pos, steps, metres);
                if steps % 90 == 0 {
                    world.glom(k.pos, 260.);
                }
            }
            assert!(goal.distance(flat(k.pos)) < 0.6, "stuck near {goal:?}");
        }
        assert!((metres - planned).abs() < 10.);
        let name = rider.map_or(
            match buttons {
                kropp::knapp::WALK => "Walk",
                kropp::knapp::SPRING => "Sprint with recovery",
                _ => "Jog",
            },
            |s| s.def().namn[1],
        );
        eprintln!("{name} {metres:.1}m in {:.1}s", steps as f32 * DT);
        for (i, d) in RANGE.iter().enumerate() {
            for (j, label) in ["original", "first roads", "now"].iter().enumerate() {
                let g = gaps[j][i];
                eprintln!(
                    "{d}m {label}: {:.2}s longest gap, {:.1}m from {:.1} to {:.1}m, {:.1}% of ticks in sight",
                    g.peak as f32 * DT,
                    g.end - g.start,
                    g.start,
                    g.end,
                    100. * g.visible_ticks as f32 / (steps + 1) as f32
                );
                assert!(g.visible_ticks > 0);
            }
            assert!(gaps[1][i].peak < gaps[0][i].peak);
            assert!(gaps[1][i].visible_ticks > gaps[0][i].visible_ticks);
            assert!(gaps[2][i].peak < gaps[1][i].peak);
            assert!(gaps[2][i].visible_ticks > gaps[1][i].visible_ticks);
        }
        for g in gaps {
            assert!(g[1].peak <= g[0].peak);
        }
    }
}

// Sample wilderness independently of where the population generator picked
// its dens. One fixed offset per cell, excluding water and impassable slopes.
// Like the travel audit, use real collision visibility and the original
// surface anchors. A land sample is not a continuous walking route.
#[test]
fn sight_from_unmarked_ground_and_the_market_lanes() {
    use std::{collections::HashSet, time::Instant};
    let world = Varld::ny();
    let o = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let start = Instant::now();
    let mut names = HashSet::new();
    let mut ids = HashSet::new();
    let mut herds = HashMap::<Sort, usize>::new();
    let mut count = 0;
    let mut peak = 0;
    let mut workers = 0;
    for x in -60..60 {
        for z in -60..60 {
            let c = Cell {
                x,
                z,
                rum: 0,
                under: false,
            };
            let all = befolkning(c);
            let mut here = 0;
            for b in all {
                if let Some(full) = name(b.id) {
                    assert_eq!(b.sort, Folk);
                    assert!(names.insert(full.clone()), "duplicate name {full}");
                    if (b.id >> 4 & 4095) / 128 == 6 && flat(b.pos).y > 500. {
                        eprintln!("{full} at ({:.1},{:.1})", b.pos.x, b.pos.z);
                    }
                    workers += 1;
                }
                if !wild::marked(b.id) {
                    continue;
                }
                assert!(ids.insert(b.id));
                let r = wild::beat(b.id).unwrap();
                for p in [r.start, r.end] {
                    assert_eq!(Cell::vid(0, p), c);
                    assert_eq!(world.hojd(p.x, p.z, false), p.y);
                    if b.sort.def().lag == Lag::Kvav {
                        assert_eq!(zon(0, p), Zon::Ytan);
                        assert!(vag_avst(flat(p)) >= 60.);
                    }
                }
                *herds.entry(b.sort).or_default() += 1;
                here += 1;
            }
            if here > 0 {
                count += 1;
            }
            peak = peak.max(here);
        }
        world.glom(Vec3::ZERO, 0.);
    }
    eprintln!(
        "{} wilderness animals and enemies across {count} cells, peak {peak}, {workers} named workers, generation and ownership check {:?}: {herds:?}",
        ids.len(),
        start.elapsed()
    );
    assert!(peak <= 6 && workers >= 550);
    for kind in [
        Stenrygg, Sandval, Jattebock, Ragbock, Flotare, Stenbagge, Vindlopare, Blasare, Buse,
        Kvaving,
    ] {
        assert!(herds.get(&kind).is_some_and(|n| *n > 0), "{kind:?} absent");
    }
    let mut cache = HashMap::new();
    let mut audit = |label: &str, points: Vec<Vec2>| {
        let mut totals = [[0usize; 2]; 3];
        let mut samples = 0;
        for q in points {
            let y = world.hojd(q.x, q.y, false);
            if !(1.0..123.).contains(&y)
                || world.normal(q.x, q.y, false).y < 0.8
                || matches!(world.mark(q.x, q.y, false), Mark::Vatten | Mark::Lava)
            {
                continue;
            }
            let eye = point(q, y + 1.6);
            let c = Cell::vid(0, eye);
            let mut nearby = vec![];
            for x in c.x - 1..=c.x + 1 {
                for z in c.z - 1..=c.z + 1 {
                    let a = Cell { x, z, ..c };
                    nearby.extend_from_slice(cache.entry(a).or_insert_with(|| anchors(&world, a)));
                }
            }
            let seen = visible(&o, eye, &nearby);
            for (row, flags) in totals.iter_mut().zip(seen) {
                for (n, flag) in row.iter_mut().zip(flags) {
                    *n += usize::from(flag);
                }
            }
            samples += 1;
            if samples % 120 == 0 {
                world.glom(eye, 260.);
            }
        }
        eprintln!("{label} {samples} samples, 35/55m hits original, first roads, now {totals:?}");
        assert!(samples > 150);
        assert!(totals[2][0] > totals[1][0]);
    };
    let mut points = vec![];
    for x in -59..59 {
        for z in -59..59 {
            let q = (vec2(x as f32, z as f32) + vec2(0.23, 0.68)) * CELL;
            if vag_avst(q) > 65. && q.length() > 80. {
                points.push(q);
            }
        }
    }
    audit("Off-road", points);
    let mut lanes = vec![];
    for t in (0..4)
        .map(by)
        .chain([LA])
        .chain(YTTRE.iter().map(|o| o.mitt))
    {
        for k in 0..28 {
            let angle = k as f32 * std::f32::consts::TAU / 28.;
            lanes.push(t + vec2(angle.cos(), angle.sin()) * if t == LA { 43. } else { 32. });
        }
    }
    audit("Markets", lanes);
}
