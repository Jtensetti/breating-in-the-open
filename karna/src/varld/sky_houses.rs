//! A common local plan for the mesh, movement, camera and tool rays.
//! The old cylindrical bounds are still used when placing houses and
//! rejecting distant samples. Only the pieces below block actual movement.
use super::{Hinder, Mark, OAR, Obj, Objekt, island_spring, skargard, strandradie};
use crate::brus::mjuk;
use crate::{Vec2, Vec3, vec3};
use std::f32::consts::{FRAC_1_SQRT_2, FRAC_PI_4};
use std::sync::OnceLock;

pub const FLOOR: f32 = 0.18;
pub const HEAD: f32 = 2.58;
pub const CEILING: f32 = 2.76;

pub(crate) fn is_house(o: &Obj) -> bool {
    super::cairnfall::is_lodge(o)
        || super::kettle::home(o).is_some()
        || o.pos.y > 150.
            && matches!(
                o.sort,
                Objekt::Hydda | Objekt::Stall | Objekt::Smedja | Objekt::Torn
            )
}

/// Old Wick has a locked service door and a solid shaft.
pub fn locked_beacon(o: &Obj) -> bool {
    o.sort == Objekt::Torn && o.id & 0xffff_ff00 == 0xd700_b000
}

#[derive(Clone, Copy)]
pub struct Plan {
    pub depth: f32,
    pub span: f32,
    pub opening: f32,
    pub radius: f32,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Part {
    Wall,
    Jamb,
    Lintel,
    Counter,
}

#[derive(Clone, Copy)]
pub struct Panel {
    pub kind: Part,
    pub center: Vec3,
    pub half: Vec3,
    pub yaw: f32,
}

impl Plan {
    pub fn new(sort: Objekt) -> Self {
        if sort == Objekt::Torn {
            Self {
                depth: 1.76,
                span: 1.11,
                opening: 0.92,
                radius: 2.11,
            }
        } else {
            Self {
                depth: 2.08,
                span: 1.37,
                opening: 1.04,
                radius: 2.51,
            }
        }
    }

