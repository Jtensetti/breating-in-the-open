//! Ground plans of the home villages. Streets come first and follow the land,
//! houses crowd them, and yards fill what is left. Server, movement and client
//! read the same plan. All numbers are metres from the village centre `by(i)`,
//! x to the east and z to the south.
use super::*;
use std::sync::OnceLock;

/// What a house is for. The client draws each one differently.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum House { Oven, Cottage, Inn, Forge, Barn }

/// Small solid things. Their footprint is their collision.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind { Chimney, Wall, Table, Barrel, Logs, Cart, Basin, Deck, Sacks }

/// The object's scale. Its collision is 2.6 m round and 3.4 m high at one.
pub fn scale(house: House) -> f32 {
    match house { House::Oven => 2.2, House::Cottage => 1.6, House::Inn => 2.2, House::Forge => 2., House::Barn => 1.7 }
}

#[derive(Clone, Copy, Debug)]
pub struct Piece {
    pub kind: Kind,
    /// Middle of the foot.
    pub at: Vec3,
    pub rot: f32,
    /// Half length and half depth. A round piece has zero depth.
    pub half: Vec2,
    pub tall: f32,
}
impl Piece {
    pub fn solid(&self) -> Hinder {
        let (p, top) = (self.at, self.at.y + self.tall);
        // Masonry goes down into a slope. A span over the street does not.
        let low = if self.kind == Kind::Deck { p.y } else { p.y - 0.8 };
        let h = if self.half.y == 0. { Hinder::cyl(p.x, p.z, self.half.x, low, top) }
            else { Hinder::lada(p.x, p.z, self.half.x, self.half.y, self.rot, low, top) };
        let stone = matches!(self.kind, Kind::Chimney | Kind::Wall | Kind::Basin | Kind::Deck);
        Hinder { surface: if stone { Mark::Sten } else { Mark::Tra }, ..h }
    }
}

type P = (f32, f32);
pub struct Plan {
    /// Centre lines with half their paved width. The first point is the square.
    streets: &'static [(f32, &'static [P])],
    /// Open ground: centre and the two radii.
    square: (P, P),
    /// In the order of the old ring, so that every object keeps its id:
    /// forge, three houses, barn, four houses.
    houses: [(House, P); 9],
    /// Later houses with the height of their plot. The last ones climb the hill behind.
    more: &'static [(House, P, f32)],
    /// Where the channel leaves the mountain, and its piers down to the fall.
    spring: P,
    piers: &'static [P],
    /// Low yard walls as chains of points.
    walls: &'static [&'static [P]],
    things: &'static [(Kind, P, f32)],
    /// Where the eight neighbours work.
    folk: [P; 8],
    trees: &'static [(P, f32)],
}

