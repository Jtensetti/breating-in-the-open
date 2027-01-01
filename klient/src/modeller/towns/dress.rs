//! What people hang up: dado, shelves, tools, cloth and lamps. Everything here
//! is thin, starts above the furniture and hangs on a real pier of wall, so it
//! needs no collision and leaves the residents' paths alone.
use super::*;
use karna::varld::towns::{RoomUse, room_use};

const WALL: f32 = 0.26;
/// Half width of the pier one thing needs, and how far it may reach out.
const HALF: f32 = 0.46;
const REACH: f32 = 0.3;

struct Solid {
    lo: Vec3,
    hi: Vec3,
    tag: Tag,
}
impl Solid {
    fn meets(&self, lo: Vec3, hi: Vec3) -> bool {
        self.lo.cmplt(hi).all() && self.hi.cmpgt(lo).all()
    }
}

#[derive(Clone, Copy)]
enum Thing {
    Shelf,
    Tools,
    Cloth,
    Picture,
    Herbs,
    Pegs,
    Banner,
}

fn things(h: &Building, floor: u8) -> &'static [Thing] {
    use Thing::*;
    // A hall on the newer survey is a workplace and follows its trade.
    let leased = h.seed >= 3_400_000_000;
    if matches!(h.kind, Use::Palace | Use::Castle | Use::Hall | Use::Tower) && floor == 0 && !leased
    {
        return &[Banner, Banner, Picture];
    }
    let home = &[Shelf, Picture, Cloth, Herbs, Pegs];
    if h.kind == Use::Forge {
        return &[Tools, Shelf, Pegs];
    }
    if h.kind == Use::Inn || !leased && h.kind != Use::Shop {
        return home;
    }
    match room_use(h, floor) {
        RoomUse::Home => home,
        RoomUse::Dormitory => &[Pegs, Cloth, Picture],
        RoomUse::Barracks => &[Pegs, Tools, Cloth],
        RoomUse::School => &[Picture, Shelf, Pegs],
        RoomUse::Watch => &[Tools, Banner, Pegs],
        RoomUse::Kitchen => &[Herbs, Shelf, Herbs],
        RoomUse::SongHouse => &[Banner, Cloth, Picture],
        RoomUse::WakeHouse => &[Banner, Banner, Shelf],
        RoomUse::Smithy | RoomUse::Cooperage | RoomUse::NetLoft => &[Tools, Tools, Pegs, Shelf],
        RoomUse::Laundry | RoomUse::WoolHouse => &[Cloth, Cloth, Pegs, Shelf],
        RoomUse::Archive | RoomUse::CountingHouse => &[Picture, Shelf, Picture],
        RoomUse::Bakery | RoomUse::Dairy => &[Shelf, Herbs, Shelf, Pegs],
        RoomUse::SeedStore | RoomUse::CiderPress | RoomUse::Market => &[Herbs, Shelf, Tools],
    }
}

fn hash(seed: u32, floor: u8, wall: usize, slot: i32) -> u32 {
    let q =
        seed ^ (floor as u32) << 20 ^ (wall as u32) << 24 ^ (slot as u32).wrapping_mul(0x85eb_ca6b);
    let q = (q ^ q >> 15).wrapping_mul(0x2c1b_3c6d);
    q ^ q >> 13
}

/// The houses that are lived in from wall to wall.
fn dressed(h: &Building) -> bool {
    !matches!(
        h.kind,
        Use::Ruin | Use::Monument | Use::Dungeon | Use::Barn | Use::Stable | Use::Tent
    )
}

/// Where the cord of a storey's lamp meets the ceiling, in the house's own
/// measure. The forge and the inn hang their own.
fn hook(h: &Building, floor: u8, solids: &[Solid]) -> Option<Vec3> {
    let at = Y * (floor as f32 * STOREY + STOREY - 0.2);
    let (lo, hi) = (at - vec3(0.5, 1.2, 0.5), at + vec3(0.5, -0.1, 0.5));
    let free = !solids.iter().any(|s| s.meets(lo, hi));
    (!matches!(h.kind, Use::Forge | Use::Inn) && free).then_some(at)
}

