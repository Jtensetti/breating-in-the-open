//! The landscape. Everything is worked out from the coordinate, in pieces of 32 x 32 metres, only when someone is near.
//! Client, server and robots therefore share the same world without a single height being sent.
use crate::brus::*;
use crate::kemi::{El, Mark};
use glam::{Vec2, Vec3, vec2, vec3};
use std::cell::{Cell, RefCell};
use std::collections::HashMap;
use std::rc::Rc;

pub const BIT: f32 = 32.0;
pub const RAST: usize = 16; // rutor per sida, 2 m
const K: usize = RAST + 1;
pub const UNDER: f32 = -600.0;
pub const GAP_R: f32 = 26.0;
/// Original coast. Existing discoveries keep their IDs within this radius.
pub const HEM_R: f32 = 1450.0;
/// Home coast used by existing objects, roads and encounters.
pub const VARLD_R: f32 = 3800.0;
/// X and Z limits in metres, shared by every elevation of Veyr.
pub const HALF_WORLD: f32 = 400_000.;
/// Half-width of the original chart. Its coast and settlements stay at 1:1 scale.
pub const LOCAL_HALF: f32 = 4_000.;
pub mod expanse;
pub mod ecology;
pub mod towns;
pub mod passages;
pub use passages::{outer_lifts, freight_quay};
mod ytter;
mod homeland;
mod soil;
mod swell;
pub use soil::under_mark;
pub mod vaults;
pub mod wards;
pub mod villages;
pub mod rivers;
pub mod woodland;
pub mod strand;
pub use ytter::cairnfall;
mod underfold;
pub use underfold::{inkwell, green_lid, buried_mill, silent_span};
pub fn deep_water(p: Vec3) -> Option<f32> {
    if !ar_under(p.y) { return None; }
    let q = vec2(p.x,p.z);
    if q.abs().max_element() <= LOCAL_HALF { return inkwell::deep_water(p); }
    expanse::deep::waters::sample(q).filter(|s| !s.lava).map(|s| s.level)
}

/// The old haul lanes use the same clearance as the timber and stone crews.
pub fn home_haul(p: Vec2) -> bool {
    p.abs().max_element() <= LOCAL_HALF && underfold::clear_path(p)
}
pub use underfold::{DeepSite, deep_sites, deep_yard, orchard_path, RegionalLift, regional_lifts, cell_west_resident, cell_west_herd, cell_west_firebox};
pub mod roadside;
pub mod rescue;
pub mod ferry;
pub mod foundry;
pub mod school;
pub use ytter::{Ort, STIG as INLAND_TRAIL, YTTRE, bygd, floe, jordbygd};

/// World-space centreline on the stretch from settlement i to the next.
pub fn coast_road(i: usize, t: f32) -> Vec2 {
    ytter::ring(i, t).0
}
pub(crate) use ytter::farled_fri;
pub const KRIG_R: f32 = 430.0;

#[derive(Clone, Copy)]
pub struct Region { pub namn: [&'static str; 2], pub folk: [&'static str; 2], pub mitt: Vec2, pub el: El, pub farg: u32 }
pub const REGION: [Region; 4] = [
    Region { namn: ["Kharoven", "Kharoven"], folk: ["The Hearthbound", "The Hearthbound"], mitt: Vec2::new(0.0, 950.0), el: El::Eld, farg: 0xe8552d },
    Region { namn: ["Merrowen", "Merrowen"], folk: ["The Merefolk", "The Merefolk"], mitt: Vec2::new(-950.0, 0.0), el: El::Vatten, farg: 0x2f9fb8 },
    Region { namn: ["Skeld", "Skeld"], folk: ["The Skeld Watch", "The Skeld Watch"], mitt: Vec2::new(0.0, -950.0), el: El::Kold, farg: 0x9fc4ff },
    Region { namn: ["Tavara", "Tavara"], folk: ["The Stormkin", "The Stormkin"], mitt: Vec2::new(950.0, 0.0), el: El::Blixt, farg: 0xb07be0 },
];
/// Hembyarna.
pub fn by(i: usize) -> Vec2 { REGION[i].mitt * 0.6 }
/// The entrance to each people's dungeon.
pub fn dungeon(i: usize) -> Vec2 { let m = REGION[i].mitt.normalize(); m * 760.0 + m.perp() * 300.0 }
/// The neutral city. Shelter: protection from the wind.
pub const LA: Vec2 = Vec2::new(400.0, 400.0);
/// The Windspires on the plain, which the peoples contend for.
pub fn vindpelare(i: usize) -> Vec2 { let a = i as f32 * std::f32::consts::TAU / 5.0 + 0.45; vec2(a.cos(), a.sin()) * 270.0 }
pub const VINDPELARE: usize = 5;
pub const BY_FRED: f32 = 190.0;

pub(crate) mod skargard;
pub mod sky_houses;
pub use skargard::keel;
pub use skargard::springs::{Spring, island_spring, spring_clear, spring_water};
pub use skargard::{OAR, REDERIER, FLYGLEDER, vindbrunn, bryggbrunn, o_normal, strandradie};
pub use sky_houses::{o_marktyp, o_relief};

/// The keel of the cliff. The same scale and seed for collision and picture.
pub fn klippdjup(r: f32, i: usize) -> f32 {
    (r * (0.74 + 0.53 * crate::brus::hash(i as i32, 427))).max(8.)
}

/// The rock profile from the grass edge to the keel. Depth and width as shares.
/// The same straight segments are used for movement, sight and the cliff mesh.
pub const KLIPPA: [(f32, f32); 6] = [
    (0., 1.), (0.25, 0.977), (0.49, 0.83), (0.64, 0.61), (0.83, 0.31), (1., 0.06),
];
pub fn klippradie(r: f32, t: f32) -> f32 {
    for par in KLIPPA.windows(2) {
        let [(a, x), (b, y)] = [par[0], par[1]];
        if t <= b { return r * (x + (y - x) * ((t - a) / (b - a)).max(0.)); }
    }
    r * KLIPPA[KLIPPA.len()-1].1
}

/// Dipping buttresses erode into the original envelope. Leave the measured
/// meadow, launch points and maximum width intact. Every vertical segment
/// stays linear and narrows downwards, as the climber's head test requires.
pub fn cliff_radius(i: usize, q: Vec2, t: f32) -> f32 {
    let r = strandradie(i, q);
    if t <= 0. || t >= 1. { return klippradie(r, t); }
    let dir = q.normalize_or(Vec2::X);
    let offset = i as f32 * 13.7;
    let fold = brus(dir.x * 2.8 + offset, dir.y * 2.8 - 3.2);
    let fault = brus(dir.x * 5.2 + 11.6, dir.y * 5.2 + offset);
    let cut = ((fold - 0.19) * 1.38 + (fault - 0.5) * 0.48).clamp(0., 1.);
    let depths = [0., 0.13, 0.225, 0.25, 0.135, 0.];
    for (j, par) in KLIPPA.windows(2).enumerate() {
        let [(a, x), (b, y)] = [par[0], par[1]];
        if t <= b {
            let from = x - depths[j] * cut;
            let to = y - depths[j+1] * cut;
            return r * (from + (to - from) * ((t - a) / (b - a)));
        }
    }
    klippradie(r, t)
}

