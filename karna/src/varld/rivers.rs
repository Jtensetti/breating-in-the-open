//! From the spring eye to the open sea. One downstream profile supplies
//! the bed, rendered surface, swimming depth and current. No chunk owns
//! a river, so the two banks agree even when loaded in reverse order.
use super::{Vec2, Vec3, lerp, mjuk, vec2, vec3, wards};
use std::sync::OnceLock;
pub mod plunge;
pub mod steps;

pub struct River {
    pub name: &'static str,
    pub source: &'static str,
    pub mouth: &'static str,
    pub index: usize,
    pub nodes: Vec<Vec3>,
    pub low: Vec2,
    pub high: Vec2,
    rock: bool,
    half: f32,
    speed: f32,
}
#[derive(Clone, Copy, Debug)]
pub struct Sample {
    pub level: f32,
    /// Local downstream velocity in m/s before the wader's feet touch bottom.
    pub current: Vec2,
    /// The main channel transports sediment to both margins of the reach.
    pub(super) channel_speed_squared: f32,
    distance: f32,
    width: f32,
    bank: f32,
    lip: f32,
    apron: f32,
    shelf: f32,
    shoal: f32,
}

pub fn all() -> &'static [River] {
    static RUNS: OnceLock<Vec<River>> = OnceLock::new();
    RUNS.get_or_init(|| {
        let names = [
            (1, "The Bobbin", "Sedge Eye", "Eelgrass Mouth", 0.48),
            (
                2,
                "Shuttle Beck",
                "Split Shell Spring",
                "Whistler Inlet",
                1.14,
            ),
            (4, "The Adze", "Hammer Spring", "The Long Fan", 1.46),
            (5, "Milk Run", "Blue Clay Seep", "The Porcelain Delta", 0.94),
            (8, "The Pip", "The Hollow Pear", "Windfall Cove", 0.74),
            (9, "The Little Vote", "First Well", "Counting Sands", 0.36),
            (10, "Needle Thread", "The Lens", "Green Shingle", 1.22),
            (11, "Meltwater", "The Ice Door", "Whitewash Bay", 1.03),
        ];
        names
            .into_iter()
            .map(|(index, name, source, mouth, speed)| {
                let w = &wards::all()[index];
                let (bridge, _, half) = w.span().unwrap();
                let at = vec2(bridge.x, bridge.z);
                let across = w.right * if w.right.dot(at) > 0. { 1. } else { -1. };
                let rock = matches!(index, 2 | 4 | 5 | 10 | 11);
                let shelf = (bridge.y - 4.1).min(23.);
                let rise = if rock {
                    5. + speed * 3.4
                } else {
                    1.8 + speed * 4.
                };
                let mut nodes = Vec::new();
                let mut push = |p: Vec2, h: f32| nodes.push(vec3(p.x, h, p.y));
                let phase = index as f32 * 2.71;
                // Each headwater starts in a closed rock bowl. Keep a straight
                // reach under the deck so the crossing meets both banks squarely.
                let upstream = if index == 4 {
                    88.
                } else {
                    108. + (phase.cos() * 15.)
                };
                for j in (1..=5).rev() {
                    let t = j as f32 / 5.;
                    let bend = (phase + t * 5.).sin() * (12. + speed * 5.) * mjuk(0.18, 0.65, t);
                    push(
                        at - across * (upstream * t) + w.back * bend,
                        shelf + rise * mjuk(0.12, 1., t),
                    );
                }
                push(at, shelf);
                let turn = 122. + 15. * phase.sin();
                for j in 1..=5 {
                    let t = j as f32 / 5.;
                    let bend = (t * 5. + phase).sin() * 14. * mjuk(0.23, 0.61, t);
                    push(
                        at + across * (turn * t) + w.back * (bend - 30. * t.powi(3)),
                        shelf * (1. - 0.38 * mjuk(0.20, 1., t)),
                    );
                }
                // Bend around the town and spread across the tidal shelf.
                // End beyond the last contour where the sea is always present.
                let elbow = at + across * (turn + 18.) - w.back * 73.;
                push(elbow, shelf * 0.49);
                let out = elbow.normalize();
                let length = 3816. - elbow.length();
                for j in 1..=12 {
                    let t = j as f32 / 12.;
                    let wave =
                        (phase + t * 12.).sin() * mjuk(0., 0.22, t) * (14. + 10. * phase.cos());
                    push(
                        elbow + out * (length * t) + out.perp() * wave,
                        shelf * 0.49 * (1. - mjuk(0., 0.72, t)),
                    );
                }
                let mut low = Vec2::splat(f32::INFINITY);
                let mut high = -low;
                for n in &nodes {
                    let p = vec2(n.x, n.z);
                    low = low.min(p);
                    high = high.max(p);
                }
                River {
                    index,
                    name,
                    source,
                    mouth,
                    nodes,
                    low: low - Vec2::splat(46.),
                    high: high + Vec2::splat(46.),
                    rock,
                    half,
                    speed,
                }
            })
            .collect()
    })
}

