//! Project a reported attack onto the surfaces a traveller can stand on.
//! No timers, hits or changes to the simulation are decided here.
use crate::warning_shape;
use karna::data::{Form, Sort};
use karna::instans::{Instans, Rum, T};
use karna::kemi::RUTA;
use karna::kropp::Omgivning;
use karna::strid::i_form;
use karna::{Vec2, Vec3, vec2, vec3};
use std::f32::consts::PI;

pub(crate) type Strike = (Form, Vec3, f32, f32);

pub(crate) fn project(hit: Strike, floor: &mut Vec<Strike>) {
    let (form, origin, yaw, progress) = hit;
    if matches!(form, Form::Skott { .. }) {
        return;
    }
    floor.push(hit);
    if let Form::Kon { .. } = form {
        // At contact a cleave can also strike behind the attacker.
        floor.push((Form::Kon { r: 0.3, halv: PI }, origin, yaw, progress));
    }
}

// Use the same height as the feet in the simulation. The overlay itself
// sits on the water even when the swimmer's centre of buoyancy is lower.
fn surface(room: &Instans, o: &Omgivning, hit: Strike, q: Vec2) -> Option<f32> {
    let (form, p, yaw, _) = hit;
    let (x, z) = room.vid(q.x, q.y);
    let at = vec3(q.x, p.y, q.y);
    let mark = o.mark(at) + room.vagg(x, z, o.tid);
    let water = o.vatten(at);
    let feet = if water > mark + 1.1 {
        water - 0.9
    } else {
        mark
    };
    // Only test vertical reach here. The planar polygon handles the other axes.
    let target = vec3(p.x, feet, p.z);
    i_form(form, p, yaw, target, Sort::Spelare.def().r).then_some(mark.max(water))
}

// Keep the bottom on the actual floor and the crest at the attack height.
// Omit the free-standing ornament when a wall would hide its base. The
// painted area still reaches the wall top if the attack does.
pub(crate) fn anchor(o: &Omgivning, hit: Strike, at: Vec3, scale: f32) -> Option<(Vec3, f32)> {
    let Rum::Instans(room) = o.rum else {
        return Some((at, scale));
    };
    let y = surface(room, o, hit, vec2(at.x, at.z))?;
    let height = match hit.0 {
        Form::Ring { .. } => 0.7,
        Form::Kon { .. } => 3.5,
        Form::Cirkel { .. } => 4.,
        _ => return None,
    };
    let offset = at.y - y;
    if offset.abs() > 0.45 {
        return None;
    }
    Some((at.with_y(y), scale * (height + offset) / height))
}

// Sutherland-Hodgman clipping against a single axis-aligned half plane.
// Reuse the same buffers as we move between room tiles.
fn clip(poly: &[Vec2], out: &mut Vec<Vec2>, axis: usize, limit: f32, sign: f32) {
    out.clear();
    let Some(&last) = poly.last() else {
        return;
    };
    let mut a = last;
    let mut da = sign * (a[axis] - limit);
    for &b in poly {
        let db = sign * (b[axis] - limit);
        if (da < 0.) != (db < 0.) {
            let mut cross = a.lerp(b, da / (da - db));
            cross[axis] = limit;
            out.push(cross);
        }
        if db >= 0. {
            out.push(b);
        }
        a = b;
        da = db;
    }
}

fn section(poly: &[Vec2], tmp: &mut Vec<Vec2>, out: &mut Vec<Vec2>, axis: usize, lo: f32, hi: f32) {
    clip(poly, tmp, axis, lo, 1.);
    clip(tmp, out, axis, hi, -1.);
}

fn draw(poly: &[Vec2], y: f32, hit: Strike, points: &mut Vec<Vec3>, colours: &mut Vec<[f32; 4]>) {
    if poly.len() < 3 {
        return;
    }
    let (form, p, yaw, progress) = hit;
    let (radius, half) = warning_shape(form);
    let centre = poly.iter().copied().sum::<Vec2>() / poly.len() as f32;
    let origin = vec2(p.x, p.z);
    let forward = vec2(yaw.sin(), yaw.cos());
    let vertex = |q: Vec2| {
        let d = q - origin;
        let edge = if half >= PI || d.length_squared() < 1e-8 {
            0.
        } else {
            d.perp_dot(forward).abs().atan2(d.dot(forward)) / half
        };
        (
            vec3(q.x, y + 0.12, q.y),
            [(d.length() / radius).min(1.), edge.min(1.), 0., progress],
        )
    };
    let middle = vertex(centre);
    let mut prev = vertex(*poly.last().unwrap());
    for &q in poly {
        let current = vertex(q);
        if (prev.0 - middle.0)
            .cross(current.0 - middle.0)
            .length_squared()
            > 1e-12
        {
            for (p, c) in [middle, prev, current] {
                points.push(p);
                colours.push(c);
            }
        }
        prev = current;
    }
}

