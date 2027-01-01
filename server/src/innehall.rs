//! What lives where. Everything is worked out from the tile's coordinate, so no process needs to ask another.
use crate::ipc::{CELL, Cell};
use crate::sim::{Sim, Stat, Varelse};
use karna::brus::{Slump, hash};
use karna::data::{Lag, Sort};
use karna::strid::{Part, Zon, zon};
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::sync::Arc;
pub(crate) mod firebox;
mod island_neighbours;
pub(crate) mod islands;
mod households;
mod drovers;
pub(crate) mod reach;

pub(crate) fn casting_voice(id: u64, clapper: Option<bool>) -> Option<(String, &'static str)> {
    households::resident(id).or_else(|| drovers::speaker(id)).map(|(who, line)| (who.to_owned(), line))
        .or_else(|| roads::casting_voice(id, clapper))
}
mod roads;

pub struct Bo { pub id: u64, pub sort: Sort, pub pos: Vec3, pub folk: Option<u8>, pub nr: u16 }

/// The Sighs: small caught breaths that only the curious find. (place, kind: 0 open, 1 frozen in, 2 high up)
pub fn suckar() -> &'static [(Vec3, u8)] {
    static S: std::sync::OnceLock<Vec<(Vec3, u8)>> = std::sync::OnceLock::new();
    S.get_or_init(|| {
        let mut v = vec![];
        for i in 0..VINDPELARE { let p = vindpelare(i); v.push((vec3(p.x, hojd(p.x, p.y) + 11.0, p.y), 2)); }
        for &(x, z, y, r) in &OAR[..11] { v.push((vec3(x - r * 0.6, y, z - r * 0.5), 0)); }
        for r in &REGION { v.push((vec3(r.mitt.x, hojd(r.mitt.x, r.mitt.y) + 34.0, r.mitt.y), 2)); }
        // The rest lie at the highest and lowest points of each neighbourhood: look where the eye is drawn
        for i in -8..8 { for j in -8..8 {
            if hash(i * 7 + 3, j * 13 + 5) > 0.42 { continue; }
            let (ox, oz) = (i as f32 * 170.0, j as f32 * 170.0);
            let hogt = hash(i, j + 99) > 0.35;
            let mut b: Option<(f32, Vec2)> = None;
            for a in 0..12 { for c in 0..12 { let q = vec2(ox + a as f32 * 14.0, oz + c as f32 * 14.0); let h = hojd(q.x, q.y); if h < 1.5 || q.length() > HEM_R - 90.0 { continue; } let v = if hogt { h } else { -h }; if b.is_none_or(|b| v > b.0) { b = Some((v, q)); } } }
            // The new lip is higher. Preserve the discovery on the old north bank
            // and append the new one after all existing save slots.
            if (i,j)==(-1,3) { b=Some((0.,vec2(-100.,510.))); }
            if let Some((_, q)) = b { let h = hojd(q.x, q.y); v.push((vec3(q.x, h + 0.1, q.y), if h > 40.0 && hash(i, j) < 0.6 { 1 } else { 0 })); }
        } }
        // Old Sigh numbers are in the save files. Extend only at the end.
        v.push((vec3(11., OAR[11].2, 555.), 0));
        for ort in YTTRE { v.push((vec3(ort.mitt.x,8.1,ort.mitt.y+11.),0)); }
        v.push((vec3(-174.,hojd(-174.,646.)+0.1,646.),0));
        v
    })
}

fn vakter(v: &mut Vec<(Sort, Vec2, Option<u8>, u16)>) {
    for i in 0..4u8 {
        let b = by(i as usize);
        v.push((Sort::Ledare, b + vec2(4.0, 3.0), Some(i), i as u16));
        for k in 0..8 { let a = k as f32 * 0.785 + 0.4; v.push((Sort::Folk, b + vec2(a.cos(), a.sin()) * (11.0 + (k % 3) as f32 * 4.0), Some(i), i as u16)); }
        for k in 0..6 { let a = k as f32 * 1.047; v.push((Sort::Vakt, b + vec2(a.cos(), a.sin()) * 47.0, Some(i), 0)); }
        // The people's own mount grazes by the stable
        for k in 0..4 { let a = k as f32 * 1.57 + 0.9; v.push(([Sort::Stenbagge, Sort::Flotare, Sort::Vindlopare, Sort::Ragbock][i as usize], b + vec2(a.cos(), a.sin()) * 62.0, None, 0)); }
    }
    v.push((Sort::Ledare, LA + vec2(3.0, 4.0), None, 4));
    for k in 0..12 { let a = k as f32 * 0.5236; v.push((Sort::Folk, LA + vec2(a.cos(), a.sin()) * (12.0 + (k % 4) as f32 * 5.0), None, 4)); }
    for k in 0..8 { let a = k as f32 * 0.785 + 0.2; v.push((Sort::Vakt, LA + vec2(a.cos(), a.sin()) * 66.0, None, 0)); }
    for k in 0..4 { let a = k as f32 * 1.57 + 0.3; v.push((Sort::Ragbock, LA + vec2(a.cos(), a.sin()) * 74.0, None, 0)); }
}