const KETTLE: Plan = Plan {
    streets: &[
        // North gate, bending twice before the square shows.
        (3.4, &[(0., -2.), (-1., -14.), (-7., -29.), (-5., -46.), (0., -66.)]),
        // South, up between the ovens.
        (3.2, &[(0., 2.), (2., 14.), (7., 29.), (4., 46.), (0., 70.)]),
        // East, where the carts from Leth and the lower lane meet.
        (3.2, &[(3., 0.), (16., -2.), (30., -1.), (46., 0.)]),
        // West, under the aqueduct to the foundry.
        (3., &[(-3., 1.), (-14., 8.5), (-27., 17.5), (-44., 28.)]),
        // The bakers' step, a footway behind the ovens.
        (1.3, &[(4., 22.), (-4., 28.5), (-14., 31.), (-21., 25.)]),
    ],
    square: ((0., -1.), (12.5, 11.)),
    houses: [
        (House::Forge, (-23., -3.)),
        (House::Oven, (13.5, 13.5)),
        (House::Oven, (17.5, 25.5)),
        (House::Inn, (-7.8, 19.)),
        (House::Barn, (31., 8.5)),
        (House::Cottage, (-4.3, 38.)),
        (House::Oven, (-16.5, -24.5)),
        (House::Cottage, (3.2, -33.)),
        (House::Cottage, (25.6, -10.6)),
    ],
    more: &[
        (House::Cottage, (17.3, -13.), 10.),
        (House::Oven, (-7.5, 53.), 14.7),
        (House::Cottage, (13.5, 49.), 14.6),
        (House::Cottage, (5.5, -50.5), 7.4),
        (House::Cottage, (-20., 92.), 15.4),
        (House::Oven, (17., 92.), 17.2),
        (House::Cottage, (31., 105.), 16.6),
        (House::Cottage, (-13., 112.), 14.8),
    ],
    spring: (-40., 145.),
    piers: &[(-40., 130.), (-40., 114.5), (-39., 99.), (-38., 84.), (-37., 70.), (-37., 59.), (-36., 48.), (-34., 37.), (-31., 26.5), (-25., 9.), (-15.5, 0.)],
    walls: &[
        // Yard behind the north oven.
        &[(-22., -29.), (-25., -36.), (-20., -41.), (-12., -40.)],
        &[(3.5, -37.5), (4., -43.5), (9., -45.), (13., -39.), (12., -31.)],
        // Terrace wall above the south ovens.
        &[(21.5, 30.), (23., 37.), (18., 44.), (10., 45.)],
        &[(20., 9.), (24.5, 14.), (23.5, 20.)],
        &[(-9.5, 42.5), (-14., 45.5)],
        &[(30.5, -15.), (36., -13.), (38., -6.)],
        &[(36.5, 6.), (40., 12.), (36., 19.), (28., 18.)],
        &[(-27., -9.), (-33., -4.), (-32., 4.)],
    ],
    things: &[
        (Kind::Table, (8.3, 8.6), 0.7), (Kind::Table, (9.5, 17.), 1.25), (Kind::Table, (-10.3, -18.6), 1.9),
        (Kind::Table, (12.1, 21.9), 1.1),
        (Kind::Sacks, (11.2, 6.4), 0.4), (Kind::Sacks, (-12.2, -30.1), 0.2), (Kind::Sacks, (13.4, 31.8), 2.1),
        (Kind::Barrel, (-3.4, 15.2), 0.), (Kind::Barrel, (-3.1, 16.3), 0.), (Kind::Barrel, (21.4, -5.9), 0.),
        (Kind::Barrel, (-16.2, -5.6), 0.), (Kind::Barrel, (9.4, -30.6), 0.),
        (Kind::Logs, (19.9, 15.4), 2.2), (Kind::Logs, (-21.6, -20.6), 0.8), (Kind::Logs, (-28.8, -7.6), 0.9),
        (Kind::Logs, (-10.4, 36.6), 1.5), (Kind::Logs, (23.1, 24.2), 1.4),
        (Kind::Cart, (-10.6, 11.), -0.6), (Kind::Cart, (23.5, 4.3), -0.15),
    ],
    folk: [(8.9, 5.9), (6.9, 17.9), (-8.6, 9.9), (-10.6, -17.2), (-13.4, -5.2), (14.6, 3.1), (19.4, -6.1), (1.2, -24.4)],
    trees: &[
        ((-29., -22.), 1.5), ((-31., -33.), 1.2), ((-16., -37.), 1.1), ((-13., -50.), 1.5), ((8., -42.), 1.1),
        ((17., -27.), 1.5), ((28., -24.), 1.3), ((34., -19.), 1.1), ((43., -12.), 1.5), ((34., 15.), 1.1),
        ((27., 31.), 1.4), ((29., 42.), 1.6), ((14., 40.), 1.2), ((21., 53.), 1.5), ((-7., 46.), 1.1),
        ((-20., 38.), 1.3), ((-25., 50.), 1.6), ((-13., 58.), 1.4), ((-44., 41.), 1.5), ((-47., 55.), 1.3),
        ((-40., 10.), 1.3), ((-41., -8.), 1.6), ((46., 24.), 1.4), ((12., 62.), 1.5), ((44., 40.), 1.6),
        ((-16., 74.), 1.4), ((-9., 84.), 1.2), ((-28., 84.), 1.5), ((11., 78.), 1.3), ((26., 82.), 1.5), ((24., 98.), 1.2), ((36., 92.), 1.5),
        ((-25., 103.), 1.3), ((-10., 98.), 1.2), ((8., 104.), 1.4), ((20., 112.), 1.5), ((-22., 120.), 1.5), ((40., 112.), 1.3), ((38., 66.), 1.5), ((30., 62.), 1.2),
    ],
};

