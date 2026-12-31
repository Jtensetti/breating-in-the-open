//! Privately added crossings. Each deed names two real elevations. The first
//! owner supplies the mesh and collision once, both owners cut an upper door.
use super::{Building, STOREY, all};
use crate::{Vec3, kemi::Mark, varld::Hinder, vec3};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Crossing {
    Rescue,
    Storm,
    Saddler,
    Seeds,
    Kiln,
    Conduit,
    Keel,
    Tide,
    Relays,
    Scales,
    Brine,
}
use Crossing::*;

struct Deed {
    owner: u32,
    other: u32,
    level: u8,
    kind: Crossing,
    width: f32,
}
const fn join(owner: u32, other: u32, level: u8, kind: Crossing, width: f32) -> Deed {
    Deed {
        owner,
        other,
        level,
        kind,
        width,
    }
}

// Width between the outside faces. Plot widths and opposite door centres
// differ even on the two sides of one street. Check both landings on foot.
const DEEDS: &[Deed] = &[
    join(3_000_000_281, 3_000_001_218, 2, Rescue, 4.65),
    join(3_000_020_185, 3_000_021_125, 2, Storm, 4.12),
    join(3_001_010_076, 3_001_011_044, 2, Saddler, 3.91),
    join(3_001_020_600, 3_001_021_621, 2, Seeds, 3.06),
    join(3_102_000_509, 3_102_001_664, 3, Kiln, 4.14),
    join(3_102_010_155, 3_102_011_131, 2, Conduit, 3.78),
    join(3_003_000_106, 3_003_001_102, 2, Keel, 4.41),
    join(3_003_000_374, 3_003_001_365, 2, Tide, 3.70),
    join(3_109_000_163, 3_109_001_187, 2, Relays, 3.48),
    join(3_109_020_267, 3_109_021_287, 3, Scales, 3.26),
    join(3_013_010_335, 3_013_011_426, 2, Brine, 4.32),
];

pub fn door(b: &Building, level: u8) -> bool {
    level >= 2
        && (3_000_000_000..3_200_000_000).contains(&b.seed)
        && DEEDS
            .iter()
            .any(|d| level == d.level && (d.owner == b.seed || d.other == b.seed))
}

#[derive(Clone, Copy, Debug)]
pub struct Span {
    pub kind: Crossing,
    /// Midpoint at walking height in the first owner's frame.
    pub at: Vec3,
    pub half_width: f32,
    pub half_run: f32,
}