    /// Octagon with a wider bay on the four cardinal faces. +Z is the door.
    pub fn panels(self, mut add: impl FnMut(Panel)) {
        let t = 0.105;
        let mid = (FLOOR + CEILING) * 0.5;
        let height = (CEILING - FLOOR) * 0.5;
        for side in 1..8 {
            let (width, depth) = if side % 2 == 0 {
                (self.span, self.depth)
            } else {
                (
                    (self.depth - self.span) * FRAC_1_SQRT_2,
                    (self.depth + self.span) * FRAC_1_SQRT_2,
                )
            };
            add(Panel {
                kind: Part::Wall,
                center: vec3(0., mid, depth - t),
                half: vec3(width, height, t),
                yaw: side as f32 * FRAC_PI_4,
            });
        }
        let post = (self.span - self.opening) * 0.5;
        for sign in [-1., 1.] {
            add(Panel {
                kind: Part::Jamb,
                center: vec3(sign * (self.opening + post), mid, self.depth - t),
                half: vec3(post, height, t),
                yaw: 0.,
            });
        }
        add(Panel {
            kind: Part::Lintel,
            center: vec3(0., (CEILING + HEAD) * 0.5, self.depth - t),
            half: vec3(self.opening, (CEILING - HEAD) * 0.5, t),
            yaw: 0.,
        });
        add(Panel {
            kind: Part::Counter,
            center: vec3(0., FLOOR + 0.41, 0.53 - self.depth),
            half: vec3(self.span * 0.78, 0.41, 0.32),
            yaw: 0.,
        });
    }
}

/// Godot uploads yaw = -obj.rot. The XZ basis of Hinder::lada instead
/// uses positive counterclockwise angles in the map plane.
fn local(o: &Obj, p: Vec3, yaw: f32) -> Vec3 {
    let (s, c) = (o.rot - yaw).sin_cos();
    o.pos + vec3(c * p.x - s * p.z, p.y, s * p.x + c * p.z) * o.s
}

pub(crate) fn obstacles(o: &Obj, p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if locked_beacon(o) {
        // Caller already tested the footprint against the query radius.
        out.push(o.hinder().expect("tower footprint"));
        return;
    }
    let plan = Plan::new(o.sort);
    let mut add = |h: Hinder| {
        if h.avst(p.x, p.z).0 < r {
            out.push(Hinder { id: o.id, ..h });
        }
    };
    plan.panels(|panel| {
        let c = local(o, panel.center, panel.yaw);
        let h = panel.half * o.s;
        add(Hinder::lada(
            c.x,
            c.z,
            h.x,
            h.z,
            o.rot - panel.yaw,
            c.y - h.y,
            c.y + h.y,
        ));
    });
    let mut disk = |radius, low, high| {
        add(Hinder::cyl(
            o.pos.x,
            o.pos.z,
            radius * o.s,
            o.pos.y + low * o.s,
            o.pos.y + high * o.s,
        ));
    };
    disk(plan.radius, -1.5, FLOOR);
    disk(plan.radius, CEILING, CEILING + 0.16);
    if o.sort == Objekt::Torn {
        disk(1.91, CEILING + 0.16, 5.54);
        disk(1.65, 5.54, 9.);
    } else {
        disk(1.75, CEILING + 0.16, 3.17);
        disk(0.78, 3.17, 3.4);
    }
    super::kettle::furnish(o, add);
}

#[derive(Clone, Copy)]
struct Pad {
    center: Vec2,
    apron: Vec2,
    height: f32,
    radius: f32,
}

/// Layout always samples the ungraded island. Both renderer and simulation
/// can then read this small, immutable list before any world tiles are loaded.
fn pads(island: usize) -> &'static [Pad] {
    static PADS: OnceLock<Vec<Vec<Pad>>> = OnceLock::new();
    &PADS.get_or_init(|| {
        let mut plots = vec![vec![]; OAR.len()];
        let mut objects = vec![];
        skargard::utrusta(&mut objects);
        for (_, o) in objects {
            if is_house(&o)
                && let Some((i, center)) = skargard::fot(o.pos)
            {
                // Cut into steep hillsides. Raising the path all the way to
                // a ridge would turn the last few strides into a cliff.
                let plan = Plan::new(o.sort);
                let (s, c) = o.rot.sin_cos();
                let apron = center + Vec2::new(-s, c) * (plan.depth * o.s + 1.3);
                let height = (o.pos.y - OAR[i].2).min(skargard::o_relief(i, apron) + 0.55);
                plots[i].push(Pad {
                    center,
                    apron,
                    height,
                    radius: plan.radius * o.s,
                });
            }
        }
        plots
    })[island]
}

/// Keep grass outside the floor boards.
pub fn o_marktyp(i: usize, q: Vec2) -> Mark {
    if pads(i)
        .iter()
        .any(|pad| q.distance_squared(pad.center) < (pad.radius + 0.2).powi(2))
    {
        Mark::Sten
    } else {
        skargard::o_marktyp(i, q)
    }
}

pub fn o_relief(i: usize, q: Vec2) -> f32 {
    let natural = skargard::o_relief(i, q);
    // On overlapping aprons, switching abruptly to the nearest house
    // cuts a step through the path. Blend the cuts by their strength.
    // The odds w/(1-w) preserve an isolated pad's original smoothstep
    // and give the actual floor precedence over any neighbouring apron.
    let mut sum = natural;
    let mut total = 1.;
    for pad in pads(i) {
        let d = q.distance_squared(pad.center);
        // The training docks and the shepherds' branch already have
        // surveyed doorsteps on the grade of their approach roads.
        let door = if (14..=175).contains(&i) {
            q.distance_squared(pad.apron)
        } else {
            9.
        };
        if d >= (pad.radius + 3.).powi(2) && door >= 9. {
            continue;
        }
        // Carry the floor out to the reserved doorstep. A steep natural
        // slope there can put an idle visitor into a slide.
        let weight = mjuk(pad.radius + 3., pad.radius, d.sqrt())
            .max(mjuk(3., 0.84, door.sqrt()));
        if weight == 1. {
            sum = pad.height;
            total = 1.;
            break;
        }
        let influence = weight / (1. - weight);
        total += influence;
        sum += pad.height * influence;
    }
    let height = sum / total;
    if height == natural {
        return natural;
    }
    let rim = mjuk(0., 1., strandradie(i, q) - q.length());
    let bank = island_spring(i).map_or(1., |s| mjuk(0., 2.2, s.clearance(q)));
    natural + (height - natural) * rim * bank
}

