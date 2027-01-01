//! Passers-by in the older towns, whose houses have no register of beds. Like
//! the ambient wildlife they are drawn by every client from the same survey
//! and the same clock. They hold no work, goods or secrets and are not counted
//! as residents: those live in `neighbours.rs`.
use crate::critters::{Rng, climate, floor, water};
use karna::kropp::ground::rain;
use karna::varld::{LOCAL_HALF, Varld, towns};
use karna::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::f32::consts::{PI, TAU};
use std::sync::OnceLock;
use towns::{Building, Layer, Use};

const SIDE: f32 = 96.;
type Cell = (Layer, i32, i32);

fn cell(l: Layer, p: Vec3) -> Cell {
    (l, (p.x / SIDE).floor() as i32, (p.z / SIDE).floor() as i32)
}
#[derive(Default)]
struct Block {
    lanes: Vec<(Vec3, Vec3, f32, u32)>,
    houses: Vec<&'static Building>,
}
/// Lanes and front doors by block. The first call walks the older towns.
fn blocks() -> &'static HashMap<Cell, Block> {
    static MAP: OnceLock<HashMap<Cell, Block>> = OnceLock::new();
    MAP.get_or_init(|| {
        let mut map: HashMap<Cell, Block> = HashMap::new();
        let mut serial = 0;
        for t in towns::all() {
            for b in &t.buildings {
                map.entry(cell(t.layer, b.pos)).or_default().houses.push(b);
            }
            for &(a, b, w) in &t.lanes {
                // A long road belongs to every block it crosses, a stretch each.
                let n = (a.distance(b) / 70.).ceil().max(1.) as usize;
                for i in 0..n {
                    let (p, q) = (a.lerp(b, i as f32 / n as f32), a.lerp(b, (i + 1) as f32 / n as f32));
                    serial += 1;
                    map.entry(cell(t.layer, (p + q) * 0.5)).or_default().lanes.push((p, q, w, serial));
                }
            }
        }
        map
    })
}

/// What the client knows of one baked character.
#[derive(Clone, Copy)]
struct Model {
    region: usize,
    child: bool,
    pace: f32,
}
struct Person {
    id: u32,
    model: usize,
    a: Vec3,
    b: Vec3,
    /// Sideways room on the lane. Everyone keeps to the right.
    side: f32,
    speed: f32,
    rest: f32,
    phase: f32,
    face: f32,
    craft: bool,
    /// Fractions of the day out of doors.
    out: (f32, f32),
    now: Stance,
}
#[derive(Default)]
pub struct Streets {
    cast: Vec<Model>,
    by_region: [Vec<usize>; 4],
    cells: HashMap<Cell, Vec<Person>>,
    ready: Option<std::thread::JoinHandle<()>>,
    serial: u32,
}

/// Numbers per row handed to spel/skript/residents.gd. The last is the rain
/// that falls on them, or -1 under a roof.
pub const ROW: usize = 12;
/// The same row with the rise of the ground per metre east and south.
pub const FOOTED: usize = 14;
pub const IDLE: f32 = 0.;
pub const WALK: f32 = 1.;
pub const CRAFT: f32 = 2.;

/// Where a figure was drawn last. Turns and side steps ease in.
#[derive(Default, PartialEq)]
pub struct Stance(Option<(Vec3, f32)>);
impl Stance {
    pub fn ease(&mut self, mut goal: Vec3, mut face: f32, mut clip: f32, me: Option<Vec3>, dt: f32) -> (Vec3, f32, f32) {
        if let Some(me) = me {
            let away = (goal - me).with_y(0.);
            let gap = away.length();
            if (goal.y - me.y).abs() < 2. {
                if gap < 0.95 {
                    // Let the traveller through.
                    goal += away.normalize_or(Vec3::X) * (0.95 - gap);
                }
                if gap < 3. && clip != WALK {
                    face = (-away.x).atan2(-away.z);
                    clip = IDLE;
                }
            }
        }
        let (mut pos, mut yaw) = self.0.unwrap_or((goal, face));
        if pos.distance(goal) > 6. {
            (pos, yaw) = (goal, face);
        }
        pos += (goal - pos) * (1. - (-dt * 6.).exp());
        yaw += ((face - yaw + PI).rem_euclid(TAU) - PI) * (1. - (-dt * 4.5).exp());
        self.0 = Some((pos, yaw));
        (pos, yaw, clip)
    }
}

