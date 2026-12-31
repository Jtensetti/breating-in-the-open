//! The bell metal run, fishing lines, dye couriers and winter post.
//! Each load uses a stable slot. All objects are real, streamed and solid.
//! Work stays outside the cart lane. The fire, wood and stone use the
//! ordinary gathering, combustion and updraft rules.
use super::*;
use crate::island_life::Scene;
use std::sync::OnceLock;

pub const LOADS: [Scene; 16] = [
    Scene::Cart,
    Scene::Stone,
    Scene::Forge,
    Scene::Bell,
    Scene::Net,
    Scene::Rope,
    Scene::Jar,
    Scene::Sail,
    Scene::Pen,
    Scene::Bake,
    Scene::Post,
    Scene::Signal,
    Scene::Orchard,
    Scene::Glass,
    Scene::Loom,
    Scene::Cloth,
];

mod freight;
const FIRST_RELAY: usize = 256;
const ROAD_ID: u32 = 0xd300_0000;
pub fn cargo(o: &Obj) -> usize {
    (o.id & 15) as usize
}

pub(super) fn set_up(v: &mut Varld) {
    static STOPS: OnceLock<Vec<Obj>> = OnceLock::new();
    let stops = STOPS.get_or_init(|| survey(v));
    // The survey can visit terrain, but no traveller should inherit it.
    v.bitar.borrow_mut().clear();
    for &o in stops {
        std::rc::Rc::make_mut(&mut v.platser)
            .entry((
                false,
                (o.pos.x / BIT).floor() as i32,
                (o.pos.z / BIT).floor() as i32,
            ))
            .or_default()
            .push(o);
    }
}