fn resident_id(c: Cell, n: usize) -> u64 {
    1 << 63 | (c.under as u64) << 48 | ((c.x as u16) as u64) << 24 | ((c.z as u16) as u64) << 8 | n as u64
}

pub fn befolkning(c: Cell) -> Vec<Bo> {
    let mut homes = original_population(c);
    if c.rum == 0 && !c.under {
        roads::populate(c, &mut homes);
        roads::wild::populate(c, &mut homes);
        roads::commons::keep_streets_safe(c, &mut homes);
        island_neighbours::populate(c, &mut homes);
        reach::populate(c, &mut homes);
    } else if c.rum == 0 && c.under {
        firebox::populate(c, &mut homes);
        drovers::below(c, &mut homes);
    }
    // Preserve the saved cell ordinals. Keep a wandering square (7 m per
    // axis) and a full body clear of the brass ring at each end.
    if c.rum == 0 {
        homes.retain(|b| {
            let d = b.sort.def();
            if d.lag != Lag::Kvav { return true; }
            // The first fight outside every starting village is against Stiflings alone.
            let first_walk = BY_FRED + 60.;
            if !c.under && b.sort != Sort::Kvaving && (0..4).any(|i| by(i).distance(vec2(b.pos.x, b.pos.z)) < first_walk) { return false; }
            if tryckficka(b.pos) || freight_quay(b.pos) { return false; }
            let clearance = FICKA_R + 10. + d.r;
            regional_lifts().iter().chain(outer_lifts()).all(|lift| {
                let centre = if c.under { lift.bottom } else { lift.top };
                (b.pos.y - centre.y).abs() > 25.
                    || (b.pos - centre).with_y(0.).length_squared() > clearance * clearance
            })
        });
    }
    homes
}