impl River {
    /// Travel time on the channel axis. Integrate the swimming current in
    /// short sections so spring pools and the tidal fan slow the drift.
    pub fn drift_times(&self) -> Vec<f32> {
        let mut elapsed = vec![0.];
        for pair in self.nodes.windows(2) {
            let delta = pair[1] - pair[0];
            let ds = vec2(delta.x,delta.z).length() / 8.;
            for j in 0..8 {
                let p = pair[0] + delta * ((j as f32 + 0.5) / 8.);
                let speed = sample(vec2(p.x,p.z)).expect("water on channel axis").current.length();
                elapsed.push(elapsed.last().unwrap() + ds / speed);
            }
        }
        elapsed
    }
}

// Inner and outer edges of the old floodplain's submerged slope.
fn shelf_limits(shoal: f32) -> (f32, f32) {
    (lerp(3.9, 1.6, shoal), lerp(7.1, 8.55, shoal))
}

fn field(p: Vec2) -> Option<Sample> {
    if p.length_squared() < 2840. * 2840. {
        return None;
    }
    for river in all() {
        if p.cmplt(river.low).any() || p.cmpgt(river.high).any() {
            continue;
        }
        let mut best = 46. * 46.;
        let mut hit = None;
        for (i, pair) in river.nodes.windows(2).enumerate() {
            let (a, b) = (pair[0], pair[1]);
            let delta = vec2(b.x - a.x, b.z - a.z);
            let u = p - vec2(a.x, a.z);
            let t = (u.dot(delta) / delta.length_squared()).clamp(0., 1.);
            let d = (u - delta * t).length_squared();
            if d < best {
                hit = Some((
                    i as f32 + t,
                    lerp(a.y, b.y, t),
                    delta,
                    delta.perp_dot(u) > 0.,
                ));
                best = d;
            }
        }
        let Some((s, level, delta, towpath)) = hit else {
            continue;
        };
        let apron = mjuk(13., 20., s);
        let away = mjuk(0.5, 2., (s - 5.).abs());
        let pool = mjuk(1.3, 0., s);
        let width = (if river.rock { 4.7 } else { 6.5 })
            + 3.6 * pool
            + 5. * apron
            + away * 1.1 * (s * 1.5 + river.index as f32).sin();
        let bank = lerp(
            river.half - 3.,
            width + if river.rock { 7. } else { 9. },
            away,
        );
        let lip = if river.rock {
            4.5 + pool * 5.
        } else {
            1.6 + pool
        };
        let speed = river.speed * (1. - pool * 0.85) * (1. - apron * 0.72);
        let direction = delta.normalize();
        let channel = direction * speed;
        let distance = best.sqrt();
        let shelf = if towpath { mjuk(21., 19.5, s) } else { 0. };
        // Bank friction follows the two different cross-sections below.
        // Leave the central stream untouched for the timed downstream drift.
        // Sediment fans out on the towpath side below the bridge.
        // Leave the opposite cut steep and the dry 9.6 m path intact.
        let shoal = mjuk(5.45, 6.35, s) * mjuk(8.15, 6.8, s);
        let (inner, outer) = shelf_limits(shoal);
        let core = lerp(width * 0.45, inner, shelf);
        let rim = lerp(bank, outer, shelf);
        let shear = mjuk(rim, core, distance);
        // Beyond either endpoint the nearest point is fixed. Fade along
        // the tangent too, so no plume ends abruptly against still water.
        let cap = if s == 0. || s == (river.nodes.len() - 1) as f32 {
            let end = river.nodes[s as usize];
            let past = (p - vec2(end.x, end.z)).dot(direction).abs();
            mjuk(width * 0.9, 0., past)
        } else {
            1.
        };
        return Some(Sample {
            level,
            current: channel * (shear * cap),
            channel_speed_squared: channel.length_squared(),
            distance,
            width,
            bank,
            lip,
            apron,
            shoal,
            shelf,
        });
    }
    None
}

