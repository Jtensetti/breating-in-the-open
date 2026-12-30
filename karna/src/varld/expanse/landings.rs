//! The four outer harbours (W-09, ES-15). Local X points inland along
//! the arrival bearing. Local Y follows the beach to the left on the chart.
//! Coordinates in metres, relative to the foot of each pass.
use super::reach::SIGHTS;
use crate::brus::{lerp, mjuk};
use crate::varld::{Hinder, segavst};
use glam::{Vec2, Vec3, vec2, vec3};
use std::sync::OnceLock;

mod wear;
pub use wear::wear;

// Keep the sleds on the old buoy line until the cut into the new repair cove.
// On the far side the track turns back towards the lee of the spit.
const CANDLEWICK: &[Vec2] = &[
    Vec2::ZERO,
    vec2(-24., -10.),
    vec2(-61., -35.),
    vec2(-78., -64.),
    vec2(-79., -88.),
    vec2(-58., -118.),
    vec2(-47., -151.),
    vec2(-49., -178.),
    vec2(-62., -206.),
    vec2(-89., -222.),
];
// A spare spar stays high and dry. The hem of the working sail faces
// the incoming seed drift and the drag marks lead back up to dry sand.
const PELICAN: &[Vec2] = &[
    Vec2::ZERO,
    vec2(-31., 12.),
    vec2(-50., 42.),
    vec2(-56., 63.),
    vec2(-69., 86.),
    vec2(-74., 103.),
    vec2(-74., 125.),
    vec2(-85., 144.),
];
// The axle left near the strand marks the low end of the drying run.
// Broad turns let a laden rack reach the higher of two volcanic fissures.
const OVENBIRD: &[Vec2] = &[
    Vec2::ZERO,
    vec2(-28., 24.),
    vec2(-56., 51.),
    vec2(-68., 84.),
    vec2(-65., 112.),
    vec2(-50., 149.),
    vec2(-28., 173.),
    vec2(-15., 196.),
    vec2(-14., 225.),
    vec2(-25., 254.),
    vec2(-42., 270.),
];

const VENTS: [Vec2; 2] = [vec2(-11., 209.), vec2(-12., 226.)];
const CUT: Vec2 = vec2(-74., -125.);
const HALF_SPAN: f32 = 13.;
// The repaired deck has room for a pair of Bellowrams with a half metre
// of board beyond either flank. Long timber still takes the cart bend.
const HALF_BEAM: f32 = 4.3;
const LEVEL: f32 = 2.4;
const QUAY: &[Vec2] = &[
    Vec2::ZERO,
    vec2(-33., -9.),
    vec2(-55., -41.),
    vec2(-67., -70.),
    vec2(-74., -96.),
    vec2(-74., -154.),
    vec2(-69., -179.),
    vec2(-76., -204.),
    vec2(-87., -217.),
];
const CART: &[Vec2] = &[
    QUAY[3],
    vec2(-44., -85.),
    vec2(-31., -107.),
    vec2(-30., -132.),
    vec2(-39., -158.),
    vec2(-51., -171.),
    QUAY[6],
];
const TRACKS: [&[Vec2]; 4] = [CANDLEWICK, PELICAN, OVENBIRD, QUAY];

#[derive(Clone, Copy)]
struct Stand {
    port: usize,
    old: bool,
    at: Vec2,
    base: f32,
    // Half-width, total height, half-depth of the solid part of the rig.
    size: Vec3,
    faces_sea: bool,
}

const STANDS: &[Stand] = &[
    Stand {
        port: 0,
        old: true,
        at: vec2(-85., -64.),
        base: 2.6,
        size: vec3(1.38, 1.10, 0.78),
        faces_sea: false,
    },
    Stand {
        port: 0,
        old: true,
        at: vec2(-86., -77.),
        base: 2.4,
        size: vec3(1.38, 1.10, 0.78),
        faces_sea: false,
    },
    Stand {
        port: 0,
        old: true,
        at: vec2(-85., -89.),
        base: 2.2,
        size: vec3(1.38, 1.10, 0.78),
        faces_sea: false,
    },
    Stand {
        port: 0,
        old: false,
        at: vec2(-41., -151.),
        base: 4.9,
        size: vec3(0.94, 2.45, 0.70),
        faces_sea: true,
    },
    Stand {
        port: 0,
        old: false,
        at: vec2(-42., -161.),
        base: 4.9,
        size: vec3(0.94, 2.45, 0.70),
        faces_sea: true,
    },
    Stand {
        port: 1,
        old: true,
        at: vec2(-44., 46.),
        base: 4.4,
        size: vec3(1.80, 0.80, 0.57),
        faces_sea: true,
    },
    Stand {
        port: 1,
        old: false,
        at: vec2(-80., 107.),
        base: 2.1,
        size: vec3(2.05, 3.12, 0.65),
        faces_sea: true,
    },
    Stand {
        port: 2,
        old: true,
        at: vec2(-74., 87.),
        base: 3.3,
        size: vec3(1.05, 1.03, 0.67),
        faces_sea: false,
    },
    Stand {
        port: 2,
        old: false,
        at: vec2(-8., 209.),
        base: 6.2,
        size: vec3(1.52, 2.15, 0.67),
        faces_sea: true,
    },
    Stand {
        port: 2,
        old: false,
        at: vec2(-9., 226.),
        base: 6.4,
        size: vec3(1.52, 2.15, 0.67),
        faces_sea: true,
    },
    Stand {
        port: 3,
        old: true,
        at: vec2(-80., -109.),
        base: LEVEL,
        size: vec3(1.20, 1.20, 0.68),
        faces_sea: false,
    },
    Stand {
        port: 3,
        old: false,
        at: vec2(-80., -141.),
        base: LEVEL,
        size: vec3(1.20, 1.20, 0.68),
        faces_sea: false,
    },
];

