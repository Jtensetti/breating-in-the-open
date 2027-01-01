//! A door serves all the landings above it. Each domestic landing has its
//! own hearth and table, with a clear passage past them to the next stair.
//! Beds and work places are issued only as part of the carpenter's plan.
use super::*;

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
pub enum StationKind {
    Bed,
    Work,
    /// The visitor's position on the public side of a counter.
    Service,
    /// A pupil's place in a school.
    Seat,
}

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
pub enum RoomUse {
    Home,
    Bakery,
    Laundry,
    Smithy,
    NetLoft,
    CountingHouse,
    Archive,
    Market,
    Cooperage,
    Dairy,
    SeedStore,
    CiderPress,
    WoolHouse,
    School,
    Watch,
    Kitchen,
    SongHouse,
    /// Where a street reads out the names of its dead.
    WakeHouse,
    Dormitory,
    Barracks,
}
impl RoomUse {
    /// Somebody has a bed here, whether or not they are family.
    pub fn sleeps(self) -> bool {
        matches!(self, RoomUse::Home | RoomUse::Dormitory | RoomUse::Barracks)
    }
    /// A house for the whole street.
    pub fn serves(self) -> bool {
        use RoomUse::*;
        matches!(self, School | Watch | Kitchen | SongHouse | WakeHouse)
    }
}
/// A tall hall with one trade on every floor.
pub fn works(b: &Building) -> bool {
    b.kind == Use::Hall && b.floors > 2 && matches!(calling(b), 5 | 6)
}
fn calling(b: &Building) -> u32 {
    (b.seed.wrapping_mul(0x9e37_79b9) >> 11) % 24
}

/// Address by (building seed, floor, slot). Both positions are local.
/// Approach from the floor centre along Z, then walk across to stand.
/// A reservation covers one person. Counter staff and visitors use
/// distinct slots on opposite faces of the same piece of furniture.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Station {
    pub floor: u8,
    pub slot: u8,
    pub room: RoomUse,
    pub kind: StationKind,
    pub stand: Vec3,
    pub fixture: Part,
}

pub(super) fn applies(b: &Building) -> bool {
    (3_400_000_000..4_000_000_000).contains(&b.seed)
        && matches!(b.kind, Use::House | Use::Shop | Use::Hall)
}

/// Enumerate the new leases without constructing walls, roofs or a global
/// furniture list. Older addresses remain outside this register.
pub fn stations(b: &Building, mut emit: impl FnMut(Station)) {
    if applies(b) {
        for level in 0..b.floors {
            layout(b, level, &mut |_| {}, &mut emit);
        }
    }
}

/// The furniture of one floor, for whoever lives or works there.
pub fn fittings(b: &Building, floor: u8, mut emit: impl FnMut(Part)) {
    if applies(b) {
        layout(b, floor, &mut emit, &mut |_| {});
    }
}

/// The activity visible from an open window on a new lease.
pub fn room_use(b: &Building, floor: u8) -> RoomUse {
    use RoomUse::*;
    if b.kind == Use::House || b.kind == Use::Shop && floor > 0 {
        return Home;
    }
    if b.kind == Use::Hall {
        // A few halls serve the street before they serve a trade.
        let (ground, above) = match calling(b) {
            0 => (School, Some(Dormitory)),
            1 => (Watch, Some(Barracks)),
            2 => (Kitchen, None),
            3 => (SongHouse, None),
            4 => (WakeHouse, None),
            _ => (Home, None),
        };
        if floor == 0 && ground != Home {
            return ground;
        }
        if let Some(above) = above.filter(|_| floor == 1) {
            return above;
        }
    }
    let floor = if works(b) { 0 } else { floor };
    // A ground-floor trade tends to reflect the local harvest. The upper
    // rooms of a hall handle drying, packing, accounts and records.
    let index = b.seed.wrapping_mul(0x9e37_79b9).rotate_left(7);
    if floor > 0 {
        return [CountingHouse, Archive, NetLoft, Cooperage, Market]
            [(index.wrapping_add(floor as u32) % 5) as usize];
    }
    if matches!(b.seed / 100_000_000, 35 | 38) {
        // Field work comes in from the back. A stepped croft in the
        // cold keeps fleece where a timber stead would press windfalls.
        let rural = match b.style {
            Style::Frost | Style::Slate => [WoolHouse, Dairy, SeedStore, Bakery],
            Style::Timber | Style::Salt => [CiderPress, Dairy, SeedStore, Cooperage],
            Style::Ochre | Style::Sail => [WoolHouse, Market, SeedStore, Dairy],
            Style::Cinder | Style::Vault => [SeedStore, Bakery, WoolHouse, CiderPress],
        };
        return rural[(index & 3) as usize];
    }
    let local = match b.style {
        Style::Frost | Style::Slate => [Smithy, Bakery, Cooperage],
        Style::Salt | Style::Sail => [NetLoft, Laundry, Market],
        Style::Ochre => [Market, Bakery, CountingHouse],
        Style::Timber => [Cooperage, Bakery, Market],
        Style::Cinder => [Laundry, Smithy, Bakery],
        Style::Vault => [Archive, Smithy, CountingHouse],
    };
    [local[0], local[1], local[2], CountingHouse, Laundry, Market][(index % 6) as usize]
}