/// Rise of the ground per metre east and south under somebody at `p`. It fades
/// to level where they stand on anything else, such as a floor, deck or bed.
pub fn slope(p: Vec3, height: impl Fn(f32, f32) -> f32) -> Vec2 {
    const HALF: f32 = 0.2;
    let on = 1. - ((height(p.x, p.z) - p.y).abs() - 0.05) / 0.2;
    if on <= 0. {
        return Vec2::ZERO;
    }
    let rise = vec2(height(p.x + HALF, p.z) - height(p.x - HALF, p.z), height(p.x, p.z + HALF) - height(p.x, p.z - HALF));
    (rise / (2. * HALF)).clamp(Vec2::splat(-0.6), Vec2::splat(0.6)) * on.min(1.)
}

/// Rows as the client draws them, with the slope under everybody close enough
/// to show their feet.
pub fn foot(rows: &[f32], eye: Vec3, height: impl Fn(f32, f32) -> f32) -> Vec<f32> {
    let mut out = Vec::with_capacity(rows.len() / ROW * FOOTED);
    for r in rows.chunks_exact(ROW) {
        let p = vec3(r[2], r[3], r[4]);
        let s = if p.distance(eye) < 32. { slope(p, &height) } else { Vec2::ZERO };
        out.extend(r);
        out.extend([s.x, s.y]);
    }
    out
}

impl Person {
    fn awake(&self, hour: f32) -> bool {
        let (from, to) = self.out;
        if from < to { (from..to).contains(&hour) } else { hour >= from || hour < to }
    }
    /// Place, facing and clip at a moment of the shared clock.
    fn place(&self, t: f64) -> (Vec3, f32, f32) {
        let far = self.b - self.a;
        let length = vec2(far.x, far.z).length();
        if length < 0.5 {
            let round = self.rest + 14.;
            let c = (t + self.phase as f64 * 11.).rem_euclid(round as f64) as f32;
            return (self.a, self.face, if self.craft && c > self.rest { CRAFT } else { IDLE });
        }
        let leg = length / self.speed + self.rest;
        let c = (t + self.phase as f64 * 31.).rem_euclid(leg as f64 * 2.) as f32;
        let (back, c) = if c < leg { (1., c) } else { (-1., c - leg) };
        let way = (c * self.speed / length).min(1.);
        let along = if back > 0. { way } else { 1. - way };
        let dir = vec2(far.x, far.z) / length * back;
        let right = vec3(-dir.y, 0., dir.x) * self.side;
        let clip = if way < 1. { WALK } else if self.craft { CRAFT } else { IDLE };
        (self.a + far * along + right, dir.x.atan2(dir.y), clip)
    }
}

fn free(p: Vec3) -> bool {
    let mut near = vec![];
    towns::obstacles(p, 1.2, &mut near);
    near.iter().all(|h| {
        let q = vec2(p.x - h.x, p.z - h.z);
        let gap = if h.r > 0. {
            q.length() - h.r
        } else {
            let (s, c) = h.rot.sin_cos();
            let local = vec2(c * q.x - s * q.y, s * q.x + c * q.y);
            (local.abs() - vec2(h.hx, h.hz)).max_element()
        };
        gap > 0.32 || h.y1 < p.y + 0.25 || h.y0 > p.y + 2.3
    })
}
fn ground(l: Layer, p: Vec3) -> Option<Vec3> {
    let l = match l {
        Layer::Reach => crate::critters::Layer::Ground,
        Layer::Drift => crate::critters::Layer::Sky,
        Layer::Under => crate::critters::Layer::Deep,
    };
    let q = vec2(p.x, p.z);
    let y = floor(l, q)?;
    // Bridges and piers stand clear of the bed. Leave those to travellers.
    ((y - p.y).abs() < 1.6 && water(l, q, y).is_none()).then_some(p.with_y(y))
}

