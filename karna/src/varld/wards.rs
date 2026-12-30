//! Routes out of the twelve sea gates. Heights, bridge decks and buildings
//! are expressed in the same frame on both sides of the network.
use super::{Hinder, Vec2, Vec3, YTTRE, lerp, mjuk, vec2, vec3};
use std::sync::OnceLock;

mod districts;
pub use districts::{district, District, Flock, Screen};

const NAMES: [&str; 12] = [
    "The Whale Steps",
    "Pennyreed",
    "The Wind Court",
    "Saltmirror",
    "High Trestle",
    "Cracklewick",
    "Clinker Hill",
    "Cistern Row",
    "Pearwood",
    "The Reed Exchange",
    "Needle House",
    "The Blue Moraine",
];
pub struct Ward {
    pub index: usize,
    pub name: &'static str,
    pub centre: Vec2,
    pub right: Vec2,
    pub back: Vec2,
    pub y: f32,
    approach: f32,
}
impl Ward {
    pub fn point(&self, x: f32, z: f32) -> Vec3 {
        let q = self.centre + x * self.right + z * self.back;
        vec3(q.x, self.y, q.y)
    }
    fn local(&self, p: Vec2) -> Vec2 {
        let d = p - self.centre;
        vec2(d.dot(self.right), d.dot(self.back))
    }
    // Leave the old lookout standing on the axis. Carts pass to its side.
    pub fn lane(&self, z: f32) -> f32 {
        let turn = [6., -9., 12., 0., -13., 15., -16., 5., 18., -7., 11., -12.][self.index];
        5.3 * mjuk(183., 201., z) * mjuk(217., 209., z)
            + turn * mjuk(55., 103., z) * mjuk(187., 144., z)
    }
    fn grade(&self, z: f32) -> f32 {
        let t = if self.span().is_some() {
            0.5 * (mjuk(192., 146., z) + mjuk(98., 52., z))
        } else {
            mjuk(192., 54., z)
        };
        lerp(self.approach, self.y, t)
    }
    fn deck_material(&self) -> super::Mark {
        if matches!(self.index, 2 | 5 | 9 | 11) { super::Mark::Sten } else { super::Mark::Tra }
    }
    // Deck centre, half width, half length. The river occupies the ground
    // mesh. The bridge is a separate solid so people can pass beneath it.
    pub fn span(&self) -> Option<(Vec3, f32, f32)> {
        let (w, l) = match self.index {
            1 => (2.6, 18.),
            2 => (3.1, 18.),
            4 => (2.8, 20.),
            5 => (3.7, 18.),
            8 => (2.45, 18.),
            9 => (4.2, 19.),
            10 => (2.7, 19.),
            11 => (3.2, 18.),
            _ => return None,
        };
        let mut p = self.point(self.lane(122.), 122.);
        p.y = (self.y + self.approach) * 0.5;
        Some((p, w, l))
    }
    fn road(&self, q: Vec2) -> f32 {
        let z = q.y.clamp(-20., 216.);
        let lane = vec2(self.lane(z), z).distance(q);
        if q.y.abs() > 50. {
            return lane;
        }
        let cross = (q.x.abs() - 30.).max(0.);
        [-12., 10., 32.]
            .iter()
            .fold(lane, |d, r| d.min(vec2(cross, q.y - r).length()))
    }
}

pub fn all() -> &'static [Ward] {
    static WARDS: OnceLock<Vec<Ward>> = OnceLock::new();
    WARDS.get_or_init(|| {
        YTTRE
            .iter()
            .enumerate()
            .map(|(index, ort)| {
                // Beyond the fracture, follow the drovers' pass instead of
                // filling the quarry lake or changing the old rail crossing.
                let (start, back, approach) = if index == 4 {
                    (super::cairnfall::ROAD[3], vec2(0.73, 0.68).normalize(), 84.)
                } else {
                    (
                        ort.mal(1),
                        (ort.mitt - ort.mal(1)).normalize(),
                        ort.outer_grade(),
                    )
                };
                let rise = [25., 4., 22., 0., 16., 14., 21., 3., 15., 3., 20., 20.][index];
                Ward {
                    index,
                    name: NAMES[index],
                    centre: start - back * 216.,
                    right: vec2(back.y, -back.x),
                    back,
                    y: approach + rise,
                    approach,
                }
            })
            .collect()
    })
}
// The Salt Steps: a second quarter beyond Saltmirror's west street.
// The first seven properties retain their original door IDs and positions.
const SALT_RIM: [Vec2; 11] = [
    vec2(0., 104.),
    vec2(-45., 104.),
    vec2(-96., 84.),
    vec2(-140., 60.),
    vec2(-140., -45.),
    vec2(-116., -76.),
    vec2(-96., -76.),
    vec2(-52., -65.),
    vec2(-48., -24.),
    vec2(-48., 47.),
    vec2(0., 47.),
];
const SALT_SPINE: [Vec2; 2] = [
    vec2(-96., 84.),
    vec2(-96., -90.),
];
const SALT_CROSS: [Vec2; 2] = [
    vec2(-140., 4.),
    vec2(-48., 4.),
];

