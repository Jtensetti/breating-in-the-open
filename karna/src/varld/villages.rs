//! Ground plans of the home villages and of Leth, which comes last as number four. Streets come first and follow the land,
//! houses crowd them, and yards fill what is left. Server, movement and client
//! read the same plan. All numbers are metres from the village centre `home(i)`,
//! x to the east and z to the south.
use super::*;
use std::sync::OnceLock;
mod plans;
use plans::{BRINDLEWICK, CROWS_REST, CUT, KETTLE, LETH, REEDLE, RISERS, cut, lagoon};

/// The home villages and the trading city.
pub const COUNT: usize = 5;
/// The trading city.
pub const TRADE: usize = 4;
pub fn home(i: usize) -> Vec2 { if i == TRADE { LA } else { by(i) } }

/// What a house is for. The client draws each one differently.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum House { Oven, Cottage, Inn, Forge, Barn }

/// Small things. Their footprint is their collision.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind { Chimney, Wall, Table, Barrel, Logs, Cart, Basin, Deck, Sacks, Roof, Quay, Arcade, Jetty, Stage, Awning, Boat, Drowned, Rack, Mast, Crane, Well, Ring, Crag, Banner, Line, Reeds, Lilies }

/// Half width, half depth, eave and ridge of a house with corners. The door
/// is in the gable. Old Kettle builds round instead.
pub fn form(i: usize, house: House) -> Option<[f32; 4]> {
    Some(match (i, house) {
        (1, House::Cottage) => [3.2, 3.6, 2.8, 6.3], (1, House::Inn) => [4.3, 4.6, 5.2, 9.4], (1, House::Oven) => [3.6, 5., 3., 7.3],
        (1, House::Forge) => [3.6, 4., 3., 7.], (1, House::Barn) => [3.6, 4.8, 2.9, 7.1],
        (2, House::Cottage) => [3., 3.4, 2.4, 6.6], (2, House::Inn) => [6.8, 8.6, 5.2, 17.4], (2, House::Oven) => [3.8, 5.6, 2.9, 8.7],
        (2, House::Forge) => [3.6, 4.2, 2.8, 7.5], (2, House::Barn) => [3.8, 5., 2.8, 7.9],
        // Flat roofs. The ridge is the top of the parapet.
        (3, House::Cottage) => [3.4, 3.2, 3.5, 4.1], (3, House::Inn) => [5., 4.6, 6.9, 7.6], (3, House::Oven) => [4.4, 3.8, 4.2, 4.8],
        (3, House::Forge) => [4., 3.8, 4., 4.6], (3, House::Barn) => [4.4, 4.2, 4.2, 4.8],
        // Limewash on two floors, and three for the exchange.
        (4, House::Cottage) => [3.3, 3.8, 5.5, 7.5], (4, House::Inn) => [5., 5.4, 8.5, 11.2], (4, House::Oven) => [4.3, 4.6, 5.7, 8.1],
        (4, House::Forge) => [4., 4.3, 4.1, 6.4], (4, House::Barn) => [4.2, 5.2, 4.3, 6.8],
        _ => return None,
    })
}
/// The object's scale. Its collision is 2.6 m round and 3.4 m high at one. A
/// house with corners gets the circle round them.
pub fn scale(i: usize, house: House) -> f32 {
    if let Some([x, z, ..]) = form(i, house) { return x.hypot(z) / 2.6; }
    match house { House::Oven => 2.2, House::Cottage => 1.6, House::Inn => 2.2, House::Forge => 2., House::Barn => 1.7 }
}

#[derive(Clone, Copy, Debug)]
pub struct Piece {
    pub kind: Kind,
    /// The village it stands in.
    pub home: usize,
    /// Middle of the foot.
    pub at: Vec3,
    pub rot: f32,
    /// Half length and half depth. A round piece has zero depth.
    pub half: Vec2,
    pub tall: f32,
}
impl Piece {
    pub fn solid(&self) -> Option<Hinder> {
        use Kind::*;
        // Cloth, rope and reeds give way.
        if matches!(self.kind, Banner | Line | Reeds | Lilies) { return None; }
        let (p, top) = (self.at, self.at.y + self.tall);
        // Masonry goes down into a slope. A span over the street does not.
        let low = match self.kind { Deck | Roof | Jetty | Stage => p.y, Awning => top - 0.2, _ => p.y - 0.8 };
        let h = if self.half.y == 0. { Hinder::cyl(p.x, p.z, self.half.x, low, top) }
            else { Hinder::lada(p.x, p.z, self.half.x, self.half.y, self.rot, low, top) };
        let stone = matches!(self.kind, Chimney | Wall | Basin | Deck | Quay | Arcade | Well | Ring | Crag);
        Some(Hinder { surface: if stone { Mark::Sten } else { Mark::Tra }, ..h })
    }
}

