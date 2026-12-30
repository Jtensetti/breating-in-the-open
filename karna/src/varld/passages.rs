//! Rescue routes. An interaction joins the two cut ends of a ladder.
//! The player walks the galleries on either side using ordinary collision.
use super::{expanse::deep, *};
use std::sync::OnceLock;

fn point(q: Vec2, below: bool) -> Vec3 {
    let floor = if below { under_floor } else { surface_floor };
    vec3(q.x, floor(q.x, q.y), q.y)
}

pub fn outer_lifts() -> &'static [RegionalLift; 4] {
    static ALL: OnceLock<[RegionalLift; 4]> = OnceLock::new();
    ALL.get_or_init(|| {
        std::array::from_fn(|i| {
            let q = deep::SIGHTS[12 + i].1;
            RegionalLift {
                name: [
                    "Stretcher Lift",
                    "Salt Weighhouse",
                    "Chain Inspector's Lift",
                    "Orchard Hoist",
                ][i],
                top: point(q, false),
                bottom: point(q, true),
            }
        })
    })
}

pub fn freight_quay(p: Vec3) -> bool {
    let q = vec2(p.x, p.z);
    if !near_freight(q) {
        return false;
    }
    regional_lifts().iter().chain(outer_lifts()).any(|l| {
        let d = if ar_under(p.y) { l.bottom } else { l.top };
        (p.y - d.y).abs() <= 5. && q.distance_squared(vec2(d.x, d.z)) <= FICKA_R * FICKA_R
    })
}
pub(super) fn near_freight(q: Vec2) -> bool {
    underfold::regional_pocket(q)
        || deep::SIGHTS[12..16]
            .iter()
            .any(|&(_, a)| q.distance_squared(a) <= FICKA_R * FICKA_R)
}

// Persistent slots 0..5 belong to the home ports, 6..9 to the outward lifts.
// The remaining slots identify ladders. Never sort these by distance.
pub const COUNT: usize = 13;
pub fn crossing(p: Vec3) -> Option<(usize, Vec3)> {
    let q = vec2(p.x, p.z);
    if near_freight(q) {
        for (i, l) in regional_lifts().iter().chain(outer_lifts()).enumerate() {
            if p.distance_squared(l.top) < 9. {
                return Some((i, l.bottom));
            }
            if p.distance_squared(l.bottom) < 9. {
                return Some((i, l.top));
            }
        }
    }
    if q.abs().max_element() < LOCAL_HALF {
        return None;
    }
    cuts().iter().enumerate().find_map(|(i, c)| {
        let (here, there) = if ar_under(p.y) {
            (c.bottom(), c.top())
        } else {
            (c.top(), c.bottom())
        };
        (p.distance_squared(here) < 2.0 * 2.0).then_some((10 + i, there))
    })
}

pub fn instruction(i: usize, down: bool) -> &'static str {
    match (i, down) {
        (10, true) => "g_brine_down",
        (10, false) => "g_brine_up",
        (11 | 12, true) => "g_mine_down",
        (11 | 12, false) => "g_mine_up",
        (_, true) => "g_regional_down",
        (_, false) => "g_regional_up",
    }
}

pub struct Cut {
    pub name: &'static str,
    /// Mouth first. Only the blind end has a ladder.
    pub surface: Vec<Vec3>,
    pub lower: Vec<Vec3>,
    pub rock: Vec<Hinder>,
}
impl Cut {
    pub fn top(&self) -> Vec3 {
        *self.surface.last().unwrap()
    }
    pub fn bottom(&self) -> Vec3 {
        *self.lower.last().unwrap()
    }
}

