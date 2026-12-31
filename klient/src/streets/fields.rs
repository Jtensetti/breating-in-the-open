//! Draw in the barn's batch. Crops follow the actual soil, including
//! the shoulders of the lower nursery, instead of inheriting the barn floor.
use super::*;
use towns::fields::{Crop::*, Plot, plots};
const Y: Vec3 = Vec3::Y;

pub(super) fn draw(b: &mut B, world: &Varld, origin: Vec3, house: &Building, lod: u8) {
    let garden = towns::fields::garden(house);
    if (house.kind != Use::Barn && garden.is_none()) || lod > 2 {
        return;
    }
    for plot in plots()
        .iter()
        .filter(|p| p.barn == house.seed)
        .copied()
        .chain(garden)
    {
        let middle = vec3(plot.centre.x, 0., plot.centre.y) - origin;
        let frame = M4::flytt(middle).mul(&M4::ry(house.yaw));
        let at = |x, z| {
            let p = plot.at(x, z);
            vec3(x, world.hojd(p.x, p.y, false), z)
        };
        b.med(frame, |b| {
            if lod == 0 {
                edging(b, plot, &at);
            }
            if lod < 2 {
                beds(b, plot, lod, &at);
            }
            plot.supports(|q, r, height| {
                let p = at(q.x, q.y);
                let roll = hash((q.x * 97.) as i32, (q.y * 151.) as i32);
                if plot.crop == Grafts {
                    graft(b, p, r, height, roll, lod);
                } else if lod < 2 {
                    b.f(if plot.crop == Stubs {
                        0x674932
                    } else {
                        0x99704d
                    })
                    .kon(
                        p - Y * 0.12,
                        r,
                        r * 0.85,
                        height + 0.12,
                        if lod == 0 { 6 } else { 4 },
                    );
                    if lod == 0 && plot.crop == Stubs {
                        b.f(0xc09061)
                            .kon(p + Y * height, r * 0.77, r * 0.76, 0.03, 6);
                        if roll > 0.38 {
                            rosette(b, p + vec3(r, 0.08, -r), 0.36, 0x809844, roll);
                        }
                    }
                    if plot.crop == Beans && q.y < 0.7 * plot.half.y {
                        let end = at(q.x, q.y + plot.half.y * 0.5);
                        b.f(0x604935)
                            .ror(p + Y * 1.52, end + Y * 1.52, 0.045, 0.045, 4);
                        if lod == 0 {
                            for i in 0..7 {
                                let high = p.lerp(end, (0.5 + i as f32) / 7.) + Y * 1.49;
                                let base = at(q.x, q.y + plot.half.y * 0.5 * (0.5 + i as f32) / 7.);
                                let bend = base.lerp(high, 0.6) + vec3(0.13, 0., 0.07);
                                b.f(0x5c6e2e)
                                    .ror(base, bend, 0.033, 0.029, 3)
                                    .ror(bend, high, 0.029, 0.02, 3);
                                rosette(b, bend, 0.37, 0x78932e, roll + i as f32);
                                rosette(b, high - Y * 0.13, 0.31, 0x94ac45, roll + i as f32 + 0.6);
                                if (i % 2) == 1 {
                                    b.f(0xe4b163).ror(
                                        bend,
                                        bend - vec3(0.13, 0.29, 0.),
                                        0.07,
                                        0.014,
                                        4,
                                    );
                                }
                            }
                        }
                    }
                }
            });
        });
    }
}

// Field stones left at ankle height. Leave the barn-facing gap and
// let the broken edge above the old stumps trail off into loose soil.
fn edging(b: &mut B, plot: Plot, at: &impl Fn(f32, f32) -> Vec3) {
    let h = plot.half;
    for side in [-1., 1.] {
        let n = (h.y * 2. / 0.67).ceil() as i32;
        for i in 0..n {
            let shade = hash(i + plot.rows, plot.barn as i32 * side as i32);
            if shade < 0.07 || plot.crop == Stubs && shade < 0.73 || plot.crop == Rye && side > 0. {
                continue;
            }
            let p = at(
                side * (h.x + 0.035 * shade),
                h.y * ((2 * i + 1) as f32 / n as f32 - 1.),
            );
            b.f(if shade < 0.38 {
                0x867869
            } else if shade < 0.68 {
                0xb49874
            } else {
                0x9b8669
            })
            .tapp(
                p - Y * 0.12,
                (0.14, 0.32),
                (0.10, 0.27),
                0.21 + 0.09 * shade,
            );
        }
    }
}