type P = (f32, f32);
pub struct Plan {
    /// Centre lines with half their paved width. The first point is the square.
    streets: &'static [(f32, &'static [P])],
    /// The level of every point on them. Empty where the streets follow `ground`.
    grades: &'static [&'static [f32]],
    /// So many of the first streets lead out of the village.
    gates: usize,
    /// Open ground: centre and the two radii.
    square: (P, P),
    /// In the order of the old ring, so that every object keeps its id:
    /// forge, three houses, barn, four houses. Leth has two houses, a forge and a barn three times.
    houses: &'static [(House, P)],
    /// The level of the ground before streets and plots, and how far the plan holds.
    ground: fn(Vec2) -> f32,
    hold: fn(Vec2) -> f32,
    /// Later houses with the height of their plot. The last ones climb the hill behind.
    more: &'static [(House, P, f32)],
    /// Where the channel leaves the mountain. The towers carry it to the fall.
    spring: Option<P>,
    /// The old tower objects, with their scale: piers, landmarks and lamp posts.
    towers: &'static [(P, f32)],
    /// Low yard walls as chains of points.
    walls: &'static [&'static [P]],
    things: &'static [(Kind, P, f32)],
    /// Where the eight neighbours work. In Leth twelve, then eight guards and four mounts.
    folk: &'static [P],
    tree: Objekt,
    trees: &'static [(P, f32)],
}

fn plan(i: usize) -> &'static Plan { [&KETTLE, &BRINDLEWICK, &CROWS_REST, &REEDLE, &LETH][i] }

fn v(p: P) -> Vec2 { vec2(p.0, p.1) }

/// Metres outside the paving. Negative on it.
pub fn off_street(p: Vec2) -> f32 {
    let Some((_, q, plan)) = near(p, 78.) else { return f32::INFINITY };
    let ((x, z), (a, b)) = plan.square;
    let d = q - vec2(x, z);
    let square = ((d / vec2(a, b)).length() - 1.) * a.min(b);
    plan.streets.iter().flat_map(|(w, line)| line.windows(2).map(move |s| segavst(q, v(s[0]), v(s[1])) - w)).fold(square, f32::min)
}
fn near(p: Vec2, reach: f32) -> Option<(usize, Vec2, &'static Plan)> {
    // The city reaches further than a village.
    (0..COUNT).find_map(|i| { let (q, r) = (p - home(i), if i == TRADE { reach + 22. } else { reach }); (q.length_squared() < r * r).then(|| (i, q, plan(i))) })
}

/// Ground that wild plants leave to the village.
pub(super) fn taken(p: Vec2) -> bool {
    off_street(p) < 3. || p.distance_squared(LA) < 130. * 130. && cut(p - LA) < 9. || (0..COUNT).any(|i| p.distance(home(i)) < 150. && towers(i).any(|(q, _)| p.distance(q) < 5.))
}
/// The arms of the mere inside Brindlewick and the harbour of Leth. No swell reaches them.
pub fn sheltered(p: Vec2) -> bool { p.distance_squared(by(1)) < 84. * 84. || p.distance_squared(LA) < 130. * 130. }
/// Snow lies on the crag of Crow's Rest all year. Feet keep the streets bare.
pub(super) fn snow(p: Vec2) -> bool {
    let d = p.distance(by(2));
    d < 170. && off_street(p) > 0.4 && brus(p.x * 0.07, p.y * 0.07 + 9.) > mjuk(90., 170., d)
}

/// Terraces and yards that somebody waters. Turf grows here where the land is bare.
pub(super) fn garden(p: Vec2) -> bool {
    near(p, 130.).is_some_and(|(_, q, _)| off_street(p) > 1.6 && brus(p.x * 0.09, p.y * 0.09 + 40.) > mjuk(70., 130., q.length()) * 0.7 + 0.22)
}

