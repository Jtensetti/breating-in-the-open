//! Underfold excursions below northern and southern ports.
//! Landings and work paths use the same terrain sampler as the client.
//! New fixed IDs occupy previously unused slots in the coastal range.
use super::{Obj, Objekt, YTTRE, Vec2, Vec3, hojd, hojd_under, vec2, vec3};
use std::sync::OnceLock;
mod basins;
pub mod inkwell;
pub mod green_lid;
pub mod buried_mill;
pub mod silent_span;

#[derive(Clone, Copy, Debug)]
pub struct DeepSite {
    pub name: &'static str,
    pub camp: Vec3,
    pub landmark: Vec3,
    direction: Vec2,
}

fn ground(p: Vec2, below: bool) -> Vec3 {
    // Place on a native two-metre terrain vertex, not the continuous
    // surface between vertices. The same footing is used on both layers.
    let p = (p * 0.5).round() * 2.;
    let y = if below { hojd_under(p.x, p.y) } else { hojd(p.x, p.y) };
    vec3(p.x, y, p.y)
}

const PORTS: [usize; 6] = [0, 1, 2, 6, 7, 8];

/// The old freight shafts have reopened. Each landing shares the address of
/// its Reach harbour; none uses the central passage or changes its lock.
#[derive(Clone, Copy, Debug)]
pub struct RegionalLift {
    pub name: &'static str,
    pub top: Vec3,
    pub bottom: Vec3,
}

pub fn regional_lifts() -> &'static [RegionalLift; 6] {
    static LIFTS: OnceLock<[RegionalLift; 6]> = OnceLock::new();
    LIFTS.get_or_init(|| std::array::from_fn(|i| {
        let q = YTTRE[PORTS[i]].mitt;
        RegionalLift {
            name: ["Hullfast Lower Quay", "Pillowbank Lower Quay",
                "Easting Lower Quay", "Greasewater Lower Quay",
                "Ladles Lower Quay", "White Pippin Lower Quay"][i],
            top: ground(q, false),
            bottom: ground(q, true),
        }
    }))
}

pub(super) fn regional_pocket(p: Vec2) -> bool {
    PORTS.iter().any(|&port| p.distance_squared(YTTRE[port].mitt)
        <= super::FICKA_R.powi(2))
}

/// Blend the landing into the rock, leaving the nearby discovery and road
/// profiles alone. Never call hojd_under here: this is part of that sampler.
pub(super) fn station_grade(p: Vec2, original: f32) -> f32 {
    for &port in &PORTS {
        let q = YTTRE[port].mitt;
        let d = p.distance(q);
        if d < 10. {
            let floor = grade(q, super::under_base(q.x, q.y)) + relief(q);
            return original + (floor - original) * crate::brus::mjuk(10., 5., d);
        }
    }
    original
}

/// Paired lamps on both levels and a ring of brass markers below signal the
/// shaft and the end of shelter. Separate fixed slots preserve old harvest IDs.
pub(super) fn add_stations(objects: &mut Vec<(bool, Obj)>) {
    for (i, lift) in regional_lifts().iter().enumerate() {
        let base = 0xe200_0000 | ((PORTS[i] as u32) << 12) | 0x500;
        let q = YTTRE[PORTS[i]].mitt;
        for (n, (below, offset)) in [
            (false, vec2(-4., 0.)), (false, vec2(4., 0.)),
            (true, vec2(-4., 0.)), (true, vec2(4., 0.))
        ].into_iter().enumerate() {
            objects.push((below, Obj { sort: Glodlok, pos: ground(q + offset, below),
                s: 1.25, rot: 0., id: base + n as u32 }));
        }
        // Keep the walk out of the landing open: these rings do not collide.
        for n in 0..12u32 {
            let a = n as f32 * std::f32::consts::TAU / 12.;
            let p = vec2(lift.bottom.x, lift.bottom.z)
                + vec2(a.cos(), a.sin()) * super::FICKA_R;
            objects.push((true, Obj { sort: Ring,
                pos: vec3(p.x, hojd_under(p.x, p.y), p.y),
                s: 0.46, rot: a, id: base + 4 + n }));
        }
    }
}


pub fn deep_sites() -> &'static [DeepSite; 6] {
    static SITES: OnceLock<[DeepSite; 6]> = OnceLock::new();
    SITES.get_or_init(|| std::array::from_fn(|i| {
        let port = YTTRE[PORTS[i]];
        let delta = port.mal(0) - port.mitt;
        DeepSite {
            name: ["The Rib Vault", "The Green Lid", "The Silent Span", "The Buried Mill", "The Inkwell", "The Long Cell"][i],
            camp: ground(port.mitt + vec2(4., -4.), true),
            landmark: ground(port.mitt + delta * 0.36, true),
            direction: delta.normalize(),
        }
    }))
}