const STEP: f32 = 6.;
fn cut(name: &'static str, origin: Vec2, approach: &[Vec2], exit: &[Vec2]) -> Cut {
    let mut rock = Vec::new();
    let mut line = |start: Vec2, steps: &[Vec2], below: bool| {
        let mut path = vec![point(start, below)];
        let mut q = start;
        for &d in steps {
            q += d * STEP;
            path.push(point(q, below));
        }
        for (i, &p) in path.iter().enumerate() {
            let mut slab = |offset: Vec2, hx: f32, hz: f32, y0: f32, y1: f32| {
                rock.push(Hinder {
                    klattra: false,
                    ..Hinder::lada(
                        p.x + offset.x,
                        p.z + offset.y,
                        hx,
                        hz,
                        0.,
                        p.y + y0,
                        p.y + y1,
                    )
                });
            };
            // Interleaved roof stones keep a ceiling over both turns.
            slab(Vec2::ZERO, 3.98, 3.98, 4.6, 6.4);
            for d in [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y] {
                let previous = if i == 0 { -steps[0] } else { -steps[i - 1] };
                if d == previous || steps.get(i) == Some(&d) {
                    continue;
                }
                let size = Vec2::splat(3.96) - d.abs() * 3.;
                slab(d * 3., size.x, size.y, -2.4, 4.8);
            }
        }
        path
    };
    let surface = line(origin, approach, false);
    let at = *surface.last().unwrap();
    let lower = line(
        vec2(at.x, at.z) - exit.iter().copied().sum::<Vec2>() * STEP,
        exit,
        true,
    );
    Cut {
        name,
        surface,
        lower,
        rock,
    }
}

pub fn cuts() -> &'static [Cut; 3] {
    static CUTS: OnceLock<[Cut; 3]> = OnceLock::new();
    CUTS.get_or_init(|| {
        let (e, n) = (Vec2::X, Vec2::Y);
        [
            // Brine came up in baskets. Sand and shells went down as ballast.
            cut(
                "The Shell Drain",
                deep::SIGHTS[1].1 + vec2(-86., -112.),
                &[e, e, n, n, e, e, e],
                &[-n, -n, -e, -e, -n],
            ),
            // A stretcher must fit round the old slate rescue turns.
            cut(
                "The Last Splint",
                deep::SIGHTS[4].1 + vec2(-142., -86.),
                &[n, n, e, e, e, n],
                &[e, e, n, n, n, e],
            ),
            // The vent inspector used a second dogleg to keep hot grit out.
            cut(
                "Ashman's Wicket",
                deep::SIGHTS[6].1 + vec2(-34., -98.),
                &[e, e, e, n, n, e, e, -n],
                &[-e, -e, n, n, -e, -e],
            ),
        ]
    })
}

pub(crate) fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if p.x.abs().max(p.z.abs()) < LOCAL_HALF {
        return;
    }
    for c in cuts() {
        let here = if ar_under(p.y) { c.bottom() } else { c.top() };
        if (p - here).with_y(0.).length_squared() > (r + 64.).powi(2) {
            continue;
        }
        for &h in &c.rock {
            if (h.y0 - p.y).abs() < 80. && h.avst(p.x, p.z).0 < r {
                out.push(h);
            }
        }
    }
}

/// Station positions are cheap XZ references. Resolve the height only in live tiles.
/// The registry is shared across the server workers' test worlds.
struct Stop {
    pos: Vec2,
    bearing: Vec2,
    id: u32,
    crew: usize,
}