#[test]
fn every_cliff_narrows_below_its_original_shore() {
    for i in 0..OAR.len() {
        let mut least = 1.;
        let mut most = 0.;
        for j in 0..128 {
            let dir = Vec2::from_angle(std::f32::consts::TAU * j as f32 / 128.);
            let r = strandradie(i, dir);
            let mut last = cliff_radius(i, dir, 0.);
            assert_eq!(last, r);
            for (t, _) in KLIPPA.into_iter().skip(1) {
                let w = cliff_radius(i, dir, t);
                assert!(w > 0. && w < last && w <= klippradie(r, t) + 0.0001);
                assert!((cliff_radius(i, dir * r, t) - w).abs() < 0.001);
                last = w;
            }
            let width = cliff_radius(i, dir, 0.64) / r;
            least = f32::min(least, width);
            most = f32::max(most, width);
        }
        assert!(most - least > 0.10, "no visible buttress on island {i}");
    }
}

pub const START: Vec3 = Vec3::new(112.0, 330.5, 318.0);

/// A lift for each difference in level. Only someone who stands at a real
/// station can change layer. The goal is computed from the same terrain as the floor.
pub const NEDRE: Vec2 = Vec2::new(12., 562.);
pub const OVRE: Vec2 = Vec2::new(-12., 562.);
pub const FICKA_R: f32 = 12.;
pub const VALV_R: f32 = 20.25;
pub const SLUSS: [u32; 2] = [0xee00_0000, 0xee00_0001];