pub(super) fn layout(
    b: &Building,
    floor: u8,
    emit: &mut dyn FnMut(Part),
    station: &mut dyn FnMut(Station),
) {
    use StationKind::{Service, Work};
    use Tag::*;
    let x = b.hx - WALL;
    let z = b.hz - WALL;
    let y = floor as f32 * STOREY;
    let s = -side(b);
    let room = room_use(b, floor);
    let mut place = |tag, u, v, half: Vec3, yaw, lift| {
        let p = Part {
            tag,
            centre: vec3(u, y + half.y + lift, v),
            half,
            yaw,
            solid: true,
        };
        emit(p);
        p
    };

    let mut reserve = |slot, kind, u, v, fixture| {
        station(Station {
            floor,
            slot,
            kind,
            room,
            stand: vec3(u, y, v),
            fixture,
        });
    };
    // Two end bays share a long wall opposite the stair. In a single
    // storey cottage both sleeping bays face the garden behind the hearth.
    let cottage = b.floors == 1;
    let edge = if cottage { x } else { x - width(b) - 0.10 };
    if room.sleeps() {
        let salt = b.seed.wrapping_mul(0x85eb_ca6b) ^ (floor as u32).wrapping_mul(0xc2b2_ae35);
        let count = [3u8, 4, 4, 5, 5, 5, 6, 6, 6, 6][(salt.rotate_left(13) % 10) as usize];
        let count = if room == RoomUse::Home { count } else { 6 };
        let first = (count + (salt & 1) as u8) / 2;
        for (start, beds, sign, end) in [
            (0, first, s, -1.),
            (
                first,
                count - first,
                if cottage { -s } else { s },
                if cottage { -1. } else { 1. },
            ),
        ] {
            let pitch = ((x - 1.50) / 3.).min(1.65);
            for j in 0..beds {
                let u = sign * (x - 0.74 - j as f32 * pitch);
                let v = end * (z - 1.24);
                let bed = place(
                    Bed,
                    u,
                    v,
                    vec3(0.52, 0.24, 1.05),
                    if end < 0. { 0. } else { PI },
                    0.,
                );
                reserve(start + j, StationKind::Bed, u, v - end * 1.58, bed);
            }
            // In a small family the empty end bay becomes a linen press.
            if beds < 3 {
                let u = sign * (x - 0.74 - beds as f32 * pitch);
                place(Crate, u, end * (z - 0.84), vec3(0.46, 0.35, 0.51), 0., 0.);
            }
            // The doorless return leaves room to approach the beds from
            // the gallery. The opening alternates between a short screen
            // and a long wall, keeping the table visible from some rooms.
            let gap = if salt.rotate_left(start as u32) & 8 == 0 {
                1.18
            } else {
                x * 0.53
            };
            let half = vec3((x - gap) * 0.5, (STOREY - SLAB) * 0.5, 0.09);
            place(Wall, sign * (gap + half.x), end * (z - 3.80), half, 0., 0.);
        }
        let v = if cottage { z * 0.38 } else { 0. };
        let u = s * (x * 0.57);
        let half = if salt & 32 == 0 {
            vec3(1.12, 0.39, 0.49)
        } else {
            vec3(0.76, 0.39, 0.58)
        };
        place(Table, u, v, half, 0., 0.);
        for end in [-1., 1.] {
            place(Bench, u, v + end * 1.08, vec3(half.x, 0.23, 0.21), 0., 0.);
        }
        place(
            Hearth,
            -s * (edge - 0.86),
            v,
            vec3(0.81, 0.55, 0.65),
            s * FRAC_PI_2,
            0.,
        );
        if cottage {
            place(
                Trough,
                -s * (edge - 0.78),
                -0.43,
                vec3(0.79, 0.33, 0.46),
                s * FRAC_PI_2,
                0.,
            );
        }
        return;
    }

    // Work in sequence from the receiving end towards the public counter.
    // The pair of stations across the aisle take the clean or finished goods.
    let tags = match room {
        RoomUse::Home | RoomUse::Dormitory | RoomUse::Barracks => unreachable!(),
        RoomUse::School => [Shelf, Bench, Bench, Bench, Table, Bench],
        RoomUse::Watch => [Crate, Shelf, Bench, Anvil, Table, Bench],
        RoomUse::Kitchen => [Crate, Hearth, Hearth, Trough, Table, Table],
        RoomUse::SongHouse => [Bench, Bench, Bench, Shelf, Bench, Bench],
        RoomUse::WakeHouse => [Shelf, Shelf, Bench, Shelf, Table, Bench],
        RoomUse::Bakery => [Crate, Table, Bench, Hearth, Table, Bench],
        RoomUse::Laundry => [Trough, Trough, Bench, Table, Bench, Crate],
        RoomUse::Smithy => [Forge, Anvil, Trough, Bench, Anvil, Bench],
        RoomUse::NetLoft => [Crate, Bench, Bench, Trough, Bench, Table],
        RoomUse::CountingHouse => [Table, Table, Table, Shelf, Table, Crate],
        RoomUse::Archive => [Shelf, Bench, Shelf, Table, Table, Table],
        RoomUse::Market => [Crate, Trough, Table, Crate, Bench, Table],
        RoomUse::Cooperage => [Bench, Anvil, Bench, Trough, Crate, Bench],
        RoomUse::Dairy => [Trough, Table, Hearth, Bench, Trough, Crate],
        RoomUse::SeedStore => [Crate, Crate, Bench, Shelf, Table, Crate],
        RoomUse::CiderPress => [Crate, Trough, Trough, Bench, Crate, Table],
        RoomUse::WoolHouse => [Trough, Bench, Bench, Crate, Trough, Bench],
    };
    let bench = if room == RoomUse::School { StationKind::Seat } else { Work };
    for (i, tag) in tags.into_iter().enumerate() {
        let (sign, bound, v) = if i < 4 {
            (s, x, z * (-0.80 + 0.30 * i as f32))
        } else {
            (-s, edge, if i == 4 { -1.46 } else { 1.46 })
        };
        let half = match tag {
            Forge => vec3(0.76, 0.65, 0.74),
            Anvil => vec3(0.62, 0.45, 0.37),
            Trough => vec3(0.71, 0.34, 0.42),
            Shelf => vec3(0.74, 0.88, 0.33),
            Crate => vec3(0.55, 0.39, 0.49),
            Hearth => vec3(0.74, 0.54, 0.62),
            Table => vec3(0.68, 0.39, 0.51),
            _ => vec3(0.72, 0.42, 0.39),
        };
        // Crofts and steads receive the harvest through a rear sorting
        // bay. Other workrooms keep the long run by the side windows.
        if i < 2 && matches!(b.seed / 100_000_000, 35 | 38) {
            let at = s * (x - 1.06 - i as f32 * 1.85);
            let front = -z + 1.66;
            let v = front - half.z;
            let fixture = place(tag, at, v, half, 0., 0.);
            reserve(i as u8, bench, at, front + 0.53, fixture);
            if i == 1 && room == RoomUse::CiderPress {
                // A screw descends between the two uprights. Keep the
                // press board raised above the collecting trough.
                for post in [at - 0.58, at + 0.58] {
                    place(Post, post, v, vec3(0.08, 0.66, 0.11), 0., 0.68);
                }
                place(Beam, at, v, vec3(0.71, 0.11, 0.13), 0., 2.00);
                place(Beam, at, v, vec3(0.09, 0.44, 0.09), 0., 1.12);
                place(Beam, at, v, vec3(0.47, 0.08, 0.30), 0., 0.96);
            }
            continue;
        }
        let u = sign * (bound - half.z - 0.17);
        let fixture = place(tag, u, v, half, -sign * FRAC_PI_2, 0.);
        reserve(i as u8, bench, u - sign * (half.z + 0.53), v, fixture);
    }
    if room.serves() {
        // What the house is for stands where everybody sees it from the door.
        place(Shelf, 0., -z + 0.34, vec3(1.25, 1.02, 0.22), 0., 0.);
    }
    let u = s * (x * 0.59);
    let v = z - 2.04;
    let tag = if floor == 0 { Counter } else { Table };
    let dispatch = place(
        tag,
        u,
        v,
        vec3(1.46, if floor == 0 { 0.52 } else { 0.39 }, 0.48),
        0.,
        0.,
    );
    for (i, at) in [(0, u - 0.73), (1, u + 0.73)] {
        reserve(6 + i, Work, at, v - 1.01, dispatch);
        if floor == 0 {
            reserve(8 + i, Service, at, v + 1.01, dispatch);
        }
    }
}

