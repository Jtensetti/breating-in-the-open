//! Inlaid surfaces in the five spaces left open in the town survey.
//! The turning circles stay clear for long cargo and mounted traffic.
use super::*;
use std::f32::consts::TAU;

const SLATE: u32 = 0x575766;
const BONE: u32 = 0xe7d3b0;
const BRASS: u32 = 0xd49b53;
const SEA: u32 = 0x31676a;
const COAL: u32 = 0x433941;

struct Court {
    town: usize,
    centre: Vec2,
    along: Vec2,
}
fn courts() -> [Court; 5] {
    // Measured on the same local axes as the clearings in districts.rs.
    [
        (0, 10., -124.),
        (1, 10., 118.),
        (2, 79., 239.),
        (3, 12., -194.),
        (19, -118., 2.),
    ]
    .map(|(town, x, z)| {
        let at = towns::all()[town].centre;
        let along = if town < 4 {
            at.normalize()
        } else {
            expanse::prospect::bearing(town)
        };
        Court {
            town,
            centre: at + along * x + along.perp() * z,
            along,
        }
    })
}

pub(super) fn laid(q: Vec2) -> bool {
    // The wharf rule at the fourth court reaches furthest from its centre.
    courts().iter().any(|c| c.centre.distance_squared(q) < 11. * 11.)
}

pub(super) fn draw(b: &mut B, world: &Varld, origin: Vec3, x: i32, z: i32) {
    for court in courts() {
        let q = court.centre;
        if owns(x, z, vec3(q.x, 0., q.y)) {
            court.lay(b, world, origin);
        }
    }
}