pub fn hissar() -> [(Vec3, Vec3, &'static str); 2] {
    [
        (vec3(OVRE.x, 10., OVRE.y), vec3(OVRE.x, OAR[11].2, OVRE.y), "g_little_kettle"),
        (vec3(NEDRE.x, 10., NEDRE.y), vec3(NEDRE.x, hojd_under(NEDRE.x, NEDRE.y), NEDRE.y), "g_mjolvalv"),
    ]
}

pub fn hiss(p: Vec3) -> Option<(&'static str, Vec3)> {
    // The way back from Old Survey, even when the world has just closed the Gap.
    if ar_under(p.y) && p.distance(vec3(0., hojd_under(0., 0.), 0.)) < 3. {
        return Some(("g_old_survey", vec3(40., hojd(40., 0.), 0.)));
    }
    if (p.z - NEDRE.y).abs() <= 3. && (p.x.abs() - NEDRE.x).abs() <= 3. {
        if let Some(travel) = hissar().into_iter().find_map(|(by, mal, nyckel)| {
            if p.distance(by) < 3. { Some((nyckel, mal)) }
            else if p.distance(mal) < 3. { Some(("g_old_kettle", by)) }
            else { None }
        }) { return Some(travel); }
    }
    passages::crossing(p).map(|(i,to)| (passages::instruction(i,ar_under(to.y)),to))
}

pub fn tryckficka(p: Vec3) -> bool {
    ar_under(p.y) && (vec2(p.x, p.z).distance_squared(NEDRE) <= FICKA_R * FICKA_R
        || passages::near_freight(vec2(p.x, p.z)) || passages::sheltered(p))
}

/// Sealed hearts in The Underfold (P-01). Light changes the view,
/// never the pressure itself. Changing band gives no healing.
pub fn maxliv(rum: u32, p: Vec3, grund: f32) -> f32 {
    if rum != 0 || !ar_under(p.y) || tryckficka(p) { return grund; }
    let antal = if p.y > UNDER - 12. { 1. } else if p.y > UNDER - 40. { 2. } else { 3. };
    (grund - 20. * antal).max(40.).min(grund)
}

/// Floors that can carry a field on the sky islands. Under an island
/// the real ground is still there with its own chemistry.
pub fn o_hojd(p: Vec3) -> Option<f32> {
    if p.x.abs().max(p.z.abs()) > LOCAL_HALF { return expanse::sky::support(p).map(|s|s.0); }
    skargard::fot(p).map(|(i,q)| OAR[i].2 + o_relief(i,q))
}

/// Field cells store layer and XZ. Search from above so the player's
/// current altitude cannot hide a cell on a higher island.
pub fn o_yta(x: f32, z: f32) -> Option<f32> {
    o_hojd(vec3(x, f32::MAX, z))
}

/// Read fixed landmarks for island footpaths without loading terrain below them.
pub fn fixed_island_objects() -> Vec<Obj> {
    platsobjekt().into_iter()
        .filter_map(|(under, o)| (!under && o.pos.y > 150.).then_some(o))
        .collect()
}

/// The road network, as pairs of points.
// Keep one slot per historic road when seeding supplies and picking destinations.
pub fn road_links() -> Vec<(Vec2, Vec2)> {
    let ring: Vec<Vec2> = (0..8).map(|i| { let a = i as f32 * std::f32::consts::TAU / 8.0; vec2(a.cos(), a.sin()) * 150.0 }).collect();
    let mut v: Vec<_> = (0..8).map(|i| (ring[i], ring[(i + 1) % 8])).collect();
    for i in 0..4 {
        let b = by(i);
        v.push((b.normalize() * 150.0, b));
        v.push((b, REGION[i].mitt));
        v.push((b, dungeon(i)));
    }
    v.push((ring[1], LA));
    v.push((LA, by(0)));
    v.push((LA, by(3)));
    v
}
pub fn vagar() -> Vec<(Vec2, Vec2)> {
    let mut links = surveyed();
    villages::bend(&mut links);
    links
}
fn surveyed() -> Vec<(Vec2, Vec2)> {
    let mut links = road_links();
    let i = links.iter().position(|&e| e == (by(0),dungeon(0))).unwrap();
    let path = foundry::LANE.into_iter().chain([dungeon(0)]);
    links.splice(i..=i, path.clone().zip(path.skip(1)));
    links
}

fn segavst(p: Vec2, a: Vec2, b: Vec2) -> f32 { let ab = b - a; let t = ((p - a).dot(ab) / ab.length_squared()).clamp(0.0, 1.0); (a + ab * t).distance(p) }

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
#[repr(u8)]
pub enum Objekt { Lov, Gran, Sten, Dod, Svamptrad, Palm, Hydda, Pelare, Vindpelare, Port, Ring, Stubbe, Glodlok, Kristall, Askvaxt, Lager, Mur, Stall, Smedja, Andhal, Torn, Obelisk, Trade, Waypost, Spill, LostLoom, Windfall, Alder, Fir, Rush, Litter }
#[derive(Clone, Copy, Debug)]
pub struct Obj { pub sort: Objekt, pub pos: Vec3, pub s: f32, pub rot: f32, pub id: u32 }

/// Something solid to stand on, walk into or climb.
#[derive(Clone, Copy, Debug)]
pub struct Hinder { pub x: f32, pub z: f32, pub r: f32, pub hx: f32, pub hz: f32, pub rot: f32, pub y0: f32, pub y1: f32, pub klattra: bool, pub fart: Vec3, pub id: u32, pub surface: Mark }
impl Hinder {
    pub fn cyl(x: f32, z: f32, r: f32, y0: f32, y1: f32) -> Self { Hinder { x, z, r, hx: 0.0, hz: 0.0, rot: 0.0, y0, y1, klattra: true, fart: Vec3::ZERO, id: 0, surface: Mark::Tra } }
    pub fn lada(x: f32, z: f32, hx: f32, hz: f32, rot: f32, y0: f32, y1: f32) -> Self { Hinder { x, z, r: 0.0, hx, hz, rot, y0, y1, klattra: true, fart: Vec3::ZERO, id: 0, surface: Mark::Tra } }
    /// Distance outside the edge (negative = inside) and the direction out.
    pub fn avst(&self, x: f32, z: f32) -> (f32, Vec2) {
        let d = vec2(x - self.x, z - self.z);
        if self.r > 0.0 { let l = d.length(); return (l - self.r, if l > 0.001 { d / l } else { Vec2::X }); }
        let (s, c) = self.rot.sin_cos();
        let q = vec2(d.x * c + d.y * s, -d.x * s + d.y * c);
        let ut = vec2(q.x.abs() - self.hx, q.y.abs() - self.hz);
        let (a, n) = if ut.x > 0.0 && ut.y > 0.0 { (ut.length(), vec2(ut.x * q.x.signum(), ut.y * q.y.signum()).normalize()) }
            else if ut.x > ut.y { (ut.x, vec2(q.x.signum(), 0.0)) } else { (ut.y, vec2(0.0, q.y.signum())) };
        (a, vec2(n.x * c - n.y * s, n.x * s + n.y * c))
    }
}
impl Obj {
    pub fn hinder(&self) -> Option<Hinder> {
        use Objekt::*;
        if let Some(part) = school::remnant(self) { return Some(school::bounds(self, part)); }
        let (p, s) = (self.pos, self.s);
        let surface = match self.sort {
            Sten | Pelare | Vindpelare | Obelisk | Mur | Torn => Mark::Sten,
            Kristall => Mark::Mineral,
            _ => Mark::Tra,
        };
        let c = |r: f32, h: f32| Some(Hinder { id: self.id, surface, ..Hinder::cyl(p.x, p.z, r * s, p.y - 1.5, p.y + h * s) });
        match self.sort {
            Windfall => Some(Hinder {id:self.id, ..Hinder::lada(p.x,p.z,2.45*s,0.45*s,self.rot,p.y-0.18,p.y+0.98*s)}),
            Stubbe => c(0.48,0.53), Alder => c(0.4,4.2), Fir => c(0.39,6.1),
            LostLoom => c(0.86, crate::island_life::Scene::Loom.height()),
            Torn if inkwell::is_pump(self) => c(2.12, 3.17),
            Spill => c([1.13, 1.02, 0.9][(self.id & 3) as usize], [1.32, 1.1, 1.68][(self.id & 3) as usize]),
            Waypost => c(0.88, roadside::LOADS[roadside::cargo(self)].height()),
            Trade => c(0.86, crate::island_life::island_story((self.id >> 8 & 255) as usize).scene.height()),
            Lov => c(0.45, 3.0), Gran => c(0.42, 6.0), Dod => c(0.35, 4.0), Palm => c(0.35, 6.0), Svamptrad => c(0.5, 4.4), Sten => c(1.05, 1.15),
            Hydda | Smedja | Stall => villages::body(self).or_else(|| c(2.6, 3.4)), Pelare => c(6.0, 34.0), Vindpelare => c(1.6, 11.0), Kristall => c(0.8, 2.0), Obelisk => c(0.9, 6.0), Torn => c(2.2, 9.0),
            Mur if ar_under(p.y) => Some(Hinder { id: self.id, surface, klattra: false, ..Hinder::lada(p.x, p.z, 3. * s, 0.6 * s, self.rot, p.y - 2. * s, p.y + 3.2 * s) }),
            Mur => Some(Hinder { id: self.id, surface, ..Hinder::lada(p.x, p.z, 3.0 * s, 0.6, self.rot, p.y - 2.0, p.y + 3.2) }),
            _ => None,
        }
    }
    /// Trees and stones can be harvested.
    pub fn ger(&self) -> Option<crate::data::Sak> {
        use crate::data::Sak;
        if let Some(sak) = skargard::fynd(self) { return Some(sak); }
        match self.sort { Objekt::Alder | Objekt::Fir | Objekt::Windfall | Objekt::Lov | Objekt::Gran | Objekt::Dod | Objekt::Palm | Objekt::Svamptrad => Some(Sak::Tra), Objekt::Sten => Some(Sak::Sten), Objekt::Kristall => Some(Sak::Djupglod), _ => None }
    }
}

fn rf(d: f32, a: f32, b: f32) -> f32 { mjuk(a, b, d) }

pub fn hojd(x: f32, z: f32) -> f32 {
    surface(x, z, true)
}

// Keep the original bedrock datum for the Underfold. Cutting a new pass
// above must not move a cavern, a lift landing or a saved character below.
fn surface(x: f32, z: f32, shaped: bool) -> f32 {
    let p = vec2(x, z);
    if p.abs().max_element() > LOCAL_HALF { return expanse::reach::height(p); }
    let r0 = p.length();
    if r0 >= HEM_R { return strand::form(p, if shaped { ytter::blockout(p, r0) } else { ytter::hojd(p, r0) }); }
    let mut h = 9.0 + (fbm(x * 0.006 + 40.0, z * 0.006 + 7.0, 4) - 0.5) * 44.0 + (brus(x * 0.05, z * 0.05) - 0.5) * 1.8;
    h = h.max(2.2 + (h - 2.2) * 0.15);
    let vag = if shaped { &VAGAR } else { &GAMLA }.with(|v| v.iter().map(|&(a, b)| segavst(p, a, b)).fold(1e9, f32::min));
    let fri = rf(vag, 7.0, 40.0); // 0 on the road, 1 out in the terrain
    {
        // Skeld: the pillar on the summit, the road goes straight up
        let d = p.distance(REGION[2].mitt);
        if d < 430.0 {
            let m = rf(d, 400.0, 30.0);
            let rygg = 1.0 - (fbm(x * 0.0085, z * 0.0085, 4) * 2.0 - 1.0).abs();
            h = lerp(h, 9.0, m * (1.0 - fri) * 0.8);
            h += m * m * 105.0 + fri * m * (1.0 - m * 0.75) * 120.0 * (rygg - 0.42).max(-0.12);
            h = lerp(h, 112.0, rf(d, 46.0, 30.0));
        }
    }
    {
        // The Merrowen lake with holms and a broken causeway out to the pillar
        let d = p.distance(REGION[1].mitt);
        if d < 420.0 {
            let djup = -8.0 + 7.0 * mjuk(0.55, 0.75, fbm(x * 0.014 + 9.0, z * 0.014, 3)) + 5.0 * mjuk(0.72, 0.8, fbm(x * 0.02, z * 0.02 + 30.0, 2));
            h = lerp(h, djup, rf(d, 330.0, 250.0));
            let vall = segavst(p, REGION[1].mitt, by(1));
            let brott = mjuk(0.86, 0.95, ((d * 0.021).sin()).abs());
            h = h.max(lerp(-6.0, 1.4, rf(vall, 9.0, 5.0) * (1.0 - brott)));
            h = lerp(h, 3.0, rf(d, 42.0, 30.0));
        }
    }
    {
        // Kharoven: a crater ring with lava vessels
        let d = p.distance(REGION[0].mitt);
        if d < 420.0 {
            h = lerp(h, 7.0, rf(d, 230.0, 170.0));
            h += (-(d - 200.0) * (d - 200.0) / 1100.0).exp() * (46.0 + 18.0 * brus(x * 0.02, z * 0.02)) * fri;
            h = lerp(h, h.max(6.3), rf(d, 400.0, 345.0)); // lava exists only in the vessels below
            let lava = mjuk(0.62, 0.66, fbm(x * 0.021 + 70.0, z * 0.021, 3)) * rf(d, 340.0, 280.0) * rf(vag, 12.0, 24.0) * rf(d, 34.0, 50.0);
            h -= lava * 3.0;
        }
    }
    {
        // Tavara: a table mountain in two storeys
        let d = p.distance(REGION[3].mitt);
        if d < 430.0 {
            let w = rf(d, 400.0, 330.0) * rf(d, 40.0, 70.0) * fri;
            let n = fbm(x * 0.0105 + 3.0, z * 0.0105 + 80.0, 2);
            h = lerp(h, 9.0, rf(d, 380.0, 300.0) * 0.8);
            h += w * (mjuk(0.52, 0.545, n) * 15.0 + mjuk(0.63, 0.655, n) * 14.0);
        }
    }
    if shaped { h = vaults::carve(p, homeland::relief(p, h, r0, vag)); }
    let platt = |h: f32, m: Vec2, r: f32, y: f32| lerp(h, y, rf(p.distance(m), r + 26.0, r));
    for i in 0..4 { h = platt(h, by(i), 44.0, 10.0); h = platt(h, dungeon(i), 20.0, 12.0); }
    h = lerp(h, 10., mjuk(36., 6., wards::home_lane(p)));
    h = platt(h, LA, 62.0, 11.0);
    if shaped { h = villages::relief(p, h); }
    for i in 0..VINDPELARE { h = platt(h, vindpelare(i), 16.0, 12.0); }
    h = lerp(h, 13.0, rf(r0, 90.0, GAP_R + 6.0));
    h = foundry::relief(p, h, vag);
    if shaped { h = rivers::plunge::carve(p, h); }
    let kust = lerp(h, -16.0, rf(r0 + (brus(x * 0.01, z * 0.01) - 0.5) * 110.0, HEM_R - 60.0, HEM_R + 40.0));
    if r0 <= HEM_R - 90. { return kust; }
    lerp(kust, ytter::hojd(p, r0), mjuk(HEM_R - 90., HEM_R, r0))
}
/// The Underfold is the surface upside down: the highest mountain is the deepest ravine.
fn under_base(x: f32, z: f32) -> f32 {
    // A new shoreline above must not lower an old cavern underneath it.
    let p=vec2(x,z);
    let rock=if strand::near(p) {ytter::hojd(p,p.length())} else {surface(x,z,false)};
    UNDER - rock.max(-10.0) * 0.75 + brus(x * 0.07, z * 0.07) * 2.0
}
pub fn hojd_under(x: f32, z: f32) -> f32 {
    let p = vec2(x, z);
    if p.abs().max_element() > LOCAL_HALF { return expanse::underground(p); }
    let h = underfold::station_grade(p, underfold::grade(p, under_base(x, z)) + underfold::relief(p));
    let rim=lerp(inkwell::bed(p, h), UNDER + 70.0, mjuk(VARLD_R - 80.0, VARLD_R - 20.0, p.length()));
    expanse::deep::approach_grade(p,rim)
}
thread_local! {
    static VAGAR: Vec<(Vec2, Vec2)> = vagar();
    /// The roads before the villages were laid out. The bedrock below still follows them.
    static GAMLA: Vec<(Vec2, Vec2)> = surveyed();
}

/// Distance to the nearest road.
pub fn vag_avst(p: Vec2) -> f32 {
    if p.abs().max_element() > LOCAL_HALF { return expanse::prospect::trail_distance(p).min(expanse::landings::distance(p)); }
    if p.length_squared() >= (HEM_R - 90.).powi(2) { return ytter::vag(p); }
    VAGAR.with(|v| v.iter().map(|&(a, b)| segavst(p, a, b)).fold(ytter::stig(p).min(wards::home_lane(p)).min(vaults::trail_distance(p)), f32::min))
}
pub fn region_vid(p: Vec2) -> Option<usize> { (0..4).find(|&i| p.distance(REGION[i].mitt) < 400.0) }
/// How strongly each region marks the place, 0–1.
pub fn pragel(p: Vec2) -> [f32; 4] {
    if p.abs().max_element() > LOCAL_HALF { return [0.;4]; }
    if p.length_squared() > HEM_R*HEM_R { return ytter::pragel(p); }
    std::array::from_fn(|i| mjuk(430.0, 330.0, p.distance(REGION[i].mitt))) }

/// Geothermal beds only. Position selects the layer. The caller checks
/// actual contact so a glider above the vent receives no ground effect.
pub fn thermal(p: Vec3) -> Option<Mark> {
    let q = vec2(p.x,p.z);
    if q.abs().max_element() <= LOCAL_HALF || p.y>150. { return None; }
    if ar_under(p.y) {
        let s=expanse::deep::waters::sample(q)?;
        if !(s.lava || s.hot) || under_floor(p.x,p.z) >= s.level { return None; }
        return Some(if s.lava {Mark::Lava} else {Mark::Vatten});
    }
    let s=expanse::reach::contact(q)?;
    if !(s.lava || s.hot) || surface_floor(p.x,p.z) >= s.level {return None;}
    Some(if s.lava {Mark::Lava} else {Mark::Vatten})
}

pub fn mark_typ(x: f32, z: f32, h: f32, ny: f32) -> Mark {
    let p = vec2(x, z);
    if p.abs().max_element() > LOCAL_HALF {
        return expanse::reach::ground(p,h,ny).material;
    }
    if h < 0.0 { return Mark::Vatten; }
    let river = rivers::sample(p);
    if river.is_some_and(|s| h < s.level) { return Mark::Vatten; }
    if ny < 0.72 { return Mark::Sten; }
    if foundry::slag(p) { return Mark::Aska; }
    if let Some(m)=strand::material(p,h) {return m;}
    if rivers::steps::glazed(p) { return Mark::Sten; }
    if let Some(bank) = river.and_then(|s| soil::alluvium(s,h,ny)) { return bank; }
    if p.length_squared() > HEM_R*HEM_R { return ytter::mark(p, h, ny); }
    if h < 1.5 { return Mark::Sand; }
    let w = pragel(p);
    if w[0] > 0.5 {
        let reach = p.distance(REGION[0].mitt);
        if h < 5.4 && reach < 340. { return Mark::Lava; }
        if villages::garden(p) { return Mark::Gras; }
        // The caldera stays bare. Fireweed colonises sheltered folds
        // towards the village. The cart lane is a real break in the fuel.
        if reach > 135. && h >= 5.9 && villages::off_street(p) > 4. && p.distance_squared(by(0)) > 46.*46.
            && p.distance_squared(dungeon(0)) > 18.*18.
            && brus(x*0.037+11.,z*0.037)*0.63 + brus(x*0.106,z*0.106+7.)*0.37
                > lerp(0.69,0.36,mjuk(135.,335.,reach))
            && vag_avst(p) > 3.6 { return Mark::Ljung; }
        if reach > 135. && h > 10. && soil::vein(p,h) { return Mark::Mineral; }
        return Mark::Aska;
    }
    if villages::snow(p) { return Mark::Sno; }
    if w[2] > 0.3 && h > 14.0 + brus(x * 0.05, z * 0.05) * 9.0 { return Mark::Sno; }
    if p.distance_squared(by(2)) < 150. * 150. { return Mark::Grus; }
    if p.length() < GAP_R + 8.0 { return Mark::Sten; }
    if ny < 0.87 { return Mark::Grus; }
    // Goats and grain keep the plain round Reedle in short gold grass.
    if p.distance_squared(by(3)) < 210. * 210. && brus(x * 0.03 + 3., z * 0.03) > mjuk(140., 210., p.distance(by(3))) { return Mark::Gras; }
    if w[3] > 0.5 { return if soil::vein(p,h) { Mark::Mineral } else { Mark::Ljung }; }
    if w[1] > 0.5 && h < 4. && ny > 0.95 { return Mark::Lera; }
    if w[2] > 0.45 && h > 16. { return Mark::Grus; }
    // Cart traffic exposes soil beneath the turf on the Common.
    if h > 3. && vag_avst(p) < 1.9 { return Mark::Jord; }
    Mark::Gras
}

pub struct Bit { pub h: [f32; K * K], pub mark: [Mark; RAST * RAST], pub obj: Vec<Obj>, growth: std::cell::OnceCell<Vec<ecology::Plant>> }
type Chunk = (bool, i32, i32);
pub struct Varld {
    bitar: Rc<RefCell<HashMap<Chunk, Rc<Bit>>>>,
    platser: Rc<HashMap<Chunk, Vec<Obj>>>,
    pub gap_oppet: Cell<bool>,
    cuts: RefCell<std::collections::HashSet<u64>>,
    cut_revision: Cell<u64>,
}
impl Default for Varld { fn default() -> Self { Self::ny() } }

pub fn ar_under(y: f32) -> bool { y < UNDER + 260.0 }

impl Varld {
    pub fn ny() -> Self {
        let mut platser: HashMap<_, Vec<Obj>> = HashMap::new();
        let mut objekt = platsobjekt();
        ytter::anlagg(&mut objekt);
        foundry::add_to(&mut objekt);
        underfold::add_to(&mut objekt);
        underfold::add_stations(&mut objekt);
        inkwell::works(&mut objekt);
        school::place(&mut objekt);
        villages::add_to(&mut objekt);
        for (i, (under, mut o)) in objekt.into_iter().enumerate() {
            if o.id == 0 { o.id = 0x8000_0000 | i as u32; }
            platser.entry((under, (o.pos.x / BIT).floor() as i32, (o.pos.z / BIT).floor() as i32)).or_default().push(o);
        }
        let mut world = Varld { bitar: Default::default(), platser: Rc::new(platser), gap_oppet: Cell::new(false), cuts: Default::default(), cut_revision: Cell::new(0) };
        roadside::set_up(&mut world);
        world
    }
    /// Load-test travellers can share immutable terrain and its lazy cache.
    /// Each one receives different changes from the server at its own position.
    pub fn traveller_view(&self) -> Self {
        Self {
            bitar: self.bitar.clone(),
            platser: self.platser.clone(),
            gap_oppet: Cell::new(self.gap_oppet.get()),
            cuts: Default::default(),
            cut_revision: Cell::new(0),
        }
    }
    /// Forget pieces far away. The client keeps only what is near.
    pub fn glom(&self, mitt: Vec3, radie: f32) {
        let u = ar_under(mitt.y);
        self.bitar.borrow_mut().retain(|k, _| k.0 == u && ((k.1 as f32 + 0.5) * BIT - mitt.x).hypot((k.2 as f32 + 0.5) * BIT - mitt.z) < radie);
    }
    /// Drop cold terrain without evicting neighbouring players' live ground.
    /// The caller supplies the residency rule. A dropped tile can always be
    /// rebuilt from its coordinates. World changes live in separate storage.
    pub fn retain_ground(&self, mut keep: impl FnMut(bool, Vec2) -> bool) {
        self.bitar.borrow_mut().retain(|&(below, x, z), _| {
            let centre = (vec2(x as f32, z as f32) + Vec2::splat(0.5)) * BIT;
            keep(below, centre)
        });
    }
    pub fn antal_bitar(&self) -> usize { self.bitar.borrow().len() }
    pub fn bit(&self, under: bool, cx: i32, cz: i32) -> Rc<Bit> {
        if let Some(b) = self.bitar.borrow().get(&(under, cx, cz)) { return b.clone(); }
        let b = Rc::new(self.skapa(under, cx, cz));
        self.bitar.borrow_mut().insert((under, cx, cz), b.clone());
        b
    }
    fn skapa(&self, under: bool, cx: i32, cz: i32) -> Bit {
        let (ox, oz) = (cx as f32 * BIT, cz as f32 * BIT);
        let f = if under { hojd_under } else { hojd };
        let mut h = [0.0; K * K];
        for j in 0..K { for i in 0..K { h[j * K + i] = f(ox + i as f32 * 2.0, oz + j as f32 * 2.0); } }
        let mut mark = [Mark::Gras; RAST * RAST];
        for j in 0..RAST { for i in 0..RAST {
            let k = j * K + i;
            let corners = [h[k], h[k + 1], h[k + K], h[k + K + 1]];
            let ny = Bit::normal_y(corners);
            let (x, z) = (ox + i as f32 * 2.0 + 1.0, oz + j as f32 * 2.0 + 1.0);
            // The centre lies on the shared diagonal of the collision
            // triangles. A four-corner average can put a dry bank underwater.
            let floor = Bit::triangle(corners, 0.5, 0.5);
            mark[j * RAST + i] = if under && vec2(x,z).abs().max_element() > LOCAL_HALF {
                expanse::deep::ground(vec2(x,z), floor, ny).0
            } else if under {
                under_mark(vec2(x,z), floor, ny)
            } else { mark_typ(x, z, floor, ny) };
        } }
        let mut obj = self.platser.get(&(under, cx, cz)).cloned().unwrap_or_default();
        let bit = Bit { h, mark, obj: vec![], growth: Default::default() };
        let centre=vec2(ox+16.,oz+16.);
        if centre.abs().max_element() > LOCAL_HALF {return bit;}
        let wooded=!under && matches!(woodland::survey(centre,h[8*K+8],mark[8*RAST+8]),Some(woodland::Stand::Broadleaf | woodland::Stand::Mixed | woodland::Stand::Conifer));
        // Reserve the first nine rolls for historic objects on old saves.
        for n in 0..if wooded { 17u32 } else { 9u32 } {
            let slump = |k: i32| hash(cx * 97 + n as i32 * 13 + k * 1009, cz * 89 + k * 31 + under as i32 * 7001);
            let (x, z) = (ox + slump(1) * BIT, oz + slump(2) * BIT);
            if !under && vaults::in_cut(vec2(x,z)) { continue; }
            let Some(mut sort) = vaxt(under, x, z, &bit, slump(3), slump(4)) else { continue };
            if n>=9 && (!matches!(sort,Objekt::Lov|Objekt::Gran|Objekt::Alder|Objekt::Fir|Objekt::Litter) ||
                obj.iter().any(|o|vec2(o.pos.x-x,o.pos.z-z).length_squared()<3.4*3.4)){continue;}
            let s = if sort == Objekt::Sten { 0.7 + slump(5) * 2.2 } else { 0.8 + slump(5) * 0.7 };
            let y = bit.hojd(x - ox, z - oz);
            let mut rot=slump(6)*6.28;
            let s=if sort==Objekt::Litter {1.}else{s};
            let drop=0.15;
            if matches!(sort,Objekt::Windfall | Objekt::Litter) {
                let dx=f(x+1.,z)-f(x-1.,z);
                let dz=f(x,z+1.)-f(x,z-1.);
                if sort==Objekt::Windfall {
                    // Lay a trunk across the slope. Reject unsupported ends
                    // at ledges and stream beds, even across a tile border.
                    rot=dx.atan2(-dz);
                    let d=vec2(rot.cos(),rot.sin())*2.45*s;
                    if [d,-d].iter().any(|u|(f(x+u.x,z+u.y)-y).abs()>0.34 || vag_avst(vec2(x+u.x,z+u.y))<4.){
                        sort=Objekt::Stubbe;
                    }
                } else {
                    if dx*dx+dz*dz>0.14 {continue;}
                }
            }
            obj.push(Obj { sort, pos: vec3(x, y - drop, z), s, rot, id: ((cx + 512) as u32) << 18 | ((cz + 512) as u32) << 8 | n << 1 | under as u32 });
        }
        Bit { obj, ..bit }
    }
    pub fn hojd(&self, x: f32, z: f32, under: bool) -> f32 {
        let (cx, cz) = ((x / BIT).floor(), (z / BIT).floor());
        self.bit(under, cx as i32, cz as i32).hojd(x - cx * BIT, z - cz * BIT)
    }
    pub fn mark(&self, x: f32, z: f32, under: bool) -> Mark {
        let (cx, cz) = ((x / BIT).floor(), (z / BIT).floor());
        let (u, v) = (x - cx * BIT, z - cz * BIT);
        let (i, j) = (((u / 2.) as usize).min(RAST - 1), ((v / 2.) as usize).min(RAST - 1));
        let bit = self.bit(under, cx as i32, cz as i32);
        let bed = bit.mark[j * RAST + i];
        // Tile meshes and field centres use the exact sample cached above.
        if u == i as f32 * 2. + 1. && v == j as f32 * 2. + 1. { return bed; }
        // At a bank the waterline can cut through a cell. Touching its dry
        // corner must not complete a circuit or fill the traveller's bottle.
        let p = vec2(x, z);
        let local = p.abs().max_element() <= LOCAL_HALF;
        let level = if under {
            if !local {
                let Some(s) = expanse::deep::waters::sample(p) else { return bed };
                let floor=bit.hojd(u,v);
                if floor < s.level {return if s.lava {Mark::Lava} else {Mark::Vatten};}
                if !matches!(bed,Mark::Vatten|Mark::Lava) {return bed;}
                return expanse::deep::ground(p,floor,self.normal(x,z,true).y).0;
            }
            let Some(level) = inkwell::plane(p) else { return bed };
            level
        } else if local {
            rivers::sample(p).map_or(0., |s| s.level)
        } else if let Some(s)=expanse::reach::contact(p) {
            let floor = bit.hojd(u,v);
            if floor < s.level {return if s.lava {Mark::Lava} else {Mark::Vatten};}
            if !matches!(bed,Mark::Vatten|Mark::Lava) {return bed;}
            return mark_typ(x,z,floor,self.normal(x,z,false).y);
        } else { 0. };
        let floor = bit.hojd(u, v);
        if floor < level { return Mark::Vatten; }
        if bed != Mark::Vatten { return bed; }
        // Only a dry contact in a submerged cell needs a fresh bed survey.
        let k = j * K + i;
        let ny = Bit::normal_y([bit.h[k], bit.h[k+1], bit.h[k+K], bit.h[k+K+1]]);
        if under { under_mark(p, floor, ny) } else { mark_typ(x, z, floor, ny) }
    }
    pub fn normal(&self, x: f32, z: f32, under: bool) -> Vec3 {
        let e = 1.0;
        vec3(self.hojd(x - e, z, under) - self.hojd(x + e, z, under), 2.0 * e, self.hojd(x, z - e, under) - self.hojd(x, z + e, under)).normalize()
    }
    pub fn objekt_nara(&self, p: Vec3, r: f32, mut f: impl FnMut(&Obj)) {
        let u = ar_under(p.y);
        for cx in ((p.x - r) / BIT).floor() as i32..=((p.x + r) / BIT).floor() as i32 {
            for cz in ((p.z - r) / BIT).floor() as i32..=((p.z + r) / BIT).floor() as i32 {
                for o in &self.bit(u, cx, cz).obj { f(o); }
            }
        }
    }
}
/// One surface query for save recovery. Use the same triangle and vertex
/// heights as movement without generating a whole tile and its objects.
pub fn surface_floor(x: f32, z: f32) -> f32 {
    sample_floor(x, z, hojd)
}
pub fn under_floor(x: f32, z: f32) -> f32 {
    sample_floor(x, z, hojd_under)
}
fn sample_floor(x: f32, z: f32, height: fn(f32, f32) -> f32) -> f32 {
    let (ox, oz) = ((x / BIT).floor() * BIT, (z / BIT).floor() * BIT);
    Bit::sample(x - ox, z - oz, |i, j| height(ox + i as f32 * 2., oz + j as f32 * 2.))
}

impl Bit {
    pub fn hojd(&self, x: f32, z: f32) -> f32 {
        Self::sample(x, z, |i, j| self.h[j * K + i])
    }
    #[inline]
    fn sample(x: f32, z: f32, h: impl Fn(usize, usize) -> f32) -> f32 {
        let (fx, fz) = ((x / 2.0).clamp(0.0, 15.999), (z / 2.0).clamp(0.0, 15.999));
        let (i, j) = (fx as usize, fz as usize);
        let (u, v) = (fx - i as f32, fz - j as f32);
        Self::triangle([h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)], u, v)
    }
    #[inline]
    fn normal_y([a, b, c, d]: [f32; 4]) -> f32 {
        vec3((a + c - b - d) * 0.25, 1., (a + b - c - d) * 0.25).normalize().y
    }
    #[inline]
    fn triangle([a, b, c, d]: [f32; 4], u: f32, v: f32) -> f32 {
        if u + v < 1.0 { a + (b - a) * u + (c - a) * v } else { d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v) }
    }
}
fn vaxt(under: bool, x: f32, z: f32, b: &Bit, s: f32, t: f32) -> Option<Objekt> {
    let p = vec2(x, z);
    let (lx, lz) = (x.rem_euclid(BIT), z.rem_euclid(BIT));
    let mark = b.mark[((lz / 2.0) as usize).min(15) * RAST + ((lx / 2.0) as usize).min(15)];
    if p.length() < 60.0 || p.length() > VARLD_R - 30.0 { return None; }
    if under && (p.distance_squared(NEDRE) < (VALV_R + 1.).powi(2) || p.length_squared() < 5. * 5.) { return None; }
    if under { if expanse::deep::cleared(vec2(x,z)) || underfold::clear_path(vec2(x, z)) { return None; } return match mark { Mark::Sten => None, _ if s < 0.10 => Some(Objekt::Kristall), _ if s < 0.35 => Some(Objekt::Svamptrad), _ if s < 0.45 => Some(Objekt::Sten), _ if s < 0.52 => Some(Objekt::Glodlok), _ => None }; }
    if matches!(mark, Mark::Vatten | Mark::Lava | Mark::Sten) { return None; }
    let grove=woodland::survey(p,b.hojd(lx,lz),mark);
    if p.length_squared() > (HEM_R - 90.).powi(2) { return ytter::vaxt(p, s, t,grove); }
    if (0..4).any(|i| p.distance(by(i)) < 63.0 || p.distance(REGION[i].mitt) < 40.0 || p.distance(dungeon(i)) < 22.0) || villages::taken(p) || p.distance(LA) < 68.0 || (0..VINDPELARE).any(|i| p.distance(vindpelare(i)) < 20.0) { return None; }
    if wards::home_lane(p) < 7. || foundry::clear(p) || ytter::stig(p) < 6. || VAGAR.with(|v| v.iter().any(|&(a, b)| segavst(p, a, b) < 6.0)) { return None; }
    if let Some(g)=grove {return woodland::plant(g,p,s,t);}
    if s < 0.13 { return Some(Objekt::Sten); }
    let w = pragel(p);
    let lund = brus(x * 0.012 + 50.0, z * 0.012);
    if w[2] > 0.3 { return (t < 0.55).then_some(Objekt::Gran); }
    if w[0] > 0.5 {
        if mark == Mark::Ljung && t < 0.48 { return Some(Objekt::Lov); }
        return (t < 0.25).then_some(Objekt::Dod);
    }
    if w[3] > 0.5 { return if t < 0.14 { Some(Objekt::Svamptrad) } else if t < 0.24 { Some(Objekt::Askvaxt) } else { None }; }
    if w[1] > 0.4 { return (t < 0.4).then_some(Objekt::Palm); }
    if lund > 0.56 { (t < 0.85).then_some(Objekt::Lov) } else { (t < 0.07).then_some(Objekt::Lov) }
}

