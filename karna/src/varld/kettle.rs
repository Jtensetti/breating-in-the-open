//! Old Kettle's lived-in corner: six walk-in homes, their beds, one stove and
//! the places where twelve residents work. The mesh, the physics and the
//! server's timetable all measure from here.
//!
//! The homes are houses that already stood in the village ring. They keep
//! their object numbers. Only the door turns towards the fire and the solid
//! cylinder becomes walls, a floor and a roof.
use super::sky_houses::{FLOOR, Plan};
use super::{Hinder, Obj, Objekt, by};
use crate::{Vec2, Vec3, vec2, vec3};

/// Slots in the village ring of nine. The forge is 0, the stable is 4 and the
/// house in slot 8 stays shut.
pub const HOMES: [u32; 6] = [1, 2, 3, 5, 6, 7];
/// The home with the working stove.
pub const KITCHEN: u32 = 1;
const RING: u32 = 0x8000_0000;
const FIRST: u32 = 0xe303_0000;

/// A low pallet. Stepping onto it is lower than the doorstep of a lodge.
pub const PALLET: f32 = 0.12;
pub const STEP: f32 = 0.09;
/// Centre and half extents of the bed on the +X side, seen from the doorway.
pub const BED: (Vec2, Vec2) = (vec2(1.33, -0.14), vec2(0.42, 0.98));
/// Where the sleeper's feet rest.
const FOOT: Vec2 = vec2(1.33, 0.66);
const COOK: Vec2 = vec2(0., -0.76);

pub fn home(o: &Obj) -> Option<u32> {
    let n = o.id.wrapping_sub(RING);
    (o.sort == Objekt::Hydda && HOMES.contains(&n)).then_some(n)
}

pub fn centre(n: u32) -> Vec2 {
    let a = n as f32 / 9. * std::f32::consts::TAU + 0.35;
    by(0) + vec2(a.cos(), a.sin()) * 27.
}

/// Turn the door towards the village fire. Matches `sky_houses::local`,
/// where local +Z becomes (-sin, cos) on the map.
pub fn door(n: u32) -> f32 {
    let d = (centre(n) - by(0)).normalize();
    d.x.atan2(-d.y)
}

fn inside(n: u32, p: Vec2) -> Vec2 {
    let (s, c) = door(n).sin_cos();
    centre(n) + vec2(c * p.x - s * p.y, s * p.x + c * p.y)
}

/// Every plot in the village is levelled at the same height.
pub const GROUND: f32 = 10.;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
#[repr(u8)]
pub enum Station {
    Anvil,
    Block,
    Loom,
    Trough,
    Manger,
    Bench,
    Stone,
    Larder,
    Settle,
    Bell,
}
pub const STATIONS: [Station; 10] = [
    Station::Anvil,
    Station::Block,
    Station::Loom,
    Station::Trough,
    Station::Manger,
    Station::Bench,
    Station::Stone,
    Station::Larder,
    Station::Settle,
    Station::Bell,
];

impl Station {
    /// Offset from the village fire.
    pub fn at(self) -> Vec2 {
        by(0)
            + match self {
                Station::Anvil => vec2(19.7, 7.2),
                Station::Block => vec2(25.5, 25.5),
                Station::Loom => vec2(5.5, 35.),
                Station::Trough => vec2(-27.5, 24.),
                Station::Manger => vec2(-34.5, 3.),
                Station::Bench => vec2(-11.5, 34.),
                Station::Stone => vec2(24., -25.),
                Station::Larder => vec2(-26.5, -24.5),
                Station::Settle => vec2(-9., -36.),
                Station::Bell => vec2(0., -42.),
            }
    }
    /// Half width, half depth and height of the solid part.
    pub fn size(self) -> Vec3 {
        match self {
            Station::Anvil => vec3(0.42, 0.82, 0.24),
            Station::Block => vec3(0.4, 0.62, 0.4),
            Station::Loom => vec3(0.85, 1.75, 0.2),
            Station::Trough => vec3(0.8, 0.62, 0.36),
            Station::Manger => vec3(0.95, 0.78, 0.36),
            Station::Bench => vec3(0.95, 0.84, 0.38),
            Station::Stone => vec3(0.55, 0.72, 0.42),
            Station::Larder => vec3(0.95, 1.6, 0.34),
            Station::Settle => vec3(1.05, 0.95, 0.3),
            Station::Bell => vec3(0.16, 2.9, 0.16),
        }
    }
    /// Local +Z faces the fire.
    pub fn rot(self) -> f32 {
        let d = (self.at() - by(0)).normalize();
        d.x.atan2(-d.y)
    }
}