/// Test the full swept route against the actual solids. Each leg runs
/// along a local axis, so separating its interval from a fixture is exact.
#[cfg(test)]
pub(crate) fn check_stations(b: &Building) {
    use crate::kropp::MANNISKA;
    let mut solids = Vec::new();
    parts(b, |p| {
        if p.solid {
            let half = if p.yaw.sin().abs() > 0.99 {
                vec3(p.half.z, p.half.y, p.half.x)
            } else {
                p.half
            };
            solids.push((p, half));
        }
    });
    let mut places: Vec<Station> = Vec::new();
    stations(b, |s| {
        let v = s.stand;
        let y = s.floor as f32 * STOREY;
        let radius = MANNISKA.r + 0.06;
        assert_eq!(v.y, y);
        for prev in places.iter().filter(|p| p.floor == s.floor) {
            assert_ne!(s.slot, prev.slot);
            assert!(prev.stand.distance(v) > radius * 2., "{b:?} {s:?} {prev:?}");
        }
        let mut supported = false;
        let mut present = false;
        for &(part, half) in &solids {
            let c = part.centre;
            let near = |a: f32, d: f32| a.clamp(0_f32.min(d), 0_f32.max(d));
            let clearance = |u: f32, w: f32| {
                ((c.x - u).abs() - half.x)
                    .max(0.)
                    .hypot(((c.z - w).abs() - half.z).max(0.))
            };
            if part == s.fixture {
                assert!(clearance(v.x, v.z) <= 0.60, "{s:?}");
                present = true;
            }
            if (c.y + half.y - y).abs() < 0.01 && matches!(part.tag, Tag::Base | Tag::Floor) {
                // Both legs of the trip are contained in this single slab.
                supported |= c.x.abs().max((v.x - c.x).abs()) + radius <= half.x
                    && c.z.abs().max((v.z - c.z).abs()) + radius <= half.z;
            }
            if c.y + half.y <= y + 0.01 || c.y - half.y > y + MANNISKA.h {
                continue;
            }
            assert!(
                clearance(0., near(c.z, v.z)) >= radius && clearance(near(c.x, v.x), v.z) >= radius,
                "{b:?} blocked by {part:?} towards {s:?}"
            );
        }
        assert!(supported && present, "{b:?} {s:?}");
        places.push(s);
    });
    for floor in 0..b.floors {
        let count = |kind| {
            places
                .iter()
                .filter(|s| s.floor == floor && s.kind == kind)
                .count()
        };
        let room = room_use(b, floor);
        let domestic = room.sleeps();
        assert!(domestic || b.kind != Use::House && (floor == 0 || b.kind == Use::Hall));
        if domestic {
            assert!((3..=6).contains(&count(StationKind::Bed)));
        } else {
            assert_eq!(count(StationKind::Bed), 0);
        }
        let seats = if room == RoomUse::School { 6 } else { 0 };
        assert_eq!(count(StationKind::Seat), seats);
        assert_eq!(count(StationKind::Work), if domestic { 0 } else { 8 - seats });
        assert_eq!(
            count(StationKind::Service),
            if !domestic && floor == 0 { 2 } else { 0 }
        );
    }
}

#[test]
fn leases_have_distinct_approaches_at_both_ends_of_the_size_range() {
    use std::collections::BTreeSet;
    let mut rooms = BTreeSet::new();
    for seed in (3_400_000_000..3_400_000_064).chain(3_500_000_000..3_500_000_064) {
        let style = [
            Style::Slate,
            Style::Salt,
            Style::Ochre,
            Style::Cinder,
            Style::Timber,
            Style::Sail,
            Style::Frost,
            Style::Vault,
        ][seed as usize % 8];
        for kind in [Use::House, Use::Shop, Use::Hall] {
            for (hx, hz, floors) in [(5.2, 5.75, 1), (5.2, 5.75, 5), (7.2, 7.5, 3)] {
                let b = Building {
                    kind,
                    style,
                    seed,
                    pos: Vec3::ZERO,
                    yaw: 0.,
                    hx,
                    hz,
                    floors,
                    foundation: 0.75,
                    rise: 0.40,
                };
                check_stations(&b);
                stations(&b, |s| {
                    rooms.insert(s.room);
                });
            }
        }
    }
    assert_eq!(rooms.len(), 20);
}
