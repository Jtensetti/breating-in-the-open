//! Walk-scale erosion and the named landfalls on the outer chart.
//! Local coordinates follow the direction of travel. Across is positive on
//! the lower side of the pass. One unit is the distance to the first crest.
use super::reach;
mod ways;
use crate::brus::{brus, lerp, mjuk};
use glam::{Vec2, vec2};
use std::sync::OnceLock;
pub use ways::{near_tile, work_path};

#[derive(Clone, Copy)]
enum Rock {
    Horn,
    Bench,
    Vent,
    Spur,
    Salt,
}
use Rock::*;

#[derive(Clone, Copy)]
struct Pass {
    turns: [Vec2; 4],
    ribs: &'static [Rib],
    start: Vec2,
    axis: Vec2,
    side: Vec2,
    run: f32,
    base: f32,
    rock: Rock,
    crown: Vec2,
    rise: f32,
    skew: f32,
    wall: bool,
}

// Branches of each ridge in the same frame as the pass. Each tuple locates
// the centre, two half-widths and the rise, in local units. Leave room for
// the dry saddle and the return spur. On the flats only the salt crust rises.
type Rib = (f32, f32, f32, f32, f32);
const RIDGES: [&[Rib]; 20] = [
    &[
        (1.55, -1.34, 1.3, 0.93, 0.93),
        (2.28, -1.69, 0.82, 0.96, 1.29),
        (3.8, 1.29, 1.26, 1.68, 0.56),
    ],
    &[
        (2.91, 2.1, 1.16, 1.13, 0.7),
        (1.24, -1.51, 0.77, 0.89, 0.33),
        (3.04, -1.35, 0.86, 1.45, 0.53),
    ],
    &[
        (3.6, -0.98, 1.19, 1.24, 0.92),
        (3.69, 1.68, 1.25, 1.71, 0.86),
        (2.21, 2.65, 0.55, 0.86, 1.12),
    ],
    &[
        (2.7, -1.77, 1.7, 1.33, 0.61),
        (2.27, -1.18, 0.58, 0.55, 0.31),
        (3.73, -1.5, 1.74, 2.26, 0.74),
    ],
    &[
        (1.12, -0.84, 0.7, 0.61, 0.43),
        (2.07, -1.64, 1.0, 1.42, 0.6),
        (3.04, 1.18, 1.12, 1.38, 1.21),
    ],
    &[
        (1.68, -1.41, 1.22, 0.81, 1.03),
        (2.36, 1.78, 1.45, 0.62, 0.57),
        (3.74, -1.26, 0.8, 1.54, 0.92),
    ],
    &[
        (2.57, -1.91, 0.8, 1.32, 1.42),
        (3.01, -1.16, 0.91, 1.17, 0.52),
        (3.85, 1.14, 0.85, 1.65, 0.87),
    ],
    &[
        (1.47, -1.09, 0.77, 0.61, 0.49),
        (2.91, -2.36, 1.33, 1.08, 0.45),
        (3.63, 1.4, 1.31, 1.81, 0.39),
    ],
    &[
        (1.04, -1.10, 1.21, 0.76, 0.92),
        (2.45, -1.63, 1.79, 1.67, 1.04),
        (2.44, 1.97, 1.41, 1.02, 0.88),
        (3.48, 1., 1.24, 1.05, 0.68),
    ],
    &[
        (1.10, -1.07, 0.87, 0.87, 0.063),
        (2.78, 1.67, 0.85, 1.17, 0.052),
    ],
    &[
        (1.82, -1.28, 1.23, 0.84, 0.74),
        (3.59, -1.8, 0.88, 1.41, 0.79),
        (3.78, 0.97, 0.78, 1.32, 0.92),
    ],
    &[
        (1.39, -1.57, 1.29, 0.99, 0.32),
        (2.32, 2.31, 1.62, 1.06, 0.72),
        (3.88, -1.39, 1.71, 1.87, 0.96),
    ],
    &[
        (1.78, -1.02, 0.52, 0.65, 0.81),
        (2.46, -1.63, 1.27, 1.16, 0.53),
        (3.77, -0.68, 1.29, 1.28, 0.84),
    ],
    &[
        (1.51, -1.1, 0.91, 0.79, 0.69),
        (2.76, -1.81, 1.76, 1.52, 1.13),
        (3.84, 1.87, 1.36, 1.45, 0.37),
    ],
    &[
        (1.25, -1.47, 1.32, 0.95, 0.57),
        (3.02, 1.42, 1.16, 1.1, 1.32),
        (3.41, -1.92, 0.62, 1.63, 0.47),
    ],
    &[
        (1.85, -1.67, 1.76, 1.45, 0.57),
        (3.76, 0.93, 1.19, 1.64, 0.44),
    ],
    &[
        (2.48, -1.65, 1.32, 1.43, 0.92),
        (2.1, 2.21, 1.4, 0.89, 1.01),
        (3.48, 1.09, 1.43, 1.14, 0.89),
    ],
    &[
        (2.41, 1.98, 1.22, 0.92, 1.28),
        (3.76, -1.19, 1.23, 1.62, 0.83),
        (1.55, -1.76, 0.7, 0.74, 0.39),
    ],
    &[
        (1.04, -0.93, 0.68, 0.57, 0.58),
        (2.71, -1.47, 1.31, 1.25, 1.17),
        (3.36, 1.72, 1.43, 1.19, 0.66),
    ],
    &[
        (1.21, -1.13, 0.89, 0.83, 0.49),
        (2.82, -1.95, 1.4, 1.63, 0.81),
        (3.59, 1.09, 1.11, 1.98, 0.59),
    ],
];