pub fn station(o: &Obj) -> Option<Station> {
    if o.sort != Objekt::Mur {
        return None;
    }
    STATIONS.get(o.id.wrapping_sub(FIRST) as usize).copied()
}

pub(super) fn place(out: &mut Vec<(bool, Obj)>) {
    for (i, s) in STATIONS.into_iter().enumerate() {
        let p = s.at();
        out.push((
            false,
            Obj {
                sort: Objekt::Mur,
                pos: vec3(p.x, super::hojd(p.x, p.y), p.y),
                s: 1.,
                rot: s.rot(),
                id: FIRST + i as u32,
            },
        ));
    }
}

pub(super) fn bounds(o: &Obj, s: Station) -> Hinder {
    let h = s.size();
    Hinder {
        id: o.id,
        klattra: false,
        ..Hinder::lada(o.pos.x, o.pos.z, h.x, h.z, o.rot, o.pos.y - 0.5, o.pos.y + h.y)
    }
}

/// The doorstep and both pallets. The shared house plan adds the walls.
pub(super) fn furnish(o: &Obj, mut add: impl FnMut(Hinder)) {
    let Some(n) = home(o) else { return };
    let mut slab = |c: Vec2, half: Vec2, low: f32, top: f32| {
        let q = inside(n, c);
        add(Hinder::lada(q.x, q.y, half.x, half.y, o.rot, o.pos.y + low, o.pos.y + top));
    };
    let plan = Plan::new(o.sort);
    slab(vec2(0., 2.6), vec2(plan.opening, 0.31), -0.5, STEP);
    for side in [-1., 1.] {
        slab(BED.0 * vec2(side, 1.), BED.1, 0., FLOOR + PALLET);
    }
}

/// A place in the timetable. The first number of a home is its ring slot.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Place {
    Bed(u32, u8),
    Stove(u32),
    Work(Station),
    /// Twelve places on the sunny side of the fire.
    Meal(u8),
    /// Two people facing each other in front of the settle.
    Talk(u8),
    /// Two posts beside the alarm bell.
    Post(u8),
}

/// Footing and heading at a place.
pub fn spot(place: Place) -> (Vec3, f32) {
    let yaw = |d: Vec2| d.x.atan2(d.y);
    let floor = GROUND + FLOOR;
    let from_fire = |s: Station, along: f32, out: f32| {
        let d = (s.at() - by(0)).normalize();
        s.at() + d * out + vec2(-d.y, d.x) * along
    };
    match place {
        Place::Bed(n, side) => {
            let p = inside(n, FOOT * vec2(if side == 0 { -1. } else { 1. }, 1.));
            (vec3(p.x, floor + PALLET, p.y), yaw(by(0) - centre(n)))
        }
        Place::Stove(n) => {
            let p = inside(n, COOK);
            (vec3(p.x, floor, p.y), yaw(centre(n) - by(0)))
        }
        Place::Work(s) => {
            let p = from_fire(s, 0., s.size().z + 0.58);
            (vec3(p.x, GROUND, p.y), yaw(s.at() - p))
        }
        Place::Meal(i) => {
            let a = (78. + 11. * f32::from(i)).to_radians();
            let r = if i % 2 == 0 { 6.2 } else { 7.9 };
            let p = by(0) + vec2(a.cos(), a.sin()) * r;
            (vec3(p.x, GROUND, p.y), yaw(by(0) - p))
        }
        Place::Talk(i) => {
            let side = if i == 0 { -0.72 } else { 0.72 };
            let p = from_fire(Station::Settle, side, -1.25);
            let q = from_fire(Station::Settle, -side, -1.25);
            (vec3(p.x, GROUND, p.y), yaw(q - p))
        }
        Place::Post(i) => {
            let p = from_fire(Station::Bell, if i == 0 { -0.85 } else { 0.85 }, 0.25);
            // The watch faces the north road.
            (vec3(p.x, GROUND, p.y), std::f32::consts::PI)
        }
    }
}

