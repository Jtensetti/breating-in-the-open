//! Stream visible terrain in 128 m tiles, with less detail in the distance.
//! Worker threads use the same formulas as the server.
use crate::bygg::rgb;
use karna::brus::{brus, fbm, hash, lerp, mjuk};
use karna::kemi::Mark;
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::sync::mpsc::{Receiver, Sender, channel};
use std::sync::{Arc, Mutex};

#[cfg(test)]
mod growth_tests;
mod strandline;
mod underwater;
pub const RUTA: f32 = 128.0;
pub type Nyckel = (bool, i32, i32);
#[derive(Clone, Copy)]
pub struct Order { pub nyckel: Nyckel, pub lod: u8 }
pub struct Klar { pub blocks: Vec<crate::streets::Batch>, pub accents: Vec<ecology::Plant>, pub vegetation: Vec<ecology::Plant>, land_indices: usize, pub ground: Vec<Mark>, pub soaks: Vec<f32>, pub nyckel: Nyckel, pub lod: u8, pub p: Vec<Vec3>, pub n: Vec<Vec3>, pub f: Vec<[f32; 4]>, pub trail: Option<Vec<f32>>, pub ix: Vec<i32>, pub vp: Vec<Vec3>, pub vf: Vec<[f32; 4]>, pub gras: Vec<Vec<(Vec3, [f32; 4], f32)>>, pub obj: Vec<Obj>, pub oar: Vec<crate::skargard::Himmelo> }

pub fn markfarg(m: Mark, x: f32, z: f32) -> [f32; 4] {
    let v = brus(x * 0.013 + 7.0, z * 0.013); let w = brus(x * 0.09, z * 0.09 + 40.0);
    let bl = |a: u32, b: u32, t: f32| { let (a, b) = (rgb(a), rgb(b)); [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.0] };
    let mut f = match m {
        Mark::Gras => bl(0x7ea653, 0xb9b56a, mjuk(0.3, 0.85, v) * 0.85),
        Mark::Ljung => bl(0x9478a8, 0xad9e70, mjuk(0.45, 0.8, v)),
        Mark::Sno => bl(0xdae6f4, 0xf0f5fc, v),
        Mark::Aska => bl(0x4a4247, 0x6b5a55, v),
        Mark::Sand => bl(0xdcc893, 0xeedfb4, v),
        Mark::Sten => bl(0x857f7c, 0xa09890, v),
        Mark::Vatten => bl(0x9a9268, 0x7c8a6a, v),
        Mark::Lava => [1.0, 0.36, 0.08, 1.0],
        Mark::Moss => bl(0x35605a, 0x4d4a78, mjuk(0.3, 0.7, v)),
        Mark::Tra => bl(0x8a5f3c, 0x7a5234, v),
        Mark::Lera => bl(0x67463a, 0x976956, w),
        Mark::Jord => bl(0x98603f, 0xc98d5c, v),
        Mark::Grus => bl(0x897d72, 0xc1b4a1, w),
        Mark::Torv => bl(0x3e382e, 0x716344, mjuk(0.24, 0.8, v)),
        Mark::Mineral => bl(0x557178, 0x98b9ad, w),
    };
    // Wind sorts loose ash and clay into pale drifts with dark crust between them.
    let drift = match m { Mark::Aska => Some((0xb09d98, 0x33292f)), Mark::Lera => Some((0xc99d7c, 0x4e3236)), _ => None };
    if let Some((pale, crust)) = drift {
        let t = brus(x * 0.021 + z * 0.009, z * 0.052 + 90.) * 0.72 + w * 0.28;
        for (tone, k) in [(pale, mjuk(0.52, 0.74, t) * 0.72), (crust, mjuk(0.44, 0.24, t) * 0.6)] {
            for (c, to) in f[..3].iter_mut().zip(rgb(tone)) { *c = lerp(*c, to, k); }
        }
    }
    for c in &mut f[..3] { *c *= 0.93 + w * 0.14; }
    f
}
// Mineral tints carry through to the map and grass. Lighting supplies
// the shaded sides of cliffs and the colour of the snow.
fn jordfarg(under: bool, m: Mark, x: f32, z: f32) -> [f32; 4] {
    let mut f = markfarg(m, x, z);
    let p = vec2(x, z);
    if !under && m == Mark::Aska && foundry::slag(p) {
        return [0.115, 0.085, 0.097, 0.0];
    }
    // Glaze over pale clay, the white the Porcelain Hills are named for.
    if !under && porcelain(m, p) {
        let t = brus(x * 0.11, z * 0.11);
        return [lerp(0.90, 0.97, t), lerp(0.90, 0.95, t), lerp(0.89, 0.92, t), 0.];
    }
    if !under && m == Mark::Ljung && p.distance_squared(REGION[0].mitt) < 405.*405. {
        let dye = brus(x*0.079 + 6.,z*0.079) * 0.73 + brus(x*0.31,z*0.31)*0.27;
        let a = rgb(0x743c4c);
        let b = rgb(0xe5a34d);
        for i in 0..3 { f[i] = lerp(a[i], b[i], dye); }
        return f;
    }
    // Basalt. The cone that stands over Old Kettle is dark and warm.
    if !under && m == Mark::Sten && p.distance_squared(REGION[0].mitt) < 405.*405. {
        let (a, b, t) = (rgb(0x4a3a3e), rgb(0x76574c), brus(x * 0.03, z * 0.03));
        return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.];
    }
    // Silt and moss on the banks of the mere at Brindlewick and the harbour of Leth.
    if !under && matches!(m, Mark::Sten | Mark::Grus | Mark::Sand | Mark::Lera) && villages::sheltered(p) {
        let (a, b, t) = (rgb(0x6f6a3e), rgb(0x8f8a52), brus(x * 0.2, z * 0.2));
        return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.];
    }
    // The colour alone tells mark.gdshader that this is ice, see `ice` there.
    if !under && m == Mark::Sno && floe(p) {
        let (a, b, t) = (rgb(0x76adce), rgb(0x93d4e4), brus(x * 0.1, z * 0.1));
        return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.];
    }
    // Dry grass and sandstone round Reedle.
    if !under && matches!(m, Mark::Sten | Mark::Grus | Mark::Gras) && p.distance_squared(by(3)) < 215. * 215. {
        let (a, b) = if m == Mark::Gras { (0xc4a04a, 0xdfc473) } else { (0xb08f68, 0xd9bc8e) };
        let (a, b, t) = (rgb(a), rgb(b), brus(x * 0.04, z * 0.04));
        return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.];
    }
    // Blue slate under the snows of the north.
    if !under && slate(m, p) {
        let (a, b, t) = (rgb(0x5a5866), rgb(0x8a8793), brus(x * 0.05, z * 0.05));
        return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), 0.];
    }
    if under || p.abs().max_element() > LOCAL_HALF || p.length_squared() <= HEM_R * HEM_R || m == Mark::Vatten { return f; }
    let ton = match (jordbygd(p), m) {
        (0, Mark::Sno) => 0xb8e6e5, // glacier
        (1, Mark::Moss) => 0x997565, // red peat islands
        (2, Mark::Sten) => 0x526379, // blue-grey slate in the straits
        (3, Mark::Sand) => 0xd78142, // burnt ochre
        (4, Mark::Sten) => 0x655263, // sheer spires
        (5, Mark::Ljung) => 0xcf85a0,
        (6, Mark::Aska) => 0x652f34,
        (7, Mark::Sand) => 0xffe6cc,
        (8, Mark::Gras) => 0xb6b646, // ripe apples
        (9, Mark::Moss) => 0x76924f,
        (10, Mark::Sten) => 0x548a85,
        (11, Mark::Ljung) => 0x70547f,
        _ => return f,
    };
    let vikt = 0.22 + 0.45 * brus(x * 0.037, z * 0.037);
    for (a, b) in f[..3].iter_mut().zip(rgb(ton)) { *a = lerp(*a, b, vikt); }
    f
}
/// Glaze lies over the bare rock of the Porcelain Hills and round its stepped springs.
fn porcelain(m: Mark, p: Vec2) -> bool {
    (m == Mark::Sten || m == Mark::Vatten && rivers::steps::still(p).is_some()) && p.length_squared() > HEM_R * HEM_R && p.abs().max_element() < LOCAL_HALF && (jordbygd(p) == 5 || rivers::steps::glazed(p))
}
/// Bare rock on the northern side, from the gorges of Crow's Rest and up.
fn slate(m: Mark, p: Vec2) -> bool {
    matches!(m, Mark::Sten | Mark::Grus) && p.length_squared() < HEM_R * HEM_R && (pragel(p)[2] > 0.3 || p.distance_squared(by(2)) < 190. * 190.)
}
fn hit(under: bool, x: f32, z: f32) -> f32 { if under { hojd_under(x, z) } else { hojd(x, z) } }