impl Pass {
    fn branches(&self, p: Vec2, q: Vec2) -> f32 {
        let n = brus(p.x / 41., p.y / 41.) - 0.5;
        let grain = brus(p.y / 11., p.x / 11.) - 0.5;
        let mut high = 0_f32;
        for &(x, y, run, width, rise) in self.ribs {
            let across = (q.y - y) / width;
            let along = (q.x - x) / run + across * self.skew;
            let r = vec2(along, across).length();
            if r > 1.3 {
                continue;
            }
            let t = (r + (0.19 * n + 0.07 * grain) * mjuk(0., 0.4, r)).max(0.);
            let profile = match self.rock {
                Horn => (1. - t).max(0.) * (1. + 0.17 * n),
                Vent => 0.6 * mjuk(1., 0.12, t) + 0.4 * mjuk(0.52, 0.24, t),
                Bench | Salt => {
                    0.28 * mjuk(1., 0.62, t)
                        + 0.43 * mjuk(0.71, 0.52, t)
                        + 0.29 * mjuk(0.4, 0.28, t)
                }
                Spur => mjuk(1., -0.06, t),
            };
            high = high.max(profile * rise);
        }
        let toe = mjuk(0.61, 1.05, -q.y)
            .max(mjuk(1.23, 1.67, q.y))
            .max(mjuk(2.31, 2.74, q.x));
        self.run * high * toe
    }
}

fn passes() -> &'static [Pass] {
    static LANDFALLS: OnceLock<Vec<Pass>> = OnceLock::new();
    LANDFALLS.get_or_init(|| {
        // Compass angle from east, signed run, formation, setback, stagger,
        // relief, bend of the screen and exposed climbing face. Keep the four
        // sea approaches open behind the traveller.
        let designs: [(f32, f32, Rock, f32, f32, f32, f32, bool); 20] = [
            (-104., 68., Horn, 3.44, -0.31, 0.94, 0.21, true),
            (17., -53., Bench, 3.10, 0.22, 0.69, -0.14, false),
            (101., -79., Vent, 3.48, -0.18, 1.01, 0.23, true),
            (-156., 61., Spur, 3.17, 0.15, 0.72, -0.16, false),
            (132., -42., Horn, 2.98, 0.12, 0.78, -0.17, false),
            (-43., 49., Bench, 3.31, -0.33, 0.83, 0.18, true),
            (29., 39., Vent, 3.22, 0.32, 0.76, 0.09, true),
            (-13., -55., Spur, 3.66, -0.15, 0.84, -0.24, false),
            (-61., 52., Horn, 3.23, -0.39, 1.00, 0.24, true),
            (38., -43., Salt, 3.23, 0.18, 0.07, -0.16, false),
            (149., -44., Vent, 3.35, 0.35, 0.91, -0.23, true),
            (69., 86., Spur, 3.46, 0.20, 0.77, 0.12, false),
            (-126., -61., Horn, 3.56, 0.25, 0.84, -0.22, true),
            (31., 83., Bench, 3.51, 0.10, 0.80, 0.14, true),
            (-8., 73., Vent, 3.08, -0.24, 0.76, 0.16, false),
            (54., -51., Spur, 3.00, -0.29, 0.63, 0.23, false),
            (92., -48., Horn, 3.02, -0.12, 1.02, 0.10, true),
            (159., 80., Bench, 3.65, -0.25, 0.96, -0.26, false),
            (-52., -64., Vent, 3.52, 0.17, 0.89, -0.09, true),
            (19., 71., Spur, 3.27, -0.34, 0.73, 0.19, false),
        ];
        assert_eq!(designs.len(), reach::SIGHTS.len());
        designs
            .into_iter()
            .zip(reach::SIGHTS)
            .zip(RIDGES)
            .zip(LOW_WAYS)
            .map(
                |((((angle, step, rock, u, v, rise, skew, wall), &(_, start)), ribs), turns)| {
                    let axis = Vec2::from_angle(angle.to_radians());
                    Pass {
                        turns,
                        ribs,
                        start,
                        axis,
                        side: axis.perp() * step.signum(),
                        run: step.abs(),
                        base: reach::bedrock(start),
                        rock,
                        crown: vec2(u, v),
                        rise,
                        skew,
                        wall,
                    }
                },
            )
            .collect()
    })
}