/// The ground under the plan: the lie of the land first, then the streets cut
/// into it, then a level plot under every house.
pub(super) fn relief(p: Vec2, land: f32) -> f32 {
    let Some((i, q, plan)) = near(p, 130.) else { return land };
    let mut y = lerp(land, (plan.ground)(q), (plan.hold)(q));
    if let Some((off, level)) = grade(plan, q) {
        // The bank of a paved quay stops at its stones.
        let off = if i == TRADE { off.max(2.9 * mjuk(1.5, 0.2, cut(q))) } else { off };
        y = lerp(y, lerp(land, level, (plan.hold)(q)), mjuk(2.9, 0.5, off));
    }
    for h in houses(i) {
        let r = 2.6 * h.s;
        let d = p.distance(h.at);
        // A corner needs no more than the plot it stands on.
        let edge = if form(i, h.house).is_some() { r + 2.4 } else { r + 4. };
        if d < edge { y = lerp(y, h.level, mjuk(edge, r + 0.6 * (edge - r) / 4., d)); }
    }
    y
}
/// Metres outside the nearest paving and the level of it.
fn grade(plan: &Plan, q: Vec2) -> Option<(f32, f32)> {
    let first = *plan.grades.first()?.first()?;
    let ((x, z), (a, b)) = plan.square;
    let square = (((q - vec2(x, z)) / vec2(a, b)).length() - 1.) * a.min(b);
    plan.streets.iter().zip(plan.grades).flat_map(|((w, line), levels)| line.windows(2).zip(levels.windows(2)).map(move |(s, l)| {
        let (a, b) = (v(s[0]), v(s[1]));
        let t = ((q - a).dot(b - a) / (b - a).length_squared()).clamp(0., 1.);
        (a.lerp(b, t).distance(q) - w, lerp(l[0], l[1], t))
    })).chain([(square, first)]).min_by(|a, b| a.0.total_cmp(&b.0))
}

/// The street out of village `i` whose gate lies nearest the line to `far`.
pub fn way_out(i: usize, far: Vec2) -> impl Iterator<Item = Vec2> {
    let (plan, home) = (plan(i), home(i));
    let gate = |l: &[P]| { let g = home + v(l[l.len() - 1]); g.distance(home.lerp(far, (g.distance(home) / far.distance(home)).min(1.))) };
    let line = plan.streets[..plan.gates].iter().map(|s| s.1).min_by(|s, t| gate(s).total_cmp(&gate(t))).unwrap();
    line[1..].iter().map(move |&q| home + v(q))
}

/// The thoroughfares bend with the streets. Everything beyond the gates keeps its line.
pub(super) fn bend(links: &mut Vec<(Vec2, Vec2)>) {
    for i in 0..COUNT {
        let home = home(i);
        let old = std::mem::take(links);
        for (a, b) in old {
            let Some(far) = (if a == home { Some(b) } else if b == home { Some(a) } else { None }) else { links.push((a, b)); continue };
            let mut at = home;
            for q in way_out(i, far) { links.push((at, q)); at = q; }
            links.push((at, far));
        }
        links.dedup();
    }
}

pub struct Spot { pub house: House, pub at: Vec2, pub s: f32, pub yaw: f32, pub level: f32 }
/// The houses of a village, each turned to the nearest street. The nine old ones come first.
pub fn houses(i: usize) -> &'static [Spot] {
    static ALL: OnceLock<[Vec<Spot>; COUNT]> = OnceLock::new();
    &ALL.get_or_init(|| std::array::from_fn(|i| {
        let plan = plan(i);
        // Old Kettle's ovens never open on the bakers' step.
        let faced = if i == 0 { plan.gates } else { plan.streets.len() };
        let old = plan.houses.iter().map(|&(house, at)| (house, at, None));
        old.chain(plan.more.iter().map(|&(house, at, level)| (house, at, Some(level)))).map(|(house, at, level)| {
            let q = v(at);
            let (street, step) = plan.streets[..faced].iter().enumerate().flat_map(|(k, s)| s.1.windows(2).enumerate().map(move |(j, w)| (k, j, w))).map(|(k, j, w)| {
                let (a, b) = (v(w[0]), v(w[1]));
                let t = ((q - a).dot(b - a) / (b - a).length_squared()).clamp(0., 1.);
                (a.lerp(b, t), plan.grades.get(k).map(|g| lerp(g[j], g[j + 1], t)))
            }).min_by(|a, b| a.0.distance(q).total_cmp(&b.0.distance(q))).unwrap();
            let d = street - q;
            Spot { house, at: home(i) + q, s: scale(i, house), yaw: d.x.atan2(d.y), level: step.or(level).unwrap_or_else(|| (plan.ground)(q)) }
        }).collect()
    }))[i]
}
pub fn house(p: Vec2) -> Option<(usize, &'static Spot)> {
    let i = (0..COUNT).find(|&i| p.distance_squared(home(i)) < 150. * 150.)?;
    houses(i).iter().find(|h| h.at.distance_squared(p) < 0.25).map(|h| (i, h))
}
/// The walls of a house with corners, up to the lower part of its roof.
pub(super) fn body(o: &Obj) -> Option<Hinder> {
    let (i, h) = house(vec2(o.pos.x, o.pos.z))?;
    let [x, z, eave, ridge] = form(i, h.house)?;
    let top = if i == 3 { ridge } else { lerp(eave, ridge, 0.3) };
    Some(Hinder { id: o.id, surface: if i == 3 { Mark::Sten } else { Mark::Tra }, ..Hinder::lada(o.pos.x, o.pos.z, x, z, -h.yaw, o.pos.y - 1.5, o.pos.y + top) })
}
/// The tower objects of a village and their scale.
pub fn towers(i: usize) -> impl Iterator<Item = (Vec2, f32)> { plan(i).towers.iter().map(move |&(p, s)| (home(i) + v(p), s)) }
/// Where neighbour `k` of village `i` works.
pub fn neighbour(i: usize, k: usize) -> Vec2 { home(i) + v(plan(i).folk[k]) }
/// Where somebody passes by, between house `j` and the next.
pub fn errand(i: usize, j: usize) -> (Vec2, Vec2) {
    let line = plan(i).streets[j % 4].1;
    let k = 1 + (j / 4) % (line.len() - 2);
    let (a, b) = (v(line[k]), v(line[k + 1]));
    (by(i) + a.lerp(b, 0.5), b - a)
}
/// Scales of the tower object, which is 2.2 m round and 9 m high at one: a pier
/// under an arch, a lamp post and a pole with copper chimes.
pub const PIER: f32 = 0.7;
pub const SMALL: f32 = 0.22;
pub const CHIME: f32 = 0.3;
const CHANNEL: f32 = 7.;
/// Foot of every pier. The ground hides what is below it, so the channel stays level.
pub(super) const FOOT: f32 = 10. + CHANNEL - 0.95 - 9. * PIER;