/// How much of the grass survives here. None indoors, little where people work.
pub fn grass(p: Vec2) -> f32 {
    if p.distance_squared(by(0)) > 60. * 60. {
        return 1.;
    }
    if HOMES.into_iter().any(|n| centre(n).distance_squared(p) < 3.4 * 3.4) {
        return 0.;
    }
    let near = STATIONS.into_iter().map(|s| s.at().distance(p)).fold(9., f32::min);
    0.22 + 0.78 * ((near - 1.3) / 1.4).clamp(0., 1.)
}

/// Close enough to cook on the stove or lie down on a pallet.
pub fn stove_near(p: Vec3) -> bool {
    spot(Place::Stove(KITCHEN)).0.distance_squared(p) < 1.1 * 1.1
}
/// The cook lets travellers use either bed while it is free.
pub fn guest_bed(p: Vec3) -> bool {
    [0, 1].into_iter().any(|side| spot(Place::Bed(KITCHEN, side)).0.distance_squared(p) < 0.9 * 0.9)
}

/// Standing at a free bed or the free stove, E means that and not the resident
/// across the room. Whoever uses it stays within this distance of it.
pub fn occupied_elsewhere(p: Vec3, resident: f32) -> bool {
    resident > 0.9 && (stove_near(p) || guest_bed(p))
}

/// The house walls are thinner than the ordinary outdoor sight step.
pub(crate) fn across(a: Vec3, b: Vec3) -> bool {
    if a.y.min(b.y) > GROUND + 6. || a.y.max(b.y) < GROUND - 3. {
        return false;
    }
    let (p, q) = (vec2(a.x, a.z), vec2(b.x, b.z));
    let d = q - p;
    HOMES.into_iter().any(|n| {
        let c = centre(n);
        let t = ((c - p).dot(d) / d.length_squared().max(1e-6)).clamp(0., 1.);
        (p + d * t).distance_squared(c) < 3. * 3.
    })
}