pub fn bearing(index: usize) -> Vec2 {
    passes()[index].axis
}

// The trail rounds the shoulder, climbs the lip and turns into the hollow.
// The direct scramble over the crest stays unmarked.
// From the first bend to the lip. Each line uses the local bearing and
// scale of its pass. The last point also locates the actual rock shoulder.
const fn way(a: (f32, f32), b: (f32, f32), c: (f32, f32), lip: (f32, f32)) -> [Vec2; 4] {
    [
        vec2(a.0, a.1),
        vec2(b.0, b.1),
        vec2(c.0, c.1),
        vec2(lip.0, lip.1),
    ]
}

#[rustfmt::skip]
const LOW_WAYS: [[Vec2; 4]; 20] = [
    // Ports. Anchor sleds need a long level pull, seed carriers cut inside.
    way((0.31, 0.44), (0.25, 1.08), (0.92, 1.22), (1.42, 1.10)), // Candlewick
    way((0.39, 0.25), (0.67, 0.77), (1.05, 0.89), (1.36, 0.81)), // Pelican
    way((0.37, 0.32), (0.10, 0.77), (0.46, 1.23), (1.31, 1.16)), // Ovenbird, around the hot rim
    way((0.38, 0.27), (0.61, 0.74), (1.04, 0.97), (1.48, 0.91)), // Split Quay, wide beam turn
    // Island watches. Lookouts keep close to the ridge in bad weather.
    way((0.33, 0.31), (0.55, 0.66), (0.91, 0.90), (1.32, 0.95)), // Singing Floes
    way((0.27, 0.35), (0.46, 0.91), (1.01, 1.13), (1.37, 1.02)), // Leeward Sail
    way((0.38, 0.33), (0.37, 0.74), (0.88, 1.02), (1.36, 0.89)), // Coal Petrel
    way((0.44, 0.36), (0.71, 0.83), (1.02, 0.89), (1.39, 0.78)), // Lantern Reef
    // A broad stretcher turn, a dry salt rim, a vent bypass, logging bends.
    way((0.33, 0.33), (0.41, 0.88), (0.86, 1.19), (1.44, 1.11)), // Harp Spine
    way((0.47, 0.29), (0.76, 0.57), (0.96, 0.63), (1.25, 0.61)), // Copper Basin
    way((0.29, 0.45), (0.62, 0.93), (1.05, 1.04), (1.29, 0.92)), // Ember Bowl
    way((0.48, 0.37), (0.10, 0.92), (0.73, 1.38), (1.39, 1.24)), // Larkwood
    // Outer shores. Drop into shelter on the stair and above the ash.
    way((0.25, 0.39), (0.44, 0.72), (0.84, 0.87), (1.28, 0.85)), // Winter Stair
    way((0.32, 0.47), (0.20, 0.84), (0.85, 1.32), (1.39, 1.17)), // Salt Ledge, packing turn
    way((0.49, 0.36), (0.76, 0.82), (1.09, 0.88), (1.37, 0.74)), // Sootveil
    way((0.37, 0.39), (0.27, 0.83), (0.81, 1.12), (1.29, 1.13)), // Wispwater, keep to dry ground
    // The four corners. Leave room for the rescue line and the brine carts.
    way((0.29, 0.43), (0.35, 1.05), (0.78, 1.27), (1.30, 1.16)), // Cold Anvil
    way((0.42, 0.27), (0.54, 0.71), (0.94, 1.14), (1.49, 1.00)), // Sunken Crown
    way((0.40, 0.38), (0.34, 0.84), (0.92, 1.00), (1.35, 0.96)), // Cinder Hooks, breach in the rim
    way((0.48, 0.44), (0.78, 0.83), (1.14, 0.99), (1.50, 0.85)), // Last Orchard, hand baskets
];