/// Villages that still stand on the old ring have no plan yet.
pub fn plan(i: usize) -> Option<&'static Plan> { (i == 0).then_some(&KETTLE) }

fn v(p: P) -> Vec2 { vec2(p.0, p.1) }

/// Metres outside the paving. Negative on it.
pub fn off_street(p: Vec2) -> f32 {
    let Some((q, plan)) = near(p, 78.) else { return f32::INFINITY };
    let ((x, z), (a, b)) = plan.square;
    let d = q - vec2(x, z);
    let square = ((d / vec2(a, b)).length() - 1.) * a.min(b);
    plan.streets.iter().flat_map(|(w, line)| line.windows(2).map(move |s| segavst(q, v(s[0]), v(s[1])) - w)).fold(square, f32::min)
}
fn near(p: Vec2, reach: f32) -> Option<(Vec2, &'static Plan)> {
    (0..4).find_map(|i| { let q = p - by(i); (q.length_squared() < reach * reach).then(|| plan(i).map(|plan| (q, plan))).flatten() })
}

/// Ground that wild plants leave to the village.
pub(super) fn taken(p: Vec2) -> bool {
    off_street(p) < 3. || (0..4).any(|i| p.distance(by(i)) < 150. && (0..).map_while(|n| pier(i, n)).any(|q| p.distance(q) < 5.))
}

/// Terraces and yards that somebody waters. Turf grows here where the land is bare.
pub(super) fn garden(p: Vec2) -> bool {
    near(p, 130.).is_some_and(|(q, _)| off_street(p) > 1.6 && brus(p.x * 0.09, p.y * 0.09 + 40.) > mjuk(70., 130., q.length()) * 0.7 + 0.22)
}

/// The ground under the plan. The square stays on its old level, the ovens
/// climb the hill behind it and the north street runs down to the plain.
pub(super) fn relief(p: Vec2, land: f32) -> f32 {
    let Some((q, plan)) = near(p, 130.) else { return land };
    let mut y = lerp(land, plot(q), mjuk(84., 56., q.length()) * mjuk(-58., -34., q.x));
    // A house stands on a level plot, which makes the steps between yards.
    let plots = plan.houses.iter().map(|&(house, at)| (house, at, plot(v(at)))).chain(plan.more.iter().copied());
    for (house, at, level) in plots {
        let s = scale(house);
        let d = q.distance(v(at));
        let r = 2.6 * s;
        if d < r + 4. { y = lerp(y, level, mjuk(r + 4., r + 0.6, d)); }
    }
    y
}
fn plot(q: Vec2) -> f32 { 10. + (4.4 * mjuk(13., 44., q.y) + 2.8 * mjuk(44., 92., q.y)) * mjuk(-50., -25., q.x) - 2.6 * mjuk(-13., -46., q.y) }

/// The thoroughfares bend with the streets. Everything beyond the gates keeps its line.
pub(super) fn bend(links: &mut Vec<(Vec2, Vec2)>) {
    for i in 0..4 {
        let Some(plan) = plan(i) else { continue };
        let home = by(i);
        let old = std::mem::take(links);
        for (a, b) in old {
            let Some(far) = (if a == home { Some(b) } else if b == home { Some(a) } else { None }) else { links.push((a, b)); continue };
            // Join the street whose gate lies nearest this road.
            let line = plan.streets[..4].iter().map(|s| s.1).min_by(|s, t| {
                let gate = |l: &[P]| { let g = home + v(l[l.len() - 1]); g.distance(home.lerp(far, (g.distance(home) / far.distance(home)).min(1.))) };
                gate(s).total_cmp(&gate(t))
            }).unwrap();
            let mut at = home;
            for &q in &line[1..] { links.push((at, home + v(q))); at = home + v(q); }
            links.push((at, far));
        }
        links.dedup();
    }
}

