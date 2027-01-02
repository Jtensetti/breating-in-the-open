//! Routes beyond the original coast. The movement simulation,
//! terrain client and illustrated map share the same height field.
//! W-09 defines the order. Preserve existing IDs for saved discoveries.
use super::{HEM_R, Mark, Obj, Objekt, VARLD_R, Vec2, brus, fbm, lerp, mjuk, segavst, vec2, vec3};
use crate::adress::{Adress, Hojdlager};
use crate::kust::Kust;
use std::sync::OnceLock;

pub mod cairnfall;
mod landforms;

#[derive(Clone, Copy, Debug)]
pub struct Ort {
    pub land: &'static str,
    pub ort: &'static str,
    pub mitt: Vec2,
    pub leder: [&'static str; 2],
    // Distance from the market along each local axis, then the elevation of each workplace.
    gard: [(f32, f32, f32); 2],
}

impl Ort {
    pub(super) fn outer_grade(&self) -> f32 { self.gard[1].2 }
    // The quay faces away from the path to the outer workplace.
    pub(super) fn hav(&self) -> Vec2 {
        let ut = self.mitt.normalize();
        (ut - ut.perp() * self.gard[1].1.signum() * 0.49).normalize()
    }

    pub fn kaj(&self) -> Vec2 {
        self.mitt + self.hav() * 72.
    }