fn beds(b: &mut B, plot: Plot, lod: u8, at: &impl Fn(f32, f32) -> Vec3) {
    if plot.crop == Stubs {
        return;
    }
    let h = plot.half;
    let n = (h.y * if lod == 0 { 1.7 } else { 0.6 }).ceil() as i32;
    let width = match plot.crop {
        Rye => 0.76,
        Grafts => 0.77,
        Beans => 0.62,
        Herbs => 0.68,
        _ => 0.48,
    };
    for i in 0..plot.rows {
        let x = plot.row(i);
        for j in 0..n {
            let z = h.y * (j as f32 * 2. / n as f32 - 1.);
            let end = z + 2. * h.y / n as f32;
            let seed = hash(i * 79 + j, plot.barn as i32);
            let d = width * (0.94 + 0.08 * seed);
            let ridge = if plot.crop == Rye { 0.49 } else { 0.095 };
            let colour = match plot.crop {
                Rye if seed > 0.38 => 0xad8a42,
                Rye => 0xb89c46,
                Grafts => 0x74803f,
                _ if seed < 0.4 => 0x744e35,
                _ => 0x866044,
            };
            let edge = |x, z| at(x, z) + Y * 0.055;
            let top = |z| at(x, z) + Y * ridge;
            b.f(colour);
            b.fyr(edge(x - d, z), edge(x - d, end), top(end), top(z));
            b.fyr(top(z), top(end), edge(x + d, end), edge(x + d, z));
            if lod != 0 {
                continue;
            }
            match plot.crop {
                Herbs | Roots => {
                    for k in 0..2 {
                        let q = at(
                            x + (seed - 0.5) * 0.23,
                            z + (0.26 + 0.43 * k as f32) * (end - z),
                        ) + Y * 0.08;
                        let pick = hash(i * 371 + j, k);
                        if pick < 0.12 {
                            continue;
                        }
                        if plot.crop == Roots {
                            b.f(0xbb6840).kon(q, 0.11, 0.15, 0.12, 5);
                            rosette(b, q + Y * 0.08, 0.28 + 0.11 * seed, 0x64803a, pick * 6.);
                        } else {
                            rosette(b, q, 0.26 + 0.15 * pick, 0x718859, seed * 6.);
                            if pick > 0.75 {
                                b.f(0x647634).ror(q, q + Y * 0.51, 0.018, 0.012, 3);
                                b.f(0xb78ac9).kon(q + Y * 0.44, 0.062, 0.022, 0.17, 4);
                            }
                        }
                    }
                }
                Rye => {
                    for k in -2..=2 {
                        let roll = hash(j * 37 + i, k);
                        let q = at(x + 0.29 * k as f32, z + (end - z) * roll);
                        let head = q + vec3(0.22 * roll, 0.65 + 0.31 * seed, 0.08);
                        let a = vec3(0.052, 0., 0.028);
                        b.f(if roll > 0.5 { 0xe0bb61 } else { 0xcda048 });
                        b.tri(q - a, q + a, head);
                        b.tri(q + a, q - a, head);
                        let u = vec3(0.03, 0.19, 0.);
                        b.f(0xefd081);
                        b.tri(head - a, head + a, head + u);
                        b.tri(head + a, head - a, head + u);
                    }
                }
                _ => (),
            }
        }
    }
}

fn rosette(b: &mut B, p: Vec3, height: f32, colour: u32, phase: f32) {
    b.f(colour);
    for i in 0..4 {
        let (s, c) = (phase + i as f32 * 1.62).sin_cos();
        let mid = p + vec3(s, 0.75, c) * height * 0.57;
        let tip = p + vec3(s, 0.65 + 0.17 * c, c) * height;
        let edge = vec3(-c, 0., s) * 0.30 * height;
        b.fyr(p, mid - edge, tip, mid + edge);
        b.fyr(p, mid + edge, tip, mid - edge);
    }
}

fn graft(b: &mut B, p: Vec3, r: f32, h: f32, roll: f32, lod: u8) {
    let crown = p + Y * (h + 0.49 + roll * 0.4);
    b.f(0x604227).kon(
        p - Y * 0.1,
        r,
        r * 0.62,
        h + 0.1,
        if lod == 0 { 6 } else { 4 },
    );
    b.f(if roll > 0.54 { 0x758636 } else { 0x617c35 })
        .klot(crown, vec3(1.48, 1.04, 1.52), 0, 0.16);
    if lod != 0 {
        return;
    }
    for i in 0..3 {
        let (s, c) = (i as f32 * 2.09 + roll * 4.).sin_cos();
        let limb = p + vec3(s * 1.02, 2.1, c * 1.02);
        b.f(0x614426).ror(p + Y * 1.34, limb, 0.09, 0.055, 4);
        b.f(if c > 0. { 0x829c3c } else { 0x769034 }).klot(
            limb + Y * 0.35,
            vec3(0.88, 0.75, 0.82),
            0,
            0.16,
        );
        for j in 0..3 {
            let fruit = limb
                + vec3(
                    0.46 * s + 0.32 * c * (j as f32 - 1.),
                    -0.15 + 0.1 * j as f32,
                    0.52 * c,
                );
            b.f(if j == 1 { 0xeeb641 } else { 0xc94f29 })
                .klot(fruit, Vec3::splat(0.117), 0, 0.04);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn planted_beds_stream_with_their_own_barn() {
        let world = Varld::ny();
        let mut owners = 0;
        for barn in towns::all()
            .iter()
            .flat_map(|t| &t.buildings)
            .filter(|b| b.kind == Use::Barn)
        {
            let origin = barn.pos.with_y(0.);
            let mut counts = [0usize; 3];
            for lod in 0..3 {
                let mut b = B::ny();
                draw(&mut b, &world, origin, barn, lod);
                counts[lod as usize] = b.nat.p.len() / 3;
                for &v in &b.nat.p {
                    assert!(v.is_finite() && v.with_y(0.).length() < 45.);
                    let p = v + origin;
                    let h = p.y - world.hojd(p.x, p.z, false);
                    assert!(
                        (-0.57..4.5).contains(&h),
                        "{} {p:?} above grade by {h}",
                        barn.seed
                    );
                }
            }
            if counts[0] > 0 {
                owners += 1;
                println!("{} field triangles {counts:?}", barn.seed);
                assert!(counts[0] > counts[1] && counts[1] >= counts[2]);
            } else {
                assert!(counts[1] + counts[2] == 0);
            }
        }
        assert_eq!(owners, 5);
    }
}