pub struct Spot { pub house: House, pub at: Vec2, pub s: f32, pub yaw: f32 }
/// The houses of a village, each turned to the nearest street. The nine old ones come first.
pub fn houses(i: usize) -> Option<&'static [Spot]> {
    static ALL: OnceLock<[Option<Vec<Spot>>; 4]> = OnceLock::new();
    ALL.get_or_init(|| std::array::from_fn(|i| plan(i).map(|plan| plan.houses.iter().copied().chain(plan.more.iter().map(|h| (h.0, h.1))).map(|(house, at)| {
        let (q, s) = (v(at), scale(house));
        let street = plan.streets[..4].iter().flat_map(|s| s.1.windows(2)).map(|w| {
            let (a, b) = (v(w[0]), v(w[1]));
            a.lerp(b, ((q - a).dot(b - a) / (b - a).length_squared()).clamp(0., 1.))
        }).min_by(|a, b| a.distance(q).total_cmp(&b.distance(q))).unwrap();
        let d = street - q;
        Spot { house, at: by(i) + q, s, yaw: d.x.atan2(d.y) }
    }).collect())))[i].as_deref()
}
pub fn house(p: Vec2) -> Option<&'static Spot> {
    (0..4).filter_map(houses).flatten().find(|h| h.at.distance_squared(p) < 0.25)
}
pub fn pier(i: usize, n: usize) -> Option<Vec2> { plan(i)?.piers.get(n).map(|&p| by(i) + v(p)) }
/// Where neighbour `k` of village `i` works. The old ring where there is no plan.
pub fn neighbour(i: usize, k: usize) -> Vec2 {
    let a = k as f32 * 0.785 + 0.4;
    by(i) + plan(i).map_or(vec2(a.cos(), a.sin()) * (11.0 + (k % 3) as f32 * 4.0), |p| v(p.folk[k]))
}
/// Where somebody passes by, between house `j` and the next.
pub fn errand(i: usize, j: usize) -> (Vec2, Vec2) {
    let Some(plan) = plan(i) else {
        let a = (j as f32 + 0.5) * std::f32::consts::TAU / 9. + 0.35;
        let d = vec2(a.cos(), a.sin());
        return (by(i) + d * 28., d.perp());
    };
    let line = plan.streets[j % 4].1;
    let k = 1 + (j / 4) % (line.len() - 2);
    let (a, b) = (v(line[k]), v(line[k + 1]));
    (by(i) + a.lerp(b, 0.5), b - a)
}
/// The tower object under an arch, and the top of the channel above its foot.
pub const PIER: f32 = 0.7;
const CHANNEL: f32 = 7.;
/// Foot of every pier. The ground hides what is below it, so the channel stays level.
pub(super) const FOOT: f32 = 10. + CHANNEL - 0.95 - 9. * PIER;