fn original_population(c: Cell) -> Vec<Bo> {
    if c.rum != 0 { return vec![]; }
    let mut v: Vec<(Sort, Vec3, Option<u8>, u16)> = vec![];
    let (ox, oz) = (c.x as f32 * CELL, c.z as f32 * CELL);
    let inne = |p: Vec2| (p.x / CELL).floor() as i16 == c.x && (p.y / CELL).floor() as i16 == c.z;
    let mitt = vec2(ox + CELL / 2.0, oz + CELL / 2.0);
    let mut s = Slump((c.x as i64 as u64).wrapping_mul(0x9E37_79B9) ^ (c.z as i64 as u64).wrapping_mul(0x85EB_CA6B_1234) ^ c.under as u64);
    s.nasta();
    if !c.under {
        thread_local! { static BYAR: Vec<(Sort, Vec2, Option<u8>, u16)> = { let mut v = vec![]; vakter(&mut v); v }; }
        BYAR.with(|b| for &(k, p, f, n) in b.iter().filter(|x| inne(x.1)) { v.push((k, vec3(p.x, hojd(p.x, p.y) + 0.2, p.y), f, n)); });
        for (n, &(p, _)) in suckar().iter().enumerate() { if inne(vec2(p.x, p.z)) { v.push((Sort::Fro, p, None, n as u16)); } }
        let sky = vec3(OAR[0].0, OAR[0].2, OAR[0].1);
        if inne(vec2(sky.x + 9.0, sky.z + 5.0)) { v.push((Sort::Ledare, sky + vec3(9.0, 0.2, 5.0), None, 5)); }
    }
    let fred = YTTRE.iter().any(|o| mitt.distance(o.mitt) < 120.) || (0..4).any(|i| mitt.distance(by(i)) < BY_FRED + 30.0) || mitt.distance(LA) < 170.0;
    let plats = |s: &mut Slump, m: Vec2, r: f32| -> Option<Vec3> { let q = m + vec2(s.mellan(-r, r), s.mellan(-r, r)); let h = if c.under { hojd_under(q.x, q.y) } else { hojd(q.x, q.y) }; ((c.under || h > 0.8) && q.length() < VARLD_R - 50.0 && q.length() > 60.0).then_some(vec3(q.x, h + 0.3, q.y)) };
    let w = pragel(mitt);
    let m = vec2(ox + s.mellan(14.0, 50.0), oz + s.mellan(14.0, 50.0));
    let t = s.f();
    let grupp: &[Sort] = if c.under { match (t * 10.0) as u32 { 0..=1 => &[Sort::Buse, Sort::Kvaving, Sort::Kvaving], 2..=3 => &[Sort::Stralare, Sort::Blasare], 4 => &[Sort::Buse, Sort::Buse, Sort::Blasare], 5..=6 => &[Sort::Kvaving, Sort::Kvaving, Sort::Kvaving], _ => &[] } }
        else if fred { &[] }
        else { match (t * 100.0) as u32 { 0..=13 => &[Sort::Kvaving, Sort::Kvaving, Sort::Kvaving], 14..=22 => &[Sort::Kvaving, Sort::Kvaving, Sort::Blasare], 23..=30 => &[Sort::Buse, Sort::Kvaving], 31..=33 => &[Sort::Stralare], _ => &[] } };
    for &k in grupp { if let Some(p) = plats(&mut s, m, 6.0) { v.push((k, p, None, 0)); } }
    if !c.under && grupp.is_empty() && !fred {
        let t = s.f();
        let djur: &[Sort] = if w[3] > 0.4 { if t < 0.22 { &[Sort::Ragbock, Sort::Ragbock, Sort::Ragbock] } else if t < 0.27 { &[Sort::Stenrygg] } else { &[] } }
            else if w[2] > 0.4 { if t < 0.18 { &[Sort::Vindlopare, Sort::Vindlopare] } else if t < 0.23 { &[Sort::Jattebock] } else { &[] } }
            else if w[1] > 0.4 { if t < 0.35 { &[Sort::Flotare, Sort::Flotare] } else { &[] } }
            else if w[0] > 0.4 { if t < 0.18 { &[Sort::Stenbagge, Sort::Stenbagge] } else if t < 0.3 { &[Sort::Sandval] } else { &[] } }
            else if t < 0.1 { &[Sort::Ragbock, Sort::Ragbock] } else if t < 0.13 { &[Sort::Jattebock] } else if t < 0.15 { &[Sort::Stenrygg] } else { &[] };
        for &k in djur { if let Some(p) = plats(&mut s, m, 9.0) { v.push((k, p, None, 0)); } }
    }
    if !c.under {
        for a in karna::uppdrag::alla().iter().skip(6).filter(|a| a.nr < karna::uppdrag::saddle::FIRST) {
            if !ar_under(a.pos.y) && inne(vec2(a.pos.x,a.pos.z)) { v.push((Sort::Ledare, a.pos + Vec3::Y*0.2, None, a.nr as u16)); }
        }
        for (i, ort) in YTTRE.iter().enumerate() {
            for j in 0..6 {
                let t = j as f32 * std::f32::consts::TAU / 6.;
                let q = ort.mitt + vec2(t.cos(),t.sin())*8.;
                if inne(q) { v.push((Sort::Folk,vec3(q.x,8.2,q.y),None,(i+j) as u16)); }
            }
            let q = ort.mitt + vec2(-6.,-3.);
            if inne(q) { v.push(([Sort::Stenbagge,Sort::Ragbock,Sort::Vindlopare,Sort::Flotare][i%4],vec3(q.x,8.2,q.y),None,0)); }
        }
    }
    // Append only below: old residents and creature IDs keep their order.
    if c.under {
        for a in karna::uppdrag::alla().iter().filter(|a| a.nr < 45 && ar_under(a.pos.y)) {
            if inne(vec2(a.pos.x, a.pos.z)) {
                v.push((Sort::Ledare, a.pos + Vec3::Y * 0.2, None, a.nr as u16));
            }
        }
    }
    // The saddle between the Silent Span's two yards has a small
    // Copperjaw herd. Append after all earlier underground placements.
    if c.under {
        for p in silent_span::herd().into_iter().chain(cell_west_herd()).chain(karna::varld::inkwell::east_herd()) {
            if inne(vec2(p.x, p.z)) {
                v.push((Sort::Stenbagge, p + Vec3::Y * 0.3, None, 0));
            }
        }
    }
    // Append the new mill residents after the old herd entries, preserving
    // earlier per-cell ordinals used for persistent actor IDs.
    if c.under {
        for a in karna::uppdrag::alla().iter().filter(|a| a.nr >= 45 && a.hos.is_none() && ar_under(a.pos.y)) {
            if inne(vec2(a.pos.x, a.pos.z)) {
                v.push((Sort::Ledare, a.pos + Vec3::Y * 0.2, None, a.nr as u16));
            }
        }
        for p in buried_mill::west_herd() {
            if inne(vec2(p.x, p.z)) {
                v.push((Sort::Stenbagge, p + Vec3::Y * 0.3, None, 0));
            }
        }
    }
    // Place stable hands after the old cell roster, preserving animals' IDs.
    if !c.under {
        for a in karna::uppdrag::alla().iter().filter(|a| karna::uppdrag::saddle::is_keeper(a.nr)) {
            if inne(vec2(a.pos.x, a.pos.z)) {
                v.push((Sort::Ledare, a.pos + Vec3::Y * 0.2, None, a.nr as u16));
            }
        }
    }
    // The map keeper arrives after everyone else for the same reason.
    if !c.under {
        let e = &karna::uppdrag::alla()[karna::uppdrag::story::EPHRA as usize];
        if inne(vec2(e.pos.x, e.pos.z)) { v.push((Sort::Ledare, e.pos + Vec3::Y * 0.2, None, e.nr as u16)); }
    }
    let mut homes = v.into_iter().enumerate().filter(|(_, x)| !matches!(x.0.def().lag, Lag::Kvav) || (zon(0, x.1) != Zon::Fred && (!c.under || vec2(x.1.x, x.1.z).distance(NEDRE) > VALV_R + 1.))).map(|(n, (sort, pos, folk, nr))| {
        let id = resident_id(c, n);
        Bo { id, sort, pos, folk, nr }
    }).collect();
    if !c.under { islands::populate(c, &mut homes); }
    homes
}