/// Everything that stands in a set place: villages, pillars, gates, sources of elements.
fn platsobjekt() -> Vec<(bool, Obj)> {
    let mut v = vec![];
    let mut yta = |sort: Objekt, p: Vec2, s: f32, rot: f32| {
        let y = if sort == Objekt::Torn && s == villages::PIER { villages::FOOT } else { hojd(p.x, p.y) };
        v.push((false, Obj { sort, pos: vec3(p.x, y, p.y), s, rot, id: 0 }));
    };
    let ring = |m: Vec2, n: usize, r: f32, fas: f32| (0..n).map(move |i| { let a = i as f32 / n as f32 * 6.2832 + fas; (m + vec2(a.cos(), a.sin()) * r, a) });
    for i in 0..4 {
        let b = by(i);
        for (n, h) in villages::houses(i).iter().take(9).enumerate() { yta(if n == 0 { Objekt::Smedja } else if n == 4 { Objekt::Stall } else { Objekt::Hydda }, h.at, h.s, -h.yaw); }
        // The old roads decide how many towers there are, so that later ids stay.
        let towers = ring(b, 14, 41.0, 0.22).filter(|&(p, _)| GAMLA.with(|v| v.iter().all(|&(x, y)| segavst(p, x, y) > 6.0)));
        for (_, (q, s)) in towers.zip(villages::towers(i)) { yta(Objekt::Torn, q, s, 0.); }
        yta(Objekt::Lager, b, 1.0, 0.0);
        let m = REGION[i].mitt;
        yta(Objekt::Pelare, m, 1.0, 0.0);
        yta(Objekt::Port, m - m.normalize() * 9.0, 1.0, (-m.y).atan2(-m.x));
        yta(Objekt::Andhal, m + m.normalize().perp() * 14.0, 1.0, 0.0);
        let d = dungeon(i);
        yta(Objekt::Port, d, 1.2, (-d.y).atan2(-d.x));
        for (p, a) in ring(d, 6, 10.0, 0.5) { yta(Objekt::Obelisk, p, 0.6, a); }
        // All you need is near, but never right in front of your nose
        for (p, _) in ring(d, 2, 15.0, 1.0) { yta(Objekt::Lager, p, 0.7, 0.0); }
    }
    for (n, h) in villages::houses(villages::TRADE).iter().take(12).enumerate() { yta([Objekt::Hydda, Objekt::Hydda, Objekt::Smedja, Objekt::Stall][n % 4], h.at, h.s, -h.yaw); }
    for p in [vec2(10.6, 9.6), vec2(-11.4, 3.), vec2(-8.6, -5.4)] { yta(Objekt::Lager, LA + p, 1.0, 0.0); }
    yta(Objekt::Andhal, LA + vec2(0.0, 24.0), 1.0, 0.0);
    for i in 0..VINDPELARE { let p = vindpelare(i); yta(Objekt::Vindpelare, p, 1.0, 0.0); for (q, a) in ring(p, 5, 12.0, 0.2) { yta(Objekt::Mur, q, 0.7, a + 1.57); } }
    for (p, _) in ring(Vec2::ZERO, 8, 62.0, 0.39) { yta(Objekt::Andhal, p, 1.2, 0.0); }
    for (p, a) in ring(Vec2::ZERO, 16, GAP_R + 5.0, 0.0) { yta(Objekt::Obelisk, p, 1.0, a); }
    // Storm plants, campfires and crystals spread along the roads so that every element can be found
    for (k, (a, b)) in road_links().into_iter().enumerate() {
        let n = (a.distance(b) / 95.0) as i32;
        for i in 1..=n { let t = i as f32 / (n + 1) as f32; let (site, tangent) = foundry::on_road(a,b,t); let side = tangent.normalize().perp() * 9.0 * if i % 2 == 0 { 1.0 } else { -1.0 }; yta([Objekt::Lager, Objekt::Askvaxt, Objekt::Ring][(k + i as usize) % 3], site + side, 1.0, 0.0); }
    }
    // Himlen
    for (i, &(x, z, y, r)) in OAR[..11].iter().enumerate() {
        if i == 0 { v.push((false, Obj { sort: Objekt::Lager, pos: vec3(x + 6.0, y, z - 4.0), s: 1.0, rot: 0.0, id: 0 })); v.push((false, Obj { sort: Objekt::Lov, pos: vec3(x - 14.0, y - 0.1, z + 10.0), s: 1.8, rot: 0.0, id: 0 })); }
        else { v.push((false, Obj { sort: if i % 2 == 0 { Objekt::Lov } else { Objekt::Obelisk }, pos: vec3(x + r * 0.5, y - 0.1, z + r * 0.35), s: 1.0, rot: 0.0, id: 0 })); }
    }
    // The Underfold: glow bulbs from the Gap towards the deep under Skeld
    let mal = REGION[2].mitt;
    for i in 0..26 { let t = i as f32 / 25.0; let p = mal * t * 0.95 + vec2((i as f32 * 1.9).sin() * 9.0, 0.0); v.push((true, Obj { sort: if i % 3 == 1 { Objekt::Lager } else { Objekt::Glodlok }, pos: vec3(p.x, hojd_under(p.x, p.y), p.y), s: 1.0, rot: 0.0, id: 0 })); }
    let p = mal - mal.normalize() * 30.0;
    v.push((true, Obj { sort: Objekt::Port, pos: vec3(p.x, hojd_under(p.x, p.y), p.y), s: 2.2, rot: 1.57, id: 0 }));
    // New anchors last. Older felled trees and other objects keep their ids.
    v.push((true, Obj { sort: Objekt::Port, pos: vec3(0., hojd_under(0., 0.), 0.), s: 1.1, rot: 1.57, id: 0 }));
    for (a, b, _) in hissar() {
        for p in [a, b] {
            let under = ar_under(p.y);
            let mut satt = |sort, pos, s| v.push((under, Obj { sort, pos, s, rot: 0., id: 0 }));
            for sida in [-1., 1.] {
                let mut q = p + Vec3::X * (2.9 * sida);
                if under { q.y = hojd_under(q.x, q.z); }
                satt(Objekt::Glodlok, q, 0.95);
            }
        }
    }
    for i in 0..12 {
        let vinkel = i as f32 * std::f32::consts::TAU / 12.;
        let q = NEDRE + vec2(vinkel.cos(), vinkel.sin()) * FICKA_R;
        v.push((true, Obj { sort: Objekt::Ring, pos: vec3(q.x, hojd_under(q.x, q.y), q.y), s: 0.46, rot: vinkel, id: 0 }));
    }
    // The trial shaft opens into an enclosed room. The northern lock
    // follows the Gap and always leaves the lift itself clear.
    for i in 0..12 {
        let a = i as f32 * std::f32::consts::TAU / 12.;
        let d = vec2(a.sin(), -a.cos());
        let q = NEDRE + d * 18.;
        for j in 0..4 {
            let id = if i == 0 && j < SLUSS.len() { SLUSS[j] } else { 0 };
            v.push((true, Obj { sort: Objekt::Mur, pos: vec3(q.x, -608. + j as f32 * 4.65, q.y), s: 1.75, rot: a, id }));
        }
        if i % 3 != 0 {
            let q = NEDRE + d * 15.;
            let sort = if i % 2 == 0 { Objekt::Kristall } else { Objekt::Glodlok };
            v.push((true, Obj { sort, pos: vec3(q.x, hojd_under(q.x, q.y), q.y), s: 0.85, rot: a, id: 0 }));
        }
    }
    for (sort, x, z, s) in [(Objekt::Lov, 12., 570., 1.35), (Objekt::Lager, 1., 564., 0.75), (Objekt::Andhal, 6., 553., 1.0)] {
        v.push((false, Obj { sort, pos: vec3(x, OAR[11].2, z), s, rot: 0., id: 0 }));
    }
    // Add last so that existing saved worlds keep the ids of their objects.
    for (i, &(x, z, y, r)) in OAR[12..19].iter().enumerate() {
        let mut satt = |sort, dx, dz, s| {
            let q = vec2(r*dx,r*dz);
            let pos = if sort == Objekt::Andhal { vindbrunn(i+12).unwrap() }
                else { vec3(x+q.x,y+o_relief(i+12,q),z+q.y) };
            v.push((false, Obj { sort, pos, s, rot:i as f32*1.7, id:0 }));
        };
        satt(Objekt::Andhal, 0., 0., 1.);
        satt(Objekt::Lov, -0.57, 0.18, 1.35);
        satt(Objekt::Lov, 0.42, -0.36, 1.07);
        if i % 2 == 1 { satt(Objekt::Lov, -0.28, -0.58, 0.86); }
        if i == 1 { satt(Objekt::Lager, 0.47, 0.39, 1.); }
    }
    let first = v.len();
    skargard::utrusta(&mut v);
    sky_houses::seat_props(&mut v[first..]);
    v
}