// Foot traffic fans out from the cart road. The crew packed down the
// flowers underfoot, but the stubble is still combustible. Use world
// coordinates so the cart's apron can straddle a streaming boundary.
fn crew_wear(p: Vec2) -> f32 {
    if !foundry::nearby(p) {
        return 0.;
    }
    let mut wear = 0_f32;
    for (site, index) in foundry::SPILL.into_iter().zip([2, 5, 7]) {
        let v = p - site;
        if v.length_squared() > 19. * 19. {
            continue;
        }
        let path = foundry::LANE[index] - site;
        let t = (v.dot(path) / path.length_squared()).clamp(0., 1.);
        let width = lerp(3.2, 1.4, t) + 0.6 * brus(p.x * 0.6, p.y * 0.6);
        wear = wear.max(mjuk(width + 1.3, width - 0.4, (v - path * t).length()));
    }
    wear
}

// A 16 m cell can straddle both banks. Keep an intermediate grid along
// the channel, without raising the detail of the entire coastal shelf.
fn crosses_river(origin: Vec2) -> bool {
    if rivers::plunge::near_tile(origin, RUTA) || rivers::steps::near_tile(origin, RUTA) { return true; }
    let end = origin + Vec2::splat(RUTA);
    rivers::all().iter().any(|river| {
        if origin.cmpgt(river.high).any() || end.cmplt(river.low).any() {
            return false;
        }
        let edge = Vec2::splat(32.);
        river.nodes.windows(2).any(|s| {
            let a = vec2(s[0].x, s[0].z);
            let b = vec2(s[1].x, s[1].z);
            (origin - edge).cmple(a.max(b)).all() && (end + edge).cmpge(a.min(b)).all()
        })
    })
}

fn surface_water(tile: &mut Klar, n: usize, channel: bool, far: bool, ground: &[Mark]) {
    use expanse::reach::waters;
    let stride = if !channel && tile.lod == 0 { 2 } else { 1 };
    let row = n + 1;
    // Sample each drawn corner once, including dry banks. Dropping a dry
    // vertex to sea level cuts a diagonal trench in an elevated river.
    let mut cached = if channel { vec![None; row * row] } else { Vec::new() };
    for j in (0..n).step_by(stride) {
        for i in (0..n).step_by(stride) {
            let a = j * row + i;
            let corners = [a, a + stride, a + row * stride, a + (row + 1) * stride];
            let mut stream_at = |k: usize| {
                let bed = tile.p[k];
                if channel {
                    *cached[k].get_or_insert_with(|| {
                        let at = vec2(bed.x, bed.z);
                        if !far {
                            if let Some(level) = rivers::steps::still(at) { return Some((level, 0.44, Vec2::ZERO)); }
                            return rivers::sample(at).map(|s| (s.level, 0.5, s.current));
                        }
                        let s = waters::sample(at).filter(|s| !s.lava)?;
                        let kind = if s.hot { 0.68 } else if s.marsh { 0.36 }
                            else if s.cascade > 0. { 0.60 } else { 0.5 };
                        Some((s.level, kind, s.current))
                    })
                } else {
                    None
                }
            };
            // High water reaches further up the bank than the drawn bed does.
            if corners.iter().all(|&k| ground[k] != Mark::Vatten && tile.p[k].y > 0.3
                && stream_at(k).is_none_or(|(level, ..)| tile.p[k].y > level + karna::kropp::ground::HIGH_WATER)) {
                continue;
            }
            let quad = corners.map(|k| {
                let bed = tile.p[k];
                let stream = stream_at(k);
                // R is depth, G identifies the water, BA carry signed X/Z m/s.
                let at = vec2(bed.x, bed.z);
                let (level, kind, velocity) = stream.unwrap_or_else(|| {
                    if at.length_squared() <= 6100. * 6100. {
                        (0., if villages::sheltered(at) { 0.29 } else { 0. }, Vec2::ZERO)
                    } else {
                        (0., 0.125, waters::sea_current(at) * mjuk(1.,8.,-bed.y))
                    }
                });
                let flow = velocity * 0.25 + Vec2::splat(0.5);
                let depth = ((level - bed.y) / 7.).clamp(0., 1.);
                (bed.with_y(level), [depth, kind, flow.x, flow.y])
            });
            for t in [0, 1, 2, 3, 2, 1] {
                tile.vp.push(quad[t].0);
                tile.vf.push(quad[t].1);
            }
        }
    }
    let (Some(&lo), Some(&hi)) = (tile.p.first(), tile.p.get(row * row - 1)) else { return };
    if far { return; }
    for fall in rivers::steps::ribbons() {
        let (at, _) = fall[0][0];
        if at.x < lo.x || at.z < lo.z || at.x >= hi.x || at.z >= hi.z { continue; }
        for rows in fall.windows(2) {
            for k in 0..rows[0].len() - 1 {
                for (j, i) in [(0, k), (1, k), (0, k + 1), (1, k + 1), (0, k + 1), (1, k)] {
                    let (p, v) = rows[j][i];
                    let flow = v * 0.25 + Vec2::splat(0.5);
                    tile.vp.push(p);
                    // The outer edges thin out to nothing.
                    tile.vf.push([if i % 4 == 0 { 0. } else { 0.06 }, 0.60, flow.x, flow.y]);
                }
            }
        }
    }
}

// Only lava owns colour alpha. Preserve the survey RGB, rock UV and road
// UV2. Bytes 1..=240 encode the downhill bearing, 254 is a still pool.
// mark.gdshader restores the glow at each vertex before interpolation.
fn molten_alpha(p: Vec2, under: bool) -> f32 {
    let heading = if under {
        expanse::deep::waters::sample(p)
            .filter(|s| s.lava)
            .and_then(|s| s.current.try_normalize())
    } else {
        use expanse::reach::waters::{Head, nearest};
        nearest(p).and_then(|(run, t, _)| {
            if run.head != Head::Fissure || t >= 0.97 { return None; }
            (run.at((t+0.005).min(1.)) - run.at((t-0.005).max(0.))).try_normalize()
        })
    };
    let Some(axis) = heading else { return 254. / 255. };
    let turns = axis.to_angle() / std::f32::consts::TAU;
    (1. + (turns * 240.).round().rem_euclid(240.)) / 255.
}