impl Streets {
    /// `rows` holds region, body, walking pace and race for each character.
    pub fn cast(&mut self, rows: impl Iterator<Item = [f32; 4]>) {
        self.cast = rows.map(|[region, body, pace, _]| Model { region: region as usize & 3, child: body > 1.5, pace }).collect();
        self.by_region = std::array::from_fn(|r| (0..self.cast.len()).filter(|&i| self.cast[i].region == r).collect());
        self.ready = std::thread::Builder::new().name("veyr-residents".into()).spawn(|| { blocks(); }).ok();
    }

    /// Clothes follow the climate. Every town also has people from elsewhere.
    fn choose(&self, p: Vec3, order: u32, r: &mut Rng) -> usize {
        let [frost, salt, soot, damp, _] = climate(vec2(p.x, p.z));
        let mut roll = r.next() * 1.18;
        let region = [(soot, 0), (damp, 1), (frost, 2), (salt, 3)]
            .into_iter()
            .find_map(|(w, i)| {
                roll -= w;
                (roll < 0.).then_some(i)
            })
            .unwrap_or((r.next() * 4.) as usize & 3);
        let group = &self.by_region[region];
        // Neighbours take turns through the wardrobe, so doubles stay far apart.
        let block = ((p.x / 700.).floor() * 31. + (p.z / 700.).floor() * 17.) as i64;
        group[(block.unsigned_abs() as usize + order as usize * 23) % group.len()]
    }

    fn person(&mut self, a: Vec3, b: Vec3, order: u32, r: &mut Rng) -> Person {
        self.serial = (self.serial + 1) & 0xff_ffff;
        let model = self.choose(a, order, r);
        let m = self.cast[model];
        let early = r.span(0.22, 0.33);
        let late = r.span(0.74, 0.93);
        let out = if !m.child && r.next() < 0.14 { (r.span(0.62, 0.8), r.span(0.05, 0.25)) } else { (early, if m.child { late.min(0.8) } else { late }) };
        Person {
            id: self.serial,
            model,
            a,
            b,
            side: 0.,
            speed: (m.pace * 1.6).clamp(0.55, 1.3) * r.span(0.92, 1.08),
            rest: r.span(4., 16.),
            phase: r.next() * TAU,
            face: 0.,
            craft: r.next() < 0.6,
            out,
            now: Stance::default(),
        }
    }