// ---- The world's breathing and everything that moves by the clock ----
pub const ANDETAG: f64 = 60.0;
/// -1 = full inhalation, 0 = holding its breath, 1 = full exhalation.
pub fn andning(t: f64) -> f32 {
    let f = (t.rem_euclid(ANDETAG)) as f32;
    if f < 26.0 { mjuk(0.0, 4.0, f) * mjuk(26.0, 22.0, f) } else if f < 30.0 { 0.0 } else if f < 56.0 { -mjuk(30.0, 34.0, f) * mjuk(56.0, 52.0, f) } else { 0.0 }
}
/// In still air the next pressure wave first reaches the water in the bowls (L-02).
/// The sign gives the next wind direction. The same clock after reconnecting too.
pub fn vindvarsel(t: f64) -> f32 {
    if andning(t) == 0.0 { andning(t + 4.0) } else { 0.0 }
}
/// Direction and strength of the wind: out from the Gap on exhalation, in towards it on inhalation.
pub fn vind(p: Vec3, t: f64) -> Vec2 { vec2(p.x, p.z).normalize_or(Vec2::X) * andning(t) }

/// Walking mountains and sky rays. Their place is a pure function of time, so they cost no network traffic.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Vandrare { Berg, Rocka }
pub fn vandrare(t: f64) -> [(Vandrare, Vec3, f32, f32); 8] {
    // Count the laps in f64: world time is seconds since 1970, and f32 would have lost all precision
    let varv = |k: f64| (t * k).rem_euclid(std::f64::consts::TAU) as f32;
    std::array::from_fn(|i| {
        if i < 3 {
            let v = varv(0.0021) + i as f32 * 2.09;
            let r = 520.0 + (v * 3.0).sin() * 40.0;
            let (x, z) = (v.cos() * r, v.sin() * r);
            (Vandrare::Berg, vec3(x, hojd(x, z).max(0.0) + 15.0 + varv(0.8).sin() * 0.25, z), 8.0, -v)
        } else {
            let v = varv(0.017) + i as f32 * 1.256;
            let r = 230.0 + 120.0 * (i as f32 - 3.0);
            (Vandrare::Rocka, vec3(v.cos() * r, 150.0 + 28.0 * i as f32 + (varv(0.21) + i as f32).sin() * 14.0, v.sin() * r), 4.5, -v)
        }
    })
}
pub fn vandrar_hinder(p: Vec3, t: f64, ut: &mut Vec<Hinder>) {
    if ar_under(p.y) { return; }
    ferry::obstacles(p, t, ut);
    let (a, b) = (vandrare(t), vandrare(t + 0.05));
    for i in 0..a.len() {
        let (sort, q, r, rot) = a[i];
        if (q.x - p.x).hypot(q.z - p.z) > 30.0 { continue; }
        let fart = (b[i].1 - q) / 0.05;
        ut.push(Hinder { fart, surface: if sort == Vandrare::Berg {Mark::Sten} else {Mark::Tra}, id: 0xF000_0000 + i as u32, ..Hinder::cyl(q.x, q.z, r, q.y - if sort == Vandrare::Berg { 5.0 } else { 1.0 }, q.y) });
        if sort == Vandrare::Berg {
            // Vines along the side to climb
            for k in 0..4 { let v = rot + k as f32 * 1.57; let (x, z) = (q.x + v.cos() * (r + 0.4), q.z + v.sin() * (r + 0.4)); ut.push(Hinder { fart, id: 0xF000_0100 + (i * 4 + k) as u32, ..Hinder::cyl(x, z, 0.9, q.y - 22.0, q.y) }); }
        }
    }
}