const HOLLOW: Vec2 = vec2(1.76, 0.12);

impl Pass {
    fn point(&self, local: Vec2) -> Vec2 {
        self.start + (self.axis * local.x + self.side * local.y) * self.run
    }

    fn lip(&self) -> Vec2 {
        self.turns[3]
    }

    fn trail(&self) -> [Vec2; 7] {
        // Walk towards the first fold before turning along its contour.
        // Leave the summit in front of the traveller as the two routes part.
        let bend = vec2(0.20 + 0.08 * self.skew, 0.11 - 0.05 * self.skew);
        let [a, b, c, lip] = self.turns;
        [Vec2::ZERO, bend, a, b, c, lip, HOLLOW].map(|p| self.point(p))
    }
}

/// The crest is visible before the fork. Beyond the spur both shelves,
/// the hollow and the return marker appear from two different approaches.
/// Only crowns that could cross one of those views need a height limit.
pub(in crate::varld) fn crosses_view(p: Vec2, radius: f32) -> bool {
    use crate::varld::segavst;
    let Some(pass) = passes()
        .iter()
        .find(|pass| p.distance_squared(pass.start) < (pass.run * 4. + 12.).powi(2))
    else {
        return false;
    };
    let inset = match pass.rock {
        Salt => 0.,
        Bench => 0.185,
        _ => 0.13,
    };
    let crest = pass.point(pass.crown - Vec2::X * inset);
    if segavst(p, pass.start, crest) < radius + 3.5 {
        return true;
    }
    let [a, b] = pass.shelves();
    let targets = [a, b, HOLLOW, pass.home() + vec2(0.065, 0.)].map(|q| pass.point(q));
    [pass.point(Vec2::X), pass.point(pass.lip())]
        .into_iter()
        .any(|from| {
            targets
                .iter()
                .any(|&to| segavst(p, from, to) < radius + 0.5)
        })
}

/// Packed ground in world metres, indexed like the Reach survey stops.
pub fn trail(index: usize) -> [Vec2; 7] {
    passes()[index].trail()
}

pub(in crate::varld) fn trail_distance(p: Vec2) -> f32 {
    // Both shelves sit within two and a half runs. Keep a margin for verge queries
    // and skip the segment projections on remote terrain tiles.
    for (i, pass) in passes().iter().enumerate() {
        if p.distance_squared(pass.start) <= (2.55 * pass.run + 96.).powi(2) {
            return pass
                .trail()
                .windows(2)
                .chain(work_path(i).windows(2))
                .map(|w| crate::varld::segavst(p, w[0], w[1]))
                .fold(f32::INFINITY, f32::min);
        }
    }
    1e9
}

/// Asymmetric silhouette of an exposed formation. Break the skyline on the
/// far side so the cut, saddle or second horn also reads on the way back.
fn outline(rock: Rock, p: Vec2, skew: f32) -> f32 {
    let q = vec2(p.x + skew * p.y, p.y);
    match rock {
        Horn => {
            let needle = |a: Vec2| (1. - (1.38 * a.x.abs() + 0.91 * a.y.abs())).max(0.);
            needle(q).max(0.69 * needle(q - vec2(0.18, 0.65 + skew)))
        }
        Vent => {
            let r = vec2(1.2 * q.x, q.y).length();
            (1. - 0.68 * r).max(0.)
                * mjuk(1., 0.54, r)
                * (0.76 + 0.24 * mjuk(0.04, 0.26, (q - vec2(0.16, 0.)).length()))
                    .max(0.67 * mjuk(0.4, 0.03, (r - 0.64).abs()) * mjuk(-0.2, 0.37, q.x))
        }
        Bench | Salt => {
            let r = (q.x.abs() * 1.42).max(q.y.abs() * 0.79) + 0.26 * q.length();
            0.34 * mjuk(1.14, 0.42, r) + 0.66 * mjuk(0.55, 0.25, r)
        }
        Spur => {
            let r = vec2(q.x * 1.14, q.y * 0.82).length();
            mjuk(1., -0.22, r).max(0.54 * mjuk(0.71, 0., (q - vec2(-0.02, -0.75)).length()))
        }
    }
}