/// Chimneys, walls and everything else that stands in the yards.
pub fn pieces() -> &'static [Piece] {
    static ALL: OnceLock<Vec<Piece>> = OnceLock::new();
    ALL.get_or_init(|| {
        let mut out = vec![];
        for i in 0..COUNT {
            let plan = plan(i);
            let piece = |kind, at, rot, half, tall| Piece { kind, home: i, at, rot, half, tall };
            let seat = |q: Vec2| { let p = home(i) + q; vec3(p.x, surface_floor(p.x, p.y), p.y) };
            for h in houses(i) {
                let out_ = vec2(h.yaw.sin(), h.yaw.cos());
                if let Some([x, z, eave, ridge]) = form(i, h.house) {
                    let side = vec2(out_.y, -out_.x);
                    let base = seat(h.at - home(i));
                    // The upper half of a pitched roof.
                    if i != 3 { out.push(piece(Kind::Roof, base + Vec3::Y * lerp(eave, ridge, 0.3), -h.yaw, vec2(x * 0.42, z), (ridge - eave) * 0.6)); }
                    if h.house == House::Barn || i == 3 && h.house != House::Forge && h.house != House::Inn { continue; }
                    let q = h.at + side * x * 0.55 - out_ * z * 0.45;
                    out.push(piece(Kind::Chimney, vec3(q.x, base.y, q.y), -h.yaw, vec2(0.5, 0.5), if i == 3 { ridge + 1.4 } else { ridge + 0.5 }));
                    continue;
                }
                // Behind the ridge, so that the oven's flue runs up through the roof.
                let (r, tall, away) = match h.house {
                    House::Oven => (1.95, 10.9, 0.), House::Forge => (1.8, 11.4, 0.),
                    House::Inn => (1.05, 10.4, 0.9), House::Cottage => (0.8, 7.6, 0.7), House::Barn => continue,
                };
                let q = h.at - home(i) - out_ * away * h.s;
                out.push(piece(Kind::Chimney, seat(q), 0., vec2(r, 0.), tall));
            }
            for line in plan.walls {
                for w in line.windows(2) {
                    let (a, b) = (v(w[0]), v(w[1]));
                    let d = b - a;
                    // Short stretches step down a slope instead of floating over it.
                    let n = (d.length() / 2.4).ceil();
                    for k in 0..n as usize {
                        let q = a.lerp(b, (k as f32 + 0.5) / n);
                        out.push(piece(Kind::Wall, seat(q), d.y.atan2(d.x), vec2(d.length() / n * 0.5 + 0.05, 0.24), 1.05));
                    }
                }
            }
            for &(kind, q, rot) in plan.things {
                use Kind::*;
                let (half, tall) = match kind {
                    Table => (vec2(1.05, 0.48), 0.86), Barrel => (vec2(0.42, 0.), 0.98),
                    Logs => (vec2(1.2, 0.42), 1.25), Cart => (vec2(1.35, 0.78), 1.15),
                    Jetty => (vec2(3.4, 1.), 0.3), Stage => (vec2(4.8, 2.5), 0.3), Awning => (vec2(1.9, 1.5), 2.85),
                    Boat => (vec2(2.2, 0.72), 0.75), Drowned => (vec2(3.1, 3.9), 2.7), Rack => (vec2(1.5, 0.3), 1.7),
                    Mast => (vec2(if i == TRADE { 0.22 } else { 0.4 }, 0.), 13.5), Crane => (vec2(0.85, 0.), 5.), Well => (vec2(1.9, 0.), 0.95), Ring => (vec2(6.6, 1.3), 1.6), Crag => (vec2(1.9, 1.3), 1.7),
                    Banner => (vec2(0.55, 0.1), 4.2), Line => (vec2(5., 0.1), 4.4), Reeds => (vec2(2.2, 0.9), 1.9), Lilies => (vec2(2.4, 1.6), 0.05),
                    _ => (vec2(0.85, 0.42), 0.75),
                };
                let mut at = seat(v(q));
                // Water carries what floats. A stage rests on the highest ground under it.
                match kind {
                    Jetty => at.y = 0.62,
                    Boat => at.y = -0.22,
                    Drowned => at.y = 0.,
                    Lilies => at.y = 0.03,
                    Reeds | Line => at.y = at.y.max(-0.5),
                    Stage => {
                        let (s, c) = rot.sin_cos();
                        let corner = |x: f32, z: f32| seat(v(q) + vec2(x * c - z * s, x * s + z * c)).y;
                        at.y = [-1., 0., 1.].into_iter().flat_map(|x| [-1., 1.].map(|z| corner(x * half.x, z * half.y))).fold(at.y, f32::max) - tall + 0.09;
                    }
                    _ => {}
                }
                out.push(piece(kind, at, rot, half, tall));
            }
            if i == 1 { quays(plan, &mut |kind, at: Vec2, rot, half, top: f32| {
                let at = seat(at);
                out.push(piece(kind, vec3(at.x, -1.6, at.z), rot, half, top + 1.6));
            }); }
            if i == 3 { for (r, _) in RISERS {
                let n = (std::f32::consts::TAU * r / 4.2).round() as usize;
                for k in 0..n {
                    let a = k as f32 * std::f32::consts::TAU / n as f32;
                    let d = vec2(a.cos(), a.sin());
                    let (low, high) = (seat(d * (r - 1.7)), seat(d * (r + 1.7)));
                    let clear = [-2., 0., 2.].into_iter().all(|t| off_street(by(3) + d * r + d.perp() * t) > 0.7);
                    if high.y - low.y < 1.9 || !clear || houses(i).iter().any(|h| h.at.distance(by(3) + d * r) < 2.6 * h.s + 0.6) { continue; }
                    out.push(piece(Kind::Arcade, seat(d * (r - 0.6)).with_y(low.y), a + std::f32::consts::FRAC_PI_2, vec2(2.14, 1.6), high.y - low.y + 0.14));
                }
            } }
            if i == TRADE { harbour(&mut |kind, at: Vec2, rot, half, low: f32, top: f32| {
                let at = seat(at);
                out.push(piece(kind, vec3(at.x, low, at.z), rot, half, top - low));
            }); }
            // One level channel from the hill to the square.
            let Some(spring) = plan.spring else { continue };
            let level = 10. + CHANNEL;
            let line: Vec<Vec2> = std::iter::once(v(spring)).chain(plan.towers.iter().map(|t| v(t.0))).collect();
            for w in line.windows(2) {
                let (d, mid) = (w[1] - w[0], by(i) + (w[0] + w[1]) * 0.5);
                out.push(piece(Kind::Deck, vec3(mid.x, level - 0.95, mid.y), d.y.atan2(d.x), vec2(d.length() * 0.5 + 0.6, 0.85), 1.2));
            }
            if let [.., a, b] = line[..] { out.push(piece(Kind::Basin, seat(b + (b - a).normalize() * 2.9), 0., vec2(1.7, 0.), 0.62)); }
        }
        out
    })
}
/// The two quays of Leth: a low one along the water, and above it the wall that
/// carries the city. The western road crosses the head of the harbour on arches.
fn harbour(add: &mut dyn FnMut(Kind, Vec2, f32, Vec2, f32, f32)) {
    let floor = |q: Vec2| surface_floor(LA.x + q.x, LA.y + q.y);
    for &(a, b, r) in CUT {
        let (a, b) = (v(a), v(b));
        let (d, n) = (b - a, ((b - a).length() / 2.6).ceil());
        for side in [-1., 1.] { for k in 0..n as usize {
            // East is to the left of the line as it runs south.
            let (at, out) = (a.lerp(b, (k as f32 + 0.5) / n), -d.normalize().perp() * side);
            let q = at + out * (r + 0.75);
            if (-0.1..0.9).contains(&cut(q)) && (2.6..72.).contains(&q.y) { add(Kind::Quay, q, d.y.atan2(d.x), vec2(d.length() / n * 0.5 + 0.06, 0.8), -1.6, 1.96); }
        } }
        let n = (d.length() / 4.2).round();
        for k in 0..n as usize {
            let (at, out) = (a.lerp(b, (k as f32 + 0.5) / n), -d.normalize().perp());
            let q = at + out * (r + 7.9);
            let (low, high) = (floor(at + out * (r + 4.6)), floor(at + out * (r + 10.4)));
            let clear = [-2., 0., 2.].into_iter().all(|t| off_street(LA + q + d.normalize() * t) > 1.4);
            if q.y > 3.4 && clear && high - low > 1.9 { add(Kind::Arcade, q, out.x.atan2(-out.y), vec2(d.length() / n * 0.5 + 0.04, 2.), low, high + 0.1); }
        }
    }
    for (x, w, low) in [(-49.2, 2.7, 1.9), (-43., 3.5, -1.6), (-36., 3.5, -1.6), (-29., 3.5, -1.6), (-22.9, 2.6, 1.9)] { add(Kind::Arcade, vec2(x, 0.6), 0., vec2(w, 1.5), low, 11.05); }
    // A viaduct between the two towers brings water down from the hill.
    let (a, b, level) = (vec2(-51., -66.), vec2(-17.2, -66.), 32.);
    for k in 0..4 {
        let at = a.lerp(b, (k as f32 + 0.5) / 4.);
        add(Kind::Deck, at, 0., vec2(4.85, 1.1), level - 1.2, level);
        if k > 0 { let q = a.lerp(b, k as f32 / 4.); add(Kind::Arcade, q, 0., vec2(1.2, 1.5), floor(q) - 0.6, level - 1.2); }
    }
}
/// Dressed stone wherever the market island or a causeway meets the water.
fn quays(plan: &Plan, add: &mut dyn FnMut(Kind, Vec2, f32, Vec2, f32)) {
    let wet = |q: Vec2| lagoon(q) < -0.4;
    let ((x, z), (a, b)) = plan.square;
    for k in 0..40 {
        let (s, c) = (k as f32 * std::f32::consts::TAU / 40.).sin_cos();
        let (q, out) = (vec2(x + c * (a + 1.5), z + s * (b + 1.5)), vec2(c, s));
        if wet(q + out * 1.8) { add(Kind::Quay, q, out.y.atan2(out.x) + std::f32::consts::FRAC_PI_2, vec2(1.22, 0.55), 1.96); }
    }
    for (w, line) in &plan.streets[..2] {
        for s in line.windows(2) {
            let (a, b) = (v(s[0]), v(s[1]));
            let (d, n) = (b - a, ((b - a).length() / 2.6).ceil());
            for k in 0..n as usize {
                for side in [-1., 1.] {
                    let q = a.lerp(b, (k as f32 + 0.5) / n) + d.normalize().perp() * side * (w + 0.75);
                    if wet(q + d.normalize().perp() * side * 1.6) { add(Kind::Quay, q, d.y.atan2(d.x), vec2(d.length() / n * 0.5 + 0.06, 0.42), 2.45); }
                }
            }
        }
    }
}
pub fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if near(vec2(p.x, p.z), 160.).is_none() || ar_under(p.y) || p.y > 125. { return; }
    out.extend(pieces().iter().filter_map(Piece::solid).filter(|h| h.avst(p.x, p.z).0 < r));
}

