//! The spill above Old Kettle. Distances are in metres.
//! A cart road skirts the lip. The old haul line runs straight over it.
use super::*;

pub const LANE: [Vec2; 11] = [
    vec2(0., 570.),
    vec2(-55., 605.),
    vec2(-82., 626.),
    vec2(-102., 651.),
    vec2(-126., 684.),
    vec2(-147., 704.),
    vec2(-172., 716.),
    vec2(-205., 720.),
    vec2(-237., 723.),
    vec2(-261., 731.),
    vec2(-280., 744.),
];
pub const SPILL: [Vec2; 3] = [vec2(-82., 637.), vec2(-154., 696.), vec2(-201., 712.)];

pub fn on_road(start: Vec2, end: Vec2, t: f32) -> (Vec2, Vec2) {
    if start != by(0) || end != dungeon(0) {
        return (start.lerp(end, t), end - start);
    }
    let vertices = LANE.into_iter().chain([end]);
    let pairs = vertices.clone().zip(vertices.skip(1));
    let mut left = t.clamp(0., 1.) * pairs.clone().map(|(a, b)| a.distance(b)).sum::<f32>();
    for (a, b) in pairs {
        let len = a.distance(b);
        if left <= len {
            return (a.lerp(b, left / len), b - a);
        }
        left -= len;
    }
    (end, end - *LANE.last().unwrap())
}

pub(super) fn add_to(objects: &mut Vec<(bool, Obj)>) {
    for (i, p) in SPILL.into_iter().enumerate() {
        let face = [vec2(-74., 620.), vec2(-142., 699.), vec2(-194., 720.)][i] - p;
        objects.push((
            false,
            Obj {
                sort: Objekt::Spill,
                pos: vec3(p.x, hojd(p.x, p.y), p.y),
                s: 1.,
                rot: (-face.x).atan2(face.y),
                id: 0xd400_0000 + i as u32,
            },
        ));
    }
}

fn local(p: Vec2) -> Vec2 {
    let a = vec2(-0.844819, 0.535052);
    let delta = p - LANE[0];
    vec2(delta.dot(a), delta.dot(a.perp()))
}

#[inline]
pub fn nearby(p: Vec2) -> bool {
    (-285. ..=-38.).contains(&p.x) && (565. ..=797.).contains(&p.y)
}

pub(super) fn relief(p: Vec2, base: f32, road: f32) -> f32 {
    if !nearby(p) {
        return base;
    }
    let q = local(p);
    let edge = mjuk(70., 107., q.x) * mjuk(298., 264., q.x) * mjuk(62., 42., q.y.abs());
    if edge == 0. {
        return base;
    }
    let fold = |a: f32, b: f32, x: f32, y: f32| {
        let v = (q - vec2(a, b)) / vec2(x, y);
        (1. - v.length_squared()).max(0.).powi(2)
    };
    // Low slag heaps by the ruts, one eroded lip across the sightline,
    // a much taller spur beyond. The centre of the road stays passable.
    let lip = 8.85 * fold(202., 1., 51., 35.) + 19.5 * fold(189., 30., 43., 27.);
    let heaps = 2.2 * fold(131., -1., 16., 12.)
        + 3.1 * fold(167., -45., 29., 11.)
        + 1.8 * fold(244., -5., 17., 11.)
        + 1.35 * fold(245., -29., 14., 11.);
    let track = 6.6 + 0.74 * ((q.x - 112.) * 0.069).sin() + 0.38 * (q.x * 0.12).cos();
    let bank = mjuk(4.5, 15., road);
    let h = lerp(track.max(6.1), base.max(6.3) + lip + heaps, bank);
    let mut surface = lerp(base, h, edge);
    // Flat shelves at the supporting feet, including the surrounding grid vertices.
    for (site, level) in SPILL.into_iter().zip([6.65, 7.5, 6.67]) {
        let d = p.distance_squared(site);
        if d < 49. {
            surface = lerp(surface, level, mjuk(49., 12.25, d));
        }
    }
    // A spill follows a shallow grade even where the surrounding bank rises.
    // The bed is wider than a terrain triangle, so interpolation along its
    // centre cannot pick a vertex on the other side of a raised bank.
    let (t, across) = spill_line(p);
    let margin = ((-t).max(t - 1.) * 50.).max(0.);
    let blend = mjuk(8., 3.8, across) * mjuk(9., 3., margin);
    let bed = lerp(7.50, 6.67, mjuk(0.08, 0.92, t));
    lerp(surface, bed, blend)
}

fn spill_line(p: Vec2) -> (f32, f32) {
    let axis = SPILL[2] - SPILL[1];
    let d = p - SPILL[1];
    (
        d.dot(axis) / axis.length_squared(),
        d.dot(axis.perp()).abs() / axis.length(),
    )
}

// A strip of vitrified cinders runs down the fall line from the abandoned
// casting bed to the bell. Its edge is also a break in the fuel.
pub fn slag(p: Vec2) -> bool {
    if !nearby(p) {
        return false;
    }
    let (t, across) = spill_line(p);
    let width = 2.28 + 0.38 * (t * 31.).sin() + 0.48 * (t * 16.).cos();
    (0. ..=1.).contains(&t) && across < width
}

pub(super) fn clear(p: Vec2) -> bool {
    nearby(p)
        && (slag(p) || SPILL.iter().any(|q| q.distance_squared(p) < 18.) || {
            let q = local(p);
            (94. ..=287.).contains(&q.x) && q.y.abs() < 4.5
        })
}
