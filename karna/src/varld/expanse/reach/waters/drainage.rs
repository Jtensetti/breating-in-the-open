//! Runoff divides are sampled from bedrock before carving. A drop in
//! elevation is required at every edge. Closed hollows retain the runoff.
use super::*;

const N: usize = 401;
const U: usize = usize::MAX;
const STEP: f32 = 2000.;
#[derive(Clone, Copy)]
struct Node {
    p: Vec2,
    z: f32,
    to: usize,
    water: f32,
    index: usize,
    feeds: u16,
    peat: bool,
    frost: bool,
    coast: bool,
}

fn neighbours(i: usize) -> [usize; 6] {
    let slant = if i / N % 2 == 0 { i - 1 } else { i + 1 };
    [i - 1, i + 1, i - N, i + N, slant - N, slant + N]
}
fn inside(i: usize) -> bool {
    i > N && i < N * (N - 1) && i % N > 0 && i % N < N - 1
}

pub(super) fn network() -> Vec<Run> {
    let mut runs = landfalls();
    let mut nodes = Vec::with_capacity(N * N);
    let mut order = Vec::new();
    let mut sea = Vec::new();
    for i in 0..N * N {
        let q =
            vec2((i % N) as f32 + 0.5 * ((i / N) % 2) as f32, (i / N) as f32) - Vec2::splat(200.);
        // Follow the folded shoulders instead of placing junctions on
        // regular rows. Keep displacement below a sixth of cell spacing.
        let base = q * STEP;
        let p = base
            + vec2(
                super::super::wave(base, 740.),
                super::super::wave(super::super::turn(base), 910.),
            ) * 265.;
        let h = bedrock(p);
        let free = p.length_squared() > 8000. * 8000.
            && p.abs().max_element() < 396_000.
            && SIGHTS
                .iter()
                .all(|&(_, at)| p.distance_squared(at) > 4000. * 4000.);
        let z = if free { h } else { f32::INFINITY };
        let mut water = 0.;
        let mut peat = false;
        let mut frost = false;
        if z > 0. && free {
            order.push(i);
            let w = climate(p);
            // The western folds catch rain. Snow stores winter runoff.
            // Most east-facing hollows never overtop their salt rims.
            water = w.dot(glam::vec4(0.86, 0.12, 0.34, 1.35)) * (0.78 + z * 0.006);
            peat = w.w > 0.46;
            frost = w.x > 0.56 && z > 24.;
        }
        let coast = !inside(i);
        if coast {
            sea.push(i);
        }
        nodes.push(Node {
            p,
            z,
            to: U,
            water,
            index: U,
            feeds: 0,
            peat,
            frost,
            coast,
        });
    }
    // A flooded pit can sit below the zero contour without an open
    // connection to the sea. Walk in from all four salt-water boundaries.
    while let Some(i) = sea.pop() {
        for j in [i.wrapping_sub(N), i + N, i.wrapping_sub(1), i + 1] {
            if j < nodes.len()
                && !nodes[j].coast
                && (nodes[j].z <= 0. || nodes[j].p.abs().max_element() >= 396_000.)
            {
                nodes[j].coast = true;
                sea.push(j);
            }
        }
    }
    order.sort_unstable_by(|&a, &b| nodes[b].z.total_cmp(&nodes[a].z).then(a.cmp(&b)));
    for &i in &order {
        let n = nodes[i];
        let mut slope = 0.;
        let mut to = U;
        for j in neighbours(i) {
            let other = nodes[j];
            if other.z >= n.z {
                continue;
            }
            let fall = (n.z - other.z.max(0.)) / n.p.distance(other.p);
            if fall > slope {
                slope = fall;
                to = j;
            }
        }
        if to == U {
            continue;
        }
        nodes[i].to = to;
        nodes[to].water += n.water;
        if n.water >= 2.7 {
            nodes[i].index = runs.len();
            nodes[to].feeds += 1;
            let head = if n.feeds > 0 {
                Head::Tributary
            } else if n.frost {
                Head::Ice
            } else if n.peat {
                Head::Rain
            } else {
                Head::Spring
            };
            let end = nodes[to];
            let high = n.z;
            let low = end.z.max(0.);
            let width = (3.9 + 1.9 * n.water.sqrt()).min(36.);
            let fall = if high - low > 14. {
                ((high - low) * 0.46).min(14.)
            } else {
                0.
            };
            runs.push(Run {
                from: n.p,
                to: end.p,
                high,
                low,
                head,
                outlet: Outlet::Join,
                next: None,
                width,
                bend: if n.peat {
                    95.
                } else if n.frost {
                    -47.
                } else {
                    63.
                },
                fall,
            });
        }
    }
    for i in order {
        let n = nodes[i];
        if n.index == U {
            continue;
        }
        let dest = nodes[n.to];
        let run = &mut runs[n.index];
        if dest.index != U {
            run.next = Some(dest.index);
        } else {
            run.outlet = if dest.coast {
                Outlet::Sea
            } else if dest.peat && dest.z > 0. {
                Outlet::Fen
            } else {
                Outlet::Lake
            };
        }
    }
    // The broad shelf can miss a sand bar. Continue the mouth through
    // the first submerged transect with room for an outgoing current.
    for r in runs.iter_mut().filter(|r| r.outlet == Outlet::Sea) {
        let downstream = (r.to - r.from).normalize();
        let probe = |end: Vec2| {
            let out = (end - r.from).normalize();
            (0..=128).all(|k| {
                let at = end + out * k as f32;
                [-1.5, 0., 1.5]
                    .into_iter()
                    .all(|off| dry_height(at + out.perp() * off) < -0.18)
            })
        };
        if probe(r.to) {
            continue;
        }
        let mut wet = None;
        'search: for d in 1..=15 {
            for turn in [0., 0.46, -0.46, 0.96, -0.96, 1.52, -1.52] {
                let v = downstream.rotate(Vec2::from_angle(turn));
                let end = r.to + v * (d as f32 * 16.);
                if probe(end) {
                    wet = Some(end);
                    break 'search;
                }
            }
        }
        if let Some(q) = wet {
            r.to = q;
        } else {
            r.outlet = Outlet::Lake;
        }
    }
    runs
}