fn orchard(i: usize) -> impl Iterator<Item = Obj> {
    plan(i).trees.iter().enumerate().map(move |(k, &(q, s))| {
        let p = home(i) + v(q);
        Obj { sort: plan(i).tree, pos: vec3(p.x, hojd(p.x, p.y) - 0.15, p.y), s, rot: k as f32 * 2.4, id: 0xd500_0000 + (i * 64 + k) as u32 }
    })
}
/// A tree somebody planted for its blossom.
pub fn blossom(o: &Obj) -> bool { o.sort == Objekt::Lov && o.id & 0xfff0_0000 == 0xd500_0000 }
/// A cypress on the terraces of Reedle or the hill of Leth.
pub fn cypress(o: &Obj) -> bool { o.sort == Objekt::Gran && matches!(o.id & 0xffff_ffc0, 0xd500_00c0 | 0xd500_0100) }
/// Trees in the yards. They come after every older object.
pub(super) fn add_to(objects: &mut Vec<(bool, Obj)>) {
    for i in 0..COUNT {
        objects.extend(orchard(i).map(|o| (false, o)));
        for (k, h) in houses(i).iter().enumerate().skip(plan(i).houses.len()) {
            let pos = vec3(h.at.x, hojd(h.at.x, h.at.y), h.at.y);
            objects.push((false, Obj { sort: Objekt::Hydda, pos, s: h.s, rot: -h.yaw, id: 0xd500_0800 + (i * 64 + k) as u32 }));
        }
    }
    // The old city had none. Theirs come after everything else.
    for (k, (q, s)) in towers(TRADE).enumerate() { objects.push((false, Obj { sort: Objekt::Torn, pos: vec3(q.x, hojd(q.x, q.y), q.y), s, rot: 0., id: 0xd500_0a00 + k as u32 })); }
}