/// Chimneys, walls and everything else that stands in the yards.
pub fn pieces() -> &'static [Piece] {
    static ALL: OnceLock<Vec<Piece>> = OnceLock::new();
    ALL.get_or_init(|| {
        let mut out = vec![];
        for i in 0..4 {
            let Some(plan) = plan(i) else { continue };
            let seat = |q: Vec2| { let p = by(i) + q; vec3(p.x, surface_floor(p.x, p.y), p.y) };
            for h in houses(i).unwrap() {
                // Behind the ridge, so that the oven's flue runs up through the roof.
                let back = -vec2(h.yaw.sin(), h.yaw.cos());
                let (r, tall, away) = match h.house {
                    House::Oven => (1.95, 10.9, 0.), House::Forge => (1.8, 11.4, 0.),
                    House::Inn => (1.05, 10.4, 0.9), House::Cottage => (0.8, 7.6, 0.7), House::Barn => continue,
                };
                let q = h.at - by(i) + back * away * h.s;
                out.push(Piece { kind: Kind::Chimney, at: seat(q), rot: 0., half: vec2(r, 0.), tall });
            }
            for line in plan.walls {
                for w in line.windows(2) {
                    let (a, b) = (v(w[0]), v(w[1]));
                    let d = b - a;
                    // Short stretches step down a slope instead of floating over it.
                    let n = (d.length() / 2.4).ceil();
                    for k in 0..n as usize {
                        let q = a.lerp(b, (k as f32 + 0.5) / n);
                        out.push(Piece { kind: Kind::Wall, at: seat(q), rot: d.y.atan2(d.x), half: vec2(d.length() / n * 0.5 + 0.05, 0.24), tall: 1.05 });
                    }
                }
            }
            for &(kind, q, rot) in plan.things {
                let (half, tall) = match kind {
                    Kind::Table => (vec2(1.05, 0.48), 0.86), Kind::Barrel => (vec2(0.42, 0.), 0.98),
                    Kind::Logs => (vec2(1.2, 0.42), 1.25), Kind::Cart => (vec2(1.35, 0.78), 1.15),
                    _ => (vec2(0.85, 0.42), 0.75),
                };
                out.push(Piece { kind, at: seat(v(q)), rot, half, tall });
            }
            // One level channel from the hill to the square.
            let level = 10. + CHANNEL;
            for (&a, &b) in std::iter::once(&plan.spring).chain(plan.piers).zip(plan.piers) {
                let (a, b) = (v(a), v(b));
                let (d, mid) = (b - a, by(i) + (a + b) * 0.5);
                out.push(Piece { kind: Kind::Deck, at: vec3(mid.x, level - 0.95, mid.y), rot: d.y.atan2(d.x), half: vec2(d.length() * 0.5 + 0.6, 0.85), tall: 1.2 });
            }
            if let [.., a, b] = plan.piers {
                let q = v(*b) + (v(*b) - v(*a)).normalize() * 2.9;
                out.push(Piece { kind: Kind::Basin, at: seat(q), rot: 0., half: vec2(1.7, 0.), tall: 0.62 });
            }
        }
        out
    })
}
pub fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if near(vec2(p.x, p.z), 160.).is_none() || ar_under(p.y) || p.y > 125. { return; }
    out.extend(pieces().iter().map(Piece::solid).filter(|h| h.avst(p.x, p.z).0 < r));
}

fn orchard(i: usize) -> impl Iterator<Item = Obj> {
    plan(i).into_iter().flat_map(move |plan| plan.trees.iter().enumerate().map(move |(k, &(q, s))| {
        let p = by(i) + v(q);
        Obj { sort: Objekt::Lov, pos: vec3(p.x, hojd(p.x, p.y) - 0.15, p.y), s, rot: k as f32 * 2.4, id: 0xd500_0000 + (i * 64 + k) as u32 }
    }))
}
/// A tree somebody planted for its blossom.
pub fn blossom(o: &Obj) -> bool { o.sort == Objekt::Lov && o.id & 0xfff0_0000 == 0xd500_0000 }
/// Trees in the yards. They come after every older object.
pub(super) fn add_to(objects: &mut Vec<(bool, Obj)>) {
    for i in 0..4 {
        objects.extend(orchard(i).map(|o| (false, o)));
        for (k, h) in houses(i).unwrap_or_default().iter().enumerate().skip(9) {
            let pos = vec3(h.at.x, hojd(h.at.x, h.at.y), h.at.y);
            objects.push((false, Obj { sort: Objekt::Hydda, pos, s: h.s, rot: -h.yaw, id: 0xd500_0800 + (i * 64 + k) as u32 }));
        }
    }
}