pub fn span(b: &Building) -> Option<Span> {
    if !(3_000_000_000..3_200_000_000).contains(&b.seed) {
        return None;
    }
    let deed = DEEDS.iter().find(|d| d.owner == b.seed)?;
    let port = ((deed.owner % 100_000_000) / 1_000_000) as usize;
    let other = all()[port]
        .buildings
        .iter()
        .find(|row| row.seed == deed.other)?;
    let a = vec3(0., STOREY * deed.level as f32, b.hz);
    let z = b.local(other.world(a.with_z(other.hz)));
    Some(Span {
        kind: deed.kind,
        at: a.lerp(z, 0.5),
        half_width: deed.width * 0.5,
        // Lap both sills by 5 cm, including at the Salt Ledge where a
        // single representable coordinate can be more than 3 cm away.
        half_run: (z.z - a.z) * 0.5 + 0.05,
    })
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Member {
    Deck,
    Joist,
    Cheek,
    Post,
    Cap,
    Roof,
}

impl Span {
    /// All structural members share the same bounds for host and client.
    /// Thin paint, rope, trim and hinges live only on the client.
    pub fn members(&self, mut emit: impl FnMut(Member, Vec3, Vec3)) {
        use Member::*;
        let (w, r) = (self.half_width, self.half_run);
        emit(Deck, vec3(0., -0.13, 0.), vec3(w, 0.13, r));
        let height = match self.kind {
            Storm | Kiln | Brine => 2.92,
            Rescue | Saddler | Relays | Keel => 2.68,
            _ => 0.,
        };
        for s in [-1., 1.] {
            let x = s * (w - 0.10);
            let windward = matches!(self.kind, Storm | Kiln) && s < 0.;
            let sill = if windward {
                height
            } else if self.kind == Keel {
                1.31
            } else {
                0.93
            };
            emit(Joist, vec3(s * (w - 0.21), -0.42, 0.), vec3(0.16, 0.16, r));
            emit(Cheek, vec3(x, sill * 0.5, 0.), vec3(0.10, sill * 0.5, r));
            // The one surviving storm shutter is still down on the lee side.
            if self.kind == Storm && !windward {
                let edge = r - 0.13;
                emit(
                    Cheek,
                    vec3(w + 0.036, 1.84, -edge * 0.51),
                    vec3(0.047, 0.74, edge * 0.42),
                );
            }
            if !windward {
                emit(Cap, vec3(x, sill + 0.07, 0.), vec3(0.136, 0.07, r));
            }
            if height > 0. && !windward {
                let bays = match self.kind {
                    Brine => 5,
                    Rescue | Relays => 3,
                    _ => 2,
                };
                for i in 0..=bays {
                    let z = (r - 0.17) * (2. * i as f32 / bays as f32 - 1.);
                    let y = (height + sill) * 0.5;
                    emit(Post, vec3(x, y, z), vec3(0.099, height - y, 0.109));
                }
            }
        }
        if height > 0. {
            emit(Roof, vec3(0., height + 0.10, 0.), vec3(w + 0.135, 0.10, r));
        }
    }

    fn material(&self, part: Member) -> Mark {
        match (self.kind, part) {
            (Kiln | Brine, Member::Cheek | Member::Deck) => Mark::Sten,
            (Relays | Scales | Conduit, _) | (Kiln, _) => Mark::Mineral,
            _ => Mark::Tra,
        }
    }
}

pub(super) fn solids(b: &Building, out: &mut Vec<Hinder>) {
    let Some(s) = span(b) else { return };
    s.members(|part, local, d| {
        let c = b.world(s.at + local);
        let mut h = Hinder::lada(c.x, c.z, d.x, d.z, -b.yaw, c.y - d.y, c.y + d.y);
        h.surface = s.material(part);
        h.klattra = matches!(part, Member::Post | Member::Joist | Member::Cheek);
        out.push(h);
    });
}
#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        DT,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::{
            Varld,
            towns::{obstacles, restore, stair},
        },
        vec2,
    };

    fn walk(env: &Omgivning<'_>, owner: u32, route: &[Vec3]) {
        let mut body = Kropp {
            pos: route[0],
            ork: MANNISKA.maxork,
            ..Default::default()
        };
        for &dest in route.iter().skip(1).chain(route.iter().rev().skip(1)) {
            let ticks = ((3. + body.pos.distance(dest) * 2. / MANNISKA.ga) / DT).ceil() as usize;
            for _ in 0..ticks {
                let d = dest - body.pos;
                if d.with_y(0.).length() < 0.15 {
                    break;
                }
                let input = Indata {
                    dir: vec2(d.x, d.z).normalize(),
                    ..Default::default()
                };
                steg(&mut body, &MANNISKA, &input, env, false, DT);
                assert!(
                    !matches!(body.lage, Lage::Klattra | Lage::Sim),
                    "{owner} at {:?}",
                    body.pos
                );
            }
            assert!(
                body.pos.distance(dest) < 0.32,
                "{owner}, blocked at {:?} towards {dest:?}",
                body.pos
            );
        }
    }

    fn from_floor(b: &Building, level: u8) -> Vec<Vec3> {
        let mut path = vec![b.pos];
        let (start, end) = stair(b);
        for i in 0..level {
            let floor = Vec3::Y * (i as f32 * STOREY);
            for p in [
                start.with_x(0.),
                start,
                end,
                end.with_x(0.),
                Vec3::Y * STOREY,
            ] {
                path.push(b.world(p + floor));
            }
        }
        path.push(b.world(vec3(0., level as f32 * STOREY, b.hz - 0.60)));
        path
    }

    #[test]
    fn through_both_staircases_and_along_the_lane_below() {
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut seen = std::collections::BTreeSet::new();
        for d in DEEDS {
            let find = |seed| {
                all()
                    .iter()
                    .flat_map(|t| &t.buildings)
                    .find(|b| b.seed == seed)
                    .unwrap()
            };
            let a = find(d.owner);
            let b = find(d.other);
            assert!(seen.insert(a.seed) && seen.insert(b.seed));
            for h in [a, b] {
                assert!(door(h, d.level) && h.floors > d.level);
            }
            let s = span(a).unwrap();
            assert!(span(b).is_none());
            assert!(s.at.z + s.half_run < a.hz + 5.65);
            let centre = a.world(s.at);
            assert_eq!(restore(centre), centre);
            let mut path = from_floor(a, d.level);
            path.push(centre);
            path.extend(from_floor(b, d.level).into_iter().rev());
            walk(&env, d.owner, &path);

            let street = |x| {
                let p = a.world(s.at + Vec3::X * x);
                p.with_y(env.mark(p))
            };
            let mut obstacles_here = Vec::new();
            for i in -4..=4 {
                let at = a.world(s.at + Vec3::Z * (s.half_run - 0.25) * i as f32 / 4.);
                obstacles_here.clear();
                obstacles(at, 0.35, &mut obstacles_here);
                let deck = obstacles_here
                    .iter()
                    .find(|h| (h.y1 - centre.y).abs() < 0.01 && h.avst(at.x, at.z).0 < 0.);
                assert!(deck.is_some(), "invalid deck at {at:?} for {s:?}");
                assert!(
                    centre.y - 0.58 - env.mark(at) > 5.,
                    "insufficient clearance at {at:?}"
                );
            }
            walk(&env, d.owner, &[street(-4.), street(0.), street(4.)]);
        }
        println!(
            "{} stair-to-stair round trips and {} lane round trips",
            DEEDS.len(),
            DEEDS.len()
        );
    }
}