fn bygg(o: Order, varld: &Varld) -> Klar {
    let (under, tx, tz) = o.nyckel;
    let (ox, oz) = (tx as f32 * RUTA, tz as f32 * RUTA);
    let built = crate::streets::district(o.nyckel);
    let deep_channel = under && expanse::deep::waters::near_tile(vec2(ox,oz),RUTA);
    let far_channel = !under && expanse::reach::waters::near_tile(vec2(ox,oz),RUTA);
    let channel = !under && (far_channel || crosses_river(vec2(ox, oz)));
    let steg = [2.0f32, 8.0, 16.0][o.lod as usize];
    // Keep both the roof and the bends into the pass on the collision
    // lattice. A coarse tile can otherwise seal the exit beyond the roof.
    let cut = !under && o.lod != 0 && vaults::approaches().iter().any(|path| {
        let lo = vec2(ox, oz) - Vec2::splat(8.);
        let hi = vec2(ox, oz) + Vec2::splat(RUTA + 8.);
        path.windows(2).any(|w| w[0].min(w[1]).cmple(hi).all() && w[0].max(w[1]).cmpge(lo).all())
    });
    // The small saddles can disappear in the 8 m mesh at low draw distance.
    // Preserve a 4 m intermediate mesh only near the named landfalls.
    let shoulder = !under && o.lod == 1 && expanse::reach::SIGHTS.iter().any(|&(_,p)| {
        let local = p - vec2(ox, oz);
        local.distance_squared(local.clamp(Vec2::ZERO, Vec2::splat(RUTA))) < 320.*320.
    });
    let harbour = !under && expanse::landings::near_tile(vec2(ox, oz), RUTA);
    let pass = !under && expanse::prospect::near_tile(vec2(ox,oz), RUTA);
    let steg = if cut || harbour || pass || deep_channel || far_channel || (built && o.lod == 1) { 2. } else if channel || shoulder { steg.min(4.) } else { steg };
    // A single-file inspection path can disappear between two 8 m vertices.
    // Keep only the tiles touching an underground bypass on the collision grid.
    let gallery = if under {
        let lo = vec2(ox, oz);
        expanse::deep::trails().iter().find(|t| t.overlaps(lo, lo + Vec2::splat(RUTA)))
    } else { None };
    // Up to three roads and a short branch can enter the same junction tile.
    let trunks: Vec<_> = if under {
        let lo = vec2(ox, oz);
        expanse::deep::roads().iter().filter(|r| r.overlaps(lo, lo + Vec2::splat(RUTA))).collect()
    } else { Vec::new() };
    let apron = if under {
        let lo=vec2(ox,oz);
        expanse::deep::aprons().iter().find(|r| r.overlaps(lo,lo+Vec2::splat(RUTA)))
    } else {None};
    let steg = if gallery.is_some() || apron.is_some() || !trunks.is_empty() { 2. } else { steg };
    let n = (RUTA / steg) as usize;
    let w = n + 3;
    let h: Vec<f32> = (0..w * w).map(|i| hit(under, ox + ((i % w) as f32 - 1.0) * steg, oz + ((i / w) as f32 - 1.0) * steg)).collect();
    let hh = |i: usize, j: usize| h[(j + 1) * w + i + 1];
    let k = n + 1;
    let mut r = Klar { blocks: Vec::new(), accents: Vec::new(), vegetation: Vec::new(), land_indices: 0, ground: Vec::new(), soaks: Vec::new(), nyckel: o.nyckel, lod: o.lod, p: Vec::with_capacity(k * k), n: vec![], f: vec![], trail: None, ix: Vec::with_capacity(n * n * 6), vp: vec![], vf: vec![], gras: vec![], obj: vec![], oar: crate::skargard::bygg(o) };
    let mut marker = vec![Mark::Sten; k * k];
    let mut vagar = vec![f32::INFINITY; k * k];
    let mut understory=vec![None;k*k];
    for j in 0..k { for i in 0..k {
        let (x, z, y) = (ox + i as f32 * steg, oz + j as f32 * steg, hh(i, j));
        let c = |a: usize, b: usize| h[b * w + a];
        let no = vec3(c(i, j + 1) - c(i + 2, j + 1), 2.0 * steg, c(i + 1, j) - c(i + 1, j + 2)).normalize();
        let p = vec2(x,z);
        let far = p.abs().max_element() > LOCAL_HALF;
        let deep = (under && far).then(|| expanse::deep::ground(p,y,no.y));
        let reach = (!under && far).then(|| expanse::reach::ground(p,y,no.y));
        let m = if let Some((material,_)) = deep { material }
            else if let Some(bed) = reach { bed.material }
            else if let Some(a)=apron.filter(|a| a.wear(p)>0.12) { a.material() }
            else if under { under_mark(p, y, no.y) }
            else { mark_typ(x, z, y, no.y) };
        marker[j * k + i] = m;
        let mut f = jordfarg(under, m, x, z);
        if let Some((_,pigment)) = deep {
            let blend=0.72*mjuk(5700.,8100.,p.length());
            for (a,b) in f[..3].iter_mut().zip(rgb(pigment)) { *a=lerp(*a,b,blend); }
        }
        if let Some(bed) = reach {
            for (a,b) in f[..3].iter_mut().zip(rgb(bed.tint)) { *a=lerp(*a,b,0.67); }
        }
        if !under {
            vagar[j * k + i] = vag_avst(p);
            use woodland::Stand::*;
            let habitat=if strand::near(p){None}else{woodland::survey(p,y,m)};
            understory[j*k+i]=habitat;
            if let Some(stand)=habitat {
                let colour=match stand {
                    Broadleaf=>0xa67b43, Conifer=>0x44583e, Mixed=>0x867340,
                    Clearing=>0xb9c75d, Bog=>0x615537, Skerry=>0x7d8171, Jungle=>0x3d4a22,
                };
                let tint=if m==Mark::Sno {0.09}else if slate(m,p) || p.distance_squared(by(3)) < 215. * 215. {0.12}else{0.35+0.38*brus(x*0.095,z*0.095)};
                for (a,b) in f[..3].iter_mut().zip(rgb(colour)) { *a=lerp(*a,b,tint); }
            }
            strandline::tint(p,y,&mut f);
            // Turned earth, lighter where the strip lies fallow this year.
            if let Some(s) = ecology::tillage::strip(p, vagar[j * k + i], m) && !s.hedge {
                let soil = if s.crop == ecology::tillage::Crop::Fallow {0x8e8a4a} else {0x6f5138};
                for (a,b) in f[..3].iter_mut().zip(rgb(soil)) { *a=lerp(*a,b,0.7); }
            }
            // Worn earth on roads and market squares
            let v = vagar[j * k + i] + (brus(x * 0.3, z * 0.3) - 0.5) * 2.2;
            let torg = villages::off_street(p) * 2.5 + (brus(x * 0.2, z * 0.2) - 0.5) * 8.0;
            if y > 0.4 && !matches!(m, Mark::Lava | Mark::Vatten) {
                let road = mjuk(3.6, 1.6, v);
                if road > 0. {
                    // Carry the same wear into the survey, excluding market squares.
                    let weights = r.trail.get_or_insert_with(|| vec![0.; k*k + 8*k]);
                    weights[j*k + i] = road;
                }
                let t = road.max(mjuk(5.0, -3.0, torg));
                if t > 0. {
                    let tint = if m == Mark::Sno { rgb(0xc9ccd4) } else if p.distance_squared(by(2)) < 150. * 150. { rgb(0x8d8a92) } else if m == Mark::Aska { rgb(0xb3825b) } else { rgb(0xc2a273) };
                    for q in 0..3 { f[q] = lerp(f[q], tint[q], t * 0.85); }
                }
            }
            if let Some((_,colour,cover))=reach.and_then(|bed| bed.trace) {
                for (a,b) in f[..3].iter_mut().zip(rgb(colour)) { *a=lerp(*a,b,0.89*cover); }
            }
        } else if m != Mark::Vatten && (!trunks.is_empty() || gallery.is_some() || apron.is_some()) {
            use expanse::deep::Grit::*;
            let pos = vec2(x, z);
            let print = trunks.iter().map(|r| (r.wear(pos),r.grit))
                .chain(apron.map(|a|(a.wear(pos),a.grit)))
                .chain(gallery.map(|g|(g.wear(pos),g.grit)))
                .max_by(|a,b| a.0.total_cmp(&b.0));
            if let Some((wear,material)) = print && wear > 0. {
                let weights = r.trail.get_or_insert_with(|| vec![0.; k*k + 8*k]);
                weights[j*k + i] = wear;
                let grit = rgb(match material {
                    Slate => 0x9caec6, Salt => 0xe7d8ab,
                    Cinder => 0xc48568, Silt => 0x91bba6,
                });
                let polish = wear * (0.72 + 0.16 * brus(x * 0.3, z * 0.3));
                for q in 0..3 { f[q] = lerp(f[q], grit[q], polish); }
            }
        }
        if !under && m == Mark::Ljung && foundry::nearby(vec2(x, z)) {
            let wear = crew_wear(vec2(x, z));
            for (channel, earth) in f[..3].iter_mut().zip(rgb(0x9c663d)) {
                *channel = lerp(*channel, earth, wear * 0.78);
            }
        }
        if far && m == Mark::Lava { f[3] = molten_alpha(p, under); }
        r.p.push(vec3(x, y, z)); r.n.push(no); r.f.push(f);
    } }
    for j in 0..n { for i in 0..n {
        let a = (j * k + i) as i32; let (b, c, d) = (a + 1, a + k as i32, a + k as i32 + 1);
        if !under && (vec2(ox + (i as f32 + 0.5) * steg, oz + (j as f32 + 0.5) * steg)).length() < GAP_R - 1.0 { continue; } // The Gap has its own cover
        r.ix.extend([a, b, c, d, c, b]);
    } }
    r.land_indices = r.ix.len();
    // A skirt hides cracks between levels of detail.
    for s in 0..4 {
        let v0 = r.p.len() as i32;
        for i in 0..k {
            let q = match s { 0 => i, 1 => (k - 1) * k + i, 2 => i * k, _ => i * k + k - 1 };
            let (p, no, f) = (r.p[q], r.n[q], r.f[q]);
            if let Some(weights) = &mut r.trail {
                let wear = weights[q];
                weights[r.p.len()..r.p.len()+2].fill(wear);
            }
            marker.extend([marker[q]; 2]);
            r.p.extend([p, p - Vec3::Y * steg]); r.n.extend([no, no]); r.f.extend([f, f]);
        }
        for i in 0..n as i32 {
            let a = v0 + i * 2;
            r.ix.extend([a, a + 1, a + 2, a + 2, a + 1, a + 3, a, a + 2, a + 1, a + 2, a + 3, a + 1]);
        }
    }
    if deep_channel { underwater::draw(&mut r,n); }
    if !under { surface_water(&mut r, n, channel, far_channel, &marker); }
    // Use the rendered ground triangles themselves to decide which cells
    // need water. Their dry edges hide the plane without a separate bank mesh.
    if under && vec2(ox + RUTA/2., oz + RUTA/2.).distance(inkwell::position(51.,5.)) < RUTA * 0.71 + 54. {
        let water = inkwell::level();
        for j in 0..n { for i in 0..n {
            let a = j*k+i;
            let q = [a,a+1,a+k,a+k+1].map(|idx| r.p[idx]);
            if !q.iter().any(|p| p.y < water && inkwell::plane(vec2(p.x,p.z)).is_some()) {continue;}
            for t in [0,1,2,3,2,1] {
                r.vp.push(q[t].with_y(water));
                r.vf.push([((water-q[t].y)/5.).clamp(0.,1.),1.,0.,1.]);
            }
        }}
    }
    if !under && o.lod==0 {
        strandline::glass(&mut r,n);
        // Beach glass appends its own unmarked vertices after the skirt.
        if let Some(weights) = &mut r.trail { weights.resize(r.p.len(), 0.); }
    }
    // Grass only grows in the near mesh.
    if o.lod == 0 { for gz in 0..4 { for gx in 0..4 {
        let mut g = vec![];
        for j in 0..16 { for i in 0..16 {
            let (ci, cj) = (gx * 16 + i, gz * 16 + j);
            let m = marker[cj * k + ci]; let m2 = marker[(cj + 1) * k + ci + 1];
            if m != m2 || !matches!(m, Mark::Gras | Mark::Ljung | Mark::Moss) { continue; }
            let (x0, z0) = (ox + ci as f32 * 2.0, oz + cj as f32 * 2.0);
            // Crops stand in rows of their own colour. The soil between stays bare.
            let crop = if under { None } else { ecology::tillage::strip(vec2(x0 + 1., z0 + 1.), vagar[cj * k + ci], m).filter(|s| !s.hedge && s.crop != ecology::tillage::Crop::Fallow) };
            let tat = if crop.is_some() { 10 } else if under { 2 } else { (mjuk(0.25, 0.6, fbm(x0 * 0.03, z0 * 0.03, 2)) * 7.0) as i32 + 2 };
            for t in 0..tat {
                let s = |k: i32| hash(x0 as i32 * 31 + t * 7 + k * 101, z0 as i32 * 17 + k * 13);
                let (mut x, mut z) = (x0 + s(1) * 2.0, z0 + s(2) * 2.0);
                if crop.is_some() && let Some(s) = ecology::tillage::strip(vec2(x, z), vagar[cj * k + ci], m) {
                    x = (x - s.across.x * s.row * 0.9).clamp(x0, x0 + 2.);
                    z = (z - s.across.y * s.row * 0.9).clamp(z0, z0 + 2.);
                }
                // Only test individual blades in cells close enough to touch a road.
                let track = if !under && vagar[cj*k+ci] < 9. { vag_avst(vec2(x, z)) } else { 9. };
                // Tufts creep in over the shoulder of a road, thinner toward the ruts.
                if !under && (track < 2.1 + 1.6 * s(7) || villages::off_street(vec2(x, z)) < 0.9) { continue; }
                if harbour && expanse::landings::fixtures().iter().any(|s| s.solid.avst(x,z).0 < 0.25) { continue; }
                if gallery.is_some_and(|track| track.wear(vec2(x, z)) > 0.12)
                    || apron.is_some_and(|a| a.wear(vec2(x,z)) > 0.12)
                    || trunks.iter().any(|road| road.wear(vec2(x, z)) > 0.12) { continue; }
                let (u, v) = ((x - x0) / 2.0, (z - z0) / 2.0); let (a, b, c, d) = (hh(ci, cj), hh(ci + 1, cj), hh(ci, cj + 1), hh(ci + 1, cj + 1));
                let y = if u + v < 1.0 { a + (b - a) * u + (c - a) * v } else { d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v) };
                // A plough turns two paces short of a wall or a path.
                if built && towns::reserved(vec3(x,y,z),if crop.is_some() { 2.2 } else { 0.55 }) { continue; }
                let trodden = built && crop.is_none() && towns::reserved(vec3(x,y,z),2.);
                let mut f = jordfarg(under, m, x, z);
                let bloom = !under && m == Mark::Ljung && vec2(x,z).distance_squared(REGION[0].mitt) < 405.*405.;
                if bloom { f[0] = (f[0]+0.18).min(1.); f[1] *= 0.92; }
                let l = 1.02 + s(3) * 0.28; for q in 0..3 { f[q] = (f[q] * l).min(1.0); }
                // Zero means no flower. Other values select the petal colour.
                f[3] = if s(4) < if bloom { 0.32 } else if under { 0.12 } else { 0.05 } { 0.25 + (s(5) * 3.0).floor() * 0.25 } else { 0.0 };
                let mut size = if bloom { 1.07+s(6)*1.12 } else { 0.65 + s(6) * 0.75 } * if track < 3.6 { 0.62 } else { 1. };
                // People and goats keep the yards short.
                if !under && villages::off_street(vec2(x, z)) < 14. { size *= 0.4; }
                if trodden { size *= 0.45; }
                let p = vec2(x, z);
                use woodland::Stand::*;
                match understory[cj*k+ci] {
                    Some(Broadleaf|Mixed|Conifer) => {
                        size*=0.52;
                        f[3]=0.;
                        let shade=if s(5)<0.45{0x88713b}else{0x63833c};
                        for (a,b) in f[..3].iter_mut().zip(rgb(shade)){*a=lerp(*a,b,0.54);}
                    }
                    Some(Clearing) if s(5)<0.18=>{f[3]=0.5;}
                    Some(Bog)=>{size*=1.45; f[3]=0.;}
                    Some(Skerry)=>continue,
                    _=>{}
                }
                if let Some(strip) = crop {
                    use ecology::tillage::Crop::*;
                    let (leaf, tall, bud) = match strip.crop {
                        Rye => (if s(5) < 0.6 { 0xdcb455 } else { 0xb98f3c }, 1.75, 0.),
                        Beans => (0x3f7a36, 1.35, if s(4) < 0.2 { 0.25 } else { 0. }),
                        _ => (if s(5) < 0.5 { 0x5f8f4a } else { 0x7a4a5e }, 0.8, 0.),
                    };
                    for (a,b) in f[..3].iter_mut().zip(rgb(leaf)) { *a = lerp(*a, b, 0.86); }
                    size = tall * (0.85 + 0.3 * s(6));
                    f[3] = bud;
                }
                if !under && foundry::nearby(p) {
                    // The corners of a 2 m grid square can miss a slag edge.
                    if foundry::slag(p) { continue; }
                    let wear = crew_wear(p);
                    size *= 1. - wear * 0.87;
                    if wear > 0.35 { f[3] = 0.; }
                }
                g.push((vec3(x, y, z), f, size));
            }
        } }
        r.gras.push(g);
    } } }
    // The foreshore glass has no footfall texture of its own.
    marker.resize(r.p.len(), Mark::Tra);
    r.ground = marker;
    // Keep roots on the rendered triangle even as the distant relief coarsens.
    // Sky islands have their own mesh and never project down to the sea bed.
    for cz in 0..4 { for cx in 0..4 {
        if o.lod == 0 {
            ecology::accents(under, tx*4+cx, tz*4+cz, |p| r.accents.push(p));
        }
        ecology::scatter_view(under, tx*4+cx, tz*4+cz, o.lod == 0, |mut plant| {
            use ecology::Kind::*;
            if o.lod == 2 && (plant.obstacle().is_none() || matches!(plant.kind, Log | Stump)) {return;}
            if o.lod == 1 && matches!(plant.kind, Litter | Needle | Fern | Moss | Heath | Thistle) {return;}
            if steg>2. && plant.pos.y<150. {
                let x=(plant.pos.x-ox)/steg;
                let z=(plant.pos.z-oz)/steg;
                let (i,j) = ((x as usize).min(n-1),(z as usize).min(n-1));
                let (u,v)=(x-i as f32,z-j as f32);
                let [a,b,c,d]=[hh(i,j),hh(i+1,j),hh(i,j+1),hh(i+1,j+1)];
                let h=if u+v<1. {a+(b-a)*u+(c-a)*v} else {d+(c-d)*(1.-u)+(b-d)*(1.-v)};
                if (plant.pos.y-h).abs()>1.5 {return;}
                plant.pos.y=h;
            }
            r.vegetation.push(plant);
        });
    } }
    // Avoid materialising 16 collision chunks just to look for home objects.
    if under { passages::relay_marks(vec2(ox,oz), RUTA, |o| r.obj.push(o)); }
    if ox.abs().max(oz.abs()) > LOCAL_HALF + RUTA { return r; }
    for cz in 0..4 { for cx in 0..4 { r.obj.extend(varld.bit(under, tx * 4 + cx, tz * 4 + cz).obj.iter().filter(|obj| o.lod==0 || !matches!(obj.sort,Objekt::Rush|Objekt::Litter)).copied()); } }
    r
}
// Colour follows the smoothed terrain, but the grit and wet sheen underfoot
// belong to a two-metre contact cell. Split only the UVs at a change of bed.
// This keeps collider triangles, normals, seam heights and trail wear intact.
// Run after terrain generation, including the glass and skirt geometry.
fn render_tile(order: Order, world: &Varld) -> Klar {
    let mut tile = bygg(order, world);
    if crate::streets::district(order.nyckel){
        tile.blocks = crate::streets::build(order,world);
        // Tint the walk on the actual terrain triangles. Preserve the underlying
        // mineral bed and any earlier cart-road survey data.
        let mut yards=vec![0f32;tile.p.len()];
        for ((&p,colour),yard) in tile.p.iter().zip(&mut tile.f).zip(&mut yards){
            let wear=towns::wear(p);
            if wear<1. {
                // Feet, carts and drips from the eaves keep the ground bare along a wall.
                // The weight also scatters shingle there, see `verge` in mark.gdshader.
                *yard=if towns::reserved(p,0.3) {0.62} else if towns::reserved(p,1.9) {0.34} else {0.};
                let trod=if order.nyckel.0 {0x6d6470}else{0x8a705c};
                let tint=*yard*(1.-wear)*(0.9+0.5*brus(p.x*0.3,p.z*0.3));
                for (v,c) in colour[..3].iter_mut().zip(rgb(trod)){*v=lerp(*v,c,tint);}
            }
            if wear>0. {
                let stone=if order.nyckel.0 {0x978988}else{0xb49876};
                let tint=wear*(0.78+0.16*brus(p.x*0.4,p.z*0.4));
                for (v,c) in colour[..3].iter_mut().zip(rgb(stone)){*v=lerp(*v,c,tint);}
            }
        }
        if yards.iter().any(|&y|y>0.) {
            let trail=tile.trail.get_or_insert_with(||vec![0.;yards.len()]);
            for (w,y) in trail.iter_mut().zip(yards) {*w=w.max(y);}
        }
    }
    if order.lod != 0 { return tile; }
    // A negative soak marks glaze, which takes no water at all.
    tile.soaks = tile.ground.iter().zip(&tile.p).map(|(&m, p)| {
        if !order.nyckel.0 && porcelain(m, vec2(p.x, p.z)) { -1. } else { crate::rita::soak(m) }
    }).collect();
    let mut duplicates = std::collections::HashMap::new();
    for cell in tile.ix[..tile.land_indices].chunks_exact_mut(6) {
        let origin = tile.p[cell[0] as usize];
        let bed = world.mark(origin.x + 1., origin.z + 1., tile.nyckel.0);
        for index in cell {
            let k = *index as usize;
            if tile.ground[k] == bed { continue; }
            *index = *duplicates.entry((k, bed as u8)).or_insert_with(|| {
                let copy = tile.p.len() as i32;
                tile.p.push(tile.p[k]);
                tile.n.push(tile.n[k]);
                tile.f.push(tile.f[k]);
                tile.ground.push(bed);
                tile.soaks.push(tile.soaks[k]);
                if let Some(trail) = &mut tile.trail { trail.push(trail[k]); }
                copy
            });
        }
    }
    tile
}