const FOLKNAMN: [&str; 16] = ["Tess", "Ash", "Robin", "Barlow", "Winn", "Ellis", "May", "Tobin", "Sage", "Briar", "Ivy", "Ned", "Pip", "Clay", "Vera", "Arden"];
pub fn ny_bo(s: &Sim, b: &Bo) -> Varelse {
    let mut e = Varelse::ny(b.id, b.sort, 0, b.pos);
    e.nr = b.nr;
    if matches!(b.sort, Sort::Folk | Sort::Vakt | Sort::Ledare) {
        let part = b.folk.map(|f| Part { folk: f, grupp: 0, klan: 0, styrka: 6.0, markt: false, duell: 0, id: b.id });
        let namn = if b.sort == Sort::Ledare { karna::uppdrag::alla()[b.nr as usize].servernamn() }
            else if let Some(i) = islands::worker(e.id) { karna::island_life::island_story(i).worker }
            else if let Some((who, _)) = households::resident(b.id).or_else(|| drovers::speaker(b.id)) { who }
            else if b.sort == Sort::Folk { FOLKNAMN[(b.id % 97) as usize % 16] } else { "" };
        // The guards in Leth protect everyone from The Hush, but never take sides
        e.stat = Arc::new(Stat { look: Default::default(), namn: roads::name(b.id).unwrap_or_else(||namn.into()), drakt: 0, vapen: 0, rider: None, klan: String::new(), klanid: 0, part, lag: Lag::Folk(b.folk.unwrap_or(4)), ver: 1 });
    }
    e.yaw = (b.id % 628) as f32 / 100.0;
    islands::resume(&mut e, s.tid);
    roads::resume(s, &mut e);
    if firebox::lone(e.id) { firebox::resume(s, &mut e); }
    if let Some((name, shield)) = reach::elder(e.id, e.sort) {
        let stat = Arc::make_mut(&mut e.stat);
        (stat.namn, stat.ver) = (name.into(), 1);
        e.maxhp *= 3.; e.hp = e.maxhp; e.skala = 1.2; e.sparr = Some(shield);
    }
    e
}
#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn deep_residents_only_appear_below_their_ports() {
        for nr in (31..=36).chain(39..=40).chain(42..=46) {
            let a = karna::uppdrag::arbete(nr).unwrap();
            let x = (a.pos.x / CELL).floor() as i16;
            let z = (a.pos.z / CELL).floor() as i16;
            for under in [false, true] {
                let homes = befolkning(Cell { rum: 0, under, x, z });
                let count = homes.iter().filter(|b| b.sort == Sort::Ledare && b.nr == nr as u16).count();
                assert_eq!(count, if under { 1 } else { 0 });
            }
        }
    }
    /// A new traveller finds the same first lessons around each of the four homes.
    #[test]
    fn four_homes_offer_the_same_first_lessons() {
        for i in 0..4 {
            let home = by(i);
            let near = |p: Vec3| home.distance(vec2(p.x, p.z));
            let (cx, cz) = ((home.x / CELL).floor() as i16, (home.y / CELL).floor() as i16);
            let all: Vec<Bo> = (-8..=8).flat_map(|x| (-8..=8).flat_map(move |z| befolkning(Cell { rum: 0, under: false, x: cx + x, z: cz + z }))).collect();
            let nearest = |f: &dyn Fn(&Bo) -> bool| all.iter().filter(|b| f(b)).map(|b| near(b.pos)).fold(f32::INFINITY, f32::min);
            let foe = nearest(&|b| b.sort == Sort::Kvaving);
            let heavy = nearest(&|b| b.sort.def().lag == Lag::Kvav && b.sort != Sort::Kvaving);
            let mount = nearest(&|b| b.sort == [Sort::Stenbagge, Sort::Flotare, Sort::Vindlopare, Sort::Ragbock][i]);
            let sigh = nearest(&|b| b.sort == Sort::Fro);
            let around = |r: f32| (0..72).map(move |k| home + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 72.) * r);
            let rise = (1..60).map(|k| k as f32 * 10.).find(|&r| around(r).any(|q| hojd(q.x, q.y) > hojd(home.x, home.y) + 15.));
            let water = (1..100).map(|k| k as f32 * 10.).find(|&r| around(r).any(|q| hojd(q.x, q.y) < -1.5));
            assert!((BY_FRED..260.).contains(&foe) && mount < 80. && sigh < 200., "home {i}: foe {foe}, mount {mount}, Sigh {sigh}");
            assert!(rise.is_some_and(|r| r <= 450.) && water.is_some_and(|r| r <= 650.), "home {i}: rise {rise:?}, water {water:?}");
            let at = all.iter().filter(|b| b.sort == Sort::Kvaving).min_by(|a, b| near(a.pos).total_cmp(&near(b.pos))).unwrap().pos;
            let party = all.iter().filter(|b| b.sort == Sort::Kvaving && b.pos.distance(at) < 30.).count();
            assert!(party <= 3 && heavy > BY_FRED + 60., "home {i}: {party} in the first party, heavy foe at {heavy}");
            println!("HOME {i} · first foe {foe:.0} m at {at:.0}, {party} together · heavy foe {heavy:.0} m · mount {mount:.0} m · Sigh {sigh:.0} m · 15 m rise {rise:?} · deep water {water:?}");
        }
    }
    #[test]
    fn varlden_ar_befolkad_och_byarna_trygga() {
        let mut n = std::collections::HashMap::new();
        for u in [false, true] { for x in -23..23 { for z in -23..23 { for b in befolkning(Cell { rum: 0, under: u, x, z }) {
            if b.sort.def().lag == Lag::Kvav && !u { assert!(!(0..4).any(|i| by(i).distance(vec2(b.pos.x, b.pos.z)) < BY_FRED)); }
            *n.entry(b.sort).or_insert(0) += 1;
        } } } }
        for s in [Sort::Kvaving, Sort::Buse, Sort::Blasare, Sort::Stralare, Sort::Stenrygg, Sort::Sandval, Sort::Ragbock, Sort::Stenbagge, Sort::Flotare, Sort::Vindlopare, Sort::Jattebock, Sort::Ledare] { assert!(n.contains_key(&s), "{s:?} saknas"); }
        assert!(suckar().len() > 90, "{}", suckar().len());
    }
}
