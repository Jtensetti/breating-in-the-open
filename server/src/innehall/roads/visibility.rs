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
// both cohorts on the actual collision surface before measuring.
fn anchors(world: &Varld, c: Cell) -> Vec<(Vec3, bool)> {
    let mut list = original_population(c);
    let mut extra = vec![];
    populate(c, &mut extra);
    list.append(&mut extra);
    list.into_iter()
        .filter(|b| {
            b.pos.y < 125.
                && (matches!(b.sort, Folk | Vakt | Ledare) || b.sort.def().lag == Lag::Vild)
        })
        .map(|b| {
            let p = flat(b.pos);
            (
                point(p, world.hojd(p.x, p.y, false) + 1.2),
                b.id & !0xffff == ROAD,
            )
        })
        .collect()
}

fn visible(o: &Omgivning<'_>, eye: Vec3, nearby: &[(Vec3, bool)]) -> [[bool; 2]; 2] {
    let mut seen = [[false; 2]; 2];
    for &(target, fresh) in nearby {
        let d = eye.distance_squared(target);
        if d > RANGE[1].powi(2) {
            continue;
        }
        let min = usize::from(d > RANGE[0].powi(2));
        if seen[usize::from(fresh)][min] || !o.fri_sikt(eye, target) {
            continue;
        }
        for cohort in &mut seen[usize::from(fresh)..] {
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
    // Match the movement benchmark in sim/riding.rs. Use a local Copperjaw
    // and a Brindlehorn at a sustainable pace, without sprint or relocation.
    let world = Varld::ny();
    let mut route = vec![by(0), vec2(-280., 744.)];
    route.extend(INLAND_TRAIL.map(|q| vec2(-q.y, q.x)));
    route.push(YTTRE[6].mitt);
    let planned = route.windows(2).map(|w| w[0].distance(w[1])).sum::<f32>();
    let mut cache = HashMap::new();
    for rider in [None, Some(Stenbagge), Some(Ragbock)] {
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
        let mut gaps = [[Gap::default(); 2]; 2];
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
        let name = rider.map_or("Walk", |s| s.def().namn[1]);
        eprintln!("{name} {metres:.1}m in {:.1}s", steps as f32 * DT);
        for (i, d) in RANGE.iter().enumerate() {
            for (j, label) in ["before", "now"].iter().enumerate() {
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
        }
        for g in gaps {
            assert!(g[1].peak <= g[0].peak);
        }
    }
}