pub struct Fabrik {
    pub order: Sender<Order>,
    pub klara: Receiver<Klar>,
    pub vantar: usize,
    workers: Vec<std::thread::JoinHandle<()>>,
}

impl Fabrik {
    pub fn ny(tradar: usize) -> Self {
        let (order, ro) = channel::<Order>();
        let (tk, klara) = channel();
        let ro = Arc::new(Mutex::new(ro));
        let mut workers = Vec::with_capacity(tradar);
        for _ in 0..tradar {
            let (ro, tk) = (ro.clone(), tk.clone());
            workers.push(std::thread::spawn(move || {
                let v = Varld::ny();
                loop {
                    let o = { ro.lock().unwrap().recv() };
                    let Ok(o) = o else { break };
                    let k = render_tile(o, &v);
                    if v.antal_bitar() > 400 {
                        v.glom(Vec3::new(0.0, 1e9, 0.0), 0.0);
                    }
                    if tk.send(k).is_err() { break; }
                }
            }));
        }
        Fabrik { order, klara, vantar: 0, workers }
    }
}

impl Drop for Fabrik {
    fn drop(&mut self) {
        // The last camera jump can leave several districts in flight. Wake
        // idle receivers and discard outstanding results before joining.
        // No worker may still be executing when Godot unloads the extension.
        drop(std::mem::replace(&mut self.klara, channel().1));
        drop(std::mem::replace(&mut self.order, channel().0));
        for worker in self.workers.drain(..) {
            let _ = worker.join();
        }
    }
}