fn survey(v: &Varld) -> Vec<Obj> {
    let mut loads = vec![];
    let mut stop = |index: usize, mid: Vec2, axis: Vec2, load: usize, scale: f32| {
        let along = axis.normalize();
        let side = along.perp() * if index % 2 == 0 { 1. } else { -1. };
        // Check the actual collision terrain, other stalls and grown trees.
        // On a steep bank, move the whole group to the other shoulder.
        // Preserve the original harvest slots and their positions. The lighter
        // relay racks can use the dry inner edge of a steep cut.
        let relay = index >= FIRST_RELAY;
        let min_normal = if relay { 0.94 } else { 0.966 };
        let shoulders: &[f32] = if relay {
            &[8.8, 7.3, 11.5, 15.5, 18., 7.05, 6.7, 6.4, 6.1]
        } else {
            &[11.5, 8.8, 15.5, 18.]
        };
        for &shoulder in shoulders {
            for sign in [1., -1.] {
                let outer = side * sign;
                for shift in [0., -5., 6., -10., 11.] {
                    let p = mid + along * shift + outer * shoulder;
                    let here = |q: Vec2| vec3(q.x, v.hojd(q.x, q.y, false), q.y);
                    let free = |p: Vec2| {
                        let pos = here(p);
                        if pos.y < 0.7
                            || vag_avst(p) < 7.
                            || v.normal(pos.x, pos.z, false).y < min_normal
                            || matches!(v.mark(pos.x, pos.z, false), Mark::Vatten | Mark::Lava)
                        {
                            return false;
                        }
                        let mut empty = true;
                        v.objekt_nara(pos, 9., |o| {
                            if o.pos.distance_squared(pos) < (2.5 + o.s * 1.6).powi(2) {
                                empty = false;
                            }
                        });
                        empty
                            && loads
                                .iter()
                                .all(|other: &Obj| other.pos.distance_squared(pos) > 16.)
                    };
                    if !free(p) {
                        continue;
                    }
                    let rot = outer.x.atan2(-outer.y);
                    let id = ROAD_ID | (index as u32) << 8 | load as u32;
                    let mut group = vec![Obj {
                        pos: here(p),
                        sort: Objekt::Waypost,
                        rot,
                        s: scale,
                        id,
                    }];
                    let next = p - along * 4.6 + outer * 0.9;
                    if !relay && free(next) {
                        let sort = match LOADS[load] {
                            Scene::Forge | Scene::Bake | Scene::Glass | Scene::Signal => {
                                Objekt::Lager
                            }
                            Scene::Stone | Scene::Cart | Scene::Bell => Objekt::Sten,
                            Scene::Orchard | Scene::Loom | Scene::Pen => Objekt::Lov,
                            _ => Objekt::Gran,
                        };
                        group.push(Obj {
                            pos: here(next),
                            sort,
                            s: if sort == Objekt::Lager { 0.92 } else { 1.17 },
                            rot,
                            id: id | 0x10,
                        });
                    }
                    loads.extend(group);
                    return;
                }
            }
        }
    };
    for i in 0..4 {
        let start = by(i);
        let gate = dungeon(i);
        let out = start.normalize();
        // Cart leaving the market, casting bed, a finished bell at the gate.
        for (j, t) in [0.23, 0.54, 0.82].into_iter().enumerate() {
            let (site, tangent) = foundry::on_road(start, gate, t);
            stop(i * 32 + j, site, tangent, 4 * i + [0, 2, 3][j], 1.22);
        }
        let trail = INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y);
        for (j, w) in trail.windows(2).enumerate().skip(1) {
            stop(
                i * 32 + 4 + j,
                w[0].lerp(w[1], 0.56),
                w[1] - w[0],
                4 * i + [0, 1, 0, 2, 3, 1, 0][j],
                1.,
            );
        }
        for j in 0..9 {
            stop(
                i * 32 + 12 + j,
                out * (1440. + 132. * j as f32),
                out,
                4 * i + (j + 1) % 4,
                1.08,
            );
        }
        for j in 0..3 {
            let m = start.lerp(REGION[i].mitt, [0.25, 0.5, 0.73][j]);
            stop(i * 32 + 24 + j, m, out, 4 * i + j, 1.);
        }
    }
    for (i, town) in YTTRE.iter().enumerate() {
        for k in 0..2 {
            let d = town.mal(k) - town.mitt;
            stop(
                128 + 4 * i + k,
                town.mitt + d * 0.54,
                d,
                4 * (i % 4) + (k + i) % 4,
                1.12,
            );
        }
        for (k, t) in [0.12, 0.35, 0.68, 0.88].into_iter().enumerate() {
            let p = coast_road(i, t);
            stop(
                200 + 4 * i + k,
                p,
                coast_road(i, t + 0.001) - p,
                4 * (i % 4) + (k + 2 + i) % 4,
                1.15,
            );
        }
    }
    freight::place(stop);
    loads
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn production_chains_have_clear_lanes_and_solid_workbenches() {
        let v = Varld::ny();
        let mut ids = std::collections::HashSet::new();
        let mut seen = [false; 16];
        let mut tally = [0; 2];
        for o in v
            .platser
            .values()
            .flatten()
            .filter(|o| o.id >> 24 == ROAD_ID >> 24)
        {
            assert!(ids.insert(o.id));
            let q = vec2(o.pos.x, o.pos.z);
            assert!(vag_avst(q) >= 7.);
            assert_eq!(v.hojd(q.x, q.y, false), o.pos.y);
            if o.sort == Objekt::Waypost {
                let load = cargo(o);
                seen[load] = true;
                let solid = o.hinder().unwrap();
                assert!((solid.y1 - o.pos.y - o.s * LOADS[load].height()).abs() < 0.001);
                tally[0] += 1;
            } else {
                assert!(o.ger().is_some() || o.sort == Objekt::Lager);
                tally[1] += 1;
            }
        }
        println!(
            "Roadside {} loads, {} resources or hearths",
            tally[0], tally[1]
        );
        assert!(
            seen.into_iter().all(|s| s) && tally[0] >= 100 && tally[1] >= 42,
            "{seen:?}"
        );
        for i in 0..4 {
            for j in 0..3 {
                let slot = ROAD_ID | ((i * 32 + j) << 8);
                assert!(
                    ids.iter().any(|&id| id & !255 == slot),
                    "missing stop {i}/{j}"
                );
            }
        }
    }
}
