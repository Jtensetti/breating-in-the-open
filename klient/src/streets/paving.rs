//! Stone setts between the gables, polished basalt between the lamp shops.
//! All the joints live in local block coordinates, including the narrow brass
//! strips that would round to zero this far out on the continental shelf.
use super::*;
use towns::Front;

fn frontage(a: Vec3, c: Vec3, w: f32) -> Option<&'static Building> {
    // The short cross strip ends at the original 2.35 m survey station.
    let apron = w == 1.;
    if !apron && !(1.90..=2.75).contains(&w) {
        return None;
    }
    let middle = a.lerp(c, 0.5);
    towns::parcel(middle)?.houses().find(|h| {
        if !matches!(h.front(), Front::Terrace | Front::Neon) {
            return false;
        }
        let p = h.local(middle);
        let direction = (h.local(a) - h.local(c)).abs();
        if apron {
            p.x.abs() < 0.05 && (p.z - h.hz - 1.625).abs() < 0.05 && direction.x < 0.05
        } else {
            p.x.abs() < h.hx + 4. && (p.z - h.hz - w).abs() < 0.66 && direction.z < 0.12
        }
    })
}

pub(super) fn draw(b: &mut B, world: &Varld, origin: Vec3, a: Vec3, c: Vec3, w: f32) -> bool {
    let Some(h) = frontage(a, c, w) else {
        return false;
    };
    let neon = h.front() == Front::Neon;
    let axis = (c - a).with_y(0.).normalize();
    let across = axis.cross(Vec3::Y);
    let at = a - origin;
    if w == 1. {
        // A boot scraper in front of the bottom tread, clear of the opposite
        // door even on the narrow side road. Six bars sit in a dark iron pan.
        let seat = |d: f32, x: f32| {
            let p = at + axis * d + across * x;
            p.with_y(world.hojd(p.x + origin.x, p.z + origin.z, false) + 0.081)
        };
        let mut bar = |x: f32, r: f32, y: f32, colour: u32| {
            let lift = Vec3::Y * y;
            b.f(colour).fyr(
                seat(0.35, x - r) + lift,
                seat(0.35, x + r) + lift,
                seat(0.63, x + r) + lift,
                seat(0.63, x - r) + lift,
            );
        };
        bar(0., 0.48, 0., 0x342f34);
        for n in 0..6 {
            bar(
                (n as f32 - 2.5) * 0.154,
                0.052,
                0.009,
                if neon { 0x80939e } else { 0x92745c },
            );
        }
        return true;
    }

    // Sample a fine bed only once per segment. Bilinear interpolation keeps a
    // brick course on grade without a world lookup at every mortar joint.
    let delta = (c - a).with_y(0.);
    let slab = |t: f32, x: f32| at + delta * t + across * x;
    let mut bed = [[0.; 7]; 5];
    for (i, row) in bed.iter_mut().enumerate() {
        for (j, y) in row.iter_mut().enumerate() {
            let q = origin + slab(i as f32 / 4., (j as f32 / 3. - 1.) * w);
            *y = world.hojd(q.x, q.z, false);
        }
    }
    let seat = |t: f32, x: f32, height: f32| {
        let u = t * 4.;
        let v = 3. + 3. * x / w;
        let i = (u as usize).min(3);
        let j = (v as usize).min(5);
        let sample = |row: &[f32; 7]| row[j] + (row[j + 1] - row[j]) * (v - j as f32);
        let y = sample(&bed[i]);
        let grade = y + (sample(&bed[i + 1]) - y) * (u - i as f32);
        // Shallow crown draining into both side channels.
        slab(t, x).with_y(grade + height + 0.013 * (1. - x.abs() / w))
    };
    let mut tile = |a: f32, c: f32, x: f32, z: f32, y: f32, colour: u32| {
        b.f(colour)
            .fyr(seat(a, x, y), seat(a, z, y), seat(c, z, y), seat(c, x, y));
    };
    for i in 0..4 {
        for j in -3..3 {
            let x = j as f32 * w / 3.;
            tile(
                i as f32 * 0.25,
                (i + 1) as f32 * 0.25,
                x,
                x + w / 3.,
                0.026,
                if neon { 0x292a37 } else { 0x655449 },
            );
        }
    }

    let salt = (a.x * 7.).round() as i32;
    let key = (a.z * 11.).round() as i32;
    let roll = |i: i32, j: i32| hash(salt + i * 121, key + j * 733);
    let edge = w - 0.42;
    let courses = if neon { 6 } else { 8 };
    let span = 2. * edge / (2. * edge / if neon { 0.55 } else { 0.42 }).round();
    for i in 0..courses {
        let t = (i as f32 + 0.027) / courses as f32;
        let end = (i as f32 + 0.973) / courses as f32;
        let mut x = -edge;
        let mut j = 0;
        while x < edge - 0.04 {
            let z = (x + if !neon && i % 2 == 1 && j == 0 {
                span * 0.5
            } else {
                span
            })
            .min(edge);
            let colour = if neon {
                // Cool central waystones, plum and bottle-green inlays below
                // the projecting signs. The two sides carry different colours.
                let band = if j == 0 {
                    0x63445f
                } else if z > edge - 0.05 {
                    0x376168
                } else {
                    0x50516a
                };
                [0x444653, 0x535363, 0x424757, band, band]
            } else if (h.seed / 10_000) % 3 == 1 {
                [0xb98d72, 0xbf9779, 0xa9816c, 0xa77b67, 0xd1a686]
            } else {
                [0xa99683, 0x9f907c, 0x9a8b81, 0xae9e91, 0x92857f]
            };
            let index = ((roll(i, j) * 5.) as usize).min(4);
            tile(t, end, x + 0.009, z - 0.009, 0.049, colour[index]);
            x = z;
            j += 1;
        }
    }
    for sign in [-1., 1.] {
        let (lo, hi) = if sign < 0. { (-w, -edge) } else { (edge, w) };
        for j in 0..4 {
            let t = j as f32 / 4.;
            tile(
                t + 0.004,
                t + 0.246,
                lo + 0.009,
                hi - 0.009,
                0.052,
                if neon { 0x626678 } else { 0xc5b29a },
            );
        }
        let line = sign * (edge + 0.10);
        let colour = if neon {
            if sign < 0. { 0xeb9571 } else { 0x70b5b4 }
        } else {
            0x64544b
        };
        tile(0., 0.5, line - 0.037, line + 0.037, 0.064, colour);
        tile(0.5, 1., line - 0.037, line + 0.037, 0.064, colour);
    }
    true
}