/// The home map shows the terrain from above.
pub fn karta(n: usize) -> Vec<u8> {
    let steg = 3000. / n as f32;
    // Keep the 6 m shading radius. Sample each pixel once and interpolate
    // between neighbouring heights for fractional offsets.
    let radie = 6. / steg;
    let inre = radie as usize;
    let kant = inre + 1;
    let w = n + 2 * kant;
    let axel = |i: usize| (i as f32 - kant as f32) * steg - 1500.;
    let hd: Vec<_> = (0..w*w).map(|i| hojd(axel(i % w), axel(i / w))).collect();
    let ljus = vec3(-0.6,0.7,-0.4).normalize();
    let mut v = Vec::with_capacity(n * n * 3);
    for j in kant..n+kant { for i in kant..n+kant {
        let k = j * w + i;
        let (x,z,h) = (axel(i),axel(j),hd[k]);
        let skillnad = |d: usize| lerp(hd[k-inre*d]-hd[k+inre*d],
            hd[k-kant*d]-hd[k+kant*d],radie.fract());
        let no = vec3(skillnad(1),12.,skillnad(w)).normalize();
        let mut f = if h < 0.0 { let d = (-h / 8.0).min(1.0); [lerp(0.45, 0.16, d), lerp(0.72, 0.42, d), lerp(0.74, 0.52, d), 0.0] } else { markfarg(mark_typ(x, z, h, no.y), x, z) };
        if h > 0.3 && vag_avst(Vec2::new(x, z)) < 5.0 { f = [0.93, 0.84, 0.64, 0.0]; }
        let l = (no.dot(ljus) * 0.75 + 0.45).clamp(0.4, 1.25);
        let l = if h < 0.0 { 1.0 } else { l };
        if vec2(x, z).length() < GAP_R + 4.0 { f = [0.1, 0.08, 0.16, 0.0]; }
        for c in &f[..3] { v.push((c * l * 255.0).clamp(0.0, 255.0) as u8); }
    } }
    v
}

/// The coastal chart uses the terrain heights. Sample once per pixel and
/// light the slopes from neighbouring samples. Draw narrow causeways at
/// least one pixel wide so travellers can see them at chart scale.
pub fn ytterkarta(n: usize) -> Vec<u8> {
    let steg = 8000. / n as f32;
    let plats = |i: usize, j: usize| vec2(i as f32 - 1., j as f32 - 1.) * steg - Vec2::splat(4000.);
    let w = n + 2;
    let hojder: Vec<_> = (0..w*w).map(|k| {
        let p = plats(k%w,k/w);
        hojd(p.x,p.y)
    }).collect();
    let mut bild = Vec::with_capacity(n*n*3);
    let ljus = vec3(-0.65,0.64,-0.4).normalize();
    for j in 1..=n {
        for i in 1..=n {
            let k = j*w + i;
            let p = plats(i,j);
            let d = vag_avst(p);
            let normal = vec3(hojder[k-1]-hojder[k+1], steg, hojder[k-w]-hojder[k+w]).normalize();
            let h = hojder[k];
            let ground = mark_typ(p.x,p.y,h,normal.y);
            let mut ton = if ground == Mark::Vatten {
                let level = if p.abs().max_element() > LOCAL_HALF {
                    expanse::reach::waters::sample(p).map_or(0., |s| s.level)
                } else { rivers::sample(p).map_or(0., |s| s.level) };
                let v = ((level-h)/14.).min(1.);
                [lerp(0.35,0.08,v),lerp(0.68,0.23,v),lerp(0.74,0.34,v),0.]
            } else {
                jordfarg(false, ground, p.x, p.y)
            };
            if ground!=Mark::Vatten {strandline::tint(p,h,&mut ton);}
            let ljushet = if ground == Mark::Vatten {1.} else {(0.38 + normal.dot(ljus)*0.82).clamp(0.4,1.22)};
            let vag = if h > 0.3 || p.length_squared() > HEM_R*HEM_R {mjuk(steg*0.86, steg*0.23, d)} else {0.};
            if p.length_squared() < GAP_R*GAP_R { ton = [0.09,0.08,0.16,0.]; }
            for kanal in 0..3 {
                let f = lerp(ton[kanal]*ljushet, [0.99,0.88,0.64][kanal],vag);
                bild.push((f*255.).clamp(0.,255.) as u8);
            }
        }
    }
    bild
}