/// Whoever logged out on the old lawn must not wake inside a wall.
/// Moves to the nearest open ground, and leaves everybody else alone.
pub fn restore(p: Vec3) -> Vec3 {
    if ar_under(p.y) || p.y > 125. { return p; }
    let Some(i) = (0..COUNT).find(|&i| home(i).distance(vec2(p.x, p.z)) < 150.) else { return p };
    let lawn = if i == TRADE { 11. } else { 10. };
    let cyl = |q: Vec2, r: f32, y: f32, tall: f32| Hinder::cyl(q.x, q.y, r, y - 0.8, y + tall);
    let solid: Vec<Hinder> = pieces().iter().filter_map(Piece::solid)
        .chain(houses(i).iter().filter_map(|h| {
            let y = surface_floor(h.at.x, h.at.y);
            body(&Obj { sort: Objekt::Hydda, pos: vec3(h.at.x, y, h.at.y), s: h.s, rot: 0., id: 0 }).or(Some(cyl(h.at, 2.6 * h.s, y, 3.4 * h.s)))
        }))
        .chain(towers(i).map(|(q, s)| cyl(q, 2.2 * s, if i == 0 { FOOT } else { surface_floor(q.x, q.y) }, 9. * s)))
        .chain(orchard(i).filter_map(|o| o.hinder())).collect();
    let man = crate::kropp::MANNISKA;
    let free = |q: Vec3| !solid.iter().any(|h| h.y0 < q.y + man.h && h.y1 > q.y && h.avst(q.x, q.z).0 < man.r);
    // The old lawn lay level at ten metres, and at eleven in Leth. Stand on today's ground, unless something carries you.
    let on = solid.iter().find(|h| h.avst(p.x, p.z).0 < man.r && (h.y1 - p.y).abs() < 0.4);
    let p = on.map_or(p, |h| p.with_y(h.y1.max(p.y)));
    let fallen = on.is_none() && (p.y - lawn).abs() < 0.9 && home(i).distance(vec2(p.x, p.z)) < 80.;
    let p = if fallen { p.with_y(surface_floor(p.x, p.z)) } else { p };
    if free(p) && !(fallen && p.y < 0.2) { return p; }
    (1..40).flat_map(|n| (0..16).map(move |k| {
        let (s, c) = (k as f32 * std::f32::consts::TAU / 16.).sin_cos();
        let q = vec2(p.x, p.z) + vec2(c, s) * n as f32 * 0.5;
        vec3(q.x, surface_floor(q.x, q.y), q.y)
    })).find(|&q| q.y > 0.2 && free(q)).unwrap_or(p)
}