/// The glass of that lamp in the world, for the light it throws.
pub(crate) fn lamplight(h: &Building, floor: u8) -> Option<Vec3> {
    if !dressed(h) || floor >= h.floors {
        return None;
    }
    hook(h, floor, &solids(h)).map(|at| h.world(at - Y * 0.9))
}

fn solids(h: &Building) -> Vec<Solid> {
    let mut solids = vec![];
    parts(h, |p| {
        let half = if p.yaw.sin().abs() > 0.7 {
            vec3(p.half.z, p.half.y, p.half.x)
        } else {
            p.half
        };
        solids.push(Solid {
            lo: p.centre - half,
            hi: p.centre + half,
            tag: p.tag,
        });
    });
    solids
}

pub fn draw(b: &mut B, h: &Building) {
    if !dressed(h) {
        return;
    }
    let solids = solids(h);
    let mut p = paints(h);
    ports::paint(h, &mut p);
    let ton = std::mem::replace(&mut b.ton, 0.034);
    for floor in 0..h.floors {
        let y = floor as f32 * STOREY;
        let choice = things(h, floor);
        for (wall, (inward, face, span)) in [
            (Z, h.hz, h.hx),
            (-Z, h.hz, h.hx),
            (X, h.hx, h.hz),
            (-X, h.hx, h.hz),
        ]
        .into_iter()
        .enumerate()
        {
            let at =
                M4::flytt(inward * (WALL - face) + Y * y).mul(&M4::ry(inward.x.atan2(inward.z)));
            let span = span - WALL;
            // Bounds in the frame of the house, whichever way the wall runs.
            let bounds = |lo: Vec3, hi: Vec3| {
                let (a, b) = (at.p(lo), at.p(hi));
                (a.min(b), a.max(b))
            };
            let backed = |t: f32, v: f32| {
                let q = at.p(vec3(t, v, -WALL * 0.5));
                solids
                    .iter()
                    .any(|s| s.tag == Tag::Wall && s.lo.cmple(q).all() && s.hi.cmpge(q).all())
            };
            let n = (span / (HALF + 0.12)).floor() as i32;
            for slot in 0..n {
                let t = ((2 * slot + 1) as f32 / n as f32 - 1.) * span;
                let (lo, hi) = bounds(vec3(t - HALF, 1.0, 0.02), vec3(t + HALF, 2.55, REACH));
                let (under, over) = bounds(vec3(t - HALF, 0.05, 0.02), vec3(t + HALF, 3.1, 0.9));
                let clear = solids.iter().all(|s| match s.tag {
                    Tag::Step | Tag::Rail | Tag::Hearth | Tag::Forge => !s.meets(under, over),
                    _ => !s.meets(lo, hi),
                });
                if !clear
                    || ![-HALF, 0., HALF]
                        .iter()
                        .all(|d| [1.1, 1.8, 2.45].iter().all(|v| backed(t + d, *v)))
                {
                    continue;
                }
                let q = hash(h.seed, floor, wall, slot);
                if q % 7 < 2 {
                    continue;
                }
                let thing = choice[(q >> 8) as usize % choice.len()];
                b.med(at.mul(&M4::flytt(X * t)), |b| hang(b, &p, thing, q >> 12));
            }
            // A painted dado with a rail, where no door or low sill breaks it.
            let (lo, hi) = bounds(vec3(-span, 0.1, -WALL), vec3(span, 0.93, -0.01));
            if !solids
                .iter()
                .any(|s| matches!(s.tag, Tag::Door | Tag::Window) && s.meets(lo, hi))
                && backed(0., 0.5)
            {
                b.med(at, |b| {
                    b.f(mix(p.lime, p.dye, 120));
                    let z = Z * 0.012;
                    b.fyr(
                        z - X * span,
                        z + X * span,
                        z + X * span + Y * 0.86,
                        z - X * span + Y * 0.86,
                    );
                    b.f(p.beam).lada(Y * 0.89, span, 0.035, 0.03);
                });
            }
        }
        if let Some(lamp) = hook(h, floor, &solids) {
            furnishings::pendant(b, &p, lamp);
        }
    }
    b.ton = ton;
}