#[cfg(test)]
mod yttre_prov {
    use super::*;
    use karna::kropp::ground;

    #[test]
    fn molten_bearings_follow_both_fissures_after_byte_packing() {
        let world = Varld::ny();
        let lower = expanse::deep::waters::courses().iter().find(|r| r.lava).unwrap();
        let upper = expanse::reach::waters::runs().iter()
            .find(|r| r.head == expanse::reach::waters::Head::Fissure).unwrap();
        for under in [false, true] {
            let at = |t| if under { lower.at(t) } else { upper.at(t) };
            for t in [0.26, 0.5, 0.62] {
                let p = at(t);
                let heading = (at(t + 0.01) - at(t - 0.01)).normalize();
                let b = (p / RUTA).floor().as_ivec2();
                let tile = bygg(Order { nyckel: (under, b.x, b.y), lod: 1 }, &world);
                let mut count = 0;
                for ((v, tint), material) in tile.p.iter().zip(&tile.f).zip(&tile.ground) {
                    if *material != Mark::Lava {
                        assert_eq!(tint[3], 0.);
                    } else if vec2(v.x,v.z).distance(p) <= 3. {
                        let code = (255. * tint[3]).round();
                        assert!((1. ..=240.).contains(&code));
                        let angle = (code - 1.) * std::f32::consts::TAU / 240.;
                        assert!(Vec2::from_angle(angle).dot(heading) > 0.99);
                        count += 1;
                    }
                }
                assert!(count > 0);
            }
            assert_eq!(molten_alpha(at(1.), under), 254. / 255.);
        }
    }

    #[test]
    fn runoff_matches_collision_and_flow_at_every_detail() {
        use expanse::reach::waters;
        let world = Varld::ny();
        let env = karna::kropp::Omgivning {
            varld: &world, rum: &karna::instans::Rum::Varld, tid: 0.,
            extra: &[], falt: &|_, _| None, borta: &|_| false,
        };
        let fall = waters::runs().iter().position(|r| r.has_fall()).unwrap();
        for (i,t) in [(0,0.28),(2,0.),(10,0.99),(15,0.96),(20,0.42),(fall,0.54)] {
            let at = waters::runs()[i].at(t);
            let block = (at / RUTA).floor().as_ivec2();
            let nyckel = (false, block.x, block.y);
            let mut reference = None;
            for lod in 0..=2 {
                let tile = bygg(Order {nyckel, lod}, &world);
                assert_eq!(tile.vp.len(),tile.vf.len());
                let mut visible = false;
                for (&v,c) in tile.vp.iter().zip(&tile.vf) {
                    if c[0] <= 0. {continue;}
                    let q=vec2(v.x,v.z);
                    assert_eq!(ground::lifted(v.y, ground::high_water(v, env.tid)), env.vatten(v));
                    if q.distance(at) > 5. {continue;}
                    let s=waters::sample(q).unwrap();
                    assert!(!s.lava);
                    let flow = vec2(c[2], c[3])*4.-Vec2::splat(2.);
                    assert!(flow.distance(s.current)<0.001);
                    assert_eq!(world.mark(v.x,v.z,false),Mark::Vatten);
                    assert!(v.y>world.hojd(v.x,v.z,false));
                    visible=true;
                }
                if i==20 {
                    assert!(tile.ground.contains(&Mark::Lava));
                    assert!(!visible);
                } else { assert!(visible, "missing water at {at:?} LOD {lod}"); }
                assert_eq!(*reference.get_or_insert(tile.vp.len()),tile.vp.len());
            }
        }
    }