// The last rescue crews quarried stone here before leaving for Hullfast.
const RIB_RIM: [Vec2; 11] = [
    vec2(0., -44.),
    vec2(-30., -63.),
    vec2(-65., -81.),
    vec2(-112., -72.),
    vec2(-152., -42.),
    vec2(-168., 7.),
    vec2(-151., 58.),
    vec2(-116., 84.),
    vec2(-67., 77.),
    vec2(-30., 62.),
    vec2(0., 48.),
];
const RIB_SHORTCUT: [Vec2; 5] = [
    vec2(-65., -81.),
    vec2(-83., -43.),
    vec2(-97., -6.),
    vec2(-83., 34.),
    vec2(-67., 77.),
];
fn rib_distance(q: Vec2) -> f32 {
    RIB_RIM.windows(2).chain(RIB_SHORTCUT.windows(2))
        .map(|w| super::segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}
fn rib_local(p: Vec2) -> Vec2 {
    let o = YTTRE[PORTS[0]];
    let (_, end) = work_lane(PORTS[0]);
    let f = (end - o.mitt).normalize();
    let q = p - (end * 0.5).round() * 2.;
    vec2(q.dot(f.perp()), q.dot(f))
}
fn rib_grade(p: Vec2, original: f32, base: f32) -> f32 {
    use crate::brus::mjuk;
    let q = rib_local(p);
    if q.x > -12. || q.x < -210. || q.y.abs() > 125. { return original; }
    let rim = 18. * mjuk(35., 165., -q.x);
    let quarry = 13. * mjuk(58., 22., q.distance(vec2(-115., 4.)));
    let target = base + rim - quarry;
    let road = mjuk(29., 9., rib_distance(q));
    let yard = mjuk(48., 34., q.distance(vec2(-115., 4.)));
    original + (target - original) * road.max(yard) * mjuk(12., 35., -q.x)
}
fn rib_yard(p: Vec2, road_width: f32, yard_width: f32) -> bool {
    let q = rib_local(p);
    q.x < -12. && (rib_distance(q) < road_width || q.distance(vec2(-115., 4.)) < yard_width)
}

// Long Cell's eastern terraces form a separate orchard walk. The old
// central lane remains open to travellers who do not want the climb.
const CELL_WALK: [Vec2; 9] = [
    vec2(0., -54.),
    vec2(22., -68.),
    vec2(45., -70.),
    vec2(64., -52.),
    vec2(68., -18.),
    vec2(66., 20.),
    vec2(45., 48.),
    vec2(20., 60.),
    vec2(0., 55.),
];
fn cell_walk_distance(q: Vec2) -> f32 {
    CELL_WALK.windows(2).map(|w| super::segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

// West of the old Long Cell, the rescue road follows a broad ravine before
// climbing to the last watch. The two yards share the lower haul road.
const CELL_WEST_RIM: [Vec2; 15] = [
    vec2(0., -52.),
    vec2(-38., -74.),
    vec2(-110., -93.),
    vec2(-175., -125.),
    vec2(-258., -148.),
    vec2(-345., -135.),
    vec2(-415., -80.),
    vec2(-460., 0.),
    vec2(-428., 79.),
    vec2(-360., 142.),
    vec2(-272., 167.),
    vec2(-184., 148.),
    vec2(-108., 105.),
    vec2(-40., 73.),
    vec2(0., 56.),
];
const CELL_WEST_LOWER: [Vec2; 6] = [
    vec2(-175., -125.),
    vec2(-170., -55.),
    vec2(-214., -6.),
    vec2(-255., 20.),
    vec2(-272., 85.),
    vec2(-272., 167.),
];
const CELL_WEST_CROSS: [Vec2; 4] = [
    vec2(-255., 20.),
    vec2(-335., 18.),
    vec2(-405., 10.),
    vec2(-460., 0.),
];

// Three lamps lead off the rescue road to the kiln's first firebox.
// The furnace and its broken flue face an open fighting floor. Neither
// the guards' crossing nor the timber carts need to enter that floor.
const FIREBOX: Vec2 = vec2(-280., -62.);
const FIREBOX_TRACK: [Vec2; 4] = [
    CELL_WEST_RIM[4], vec2(-275., -123.), vec2(-271., -96.), FIREBOX,
];
const FIREBOX_WORKS: &[Piece] = &[
    (Glodlok, -267., -146., 1.6),
    (Glodlok, -282., -121., 1.4),
    (Glodlok, -264., -97., 1.1),
    (Smedja, -256., -58., 1.35),
    (Mur, -270., -40., 1.4),
    (Mur, -278., -41., 1.2),
    (Obelisk, -287., -42., 2.4),
];

pub fn cell_west_firebox() -> Vec3 {
    static HOME: OnceLock<Vec3> = OnceLock::new();
    *HOME.get_or_init(|| ground(cell_west_position(FIREBOX), true))
}

const CELL_WEST_WORKS: &[Piece] = &[
    (Obelisk, -478., -13., 4.4),
    (Obelisk, -467., 45., 3.6),
    (Torn, -372., 107., 2.7),
    (Hydda, -225., 39., 1.2),
    (Hydda, -221., 57., 1.1),
    (Smedja, -201., 33., 1.25),
    (Lager, -206., 54., 1.),
    (Stall, -240., 79., 1.25),
    (Hydda, -324., 40., 1.2),
    (Hydda, -344., 40., 1.05),
    (Lager, -324., 58., 1.),
    (Smedja, -345., 58., 1.2),
    (Stall, -367., 35., 1.2),
    (Mur, -211., 76., 1.4),
    (Mur, -222., 87., 1.3),
    (Mur, -353., 80., 1.6),
    (Mur, -368., 70., 1.4),
    (Svamptrad, -103., -57., 4.5),
    (Svamptrad, -129., -45., 5.5),
    (Svamptrad, -134., 37., 4.8),
    (Svamptrad, -165., 65., 5.8),
    (Svamptrad, -192., 97., 5.2),
    (Svamptrad, -300., -75., 4.),
    (Svamptrad, -330., -81., 5.6),
    (Svamptrad, -363., -57., 6.1),
    (Svamptrad, -375., -26., 4.9),
    (Svamptrad, -399., 39., 5.2),
    (Kristall, -295., -49., 2.),
    (Kristall, -310., -36., 1.5),
    (Kristall, -385., -46., 1.7),
    (Kristall, -400., -26., 2.1),
    (Kristall, -204., -93., 1.4),
    (Sten, -300., 111., 2.8),
    (Sten, -325., 104., 3.1),
    (Sten, -452., 104., 3.2),
    (Dod, -147., 11., 1.7),
    (Dod, -311., 82., 1.3),
    (Glodlok, -61., -57., 1.3),
    (Glodlok, -141., -89., 1.5),
    (Glodlok, -231., -122., 1.4),
    (Glodlok, -309., -113., 1.4),
    (Glodlok, -405., -110., 1.2),
    (Glodlok, -320., 170., 1.4),
    (Glodlok, -255., 62., 1.3),
    (Glodlok, -292., 122., 1.3),
    (Glodlok, -310., 4., 1.4),
    (Glodlok, -389., -5., 1.4),
    (Obelisk, -66., 27., 1.9),
    (Obelisk, -89., 40., 2.1),
    (Obelisk, -117., 55., 2.4),
    (Glodlok, -235., 45., 1.5),
    (Glodlok, -335., 48., 1.6),
];
fn cell_west_distance(q: Vec2) -> f32 {
    CELL_WEST_RIM.windows(2).chain(CELL_WEST_LOWER.windows(2))
        .chain(CELL_WEST_CROSS.windows(2)).chain(FIREBOX_TRACK.windows(2))
        .map(|w| super::segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
fn cell_west_yards(q: Vec2) -> f32 {
    // A smaller floor than the working yards, with the same graded apron.
    q.distance(vec2(-224., 55.)).min(q.distance(vec2(-335., 49.)))
        .min(q.distance(FIREBOX) + 16.)
}
// Include both junctions with the old lamp road. The grade still begins
// eight metres west of the centre line, leaving the harbour unchanged.
fn cell_west_local(p: Vec2) -> Option<Vec2> {
    let q = local(p, PORTS[5]);
    ((-530. ..1.).contains(&q.x) && (-215. ..225.).contains(&q.y)).then_some(q)
}
fn cell_west_weight(q: Vec2) -> f32 {
    use crate::brus::mjuk;
    mjuk(8., 48., -q.x) * mjuk(530., 485., -q.x)
        * mjuk(225., 185., q.y.abs())
}
fn cell_west_grade(p: Vec2, original: f32, base: f32) -> f32 {
    use crate::brus::mjuk;
    let Some(q) = cell_west_local(p) else { return original; };
    let ravine = 30. * mjuk(45., 175., -q.x) * mjuk(385., 255., -q.x);
    let watch = 34. * mjuk(295., 448., -q.x);
    let shoulder = 7. * (q.y * 0.012).sin() * mjuk(30., 95., -q.x);
    let target = base - ravine + watch + shoulder;
    let cut = mjuk(49., 12., cell_west_distance(q)).max(mjuk(59., 38., cell_west_yards(q)));
    // Keep an irregular surrounding hillside; never replace the whole cave.
    original + (target - original) * cell_west_weight(q) * (0.45 + 0.55 * cut)
}
// Include the grazing shelf in both the save footprint and vegetation mask.
fn cell_west_pasture(q: Vec2) -> bool {
    super::segavst(q, vec2(-130., -18.), vec2(-158., -18.)) < 12.
}
fn cell_west_recovery(p: Vec2) -> bool {
    cell_west_local(p).is_some_and(|q| cell_west_distance(q) < 40. || cell_west_yards(q) < 60. || cell_west_pasture(q))
}
fn cell_west_clear(p: Vec2) -> bool {
    cell_west_local(p).is_some_and(|q| cell_west_distance(q) < 8. || cell_west_yards(q) < 48.
        || cell_west_pasture(q))
}
fn cell_west_position(q: Vec2) -> Vec2 {
    let port = YTTRE[PORTS[5]];
    let delta = port.mal(0) - port.mitt;
    let f = delta.normalize();
    port.mitt + delta * 0.36 + f.perp() * q.x + f * q.y
}
pub fn cell_west_resident(index: usize) -> Vec3 {
    ground(cell_west_position([vec2(-231.,29.), vec2(-335.,30.)][index]), true)
}
pub fn cell_west_herd() -> [Vec3; 3] {
    [vec2(-130.,-18.),vec2(-144.,-18.),vec2(-158.,-18.)].map(|q| ground(cell_west_position(q), true))
}

/// The branches extend beyond the normal 64 m lamp-road radius.
/// Use the same footprint for pressure recovery and buried save repair.
pub fn deep_yard(p: Vec2) -> Option<&'static DeepSite> {
    let site = if rib_yard(p, 35., 46.) { 0 }
        else if inkwell::in_yard(p) { 4 }
        else if green_lid::in_yard(p) { 1 }
        else if buried_mill::in_yard(p) || buried_mill::west_recovery(p) { 3 }
        else if silent_span::in_yard(p) { 2 }
        else if cell_west_recovery(p) { 5 }
        else {
            let q = local(p, PORTS[5]);
            if !(0. ..92.).contains(&q.x) || !(-94. ..84.).contains(&q.y) { return None; }
            5
        };
    Some(&deep_sites()[site])
}

pub fn orchard_path() -> [Vec2; CELL_WALK.len()] {
    let site = &deep_sites()[5];
    let centre = vec2(site.landmark.x, site.landmark.z);
    CELL_WALK.map(|q| centre + site.direction.perp() * q.x + site.direction * q.y)
}

// Keep the old harbour and its exits unchanged. The southern branches
// develop asymmetrical ridges, one sunken bowl and a terraced grove.
// Local coordinates are derived from the same world addresses as the roads.
fn local(p: Vec2, port: usize) -> Vec2 {
    let o = YTTRE[port];
    let d = o.mal(0) - o.mitt;
    let f = d.normalize();
    let q = p - (o.mitt + d * 0.36);
    vec2(q.dot(f.perp()), q.dot(f))
}

pub(super) fn relief(p: Vec2) -> f32 {
    use crate::brus::mjuk;
    for (i, &port) in PORTS[3..].iter().enumerate() {
        let q = local(p, port);
        if q.x.abs() > 84. || q.y.abs() > 95. { continue; }
        let edge = mjuk(84., 62., q.x.abs()) * mjuk(95., 65., q.y.abs());
        let away = mjuk(9., 29., q.x.abs());
        let hill = |x: f32, z: f32, width: f32, depth: f32| {
            (-(q.x - x).powi(2) / width.powi(2) - (q.y - z).powi(2) / depth.powi(2)).exp()
        };
        let delta = match i {
            0 => 26. * hill(-43., 8., 23., 66.) + 9. * hill(35., -27., 17., 30.),
            1 => -17. * hill(36., 8., 24., 41.) + 14. * hill(-38., 28., 26., 48.),
            _ => 18. * hill(-36., -18., 19., 32.) + 24. * hill(39., 34., 23., 42.),
        };
        // Suppress the steep natural ribs immediately beside the new
        // terrace road; the surrounding hill remains an enclosing wall.
        let road = match i {
            0 => mjuk(3., 18., buried_mill::trail(q).min(buried_mill::west_trail(q))),
            2 => mjuk(3., 18., cell_walk_distance(q)),
            _ => 1.,
        };
        let west = if i == 2 { 1. - cell_west_weight(q) } else { 1. };
        return edge * away * delta * road * west;
    }
    0.
}

// The old workers cut their paths into the rock. Use a gentle continuous
// grade rather than inheriting the inverse of every surface cliff.
// This also gives a navigable return without requiring a wing underground.
fn work_lane(port: usize) -> (Vec2, Vec2) {
    let o = YTTRE[port];
    let start = o.mitt + vec2(4., -4.);
    let end = o.mitt + (o.mal(0) - o.mitt) * 0.36;
    (start, end)
}
pub(super) fn grade(p: Vec2, original: f32) -> f32 {
    use crate::brus::mjuk;
    let original = basins::floor(p, original);
    static HEIGHTS: OnceLock<[(f32, f32); 6]> = OnceLock::new();
    let heights = HEIGHTS.get_or_init(|| std::array::from_fn(|i| {
        let (a, b) = work_lane(PORTS[i]);
        (super::under_base(a.x,a.y), super::under_base(b.x,b.y))
    }));
    let mut lane = original;
    for (i, &port) in PORTS.iter().enumerate() {
        let (a, b) = work_lane(port);
        let f = (b-a).normalize();
        let d = (b-a).length();
        let q = p-a;
        let along = q.dot(f);
        let side = q.dot(f.perp()).abs();
        if along < -20. || along > d+65. || side > 19. { continue; }
        let (start, end) = heights[i];
        let target = start + (end-start) * (along/d).clamp(0.,1.);
        let blend = mjuk(19.,7.,side) * mjuk(-20.,-3.,along) * mjuk(d+65.,d+49.,along);
        lane = original + (target-original) * blend;
        break;
    }
    let q = local(p, PORTS[5]);
    if (0. ..86.).contains(&q.x) && (-90. ..82.).contains(&q.y) {
        let d = cell_walk_distance(q);
        let target = heights[5].1 + 8. * mjuk(0., 62., q.x);
        let blend = mjuk(22., 6., d) * mjuk(8., 20., q.x);
        return lane + (target - lane) * blend;
    }
    let lane = silent_span::grade(p, lane, heights[2].0, heights[2].1);
    let lane = buried_mill::grade(p, lane, heights[3].1);
    let lane = buried_mill::west_grade(p, lane, heights[3].1);
    let lane = green_lid::grade(p, lane, heights[1].1);
    let lane = rib_grade(p, lane, heights[0].1);
    cell_west_grade(p, lane, heights[5].1)
}

// Clear fallen growth from the new inhabited paths, without deleting
// resources anywhere else. Fixed pieces on the route shoulders remain.
pub(super) fn clear_path(p: Vec2) -> bool {
    cell_west_clear(p) || rib_yard(p, 7., 35.) || silent_span::cleared(p) || inkwell::cleared(p) || buried_mill::cleared(p) || buried_mill::west_clear(p) || regional_pocket(p) || {
        let q = local(p, PORTS[5]);
        q.x > 0. && q.x < 86. && q.y > -90. && q.y < 82. && cell_walk_distance(q) < 7.
    } || green_lid::cleared(p) || PORTS.iter().any(|&port| {
        let (a,b) = work_lane(port);
        let f = (b-a).normalize();
        let q = p-a;
        q.dot(f.perp()).abs() < 7. && q.dot(f) > -4. && q.dot(f) < (b-a).length()+58.
    })
}

// Metres to either side of the branch and along it, measured from the
// landmark. The approach is deliberately left open in both directions.
type Piece = (Objekt, f32, f32, f32);
use Objekt::*;

const RIBS: &[Piece] = &[
    (Obelisk,-10.,-34.,1.4), (Obelisk,12.,-34.,1.8),
    (Obelisk,-13.,-18.,2.8), (Obelisk,13.,-18.,2.1),
    (Obelisk,-15.,0.,3.2), (Obelisk,14.,2.,3.5),
    (Obelisk,-12.,21.,2.6), (Obelisk,12.,24.,2.2),
    (Sten,-20.,13.,2.6), (Sten,-16.,32.,1.9),
    (Kristall,10.,11.,1.2), (Kristall,16.,15.,0.9),
    (Lager,-9.,-5.,1.), (Glodlok,-7.,-23.,1.3),
    (Glodlok,7.,-3.,1.2), (Glodlok,-7.,18.,1.4),
    (Glodlok,7.,37.,1.1),
];

// The last quarry shift: stores and a forge huddle in the lee of the rim.
const RIB_QUARRY: &[Piece] = &[
    (Glodlok, -26., -76., 1.3),
    (Obelisk, -53., -60., 2.1),
    (Obelisk, -76., -98., 3.8),
    (Sten, -104., -92., 2.4),
    (Glodlok, -124., -83., 1.3),
    (Torn, -143., -65., 2.8),
    (Obelisk, -174., -49., 3.5),
    (Glodlok, -184., -20., 1.6),
    (Sten, -186., 20., 3.1),
    (Kristall, -170., 49., 1.6),
    (Obelisk, -169., 73., 4.2),
    (Glodlok, -132., 87., 1.2),
    (Obelisk, -93., 96., 2.7),
    (Glodlok, -54., 91., 1.3),
    (Sten, -35., 77., 2.1),
    (Lager, -113., -29., 1.),
    (Hydda, -130., -26., 1.1),
    (Mur, -119., -45., 1.1),
    (Mur, -126., -44., 1.1),
    (Kristall, -121., -9., 1.7),
    (Glodlok, -111., 6., 1.3),
    (Smedja, -132., 13., 1.1),
    (Sten, -135., 35., 2.5),
    (Kristall, -110., 38., 1.4),
    (Dod, -104., 55., 1.1),
    (Glodlok, -65., 15., 1.2),
    (Sten, -66., -19., 2.2),
    (Kristall, -70., -48., 1.3),
    (Glodlok, -53., 47., 1.1),
    (Obelisk, -40., 25., 2.4),
];

// A roof made by organisms rather than masonry. Trunks leave a
// passage below the canopy. The working edge is smaller than the grove.
const LID: &[Piece] = &[
    (Svamptrad,-14.,-36.,4.7), (Svamptrad,17.,-23.,3.6),
    (Svamptrad,-13.,-9.,5.0), (Svamptrad,15.,5.,4.3),
    (Svamptrad,-19.,21.,3.8), (Svamptrad,12.,34.,4.6),
    (Svamptrad,-24.,-16.,1.8), (Svamptrad,24.,16.,1.5),
    (Svamptrad,-10.,29.,1.3), (Svamptrad,10.,-40.,1.1),
    (Glodlok,7.,-26.,1.4), (Glodlok,-7.,-3.,1.5),
    (Glodlok,7.,19.,1.3), (Glodlok,-7.,40.,1.1),
    (Kristall,11.,-12.,0.9), (Kristall,-12.,11.,1.1),
    (Lager,10.,17.,1.),
];

// The far clearing contains the old spore harvest and a ring of mature
// fungi. The glade is open from both directions without a quest.
const LID_GLADE: &[Piece] = &[
    (Svamptrad, 31., 65., 4.6), (Svamptrad, 48., 73., 5.2),
    (Svamptrad, 66., 56., 4.1), (Svamptrad, 70., 38., 4.8),
    (Svamptrad, 49., 18., 3.2), (Svamptrad, 37., 10., 2.5),
    (Glodlok, 29., 39., 1.3), (Glodlok, 41., 46., 1.4),
    (Glodlok, 61., 28., 1.2), (Kristall, 40., 35., 1.4),
    (Kristall, 48., 19., 1.), (Lager, 37., 32., 0.9),
    (Mur, 38., 16., 0.9), (Sten, 58., 67., 1.3),
];

// A former crossing. The walls run beside, never across, the route.
// The asymmetry and loose stone show an unfinished repair.
const SPAN: &[Piece] = &[
    (Torn,-15.,-27.,2.4), (Torn,15.,-24.,1.6),
    (Torn,16.,28.,2.2), (Obelisk,-15.,28.,0.9),
    (Mur,-13.,-10.,1.4), (Mur,-13.,3.,1.2),
    (Mur,13.,10.,1.7), (Mur,13.,21.,1.0),
    (Sten,-10.,15.,2.1), (Sten,-19.,19.,1.6),
    (Kristall,-11.,-20.,1.), (Kristall,10.,-6.,1.2),
    (Lager,9.,32.,1.), (Glodlok,7.,-34.,1.2),
    (Glodlok,-7.,-2.,1.3), (Glodlok,7.,15.,1.4),
    (Glodlok,-7.,37.,1.2),
];

// The mills have work yards at different levels. The empty lane is
// deliberately wide enough for a group to carry supplies back together.
const MILL: &[Piece] = &[
    (Mur,-13.,-24.,1.4), (Torn,-20.,-6.,2.8), (Mur,-15.,13.,1.8),
    (Sten,-24.,-16.,2.4), (Smedja,15.,-20.,1.3), (Hydda,15.,-5.,1.),
    (Stall,17.,13.,1.2), (Lager,10.,22.,1.), (Kristall,-13.,21.,1.4),
    (Kristall,-19.,34.,0.9), (Glodlok,8.,-37.,1.2), (Glodlok,-8.,1.,1.3),
    (Glodlok,8.,38.,1.4), (Svamptrad,36.,29.,2.7), (Svamptrad,-36.,-35.,3.4),
];
// A black bowl fringed with pale minerals. A second shoulder leads to
// the pump shelter; crystals on the lower side are optional detours.
const INKWELL: &[Piece] = &[
    (Obelisk,-13.,-29.,1.4), (Obelisk,13.,-30.,1.1),
    (Kristall,12.,-12.,1.6), (Kristall,25.,1.,2.4), (Kristall,35.,17.,1.8),
    (Kristall,24.,31.,1.4), (Sten,30.,-24.,2.7), (Sten,-18.,4.,3.2),
    (Hydda,-13.,19.,1.1), (Lager,-10.,30.,1.), (Glodlok,8.,-41.,1.3),
    (Glodlok,-8.,-6.,1.1), (Glodlok,8.,25.,1.4), (Svamptrad,-32.,35.,2.9),
];
// The orchard above once sent roots through the roof. Deep fungi have
// reclaimed the narrow terraces between the former retaining walls.
const CELL: &[Piece] = &[
    (Mur,-12.,-30.,1.4), (Mur,-12.,-14.,1.4), (Mur,13.,12.,1.6),
    (Mur,13.,26.,1.4), (Svamptrad,-18.,-23.,3.5), (Svamptrad,-35.,-14.,4.8),
    (Svamptrad,20.,-11.,3.9), (Svamptrad,35.,20.,5.), (Svamptrad,-22.,24.,3.8),
    (Glodlok,8.,-39.,1.2), (Glodlok,-8.,-3.,1.2), (Glodlok,8.,34.,1.2),
    (Kristall,-14.,16.,1.2), (Hydda,-16.,38.,1.1), (Lager,-10.,44.,1.),
];

// Remains of the retaining walls, a fungal canopy and an old shelter
// stand beside the eastern orchard walk. Both ends are ungated.
const CELL_TERRACES: &[Piece] = &[
    (Mur, 27., -54., 1.3),
    (Mur, 38., -54., 1.3),
    (Lager, 49., -49., 0.9),
    (Svamptrad, 48., -35., 3.8),
    (Svamptrad, 50., -15., 4.7),
    (Svamptrad, 51., 6., 3.5),
    (Hydda, 48., 25., 1.05),
    (Stall, 31., 40., 1.1),
    (Glodlok, 29., 48., 1.2),
    (Kristall, 19., 43., 1.1),
    (Svamptrad, 77., -35., 4.3),
    (Svamptrad, 79., -12., 4.8),
    (Kristall, 77., 12., 1.4),
    (Sten, 72., 39., 1.5),
    (Glodlok, 50., 66., 1.1),
    (Obelisk, 36., 73., 1.5),
];

pub(super) fn add_to(objects: &mut Vec<(bool, Obj)>) {
    for (i, site) in deep_sites().iter().enumerate() {
        let centre = vec2(site.landmark.x, site.landmark.z);
        let forward = site.direction;
        let side = forward.perp();
        let yaw = forward.y.atan2(forward.x);
        let mut place = |slot: u32, kind, p, scale, below, rot| {
            let id = 0xe200_0000 | ((i as u32) << 12) | slot;
            objects.push((below, Obj {
                sort: kind, pos: ground(p, below), s: scale, rot, id,
            }));
        };
        let pieces = [RIBS, LID, SPAN, MILL, INKWELL, CELL][i];
        for (n, &(kind, x, z, scale)) in pieces.iter().enumerate() {
            place(448 + n as u32, kind, centre + side * x + forward * z,
                  scale, true, yaw);
        }
        if i == 0 {
            for (n, &(kind, x, z, scale)) in RIB_QUARRY.iter().enumerate() {
                place(0x300 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
        }
        if i == 1 {
            // Use a separate range; never renumber the original corridor.
            for (n, &(kind, x, z, scale)) in LID_GLADE.iter().chain(green_lid::LEDGE).enumerate() {
                place(0x280 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
        }
        if i == 2 {
            for (n, &(kind, x, z, scale)) in silent_span::WORKS.iter().enumerate() {
                place(0x340 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
        }
        if i == 3 {
            for (n, &(kind, x, z, scale)) in buried_mill::WORKS.iter().enumerate() {
                place(0x2c0 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
            for (n, &(kind, x, z, scale)) in buried_mill::WEST_WORKS.iter().enumerate() {
                place(0x320 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
            // Above the lost mill, the surviving delivery markers point
            // to the old works rather than pretending the shaft is here.
            for (n, (kind, x, z, scale)) in [
                (Obelisk, 27., 12., 1.1), (Mur, 31., 18., 1.),
                (Mur, 37., 18., 1.), (Glodlok, 38., 8., 1.15),
            ].into_iter().enumerate() {
                place(0x2e0 + n as u32, kind, centre + side * x + forward * z,
                      scale, false, yaw);
            }
        }
        if i == 5 {
            for (n, &(kind, x, z, scale)) in CELL_WEST_WORKS.iter().enumerate() {
                place(0x400 + n as u32, kind, cell_west_position(vec2(x,z)), scale, true, yaw);
            }
            for (n, &(kind, x, z, scale)) in FIREBOX_WORKS.iter().enumerate() {
                place(0x460 + n as u32, kind, cell_west_position(vec2(x,z)), scale, true, yaw);
            }
            for (n, &(kind, x, z, scale)) in CELL_TERRACES.iter().enumerate() {
                place(0x2a0 + n as u32, kind, centre + side * x + forward * z,
                      scale, true, yaw);
            }
        }
        // Three irregularly spaced lamps lead from the old port toward
        // the new excursion; the return reads the same lamps backwards.
        let camp = YTTRE[PORTS[i]].mitt;
        for (n, (t, x)) in [(0.22, -9.), (0.46, 8.), (0.70, -8.)].into_iter().enumerate() {
            place(472 + n as u32, Glodlok, camp.lerp(centre, t) + side * x,
                  1.15, true, yaw);
        }
        // Above the same address, each old industry left a different
        // trace. No new shaft is implied by these surface remains.
        let (kind, scale) = [(Obelisk, 1.3), (Svamptrad, 1.5), (Torn, 1.2), (Sten, 1.8), (Obelisk, 0.8), (Dod, 1.5)][i];
        place(480, kind, centre + side * 13., scale, false, yaw);
        place(481, Sten, centre + side * 19. + forward * 5., 1.2, false, yaw);
        place(482, Glodlok, centre - side * 8., 0.9, false, yaw);
    }
}

// Keep the same body at each turn, including the reversal at the far end.
// This tests both approaches to the joins and any fixed or procedural blockers.
#[cfg(test)]
fn retrace_road(site: &str, path: &[Vec2], position: impl Fn(Vec2) -> Vec2) {
    retrace_path(site, path, position, |p, q| {
        assert_eq!(deep_yard(p).map(|s| s.name), Some(site), "uncovered at {p} toward {q}");
    });
}

#[cfg(test)]
fn retrace_path(site: &str, path: &[Vec2], position: impl Fn(Vec2) -> Vec2, check: impl Fn(Vec2, Vec2)) {
    use crate::{DT, HZ, instans::Rum, kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg}};
    let world = super::Varld::ny();
    let mut env = Omgivning {
        varld: &world, rum: &Rum::Varld, tid: 0., extra: &[],
        falt: &|_, _| None, borta: &|_| false,
    };
    let p = position(path[0]);
    let mut body = Kropp {
        pos: vec3(p.x, world.hojd(p.x, p.y, true), p.y),
        ork: MANNISKA.maxork,
        ..Default::default()
    };
    for &q in path.iter().skip(1).chain(path.iter().rev().skip(1)) {
        let target = position(q);
        let distance = target.distance(vec2(body.pos.x, body.pos.z));
        let ticks = ((distance / MANNISKA.ga + 3.) * HZ as f32).ceil() as usize;
        for _ in 0..ticks {
            let at = vec2(body.pos.x, body.pos.z);
            let d = target - at;
            if d.length() < 0.45 { break; }
            let input = Indata { dir: d.normalize(), ..Default::default() };
            steg(&mut body, &MANNISKA, &input, &env, false, DT);
            env.tid += f64::from(DT);
            assert_eq!(body.lage, Lage::Mark, "{site} lost footing at {:?} toward {q}", body.pos);
            assert!(env.vatten(body.pos) < body.pos.y, "{site} wet at {:?} toward {q}", body.pos);
            let p = vec2(body.pos.x, body.pos.z);
            check(p, q);
        }
        assert!(target.distance(vec2(body.pos.x, body.pos.z)) < 0.45,
            "{site} blocked at {:?} toward {q}", body.pos);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;
    #[test]
    fn rib_quarry_routes_stay_on_the_underfold_floor() {
        let site = &deep_sites()[0];
        let centre = vec2(site.landmark.x, site.landmark.z);
        for path in [&RIB_RIM[..], &RIB_SHORTCUT[..]] {
            for pair in path.windows(2) {
                let a = pair[0];
                let b = pair[1];
                let n = (a.distance(b) / 2.).ceil() as usize;
                let mut last = None::<f32>;
                for i in 0..=n {
                    let q = a.lerp(b, i as f32 / n as f32);
                    let p = centre + site.direction.perp() * q.x + site.direction * q.y;
                    let h = hojd_under(p.x, p.y);
                    assert!(super::super::ar_under(h));
                    if q.x < -15. {
                        assert!(clear_path(p));
                        assert_eq!(deep_yard(p).map(|s| s.name), Some("The Rib Vault"));
                    }
                    if let Some(y) = last { assert!((h - y).abs() < 1.8, "steep quarry route: {p}"); }
                    last = Some(h);
                }
            }
        }
    }

    #[test]
    fn firebox_is_reachable_without_blocking_the_rescue_roads() {
        retrace_road("The Long Cell", &FIREBOX_TRACK, cell_west_position);
        let at = cell_west_firebox();
        let q = local(vec2(at.x, at.z), PORTS[5]);
        // Even at the ends of the idle beat the entire bypass lies
        // outside the normal sight radius, including the two junctions.
        for road in [&CELL_WEST_RIM[..], &CELL_WEST_LOWER[..], &CELL_WEST_CROSS[..]] {
            for pair in road.windows(2) {
                let d = super::super::segavst(q, pair[0], pair[1]);
                assert!(d > crate::data::Sort::Glodfodd.def().syn + 6.);
            }
        }
        let world = super::super::Varld::ny();
        assert_eq!(at.y, world.hojd(at.x, at.z, true));
        world.objekt_nara(at, 26., |o| {
            if let Some(h) = o.hinder() {
                assert!(h.avst(at.x, at.z).0 > 15., "obstruction at {:?}", o.pos);
            }
        });
    }

    #[test]
    fn retrace_long_cell_rim_haul_road_and_crossing() {
        for road in [&CELL_WEST_RIM[..], &CELL_WEST_LOWER[..], &CELL_WEST_CROSS[..]] {
            retrace_road("The Long Cell", road, cell_west_position);
        }
        // Approach both workers at their actual snapped spawn points.
        for (i, start) in CELL_WEST_CROSS[..2].iter().enumerate() {
            let at = cell_west_resident(i);
            let stop = local(vec2(at.x, at.z), PORTS[5]);
            retrace_road("The Long Cell", &[*start, stop], cell_west_position);
        }
    }

    #[test]
    fn long_cell_west_routes_use_the_same_floor_and_clearance() {
        let w = super::super::Varld::ny();
        for path in [&CELL_WEST_RIM[..], &CELL_WEST_LOWER[..], &CELL_WEST_CROSS[..]] {
            for pair in path.windows(2) {
                let steps = (pair[0].distance(pair[1]) / 2.).ceil() as usize;
                for i in 0..=steps {
                    let q = pair[0].lerp(pair[1], i as f32 / steps as f32);
                    let p = cell_west_position(q);
                    assert!(super::super::ar_under(w.hojd(p.x,p.y,true)));
                    assert!(cell_west_clear(p));
                    assert_eq!(deep_yard(p).map(|s| s.name), Some("The Long Cell"));
                }
            }
        }
        let low = cell_west_resident(0);
        let upper = cell_west_position(vec2(-460.,0.));
        assert!(w.hojd(upper.x,upper.y,true) - low.y > 30.);
        for p in [low, cell_west_resident(1)].into_iter().chain(cell_west_herd()) {
            assert!(super::super::ar_under(p.y));
            assert_eq!(deep_yard(vec2(p.x, p.z)).map(|s| s.name), Some("The Long Cell"));
        }
    }

    #[test]
    fn regional_lifts_share_addresses_and_keep_old_ids() {
        let world = super::super::Varld::ny();
        let mut old = Vec::new();
        super::super::ytter::anlagg(&mut old);
        add_to(&mut old);
        let mut ids: HashSet<_> = old.iter().map(|(_, o)| o.id).collect();
        let mut stations = Vec::new();
        add_stations(&mut stations);
        assert_eq!(stations.len(), 96);
        assert!(stations.iter().all(|(_, o)| ids.insert(o.id)));
        for (i, lift) in regional_lifts().iter().enumerate() {
            let q = YTTRE[PORTS[i]].mitt;
            assert_eq!(vec2(lift.top.x, lift.top.z), q);
            assert_eq!(vec2(lift.bottom.x, lift.bottom.z), q);
            for (p, below) in [(lift.top, false), (lift.bottom, true)] {
                assert!((world.hojd(p.x, p.z, below) - p.y).abs() < 0.02);
                assert!(super::super::hiss(p + Vec3::Y * 4.).is_none());
            }
            assert_eq!(super::super::hiss(lift.top), Some(("g_regional_down", lift.bottom)));
            assert_eq!(super::super::hiss(lift.bottom), Some(("g_regional_up", lift.top)));
            assert!(super::super::tryckficka(lift.bottom));
            assert!(!super::super::tryckficka(lift.top));
            assert!(!regional_pocket(q + Vec2::X * 13.));
        }
    }

    #[test]
    fn southern_relief_has_macro_variation_and_keeps_central_lane() {
        for &port in &PORTS[3..] {
            let o = YTTRE[port];
            let f = (o.mal(0) - o.mitt).normalize();
            let centre = o.mitt + (o.mal(0) - o.mitt) * 0.36;
            assert!(relief(centre).abs() < 0.01);
            assert_eq!(relief(o.mitt), 0.);
            assert!(relief(centre + f.perp()*42.).abs().max(relief(centre - f.perp()*42.).abs()) > 10.);
            for i in -50..51 {
                let a = centre + f * i as f32;
                assert!(clear_path(a));
                assert!(relief(a).abs() < 0.01);
                assert!(super::super::ar_under(hojd_under(a.x, a.y)));
            }
        }
    }
    #[test]
    fn southern_routes_can_be_walked_and_retraced() {
        use crate::kropp::{Indata, Kropp, MANNISKA, Omgivning, steg};
        use crate::instans::Rum;
        use crate::{DT, HZ};
        let world = super::super::Varld::ny();
        for (i, site) in deep_sites()[3..].iter().enumerate() {
            let start = vec2(site.camp.x, site.camp.z);
            let end = vec2(site.landmark.x, site.landmark.z);
            let at = |q: Vec2| vec3(q.x, world.hojd(q.x, q.y, true) + 0.1, q.y);
            let mut body = Kropp { pos: at(start), ork: MANNISKA.maxork, ..Default::default() };
            let mut ticks = 0;
            // The old port obelisks stand close to the camp. Walk around
            // them before joining the graded lane; never climb their tops.
            let f = (end - start).normalize();
            let a = start + f * 5. + f.perp() * 4.;
            let b = start + f * 25. + f.perp() * 4.;
            for goal in [a, b, end, b, a, start] {
                for _ in 0..180 * HZ {
                    let d = goal - vec2(body.pos.x, body.pos.z);
                    if d.length() < 1.5 { break; }
                    let input = Indata { dir: d.normalize(), ..Default::default() };
                    let env = Omgivning { varld: &world, rum: &Rum::Varld,
                        tid: 45. + ticks as f64 / HZ as f64, extra: &[], falt: &|_, _| None, borta: &|_| false };
                    steg(&mut body, &MANNISKA, &input, &env, false, DT);
                    ticks += 1;
                    assert!(body.duns < 10., "hard landing at {}: {:?} heading to {:?}", site.name, body.pos, goal);
                }
                assert!(goal.distance(vec2(body.pos.x, body.pos.z)) < 1.5,
                        "route {} blocked near {:?}, target {:?}", i, body.pos, goal);
            }
        }
    }
    #[test]
    fn new_excursions_keep_the_old_objects_and_leave_a_corridor() {
        let mut old = Vec::new();
        super::super::ytter::anlagg(&mut old);
        let mut ids: HashSet<_> = old.iter().map(|(_, o)| o.id).collect();
        let mut new = Vec::new();
        add_to(&mut new);
        assert_eq!(new.len(), 135 + RIB_QUARRY.len() + LID_GLADE.len() + green_lid::LEDGE.len() + CELL_TERRACES.len() + buried_mill::WORKS.len() + buried_mill::WEST_WORKS.len() + silent_span::WORKS.len() + CELL_WEST_WORKS.len() + FIREBOX_WORKS.len());
        for (below, o) in new {
            assert!(ids.insert(o.id), "Object ID reused: {:?}", o);
            let site = &deep_sites()[((o.id >> 12) & 15) as usize];
            let centre = vec2(site.landmark.x, site.landmark.z);
            assert_eq!(o.pos.y, ground(vec2(o.pos.x, o.pos.z), below).y);
            assert_eq!(below, super::super::ar_under(o.pos.y));
            if let Some(h) = o.hinder() {
                for j in -44..=44 {
                    let p = centre + site.direction * j as f32;
                    assert!(h.avst(p.x, p.y).0 > 3.5, "Blocked path: {:?}", o);
                }
            }
        }
        for site in deep_sites() {
            assert!(site.camp.distance(site.landmark) > 100.);
            assert!(site.camp.distance(site.landmark) < 280.);
            assert!(super::super::ar_under(site.landmark.y));
        }
    }
}