impl Pass {
    fn shelves(&self) -> [Vec2; 2] {
        [
            vec2(1.91 + self.skew, -0.59 + self.skew * 0.43),
            vec2(2.07 - self.skew * 0.6, 0.57 + self.crown.y * 0.36),
        ]
    }

    fn home(&self) -> Vec2 {
        vec2(-0.31, 0.93 + self.skew * 0.52)
    }

    // The outcrop identifies the landing on the way back. Follow the local
    // bedding and keep the eroded foot clear of the strand and the low road.
    fn remnant(&self, q: Vec2, erosion: f32) -> f32 {
        let d = q - self.home();
        if d.length_squared() >= 0.64 * 0.64 {
            return 0.;
        }
        let edge = mjuk(0.64, 0.38, d.length());
        let wear = erosion * mjuk(0.11, 0.36, d.length());
        let cross = d.x + self.skew * d.y + wear;
        let along = d.y - self.skew * d.x;
        let profile = match self.rock {
            // A glacial blade fractured across the grain.
            Horn => {
                let blade = |x: f32, y: f32| (1. - 4.2 * x.abs() - 1.68 * y.abs()).max(0.);
                blade(cross, along).max(0.73 * blade(cross + 0.08, along - 0.26))
            }
            // Two wind-cut steps above the sand. The upper one retreats
            // towards the pass, leaving a broad shelf on the seaward side.
            Bench => {
                let step = (3.3 * cross.abs()).max(1.95 * along.abs()) + 0.45 * d.length();
                0.47 * mjuk(1.32, 0.71, step) + 0.42 * mjuk(0.76, 0.45, step - 0.94 * cross)
            }
            // A cinder rim breached towards the beach.
            Vent => {
                let rim = vec2(3.1 * (cross + 0.14), 2.45 * along).length();
                mjuk(1.34, 0.60, rim)
                    * (0.32 + 0.68 * mjuk(0.09, 0.52, rim))
                    * mjuk(-0.41, -0.02, cross)
            }
            // The western ridge descends in two overlapping rounded spurs.
            Spur => {
                let knoll = |x: f32, y: f32| mjuk(1., -0.08, vec2(3.2 * x, 1.94 * y).length());
                0.76 * knoll(cross, along).max(0.68 * knoll(cross - 0.16, along + 0.28))
            }
            Salt => return 2.37 * edge * mjuk(0.38, 0.12, cross.abs() + 0.47 * along.abs()),
        };
        // The inland face slopes down towards both return routes. Keep
        // the break visible above the near edge even on a flat ledge.
        let slope = 1. - 0.23 * mjuk(-0.02, 0.21, d.x);
        self.run * 0.46 * edge * profile * slope
    }