    fn fill(&mut self, k: Cell) -> Vec<Person> {
        let mut out = vec![];
        let Some(block) = blocks().get(&k) else { return out };
        for &(a, b, w, serial) in &block.lanes {
            let length = a.distance(b);
            if a.x.abs().max(a.z.abs()) < LOCAL_HALF || length < 9. {
                continue;
            }
            let mut r = Rng::seeded(serial as u64);
            let n = (length / 34. + r.next()) as u32;
            for i in 0..n.min(3) {
                let mut p = self.person(a, b, serial * 3 + i, &mut r);
                p.side = (w - 0.45).clamp(0., 1.7) * r.span(0.25, 0.9);
                let clear = (0..=16).all(|i| {
                    let (q, _, _) = p.sample(i as f32 / 16.);
                    ground(k.0, q).is_some_and(free)
                });
                if clear {
                    out.push(p);
                }
            }
        }
        for &b in &block.houses {
            if b.pos.x.abs().max(b.pos.z.abs()) < LOCAL_HALF {
                continue;
            }
            let mut r = Rng::seeded(b.seed as u64 ^ 0x5ee_d00f);
            let (chance, trade) = match b.kind {
                Use::Shop | Use::Forge | Use::Inn => (0.85, true),
                Use::Stable | Use::Barn | Use::Hall => (0.6, true),
                Use::Palace | Use::Castle | Use::Tower | Use::Monument => (0.7, false),
                Use::House => (0.24, false),
                Use::Tent => (0.6, false),
                Use::Ruin | Use::Dungeon => (0., false),
            };
            if r.next() > chance {
                continue;
            }
            let x = r.span(1.9, b.hx.max(2.6)) * if r.next() < 0.5 { -1. } else { 1. };
            let at = b.world(vec3(x, -b.rise, b.hz + r.span(2.3, 3.6)));
            let Some(at) = ground(k.0, at).filter(|&p| free(p)) else { continue };
            let mut p = self.person(at, at, b.seed, &mut r);
            p.face = b.yaw + r.span(-0.5, 0.5);
            p.craft |= trade;
            let friend = r.next() < 0.45;
            if friend {
                // Two neighbours talk across a step of street.
                let d = vec2((b.yaw + PI * 0.5).sin(), (b.yaw + PI * 0.5).cos()) * x.signum();
                let beside = at + vec3(d.x, 0., d.y) * 1.35;
                if let Some(beside) = ground(k.0, beside).filter(|&p| free(p)) {
                    let mut q = self.person(beside, beside, b.seed + 1, &mut r);
                    q.out = p.out;
                    q.face = (-d.x).atan2(-d.y);
                    q.craft = false;
                    p.face = d.x.atan2(d.y);
                    p.craft = false;
                    out.push(q);
                }
            }
            out.push(p);
        }
        out
    }