/// Whoever logged out on the old lawn must not wake inside a wall.
/// Moves to the nearest open ground, and leaves everybody else alone.
pub fn restore(p: Vec3) -> Vec3 {
    if ar_under(p.y) || p.y > 125. { return p; }
    let Some(i) = (0..4).find(|&i| plan(i).is_some() && by(i).distance(vec2(p.x, p.z)) < 150.) else { return p };
    let cyl = |q: Vec2, r: f32, y: f32, tall: f32| Hinder::cyl(q.x, q.y, r, y - 0.8, y + tall);
    let solid: Vec<Hinder> = pieces().iter().map(Piece::solid)
        .chain(houses(i).unwrap().iter().map(|h| cyl(h.at, 2.6 * h.s, surface_floor(h.at.x, h.at.y), 3.4 * h.s)))
        .chain((0..).map_while(|n| pier(i, n)).map(|q| cyl(q, 2.2 * PIER, FOOT, 9. * PIER)))
        .chain(orchard(i).filter_map(|o| o.hinder())).collect();
    let body = crate::kropp::MANNISKA;
    let free = |q: Vec3| !solid.iter().any(|h| h.y0 < q.y + body.h && h.y1 > q.y && h.avst(q.x, q.z).0 < body.r);
    if free(p) { return p; }
    (1..40).flat_map(|n| (0..16).map(move |k| {
        let (s, c) = (k as f32 * std::f32::consts::TAU / 16.).sin_cos();
        let q = vec2(p.x, p.z) + vec2(c, s) * n as f32 * 0.5;
        vec3(q.x, surface_floor(q.x, q.y), q.y)
    })).find(|&q| free(q)).unwrap_or(p)
}

#[cfg(test)]
mod test {
    use super::*;
    /// The first four camp fires and the length of the list before the villages were laid out.
    const LAYOUT: &[usize] = &[20, 31, 32, 55, 5000];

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
        for i in 0..4 {
            let Some(plan) = plan(i) else { continue };
            let home = by(i);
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
                        assert!(blocked.is_empty(), "{q} {blocked:?}");
                        if let Some(l) = last { assert!((p.y - l.y).abs() < 0.42 * l.distance(p).max(0.2), "steep at {q}"); }
                        last = Some(p);
                    }
                }
            }
            let houses = houses(i).unwrap();
            for (n, h) in houses.iter().enumerate().filter(|(_, h)| h.at.distance(home) < 84.) {
                let r = 2.6 * h.s;
                let front = h.at + vec2(h.yaw.sin(), h.yaw.cos()) * (r + 2.);
                assert!(off_street(h.at) > r - 0.6, "house {n} stands in the street");
                assert!(off_street(front) < 4.5, "house {n} has no street, {} m", off_street(front));
                for o in &houses[..n] { assert!(o.at.distance(h.at) > r + 2.6 * o.s, "house {n} overlaps"); }
                let level = |q: Vec2| world.hojd(q.x, q.y, false);
                assert!((level(front) - level(h.at)).abs() < 1., "house {n} door {} m off the street", level(front) - level(h.at));
            }
            // A bend hides what comes next: no gate sees another across the square.
            for s in &plan.streets[..4] { let d = v(s.1[s.1.len() - 1]); assert!(d.length() > 40.); }
        }
    }

    #[test]
    fn people_and_old_objects_keep_their_places() {
        let world = Varld::ny();
        let clear = |q: Vec2, r: f32, what: &str| {
            let blocked = solids(&world, vec3(q.x, world.hojd(q.x, q.y, false), q.y), r);
            assert!(blocked.iter().all(|h| h.y1 - h.y0 < 2.), "{what} {q} {blocked:?}");
        };
        for i in 0..4 {
            for k in 0..8 { clear(neighbour(i, k), 0.4, "neighbour"); }
            for j in 0..9 { clear(errand(i, j).0, 0.5, "errand"); }
            let start = crate::uppdrag::start(i as u8 + 1).unwrap();
            clear(vec2(start.x, start.z), 1.2, "start");
            assert!((world.hojd(start.x, start.z, false) - 10.).abs() < 0.6);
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
        for i in (0..4).filter(|&i| plan(i).is_some()) {
            for (x, z) in (-44..=44).step_by(4).flat_map(|x| (-44..=44).step_by(4).map(move |z| (x as f32, z as f32))) {
                let q = by(i) + vec2(x, z);
                let p = restore(vec3(q.x, world.hojd(q.x, q.y, false).max(10.), q.y));
                assert!(p.y >= world.hojd(p.x, p.z, false) - 0.05);
                assert!(solids(&world, p, 0.35).is_empty(), "{x} {z} wakes in {:?}", solids(&world, p, 0.35));
                assert!(p.distance(vec3(q.x, p.y, q.y)) < 20.);
            }
        }
    }
}