#[cfg(test)]
#[test]
fn the_two_paving_bonds_follow_grade_and_have_one_scraper_per_door() {
    let world = Varld::ny();
    let mut runs = [0.; 2];
    let mut grates = 0;
    let mut doors = 0;
    for t in towns::all()
        .iter()
        .filter(|t| t.layer == towns::Layer::Reach)
    {
        doors += t
            .buildings
            .iter()
            .filter(|h| matches!(h.front(), Front::Terrace | Front::Neon))
            .count();
        for &(a, c, w) in &t.lanes {
            let origin = (a / BIT).floor().with_y(0.) * BIT;
            let mut b = B::ny();
            if !draw(&mut b, &world, origin, a, c, w) {
                assert!(b.nat.tom());
                continue;
            }
            if w == 1. {
                grates += 1;
            } else {
                let neon = frontage(a, c, w).unwrap().front() == Front::Neon;
                runs[neon as usize] += a.distance(c);
            }
            assert!(!b.nat.tom());
            for (&p, n) in b.nat.p.iter().zip(&b.nat.n) {
                let q = p + origin;
                let lift = q.y - world.hojd(q.x, q.z, false);
                assert!(n.y > 0.92 && (0.001..0.10).contains(&lift), "{q:?} {lift}");
            }
        }
    }
    assert_eq!(grates, doors);
    assert!(runs.iter().all(|length| *length > 600.));
}