pub(super) fn seat_props(objects: &mut [(bool, Obj)]) {
    for (_, o) in objects {
        if let Some((i, q)) = skargard::fot(o.pos) {
            if is_house(o) {
                o.pos.y = OAR[i].2 + o_relief(i, q);
            } else {
                o.pos.y += o_relief(i, q) - skargard::o_relief(i, q);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, knapp, steg};
    use crate::proto::{avkvantisera, kvantisera};
    use crate::strid::inom_rackhall;
    use crate::varld::Varld;
    use crate::{DT, vec2};

    // Same spacing and radius as the client's third-person camera.
    fn camera_clear(scene: &Omgivning, a: Vec3, b: Vec3) -> bool {
        let steps = (a.distance(b) / 0.35).ceil() as i32;
        let mut obstacles = vec![];
        (1..=steps).all(|step| {
            let p = a.lerp(b, step as f32 / steps as f32);
            scene.hinder(p, 0.25, &mut obstacles);
            p.y >= scene.mark(p) + 0.25
                && !obstacles
                    .iter()
                    .any(|h| p.y > h.y0 && p.y < h.y1 && (h.r > 0.26 || h.hx > 0.))
        })
    }

    fn walk(scene: &Omgivning, k: &mut Kropp, target: Vec3) -> bool {
        for _ in 0..100 {
            let d = target - k.pos;
            let input = Indata {
                dir: vec2(d.x, d.z).clamp_length_max(1.),
                ..Default::default()
            };
            let input = avkvantisera(&kvantisera(&input));
            let start = k.pos;
            steg(k, &MANNISKA, &input, scene, false, DT);
            if k.lage == Lage::Klattra || k.pos.distance(start) > 0.55 {
                return false;
            }
            if k.pos.distance(target) < 0.08 && k.vel.length() < 0.05 && k.lage == Lage::Mark {
                return true;
            }
        }
        false
    }

    fn inspect(scene: &Omgivning, o: &Obj, depth: f32, ceiling: f32) -> Result<(), String> {
        let floor = o.pos + Vec3::Y * (FLOOR * o.s);
        let exterior = local(o, Vec3::Z * (depth + 1.3 / o.s), 0.);
        let exterior = exterior.with_y(scene.mark(exterior));
        let mut k = Kropp {
            pos: exterior,
            ork: MANNISKA.maxork,
            ..Default::default()
        };
        for _ in 0..10 {
            steg(&mut k, &MANNISKA, &Indata::default(), scene, false, DT);
        }
        if k.pos.distance(exterior) > 0.02 || k.lage != Lage::Mark {
            return Err(format!(
                "blocked approach at {exterior}, moved to {}",
                k.pos
            ));
        }
        if !walk(scene, &mut k, floor) {
            return Err(format!(
                "cannot walk in from {exterior}, stopped at {} {:?}",
                k.pos, k.lage
            ));
        }
        let eye = floor + Vec3::Y * 1.38;
        let door = exterior.with_y(eye.y);
        let side = local(o, Vec3::X * (depth + 0.65), 0.).with_y(eye.y);
        let roof = eye + Vec3::Y * 4.;
        for (target, open) in [(door, true), (side, false), (roof, false)] {
            if scene.fri_sikt(eye, target) != open
                || camera_clear(scene, eye, target) != open
                || inom_rackhall(scene, eye, target) != open
            {
                return Err(format!(
                    "sight from {eye} to {target} should be open={open}"
                ));
            }
        }
        // A short jump hits the actual underside of the roof. Rest on the
        // same boards afterwards, then walk out of the doorway again.
        let mut peak = k.pos.y;
        for tick in 0..40 {
            let input = Indata {
                knappar: if tick == 0 { knapp::HOPP } else { 0 },
                ..Default::default()
            };
            steg(&mut k, &MANNISKA, &input, scene, false, DT);
            peak = peak.max(k.pos.y);
        }
        if peak < floor.y + 0.1
            || peak + MANNISKA.h > o.pos.y + ceiling * o.s + 0.002
            || k.pos.distance(floor) > 0.1
            || k.lage != Lage::Mark
        {
            return Err(format!(
                "jump reached {peak}, landed at {} instead of {floor}",
                k.pos
            ));
        }
        if !walk(scene, &mut k, exterior) {
            return Err(format!(
                "cannot walk out to {exterior}, stopped at {} {:?}",
                k.pos, k.lage
            ));
        }
        Ok(())
    }

    #[test]
    fn nine_cairnfall_workrooms_have_open_doors_and_closed_walls() {
        let world = Varld::ny();
        let scene = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut rooms = vec![];
        world.objekt_nara(vec3(3090., 80., 1230.), 130., |o| {
            if super::super::cairnfall::is_lodge(o) {
                rooms.push(*o);
            }
        });
        assert_eq!(rooms.len(), 9);
        for o in rooms {
            assert!(is_house(&o));
            inspect(&scene, &o, Plan::new(o.sort).depth, CEILING)
                .unwrap_or_else(|e| panic!("Cairnfall {:x}: {e}", o.id));
        }
    }

    #[test]
    fn every_high_drift_building_has_a_clear_way_in_and_out() {
        let world = Varld::ny();
        let scene = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut results = [0; 4];
        let mut failures = vec![];
        for (i, &(x, z, y, r)) in OAR.iter().enumerate() {
            let mut buildings = vec![];
            world.objekt_nara(vec3(x, y, z), r, |o| {
                if is_house(o) && skargard::fot(o.pos).map(|p| p.0) == Some(i) {
                    buildings.push(*o);
                }
            });
            for o in buildings {
                let slot = match o.sort {
                    Objekt::Hydda => 0,
                    Objekt::Stall => 1,
                    Objekt::Smedja => 2,
                    Objekt::Torn => 3,
                    _ => unreachable!(),
                };
                if locked_beacon(&o) {
                    let eye = o.pos + Vec3::Y * 1.6;
                    let door = local(&o, Vec3::Z * 3., 0.).with_y(eye.y);
                    assert!(!scene.fri_sikt(door, eye) && !camera_clear(&scene, door, eye));
                    assert!(!inom_rackhall(&scene, door, eye));
                    continue;
                }
                results[slot] += 1;
                if let Err(e) = inspect(&scene, &o, Plan::new(o.sort).depth, CEILING) {
                    failures.push(format!("Island {i}, {:?} {:x}: {e}", o.sort, o.id));
                }
            }
        }
        let mut mills = 0;
        for &(name, x, z, angle, scale) in crate::gard::PLATS {
            if name != "mill" {
                continue;
            }
            // Only the test target needs an Obj transform. All collision
            // comes from the real mill placement via Omgivning.
            let o = Obj {
                sort: Objekt::Hydda,
                pos: vec3(x, 330., z),
                s: scale,
                rot: -angle,
                id: 0,
            };
            if let Err(e) = inspect(&scene, &o, 2.42, crate::gard::MILL_CEILING) {
                failures.push(format!("Kite's End mill at {x},{z}: {e}"));
            }
            mills += 1;
        }
        println!("Houses, stables, smithies and towers visited: {results:?}, plus {mills} mills");
        assert_eq!(mills, 6);
        assert!(results.iter().sum::<usize>() >= 220 && results.iter().all(|n| *n > 0));
        assert!(
            failures.is_empty(),
            "{} failures\n{}",
            failures.len(),
            failures.join("\n")
        );
    }
}