// Bearing in 48ths of a turn, signed radius in metres. The sign selects
// the bank. These were surveyed against the coastal approaches and passes.
// The first eight drain to salt water. In the interior, keep the old
// ice bowls, evaporation pans, calderas and peat hollows closed.
const HEADS: [(f32, f32); 20] = [
    (28., -1250.),
    (37., -1560.),
    (20., 440.),
    (34., 650.),
    (14., -920.),
    (43., -440.),
    (0., -650.),
    (25., 650.),
    (35., -1560.),
    (35., -440.),
    (34., 650.),
    (7., -440.),
    (43., -1250.),
    (13., 1250.),
    (23., -920.),
    (2., -440.),
    (18., 650.),
    (31., -650.),
    (42., -920.),
    (11., -650.),
];

fn landfalls() -> Vec<Run> {
    let mut runs = Vec::new();
    for (i, &(_, at)) in SIGHTS.iter().enumerate() {
        let (bearing, r) = HEADS[i];
        let outward = Vec2::from_angle(bearing * std::f32::consts::TAU / 48.);
        let from = at + outward * r.abs();
        let to = from + outward.perp() * (r * 0.68);
        let head = [Head::Ice, Head::Spring, Head::Hot, Head::Rain][i % 4];
        let outlet = if i < 8 {
            Outlet::Sea
        } else if i % 4 == 3 {
            Outlet::Fen
        } else {
            Outlet::Lake
        };
        let high = (dry_height(from) - 0.25).max(1.5);
        let low = if i < 8 {
            0.
        } else {
            (dry_height(to) - 0.45).clamp(0.45, high - 0.65)
        };
        let width = [7.8, 5.6, 6.8, 9.3][i % 4];
        let fall = if high - low > 8. {
            ((high - low) * 0.49).min(12.)
        } else {
            0.
        };
        let bend = [0.036, -0.027, 0.044, -0.053][i % 4] * r;
        runs.push(Run {
            from,
            to,
            high,
            low,
            head,
            outlet,
            next: None,
            width,
            bend,
            fall,
        });
    }
    // Parallel fissures feed these springs through a separate rock seam.
    // Molten rock arrests in a basalt fan on the up-slope side of the water.
    for i in [2, 6, 10, 14, 18] {
        let spring = runs[i];
        let out = (spring.from - SIGHTS[i].1).normalize();
        let a = spring.from + out * 176.;
        let b = a + (spring.to - spring.from) * 0.43;
        let (from, to) = if dry_height(a) >= dry_height(b) {
            (a, b)
        } else {
            (b, a)
        };
        let high = dry_height(from).max(4.5) + 2.;
        let low = dry_height(to).clamp(1.2, high - 2.);
        runs.push(Run {
            from,
            to,
            high,
            low,
            head: Head::Fissure,
            outlet: Outlet::Crust,
            next: None,
            width: 7.8,
            bend: -10.,
            fall: 0.,
        });
    }
    runs
}