pub(crate) fn floor(
    room: &Instans,
    o: &Omgivning,
    hit: Strike,
    points: &mut Vec<Vec3>,
    colours: &mut Vec<[f32; 4]>,
) -> bool {
    let (form, p, yaw, _) = hit;
    if matches!(form, Form::Skott { .. } | Form::Strale { .. }) {
        return false;
    }
    let (reach, half) = warning_shape(form);
    if half > PI / 2. && half < PI {
        return false;
    }
    // Chord error below 1 cm even for the 20.4 m shock.
    let sides = (half / (1. - 0.009 / reach).acos()).ceil().max(12.) as usize;
    let centre = vec2(p.x, p.z);
    let mut boundary = Vec::with_capacity(sides + 2);
    if half < PI {
        boundary.push(centre);
    }
    for i in 0..sides + usize::from(half < PI) {
        let a = yaw - half + i as f32 * (half * 2. / sides as f32);
        boundary.push(centre + vec2(a.sin(), a.cos()) * reach);
    }
    let (x0, z0) = room.vid(p.x - reach, p.z - reach);
    let (x1, z1) = room.vid(p.x + reach, p.z + reach);
    let [mut tmp, mut strip, mut tile, mut part, mut patch] =
        std::array::from_fn(|_| Vec::with_capacity(sides + 6));
    for j in z0.max(0)..=z1.min(room.h - 1) {
        let z = j as f32 * T;
        section(&boundary, &mut tmp, &mut strip, 1, z, z + T);
        if strip.len() < 3 {
            continue;
        }
        for i in x0.max(0)..=x1.min(room.w - 1) {
            let x = i as f32 * T;
            section(&strip, &mut tmp, &mut tile, 0, x, x + T);
            if tile.len() < 3 {
                continue;
            }
            if room.ruta(i, j) != b'~' {
                if let Some(y) = surface(room, o, hit, vec2(x + T * 0.5, z + T * 0.5)) {
                    draw(&tile, y, hit, points, colours);
                }
                continue;
            }
            // Native pools use 3 m tiles, while an ice patch uses 2 m cells.
            let cuts = |x: f32| [x, ((x / RUTA).floor() + 1.) * RUTA, x + T];
            for xpair in cuts(x).windows(2) {
                section(&tile, &mut tmp, &mut part, 0, xpair[0], xpair[1]);
                if part.len() < 3 {
                    continue;
                }
                for zpair in cuts(z).windows(2) {
                    let mid = vec2(xpair[0] + xpair[1], zpair[0] + zpair[1]) * 0.5;
                    if let Some(y) = surface(room, o, hit, mid) {
                        section(&part, &mut tmp, &mut patch, 1, zpair[0], zpair[1]);
                        draw(&patch, y, hit, points, colours);
                    }
                }
            }
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::kemi::Falt;
    use karna::varld::Varld;

    // Check triangles in their final buffer, including the actual support
    // height. An outline on the bottom of a wall must fail a test on top.
    fn covered(mesh: &[Vec3], q: Vec3) -> bool {
        mesh.chunks_exact(3).any(|t| {
            if (t[0].y - q.y - 0.12).abs() > 0.001 {
                return false;
            }
            let edge = |a: Vec3, b: Vec3| (a - q).cross(b - q).y;
            let e = [edge(t[0], t[1]), edge(t[1], t[2]), edge(t[2], t[0])];
            e.iter().all(|&d| d >= -1e-6) || e.iter().all(|&d| d <= 1e-6)
        })
    }

    fn render(room: &Instans, o: &Omgivning, hit: Strike) -> Vec<Vec3> {
        let mut marks = vec![];
        project(hit, &mut marks);
        let (mut points, mut colours) = (vec![], vec![]);
        for mark in marks {
            assert!(floor(room, o, mark, &mut points, &mut colours));
        }
        assert_eq!(points.len(), colours.len());
        assert!(
            colours.iter().all(|c| c[3] == hit.3
                && (0.0..=1.0).contains(&c[0])
                && (0.0..=1.0).contains(&c[1]))
        );
        assert!(
            points
                .chunks_exact(3)
                .all(|t| t[0].y == t[1].y && t[1].y == t[2].y)
        );
        points
    }

    #[test]
    fn actual_raid_triangles_match_standing_hits_in_all_five_arenas() {
        let world = Varld::ny();
        let mut checked = 0;
        for id in 4..=8 {
            let rum = Rum::Instans(Box::new(Instans::ny(id)));
            let Rum::Instans(room) = &rum else {
                unreachable!()
            };
            let o = Omgivning {
                varld: &world,
                rum: &rum,
                tid: 17.,
                extra: &[],
                falt: &|_, _| None,
                borta: &|_| false,
            };
            let boss = room.fynd().into_iter().find(|f| f.sort.boss()).unwrap();
            let p = boss.pos;
            for attack in boss.sort.def().attacker {
                let (radius, _) = warning_shape(attack.form);
                for yaw in [-1.4, 0., 2.1] {
                    let points = render(room, &o, (attack.form, p, yaw, 0.43));
                    if matches!(attack.form, Form::Skott { .. }) {
                        assert!(points.is_empty());
                        continue;
                    }
                    assert!(!points.is_empty() && points.len() <= 3600);
                    for i in 0..53 {
                        let a = 2. * PI * (i as f32 + 0.07) / 53.;
                        for d in [
                            0.15,
                            0.68,
                            0.72,
                            1.5,
                            radius * 0.7,
                            radius - 0.012,
                            radius + 0.012,
                        ] {
                            let mut q = p + vec3(a.sin(), 0., a.cos()) * d;
                            let (x, z) = room.vid(q.x, q.z);
                            q.y = o.mark(q) + room.vagg(x, z, o.tid);
                            let water = o.vatten(q);
                            let display = q.with_y(q.y.max(water));
                            if water > q.y + 1.1 {
                                q.y = water - 0.9;
                            }
                            let expected = i_form(attack.form, p, yaw, q, Sort::Spelare.def().r);
                            assert_eq!(
                                covered(&points, display),
                                expected,
                                "arena {id} {:?} at {q:?} yaw {yaw}",
                                attack.form
                            );
                            checked += 1;
                        }
                    }
                }
            }
        }
        println!("{checked} projected positions compared to server hit geometry");
        assert_eq!(checked, 8 * 3 * 53 * 7);
    }

    #[test]
    fn ice_restores_only_the_frozen_part_of_a_pools_shock_warning() {
        let world = Varld::ny();
        let rum = Rum::Instans(Box::new(Instans::ny(8)));
        let Rum::Instans(room) = &rum else {
            unreachable!()
        };
        let pool = room.narmaste(room.start, |t| t == b'~').unwrap();
        let x = pool.x - 1.25;
        let z = pool.z - 1.25;
        let cell = ((x / RUTA).floor() as i32, (z / RUTA).floor() as i32);
        let hit = (
            Form::Ring { r: 20. },
            pool.with_y(0.5) + Vec3::X * 4.,
            1.1,
            0.4,
        );
        for frozen in [false, true] {
            let ice = |i, j| (frozen && (i, j) == cell).then_some(Falt::Is);
            let o = Omgivning {
                varld: &world,
                rum: &rum,
                tid: 9.,
                extra: &[],
                falt: &ice,
                borta: &|_| false,
            };
            let points = render(room, &o, hit);
            let water = room.vatten(x, z);
            assert!(!covered(&points, vec3(x, water, z)));
            assert_eq!(covered(&points, vec3(x, water + 0.12, z)), frozen);
            for h in [water, water + 0.12] {
                assert!(!covered(&points, vec3(x + 2.5, h, z + 2.5)));
            }
        }
    }

    #[test]
    fn shock_spares_the_wall_but_tall_strikes_hit_its_top() {
        let world = Varld::ny();
        let rum = Rum::Instans(Box::new(Instans::ny(5)));
        let Rum::Instans(room) = &rum else {
            unreachable!()
        };
        let o = Omgivning {
            varld: &world,
            rum: &rum,
            tid: 19.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let wall = room.narmaste(room.start, |t| t == b'X').unwrap();
        let p = wall - Vec3::Z * 5.;
        for (form, visible) in [
            (Form::Ring { r: 14. }, false),
            (Form::Cirkel { r: 8. }, true),
            (Form::Kon { r: 8., halv: 0.8 }, true),
        ] {
            let points = render(room, &o, (form, p, 0., 0.81));
            assert_eq!(covered(&points, wall + Vec3::Y * 2.8), visible);
            assert!(!covered(&points, wall));
            assert!(anchor(&o, (form, p, 0., 0.81), wall, 0.93).is_none());
        }
    }
}