fn world(port: usize, q: Vec2) -> Vec2 {
    let origin = SIGHTS[port].1;
    let f = origin.normalize();
    origin + f * q.x + f.perp() * q.y
}

fn local(p: Vec2) -> Option<(usize, Vec2)> {
    if p.abs().max_element() <= crate::varld::LOCAL_HALF {
        return None;
    }
    for (i, &(_, origin)) in SIGHTS[..4].iter().enumerate() {
        let d = p - origin;
        if d.length_squared() < 360. * 360. {
            let f = origin.normalize();
            return Some((i, vec2(d.dot(f), d.dot(f.perp()))));
        }
    }
    None
}

/// World-space centre lines. The fifth track rejoins the fourth.
pub fn tracks() -> &'static [Vec<Vec2>] {
    static ALL: OnceLock<Vec<Vec<Vec2>>> = OnceLock::new();
    ALL.get_or_init(|| {
        TRACKS
            .into_iter()
            .enumerate()
            .chain([(3, CART)])
            .map(|(i, path)| path.iter().map(|&q| world(i, q)).collect())
            .collect()
    })
}

pub(in crate::varld) fn distance(p: Vec2) -> f32 {
    let Some((i, _)) = local(p) else {
        return f32::INFINITY;
    };
    let legs = tracks()[i]
        .windows(2)
        .chain(if i == 3 { tracks()[4].as_slice() } else { &[] }.windows(2));
    legs.map(|w| segavst(p, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

/// Test full segments, including those with endpoints outside a tile.
pub fn near_tile(lo: Vec2, width: f32) -> bool {
    let hi = lo + Vec2::splat(width + 16.);
    let lo = lo - Vec2::splat(16.);
    tracks().iter().any(|path| {
        let c = path[0];
        c.distance_squared(c.clamp(lo, hi)) < 360. * 360.
            && path
                .windows(2)
                .any(|w| w[0].min(w[1]).cmple(hi).all() && w[0].max(w[1]).cmpge(lo).all())
    })
}

// Cut only the inlets and small level feet. The path follows the
// existing strand. Bed, water and deck remain separate physical layers.
pub(super) fn grade(p: Vec2, mut h: f32) -> f32 {
    let Some((i, q)) = local(p) else { return h };
    if i == 0 {
        let bay = vec2((q.x + 113.) / 51., (q.y + 159.) / 54.).length();
        h = lerp(h, h.min(-3.), mjuk(1., 0.43, bay));
    } else if i == 3 {
        let d = q - CUT;
        // Flat bearing on both banks. A shallow shingle slope opens
        // towards the sea so a swimmer can get out on either side.
        let shoulder = mjuk(23., 9., d.x.abs()) * mjuk(32., 19., d.y.abs());
        h = lerp(h, LEVEL, shoulder);
        let notch = mjuk(24., 7., d.x) * mjuk(-74., -46., d.x);
        let mouth = mjuk(-6., -31., d.x);
        let weight = mjuk(11. + 13. * mouth, 4. + mouth, d.y.abs());
        h = lerp(h, h.min(-2.8), notch * weight);
    }
    for stand in STANDS.iter().filter(|s| s.port == i) {
        let d = stand.at.distance_squared(q);
        if d < 81. {
            h = lerp(h, stand.base, mjuk(9., 4.5, d.sqrt()));
        }
    }
    h
}

pub struct Fixture {
    pub port: usize,
    pub old: bool,
    pub solid: Hinder,
    pub base: f32,
}

pub fn fixtures() -> &'static [Fixture] {
    static ALL: OnceLock<Vec<Fixture>> = OnceLock::new();
    ALL.get_or_init(|| {
        STANDS
            .iter()
            .map(|s| {
                let p = world(s.port, s.at);
                let side = SIGHTS[s.port].1.perp();
                let yaw = if s.faces_sea { side } else { -side }.to_angle();
                let solid = Hinder::lada(
                    p.x,
                    p.y,
                    s.size.x,
                    s.size.z,
                    yaw,
                    s.base - 0.25,
                    s.base + s.size.y,
                );
                Fixture {
                    port: s.port,
                    old: s.old,
                    solid,
                    base: s.base,
                }
            })
            .collect()
    })
}

/// The timber crossing at low water. Local X runs along the boards' span.
pub fn gangway() -> Hinder {
    let p = world(3, CUT);
    let yaw = SIGHTS[3].1.perp().to_angle();
    Hinder {
        klattra: false,
        ..Hinder::lada(p.x, p.y, HALF_SPAN, HALF_BEAM, yaw, LEVEL - 0.48, LEVEL)
    }
}

pub(crate) fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if p.y > 120. || p.y < -100. {
        return;
    }
    let Some((port, _)) = local(vec2(p.x, p.z)) else {
        return;
    };
    let deck = (port == 3).then(gangway);
    for h in fixtures()
        .iter()
        .filter(|s| s.port == port)
        .map(|s| s.solid)
        .chain(deck)
    {
        if h.avst(p.x, p.z).0 <= r {
            out.push(h);
        }
    }
}

// The two crack mouths dry the racks in turn. Above the racks their
// steam follows the same chimney. A wing must cross to its centre as
// the two streams meet and leave the column above the rim of the Roost.
mod ovenbird;
pub use ovenbird::steam;
pub(crate) use ovenbird::draft;

#[cfg(test)]
mod tests {
    use super::super::{prospect, traverse::observe};
    use super::*;
    use crate::data::Sort;
    use crate::kropp::{Lage, MANNISKA};
    use crate::proto::JagLage;
    use crate::strid::fysik;
    use crate::varld::{Varld, surface_floor, vag_avst};

    #[test]
    fn ovenbird_drying_run_changes_sides_and_carries_a_glider() {
        use crate::instans::Rum;
        use crate::kropp::{Indata, Kropp, Omgivning, knapp, steg};
        let map = Varld::ny();
        let p = world(2, OVENBIRD[7]);
        let at = vec3(p.x, 7., p.y);
        assert!(steam(at, 28.).next().is_none());
        for time in [10., 40.] {
            let (mouth, strength) = steam(at, time).next().unwrap();
            let env = Omgivning {
                varld: &map,
                rum: &Rum::Varld,
                tid: time,
                extra: &[],
                falt: &|_, _| None,
                borta: &|_| false,
            };
            assert_eq!(strength, 1.);
            assert_eq!(env.uppvind(mouth), 9.);
            assert_eq!(draft(mouth, time + 30.), 0.);
            assert_eq!(draft(mouth + Vec3::Y * 24., time), 0.);
            assert_eq!(draft(mouth - Vec3::Y * 2., time), 0.);
            assert_eq!(draft(mouth + Vec3::X * 4., time), 0.);
            let mut k = Kropp {
                pos: mouth,
                ork: MANNISKA.maxork,
                ..Default::default()
            };
            let input = Indata {
                knappar: knapp::HOPP,
                ..Default::default()
            };
            for _ in 0..(1. / crate::DT) as usize {
                steg(&mut k, &MANNISKA, &input, &env, false, crate::DT);
            }
            assert!(
                k.lage == Lage::Glid && k.pos.y > mouth.y + 4.,
                "{:?} at {:?}",
                k.lage,
                k.pos
            );
        }
    }

    #[test]
    fn port_work_routes_join_the_pass_and_keep_both_travellers_dry() {
        let map = Varld::ny();
        let mount = fysik(&JagLage {
            rider: Some(Sort::Stenbagge),
            maxork: MANNISKA.maxork,
            orkfaktor: 1.,
            ..Default::default()
        });
        let mut length = 0.;
        for (i, path) in TRACKS.into_iter().enumerate().chain([(3, CART)]) {
            let mut steps: Vec<_> = path.iter().map(|&q| world(i, q)).collect();
            for w in steps.windows(2) {
                let d = w[0].distance(w[1]);
                length += d;
                for n in 0..=d.ceil() as usize {
                    let p = w[0].lerp(w[1], n as f32 / d.ceil());
                    assert!(vag_avst(p) < 0.04, "lost at {p}");
                    assert!(surface_floor(p.x, p.y) > 0. || gangway().avst(p.x, p.y).0 < 0.);
                }
            }
            if path[0] == Vec2::ZERO {
                assert_eq!(steps[0], prospect::trail(i)[0]);
                steps.insert(0, prospect::trail(i)[1]);
            } else {
                assert_eq!((path[0], path[path.len() - 1]), (QUAY[3], QUAY[6]));
            }
            for profile in [&MANNISKA, &mount] {
                for _ in 0..2 {
                    let mut crossed = false;
                    let journey = observe(
                        &map,
                        &steps,
                        |p| surface_floor(p.x, p.y),
                        profile,
                        |k| {
                            assert!(k.pos.y > 0. && k.lage != Lage::Sim, "wet at {:?}", k.pos);
                            if vec2(k.pos.x, k.pos.z).distance(world(3, CUT)) < 1. {
                                crossed = true;
                                assert!((k.pos.y - LEVEL).abs() < 0.05, "missed the deck");
                            }
                        },
                    );
                    assert_eq!(
                        journey,
                        Some(false),
                        "{} {steps:?} mounted {}",
                        SIGHTS[i].0,
                        profile.rider
                    );
                    assert_eq!(crossed, path == QUAY);
                    steps.reverse();
                }
            }
        }
        println!("Outer working tracks, including the cart bend: {length:.1} m");
    }

    #[test]
    fn split_quay_supports_both_flanks_in_oncoming_traffic() {
        let map = Varld::ny();
        let deck = gangway();
        let ram = fysik(&JagLage {
            rider: Some(Sort::Jattebock),
            maxork: MANNISKA.maxork,
            orkfaktor: 1.,
            ..Default::default()
        });
        let lane = 2.;
        assert!(lane - ram.r >= 0.19 && deck.hz - lane - ram.r >= 0.49);
        for sign in [-1., 1.] {
            let line = [-23., 23.].map(|y| world(3, CUT + sign * vec2(lane, y)));
            let mut crossed = false;
            let trip = observe(&map, &line, |p| surface_floor(p.x, p.y), &ram, |k| {
                assert_ne!(k.lage, Lage::Sim);
                let (_, q) = local(vec2(k.pos.x, k.pos.z)).unwrap();
                let offset = q - CUT;
                if offset.y.abs() < deck.hx - ram.r {
                    assert!(offset.x * sign > ram.r);
                    assert!(offset.x.abs() + ram.r < deck.hz);
                    assert!((k.pos.y - LEVEL).abs() < 0.05);
                    crossed = true;
                }
            });
            assert!(crossed && trip == Some(false));
        }
    }

    #[test]
    fn missed_crossing_swim_to_either_bank_then_rejoin_the_track() {
        let map = Varld::ny();
        let deck = gangway();
        assert!(surface_floor(deck.x, deck.z) < -2.);
        for sign in [-1., 1.] {
            // Begin on a bank, walk out to midspan, step off, swim and
            // walk on. Do not reset the body, velocity or stamina at the fall.
            let points = [
                vec2(0., -25. * sign),
                Vec2::ZERO,
                vec2(-12., 0.),
                vec2(-17., 18. * sign),
                vec2(-14., 26. * sign),
                vec2(0., 29. * sign),
            ]
            .map(|d| world(3, CUT + d));
            let (mut fell, mut out) = (false, false);
            let result = observe(
                &map,
                &points,
                |p| surface_floor(p.x, p.y),
                &MANNISKA,
                |k| {
                    fell |= k.lage == Lage::Sim;
                    out = fell && k.lage == Lage::Mark && k.pos.y > 0. && k.ork > 0.;
                },
            );
            assert_eq!(result, Some(false), "bank {sign}");
            assert!(out, "expected swim and dry recovery on bank {sign}");
        }
    }

    #[test]
    fn work_stands_fit_their_foundations_and_leave_the_path_clear() {
        for s in fixtures() {
            let b = s.solid;
            let x = Vec2::from_angle(b.rot) * b.hx;
            let z = Vec2::from_angle(b.rot).perp() * b.hz;
            for d in [x + z, x - z, -x + z, -x - z] {
                let p = vec2(b.x, b.z) + d;
                assert!(
                    (surface_floor(p.x, p.y) - s.base).abs() < 0.04,
                    "tilted at {p}"
                );
                assert!(distance(p) > 3., "on route at {p}");
            }
            let mut hits = vec![];
            obstacles(vec3(b.x, s.base, b.z), 0., &mut hits);
            assert_eq!(hits.len(), 1);
            assert_eq!(hits[0].y1, b.y1);
        }
    }
}