const GRID: f32 = 256.;
fn key(q: Vec2) -> (i32, i32) {
    ((q.x / GRID).floor() as i32, (q.y / GRID).floor() as i32)
}
fn stops() -> &'static HashMap<(i32, i32), Vec<Stop>> {
    static ALL: OnceLock<HashMap<(i32, i32), Vec<Stop>>> = OnceLock::new();
    ALL.get_or_init(|| {
        let mut map = HashMap::<_, Vec<_>>::new();
        let mut add = |pos: Vec2, bearing: Vec2, id: u32, crew: usize| {
            map.entry(key(pos)).or_default().push(Stop {
                pos,
                bearing,
                id,
                crew,
            });
        };
        // Changing a stretcher team takes place more often than changing an
        // ox team. Inspect the heat lines more frequently than the log drags.
        for (i, r) in deep::roads().iter().enumerate() {
            let (crew, spacing) = match r.grit {
                deep::Grit::Slate => (0, 980.),
                deep::Grit::Salt => (1, 1720.),
                deep::Grit::Cinder => (2, 1220.),
                deep::Grit::Silt => (3, 1860.),
            };
            let n = (r.length() / spacing).ceil() as u32;
            for k in 1..n {
                let t = k as f32 / n as f32;
                let axis = (r.point(t + 0.0001) - r.point(t - 0.0001)).normalize();
                add(
                    r.point(t),
                    axis,
                    0xd900_0000 | (i as u32) << 16 | (k << 4),
                    crew,
                );
            }
        }
        for (i, (_, q)) in deep::SIGHTS.iter().enumerate() {
            if i < 12 {
                add(*q, Vec2::Y, 0xd920_0000 | (i as u32) << 4, i % 4);
            }
        }
        // The turning bay on each approach and the seam with the outer haul road.
        for (i, r) in deep::aprons().iter().enumerate() {
            for j in [4, 8] {
                add(
                    r.path[j],
                    (r.path[j] - r.path[j - 1]).normalize(),
                    0xd930_0000 | (i as u32) << 12 | (j as u32) << 4,
                    i,
                );
            }
        }
        map
    })
}
fn nearby(q: Vec2, range: f32) -> impl Iterator<Item = &'static Stop> {
    let lo = key(q - Vec2::splat(range));
    let hi = key(q + Vec2::splat(range));
    let map = stops();
    (lo.0..=hi.0)
        .flat_map(move |x| (lo.1..=hi.1).flat_map(move |y| map.get(&(x, y)).into_iter().flatten()))
}

fn relay(q: Vec2) -> Option<Vec2> {
    if q.length_squared() < 2000. * 2000. {
        return None;
    }
    nearby(q, 10.)
        .find(|s| s.pos.distance_squared(q) <= 100.)
        .map(|s| s.pos)
}
pub(super) fn sheltered(p: Vec3) -> bool {
    let q = vec2(p.x, p.z);
    relay(q).is_some()
        || (q.abs().max_element() > LOCAL_HALF
            && cuts().iter().any(|c| c.bottom().distance_squared(p) <= 16.))
}

/// Store only the point actually visited, never award a shelter for passing overhead.
pub fn refuge(p: Vec3) -> Option<Vec3> {
    if !ar_under(p.y) {
        return None;
    }
    let q = vec2(p.x, p.z);
    let at = if near_freight(q) {
        regional_lifts()
            .iter()
            .chain(outer_lifts())
            .find(|l| p.distance_squared(l.bottom) <= FICKA_R * FICKA_R)?
            .bottom
    } else if let Some(q) = relay(q) {
        point(q, true)
    } else if q.length_squared() < FICKA_R * FICKA_R {
        point(Vec2::ZERO, true)
    } else if q.distance_squared(NEDRE) <= FICKA_R * FICKA_R {
        hissar()[1].1
    } else {
        cuts()
            .iter()
            .find(|c| p.distance_squared(c.bottom()) < 16.)?
            .bottom()
    };
    ((p.y - at.y).abs() <= 3.).then_some(at)
}

/// A closed cycle can strand someone beyond a cut. Never move a saved
/// character to a new station just because the station is nearby.
pub fn relay_marks(lo: Vec2, width: f32, mut add: impl FnMut(Obj)) {
    let half = width * 0.5;
    let centre = lo + Vec2::splat(half);
    for s in nearby(centre, half + 8.) {
        if (s.pos - centre).abs().max_element() > half + 8. {
            continue;
        }
        let side = s.bearing.perp() * if s.id & 16 == 0 { 1. } else { -1. };
        // A matched pair of lamps and crew-specific traces flank the track.
        for (i, (along, across, sort, scale)) in [
            (-2., 5., Objekt::Glodlok, 1.15),
            (2., 5., Objekt::Glodlok, 1.15),
            (
                0.,
                5.3,
                [Objekt::Ring, Objekt::Glodlok, Objekt::Ring, Objekt::Glodlok][s.crew],
                1.,
            ),
            (0., -5., Objekt::Ring, 0.65),
        ]
        .into_iter()
        .enumerate()
        {
            let at = s.pos + s.bearing * along + side * across;
            if at.cmpge(lo).all() && at.cmplt(lo + Vec2::splat(width)).all() {
                add(Obj {
                    id: s.id + i as u32,
                    sort,
                    pos: point(at, true),
                    rot: side.to_angle(),
                    s: scale,
                });
            }
        }
    }
}