    /// Rows of id, model, x, y, z, facing, clip, clip rate and what sets
    /// their build and dyes, nearest first.
    #[allow(clippy::too_many_arguments)]
    pub fn step(&mut self, world: &Varld, t: f64, hour: f32, eye: Vec3, me: Option<Vec3>, dt: f32, limit: usize, reach: f32) -> Vec<f32> {
        if self.cast.is_empty() || self.ready.as_ref().is_some_and(|j| !j.is_finished()) {
            return vec![];
        }
        self.ready = None;
        let l = Layer::at(eye);
        let (_, cx, cz) = cell(l, eye);
        let ring = (reach / SIDE).ceil() as i32;
        self.cells.retain(|k, _| k.0 == l && (k.1 - cx).abs() <= ring + 1 && (k.2 - cz).abs() <= ring + 1);
        let missing = (-ring..=ring)
            .flat_map(|z| (-ring..=ring).map(move |x| (l, cx + x, cz + z)))
            .filter(|k| !self.cells.contains_key(k))
            .min_by_key(|k| (k.1 - cx).pow(2) + (k.2 - cz).pow(2));
        if let Some(k) = missing {
            let people = self.fill(k);
            self.cells.insert(k, people);
        }
        let mut near = vec![];
        for p in self.cells.values_mut().flatten() {
            let (goal, face, clip) = p.place(t);
            let d = goal.distance(eye);
            if d > reach || !p.awake(hour) {
                p.now = Stance::default();
                continue;
            }
            near.push((d, goal, face, clip, p));
        }
        near.sort_by(|a, b| a.0.total_cmp(&b.0));
        let mut out = Vec::with_capacity(8 * limit);
        for (i, (d, mut goal, face, clip, p)) in near.into_iter().enumerate() {
            if i >= limit {
                p.now = Stance::default();
                continue;
            }
            goal.y = if d < 45. && l != Layer::Drift {
                world.hojd(goal.x, goal.z, l == Layer::Under)
            } else {
                ground(l, goal).map_or(goal.y, |g| g.y)
            };
            let (pos, yaw, clip) = p.now.ease(goal, face, clip, me, dt);
            let rate = if clip == WALK { p.speed / self.cast[p.model].pace } else { 1. };
            out.extend([p.id as f32, p.model as f32, pos.x, pos.y, pos.z, yaw, clip, rate, p.phase / TAU, 18. + 60. * (p.phase * 7.).fract(), 0.45, rain(pos, t)]);
        }
        out
    }
}
impl Person {
    /// A point on the way out, with `way` from 0 to 1.
    fn sample(&self, way: f32) -> (Vec3, f32, f32) {
        let far = self.b - self.a;
        let dir = vec2(far.x, far.z).normalize_or_zero();
        (self.a + far * way + vec3(-dir.y, 0., dir.x) * self.side, 0., WALK)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn town() -> Streets {
        let mut s = Streets::default();
        let rows: Vec<_> = (0..40).map(|i| godot::prelude::Vector3::new((i % 4) as f32, f32::from(i % 7 == 0), 0.5)).collect();
        s.cast = rows.iter().map(|v| Model { region: v.x as usize, child: v.y > 0.5, pace: v.z }).collect();
        s.by_region = std::array::from_fn(|r| (0..40).filter(|&i| i % 4 == r).collect());
        s
    }
    /// Blocks around the centres of the four largest towns beyond the first map.
    fn middle() -> Vec<Cell> {
        let mut far: Vec<_> = towns::all().iter().filter(|t| t.centre.abs().max_element() > LOCAL_HALF).collect();
        far.sort_by_key(|t| std::cmp::Reverse(t.buildings.len()));
        far[..4]
            .iter()
            .flat_map(|t| {
                let (_, x, z) = cell(t.layer, vec3(t.centre.x, 0., t.centre.y));
                (-3..=3).flat_map(move |i| (-3..=3).map(move |j| (t.layer, x + i, z + j)))
            })
            .collect()
    }

    #[test]
    fn townsfolk_keep_out_of_walls_and_water() {
        let mut s = town();
        let mut n = 0;
        for k in middle() {
            for p in s.fill(k) {
                n += 1;
                for i in 0..9 {
                    let (q, _, _) = p.place(i as f64 * 7.3);
                    let g = ground(k.0, q).unwrap_or_else(|| panic!("off the street at {q}"));
                    let wall = !free(g) && (p.a.distance(p.b) < 0.5);
                    assert!(!wall, "inside a wall at {q}");
                }
            }
        }
        assert!(n > 200, "{n} people in four towns");
    }

    #[test]
    fn the_streets_empty_at_night() {
        let mut s = town();
        let people: Vec<_> = middle().into_iter().flat_map(|k| s.fill(k)).collect();
        let count = |hour| people.iter().filter(|p| p.awake(hour)).count();
        assert!(count(0.5) > 4 * count(0.02).max(1), "{} {}", count(0.5), count(0.02));
        assert!(count(0.02) > 0);
    }

    #[test]
    fn feet_read_the_hill_but_not_the_ground_below_a_floor() {
        let hill = |x: f32, z: f32| 0.3 * x - 0.1 * z;
        let row = |x: f32, y: f32| -> [f32; ROW] { [7., 0., x, y, 0., 0., IDLE, 1., 0.5, 30., 0.4, 0.] };
        let rows = [row(2., 0.6), row(3., 2.4), row(60., 18.)].concat();
        let out = foot(&rows, Vec3::ZERO, hill);
        let slopes: Vec<_> = out.chunks_exact(FOOTED).map(|r| (r[ROW], r[ROW + 1])).collect();
        assert!((slopes[0].0 - 0.3).abs() < 0.01 && (slopes[0].1 + 0.1).abs() < 0.01, "{slopes:?}");
        assert_eq!(slopes[1..], [(0., 0.); 2], "a floor above the ground, then somebody far away");
        assert_eq!(out[..ROW], rows[..ROW]);
    }

    #[test]
    fn every_client_sees_the_same_street() {
        let (mut a, mut b) = (town(), town());
        for k in middle().into_iter().step_by(5) {
            for (p, q) in a.fill(k).iter().zip(&b.fill(k)) {
                assert_eq!((p.model, p.place(9e8)), (q.model, q.place(9e8)));
            }
        }
    }
}