fn salt_road(q: Vec2) -> f32 {
    SALT_RIM.windows(2).chain(SALT_SPINE.windows(2)).chain(SALT_CROSS.windows(2))
        .map(|w| super::segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
fn salt_bounds(q: Vec2, margin: f32) -> bool {
    q.x >= -158. - margin && q.x <= -39. + margin && q.y.abs() <= 126. + margin
}
pub fn salt_quarter_contains(p: Vec2) -> bool {
    salt_bounds(all()[3].local(p), 0.)
}
fn salt_quarter_grade(w: &Ward, q: Vec2, old: f32) -> f32 {
    if !salt_bounds(q, 4.) { return old; }
    let blend = mjuk(158., 144., -q.x) * mjuk(126., 112., q.y.abs())
        * mjuk(39., 55., -q.x);
    let terrace = w.y + 4. * mjuk(40., 68., -q.x);
    lerp(old, terrace, blend)
}
pub(super) fn salt_quarter_objects(objects: &mut Vec<(bool, super::Obj)>) {
    use super::Objekt::*;
    let w = &all()[3];
    for (n, (sort, x, z, s)) in [
        (Torn, -128., 90., 2.4),
        (Torn, -129., -91., 2.1),
        (Obelisk, -111., 91., 1.3),
        (Glodlok, -111., 10., 1.2),
        (Glodlok, -80., 11., 1.2),
        (Glodlok, -106., -87., 1.1),
        (Palm, -62., 75., 1.6),
        (Sten, -120., -10., 1.4),
        (Lager, -131., 16., 1.),
        (Lager, -61., 18., 1.),
    ].into_iter().enumerate() {
        let p = w.point(x, z);
        let q = (vec2(p.x, p.z) * 0.5).round() * 2.;
        objects.push((false, super::Obj {
            sort, pos: vec3(q.x, super::hojd(q.x, q.y), q.y),
            s, rot: w.right.y.atan2(w.right.x), id: 0xe200_3580 + n as u32,
        }));
    }
}

// The High Moor: a sheltered shoulder above the Whale Steps.
const MOOR_RIM: [Vec2; 10] = [
    vec2(6., 104.),
    vec2(-44., 104.),
    vec2(-85., 85.),
    vec2(-104., 76.),
    vec2(-143., 58.),
    vec2(-143., -60.),
    vec2(-104., -86.),
    vec2(-70., -65.),
    vec2(-70., 48.),
    vec2(0., 48.),
];
const MOOR_SPINE: [Vec2; 2] = [
    vec2(-104., 76.),
    vec2(-104., -88.),
];
const MOOR_CROSS: [Vec2; 2] = [
    vec2(-143., -8.),
    vec2(-70., -8.),
];

fn moor_road(q: Vec2) -> f32 {
    MOOR_RIM.windows(2).chain(MOOR_SPINE.windows(2)).chain(MOOR_CROSS.windows(2))
        .map(|w| super::segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
fn moor_bounds(q: Vec2, margin: f32) -> bool {
    q.x >= -160. - margin && q.x <= -38. + margin && q.y >= -138. - margin && q.y <= 126. + margin
}
pub fn moor_contains(p: Vec2) -> bool {
    moor_bounds(all()[0].local(p), 0.)
}
fn moor_grade(w: &Ward, q: Vec2, old: f32) -> f32 {
    if !moor_bounds(q, 4.) { return old; }
    let blend = mjuk(160., 146., -q.x) * mjuk(38., 76., -q.x)
        * mjuk(-138., -111., q.y) * mjuk(126., 90., q.y);
    // Eight metres above the old ward; feather into the uncut ridge.
    lerp(old, w.grade(q.y) + 8., blend)
}
pub(super) fn moor_objects(objects: &mut Vec<(bool, super::Obj)>) {
    use super::Objekt::*;
    let w = &all()[0];
    for (n, (sort, x, z, s)) in [
        (Torn, -126., 82., 2.1),
        (Obelisk, -118., 57., 1.4),
        (Gran, -130., 43., 1.7),
        (Gran, -132., 32., 1.2),
        (Gran, -84., 40., 1.5),
        (Glodlok, -114., -16., 1.2),
        (Glodlok, -93., 1., 1.2),
        (Gran, -84., 65., 1.4),
        (Torn, -143., -89., 1.8),
        (Gran, -55., 84., 1.5),
        (Gran, -58., 70., 1.3),
    ].into_iter().enumerate() {
        let p = w.point(x, z);
        let q = (vec2(p.x, p.z) * 0.5).round() * 2.;
        objects.push((false, super::Obj {
            sort, pos: vec3(q.x, super::hojd(q.x, q.y), q.y),
            s, rot: w.right.y.atan2(w.right.x), id: 0xe200_3590 + n as u32,
        }));
    }
}

// The Graft Court grows around an orchard rather than another market square.
// Two roads from Pearwood meet behind the press, with a shorter working lane.
const GRAFT_RIM: [Vec2; 12] = [
    vec2(0., 50.),
    vec2(42., 50.),
    vec2(65., 57.),
    vec2(101., 57.),
    vec2(130., 38.),
    vec2(137., 10.),
    vec2(130., -28.),
    vec2(105., -55.),
    vec2(69., -55.),
    vec2(49., -32.),
    vec2(42., -20.),
    vec2(0., -20.),
];
const GRAFT_LANE: [Vec2; 4] = [
    vec2(101., 57.),
    vec2(98., 22.),
    vec2(98., -25.),
    vec2(105., -55.),
];

fn graft_road(q: Vec2) -> f32 {
    GRAFT_RIM.windows(2).chain(GRAFT_LANE.windows(2))
        .map(|w| super::segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
fn graft_bounds(q: Vec2, margin: f32) -> bool {
    q.x >= 38. - margin && q.x <= 157. + margin
        && q.y >= -82. - margin && q.y <= 83. + margin
}
pub fn graft_contains(p: Vec2) -> bool {
    graft_bounds(all()[8].local(p), 0.)
}
fn graft_grade(w: &Ward, q: Vec2, old: f32) -> f32 {
    if !graft_bounds(q, 4.) { return old; }
    // A raised, dry working terrace on the upstream side of The Pip.
    // The existing spring, crossing and tidal channel keep their own profiles.
    let blend = mjuk(38., 66., q.x) * mjuk(157., 134., q.x)
        * mjuk(-82., -64., q.y) * mjuk(83., 65., q.y);
    lerp(old, w.y + 4., blend)
}
pub(super) fn graft_objects(objects: &mut Vec<(bool, super::Obj)>) {
    use super::Objekt::*;
    let w = &all()[8];
    for (n, (sort, x, z, s)) in [
        (Lov, 57., 11., 1.3),
        (Lov, 61., -5., 1.4),
        (Lov, 61., -20., 1.1),
        (Lov, 57., 30., 1.1),
        (Lov, 145., 5., 1.3),
        (Obelisk, 119., 60., 1.),
        (Glodlok, 87., -2., 0.9),
        (Torn, 147., -28., 1.8),
        (Lov, 67., 39., 1.1),
        (Lov, 66., -35., 1.2),
        (Lov, 144., 18., 1.4),
        (Lov, 141., -12., 1.25),
    ].into_iter().enumerate() {
        let p = w.point(x, z);
        let q = (vec2(p.x, p.z) * 0.5).round() * 2.;
        objects.push((false, super::Obj {
            sort, pos: vec3(q.x, super::hojd(q.x, q.y), q.y),
            s, rot: w.right.y.atan2(w.right.x), id: 0xe200_8580 + n as u32,
        }));
    }
}

pub(super) fn road_distance(i: usize, p: Vec2) -> f32 {
    let w = &all()[i];
    if w.centre.distance_squared(p) > 300. * 300. {
        return f32::INFINITY;
    }
    let q = w.local(p);
    match i { 0 => w.road(q).min(moor_road(q)), 3 => w.road(q).min(salt_road(q)), 8 => w.road(q).min(graft_road(q)), _ => w.road(q) }
}
pub(super) fn clear(i: usize, p: Vec2, margin: f32) -> bool {
    let w = &all()[i];
    let q = w.local(p);
    if i == 3 && (salt_bounds(q, margin) || salt_road(q) < 7. + margin) { return true; }
    if i == 0 && (moor_bounds(q, margin) || moor_road(q) < 7. + margin) { return true; }
    if i == 8 && (graft_bounds(q, margin) || graft_road(q) < 7. + margin) { return true; }
    let site = district(i).offset;
    let entry = vec2(w.lane(site.y - 5.),site.y - 5.);
    q.abs().max_element() < 50. + margin || w.road(q) < 7. + margin
        || w.edge(q) <= 1. + margin
        || super::segavst(q,entry,site - vec2(0.,5.)) < 4. + margin
}
pub(super) fn relief(i: usize, p: Vec2, old: f32, b: f32, c: f32) -> f32 {
    let w = &all()[i];
    let q = w.local(p);
    if q.y >= 209. || q.y <= -156. || q.x.abs() >= 166. {
        return old;
    }
    let blend = mjuk(166., 105., q.x.abs()) * mjuk(-156., -81., q.y) * mjuk(209., 188., q.y);
    let dx = q.x - w.lane(q.y);
    // At the old high pass the inn and the western switchback
    // flank the junction. Cut only the width of the connecting road.
    let blend = if i == 4 {
        blend * mjuk(34., 12., dx.abs()).max(mjuk(162., 136., q.y))
    } else {
        blend
    };
    let street = mjuk(8., 42., dx.abs()) * mjuk(47., 78., q.abs().max_element());
    let fold = (q.x * 0.039 + b * 2.7).sin();
    let ridge = (1. - (2. * b - 1.).abs()).powi(3);
    let knoll = (q.y * 0.041 + fold).cos();
    let rock = 2.2 * (c - 0.5);
    let shoulder = match i {
        0 => 41. * ridge + 12. * mjuk(0.4, 0.55, b) + rock,
        1 => -7. + 3. * fold + 1.6 * knoll,
        2 => 45. * mjuk(0.41, 0.5, b) + 10. * knoll + rock,
        3 => 0.42 * fold + 0.12 * knoll,
        4 => 40. * ridge - 27. + 4. * rock + 10. * knoll,
        5 => 12. * fold + 16. * mjuk(0.35, 0.5, knoll) + 2. * rock,
        6 => 33. * mjuk(0.15, 0.44, fold) - 20. * mjuk(0.55, 0.87, fold) + rock,
        7 => 1.5 * fold + 0.6 * knoll - 6. * mjuk(0.64, 0.9, b),
        8 => 7. * fold + 5. * knoll + 5. * (b - 0.5),
        9 => -6. + 1.8 * knoll + 1.3 * fold,
        10 => 70. * mjuk(0.54, 0.72, b) + rock,
        _ => 41. * ridge - 9. * knoll + rock,
    };
    let y = (w.grade(q.y) + street * shoulder).min(116.);
    let shoulder = lerp(old, y, blend);
    // The short loading terrace follows the road grade at its centre.
    // Feather the cut into rough ground, leaving the old road intact.
    let cut = mjuk(10., 0., w.edge(q)) * mjuk(6., 12., dx.abs());
    let site = district(i).offset;
    let terrace = lerp(shoulder, w.grade(site.y), cut);
    let walk = q.y - (site.y - 5.);
    let side = (q.x - w.lane(q.y)) * site.x.signum();
    let run = (site.x - w.lane(q.y)).abs();
    let track = mjuk(8., 2.8, walk.abs()) * mjuk(3., 9., side) * mjuk(7., 1., side - run);
    let track_height = lerp(w.grade(q.y), w.grade(site.y), mjuk(3., run - 4., side));
    let result = lerp(terrace, track_height, track);
    match i { 0 => moor_grade(w, q, result), 3 => salt_quarter_grade(w, q, result), 8 => graft_grade(w, q, result), _ => result }
}

pub fn obstacles(p: Vec3, r: f32, _absent: &dyn Fn(u32) -> bool, out: &mut Vec<Hinder>) {
    for lot in nearby(p, r) {
        lot.collision(p, r, _absent, out);
    }
    let pos = vec2(p.x, p.z);
    if p.y < -20. || pos.length_squared() < (2900. - r).powi(2) {
        return;
    }
    let w = &all()[super::bygd(pos)];
    if pos.distance_squared(w.centre) > (168. + r).powi(2) {
        return;
    }
    let screen = w.screen();
    if screen.avst(p.x,p.z).0 < r {
        out.push(screen);
    }
    if let Some((mid, width, length)) = w.span() {
        let angle = w.right.y.atan2(w.right.x);
        let mut push = |h: Hinder| {
            if h.avst(p.x, p.z).0 < r {
                out.push(h);
            }
        };
        push(Hinder {
            surface: w.deck_material(),
            ..Hinder::lada(mid.x, mid.z, width, length, angle, mid.y - 0.48, mid.y)
        });
        for sign in [-1., 1.] {
            let at = vec2(mid.x, mid.z) + w.right * sign * (width - 0.1);
            push(Hinder::lada(
                at.x,
                at.y,
                0.1,
                length,
                angle,
                mid.y,
                mid.y + 1.04,
            ));
        }
    }
}

// A normal sampled from the banks below can trigger climbing on a
// level deck. Only feet on the deck should feel the timber or stone.
pub fn deck(p: Vec3) -> Option<super::Mark> {
    let pos = vec2(p.x, p.z);
    if p.y < 1. || p.y > 119. || pos.length_squared() < 2900. * 2900. {
        return None;
    }
    let w = &all()[super::bygd(pos)];
    let (mid, width, length) = w.span()?;
    let q = w.local(pos);
    ((p.y - mid.y).abs() <= 0.55
        && (q.x - w.lane(122.)).abs() <= width + 0.15
        && (q.y - 122.).abs() <= length + 0.35)
        .then_some(w.deck_material())
}

// Short spurs from the four starting settlements, on the side opposite
// the dungeon track. Keep the existing village rings and their IDs.
pub fn home(i: usize) -> (Vec2, Vec2) {
    let v = super::by(i);
    let back = v.normalize().perp();
    (v - back * 104., back)
}
pub(super) fn home_lane(p: Vec2) -> f32 {
    if !(460. * 460. ..720. * 720.).contains(&p.length_squared()) {
        return f32::INFINITY;
    }
    let i = if p.x.abs() > p.y.abs() {
        if p.x > 0. { 3 } else { 1 }
    } else if p.y > 0. {
        0
    } else {
        2
    };
    let (a, b) = home(i);
    let q = p - a;
    let x = q.dot(b.perp()).abs();
    let z = q.dot(b);
    let lane = vec2(x, z - z.clamp(-10., 60.)).length();
    let courtyard = (vec2(x, z).abs() - vec2(24., 20.)).max(Vec2::ZERO).length();
    lane.min(courtyard)
}

use crate::data::{Sak, VARA};
const DOOR_BASE: u32 = 0xeaa0_0000;

pub struct Lot {
    pub id: u32,
    pub theme: usize,
    pub kind: u8,
    pub centre: Vec3,
    pub back: Vec2,
    pub width: f32,
    pub depth: f32,
    pub height: f32,
}
impl Lot {
    pub fn point(&self, x: f32, z: f32) -> Vec3 {
        let d = self.back * z - self.back.perp() * x;
        self.centre + vec3(d.x, 0., d.y)
    }
    fn local(&self, p: Vec3) -> Vec2 {
        let d = vec2(p.x - self.centre.x, p.z - self.centre.z);
        vec2(-d.dot(self.back.perp()), d.dot(self.back))
    }
    pub fn threshold(&self, p: Vec3) -> bool {
        let q = self.local(p);
        (p.y - self.centre.y).abs() < 3.65 && q.x.abs() < 2.4 && (q.y - self.depth).abs() < 1.9
    }
    pub fn name(&self) -> &'static str {
        if self.theme == 0 && (DOOR_BASE + 7..DOOR_BASE + 14).contains(&self.id) {
            return ["The Rope and Rime", "The Runners' Forge", "The Spare Mitten",
                "The Neighbour's Table", "The Second Sledge", "The High Fold", "The Watchman's Rest"]
                [(self.id - DOOR_BASE - 7) as usize];
        }
        if self.theme == 3 && self.id >= DOOR_BASE + 55 {
            return ["The White Scale", "The Bent Nail", "Clothkeeper's House",
                "The Shared Oven", "The Second Measure", "The Broad Stable",
                "The Awning House", "The Saltmaker's Rest", "The Returning Inn"]
                [(self.id - DOOR_BASE - 55) as usize];
        }
        if self.theme == 8 && (DOOR_BASE + 135..DOOR_BASE + 141).contains(&self.id) {
            return ["The Graft Exchange", "Hester's Orchard House", "The Shared Press", "The Pruning Forge", "The Apple Fold", "The Keeper's Rest"]
                [(self.id - DOOR_BASE - 135) as usize];
        }
        match self.kind {
            0 => [
                "The Antler Keep",
                "The Weavers’ House",
                "Court of the High Rope",
                "The Palace of Wells",
                "The Bell Castle",
                "The Glazier’s Hall",
                "The Red Foundry",
                "The Hall of Cisterns",
                "Pearwood Lodge",
                "The Commons",
                "The Glass Spire",
                "The Frost Keep",
            ][self.theme],
            1 => "Exchange",
            2 => "Smithy",
            3 => "Stable",
            4 => "Cottage",
            5 => "Cook tent",
            _ => "Inn",
        }
    }
    pub fn trade(&self) -> Option<(u16, Sak, u16, Sak)> {
        let local = [2, 1, 3, 2, 0, 2, 0, 1, 1, 1, 3, 2, 0, 1, 2, 3][self.theme];
        let code = 0x4000 + (self.id - DOOR_BASE) as u16;
        match self.kind {
            0 => Some((code, Sak::Tra, 3, VARA[local])),
            1 => Some((code, Sak::Bris, 5, VARA[local])),
            _ => None,
        }
    }
    fn collision(&self, p: Vec3, r: f32, open: &dyn Fn(u32) -> bool, out: &mut Vec<Hinder>) {
        let q = self.local(p);
        let (w, d, h) = (self.width, self.depth, self.height);
        if q.x.abs() > w + r + 0.2 || q.y.abs() > d + r + 0.2 {
            return;
        }
        let angle = (-self.back.x).atan2(self.back.y);
        let mut wall = |x, z, u, v, a, b| {
            let c = self.point(x, z);
            let block = Hinder::lada(c.x, c.z, u, v, angle, c.y + a, c.y + b);
            if block.avst(p.x, p.z).0 < r {
                out.push(block);
            }
        };
        for s in [-1., 1.] {
            wall(s * w, 0., 0.16, d + 0.16, -0.25, h);
            wall(s * (w + 1.6) * 0.5, d, (w - 1.6) * 0.5, 0.16, -0.25, h);
        }
        wall(0., -d, w, 0.16, -0.25, h);
        wall(0., d, 1.6, 0.16, if open(self.id) { 3.6 } else { -0.25 }, h);
        wall(0., 0., w + 0.18, d + 0.18, h, h + 0.36);
        wall(0., -d + 1.6, 1.65, 0.55, 0., 1.02);
    }
}

pub fn estates() -> &'static [Vec<Lot>] {
    static SETS: OnceLock<Vec<Vec<Lot>>> = OnceLock::new();
    SETS.get_or_init(|| {
        (0..16)
            .map(|theme| {
                let mut lots = Vec::new();
                let mut build = |kind, centre, back, width, depth, height| {
                    let id = DOOR_BASE + (theme as u32) * 16 + lots.len() as u32;
                    lots.push(Lot {
                        id,
                        theme,
                        kind,
                        centre,
                        back,
                        width,
                        depth,
                        height,
                    });
                };
                if theme >= 12 {
                    let (c, b) = home(theme - 12);
                    let at = |x: f32, z: f32| {
                        let p = c + b * z - b.perp() * x;
                        vec3(p.x, 10., p.y)
                    };
                    build(1, at(0., -13.), b, 6.8, 5., 5.2);
                    build(2, at(-17., 4.), -b.perp(), 6., 5., 6.4);
                    build(3, at(17., 4.), b.perp(), 7., 6., 5.6);
                } else {
                    let w = &all()[theme];
                    let h = [16., 10., 14., 16., 15., 12., 13., 12., 10., 11., 16., 14.][theme];
                    let offset = [-3., 6., 0., 0., 4., -4., -6., 4., -5., 0., 6., 0.][theme];
                    build(
                        0,
                        w.point(offset, -34.),
                        w.back,
                        13. + (theme % 5) as f32,
                        8. + (theme % 4) as f32,
                        h,
                    );
                    let sizes = [
                        (6.6, 5.6, 5.8),
                        (6., 5., 6.2),
                        (7.8, 6., 5.9),
                        (4.2, 4., 4.9),
                        (5.4, 5.6, 5.),
                        (7., 6., 7.3),
                    ];
                    // The trade, forge and stable do not always appear in the same
                    // order. Keep the low street free for livestock and handcarts.
                    for j in 0..6 {
                        let side = if j % 2 == 0 { -1. } else { 1. };
                        let slot = ((if theme % 2 == 1 { 5 - j } else { j }) + theme) % 6;
                        let x = side * (20. + ((theme * 3 + j * 7) % 11) as f32);
                        let z = [-12., 10., 32.][j / 2] + ((j * 5 + theme * 3) % 5) as f32 - 2.;
                        let (u, v, h) = sizes[slot];
                        build(1 + slot as u8, w.point(x, z), -side * w.right, u, v, h);
                    }
                    if theme == 0 {
                        for (kind, x, z, bx, bz, width, depth, height) in [
                            (1, -86., -51., -1., 0., 6.6, 5.6, 6.2),
                            (2, -123., -51., 1., 0., 6., 5., 7.2),
                            (4, -86., -29., -1., 0., 4.7, 4.4, 5.6),
                            (5, -123., -29., 1., 0., 5.4, 5.6, 5.5),
                            (1, -86., 18., -1., 0., 7.2, 5.5, 6.4),
                            (3, -123., 18., 1., 0., 7.8, 6., 6.1),
                            (6, -104., -100., 0., 1., 8., 7.8, 12.4),
                        ] {
                            let mut centre = w.point(x, z);
                            centre.y += 8.;
                            build(kind, centre, w.right * bx + w.back * bz, width, depth, height);
                        }
                    }
                    if theme == 3 {
                        for (kind, x, z, bx, bz, width, depth, height) in [
                            (1, -78., -48., -1., 0., 6.6, 5.6, 5.8),
                            (2, -115., -48., 1., 0., 6., 5., 6.8),
                            (4, -78., -24., -1., 0., 4.7, 4.4, 5.1),
                            (5, -115., -24., 1., 0., 5.4, 5.6, 5.),
                            (1, -78., 24., -1., 0., 7.2, 5.5, 6.2),
                            (3, -115., 24., 1., 0., 7.8, 6., 5.9),
                            (4, -78., 48., -1., 0., 5.4, 4.4, 5.4),
                            (4, -115., 48., 1., 0., 4.6, 4.6, 4.9),
                            (6, -96., -99., 0., 1., 8., 7.8, 10.2),
                        ] {
                            let mut centre = w.point(x, z);
                            centre.y += 4.;
                            build(kind, centre, w.right * bx + w.back * bz, width, depth, height);
                        }
                    }
                    if theme == 8 {
                        for (kind, x, z, bx, bz, width, depth, height) in [
                            (1, 79., 37., 1., 0., 6.6, 5.6, 6.),
                            (4, 78., 13., 1., 0., 4.7, 4.4, 5.),
                            (5, 78., -15., 1., 0., 5.4, 5.6, 5.),
                            (2, 115., 22., -1., 0., 6., 5., 6.8),
                            (3, 115., -9., -1., 0., 7.8, 6., 5.8),
                            (6, 83., -40., 1., 0., 6.5, 6., 9.7),
                        ] {
                            let mut centre = w.point(x, z);
                            centre.y += 4.;
                            build(kind, centre, w.right * bx + w.back * bz, width, depth, height);
                        }
                    }
                }
                lots
            })
            .collect()
    })
}
pub fn door(id: u32) -> Option<&'static Lot> {
    let i = id.checked_sub(DOOR_BASE)? as usize;
    if i >= 256 {
        return None;
    }
    estates().get(i / 16)?.get(i % 16)
}
fn nearby(p: Vec3, r: f32) -> &'static [Lot] {
    if p.y < -4. || p.y > 125. {
        return &[];
    }
    let v = vec2(p.x, p.z);
    let distance = v.length_squared();
    if distance > (2900. - r).powi(2) {
        let i = super::bygd(v);
        let reach = if matches!(i, 0 | 3 | 8) { 170. } else { 70. };
        if v.distance_squared(all()[i].centre) < (reach + r).powi(2) {
            return &estates()[i];
        }
    } else if distance > (500. - r).powi(2) && distance < (660. + r).powi(2) {
        for i in 0..4 {
            if v.distance_squared(home(i).0) < (38. + r).powi(2) {
                return &estates()[i + 12];
            }
        }
    }
    &[]
}
pub fn door_at(p: Vec3) -> Option<&'static Lot> {
    nearby(p, 0.).iter().find(|l| {
        let q = l.local(p);
        (p.y - l.centre.y).abs() < 1.6 && q.x.abs() < 1.92 && (q.y - l.depth).abs() < 2.15
    })
}
pub fn inside(p: Vec3) -> Option<&'static Lot> {
    nearby(p, 0.).iter().find(|l| {
        let q = l.local(p);
        (p.y - l.centre.y).abs() < 1.55 && q.x.abs() < l.width - 0.18 && q.y.abs() < l.depth - 0.18
    })
}
pub fn counter(p: Vec3) -> Option<&'static Lot> {
    inside(p).filter(|l| {
        let q = l.local(p);
        q.x.abs() < 2.15 && (q.y + l.depth - 1.6).abs() < 2.45
    })
}
pub fn across(a: Vec3, b: Vec3) -> bool {
    !nearby(a, a.distance(b)).is_empty() || !nearby(b, a.distance(b)).is_empty()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        DT,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::Varld,
    };

    #[test]
    fn each_load_breaks_sight_but_leaves_both_ends_open() {
        use crate::{instans::Rum,kropp::Omgivning,varld::Varld};
        let world=Varld::ny();
        let env=Omgivning {varld:&world,rum:&Rum::Varld,tid:0.,extra:&[],falt:&|_,_|None,borta:&|_|false};
        for w in all() {
            let at=w.yard()+Vec3::Y;
            let sight=vec3(w.back.x,0.,w.back.y)*2.1;
            for x in [-5.,0.,5.] {
                let p=at+vec3(w.right.x,0.,w.right.y)*x;
                assert_eq!(env.fri_sikt(p-sight,p+sight), x!=0., "{} at {x}",w.name);
            }
        }
    }

    #[test]
    fn every_threshold_is_dry_and_opens_to_a_real_room() {
        let world = Varld::ny();
        let mut ids = std::collections::BTreeSet::new();
        for lot in estates().iter().flatten() {
            assert!(ids.insert(lot.id));
            for x in [-lot.width, 0., lot.width] {
                for z in [-lot.depth, 0., lot.depth] {
                    let p = lot.point(x, z);
                    assert!(
                        (world.hojd(p.x, p.z, false) - p.y).abs() < 0.13,
                        "{} at {:?}",
                        lot.id,
                        p
                    );
                }
            }
            let start = lot.point(0., lot.depth + 1.6);
            let stop = lot.point(0., 3.1 - lot.depth);
            assert_eq!(door_at(start).unwrap().id, lot.id);
            assert_eq!(counter(stop).unwrap().id, lot.id);
            for open in [false, true] {
                let b = |id| open && id == lot.id;
                let env = Omgivning {
                    varld: &world,
                    rum: &Rum::Varld,
                    tid: 0.,
                    extra: &[],
                    falt: &|_, _| None,
                    borta: &b,
                };
                assert_eq!(env.fri_sikt(start + Vec3::Y, stop + Vec3::Y), open);
                let mut k = Kropp {
                    pos: start,
                    ork: 100.,
                    ..Default::default()
                };
                let steps = ((start.distance(stop) + 2.) / (DT * MANNISKA.ga)).ceil() as usize;
                for _ in 0..steps {
                    let d = stop - k.pos;
                    if d.length() < 0.3 || !open && k.vagg != Vec3::ZERO {
                        break;
                    }
                    steg(
                        &mut k,
                        &MANNISKA,
                        &Indata {
                            dir: vec2(d.x, d.z).normalize(),
                            ..Default::default()
                        },
                        &env,
                        false,
                        DT,
                    );
                    assert_eq!(k.lage, Lage::Mark, "{} {:?}", lot.id, k.pos);
                }
                if open {
                    assert!(
                        k.pos.distance(stop) < 0.3,
                        "{} stopped at {:?}, target {:?}",
                        lot.id,
                        k.pos,
                        stop
                    );
                } else {
                    assert!(lot.local(k.pos).y > lot.depth && k.vagg != Vec3::ZERO);
                }
            }
        }
        assert_eq!(ids.len(), 118);
    }

    #[test]
    fn high_moor_keeps_old_door_ids_and_two_approaches() {
        let w = &all()[0];
        let lots = &estates()[0];
        assert_eq!(lots.len(), 14);
        assert_eq!(lots[6].id, DOOR_BASE + 6);
        for (i, lot) in lots[7..].iter().enumerate() {
            assert_eq!(lot.id, DOOR_BASE + 7 + i as u32);
            assert_eq!(door(lot.id).unwrap().name(), lot.name());
            assert!(moor_contains(vec2(lot.centre.x, lot.centre.z)));
        }
        for route in [&MOOR_RIM[..], &MOOR_SPINE[..], &MOOR_CROSS[..]] {
            for pair in route.windows(2) {
                for i in 0..=100 {
                    let q = pair[0].lerp(pair[1], i as f32 / 100.);
                    let p = w.point(q.x, q.y);
                    assert!(super::super::hojd(p.x, p.z) > 1., "wet High Moor road at {q:?}");
                    assert!(road_distance(0, vec2(p.x,p.z)) < 0.03);
                }
            }
        }
    }

    #[test]
    fn salt_steps_two_approaches_and_nine_new_doors_keep_the_old_ids() {
        let w = &all()[3];
        let lots = &estates()[3];
        assert_eq!(lots.len(), 16);
        assert_eq!(lots[6].id, DOOR_BASE + 54);
        for (i, lot) in lots[7..].iter().enumerate() {
            assert_eq!(lot.id, DOOR_BASE + 55 + i as u32);
            assert_eq!(door(lot.id).unwrap().name(), lot.name());
            assert!(salt_quarter_contains(vec2(lot.centre.x, lot.centre.z)));
        }
        for route in [&SALT_RIM[..], &SALT_SPINE[..], &SALT_CROSS[..]] {
            for pair in route.windows(2) {
                let mut last: Option<f32> = None;
                for i in 0..=100 {
                    let q = pair[0].lerp(pair[1], i as f32 / 100.);
                    let p = w.point(q.x, q.y);
                    let h = super::super::hojd(p.x, p.z);
                    assert!(h > 1., "wet Salt Steps road at {q:?}");
                    if let Some(y) = last {
                        assert!((h - y).abs() < 0.8, "abrupt Salt Steps grade");
                    }
                    last = Some(h);
                }
            }
        }
    }

    #[test]
    fn graft_court_connects_pearwood_without_moving_old_doors() {
        let w = &all()[8];
        let lots = &estates()[8];
        assert_eq!(lots.len(), 13);
        assert_eq!(lots[6].id, DOOR_BASE + 134);
        for (i, lot) in lots[7..].iter().enumerate() {
            assert_eq!(lot.id, DOOR_BASE + 135 + i as u32);
            assert_eq!(door(lot.id).unwrap().name(), lot.name());
            assert!(graft_contains(vec2(lot.centre.x, lot.centre.z)));
        }
        for route in [&GRAFT_RIM[..], &GRAFT_LANE[..]] {
            for pair in route.windows(2) {
                for j in 0..=100 {
                    let q = pair[0].lerp(pair[1], j as f32 / 100.);
                    let p = w.point(q.x, q.y);
                    let pos = vec2(p.x,p.z);
                    assert!(super::super::hojd(p.x,p.z) > 1., "wet Graft Court road at {q:?}");
                    assert!(super::super::rivers::sample(pos).is_none());
                    assert!(road_distance(8, pos) < 0.03);
                }
            }
        }
    }

    #[test]
    fn a_salt_pan_woodland_and_mountain_have_different_relief() {
        // The Salt Steps occupy the west shoulder and Graft Court the
        // east one. Measure equally sized plots on the ungraded sides.
        let range = |i: usize, side: f32| {
            let w = &all()[i];
            let mut min = f32::INFINITY;
            let mut max = f32::NEG_INFINITY;
            for x in (66..=103).step_by(2) {
                for z in (-70..60).step_by(2) {
                    let p = w.point(side * x as f32, z as f32);
                    let y = super::super::hojd(p.x, p.z);
                    min = min.min(y);
                    max = max.max(y);
                }
            }
            max - min
        };
        let (salt, orchard, pass) = (range(3, 1.), range(8, -1.), range(4, 1.));
        eprintln!("Relief of equal plots in metres, salt {salt}, orchard {orchard}, pass {pass}");
        assert!(salt < 1.3 && (6.0..31.).contains(&orchard) && pass > orchard + 6.);
    }
}