    #[test]
    fn shuttle_beck_matches_swimming_height_and_flow_across_both_banks() {
        let world = Varld::ny();
        let env = karna::kropp::Omgivning {
            varld: &world,
            rum: &karna::instans::Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let (bridge, _, _) = wards::all()[2].span().unwrap();
        let key = (false, (bridge.x / RUTA).floor() as i32, (bridge.z / RUTA).floor() as i32);
        for lod in 0..=2 {
            let tile = bygg(Order { nyckel: key, lod }, &world);
            assert_eq!(tile.vp.len(), tile.vf.len());
            let mut wet = false;
            let mut bank = false;
            let mut high = 0_f32;
            let mut low = f32::INFINITY;
            for (&p, &colour) in tile.vp.iter().zip(&tile.vf) {
                let Some(s) = rivers::sample(vec2(p.x, p.z)) else {
                    assert_eq!((p.y, colour[1]), (0., 0.));
                    continue;
                };
                // The mesh holds the mark. The shader adds the rise.
                assert_eq!(ground::lifted(p.y, ground::high_water(p, env.tid)), env.vatten(p));
                assert_eq!(colour[1], 0.5);
                let current = vec2(colour[2], colour[3]) * 4. - Vec2::splat(2.);
                assert!(current.distance(s.current) < 0.001);
                let depth = p.y - world.hojd(p.x, p.z, false);
                assert!((colour[0] - (depth / 7.).clamp(0., 1.)).abs() < 0.001);
                wet |= depth > 1.;
                bank |= depth < 0. && p.y > 1.;
                low = low.min(p.y);
                high = high.max(p.y);
            }
            assert!(wet && bank && high > low + 0.1, "LOD {lod}: {low} to {high}");
        }
    }

    #[test]
    fn casting_crew_left_short_stubble_and_the_meadow_survives() {
        let world = Varld::ny();
        let mut stubble = [0; 3];
        let mut meadow = 0;
        for (x, z) in [(-1, 4), (-1, 5), (-2, 5)] {
            let tile = bygg(Order { nyckel: (false, x, z), lod: 0 }, &world);
            for (pos, colour, size) in tile.gras.iter().flatten() {
                let p = vec2(pos.x, pos.z);
                assert!(!foundry::slag(p), "grass on the metal at {p:?}");
                for (i, site) in foundry::SPILL.iter().enumerate() {
                    let distance = p.distance(*site);
                    if distance < 2.5 {
                        assert!(*size < 0.3 && colour[3] == 0., "uncut grass at {p:?}");
                        stubble[i] += 1;
                    } else if (8. ..14.).contains(&distance) && *size > 1. {
                        meadow += 1;
                    }
                }
            }
        }
        assert!(stubble.iter().all(|n| *n > 0), "bare soil at {stubble:?}");
        assert!(meadow > 100);
    }

    #[test]
    fn hemkartan_visar_gapet_och_byarna_i_flera_skalor() {
        for n in [64,640,1024] {
            let bild = karta(n);
            assert_eq!(bild.len(),3*n*n);
            let pixel = |p: Vec2| {
                let q = ((p+Vec2::splat(1500.))*(n as f32 / 3000.)).round();
                let i = 3*(q.y as usize*n+q.x as usize);
                [bild[i],bild[i+1],bild[i+2]]
            };
            let gap = pixel(Vec2::ZERO);
            assert!(gap[2]>gap[0] && gap[0]<50);
            for i in 0..4 {
                let by= pixel(by(i));
                assert!(by[0]>by[2],"Village {i} at {n} px, colour {by:?}");
            }
        }
    }

    #[test]
    fn karta_visar_samma_sund_och_torg_som_terrangen() {
        let start = std::time::Instant::now();
        let n = 384;
        let bild = ytterkarta(n);
        eprintln!("Coastal chart at {n} px took {:?}", start.elapsed());
        assert_eq!(bild.len(), n*n*3);
        let pixel = |p: Vec2| {
            let q = ((p + Vec2::splat(4000.))*(n as f32 / 8000.)).round();
            let k = 3*(q.y as usize * n + q.x as usize);
            [bild[k],bild[k+1],bild[k+2]]
        };
        let s = pixel(vec2(350.,1650.));
        assert!(s[2] > s[0], "Missing strait at {s:?}");
        for ort in YTTRE {
            let t = pixel(ort.mitt);
            assert!(t[0] > t[2], "Missing road in {} at {t:?}", ort.ort);
        }
    }

    #[test]
    fn synlig_skarv_och_kollision_stammer_overens_i_yttre_leden() {
        let v = Varld::ny();
        let bit = |x: i32| bygg(Order { nyckel: (false,x,20), lod: 0 }, &v);
        let (a,b) = (bit(-1),bit(0));
        for j in 0..65 {
            let p = a.p[j*65+64];
            assert_eq!(p,b.p[j*65]);
            assert_eq!(p.y,v.hojd(p.x,p.z,false));
        }
    }
}


#[test]
fn the_contact_mesh_tracks_eight_beds_and_both_depths() {
    use Mark::*;
    let world = Varld::ny();
    let mut seen = [false; 15];
    for (x,z,under) in [
        (-71,-71,false), (-641,-71,false), (-633,-71,false), (-593,-39,false),
        (49,-641,false), (1023,-63,false), (-2063,-71,false),
        (-71,-71,true), (-18031,-85071,true), (-385521,-98421,true),
        (12961,103065,false), (-95927,-13999,false),
    ] {
        let key = (under, (x as f32/RUTA).floor() as i32, (z as f32/RUTA).floor() as i32);
        let tile = render_tile(Order {nyckel: key, lod:0}, &world);
        assert_eq!(tile.ground.len(), tile.p.len());
        assert_eq!(tile.ground.len(), tile.f.len());
        assert_eq!(tile.soaks.len(), tile.p.len());
        let ordinary = 65 * 65 + 8 * 65;
        println!("Contact mesh {key:?}: {} standard vertices, {} additional", ordinary, tile.p.len() - ordinary);
        let mut contacts = 0;
        for face in tile.ix[..tile.land_indices].chunks_exact(6) {
            let p = tile.p[face[0] as usize];
            let m = world.mark(p.x + 1., p.z + 1., under);
            assert!(face.iter().all(|&i| tile.ground[i as usize] == m), "{p:?} {m:?}");
            if !under { seen[m as usize] = true; }
            contacts += 1;
        }
        assert!(contacts > 3500);
    }
    for bed in [Sten, Lera, Jord, Sand, Grus, Gras, Torv, Mineral] {
        assert!(seen[bed as usize], "{bed:?}");
    }
}

#[test]
fn split_quay_trail_crosses_the_tile_seam_without_marking_the_cave() {
    let world = Varld::ny();
    // The landing is on a vertical tile edge at both local detail levels.
    let p = expanse::reach::SIGHTS[3].1;
    let x = (p.x / RUTA).floor() as i32;
    let z = (p.y / RUTA).floor() as i32;
    let tile = |under, tx, lod| bygg(Order { nyckel: (under, tx, z), lod }, &world);
    for lod in [0, 1] {
        let left = tile(false, x-1, lod);
        let right = tile(false, x, lod);
        let west = left.trail.as_ref().unwrap();
        let east = right.trail.as_ref().unwrap();
        assert_eq!(west.len(), left.p.len());
        assert_eq!(east.len(), right.p.len());
        let step = right.p[1].x - right.p[0].x;
        let k = (RUTA / step) as usize + 1;
        let row = ((p.y - z as f32 * RUTA) / step) as usize;
        assert_eq!(right.p[row*k].x, p.x);
        assert_eq!(right.p[row*k].z, p.y);
        assert!(east[row*k] > 0.9);
        for j in 0..k {
            let weight = east[j*k];
            assert_eq!(west[j*k + k-1], weight);
            let skirt = k*k + 2*(2*k+j);
            assert_eq!(east[skirt..skirt+2], [weight, weight]);
        }
        // The new route to White Pippin leaves this same XZ tile below.
        // Its junction must stay bare directly under the busy surface crossing.
        let lower=tile(true,x,lod);
        let marks=lower.trail.as_ref().unwrap();
        assert_eq!(marks[row*k],0.);
        for (at,&paint) in lower.p[..k*k].iter().zip(marks) {
            let at=vec2(at.x,at.z);
            let expected=expanse::deep::roads().iter().map(|r|r.wear(at))
                .chain(expanse::deep::trails().iter().map(|t|t.wear(at)))
                .fold(0.,f32::max);
            assert_eq!(paint,expected,"ground trail leaked into the cave at {at:?}");
        }
        assert!(tile(false, x+8, lod).trail.is_none());
    }
}

#[test]
fn lower_gallery_wear_survives_tile_changes_on_the_collision_floor() {
    let world = Varld::ny();
    for track in expanse::deep::trails() {
        for lod in 0..=2 {
            let mut tiles = std::collections::BTreeMap::new();
            for w in track.path.windows(2) {
                let n = w[0].distance(w[1]).ceil() as usize;
                for i in 0..=n {
                    let p = w[0].lerp(w[1], i as f32 / n as f32);
                    // The initial few metres belong to the unmarked through passage.
                    if p.distance(track.path[0]) < 12. { continue; }
                    let q = (p / RUTA).floor();
                    let key = (true, q.x as i32, q.y as i32);
                    let tile = tiles.entry(key).or_insert_with(|| {
                        let tile = bygg(Order { nyckel: key, lod }, &world);
                        assert_eq!(tile.p[1].x - tile.p[0].x, 2.);
                        let weights = tile.trail.as_ref().unwrap();
                        assert_eq!(weights.len(), tile.p.len());
                        for (pos, _, _) in tile.gras.iter().flatten() {
                            assert!(track.wear(vec2(pos.x, pos.z)) <= 0.12);
                        }
                        tile
                    });
                    // Read back the wear interpolated on the drawn triangle.
                    let local = (p - q * RUTA) * 0.5;
                    let j = local.x as usize + local.y as usize * 65;
                    let (u, v) = (local.x.fract(), local.y.fract());
                    let weights = tile.trail.as_ref().unwrap();
                    let [a,b,c,d] = [j,j+1,j+65,j+66].map(|idx| {
                        let vertex = tile.p[idx];
                        assert_eq!(vertex.y, world.hojd(vertex.x, vertex.z, true));
                        assert_eq!(tile.f[idx][3], 0.);
                        weights[idx]
                    });
                    let wear = if u + v < 1. {
                        a + (b-a)*u + (c-a)*v
                    } else {
                        d + (c-d)*(1.-u) + (b-d)*(1.-v)
                    };
                    assert!(wear > 0.6, "broken trail at {p:?}, LOD {lod}: {wear}");
                }
            }
        }
    }
}

#[test]
fn inkwell_water_matches_physics_and_stays_in_local_tiles() {
    let v = Varld::ny();
    let centre = inkwell::position(51.,5.);
    let tx = (centre.x/RUTA).floor() as i32;
    let tz = (centre.y/RUTA).floor() as i32;
    for lod in 0..=2 {
        let mut total = 0;
        for x in tx-1..=tx+1 { for z in tz-1..=tz+1 {
            let tile = bygg(Order {nyckel:(true,x,z),lod},&v);
            assert_eq!(tile.vp.len(),tile.vf.len());
            total += tile.vp.len()/3;
            for (p,c) in tile.vp.iter().zip(tile.vf.iter()) {
                assert_eq!(p.y, inkwell::level());
                assert_eq!(c[1],1.);
                if lod==0 && c[0] > 0. {
                    assert_eq!(deep_water(*p),Some(p.y));
                    let depth=p.y-v.hojd(p.x,p.z,true);
                    assert!((c[0]-(depth/5.).clamp(0.,1.)).abs()<0.001);
                }
            }
        }}
        assert!(total>0 && total<=2100, "{lod}: {total} triangles");
    }
}


#[test]
fn vault_floor_survives_all_three_streaming_distances() {
    let v = Varld::ny();
    let mut tiles = std::collections::BTreeSet::new();
    for path in vaults::approaches() {
        for w in path.windows(2) {
            for i in 0..=32 {
                let tile = (w[0].lerp(w[1], i as f32 / 32.) / RUTA).floor();
                tiles.insert((tile.x as i32, tile.y as i32));
            }
        }
    }
    for (x,z) in tiles {
        for lod in 0..=2 {
            let tile = bygg(Order { nyckel: (false,x,z), lod }, &v);
            assert_eq!(tile.p[1].x - tile.p[0].x, 2.);
            for p in &tile.p[..65*65] {
                assert_eq!(p.y, v.hojd(p.x,p.z,false));
            }
        }
    }
}

/// Sample the same height functions as the streamed tiles. One XZ pixel
/// covers all three bands. No physics chunks or objects are allocated here.
pub fn world_relief(n: usize) -> Vec<u8> {
    let step = (2. * HALF_WORLD) / n as f32;
    let mut image = Vec::with_capacity(n*n*3);
    let mut previous = vec![0.;n];
    for j in 0..n {
        let z = (j as f32+0.5)*step-HALF_WORLD;
        let mut west = 0.;
        for (i,north) in previous.iter_mut().enumerate() {
            let x = (i as f32+0.5)*step-HALF_WORLD;
            let h = hojd(x,z);
            let slope = if i==0 || j==0 {0.} else {(h-*north)*0.46+(h-west)*0.53};
            let colour = if h<=0. {
                let depth = (1.+h/76.).clamp(0.,1.);
                [21.+depth*31., 41.+depth*45., 53.+depth*50.]
            } else {
                let light = (h*0.68+slope).clamp(-39.,100.);
                [155.+light, 156.+light*0.96, 136.+light*1.12]
            };
            image.extend(colour.map(|v|v as u8));
            *north=h;
            west=h;
        }
    }
    image
}

#[test]
fn distant_tiles_and_collision_share_the_same_world_addresses() {
    let v = Varld::ny();
    for &(_,p) in expanse::reach::SIGHTS.iter().skip(16) {
        let q = (p/RUTA).floor();
        for under in [false,true] {
            for lod in 0..=2 {
                let key = (under,q.x as i32,q.y as i32);
                let tile = bygg(Order{nyckel:key,lod},&v);
                let stride = [65,17,9][lod as usize];
                assert_eq!(tile.oar.is_empty(),under);
                assert!(tile.obj.is_empty());
                for idx in 0..stride*stride {
                    let vertex = tile.p[idx];
                    assert!(tile.n[idx].is_normalized());
                    assert!(vertex.is_finite());
                    assert_eq!(v.hojd(vertex.x,vertex.z,under),vertex.y);
                }
            }
        }
    }
}

#[test]
fn the_sunken_crown_keeps_its_second_shelf_at_low_detail() {
    // At a 150 m detail radius the shelf and the crest lie on opposite
    // sides of the transition. Intersect the actual triangles at the lip.
    let world = Varld::ny();
    let eye = vec2(349925.3, -339971.34);
    let goal = vec2(349820., -339972.);
    let start = surface_floor(eye.x, eye.y) + 1.65;
    let end = surface_floor(goal.x, goal.y) + 0.25;
    for x in [2732,2733] {
        let centre = vec2(x as f32 + 0.5,-2656.5) * RUTA;
        let lod = u8::from(centre.distance(eye) >= 150.);
        let tile = bygg(Order { nyckel: (false,x,-2657), lod }, &world);
        let step = tile.p[1].x - tile.p[0].x;
        assert!(step <= 4.);
        let k = (RUTA/step) as usize + 1;
        for i in 1..=512 {
            let t = i as f32 / 512.;
            let local = (eye.lerp(goal,t) - centre + Vec2::splat(RUTA * 0.5)) / step;
            if local.x < 0. || local.x >= (k - 1) as f32 { continue; }
            let at = local.y as usize * k + local.x as usize;
            let [a,b,c,d] = [at,at+1,at+k,at+k+1].map(|j| tile.p[j].y);
            let (u,v) = (local.x.fract(),local.y.fract());
            let h = if u+v < 1. { a+(b-a)*u+(c-a)*v } else { d+(c-d)*(1.-u)+(b-d)*(1.-v) };
            assert!(h < lerp(start,end,t), "Shelf hidden at {t} by level {lod}");
        }
    }
}

#[test]
fn split_quay_preserves_water_below_the_deck_at_every_detail() {
    let v = Varld::ny();
    let h = expanse::landings::gangway();
    let p = vec2(h.x,h.z);
    let tile = (p/RUTA).floor();
    for lod in 0..=2 {
        let t = bygg(Order { nyckel: (false, tile.x as i32, tile.y as i32), lod }, &v);
        assert_eq!(t.p[1].x - t.p[0].x, 2.);
        let near = |q: &Vec3| (p - vec2(q.x,q.z)).length() < 3.;
        assert!(t.p.iter().any(|q| near(q) && q.y < -2. && q.y == v.hojd(q.x,q.z,false)));
        assert!(t.vp.iter().any(|q| near(q) && q.y == 0.));
        assert!(t.vp.iter().all(|q| q.y < h.y0));
        for (q,_,_) in t.gras.iter().flatten() {
            assert!(expanse::landings::fixtures().iter().all(|s| s.solid.avst(q.x,q.z).0 >= 0.25));
        }
    }
}

#[test]
fn every_arm_of_a_junction_reaches_the_rendered_floor() {
    use expanse::deep::{aprons, roads, trails};
    let world = Varld::ny();
    let mut tiles = std::collections::BTreeMap::new();
    let mut sample = |at: Vec2| {
        let p=(at*0.5).round()*2.;
        let t=(p/RUTA).floor();
        let k=(true,t.x as i32,t.y as i32);
        let mesh=tiles.entry(k).or_insert_with(|| bygg(Order {nyckel:k,lod:2},&world));
        let offset=(p-t*RUTA)*0.5;
        let v=offset.x as usize + offset.y as usize * 65;
        assert_eq!(mesh.p[v],vec3(p.x,world.hojd(p.x,p.y,true),p.y));
        let strongest=roads().iter().map(|r|r.wear(p))
            .chain(trails().iter().map(|r|r.wear(p)))
            .chain(aprons().iter().map(|r|r.wear(p)))
            .fold(0.,f32::max);
        assert!(strongest>0.5,"unmarked {at:?}");
        assert_eq!(mesh.trail.as_ref().unwrap()[v],strongest,"lost turn at {at:?}");
    };
    for r in roads() {
        for d in [14.,32.,50.] {
            sample(r.point(d/r.length()));
            sample(r.point(1.-d/r.length()));
        }
    }
    for a in aprons() {
        for pair in a.path.windows(2) { sample(pair[0].lerp(pair[1],0.5)); }
    }
}

#[test]
fn freight_and_rescue_roads_render_over_the_same_bends_as_the_controller() {
    let v = Varld::ny();
    for road in expanse::deep::roads() {
        for t in [0.02, 0.5, 0.97] {
            let at = road.point(t);
            let tile = (at/RUTA).floor();
            for lod in 0..=2 {
                let mesh = bygg(Order { nyckel: (true, tile.x as i32, tile.y as i32), lod }, &v);
                let weights = mesh.trail.as_ref().unwrap();
                assert_eq!(mesh.p[1].x - mesh.p[0].x, 2.);
                let mut count = 0;
                for (p, &weight) in mesh.p[..65*65].iter().zip(weights) {
                    let ground = vec2(p.x,p.z);
                    assert_eq!(weight, road.wear(ground));
                    if weight > 0.5 {
                        count += 1;
                        assert_eq!(p.y, v.hojd(p.x, p.z, true));
                    }
                }
                assert!(count > 0);
                assert!(mesh.gras.iter().flatten().all(|(p,_,_)| road.wear(vec2(p.x,p.z)) <= 0.12));
            }
        }
    }
}

#[test]
fn the_pass_approach_has_worn_ground_in_the_foreground() {
    // Surface paint may be suppressed by e.g. water or lava even where the
    // centreline test succeeds. Sample the triangles the near camera sees.
    let world = Varld::ny();
    for (i, &(name, start)) in expanse::reach::SIGHTS.iter().enumerate() {
        let dir = (expanse::prospect::trail(i)[1] - start).normalize();
        let mut tiles = std::collections::BTreeMap::new();
        for metres in 4..=8 {
            let p = start + dir * metres as f32;
            let grid = (p / RUTA).floor();
            let key = (false, grid.x as i32, grid.y as i32);
            let tile = tiles.entry(key).or_insert_with(|| bygg(Order { nyckel: key, lod: 0 }, &world));
            let local = (p - grid * RUTA) * 0.5;
            let row = (RUTA / 2.) as usize;
            let block = 6 * (local.x as usize + local.y as usize * row);
            let (u, v) = (local.x.fract(), local.y.fract());
            let (offset, x, y) = if u + v < 1. {
                (block, u, v)
            } else {
                (block + 3, 1.-u, 1.-v)
            };
            let weights = tile.trail.as_ref().expect(name);
            let [a, b, c] = [0, 1, 2].map(|i| weights[tile.ix[offset+i] as usize]);
            let wear = a + (b-a)*x + (c-a)*y;
            assert!(wear > 0.55, "{name} at {metres} m, wear {wear}");
        }
    }
}