impl Court {
    fn lay(&self, b: &mut B, world: &Varld, origin: Vec3) {
        let seat = |q: Vec2| {
            let p = self.centre + q.x * self.along + q.y * self.along.perp();
            vec3(p.x, world.hojd(p.x, p.y, false) + 0.056, p.y) - origin
        };
        // Subdivide across steep shoulders. A single flat polygon would
        // float above the bottom of Pelican's sloping market.
        let mut tile = |colour: u32, points: [Vec2; 4]| {
            let [a, c, d, e] = points;
            let n = (a.distance(c).max(d.distance(e)) / 0.59).ceil().max(1.) as usize;
            let m = (a.distance(e).max(c.distance(d)) / 0.59).ceil().max(1.) as usize;
            let point = |i: usize, j: usize| {
                let v = j as f32 / m as f32;
                seat(a.lerp(e, v).lerp(c.lerp(d, v), i as f32 / n as f32))
            };
            b.f(colour);
            for j in 0..m {
                for i in 0..n {
                    let p = point(i, j);
                    let q = point(i + 1, j);
                    let r = point(i + 1, j + 1);
                    let s = point(i, j + 1);
                    // Quantisation at continental coordinates can collapse
                    // a sliver at the tip of a point. Face each half upward.
                    for (a, c) in [(q, r), (r, s)] {
                        let area = (a - p).cross(c - p).y;
                        if area > 0. {
                            b.tri(p, a, c);
                        }
                        if area < 0. {
                            b.tri(p, c, a);
                        }
                    }
                }
            }
        };
        let polar = |i: f32, n: f32, r: f32| Vec2::from_angle(TAU * i / n) * r;
        let bar = |a: Vec2, c: Vec2, w: f32| {
            let v = (c - a).normalize().perp() * w;
            [a + v, c + v, c - v, a - v]
        };
        let band = |i: usize, n: f32, lo: f32, hi: f32| {
            let a = i as f32 + 0.018;
            let c = i as f32 + 0.982;
            [
                polar(a, n, lo),
                polar(c, n, lo),
                polar(c, n, hi),
                polar(a, n, hi),
            ]
        };
        match self.town {
            0 => {
                // A sled turn records the narrow inside runner and the
                // wide sweep of its partner. They open onto the return lane.
                for i in 3..37 {
                    tile(SLATE, band(i, 40., 4.05, 4.35));
                    tile(
                        if i % 5 == 0 { BRASS } else { SLATE },
                        band(i, 40., 5.43, 5.84),
                    );
                }
                for i in 0..3 {
                    let v = Vec2::from_angle(TAU * i as f32 / 6.);
                    tile(BONE, bar(-3.55 * v, 3.55 * v, 0.12));
                    for sign in [-1., 1.] {
                        let p = v * sign * 1.72;
                        for hand in [-1., 1.] {
                            tile(BONE, bar(p, p + v * sign + v.perp() * hand * 0.68, 0.10));
                        }
                    }
                }
            }
            1 => {
                // The long point faces out to sea. Ochre and shell halves
                // are laid separately, with small repairs in the outer ring.
                for i in 0..64 {
                    tile(
                        if [11, 12, 31].contains(&i) {
                            SLATE
                        } else if i % 4 == 0 {
                            BRASS
                        } else {
                            SEA
                        },
                        band(i, 64., 8.12, 8.85),
                    );
                    tile(BONE, band(i, 64., 7.74, 8.03));
                }
                for i in 0..16 {
                    let angle = i as f32;
                    let tip = polar(
                        angle,
                        16.,
                        if i == 0 {
                            7.66
                        } else if i % 2 == 0 {
                            6.85
                        } else {
                            4.65
                        },
                    );
                    let mid = polar(angle, 16., 1.02);
                    let toe = polar(angle, 16., 0.22);
                    for hand in [-1., 1.] {
                        let wing = polar(angle + hand * 0.49, 16., 2.55);
                        tile(
                            if hand < 0. {
                                SEA
                            } else if i % 2 == 0 {
                                BRASS
                            } else {
                                BONE
                            },
                            [toe, mid, tip, wing],
                        );
                    }
                }
            }
            2 => {
                // The radial channels in the old casting floor split in
                // pairs at their cold ends.
                for i in 0..12 {
                    let v = polar(i as f32, 12., 1.);
                    tile(COAL, band(i, 12., 1.25, 2.1));
                    tile(0xa34b2c, bar(v * 2.15, v * 4.55, 0.22));
                    for hand in [-1., 1.] {
                        tile(COAL, bar(v * 4.5, v * 6.4 + v.perp() * hand * 0.86, 0.15));
                    }
                }
            }
            3 => {
                // The wharf measures spars against a twenty-metre rule.
                let axis = vec2(19., -104.).normalize();
                for hand in [-1., 1.] {
                    let side = axis.perp() * hand;
                    let start = side * 2.55 - axis * 10.;
                    tile(COAL, bar(start, start + axis * 20., 0.14));
                    for i in 0..=20 {
                        let a = start + axis * i as f32;
                        let major = i % 5 == 0;
                        tile(
                            if major { BRASS } else { COAL },
                            bar(
                                a + side * 0.16,
                                a + side * if major { 1.28 } else { 0.64 },
                                0.085,
                            ),
                        );
                    }
                }
            }
            _ => {
                // A broken orchard wheel. The missing stones face the old rows.
                for i in 4..32 {
                    tile(
                        if i % 3 == 0 { 0xa47b4b } else { 0x746349 },
                        band(i, 32., 3.45, 3.90),
                    );
                    if i % 4 == 0 {
                        tile(
                            0x736144,
                            bar(polar(i as f32, 32., 0.58), polar(i as f32, 32., 3.36), 0.10),
                        );
                    }
                }
            }
        }
    }
}

#[cfg(test)]
#[test]
fn every_square_has_one_owner_and_follows_the_collision_bed() {
    let v = Varld::ny();
    for court in courts() {
        let q = court.centre;
        let x = (q.x / BIT).floor() as i32;
        let z = (q.y / BIT).floor() as i32;
        let origin = vec3(x as f32 * BIT, 0., z as f32 * BIT);
        assert!(towns::district(Layer::Reach, x, z).is_some());
        let mut b = B::ny();
        draw(&mut b, &v, origin, x, z);
        assert!(b.nat.p.len() > 180);
        for (&p, n) in b.nat.p.iter().zip(&b.nat.n) {
            let h = p + origin;
            assert!(n.y > 0. && (h.y - v.hojd(h.x, h.z, false) - 0.056).abs() < 0.001);
        }
    }
}