    pub fn mal(&self, k: usize) -> Vec2 {
        let ut = self.mitt.normalize();
        let (r, s, _) = self.gard[k];
        (self.mitt + ut * r + ut.perp() * s).round()
    }
}

pub const YTTRE: [Ort; 12] = [
    Ort {
        land: "Rimewake",
        ort: "Hullfast",
        mitt: vec2(0., -2688.),
        leder: ["White Net", "The Walking Pier"],
        gard: [(-526., 212., 31.), (488., -151., 2.)],
    },
    Ort {
        land: "The Velvet Fens",
        ort: "Pillowbank",
        mitt: vec2(1344., -2328.),
        leder: ["Mosswater", "The Bellows Bog"],
        gard: [(-287., -360., 3.), (422., 326., 4.)],
    },
    Ort {
        land: "Kerrith Sound",
        ort: "Easting",
        mitt: vec2(2328., -1344.),
        leder: ["Grey Fiddle", "The Rope Parliament"],
        gard: [(-430., 140., 44.), (346., 384., 11.)],
    },
    Ort {
        land: "The Ochre Reach",
        ort: "Salt Hoof",
        mitt: vec2(2688., 0.),
        leder: ["The Long Awning", "Seven Tents"],
        gard: [(-432., -249., 12.), (605., 146., 27.)],
    },
    Ort {
        land: "Cairnfall",
        ort: "Vesper Gate",
        mitt: vec2(2328., 1344.),
        leder: ["The Empty Inn", "Half a Bridge"],
        gard: [(-608., 209., 28.), (522., -340., 59.)],
    },
    Ort {
        land: "The Porcelain Hills",
        ort: "Kilnsea",
        mitt: vec2(1344., 2328.),
        leder: ["Blue Handle", "The Crazed Road"],
        gard: [(-374., -281., 48.), (359., -388., 21.)],
    },
    Ort {
        land: "The Black Aprons",
        ort: "Greasewater",
        mitt: vec2(0., 2688.),
        leder: ["Whetstone", "The Ash Tables"],
        gard: [(-524., 260., 13.), (610., -226., 51.)],
    },
    Ort {
        land: "The Thirsting Coast",
        ort: "Ladles",
        mitt: vec2(-1344., 2328.),
        leder: ["Orphan Spit", "The Bitter Pump"],
        gard: [(-345., 345., 3.), (440., 230., 6.)],
    },
    Ort {
        land: "Tern Orchard",
        ort: "White Pippin",
        mitt: vec2(-2328., 1344.),
        leder: ["The Roost", "Windfall Quay"],
        gard: [(-558., -332., 32.), (399., 366., 2.)],
    },
    Ort {
        land: "The Low Republic",
        ort: "Fenmarket",
        mitt: vec2(-2688., 0.),
        leder: ["The Narrow Court", "Goose Island"],
        gard: [(-451., 190., 4.), (560., -350., 5.)],
    },
    Ort {
        land: "Gannetglass",
        ort: "Needle Port",
        mitt: vec2(-2328., -1344.),
        leder: ["The Splinter", "Honey Shoal"],
        gard: [(-342., -408., 51.), (518., 330., 2.)],
    },
    Ort {
        land: "The Thawing March",
        ort: "Winter Ferry",
        mitt: vec2(-1344., -2328.),
        leder: ["Broken Ladle", "Foxglove Tarn"],
        gard: [(-560., -164., 16.), (545., 284., 49.)],
    },
];

// Each stretch of coast meets both neighbours. Use the nearest two ports
// to blend landforms, including where the circuit closes in the north.
fn grannar(p: Vec2) -> (usize, usize, f32) {
    let (mut a, mut b) = (0, 0);
    let (mut da, mut db) = (f32::INFINITY, f32::INFINITY);
    for (i, ort) in YTTRE.iter().enumerate() {
        let d = p.distance_squared(ort.mitt);
        if d < da {
            b = a;
            db = da;
            a = i;
            da = d;
        } else if d < db {
            b = i;
            db = d;
        }
    }
    (a, b, 0.5 * mjuk(660_000., 0., db - da))
}

/// Both the chart and the client use the same districts.
pub fn bygd(p: Vec2) -> usize {
    grannar(p).0
}

// Each link between ports has two bends with distinct elevations.
// Positive offsets point towards the strait. Follow the road clockwise
// from the ice shelf past the bog, the cliffs of the Sound and the salt road.
// Level the approaches so every road meets the square at ground level.
const KRONOR: [(f32, f32, f32, f32); 12] = [
    (72., -132., 34., 3.),
    (-86., -151., 4., 24.),
    (156., -42., 45., 14.),
    (-95., 116., 13., 49.),
    (158., 96., 62., 44.),
    (-143., 58., 40., 11.),
    (60., -108., 19., 3.),
    (-91., -46., 4., 12.),
    (-123., 153., 25., 4.),
    (128., 64., 3., 22.),
    (-99., 131., 41., 31.),
    (-146., 58., 54., 10.),
];

pub(super) fn ring(i: usize, t: f32) -> (Vec2, f32) {
    let a = YTTRE[i].mitt;
    let b = YTTRE[(i + 1) % 12].mitt;
    let (x, y, h, k) = KRONOR[i];
    let (sida, hojd) = if t < 0.35 {
        let w = mjuk(0.10, 0.35, t);
        (x * w, lerp(8., h, w))
    } else if t < 0.64 {
        let w = mjuk(0.35, 0.64, t);
        (lerp(x, y, w), lerp(h, k, w))
    } else {
        let w = mjuk(0.90, 0.64, t);
        (y * w, lerp(8., k, w))
    };
    (a.lerp(b, t) + (b - a).normalize().perp() * sida, hojd)
}

/// Low stone causeways cross the strait in four directions. At each
/// town the coastal road meets two local branches.
fn leder(p: Vec2, i: usize) -> (f32, f32, f32) {
    let ort = &YTTRE[i];
    let m = ort.mitt;
    let mut avst = if i % 3 == 0 {
        segavst(p, m, m.normalize() * (HEM_R - 90.))
    } else {
        f32::INFINITY
    };
    let mut hojd = 8.;
    for k in [(i + 11) % 12, i] {
        let a = YTTRE[k].mitt;
        let v = YTTRE[(k + 1) % 12].mitt - a;
        let t = ((p - a).dot(v) / v.length_squared()).clamp(0., 1.);
        let (q, h) = ring(k, t);
        let d = p.distance(q);
        if d < avst {
            avst = d;
            hojd = h;
        }
    }
    let hav = ort.hav();
    let steg = (p - m).dot(hav).clamp(0., 72.);
    let kaj = p.distance(m + hav * steg);
    if kaj < avst {
        avst = kaj;
        hojd = lerp(8., 1.7, mjuk(30., 68., steg));
    }
    let mut torg = p.distance(m) - 30.;
    for k in 0..2 {
        let mal = ort.mal(k);
        let v = mal - m;
        let t = ((p - m).dot(v) / v.length_squared()).clamp(0., 1.);
        let d = p.distance(m + v * t);
        torg = torg.min(p.distance(mal) - 18.);
        if d < avst {
            avst = d;
            hojd = lerp(8., ort.gard[k].2, mjuk(0.13, 0.93, t));
        }
    }
    (avst, hojd, torg)
}

// The trail skirts the inland cliffs between the gate and the lighthouse.
// The map and terrain share this path. Preserve the heights here because
// they determine the locations and IDs of discoveries in older worlds.
pub const STIG: [Vec2; 8] = [
    vec2(760., 300.),
    vec2(696., 354.),
    vec2(788., 430.),
    vec2(991., 426.),
    vec2(1178., 373.),
    vec2(1281., 242.),
    vec2(1338., 92.),
    vec2(1360., 0.),
];

pub(super) fn stig(p: Vec2) -> f32 {
    if p.length_squared() < 735. * 735. {
        return f32::INFINITY;
    }
    let q = if p.x.abs() > p.y.abs() {
        p * p.x.signum()
    } else {
        -p.perp() * p.y.signum()
    };
    STIG.windows(2)
        .map(|w| segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

// A clan can place a building up to 40 m from its heartstone.
// Allow extra space for pedestrians and existing buildings.
pub(crate) fn farled_fri(p: Vec2) -> bool {
    if p.length_squared() < (HEM_R - 90.).powi(2) {
        return super::wards::home_lane(p) > 54. && stig(p) > 54. && (p.x < -354. || p.x > 54. || p.y < 516. || p.y > 814.
            || super::foundry::LANE.windows(2).all(|w| segavst(p,w[0],w[1]) > 54.));
    }
    let i = bygd(p);
    let ort = YTTRE[i];
    !super::wards::clear(i,p,54.) && vag(p) > 54. && p.distance(ort.mitt) > 80. && (0..2).all(|k| p.distance(ort.mal(k)) > 65.)
}

pub(super) fn vag(p: Vec2) -> f32 {
    let i = bygd(p);
    let (d, _, torg) = leder(p, i);
    d.min(super::wards::road_distance(i,p)).min((torg + 18.).max(0.)).min(cairnfall::distance(p))
}

// Broad relief from the same world and integer generator as langresa.
// One sampled map (65 × 65 × 4 bytes), independent of visit order.
// Compute valleys, coasts, ridges and finer detail per chunk on demand.
fn grund(p: Vec2) -> f32 {
    const N: usize = 65;
    static RASTER: OnceLock<Vec<f32>> = OnceLock::new();
    let data = RASTER.get_or_init(|| {
        let kust = Kust::ny(5729, 1).unwrap();
        let start = Adress::noll(None, Hojdlager::Reach);
        (0..N * N)
            .map(|k| {
                let x = (k % N) as i64 - 32;
                let z = (k / N) as i64 - 32;
                let p = start.flytta_mm([x * 128000, 0, z * 128000]).unwrap();
                kust.hojd_mm(p) as f32 * 0.001
            })
            .collect()
    });
    let q = p * (1. / 128.) + Vec2::splat(32.);
    let (x, z) = (q.x as usize, q.y as usize);
    let f = q - q.floor();
    let rad = |k| lerp(data[k], data[k + 1], f.x);
    lerp(rad(z * N + x), rad((z + 1) * N + x), f.y)
}

// Each district has a landform that shapes soil, vegetation and sight lines
// along the road. Keep peaks below the boundary of the sky layer.
fn form(i: usize, p: Vec2, a: f32, b: f32, c: f32) -> f32 {
    let rygg = 1. - (2. * b - 1.).abs();
    match i {
        0 => -10. + 16. * mjuk(0.34, 0.41, a) + 52. * mjuk(0.49, 0.85, a) * rygg, // pack ice
        1 => -4. + 12. * mjuk(0.34, 0.69, a) - 5. * mjuk(0.72, 0.97, rygg),       // peat islands
        2 => -13. + 51. * mjuk(0.41, 0.70, a) + 22. * (b - 0.5),                  // sheer straits
        3 => 7. + (a - 0.5) * 3. + 0.54 * (p.y * 0.049 + 5. * a).sin(), // salt pan
        4 => 10. + 92. * (rygg * rygg) * mjuk(0.32, 0.76, a) + c * 6.,    // sharp ridges
        5 => 8. + a * a * 69. - 19. * mjuk(0.82, 0.99, rygg),             // glazed fissures
        6 => 3. + a * 13. + 48. * mjuk(0.53, 0.69, b) - 42. * mjuk(0.69, 0.82, b),
        7 => -8. + 15. * mjuk(0.38, 0.55, a) + 5. * (c - 0.5), // sandbars
        8 => 4. + 47. * a * a + 12. * (b - 0.5),               // orchard hills
        9 => -6. + 13. * a + 3. * (b - 0.5),                   // channels
        10 => -10. + 56. * mjuk(0.39, 0.65, a) * mjuk(0.46, 0.73, b) + 6. * b, // rock spires
        _ => -6. + 83. * a * a + 20. * (b - 0.5),              // glacial lakes
    }
}

// Retain the old reference surface for underground elevations and saved sites.
pub(super) fn hojd(p: Vec2, r: f32) -> f32 {
    ground(p, r, false)
}

pub(super) fn blockout(p: Vec2, r: f32) -> f32 {
    ground(p, r, true)
}

fn ground(p: Vec2, r: f32, modern: bool) -> f32 {
    if r >= VARLD_R {
        return -16.;
    }
    let (i, j, vikt) = grannar(p);
    let (vag, krona, gard) = leder(p, i);
    let (x, z) = (p.x, p.y);
    let a = (fbm(x * 0.0043, z * 0.0043, 3) + grund(p) * 0.0019).clamp(0., 1.);
    let b = fbm(x * 0.012, z * 0.012, 2);
    let c = brus(x * 0.083, z * 0.083);
    let weight = if modern {
        landforms::influence(p, r, vag, gard, i, j)
    } else {
        0.
    };
    let district = |k| {
        let old = form(k, p, a, b, c);
        if weight > 0. {
            lerp(old, landforms::profile(k, p, a, b, old), weight)
        } else {
            old
        }
    };
    let mut h = district(i);
    if vikt > 0. {
        h = lerp(h, district(j), vikt);
    }
    if weight > 0. {
        // Pans, fens and tideways are meant to lie level.
        const FOLDS: [f32; 12] = [0.5, 0., 0.4, 0., 0.6, 0.7, 0.5, 0.35, 0.9, 0., 0.3, 0.6];
        h += weight * lerp(FOLDS[i], FOLDS[j], vikt) * super::swell::at(p) * mjuk(3., 14., h);
    }
    // The tidal channel widens from the quay outwards, following the lower
    // ground as it approaches the sea. Both workplaces sit on dry land.
    let ort = &YTTRE[i];
    let q = p - ort.mitt;
    let ut = ort.mitt.normalize();
    let fram = q.dot(ut);
    if fram > 26. {
        let sid = q.dot(ut.perp());
        let brus = mjuk(105., 680., fram);
        let mitt = -ort.gard[1].1.signum() * (fram * 0.49).min(192.)
            + brus * (380. * (a - 0.5) + 93. * (b - 0.5));
        let bredd = 16. + mjuk(43., 161., fram) * (21. + 80. * a) + brus * 61.;
        let strand = mjuk(bredd + 26. + 0.7 * h.max(0.), bredd, (sid - mitt).abs());
        h = lerp(h, -6.5 - 12. * a, strand * mjuk(26., 59., fram));
    }
    // A winding strait separates the land masses.
    let sund = (r - (1670. + 127. * (a - 0.5))).abs();
    h = lerp(h, -12., mjuk(238., 72., sund));
    // The peat hollows and salt grit need the same crossfade as the
    // large contours. A hard switch here otherwise cuts a 4 m step along
    // the boundary between the Low Republic and the orchard.
    let overlap = if modern && vikt > 0. {
        vikt * mjuk(1860., 1880., r) * mjuk(1., 6., vag)
    } else {
        0.
    };
    let grit = |k| if k == 3 { 0.19 } else { 1.35 };
    h = lerp(
        h + lerp(grit(i), grit(j), overlap) * (c - 0.5),
        -16.,
        mjuk(3420. + a * 260., VARLD_R, r),
    );
    let shore = |k| super::woodland::shore(p, k, h, vag, sund);
    h = if overlap > 0. {
        lerp(shore(i), shore(j), overlap)
    } else {
        shore(i)
    };
    // Keep a gentle grade even through deep valleys. In the strait,
    // the causeway drops to a few metres above the waterline.
    let bro = mjuk(432., 110., sund);
    let v = lerp(krona, 2.4, bro);
    let bredd = (h - v).abs().min(68.) * 0.8;
    let skuldra = mjuk(22. + bredd, 6., vag);
    h = lerp(h, v, skuldra);
    let h = lerp(h, krona, mjuk(32. + bredd, 1., gard));
    let h = if i == 4 { cairnfall::relief(p,h,b,c) } else { h };
    super::rivers::steps::carve(p, super::rivers::carve(p, super::wards::relief(i,p,h,b,c)))
}

/// Sheets of bare pack ice between the snowfields of Rimewake. As slippery as they look.
pub fn floe(p: Vec2) -> bool {
    p.length_squared() > HEM_R * HEM_R && p.abs().max_element() < super::LOCAL_HALF && jordbygd(p) == 0
        && 0.7 * brus(p.x / 46., p.y / 46. + 3.) + 0.3 * brus(p.x / 15., p.y / 15.) > 0.56
        && vag(p) > 11. && !super::wards::clear(0, p, 6.)
}

/// Soil follows the folds of the land across district boundaries.
/// The client uses this distribution to colour grass and terrain.
pub fn jordbygd(p: Vec2) -> usize {
    let v = 165. * (brus(p.x * 0.008, p.y * 0.008) - 0.5);
    bygd(p + p.perp() * (v / 2688.))
}

pub(super) fn mark(p: Vec2, h: f32, ny: f32) -> Mark {
    let district = jordbygd(p);
    if matches!(district, 1 | 9) && let Some(m) = super::soil::fen(p, h, ny) { return m; }
    if h < 1.5 { return Mark::Sand; }
    match district {
        // The clay pits, exposed glass faces and volcanic cuts follow the
        // same veins that miners reach in the galleries below.
        5 | 6 | 10 if h > 8. && super::soil::vein(p,h) => Mark::Mineral,
        2 | 4 | 5 | 10 | 11 if ny < 0.9 => Mark::Grus,
        // Root beds leave broad strips of soil across the pasture.
        8 if ny > 0.93 && brus(p.x/41., p.y/19.) > 0.62 => Mark::Jord,
        0 => Mark::Sno,
        1 | 9 => Mark::Moss,
        2 | 10 if h > 25. => Mark::Sten,
        3 | 7 => Mark::Sand,
        4 if h > 40. => Mark::Sten,
        4 | 11 if h < 32. => Mark::Ljung,
        5 => {
            if h > 31. {
                Mark::Sten
            } else {
                Mark::Ljung
            }
        }
        6 => Mark::Aska,
        11 => Mark::Sno,
        _ => Mark::Gras,
    }
}

/// The pasture type also controls which animals populate the area.
pub(super) fn pragel(p: Vec2) -> [f32; 4] {
    let k = match bygd(p) {
        0 | 11 => 2,
        1 | 2 | 7 | 9 | 10 => 1,
        3 | 4 => 3,
        6 => 0,
        _ => 4,
    };
    std::array::from_fn(|i| if i == k { 1. } else { 0. })
}

pub(super) fn vaxt(p: Vec2, s: f32, t: f32, grove: Option<super::woodland::Stand>) -> Option<Objekt> {
    use Objekt::*;
    let i = bygd(p);
    let (vag, _, torg) = leder(p, i);
    if super::rivers::sample(p).is_some() || super::wards::clear(i,p,0.) || floe(p) || vag < 6. || torg < 3. || (i == 4 && cairnfall::clear(p)) {
        return None;
    }
    if let Some(a)=super::strand::at(p) {return super::strand::vegetation(a,p,s,t);}
    if let Some(g)=grove {return super::woodland::plant(g,p,s,t);}
    let skog = brus(p.x * 0.009, p.y * 0.009) > 0.46;
    if s < 0.075 {
        return Some(Sten);
    }
    let (vaxt, tat) = match jordbygd(p) {
        0 | 11 => (Gran, 0.59),
        1 => (Svamptrad, 0.57),
        2 | 9 => (Lov, 0.43),
        3 => (Dod, 0.09),
        4 => (Gran, 0.31),
        5 => (Askvaxt, 0.23),
        6 => (Dod, 0.25),
        7 | 10 => (Palm, 0.3),
        _ => (Lov, 0.88),
    };
    (t < if skog { tat } else { tat * 0.17 }).then_some(vaxt)
}

// Reserve 4,096 IDs per district, separate from the legacy ranges.
// Felling an oak must never remove a stone in another port.
pub(super) fn anlagg(v: &mut Vec<(bool, Obj)>) {
    static OBJEKT: OnceLock<Vec<(bool, Obj)>> = OnceLock::new();
    v.extend_from_slice(OBJEKT.get_or_init(|| {
        let mut v = Vec::new();
        satt_ut(&mut v);
        cairnfall::place(&mut v);
        super::wards::salt_quarter_objects(&mut v);
        super::wards::moor_objects(&mut v);
        super::wards::graft_objects(&mut v);
        v
    }));
}

fn satt_ut(v: &mut Vec<(bool, Obj)>) {
    use Objekt::*;
    use std::f32::consts::TAU;
    for (i, ort) in YTTRE.iter().enumerate() {
        let m = ort.mitt;
        let ut = m.normalize();
        let sida = ut.perp();
        let vinkel = ut.y.atan2(ut.x);
        let mut satt = |slot: u32, sort, p: Vec2, s, rot| {
            let id = 0xe200_0000 | ((i as u32) << 12) | slot;
            let pos = vec3(p.x, super::hojd(p.x, p.y), p.y);
            v.push((
                false,
                Obj {
                    sort,
                    pos,
                    s,
                    rot,
                    id,
                },
            ));
        };
        // The bronze grate lies north of every market. The two lights
        // show travellers where to catch the updraft after dark.
        let brunn = m - vec2(0., 18.);
        satt(0, Andhal, brunn, 1., 0.);
        for (n, dx) in [-3.6, 3.6].into_iter().enumerate() {
            satt(1 + n as u32, Glodlok, brunn + vec2(dx, 0.), 1.25, 0.);
        }
        let kaj = ort.kaj();
        let normal = ort.hav().perp();
        for (k, sida) in [-1., 1.].into_iter().enumerate() {
            satt(4 + k as u32, Glodlok, kaj + normal * sida * 3.1, 1.2, 0.);
            satt(
                6 + k as u32,
                Obelisk,
                kaj + normal * sida * 4.8 - ort.hav() * 8.,
                0.46,
                vinkel,
            );
        }
        // Three layouts group buildings along lanes, around a courtyard or in
        // rows along the quay. Keep all approaches and the updraft clear.
        let plan = match i {
            0 | 2 | 7 | 9 | 10 => 0,
            1 | 3 | 8 => 1,
            _ => 2,
        };
        let mut hus = Vec::new();
        for n in 0..24 {
            let a = n as f32 * TAU / 24. + 0.13 * i as f32;
            let d = vec2(a.cos(), a.sin());
            let q = match plan {
                0 => ut * if n % 2 == 0 { 18. } else { -19. } + sida * ((n / 2) as f32 - 5.5) * 4.,
                1 => d * (17. + ((n * 7 + i) % 10) as f32),
                _ => d * if n % 3 == 0 { 16. } else { 26. },
            };
            let p = m + q;
            let (vag, _, _) = leder(p, i);
            if q.length() > 28.
                || vag < 5.5
                || p.distance(brunn) < 9.
                || q.x.abs().min(q.y.abs()) < 4.5
                || hus.iter().any(|b: &Vec2| b.distance(p) < 8.)
            {
                continue;
            }
            let k = hus.len();
            let sort = match (i, k) {
                (0 | 2 | 9 | 10, 0) => Torn,
                (1 | 3 | 8 | 11, 0) => Stall,
                (_, 0) => Smedja,
                (3 | 7, 2..=4) => Stall,
                (4 | 6, 2 | 5) => Torn,
                (5, 1..=2) => Smedja,
                (_, 3) => Stall,
                _ => Hydda,
            };
            let s = match sort {
                Torn => 1.35,
                _ => 0.91 + 0.085 * ((n + i) % 4) as f32,
            };
            satt(16 + n as u32, sort, p, s, (-q).y.atan2((-q).x));
            hus.push(p);
        }
        // Resources for tools sit between buildings. Travellers can continue
        // along the road or catch the updraft without completing a task.
        let resurs = [
            Kristall, Askvaxt, Kristall, Lager, Lager, Askvaxt, Lager, Lager, Lov, Askvaxt,
            Kristall, Kristall,
        ][i];
        for (n, b) in [Lager, resurs].into_iter().enumerate() {
            // Keep fires away from the paths across the square.
            let sida = if n == 0 { -1. } else { 1. };
            let p = (0..24)
                .map(|k| {
                    let a = 0.25 + (k as f32) * 0.115;
                    m + vec2(a.sin() * sida, a.cos()) * 11.8
                })
                .filter(|p| hus.iter().all(|b| b.distance(*p) > 4.4))
                .max_by(|a, b| leder(*a, i).0.total_cmp(&leder(*b, i).0))
                .unwrap_or(m + vec2(sida * 9., 8.));
            satt(42 + n as u32, b, p, 0.87, 0.);
        }

        // Each branch has its own workplace. The indices follow Ort.leder,
        // first inland, then towards the sea.
        for k in 0..2 {
            let p = ort.mal(k);
            // Salvaged rails leave room to turn north or continue onto
            // the west lip. Keep the eight original slots at the crossing.
            if i == 4 && k == 1 {
                cairnfall::west_approach(&mut satt);
                continue;
            }
            let d = (p - m).normalize();
            let s = d.perp();
            let mut detalj = |slot, sort, x: f32, z: f32, skala| {
                satt(
                    128 + 64 * k as u32 + slot,
                    sort,
                    p + s * x + d * z,
                    skala,
                    vinkel,
                );
            };
            let (byggnad, spor) = match (i, k) {
                (0, 0) => (Stall, Kristall),
                (0, _) => (Torn, Gran),
                (1, 0) => (Hydda, Svamptrad),
                (1, _) => (Smedja, Glodlok),
                (2, 0) => (Torn, Obelisk),
                (2, _) => (Stall, Hydda),
                (3, 0) => (Stall, Palm),
                (3, _) => (Stall, Stall),
                (4, 0) => (Hydda, Dod),
                (5, 0) => (Smedja, Askvaxt),
                (5, _) => (Mur, Kristall),
                (6, 0) => (Smedja, Sten),
                (6, _) => (Smedja, Lager),
                (7, 0) => (Torn, Sten),
                (7, _) => (Stall, Askvaxt),
                (8, 0) => (Hydda, Lov),
                (8, _) => (Stall, Palm),
                (9, 0) => (Torn, Hydda),
                (9, _) => (Hydda, Lov),
                (10, 0) => (Torn, Kristall),
                (10, _) => (Obelisk, Glodlok),
                (_, 0) => (Mur, Gran),
                _ => (Hydda, Kristall),
            };
            detalj(0, byggnad, 0., 12., 1.16);
            detalj(1, Lager, -5., 3., 0.85);
            // The stalls at Seven Tents and houses at The Narrow Court
            // have their own collision shapes.
            for j in 0..3 {
                for (n, tecken) in [-1., 1.].into_iter().enumerate() {
                    let x = tecken * 10.;
                    let skala = if matches!(spor, Stall | Hydda | Mur) {
                        0.92
                    } else {
                        0.88 + 0.29 * j as f32
                    };
                    detalj(2 + 2 * j + n as u32, spor, x, -8. + 8. * j as f32, skala);
                }
            }
        }

        // Follow the road clockwise. A fire, a vent and two tall landmarks
        // guide travellers before the next market appears.
        let marke = match i {
            0 | 10 | 11 => Kristall,
            1 | 9 => Svamptrad,
            3 | 7 => Palm,
            6 => Dod,
            _ => Obelisk,
        };
        for (n, sort) in [Lager, marke, Andhal, Torn, Lager].into_iter().enumerate() {
            let hash = super::hash(i as i32, n as i32);
            let t = ((n + 1) as f32 + 0.46 * (hash - 0.5)) / 6.;
            let p = ring(i, t).0;
            let fram = (ring(i, t + 0.001).0 - ring(i, t - 0.001).0).normalize();
            let normal = fram.perp();
            let sid = if n % 2 == 0 { 1. } else { -1. };
            let rot = fram.y.atan2(fram.x);
            satt(320 + n as u32, sort, p + normal * 5.2 * sid, 1., rot);
            match n {
                0 if i % 3 == 1 => satt(330, Stall, p - normal * 5., 0.95, rot),
                2 => {
                    satt(331, Glodlok, p - normal * 4. - fram * 3., 1.15, rot);
                    satt(332, Glodlok, p - normal * 4. + fram * 3., 1.15, rot);
                }
                3 if i % 3 != 1 => {
                    satt(333, Mur, p - normal * 5.2 - fram * 5.8, 1., rot);
                    satt(
                        334,
                        if i % 3 == 2 { Torn } else { Mur },
                        p + normal * 5.2,
                        0.84,
                        rot,
                    );
                }
                4 if i % 3 == 0 => satt(335, Hydda, p - normal * 5., 0.95, rot),
                _ => {}
            }
        }
        // Lights mark the narrow crossing.
        if i % 3 == 0 {
            for j in 0..9 {
                let p = ut * (1440. + j as f32 * 132.);
                let sort = [
                    Torn, Glodlok, Lager, Glodlok, Obelisk, Lager, Askvaxt, Andhal, Lager,
                ][j];
                satt(
                    352 + j as u32,
                    sort,
                    p + sida * if j % 2 == 0 { 5. } else { -5. },
                    1.,
                    vinkel,
                );
            }
        }
        // The Underfold has its own landmarks and harvestable resources
        // below each port. Interactions stay on their respective layers.
        for (n, (sort, x, z)) in [
            (Kristall, -8., 4.),
            (Kristall, 8., 4.),
            (Glodlok, 0., -18.),
            (Lager, 0., 10.),
            (Obelisk, 0., -11.),
        ]
        .into_iter()
        .enumerate()
        {
            let p = m + vec2(x, z);
            let pos = vec3(p.x, super::hojd_under(p.x, p.y), p.y);
            let id = 0xe200_0000 | ((i as u32) << 12) | (400 + n as u32);
            v.push((
                true,
                Obj {
                    sort,
                    pos,
                    s: 1.,
                    rot: vinkel,
                    id,
                },
            ));
        }
    }
}

#[cfg(test)]
mod prov {
    use super::*;
    use crate::DT;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg};
    use crate::varld::Varld;

    #[test]
    fn ward_paths_and_crossings_support_carts_on_both_banks() {
        let v = Varld::ny();
        let jaw = crate::strid::fysik(&crate::proto::JagLage {
            rider: Some(crate::data::Sort::Stenbagge),
            maxork: 100., orkfaktor: 1., ..Default::default()
        });
        for w in crate::varld::wards::all() {
            eprintln!("{} at {:?}", w.name, w.centre);
            let mut path = vec![];
            for z in (0..=216).rev().step_by(4) {
                let p = w.point(w.lane(z as f32), z as f32);
                assert_eq!(bygd(vec2(p.x,p.z)), w.index);
                path.push(vec2(p.x,p.z));
            }
            if let Some((deck,width,_))=w.span() {
                let water=crate::varld::rivers::sample(vec2(deck.x,deck.z)).unwrap().level;
                let mut k=Kropp {pos:vec3(deck.x,water-0.9,deck.z)-vec3(w.right.x,0.,w.right.y)*(width+2.),
                    ork:100., ..Default::default()};
                let env=Omgivning {varld:&v, rum:&Rum::Varld,tid:0.,extra:&[],falt:&|_,_|None,borta:&|_|false};
                for _ in 0..130 {
                    if vec2(k.pos.x-deck.x,k.pos.z-deck.z).dot(w.right)>width+1. {break;}
                    steg(&mut k,&MANNISKA,&Indata{dir:w.right,..Default::default()},&env,false,DT);
                    assert_eq!(k.lage,Lage::Sim,"{} {:?}", w.name,k.pos);
                }
                assert!(vec2(k.pos.x-deck.x,k.pos.z-deck.z).dot(w.right)>width+1.);
            }
            ga(&v,&path);
            path.reverse();
            travel(&v,&path,&jaw);
        }
    }

    #[test]
    fn yard_spurs_can_be_walked_and_ridden_home() {
        let v = Varld::ny();
        for w in crate::varld::wards::all() {
            let d = crate::varld::wards::district(w.index);
            let q = d.offset;
            let turn = q.y - 5.;
            let mut path = vec![];
            let mut stop = |x,z| {
                let p = w.point(x,z);
                path.push(vec2(p.x,p.z));
            };
            for j in 0..=12 {
                let z = turn * j as f32 / 12.;
                stop(w.lane(z), z);
            }
            stop(q.x,turn);
            stop(q.x + q.x.signum()*7.,turn);
            stop(q.x + q.x.signum()*7.,q.y+5.);
            stop(q.x,q.y+5.);
            eprintln!("{} via {:?}",d.yard,q);
            ga(&v,&path);
            path.reverse();
            travel(&v,&path,&crate::strid::fysik(&crate::proto::JagLage {
                rider: Some(d.mount), maxork:100., orkfaktor:1., ..Default::default()
            }));
        }
    }

    // Walk continuously without jumping, catching updrafts or teleporting.
    fn ga(v: &Varld, vag: &[Vec2]) {
        travel(v, vag, &MANNISKA);
    }

    fn travel(v: &Varld, vag: &[Vec2], profile: &crate::kropp::Fysik) {
        let start = vag[0];
        let mut k = Kropp {
            pos: vec3(start.x, v.hojd(start.x, start.y, false), start.y),
            ork: MANNISKA.maxork,
            ..Kropp::default()
        };
        let mut o = Omgivning {
            varld: v,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        eprintln!(
            "Walking from {:?} to {:?} over {:.1} m",
            start,
            vag.last().unwrap(),
            vag.windows(2).map(|w| w[0].distance(w[1])).sum::<f32>()
        );
        for etapp in vag.windows(2) {
            let mal = etapp[1];
            let avstand = mal.distance(etapp[0]);
            let grans = ((avstand + 8.) / (profile.ga * DT)).ceil() as usize;
            for j in 0..grans {
                let d = mal - vec2(k.pos.x, k.pos.z);
                if d.length() < 0.45 {
                    break;
                }
                let ind = Indata {
                    dir: d.normalize(),
                    ..Indata::default()
                };
                steg(&mut k, profile, &ind, &o, false, DT);
                o.tid += DT as f64;
                assert_eq!(
                    k.lage,
                    Lage::Mark,
                    "Lost ground contact at {:?} towards {:?}",
                    k.pos,
                    mal
                );
                assert!(k.pos.y > 0.5, "Water at {:?} towards {:?}", k.pos, mal);
                assert_ne!(
                    v.mark(k.pos.x, k.pos.z, false),
                    Mark::Lava,
                    "Lava at {:?}",
                    k.pos
                );
                if j % 90 == 0 {
                    v.glom(k.pos, 260.);
                    assert!(v.antal_bitar() < 260);
                }
            }
            assert!(
                vec2(k.pos.x, k.pos.z).distance(mal) < 0.45,
                "Stuck at {:?} on {:?}",
                k.pos,
                etapp
            );
        }
    }

    #[test]
    fn cairnfall_quarry_routes_work_in_both_directions_on_foot_and_mounted() {
        use cairnfall::{BREACH, HAUL, QUARRY, SLIP};
        let v = Varld::ny();
        let jaw = crate::strid::fysik(&crate::proto::JagLage {
            rider: Some(crate::data::Sort::Stenbagge),
            maxork: 100.,
            orkfaktor: 1.,
            ..Default::default()
        });
        let mut path = vec![SLIP[2]];
        path.extend_from_slice(&QUARRY[..3]);
        path.extend(BREACH);
        path.extend(BREACH.into_iter().rev().skip(1));
        path.extend_from_slice(&QUARRY[4..]);
        path.extend([SLIP[2], SLIP[3], QUARRY[1]]);
        path.extend(HAUL);
        path.push(SLIP[2]);
        path.extend(path.clone().into_iter().rev().skip(1));
        ga(&v, &path);
        travel(&v, &path, &jaw);
    }

    #[test]
    fn wedge_house_has_two_open_workrooms_and_a_cut_below_the_rail_ends() {
        use cairnfall::HAUL;
        let v = Varld::ny();
        let mut rooms = vec![];
        v.objekt_nara(vec3(3256., 44., 1398.), 24., |o| {
            if cairnfall::is_lodge(o) {
                rooms.push(*o);
            }
        });
        assert_eq!(rooms.len(), 2);
        let scene = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for o in rooms {
            let centre = vec2(o.pos.x, o.pos.z);
            let street = vec2(HAUL[4].x, centre.y);
            ga(&v, &[HAUL[4], street, centre, street, HAUL[5]]);
            let eye = o.pos + crate::Vec3::Y * 1.65;
            assert!(scene.fri_sikt(eye, vec3(street.x, eye.y, street.y)));
            assert!(!scene.fri_sikt(eye, eye + crate::Vec3::Z * 5.));
        }
        let trench = v.hojd(3216., 1398., false);
        for z in [1366., 1426.] {
            assert!(v.hojd(3216., z, false) > trench + 12.);
        }
    }

    #[test]
    fn weighing_shelf_returns_to_the_drovers_road_in_both_directions() {
        use cairnfall::{ROAD, WEIGH};
        let v = Varld::ny();
        assert_eq!((WEIGH[0], WEIGH[6]), (ROAD[4], ROAD[5]));
        let jaw = crate::strid::fysik(&crate::proto::JagLage {
            rider: Some(crate::data::Sort::Stenbagge),
            maxork: 100.,
            orkfaktor: 1.,
            ..Default::default()
        });
        let mut path = vec![ROAD[3]];
        path.extend(WEIGH);
        path.extend([ROAD[6], ROAD[5], ROAD[4]]);
        path.extend(path.clone().into_iter().rev().skip(1));
        ga(&v, &path);
        travel(&v, &path, &jaw);
    }

    #[test]
    fn cairnfall_hostel_spur_connects_both_sides_of_the_pass() {
        use cairnfall::{HOSTEL, ROAD};
        let v = Varld::ny();
        let mut path = vec![ROAD[2]];
        path.extend(HOSTEL);
        path.push(ROAD[5]);
        path.extend(path.clone().into_iter().rev().skip(1));
        let jaw = crate::strid::fysik(&crate::proto::JagLage {
            rider: Some(crate::data::Sort::Stenbagge),
            maxork: 100., orkfaktor: 1., ..Default::default()
        });
        travel(&v, &path, &jaw);
        ga(&v, &path);
    }

    #[test]
    fn guests_can_walk_in_from_the_cart_road_and_return() {
        let v = Varld::ny();
        let mut rooms = vec![];
        v.objekt_nara(vec3(3090., 80., 1230.), 130., |o| {
            if cairnfall::is_lodge(o) {
                rooms.push(vec2(o.pos.x, o.pos.z));
            }
        });
        assert_eq!(rooms.len(), 9);
        for centre in rooms {
            let street = if centre.y < 1200. { cairnfall::HOSTEL[2] } else { cairnfall::ROAD[6] };
            let approach = vec2(centre.x, street.y);
            ga(&v, &[street, approach, centre, approach, street]);
        }
    }

    #[test]
    fn cairnfall_drovers_and_walkers_can_reach_both_banks_and_the_ferry_house() {
        use cairnfall::{ROAD, SLIP};
        let v = Varld::ny();
        assert_eq!(YTTRE[4].mal(1), ROAD[0]);
        let mut path = vec![YTTRE[4].mitt];
        path.extend([ROAD[0], ROAD[0] + vec2(40., -1.)]);
        path.extend(ROAD);
        path.extend(SLIP);
        let door = vec2(3072., 1496.);
        path.extend([door, door - vec2(0., 10.)]);
        path.extend(path.clone().into_iter().rev().skip(1));
        let jaw = crate::strid::fysik(&crate::proto::JagLage {
            rider: Some(crate::data::Sort::Stenbagge),
            maxork: 100.,
            orkfaktor: 1.,
            ..Default::default()
        });
        travel(&v, &path, &jaw);
        ga(&v, &path);
    }

    #[test]
    fn till_fots_over_sundet_och_tillbaka_i_alla_vaderstreck() {
        let v = Varld::ny();
        for i in [0, 3, 6, 9] {
            let m = YTTRE[i].mitt;
            let ut = m.normalize();
            let stig = STIG.map(|q| ut * q.x + ut.perp() * q.y);
            let mut vag = stig.to_vec();
            vag.push(m);
            vag.extend(stig.into_iter().rev());
            ga(&v, &vag);
        }
    }

    #[test]
    fn fran_old_kettle_forbi_the_bellfoundry_till_greasewater() {
        let v = Varld::ny();
        let mut vag = super::super::foundry::LANE.to_vec();
        vag.extend(STIG.map(|q| vec2(-q.y, q.x)));
        vag.push(YTTRE[6].mitt);
        ga(&v, &vag);
    }

    #[test]
    fn fran_torget_till_vattnet_vid_varje_kaj() {
        let v = Varld::ny();
        for ort in YTTRE {
            let kaj = ort.kaj();
            let sund = kaj + ort.hav() * 34.;
            assert!(
                v.hojd(sund.x, sund.y, false) < -1.5,
                "Dry harbour in {}",
                ort.ort
            );
            ga(&v, &[ort.mitt, kaj, ort.mitt]);
        }
    }

    #[test]
    fn till_fots_runt_alla_hamnar_och_gardar() {
        let v = Varld::ny();
        let mut vag = vec![YTTRE[0].mitt];
        for (i, ort) in YTTRE.iter().enumerate() {
            vag.extend([ort.mal(0), ort.mitt, ort.mal(1), ort.mitt]);
            vag.extend((1..=64).map(|k| ring(i, k as f32 / 64.).0));
        }
        ga(&v, &vag);
    }

    #[test]
    fn hamnarna_ar_bebyggda_och_har_unika_fynd() {
        let mut alla = Vec::new();
        anlagg(&mut alla);
        let mut id = std::collections::HashSet::new();
        for &(_, o) in &alla {
            assert!(id.insert(o.id), "Duplicate ID {:?}", o);
            if matches!(o.id & 4095, 42 | 43) {
                let p = vec2(o.pos.x, o.pos.z);
                assert!(
                    leder(p, bygd(p)).0 > 2.5,
                    "Fire or resource obstructing the road at {o:?}"
                );
            }
        }
        for (i, ort) in YTTRE.iter().enumerate() {
            let hus = alla
                .iter()
                .filter(|(under, o)| {
                    !under
                        && matches!(
                            o.sort,
                            Objekt::Torn | Objekt::Hydda | Objekt::Smedja | Objekt::Stall
                        )
                        && ort.mitt.distance(vec2(o.pos.x, o.pos.z)) < 30.
                })
                .count();
            eprintln!("{} has {hus} buildings", ort.ort);
            assert!(hus >= 4, "Too few buildings in {}", ort.ort);
            assert_eq!(bygd(ort.mitt), i);
            for k in 0..2 {
                let p = ort.mal(k);
                assert_eq!(bygd(p), i);
                assert!((super::super::hojd(p.x, p.y) - ort.gard[k].2).abs() < 0.01);
            }
            for p in [ort.mitt, ort.mitt + vec2(0., 11.), ort.mitt - vec2(0., 18.)] {
                assert!(
                    (super::super::hojd(p.x, p.y) - 8.).abs() < 0.01,
                    "Inaccessible square in {}",
                    ort.ort
                );
            }
        }
    }
    #[test]
    fn kartlagd_mark_och_fria_byggplatser() {
        let mut torrt = [0usize; 12];
        let mut topp = [0f32; 12];
        let mut tomter = [0usize; 12];
        let mut hem = 0;
        for i in -240..240 {
            for j in -240..240 {
                let p = vec2((i * 16 + 8) as f32, (j * 16 + 8) as f32);
                let h = super::super::hojd(p.x, p.y);
                assert!(h.is_finite());
                if h <= 0. {
                    continue;
                }
                if p.length() < HEM_R {
                    hem += 1;
                    continue;
                }
                let k = bygd(p);
                torrt[k] += 1;
                topp[k] = topp[k].max(h);
                if i % 4 == 0 && j % 4 == 0 && crate::samhalle::far_bygga_bas(p, std::iter::empty())
                {
                    tomter[k] += 1;
                    assert!(vag(p) > 54.);
                }
            }
        }
        let area = |n: usize| n as f32 * 0.000256;
        eprintln!(
            "Land area sampled every 16 m, {:.2} km² inside the old coast and {:.2} km² outside",
            area(hem),
            area(torrt.iter().sum())
        );
        for (i, ort) in YTTRE.iter().enumerate() {
            eprintln!(
                "{} spans {:.2} km² with a highest sample of {:.1} m",
                ort.land,
                area(torrt[i]),
                topp[i]
            );
            assert!(tomter[i] > 0, "No available land in {}", ort.land);
            assert!(!crate::samhalle::far_bygga_bas(
                ort.mitt,
                std::iter::empty()
            ));
            for k in 0..2 {
                assert!(!crate::samhalle::far_bygga_bas(
                    ort.mal(k),
                    std::iter::empty()
                ));
            }
        }
    }
}