/// A block against the wall. Its back is never seen, so it is not built.
fn block(b: &mut B, m: Vec3, x: f32, y: f32, z: f32) {
    let q = |i: f32, j: f32, k: f32| m + vec3(x * i, y * j, z * k);
    b.fyr(
        q(-1., -1., 1.),
        q(1., -1., 1.),
        q(1., 1., 1.),
        q(-1., 1., 1.),
    );
    b.fyr(
        q(-1., 1., 1.),
        q(1., 1., 1.),
        q(1., 1., -1.),
        q(-1., 1., -1.),
    );
    b.fyr(
        q(1., -1., 1.),
        q(1., -1., -1.),
        q(1., 1., -1.),
        q(1., 1., 1.),
    );
    b.fyr(
        q(-1., -1., -1.),
        q(-1., -1., 1.),
        q(-1., 1., 1.),
        q(-1., 1., -1.),
    );
}

/// Origin on the wall at floor level, +Z into the room.
fn hang(b: &mut B, p: &Pigment, thing: Thing, q: u32) {
    let dye = [p.dye, p.trim, 0x3f6970, 0x75394a][q as usize & 3];
    match thing {
        Thing::Shelf => {
            let y = 1.52;
            block(b.f(p.board), Y * y + Z * 0.13, 0.44, 0.022, 0.13);
            for s in [-0.32, 0.32] {
                block(b.f(p.beam), vec3(s, y - 0.1, 0.07), 0.025, 0.09, 0.07);
            }
            for i in 0..4 {
                let k = q.rotate_right(i * 5);
                if k & 7 == 0 {
                    continue;
                }
                let at = vec3(i as f32 * 0.22 - 0.33, y + 0.022, 0.12);
                let tall = 0.13 + (k & 3) as f32 * 0.05;
                b.f([p.dye, LINEN, 0x8e613b, p.trim][(k >> 3) as usize & 3])
                    .kon(at, 0.075, 0.055, tall, 5);
            }
        }
        Thing::Tools => {
            block(b.f(p.beam), vec3(0., 1.95, 0.03), 0.44, 0.045, 0.03);
            for i in 0..3 {
                let x = i as f32 * 0.29 - 0.29;
                let long = 0.45 + (q >> (i * 3) & 3) as f32 * 0.08;
                block(
                    b.f(p.board),
                    vec3(x, 1.9 - long * 0.5, 0.085),
                    0.022,
                    long * 0.5,
                    0.02,
                );
                b.f(IRON);
                match q >> (i * 2) & 3 {
                    0 => block(b, vec3(x, 1.86, 0.09), 0.1, 0.045, 0.035),
                    1 => block(b, vec3(x, 1.8 - long, 0.085), 0.07, 0.11, 0.012),
                    _ => block(b, vec3(x + 0.04, 1.78 - long, 0.085), 0.035, 0.15, 0.01),
                };
            }
        }
        Thing::Cloth | Thing::Banner => {
            let banner = matches!(thing, Thing::Banner);
            let (w, top, low) = if banner {
                (0.36, 2.5, 1.1)
            } else {
                (0.42, 2.2, 1.25)
            };
            block(b.f(p.beam), vec3(0., top, 0.05), w + 0.05, 0.025, 0.025);
            let (a, z) = (X * w, Z * 0.045);
            b.f(dye).mask(VAV).fyr(
                z - a + Y * low,
                z + a + Y * low,
                z + a + Y * top,
                z - a + Y * top,
            );
            let band = Y * (top - low) * 0.12;
            for v in [low + 0.12, top - 0.3] {
                let m = z + Z * 0.006 + Y * v;
                b.f(if dye == p.trim { p.dye } else { p.trim })
                    .mask(VAV)
                    .fyr(m - a, m + a, m + a + band * 0.5, m - a + band * 0.5);
            }
            if banner {
                b.f(dye)
                    .mask(VAV)
                    .tri(z - a + Y * low, z + Y * (low - 0.22), z + a + Y * low);
                let m = z + Z * 0.012 + Y * 1.8;
                b.f(p.trim)
                    .mask(VAV)
                    .fyr(m - X * 0.17, m - Y * 0.24, m + X * 0.17, m + Y * 0.24);
            }
        }
        Thing::Picture => {
            let (w, t) = (
                0.24 + (q & 3) as f32 * 0.05,
                0.2 + (q >> 2 & 3) as f32 * 0.05,
            );
            let m = vec3(0., 1.75, 0.02);
            block(b.f(p.beam), m, w + 0.045, t + 0.045, 0.02);
            // A plain landscape: sky, a far ridge and the ground in front.
            let sheet = |b: &mut B, z: f32, lo: f32, hi: f32, c: u32| {
                let m = m + Z * z;
                b.f(c).fyr(
                    m - X * w + Y * lo,
                    m + X * w + Y * lo,
                    m + X * w + Y * hi,
                    m - X * w + Y * hi,
                );
            };
            sheet(
                b,
                0.022,
                -t,
                t,
                [0x9fc4c9, 0xe8b27a, LINEN][(q >> 4) as usize % 3],
            );
            sheet(
                b,
                0.027,
                -t,
                -t * 0.35,
                [0x5d7a4b, 0xb98d52, 0x3f6970][(q >> 6) as usize % 3],
            );
            let ridge = m + Z * 0.025 - Y * t * 0.35;
            b.f(0x6d6f80).tri(
                ridge - X * w * 0.7,
                ridge + X * w * 0.5,
                ridge + Y * t * 0.8 - X * w * 0.1,
            );
        }
        Thing::Herbs => {
            block(b.f(p.board), vec3(0., 2.35, 0.08), 0.44, 0.02, 0.02);
            for i in 0..4 {
                let k = q.rotate_right(i * 4);
                let at = vec3(i as f32 * 0.23 - 0.345, 2.33, 0.08);
                let long = 0.28 + (k & 3) as f32 * 0.05;
                b.f([0x6f7d44, 0x9a7b3f, 0x7c5a72, 0x51704e][(k >> 2) as usize & 3])
                    .kon(at - Y * long, 0.085, 0.02, long, 5);
            }
        }
        Thing::Pegs => {
            block(b.f(p.board), vec3(0., 1.85, 0.02), 0.44, 0.05, 0.02);
            for i in 0..3 {
                let x = i as f32 * 0.3 - 0.3;
                block(b.f(p.beam), vec3(x, 1.85, 0.075), 0.018, 0.018, 0.045);
                if q >> i & 1 == 0 {
                    b.f([p.dye, 0x6a7283, 0x7a5a42][i % 3]).mask(VAV).tapp(
                        vec3(x, 1.12, 0.1),
                        (0.13, 0.055),
                        (0.06, 0.04),
                        0.7,
                    );
                }
            }
        }
    }
}