#[cfg(test)]
mod test {
    use super::*;
    /// The first four camp fires and the length of the list before the villages were laid out.
    const LAYOUT: &[usize] = &[20, 31, 32, 55, 5000];

    /// Lists every fault, so that a plan can be mended in one go.
    struct Faults(Vec<String>);
    impl Faults { fn check(&mut self, ok: bool, what: impl FnOnce() -> String) { if !ok { self.0.push(what()); } } }
    impl Drop for Faults { fn drop(&mut self) { if !std::thread::panicking() { assert!(self.0.is_empty(), "\n{}", self.0.join("\n")); } } }

    fn brief(of: &[Hinder]) -> String { of.iter().map(|h| format!("[{} {} r{} {}x{} y{}..{}]", h.x, h.z, h.r, h.hx, h.hz, h.y0, h.y1)).collect() }
    fn solids(world: &Varld, p: Vec3, r: f32) -> Vec<Hinder> {
        let mut out = vec![];
        obstacles(p, r, &mut out);
        world.objekt_nara(p, r + 8., |o| out.extend(o.hinder().filter(|h| h.avst(p.x, p.z).0 < r)));
        out.retain(|h| h.y0 < p.y + 2.2 && h.y1 > p.y + 0.3);
        out
    }

    #[test]
    fn every_street_is_open_and_every_house_stands_beside_one() {
        let world = Varld::ny();
        let mut faults = Faults(vec![]);
        for i in 0..COUNT {
            let (plan, home) = (plan(i), home(i));
            for (w, line) in plan.streets {
                for s in line.windows(2) {
                    let (a, b) = (home + v(s[0]), home + v(s[1]));
                    let n = a.distance(b).ceil();
                    let mut last: Option<Vec3> = None;
                    for k in 0..=n as usize {
                        let q = a.lerp(b, k as f32 / n);
                        let p = vec3(q.x, world.hojd(q.x, q.y, false), q.y);
                        // A cart on the wide streets, one person on the footway.
                        let blocked = solids(&world, p, (w * 0.5).max(0.7));
                        faults.check(blocked.is_empty(), || format!("village {i} {} {}", q - home, brief(&blocked)));
                        if let Some(l) = last { faults.check((p.y - l.y).abs() < 0.42 * l.distance(p).max(0.2), || format!("village {i} steep at {} {} {}", q - home, l.y, p.y)); }
                        last = Some(p);
                    }
                }
            }
            let houses = houses(i);
            for (n, h) in houses.iter().enumerate().filter(|(_, h)| h.at.distance(home) < 84.) {
                let r = form(i, h.house).map_or(2.6 * h.s, |f| f[1]);
                let front = h.at + vec2(h.yaw.sin(), h.yaw.cos()) * (r + 2.);
                faults.check(off_street(h.at) > r - 0.6, || format!("village {i} house {n} stands in the street"));
                faults.check(off_street(front) < 4.5, || format!("village {i} house {n} has no street, {} m", off_street(front)));
                for o in &houses[..n] { faults.check(o.at.distance(h.at) > 2.6 * (h.s + o.s) * if i == 0 { 1. } else { 0.92 }, || format!("village {i} house {n} overlaps {}", o.at - home)); }
                let level = |q: Vec2| world.hojd(q.x, q.y, false);
                faults.check((level(front) - level(h.at)).abs() < 1., || format!("village {i} house {n} door {} m off the street", level(front) - level(h.at)));
            }
            // A bend hides what comes next: no gate sees another across the square.
            for s in &plan.streets[..plan.gates] { let d = v(s.1[s.1.len() - 1]); assert!(d.length() > 40.); }
        }
    }