pub fn sample(p: Vec2) -> Option<Sample> {
    if p.length_squared() < 2840. * 2840. { return plunge::sample(p).or_else(|| steps::sample(p)); }
    field(p).filter(|s| s.distance < s.bank + 3.)
}
pub(super) fn carve(p: Vec2, old: f32) -> f32 {
    let Some(s) = field(p) else { return old };
    let d = s.distance;
    if d > s.bank + 22. {
        return old;
    }
    // A lateral sill contains elevated water even where the old terrain
    // fell below the spring. Dissolve it as the estuary meets the sea.
    let ridge = (s.level + s.lip) * (1. - s.apron) - 5. * s.apron;
    let rim = lerp(old, old.max(ridge), mjuk(s.bank + 22., s.bank, d));
    let bed = s.level - 3.8 - 3. * s.apron;
    let channel = lerp(bed, rim, mjuk(s.width, s.bank, d));
    // A surviving strip of the former floodplain on one bank. On the
    // other, rock can drop directly into the water. Leave headroom for
    // walkers where the shelf runs under the approach to a bridge.
    let ledge = s.level + 0.96 + 0.14 * (p.x * 0.19 + p.y * 0.09).sin();
    let (inner, outer) = shelf_limits(s.shoal);
    let edge = lerp(bed, ledge, mjuk(inner, outer, d));
    let bank = lerp(edge, rim, mjuk(12.1, s.bank.max(16.), d));
    lerp(channel, bank, s.shelf)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::kropp::ground;
    use crate::{
        DT,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::Varld,
    };
    #[test]
    fn current_fades_across_banks_and_beyond_the_spring_and_mouth() {
        for r in all() {
            let at = |i: usize| vec2(r.nodes[i].x, r.nodes[i].z);
            let last = r.nodes.len() - 1;
            for (end, adjacent) in [(0, 1), (last, last - 1)] {
                let p = at(end);
                let out = (p - at(adjacent)).normalize();
                let here = sample(p).unwrap();
                let beyond = |u| sample(p + out * (here.width * u)).unwrap().current.length();
                let mid = beyond(0.5);
                assert!(mid > 0. && mid < here.current.length(), "{} at {end}", r.name);
                assert_eq!(beyond(1.), 0., "{} at {end}", r.name);
            }
            // Cross a straight reach above the bridge. The abandoned
            // floodplain on the left reaches dry ground before the right bank.
            let p = (at(4) + at(5)) * 0.5;
            let info = sample(p).unwrap();
            let left = (at(5) - at(4)).normalize().perp();
            for side in [left, -left] {
                let mut last_speed = info.current.length();
                for i in 1..=16 {
                    let along = p + side * ((info.bank + 1.) * i as f32 / 16.);
                    let speed = sample(along).unwrap().current.length();
                    assert!(speed <= last_speed + 0.0001, "{} {i}", r.name);
                    last_speed = speed;
                }
                assert_eq!(last_speed, 0., "{}", r.name);
            }
        }
    }

    #[test]
    fn halfway_to_the_sea_both_swimmers_and_waders_get_a_downstream_current() {
        let world = Varld::ny();
        for r in all() {
            let xz = |p: Vec3| vec2(p.x, p.z);
            let length = |pair: &[Vec3]| xz(pair[0]).distance(xz(pair[1]));
            let mut left = r.nodes.windows(2).map(length).sum::<f32>() * 0.5;
            let pair = r.nodes.windows(2).find(|pair| {
                let d = length(pair);
                if left <= d { return true; }
                left -= d;
                false
            }).unwrap();
            let direction = xz(pair[1] - pair[0]).normalize();
            let axis = xz(pair[0]) + direction * left;
            let along = |p: Vec2| {
                let s = sample(p)?;
                Some((s.level - world.hojd(p.x, p.y, false), s.current.dot(direction)))
            };
            let (depth, swim) = along(axis).unwrap();
            assert!(depth > 1.1 && swim > 0., "{} depth {depth}, swim {swim}", r.name);
            let wade = (1..=200).find_map(|i| {
                let p = axis + direction.perp() * (i as f32 * 0.05);
                let (depth, speed) = along(p)?;
                (0.25..1.0).contains(&depth).then_some(speed)
            }).expect("a shallow margin on the towpath side");
            assert!(wade > 0. && wade < swim, "{} wade {wade}, swim {swim}", r.name);
            eprintln!("{} midpoint swim {swim:.3} m/s, shallows {wade:.3} m/s", r.name);
        }
    }

    #[test]
    fn drift_follows_the_swimming_current_from_source_to_open_sea() {
        let world = Varld::ny();
        for r in all() {
            let times = r.drift_times();
            assert_eq!(times.len(),1+8*(r.nodes.len()-1));
            for (j,pair) in r.nodes.windows(2).enumerate() {
                let flow = pair[1]-pair[0];
                assert!(flow.y <= 0.);
                for k in 0..8 {
                    let p = pair[0]+flow*((k as f32+0.5)/8.);
                    let dt = times[8*j+k+1]-times[8*j+k];
                    let water=sample(vec2(p.x,p.z)).unwrap();
                    assert!(dt.is_finite() && dt>0.);
                    assert!((water.level-p.y).abs() < 0.02);
                    assert!(world.hojd(p.x,p.z,false) < p.y);
                    assert!((water.current*dt - vec2(flow.x,flow.z)/8.).length() < 0.002);
                }
            }
        }
    }

    #[test]
    fn follow_the_floodplain_on_foot_from_every_spring() {
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for r in all() {
            let at = |j: usize| {
                let p = r.nodes[j];
                vec2(p.x, p.z)
            };
            let axis = |j: usize| (at(j + 1) - at(j)).normalize();
            let start = at(0) + axis(0).perp() * 9.6;
            let mut k = Kropp {
                pos: vec3(start.x, world.hojd(start.x, start.y, false), start.y),
                ork: 100.,
                ..Default::default()
            };
            for j in 1..=19 {
                let a = axis(j - 1).perp();
                let b = axis(j).perp();
                let goal = at(j) + (a + b) * 9.6 / (1. + a.dot(b));
                let gap = goal.distance(vec2(k.pos.x, k.pos.z));
                for _ in 0..((gap + 3.) / (DT * crate::kropp::WALK)) as i32 {
                    let dir = goal - vec2(k.pos.x, k.pos.z);
                    if dir.length() < 0.22 {
                        break;
                    }
                    steg(
                        &mut k,
                        &MANNISKA,
                        &Indata {
                            dir: dir.normalize(),
                            ..Default::default()
                        },
                        &env,
                        false,
                        DT,
                    );
                    assert_eq!(
                        k.lage,
                        Lage::Mark,
                        "{} reach {j} at {:?}, surface {}",
                        r.name,
                        k.pos,
                        env.vatten(k.pos)
                    );
                    assert!(
                        k.pos.y > env.vatten(k.pos),
                        "wet feet on {} reach {j} at {:?}",
                        r.name,
                        k.pos
                    );
                }
                assert!(
                    goal.distance(vec2(k.pos.x, k.pos.z)) < 0.24,
                    "{} reach {j} blocked at {:?} goal {goal:?}",
                    r.name,
                    k.pos
                );
            }
        }
    }

    #[test]
    fn rivers_run_unbroken_from_the_eye_to_the_sea() {
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for r in all() {
            let first = r.nodes[0];
            let last = *r.nodes.last().unwrap();
            assert!(first.y > 0. && last.y == 0. && last.length() > super::super::VARLD_R);
            let mut k = Kropp {
                pos: first - Vec3::Y * 0.9,
                ork: 100.,
                ..Default::default()
            };
            let mut length = 0.;
            for pair in r.nodes.windows(2) {
                let course = pair[1] - pair[0];
                assert!(course.y <= 0.);
                length += course.length();
                for j in 0..=course.length().ceil() as i32 {
                    let p = pair[0] + course * (j as f32 / course.length().ceil());
                    assert!(
                        (env.vatten(p) - ground::lifted(p.y, ground::high_water(p, env.tid))).abs() < 0.03,
                        "{} changed level at {:?}",
                        r.name,
                        p
                    );
                    assert!(env.mark(p) < p.y - 2.0, "{} dry at {:?}", r.name, p);
                }
                let goal = vec2(pair[1].x, pair[1].z);
                for _ in 0..((course.length() + 4.) / (DT * 2.)) as i32 {
                    let dir = goal - vec2(k.pos.x, k.pos.z);
                    if dir.length() < 0.65 {
                        break;
                    }
                    steg(
                        &mut k,
                        &MANNISKA,
                        &Indata {
                            dir: dir.normalize(),
                            ..Default::default()
                        },
                        &env,
                        false,
                        DT,
                    );
                    assert_eq!(
                        k.lage,
                        Lage::Sim,
                        "{} at {:?} water {} bed {}",
                        r.name,
                        k.pos,
                        env.vatten(k.pos),
                        env.mark(k.pos)
                    );
                }
                assert!(
                    goal.distance(vec2(k.pos.x, k.pos.z)) < 0.7,
                    "{} stopped at {:?}",
                    r.name,
                    k.pos
                );
            }
            eprintln!("{} {:.0} m from {:.1} m", r.name, length, first.y);
        }
    }
}