#[cfg(test)]
mod places_test;
#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn skalens_ring_foregar_vindens_vandning() {
        for start in [-60.0, 0.0, 1_798_459_200.0] {
            for i in 0..600 {
                let t = start + i as f64 / 10.0;
                let v = vindvarsel(t);
                if (261..=300).contains(&i) || (561..=599).contains(&i) || i == 0 {
                    assert_eq!(andning(t), 0.0);
                    assert!(v.abs() > 0.0 && v.abs() <= 1.0);
                    assert_eq!(v.signum(), vind(vec3(1., 0., 0.), t + 5.0).x.signum());
                    assert!(v.abs() > vindvarsel(t - 0.1).abs());
                } else {
                    assert_eq!(v, 0.0);
                }
            }
        }
    }

    #[test]
    fn varlden_ar_deterministisk_och_farbar() {
        let v = Varld::ny();
        assert_eq!(hojd(123.4, -567.8), hojd(123.4, -567.8));
        for i in 0..4 {
            // Brindlewick lies low by the mere. The other squares keep the old height.
            let floor = if i == 1 { 1.9 } else { 10.0 };
            assert!((v.hojd(by(i).x, by(i).y, false) - floor).abs() < 1.0 && v.normal(by(i).x, by(i).y, false).y > 0.98);
            assert!(region_vid(REGION[i].mitt) == Some(i));
        }
        // The roads must not be too steep to walk (except the broken causeway in the Merrowen lake)
        for (n, (a, b)) in vagar().into_iter().enumerate() {
            let steg = (a.distance(b) / 4.0) as i32;
            for i in 0..steg { let p = a.lerp(b, i as f32 / steg as f32); let ny = v.normal(p.x, p.y, false).y; assert!(ny > 0.6 || region_vid(p) == Some(1), "road {n} steep at {p}: {ny}"); }
        }
    }
    #[test]
    fn underlandet_ar_ytan_upp_och_ner() {
        assert!(hojd(0.0, -950.0) > 100.0 && hojd_under(0.0, -950.0) < UNDER - 70.0);
        assert!(hojd_under(-950.0, 120.0) > hojd_under(0.0, -950.0));
    }
    #[test]
    fn alla_marktyper_finns() {
        let mut sedda = std::collections::HashSet::new();
        let v = Varld::ny();
        for i in -70..70 { for j in -70..70 { sedda.insert(v.mark(i as f32 * 20.0, j as f32 * 20.0, false) as u8); } }
        for m in [Mark::Gras, Mark::Ljung, Mark::Sno, Mark::Aska, Mark::Sand, Mark::Sten, Mark::Vatten, Mark::Lava] { assert!(sedda.contains(&(m as u8)), "{m:?} saknas"); }
    }
}