    #[test]
    fn people_and_old_objects_keep_their_places() {
        let world = Varld::ny();
        let mut faults = Faults(vec![]);
        let mut clear = |q: Vec2, r: f32, what: &str| {
            let blocked = solids(&world, vec3(q.x, world.hojd(q.x, q.y, false), q.y), r);
            faults.check(blocked.iter().all(|h| h.y1 - h.y0 < 2.), || format!("{what} {q} {}", brief(&blocked)));
        };
        for k in 0..plan(TRADE).folk.len() { clear(neighbour(TRADE, k), 0.4, &format!("Leth {k}")); }
        clear(LA + vec2(3., 4.), 0.4, "Bram Oakes");
        clear(LA + vec2(5., 6.), 1.2, "shelter");
        assert!((world.hojd(LA.x, LA.y, false) - 11.).abs() < 0.1);
        for i in 0..4 {
            for k in 0..8 { clear(neighbour(i, k), 0.4, &format!("{i} neighbour {k}")); }
            for j in 0..9 { clear(errand(i, j).0, 0.5, &format!("{i} errand {j}")); }
            let start = crate::uppdrag::start(i as u8 + 1).unwrap();
            clear(vec2(start.x, start.z), 1.2, "start");
            // The square keeps its level. Only Brindlewick came down to its water.
            let square = plan(i).grades.first().map_or(10., |g| g[0]);
            assert!((world.hojd(start.x, start.z, false) - square).abs() < 0.6);
            assert_eq!(square < 9., i == 1);
        }
        // Felled trees, lit fires and journals refer to objects by number.
        let fixed = platsobjekt();
        let at = |n: usize| fixed[n].1.sort;
        assert_eq!((at(0), at(4)), (Objekt::Smedja, Objekt::Stall));
        assert_eq!(LAYOUT, &fixed.iter().enumerate().filter(|(_, o)| o.1.sort == Objekt::Lager).map(|(n, _)| n).take(4).chain([fixed.len()]).collect::<Vec<_>>()[..]);
    }

    /// Nobody who logged out on the old lawn wakes inside a wall or under the hill.
    #[test]
    fn an_old_position_in_the_village_is_still_a_place_to_stand() {
        let world = Varld::ny();
        let mut faults = Faults(vec![]);
        for i in 0..COUNT {
            let lawn = if i == TRADE { 11. } else { 10. };
            for (x, z) in (-44..=44).step_by(4).flat_map(|x| (-44..=44).step_by(4).map(move |z| (x as f32, z as f32))) {
                let q = home(i) + vec2(x, z);
                let p = restore(vec3(q.x, lawn, q.y));
                let floor = world.hojd(p.x, p.z, false).max(0.);
                faults.check(p.y >= floor - 0.05 && (p.y < floor + 0.3 || (p.y - lawn).abs() < 0.9), || format!("{i} {x} {z} {p} {floor}"));
                faults.check(solids(&world, p, 0.35).is_empty(), || format!("{i} {x} {z} wakes in {:?}", solids(&world, p, 0.35)));
                assert!(p.distance(vec3(q.x, p.y, q.y)) < 20.);
            }
        }
    }
}