/// Which way a long walk should turn by an open home it is only passing.
/// Straight on would lead through the doorway and up to the back wall.
/// `None` means the way is clear. Callers skip this for a goal inside.
pub fn detour(p: Vec3, dir: Vec2) -> Option<Vec2> {
    if (p.y - GROUND).abs() > 4. {
        return None;
    }
    let at = vec2(p.x, p.z);
    let (c, d) = HOMES.into_iter().map(|n| (centre(n), centre(n).distance(at))).min_by(|a, b| a.1.total_cmp(&b.1))?;
    let front = (by(0) - c).normalize();
    let (ahead, side) = ((at - c).dot(front), (at - c).perp_dot(front));
    if d < 2.4 || ahead > 0. && ahead < 3.2 && side.abs() < 1. {
        // Between the beds first, then out by the door.
        let along = if side.abs() > 0.4 && ahead < 1.6 { ahead.clamp(0., 1.2) } else { 3.8 };
        return Some((c + front * along - at).normalize_or_zero());
    }
    // Pass at 3.4 m. Only a home close ahead matters.
    let (to, dir) = (c - at, dir.normalize_or_zero());
    if d > 7. || to.dot(dir) <= 0. || to.perp_dot(dir).abs() >= 3.4 {
        return None;
    }
    let turn = (3.4 / d).min(1.).asin() * if to.perp_dot(dir) >= 0. { 1. } else { -1. };
    Some(Vec2::from_angle(turn).rotate(to / d))
}
/// Is this spot inside one of the open homes?
pub fn indoors(p: Vec3) -> bool {
    (p.y - GROUND).abs() < 4. && HOMES.into_iter().any(|n| centre(n).distance(vec2(p.x, p.z)) < 2.4)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, knapp, steg};
    use crate::varld::Varld;

    fn scene(world: &Varld) -> Omgivning<'_> {
        Omgivning {
            varld: world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        }
    }

    #[test]
    fn every_place_has_floor_and_room_for_a_body() {
        let world = Varld::ny();
        let o = scene(&world);
        let mut places = vec![Place::Stove(KITCHEN)];
        places.extend(HOMES.into_iter().flat_map(|n| [Place::Bed(n, 0), Place::Bed(n, 1)]));
        places.extend(STATIONS[..8].iter().map(|&s| Place::Work(s)));
        places.extend((0..12).map(Place::Meal));
        places.extend([Place::Talk(0), Place::Talk(1), Place::Post(0), Place::Post(1)]);
        for place in places {
            let (p, _) = spot(place);
            let mut near = vec![];
            o.hinder(p, 2., &mut near);
            let (floor, _, _) = o.stod(p, &near);
            assert!((floor - p.y).abs() < 0.03, "{place:?} floor {floor} at {p}");
            for h in &near {
                let solid = p.y < h.y1 - 0.5 && p.y + MANNISKA.h > h.y0;
                assert!(!solid || h.avst(p.x, p.z).0 >= MANNISKA.r, "{place:?} inside {h:?}");
            }
        }
    }

    #[test]
    fn a_player_can_walk_in_and_reach_the_stove_and_a_bed() {
        let world = Varld::ny();
        let o = scene(&world);
        for n in HOMES {
            for goal in [vec2(0., -0.7), FOOT, FOOT * vec2(-1., 1.)] {
                let q = inside(n, vec2(0., 5.));
                let mut k = Kropp {
                    pos: vec3(q.x, GROUND, q.y),
                    ork: 100.,
                    ..Default::default()
                };
                for mark in [vec2(0., 1.2), goal] {
                    let m = inside(n, mark);
                    for _ in 0..240 {
                        let d = m - vec2(k.pos.x, k.pos.z);
                        let before = k.pos;
                        let ind = Indata {
                            dir: (d * 4.).clamp_length_max(1.),
                            knappar: knapp::WALK,
                            ..Default::default()
                        };
                        steg(&mut k, &MANNISKA, &ind, &o, false, crate::DT);
                        assert!(k.pos.distance(before) < 0.147, "home {n} jumped at {before}");
                    }
                    assert!(vec2(k.pos.x, k.pos.z).distance(m) < 0.1, "home {n} {mark} at {}", k.pos);
                    assert_eq!(k.lage, Lage::Mark);
                }
            }
        }
    }

    #[test]
    fn walls_stop_sight_and_the_doorway_admits_it() {
        let world = Varld::ny();
        let o = scene(&world);
        for n in HOMES {
            let at = |p: Vec2| {
                let q = inside(n, p);
                vec3(q.x, GROUND + 1.5, q.y)
            };
            assert!(o.fri_sikt(at(vec2(0., 0.)), at(vec2(0., 5.))));
            assert!(!o.fri_sikt(at(vec2(0., 0.)), at(vec2(5., 0.))));
            assert!(!o.fri_sikt(at(vec2(0., 0.)), at(vec2(0., -5.))));
        }
    }

    #[test]
    fn existing_objects_keep_their_numbers() {
        let world = Varld::ny();
        let c = by(0);
        let mut ring = vec![];
        world.objekt_nara(vec3(c.x, GROUND, c.y), 60., |o| {
            if o.id.wrapping_sub(RING) < 9 {
                let q = vec2(o.pos.x, o.pos.z);
                assert!(q.distance(centre(o.id - RING)) < 0.01);
                ring.push((o.id - RING, o.sort));
            }
        });
        ring.sort_by_key(|o| o.0);
        assert_eq!(ring.len(), 9);
        assert_eq!((ring[0].1, ring[4].1), (Objekt::Smedja, Objekt::Stall));
        for n in HOMES {
            assert_eq!(ring[n as usize], (n, Objekt::Hydda));
        }
    }
}