    fn sculpt(&self, p: Vec2, q: Vec2, h: f32) -> f32 {
        let u = q.x;
        let v = q.y;
        let weight =
            mjuk(-1.3, -0.41, u) * mjuk(1.87, 1.08, v.abs()) * mjuk(1.82, 0.73, u - self.crown.x);

        let salt = matches!(self.rock, Salt);
        // The narrowest faces need a real climb. The flank fans out into
        // a walkable ramp. The flat basin only has low salt crust and pans.
        let edge = if salt {
            // The leeward arm curls around the far cart pan.
            1. + 0.10 * mjuk(0.08, 0.24, v) - 0.22 * v * v
        } else {
            1. + self.skew * v - 0.22 * v * v
        };
        let toe = if self.wall {
            0.111 + 0.34 * v.abs()
        } else {
            0.69
        };
        let bank =
            mjuk(edge - toe, edge, u) * mjuk(edge + 0.63, edge, u) * mjuk(1.04, 0.33, v.abs());
        let shoulder = mjuk(
            1.,
            0.07,
            vec2((u - 0.94) * 1.21, (v + 0.43) * 0.84).length(),
        );
        let bar = if salt {
            // The eroded centre frames the distant crown even at walking
            // height. The intact flanks screen the two pans from a saddle.
            2.16 + 0.93 * mjuk(0.10, 0.24, v.abs())
        } else {
            self.run * (if self.wall { 0.193 } else { 0.145 } + 0.045 * self.skew)
        };
        // Basalt splits cleanly at the upper break. Keep talus on its
        // outboard shoulder, clear of the vertical line of the climb.
        let talus = if self.wall {
            0.69 * mjuk(0., -0.46, v)
        } else {
            0.69
        };
        let screen = bar * bank.max(talus * shoulder);
        let spur = q - self.crown;
        let erosion =
            0.16 * (brus(p.x / 27., p.y / 27.) - 0.5) + 0.064 * (brus(p.y / 10., p.x / 10.) - 0.5);
        let wear = if salt {
            0.
        } else {
            erosion * mjuk(0.1, 0.4, spur.length())
        };
        let crown =
            self.run * self.rise * outline(self.rock, spur + vec2(wear, wear * 0.68), self.skew);
        let back = self.remnant(q, erosion);
        let [a, b] = self.shelves();
        let crag = |p: Vec2| mjuk(0.34, 0., p.length());
        let twins =
            crag(q - a) * (0.102 + self.skew * 0.14) + crag(q - b) * (0.076 - self.skew * 0.14);
        let hollow = mjuk(0.78, 1.64, u) * mjuk(2.85, 2.24, u);
        let ledges = if salt {
            twins * 3. - 0.65 * hollow
        } else {
            self.run * (twins - 0.019 * hollow)
        };
        let folds = 0.024
            * self.run
            * (mjuk(0.18, 0., (u - 0.23 + v * 0.19).abs())
                + 0.51 * mjuk(0.17, 0., (u - 0.48 - v * 0.09).abs()))
            * mjuk(1.36, 0., v.abs());
        // A remnant of the descending rib looks over the cut on the far
        // side. Its back is shallow enough to walk from the lower path.
        let lip = if salt {
            0.
        } else {
            0.056 * self.run * mjuk(0.55, 0., (q - self.lip()).length())
        };
        let valley = self.base + screen.max(crown).max(back).max(lip) + ledges + folds;
        let ground = lerp(h, valley, weight);
        let rib = self.branches(p, q);
        let edge = mjuk(4.05, 3.54, v.abs()) * mjuk(5.96, 4.87, u) * mjuk(-0.74, 0., u);
        // Fade into the existing wall or beach at the foot of each rib.
        let ridge = (self.base + rib - ground).max(0.) * mjuk(0., 0.045 * self.run, rib);
        ground + edge * ridge
    }
}

/// Keep channels and the sea seam intact. Weathering is weakest on the
/// eastern flats and strongest in high country. Short ridges taper off
/// independently on each side so a walker can skirt their ends.
pub(super) fn shape(p: Vec2, h: f32) -> f32 {
    if p.abs().max_element() < 390_000. && p.length_squared() > 9000. * 9000. {
        for pass in passes() {
            let d = p - pass.start;
            if d.length_squared() < (7.3 * pass.run).powi(2) {
                let q = vec2(d.dot(pass.axis), d.dot(pass.side)) / pass.run;
                if q.x > -1.3 && q.x < 5.96 && q.y.abs() < 4.05 {
                    return pass.sculpt(p, q, weather(p, h)).min(135.);
                }
            }
        }
    }
    weather(p, h)
}

fn weather(p: Vec2, h: f32) -> f32 {
    if h <= 1.5 {
        return h;
    }
    let s = vec2(0.8 * p.x - 0.6 * p.y, 0.6 * p.x + 0.8 * p.y);
    let desert = mjuk(0., 90000., p.x - p.y.abs());
    let relief = lerp(2.9, 0.29, desert) + 4.8 * mjuk(14., 75., h);
    let wind = brus(p.x / 170., p.y / 170.);
    let ridge = (brus(s.x / 88. + wind, s.y / 140.) - 0.52).abs();
    let cut = mjuk(0.22, 0., ridge) * mjuk(0.29, 0.72, wind);
    let rolls = brus(p.y / 12., p.x / 17.) - 0.5;
    (h + mjuk(1.5, 5., h) * relief * (cut + 0.19 * rolls)).min(135.)
}

#[cfg(test)]
mod tests;