#[test]
fn hangings_stay_on_the_wall_and_out_of_the_way() {
    let mut dressed = 0;
    let mut cost = [0; 2];
    let mut homes = 0;
    for h in karna::varld::towns::atlas()
        .flat_map(|t| &t.buildings)
        .step_by(7)
    {
        let mut b = B::ny();
        draw(&mut b, h);
        cost[0] += b.nat.p.len() / 3;
        cost[1] += 1;
        if matches!(h.kind, Use::House | Use::Shop) && h.front() == Front::Local {
            homes += 1;
            dressed += !b.nat.tom() as usize;
        }
        for v in &b.nat.p {
            assert!(
                v.is_finite() && v.x.abs() < h.hx && v.z.abs() < h.hz,
                "{h:?} {v:?}"
            );
            // Below head height nothing reaches further than a shelf.
            let level = v.y.rem_euclid(STOREY);
            let wall = (h.hx - WALL - v.x.abs()).min(h.hz - WALL - v.z.abs());
            assert!(level > 2.2 || wall < REACH, "{h:?} {v:?}");
        }
    }
    eprintln!("DRESS {} triangles a house", cost[0] / cost[1]);
    assert!(cost[0] / cost[1] < 1600);
    assert!(dressed * 10 > homes * 9, "{dressed} of {homes}");
}
