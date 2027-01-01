//! The simulation of the tiles a process owns. Knows nothing of network or database.
//!
//! Everything one creature does to another goes through `Effekt`. If the target is in another process
//! the same effect is sent there, so rules look the same in the middle of a tile and across a border.
mod moten;
mod riding;
mod quays;
mod ground;
mod nature;
mod coppice;
use karna::mote::{Mote, Order, Nytt, SLAPPER};
use crate::ipc::{Bas, Cell, Op};
use crate::innehall::firebox;
use karna::brus::Slump;
use karna::data::*;
use karna::hjarna::{Hjarna as Tanke, Mal, Sedd, Sinnen, fard};
use karna::instans::{Instans, MALLAR, Rum};
use karna::kemi::*;
use karna::kropp::{self, Fysik, Indata, Kropp, Lage, Omgivning, knapp};
use karna::proto::*;
use karna::samhalle::Samhalle;
use karna::uppdrag::{self, Spar};
use karna::strid::*;
use karna::varld::*;
use karna::verktyg::{self, Faltkit};
use karna::{DT, Vec2, Vec3, vec2, vec3};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::Arc;

pub type Lager = (u32, bool);
const DOOR_TIME: f32 = 9.;
pub(crate) const WARD_TRADES: std::ops::Range<u16> = 0x4000..0x4100;

/// Neither a menu nor a remembered visit is proof of proximity. Both
/// the simulation and the ledger resolve the offer from the current lot.
pub(crate) fn ward_terms(code: u16, place: &crate::ipc::Plats) -> Option<(Sak, u16, Sak)> {
    if place.rum != 0 || !place.pos.is_finite() || !WARD_TRADES.contains(&code) {
        return None;
    }
    let (here, cost, count, product) = wards::counter(place.pos)?.trade()?;
    (code == here).then_some((cost, count, product))
}

impl Varelse {
    pub(crate) fn on_foot(&self, s: &Sp) -> bool {
        self.spelare() && self.rum == 0 && self.hp > 0. && self.k.lage == Lage::Mark
            && !self.st.last() && s.nere <= 0. && s.fast == 0 && s.rider.is_none()
    }
}

/// Sight and movement can follow a flyer over the edge. A ground field,
/// though, always belongs to a floor. Fire on an island can never burn the village below.
pub type Faltlager = (u32, u8);
pub type Faltdelta = (Faltlager, i32, i32, Option<(Falt, f32)>, Option<Part>);
pub fn faltlager(rum: u32, p: Vec3) -> Faltlager {
    (rum, if rum != 0 { 0 } else if ar_under(p.y) { 1 } else if kropp::ground::sky_field(p) { 2 } else { 0 })
}
pub fn lager(rum: u32, p: Vec3) -> Lager { (rum, rum == 0 && ar_under(p.y)) }

/// What seldom changes and what others may see.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Stat { pub look: Silhouette, pub namn: String, pub drakt: u16, pub vapen: u16, pub rider: Option<Sort>, pub klan: String, pub klanid: u32, pub part: Option<Part>, pub lag: Lag, pub ver: u32 }
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Spoke { pub id: u64, pub sort: Sort, pub rum: u32, pub pos: Vec3, pub yaw: f32, pub hp: f32, pub flaggor: u16, pub fas: u8, pub stat: Arc<Stat>, pub blick: f32, pub quiet: bool }
pub struct Syn { pub s: Spoke, pub egen: bool }

// The worker transfers the receipt with the body. Only the matching
// ledger operation can complete this meal, even if an earlier reply was late.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub(crate) enum Meal {
    Idle,
    Awaiting(u64),
    Paid,
    Finished(u64),
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Sp {
    pub refuge: Option<Vec3>,
    // Partial blows expire locally. No handoff or save should award a stale strike.
    #[serde(skip)]
    chopping: Option<(u64, u8, f64)>,
    sedda: Vec<Spar>,
    pub mer: JagMer, pub merver: u32, pub epok: u32, pub token: u64, pub kit: Faltkit, pub matt: f32, pub ater: f32, pub atersak: u16, pub(crate) meal: Meal,
    pub nere: f32, pub rider: Option<(Sort, f32)>, pub ridork: f32, pub tamjer: f32, pub fast: u64, pub forra: u16, pub kombo: u8, pub slagvila: f32, pub slagkvar: f32, pub slagidag: f32,
    pub parera: f32, pub motslag: f32, pub ack: u32, pub utepos: Vec3, pub morker: f32, pub roll: u8, pub lyft: f32, pub skord: (u32, u8), pub varme: f32, pub svalka: f32,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Varelse {
    pub id: u64, pub sort: Sort, pub rum: u32, pub k: Kropp, pub yaw: f32, pub hp: f32, pub maxhp: f32, pub st: Tillstand, pub stat: Arc<Stat>, pub ind: Indata,
    pub attack: Option<(u8, f32)>, pub vila: f32, pub mal: u64, pub hem: Vec3, pub sparr: Option<u8>, pub sparr_st: Tillstand, pub oppen: f32, pub skala: f32,
    pub bidrag: Vec<(u64, f32)>, pub agare: u64, pub liv: f32, pub vakt: f32, pub sista: Vec3, pub strid: f32, pub knutar: u8, pub avd: u8, pub vag: Vec<Vec2>, pub till: u8, pub sp: Option<Box<Sp>>, pub nr: u16, /** When the latest chain lightning struck. */ pub kedjad: f64,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Effekt { pub mal: u64, pub av: u64, pub part: Option<Part>, pub sort: Sort, pub skada: f32, pub tyngd: f32, pub el: Option<El>, pub knuff: Vec3, pub kraft: f32, pub knut: bool, pub hopp: u8, /** Lifted a fallen friend. */ pub lyft: bool }
impl Effekt { fn ny(mal: u64, av: &Varelse) -> Self { Effekt { mal, av: av.id, part: av.stat.part, sort: av.sort, skada: 0.0, tyngd: 1.0, el: None, knuff: Vec3::ZERO, kraft: 1.0, knut: false, hopp: 0, lyft: false } } }

pub struct Puff { pub nr: u32, pub rum: u32, pub pos: Vec3, pub vel: Vec3, pub kvar: f32, pub el: Option<El>, pub av: u64, pub part: Option<Part>, pub sort: Sort, pub skada: f32, pub kraft: f32, pub lakning: f32, pub fien: bool }
#[derive(Clone, Copy)]
pub struct F { pub f: Falt, pub till: f64, pub av: Option<Part> }
pub struct RumI { eldar: Vec<moten::Lagereld>, sista_eld: Option<usize>, pub rum: Rum, pub mall: usize, pub klar: bool, pub tom: f32, pub har_haft: bool, pub mote: Option<Mote>, pub order: HashMap<u64, Order>, deltagare: usize }

pub struct Sim {
    unloading: HashMap<[u32; 3], quays::Unloading>,
    // Live holds on this node's wild animals. Moving out of reach releases them.
    holds: HashMap<u64, Vec<u64>>,
    pub agare: HashMap<(i16, i16), u32>,
    pub cut_until: HashMap<u64, f64>,
    pub cut_news: Vec<(u64, f32)>,
    pub back: Option<karna::back::Back>, pub beror: Vec<crate::ipc::Beroring>, pub spara_nu: Vec<u64>,
    pub nod: u32, pub varld: Varld, pub utom: Rum, pub tid: f64, pub tick: u64, pub v: Vec<Varelse>, pub ix: HashMap<u64, usize>, pub spoken: HashMap<u64, (Spoke, u32, f64)>,
    pub syn: Vec<Syn>, pub grid: HashMap<(u32, bool, i16, i16), Vec<u32>>, hgrid: HashMap<(u32, bool, i16, i16), Vec<Hinder>>,
    pub falt: HashMap<(u32, u8, i32, i32), F>, pub falt_nytt: Vec<Faltdelta>, pub borta: HashMap<u32, f64>, /** New mounts, for the other processes to retire the old. */ pub mounts: Vec<(u64, Sort)>, pub borta_nytt: Vec<(u32, f32)>,
    pub rum: HashMap<u32, RumI>, pub puffar: Vec<Puff>, pub eff: Vec<Effekt>, pub eff_ut: Vec<(u32, Effekt)>, pub hande: Vec<(u32, Vec3, u64, Hande)>, pub op: Vec<Op>, pub till: Vec<(u64, TillKlient)>,
    pub saml: Samhalle, pub par: [f32; 6], pub slump: Slump, pub tankar: HashMap<u64, Tanke>, pub baser: Vec<Bas>, pub dod_till: HashMap<u64, f64>, nytt: Vec<Varelse>, pub nummer: u64,
}
const GR: f32 = 16.0;
fn gk(l: Lager, p: Vec3) -> (u32, bool, i16, i16) { (l.0, l.1, (p.x / GR).floor() as i16, (p.z / GR).floor() as i16) }
pub fn tryck(ny: u16, forra: u16, k: u16) -> bool { ny & k != 0 && forra & k == 0 }

impl Sp {
    fn interrupt_meal(&mut self) {
        if self.ater > 0. {
            self.ater = 0.;
            self.meal = Meal::Idle;
        }
    }

    pub fn ny(mer: JagMer, merver: u32, epok: u32, token: u64) -> Self {
        let kit = Faltkit { kapacitet: 2 + av_fron(mer.fron).1 as u8, ..Default::default() };
        Sp { refuge: None, chopping: None, sedda: Vec::new(), mer, merver, epok, token, kit, matt: 0.0, ater: 0.0, atersak: 0, meal: Meal::Idle, nere: 0.0, rider: None, ridork: 0.0, tamjer: 0.0, fast: 0, forra: 0, kombo: 0, slagvila: 0.0, slagkvar: 0.0, slagidag: 0.0, parera: 0.0, motslag: 0.0, ack: 0, utepos: START, morker: 0.0, roll: 1, lyft: 0.0, skord: (0, 0), varme: 0.0, svalka: 0.0 }
    }
    pub fn eg(&self) -> Egenskaper { egenskaper(self.mer.drakt, self.mer.vapen) }
}
impl Varelse {
    pub(crate) fn meal_receipt(&mut self, op: u64, ok: bool) {
        let Some(s) = self.sp.as_mut() else { return };
        match s.meal {
            Meal::Awaiting(ticket) if ticket == op => {
                if ok && s.ater > 0. {
                    s.meal = Meal::Paid;
                } else {
                    s.ater = 0.;
                    s.meal = Meal::Idle;
                }
            }
            Meal::Finished(ticket) if ticket == op => {
                s.meal = Meal::Idle;
                if ok && self.hp > 0. && s.nere <= 0. {
                    matverkan(&mut self.hp, self.maxhp, s);
                }
            }
            _ => {}
        }
    }

    pub fn ny(id: u64, sort: Sort, rum: u32, pos: Vec3) -> Self {
        let d = sort.def();
        let stat = Arc::new(Stat { look: Silhouette::Traveller, namn: String::new(), drakt: 0, vapen: 0, rider: None, klan: String::new(), klanid: 0, part: None, lag: d.lag, ver: 0 });
        Varelse { id, sort, rum, kedjad: -9.0, k: Kropp { pos, ork: 100.0, ..Default::default() }, yaw: 0.0, hp: d.hp, maxhp: d.hp, st: Default::default(), stat, ind: Default::default(), attack: None, vila: 1.0, mal: 0, hem: pos, sparr: None, sparr_st: Default::default(), oppen: 0.0, skala: 1.0, bidrag: vec![], agare: 0, liv: f32::INFINITY, vakt: 0.0, sista: pos, strid: 0.0, knutar: 0, avd: 0, vag: vec![], till: 0, sp: None, nr: 0 }
    }
    pub fn nystat(&mut self, nu: f64) {
        let Some(sp) = &self.sp else { return };
        let m = &sp.mer;
        let mut s = Stat { look: self.stat.look, namn: m.namn.clone(), drakt: m.drakt.map_or(0, |s| s.0), vapen: m.vapen.map_or(0, |s| s.0), rider: sp.rider.map(|r| r.0), klan: m.klannamn.clone(), klanid: m.klan, part: m.part(self.id, nu), lag: Lag::Folk(m.folk), ver: 0 };
        if self.sort == Sort::Foljare { s.part = Some(Part { folk: m.folk, grupp: m.gruppid, klan: 0, styrka: 6.0, markt: false, duell: 0, id: self.id }); }
        use std::hash::{Hash, Hasher};
        let mut h = std::collections::hash_map::DefaultHasher::new();
        (&s.namn, s.drakt, s.vapen, s.rider, &s.klan, m.gruppid, m.folk, m.valt, m.duell, s.part.is_some_and(|p| p.markt)).hash(&mut h);
        s.ver = h.finish() as u32;
        self.stat = Arc::new(s);
        let (hp, _, _) = av_fron(m.fron);
        self.maxhp = maxliv(self.rum, self.k.pos, if self.sort == Sort::Foljare { 160.0 } else { hp });
        self.hp = self.hp.min(self.maxhp);
    }
    pub fn spelare(&self) -> bool { self.sort == Sort::Spelare }
    pub fn part(&self) -> Option<Part> { self.stat.part }
    fn flaggor(&self) -> (u16, u8) {
        let mut f = self.st.flaggor() | self.sparr_st.flaggor() & flagga::SKOR | (self.k.lage as u16) << bitar::LAGE;
        if self.sort == Sort::Urandan { f = f & !flagga::STEL | if self.oppen > 0.0 { flagga::STEL } else { 0 }; }
        if let Some(s) = &self.sp { if s.parera > 0.0 { f |= bitar::PARERAR; } if s.ater > 0.0 { f |= bitar::ATER; } }
        let mut fas = 0;
        // So that others see my blows
        if let Some(s) = &self.sp && s.slagvila > 0.0 { f |= (s.kombo as u16 % 3 + 1) << bitar::ATTACK; fas = (s.slagvila * 30.0) as u8; }
        if let Some((a, kvar)) = self.attack { f |= (a as u16 + 1) << bitar::ATTACK; fas = (kvar * 30.0).clamp(0.0, 127.0) as u8; }
        if let Some(s) = self.sparr { f |= (s as u16 + 1) << bitar::SPARR; }
        else if let Some(s) = &self.sp && s.kit.valt != 0 {
            f |= (s.kit.valt as u16) << bitar::SPARR;
            fas |= bitar::VERKTYG;
        }
        (f, fas)
    }
    fn spoke(&self) -> Spoke { let (flaggor, fas) = self.flaggor(); Spoke { id: self.id, sort: self.sort, rum: self.rum, pos: self.k.pos, yaw: self.yaw, hp: (self.hp / self.maxhp).clamp(0.0, 1.0), flaggor, fas, stat: self.stat.clone(), quiet: self.quiet_approach(), blick: self.sp.as_ref().map_or(1.0, |s| if s.nere > 0.0 { 0.01 } else { s.eg().blick }) } }
    pub fn jaglage(&self) -> JagLage {
        let s = self.sp.as_ref().unwrap();
        let (_, _, maxork) = av_fron(s.mer.fron);
        JagLage { kropp: self.k, hp: self.hp, maxhp: self.maxhp, kit: s.kit, st: self.st, matt: s.matt, ater: s.ater, rider: s.rider.map(|r| r.0), tamjer: s.tamjer, strid: self.strid > 0.0, tryck: s.morker, fast: s.fast, nere: s.nere, maxork, orkfaktor: 1.0 }
    }
}

/// May this side harm that one? The same answer for blows, puffs, fire and mounts.
pub fn fiender(a: Lag, ap: Option<&Part>, b: Lag, bp: Option<&Part>, z: Zon, par: &[f32; 6]) -> bool {
    match (a, b) {
        (Lag::Kvav, Lag::Kvav) | (Lag::Vild, Lag::Vild) | (Lag::Ting, Lag::Ting) => false,
        (_, Lag::Ting) => true,
        (Lag::Folk(_), Lag::Folk(_)) => match (ap, bp) { (Some(x), Some(y)) => far_skada(x, y, z, par), _ => false },
        (Lag::Kvav, Lag::Vild) | (Lag::Vild, Lag::Kvav) => false,
        _ => true,
    }
}

impl Sim {
    pub fn ny(nod: u32) -> Self {
        Sim { mounts: vec![], unloading: HashMap::new(), holds: HashMap::new(), agare: HashMap::new(), cut_until: HashMap::new(), cut_news: vec![], back: None, beror: vec![], spara_nu: vec![], nod, varld: Varld::ny(), utom: Rum::Varld, tid: 0.0, tick: 0, v: vec![], ix: HashMap::new(), spoken: HashMap::new(), syn: vec![], grid: HashMap::new(), hgrid: HashMap::new(), falt: HashMap::new(), falt_nytt: vec![], borta: HashMap::new(), borta_nytt: vec![], rum: HashMap::new(), puffar: vec![], eff: vec![], eff_ut: vec![], hande: vec![], op: vec![], till: vec![], saml: Samhalle::default(), par: Samhalle::default().par, slump: Slump(nod as u64 * 7919 + 3), tankar: HashMap::new(), baser: vec![], dod_till: HashMap::new(), nytt: vec![], nummer: 0 }
    }
    pub fn nytt_id(&mut self) -> u64 { self.nummer += 1; 1 << 62 | (self.nod as u64 & 0xffff) << 40 | (self.slump.nasta() & 0xff) << 32 | self.nummer & 0xffff_ffff }
    pub(crate) fn can_spawn(&self, id: u64) -> bool {
        !self.ix.contains_key(&id) && !self.spoken.contains_key(&id)
            && self.dod_till.get(&id).is_none_or(|end| *end < self.tid)
    }
    pub fn lagg_till(&mut self, e: Varelse) { if let Some(&i) = self.ix.get(&e.id) { self.v[i] = e; } else { self.ix.insert(e.id, self.v.len()); self.spoken.remove(&e.id); self.v.push(e); } }
    pub fn ta_bort(&mut self, id: u64) -> Option<Varelse> {
        let i = self.ix.remove(&id)?;
        let e = self.v.swap_remove(i);
        if i < self.v.len() { self.ix.insert(self.v[i].id, i); }
        Some(e)
    }
    pub fn rum_av(&self, rum: u32) -> &Rum { if rum == 0 { &self.utom } else { self.rum.get(&rum).map_or(&self.utom, |r| &r.rum) } }
    pub fn nara_hinder(&self, l: Lager, p: Vec3) -> Vec<Hinder> {
        if self.hgrid.is_empty() { return vec![]; }
        let (_, _, x, z) = gk(l, p);
        let mut v = vec![];
        for i in -1..=1 { for j in -1..=1 { if let Some(h) = self.hgrid.get(&(l.0, l.1, x + i, z + j)) { v.extend_from_slice(h); } } }
        v
    }
    /// Run `f` with the surroundings of a place.
    pub fn med<R>(&self, rum: u32, p: Vec3, f: impl FnOnce(&Omgivning) -> R) -> R {
        let l = lager(rum, p);
        let mut extra = self.nara_hinder(l, p);
        if rum != 0 { extra.extend(self.rum.get(&rum).and_then(|r| r.mote).and_then(|m| m.hinder())); }
        let l = faltlager(rum, p);
        let falt = |x: i32, z: i32| self.falt.get(&(l.0, l.1, x, z)).map(|f| f.f);
        let borta = |id: u32| self.borta.contains_key(&id);
        f(&Omgivning { varld: &self.varld, rum: self.rum_av(rum), tid: self.tid, extra: &extra, falt: &falt, borta: &borta })
    }
    pub fn nara(&self, rum: u32, p: Vec3, r: f32, mut f: impl FnMut(&Syn)) {
        let l = lager(rum, p);
        let (a, b) = (gk(l, p - vec3(r, 0.0, r)), gk(l, p + vec3(r, 0.0, r)));
        for x in a.2..=b.2 { for z in a.3..=b.3 { if let Some(v) = self.grid.get(&(l.0, l.1, x, z)) { for &i in v { let s = &self.syn[i as usize]; if s.s.pos.distance_squared(p) < (r + 6.0) * (r + 6.0) { f(s); } } } } }
    }
    pub fn bygg_syn(&mut self) {
        self.syn.clear();
        for g in self.grid.values_mut() { g.clear(); }
        if self.tick % 300 == 0 { self.grid.clear(); }
        self.hgrid.clear();
        let tid = self.tid;
        self.spoken.retain(|_, s| tid - s.2 < 1.5);
        for e in &self.v { self.syn.push(Syn { s: e.spoke(), egen: true }); }
        for (s, _, _) in self.spoken.values() { self.syn.push(Syn { s: s.clone(), egen: false }); }
        for (i, s) in self.syn.iter().enumerate() {
            let k = gk(lager(s.s.rum, s.s.pos), s.s.pos);
            self.grid.entry(k).or_default().push(i as u32);
            if s.s.hp > 0.0 && let Some(h) = hinder_av(s.s.sort, s.s.pos, s.s.yaw) { self.hgrid.entry(k).or_default().push(h); }
        }
    }

    pub fn cellagare(&self, c: Cell) -> Option<u32> {
        self.agare.get(&crate::nod::agarfack(c)).copied()
    }

    /// A neighbouring node's copy is for looking. Only the owner may take
    /// the last splash. An instance always runs on a single node.
    fn ager_falt(&self, rum: u32, x: i32, z: i32) -> bool {
        if rum != 0 || self.agare.is_empty() { return true; }
        let p = vec3((x as f32 + 0.5) * RUTA, 0., (z as f32 + 0.5) * RUTA);
        self.cellagare(Cell::vid(0, p)) == Some(self.nod)
    }

    // ---- Ground ----
    pub fn satt_falt(&mut self, l: Faltlager, x: i32, z: i32, f: Option<(Falt, f32)>, av: Option<Part>) {
        match f { Some((f, t)) => { self.falt.insert((l.0, l.1, x, z), F { f, till: self.tid + t as f64, av }); } None => { self.falt.remove(&(l.0, l.1, x, z)); } }
        self.falt_nytt.push((l, x, z, f, av));
    }
    pub fn element_pa_mark(&mut self, rum: u32, p: Vec3, el: El, r: i32, av: Option<Part>, lakning: f32) -> Option<Spar> {
        let mut outcome = None;
        let l = faltlager(rum, p);
        let (cx, cz) = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
        for i in -r..=r { for j in -r..=r {
            if i * i + j * j > r * r + 1 { continue; }
            let (x, z) = (cx + i, cz + j);
            let q = vec3((x as f32 + 0.5) * RUTA, p.y, (z as f32 + 0.5) * RUTA);
            if l.1 == 2 && o_hojd(q).is_none() { continue; }
            let stored = self.falt.get(&(l.0, l.1, x, z)).map(|f| f.f);
            let at = if i == 0 && j == 0 { p } else { q };
            let (m, nu) = self.impact_surface(rum, at, stored, el);
            if let Some(ny) = nature::impact(rum, at, m, nu, el) {
                // Credit belongs to the player whose tool changed the surface.
                // Neither a passing wildfire nor steam from a hot spring counts.
                match (el, nu, ny) {
                    (El::Eld, None, Some((Falt::Eld, _))) => outcome = Some(Spar::Kindled),
                    (El::Vatten, Some(Falt::Eld), Some((Falt::Anga, _))) => outcome = Some(Spar::Quenched),
                    _ => {}
                }
                // Only a change of state inside the frame counts. A flask tipped
                // straight into a rain gauge cannot stand in for condensation.
                if l == (0, 0) {
                    let site = match (nu, ny) {
                        (Some(Falt::Blott | Falt::Eld), Some((Falt::Anga, _))) => Some(0),
                        (Some(Falt::Blott), Some((Falt::Is, _))) => Some(2),
                        (Some(Falt::Anga), Some((Falt::Blott, _))) => Some(3),
                        _ => None,
                    };
                    if let Some(i) = site && q.distance_squared(uppdrag::worksites()[i][2]) < 1. {
                        outcome = Some(Spar::Worksite(i as u8));
                    }
                }
                let ny = ny.map(|(f, t)| if f == Falt::Anga { (f, t * lakning) } else { (f, t) });
                self.satt_falt(l, x, z, ny, av);
            }
        } }
        outcome
    }
    fn falt_tick(&mut self) {
        let tid = self.tid;
        let mut ut = vec![]; let mut sprid = vec![];
        for (&k, f) in &self.falt { if f.till <= tid { ut.push((k, f.f, f.av)); } else if f.f == Falt::Eld && self.tick % 15 == 0 { sprid.push((k, f.av)); } }
        // The random stream must be used in the same order even if the process's
        // HashMap has another seed or the fields arrived in reverse network order.
        ut.sort_unstable_by_key(|(k, _, _)| *k);
        sprid.sort_unstable_by_key(|(k, _)| *k);
        for (k, f, av) in ut {
            let rest = match f {
                Falt::Eld => Some((Falt::Kol, 40.)),
                Falt::Anga => self.after_steam((k.0, k.1), k.2, k.3),
                _ => None,
            };
            self.satt_falt((k.0, k.1), k.2, k.3, rest, av);
        }
        // Fire spreads with the wind. The cap per process keeps a forest fire from eating every player's time.
        let manga = sprid.len() > 900;
        for (k, av) in sprid {
            let (px, pz) = ((k.2 as f32 + 0.5) * RUTA, (k.3 as f32 + 0.5) * RUTA);
            let p = vec3(px, match k.1 {
                1 => UNDER,
                2 => { let Some(y) = o_yta(px, pz) else { continue }; y },
                _ => 5.,
            }, pz);
            // A downpour interrupts combustion. Rain-soaked char supplies
            // neither a flaskful of water nor a free healing plume.
            if self.rain_suppresses(k.0, p) {
                self.satt_falt((k.0, k.1), k.2, k.3, Some((Falt::Kol, 40.)), av);
                continue;
            }
            // The spread budget never delays a rain front.
            if manga && self.slump.f() < 0.7 { continue; }
            let v = if k.0 == 0 { vind(p, tid) } else { Vec2::ZERO };
            let (dx, dz) = [(1, 0), (-1, 0), (0, 1), (0, -1)][self.slump.n(4)];
            let chans = 0.16 + 0.3 * v.dot(vec2(dx as f32, dz as f32)).max(-0.4);
            if self.slump.f() > chans { continue; }
            let (x, z) = (k.2 + dx, k.3 + dz);
            let q = vec3((x as f32 + 0.5) * RUTA, p.y, (z as f32 + 0.5) * RUTA);
            if k.1 == 2 && o_hojd(q).is_none() { continue; }
            if self.falt.contains_key(&(k.0, k.1, x, z)) { continue; }
            let (bed, film) = self.impact_surface(k.0, q, None, El::Eld);
            if let Some(Some(fire @ (Falt::Eld, _))) = paverka_mark(bed, film, El::Eld)
                && self.med(k.0, p, |o| ground::open_path(o, p, q)) {
                self.satt_falt((k.0, k.1), x, z, Some(fire), av);
            }
        }
        self.maintain_doors();
        if self.tick % 15 == 0 { self.regrow(); }
    }

    fn maintain_doors(&mut self) {
        let now = self.tid;
        let resource_tick = self.tick % 30 == 0;
        self.borta.retain(|&id, until| {
            if *until > now + 1. {
                return true;
            }
            let Some(lot) = wards::door(id) else {
                // Harvested resources retain their existing one-second cadence.
                return !resource_tick || *until > now;
            };
            // Check live bodies after movement and recent neighbour sightings.
            // Renewal is sent well before expiry, even across a cell handoff.
            let occupied = self.v.iter().any(|e| e.spelare() && e.rum == 0 && e.hp > 0.
                && lot.threshold(e.k.pos))
                || self.spoken.values().any(|(s, _, seen)| now - seen < 1.5
                    && s.sort == Sort::Spelare && s.rum == 0 && s.hp > 0. && lot.threshold(s.pos));
            if occupied {
                *until = now + 2.;
                self.borta_nytt.push((id, 2.));
            } else if *until <= now {
                // Each node owns its expiry. A zero is a local close notification,
                // never a command to cancel a newer opening on another node.
                self.borta_nytt.push((id, 0.));
                return false;
            }
            true
        });
    }

    // ---- One step ----
    pub fn steg(&mut self) {
        self.tick += 1;
        self.tid += DT as f64;
        self.bygg_syn();
        self.release_holds();
        self.unloading.clear();
        let mut v = std::mem::take(&mut self.v);
        for (i, e) in v.iter_mut().enumerate() {
            if e.sp.is_some() { self.spelarsteg(e); } else { self.mobsteg(e, i); }
        }
        self.v = v;
        self.puffsteg();
        for _ in 0..4 {
            let eff = std::mem::take(&mut self.eff);
            if eff.is_empty() { break; }
            for f in eff {
                if let Some(&i) = self.ix.get(&f.mal) { let mut v = std::mem::take(&mut self.v); self.traffa(&mut v[i], &f); self.v = v; }
                else if let Some(s) = self.spoken.get(&f.mal) { self.eff_ut.push((s.1, f)); }
            }
        }
        if !self.rum.is_empty() { self.motesteg(); }
        if self.tick % 5 == 0 { self.falt_tick(); }
        if self.tick % 15 == 0 { self.rumsteg(); }
        let doda: Vec<u64> = self.v.iter().filter(|e| e.sp.is_none() && (e.hp <= 0.0 && !e.sort.def().fast || e.liv <= 0.0)).map(|e| e.id).collect();
        for id in doda { self.ta_bort(id); }
        for e in std::mem::take(&mut self.nytt) {
            // An owner has one mount in the world. A new one relieves the last.
            if e.agare != 0 && e.sort.def().rid.is_some() {
                self.relieve(e.agare, e.sort);
                self.mounts.push((e.agare, e.sort));
            }
            self.lagg_till(e);
        }
    }

    fn handelse(&mut self, rum: u32, p: Vec3, id: u64, h: Hande) { self.hande.push((rum, p, id, h)); }

    // ---- Players and companions ----
    fn spelarsteg(&mut self, e: &mut Varelse) {
        let dt = DT;
        if e.sort == Sort::Foljare && self.tick % 3 == e.id % 3 { self.tank_medspelare(e); }
        let ind = e.ind;
        let mut s = e.sp.take().unwrap();
        let eg = s.eg();
        let (_, platser, maxork) = av_fron(s.mer.fron);
        s.kit.kapacitet = 2 + platser as u8;
        s.kit.vila = (s.kit.vila - dt).max(0.);
        let p = e.k.pos;
        let skada = e.st.ticka(dt);
        if skada > 0.0 && s.nere <= 0.0 { let kall = if s.svalka > 0.0 { 0.4 } else { 1.0 }; e.hp -= skada * kall; if e.hp <= 0.0 { e.hp = 0.0; self.fall(e, &mut s, None); } }
        e.strid = (e.strid - dt).max(0.0);
        for t in [&mut s.matt, &mut s.slagvila, &mut s.parera, &mut s.motslag, &mut s.varme, &mut s.svalka] { *t = (*t - dt).max(0.0); }
        let forra = s.forra; let ny = ind.knappar; s.forra = ny;
        let last = e.st.last() || s.nere > 0.0;
        if s.nere > 0.0 {
            s.nere -= dt; e.k.lage = Lage::Nere;
            if s.nere <= 0.0 { self.vakna(e, &mut s); }
        }
        // Speed and place
        if s.fast != 0 {
            let m = self.syn_av(s.fast).map(|m| (m.s.pos, m.s.sort, m.s.flaggor, m.s.hp, m.s.yaw));
            match m {
                Some((q, sort, f, hp, yaw)) if hp > 0.0 && !(sort == Sort::Urandan && f & flagga::STEL == 0) => {
                    let sits = if sort == Sort::Urandan { 9.5 } else { 2.6 };
                    let a = yaw + 3.14 + (e.id % 7) as f32 * 0.35 - 1.0;
                    e.k.pos = q + vec3(a.sin(), 0.0, a.cos()) * sort.def().r * 0.6 + Vec3::Y * sits; e.k.vel = Vec3::ZERO; e.k.lage = Lage::Mark;
                    if tryck(ny, forra, knapp::HOPP) { s.fast = 0; e.k.vel = vec3(0.0, 8.0, 0.0); e.k.lage = Lage::Luft; }
                }
                _ => { s.fast = 0; let a = e.id as f32; e.k.vel = vec3(a.sin() * 9.0, 9.0, a.cos() * 9.0); e.k.lage = Lage::Luft; }
            }
        } else {
            let mut j = JagLage { kropp: e.k, tamjer: s.tamjer, rider: s.rider.map(|r| r.0), strid: e.strid > 0.0, maxork, orkfaktor: 1.0, ..Default::default() };
            if s.ater > 0.0 { j.strid = true; }
            let fy = fysik(&j);
            let mut k = e.k;
            self.med(e.rum, p, |o| kropp::steg(&mut k, &fy, &ind, o, last, dt));
            e.k = k;
            if k.duns > 17.0 && s.rider.is_none() { let sk = (k.duns - 17.0) * 5.0; e.hp -= sk; self.handelse(e.rum, p, e.id, Hande::Traff { alias: 0, skada: sk as u16, vad: Handelse::Inget, kritisk: false }); if e.hp <= 0.0 && s.nere <= 0.0 { e.hp = 0.0; self.fall(e, &mut s, None); } }
        }
        e.yaw = if e.k.lage == Lage::Klattra { e.k.yaw } else if s.slagvila > 0.0 || ny & (knapp::PARERA | knapp::BRUKA) != 0 { ind.yaw } else { e.k.yaw };
        if let Some(m) = self.rum.get_mut(&e.rum).and_then(|r| r.mote.as_mut())
            && m.haller(e.id).is_some() && (last || ny & SLAPPER != 0 || !m.nar(e.id, e.k.pos)) {
            m.slapp(e.id);
        }
        // Offshore basins descend past the old shaft thresholds. Keep the
        // swimmer in the same sea even if the central shaft is open.
        if e.rum == 0 && !ar_under(e.k.pos.y) && e.k.pos.y < -45. {
            let at = vec2(e.k.pos.x,e.k.pos.z);
            if self.varld.gap_oppet.get() && at.length() <= GAP_R + 4. {
                let r = at.clamp_length_max(20.);
                e.k.pos = vec3(r.x, UNDER+120., r.y);
            } else if at.abs().max_element() > LOCAL_HALF {
                e.k.pos.y = surface_floor(at.x,at.y).max(-0.9);
                e.k.vel.y = 0.;
            } else if e.k.pos.y < -60. { e.k.pos = START; }
        }
        if e.rum == 0 && ar_under(e.k.pos.y) && e.k.lage == Lage::Klattra && vec2(p.x, p.z).length() < 30.0 && e.k.pos.y > UNDER + 200.0 { e.k.pos = vec3(40.0, 16.0, 0.0); }
        if e.rum == 0 {
            s.utepos = e.k.pos;
            if e.spelare() && e.hp > 0. && s.nere <= 0. && s.fast == 0
                && ar_under(e.k.pos.y) && e.k.lage == Lage::Mark && s.mer.valt
                && self.tick % 6 == e.id % 6
                && let Some(stop) = passages::refuge(e.k.pos)
                && s.refuge != Some(stop) {
                s.refuge = Some(stop);
                self.spara_nu.push(e.id);
            }
            if e.spelare() && e.hp > 0. && self.tick % 6 == e.id % 6 {
                // Send each established event once per session at most.
                let mut se = |spar| if !s.sedda.contains(&spar) {
                    s.sedda.push(spar);
                    self.op.push(Op::Minne { id: e.id, spar });
                };
                if e.k.lage == Lage::Mark && let Some(spar) = uppdrag::markbesok(e.k.pos) { se(spar); }
                if s.fast == 0 && let Some(spar) = uppdrag::waterline::visit(e.k.pos, e.k.lage) {
                    se(spar);
                }
                if ar_under(e.k.pos.y) && s.rider.is_none() {
                    let d = e.k.pos - inkwell::shoal();
                    if d.x*d.x + d.z*d.z <= 4.5*4.5 {
                        if e.k.lage == Lage::Sim && (-1.9..0.).contains(&d.y) {
                            se(uppdrag::SHOAL_SWIM);
                        } else if e.k.lage == Lage::Mark && (d.y - 0.12).abs() < 0.12 {
                            let cell = ((e.k.pos.x / RUTA).floor() as i32, (e.k.pos.z / RUTA).floor() as i32);
                            let layer = faltlager(e.rum, e.k.pos);
                            if self.falt.get(&(layer.0, layer.1, cell.0, cell.1)).is_some_and(|f| f.f == Falt::Is) {
                                se(uppdrag::SHOAL_ICE);
                            }
                        }
                    }
                }
                if e.k.lage == Lage::Glid && e.k.vel.y > 1. { se(Spar::Stig); }
                if e.k.lage == Lage::Klattra { se(Spar::Klattring); }
                if s.rider.is_some() { se(Spar::Ritt); }
                // Use displacement so pushing against a gate cannot count as a pass.
                if s.fast == 0 && s.rider.is_some() && e.k.lage == Lage::Mark
                    && let Some(spar) = uppdrag::saddle::visit(e.k.pos, (e.k.pos - p) / dt)
                {
                    se(spar);
                }
                if e.k.pos.distance_squared(karna::back::AXEL) < 32.*32.
                    && self.back.is_some_and(|b| b.slag > 0 && (0.0..0.65).contains(&(self.tid - b.tid_slag))) {
                    se(Spar::Slag);
                }
            }
            if e.spelare() && self.tick % 3 == e.id % 3 && e.k.pos.distance_squared(karna::back::AXEL) < 55. * 55. {
                self.beror.push(crate::ipc::Beroring::Hand(e.id, e.k.pos, e.ind.yaw, None));
            }
        }
        let hp = if e.sort == Sort::Foljare { 160. } else { av_fron(s.mer.fron).0 };
        e.maxhp = maxliv(e.rum, e.k.pos, hp);
        e.hp = e.hp.min(e.maxhp);
        // Darkness and light
        let mork_plats = if e.rum == 0 { ar_under(p.y) } else { self.rum.get(&e.rum).is_some_and(|r| MALLAR[r.mall].mork) };
        if (self.tick + e.id) % 10 == 0 {
            if mork_plats {
                let eld = s.kit.i_hand() == Some(El::Eld) && s.kit.har(El::Eld);
                let mut ljust = self.med(e.rum, p, |o| ljus(o, p, eld));
                if !ljust { self.nara(e.rum, p, 10.0, |x| if x.s.sort == Sort::Spelare || x.s.sort == Sort::Foljare { if x.s.flaggor & flagga::BRAND != 0 { ljust = true; } }); }
                s.morker = if ljust { (s.morker - 0.5).max(0.0) } else { (s.morker + 0.12).min(1.0) };
                if e.rum != 0 && s.morker >= 1.0 && e.hp > e.maxhp * 0.35 { e.hp -= 0.7; }
            } else { s.morker = (s.morker - 0.5).max(0.0); }
            self.faltverkan(e, &mut s, dt * 10.0);
            if !ar_under(e.k.pos.y) && e.strid <= 0.0 && s.nere <= 0.0 && e.hp > 0.0 && s.morker < 0.5 { e.hp = (e.hp + 0.7).min(e.maxhp); }
        }
        if last { s.slagkvar = 0.0; s.interrupt_meal(); if e.st.frusen > 0.0 { s.parera = 0.0; } e.sp = Some(s); return; }

        // Spend the food on the first bite. Healing requires both a completed
        // animation and a confirmed debit, in either order. A late reply
        // holds up only the next meal, never movement or other controls.
        if s.ater > 0.0 {
            let fore = s.ater; s.ater -= dt;
            if fore > TUGGA && s.ater <= TUGGA && e.spelare() {
                self.op.push(Op::At { id: e.id, sak: Sak(s.atersak) });
            }
            if s.ater <= 0.0 {
                s.ater = 0.;
                if e.sort == Sort::Foljare {
                    s.matt = MATT;
                    e.hp = (e.hp + 60.).min(e.maxhp);
                } else {
                    match std::mem::replace(&mut s.meal, Meal::Idle) {
                        Meal::Paid => matverkan(&mut e.hp, e.maxhp, &mut s),
                        Meal::Awaiting(op) => s.meal = Meal::Finished(op),
                        _ => {}
                    }
                }
            }
            if ny & (knapp::SLAG | knapp::BRUKA | knapp::RULLA) != 0 { s.interrupt_meal(); }
        } else if tryck(ny, forra, knapp::ATA) && s.matt <= 0.0 && s.meal == Meal::Idle {
            let val = if e.sort == Sort::Foljare { Some(Sak::Soppa) } else { [Sak::Soppa, Sak::Varmsoppa, Sak::Kallsoppa, Sak::Bar].into_iter().find(|m| s.mer.antal(*m) > 0) };
            if let Some(m) = val { s.ater = MATTID; s.atersak = m.0; }
        }
        // Hand grips exclude each other. The keys sent
        // can never state material, amount or where a hit takes place.
        let ledig = s.ater <= 0. && s.slagvila <= 0. && s.parera <= 0.
            && ny & (knapp::SLAG | knapp::PARERA | knapp::ANVAND) == 0
            && !matches!(e.k.lage, Lage::Klattra | Lage::Glid | Lage::Rulla);
        if ledig && !(e.rum == 0 && self.back.is_some_and(|b| b.bar_sten(e.id))) {
            let sikte = ind.sikte();
            let har = verktyg::kroppsbas(e.k.pos, s.rider.map(|r| r.0));
            if tryck(ny, forra, knapp::BYT) {
                s.kit.byt();
            } else if tryck(ny, forra, knapp::FYLL) {
                let r = self.med(e.rum, har, |o| hamta_material(o, har, sikte));
                if let Some((el, ruta)) = r
                    && ruta.is_none_or(|(x, z)| self.ager_falt(e.rum, x, z))
                    && s.kit.fyll(el, ruta.is_some()) {
                    if let Some((x, z)) = ruta {
                        let rest = (el == El::Eld).then_some((Falt::Kol, 40.));
                        self.satt_falt(faltlager(e.rum, har), x, z, rest, None);
                    }
                    if e.spelare() && matches!(el, El::Vatten | El::Eld) {
                        let spar = if el == El::Vatten { Spar::Vatten } else { Spar::Glod };
                        if !s.sedda.contains(&spar) {
                            s.sedda.push(spar);
                            self.op.push(Op::Minne { id: e.id, spar });
                        }
                    }
                    if e.spelare() && e.rum == 0 && e.hp > 0. && el == El::Vatten
                        && ruta.is_none() && matches!(e.k.lage, Lage::Mark | Lage::Sim)
                        && let Some(spar) = uppdrag::waterline::draw(har)
                        && !s.sedda.contains(&spar) {
                        s.sedda.push(spar);
                        self.op.push(Op::Minne { id: e.id, spar });
                    }
                    self.handelse(e.rum, har, e.id, Hande::Fyllde { alias: 0, el: Some(el) });
                }
            } else if tryck(ny, forra, knapp::BRUKA) && !quays::sheltered(e.rum, e.k.pos) {
                let spets = verktyg::grepp(har, sikte);
                let stopp = if s.fast != 0 { None } else {
                    self.med(e.rum, har, |o| forsta_stopp(o, har + Vec3::Y, spets))
                };
                let fran = stopp.unwrap_or(spets);
                let kontakt = stopp.and_then(|p| self.fast_mal(e.rum, p));
                if (stopp.is_none() || kontakt.is_some()) && let Some(el) = s.kit.bruka(eg.handlag) {
                    if s.fast != 0 {
                        let mut f = Effekt::ny(s.fast, e);
                        f.el = Some(el);
                        f.knut = true;
                        self.eff.push(f);
                    } else {
                        let (fart, kvar) = verktyg::bana(el, eg.rackvidd);
                        let vel = sikte * fart;
                        let kraft = eg.verkanskraft;
                        let nr = self.tick as u32;
                        self.handelse(e.rum, har, e.id, Hande::Puff { alias: 0, nr, fran, vel, el, kraft, kvar });
                        if let Some(id) = kontakt {
                            let mut f = Effekt::ny(id, e);
                            f.el = Some(el);
                            f.kraft = kraft;
                            self.eff.push(f);
                            self.handelse(e.rum, fran, e.id, Hande::Stopp { alias: 0, nr, pos: fran });
                        } else {
                            self.puffar.push(Puff { nr, rum: e.rum, pos: fran, vel, kvar,
                                el: Some(el), av: e.id, part: e.part(), sort: e.sort,
                                skada: 1.0, kraft, lakning: eg.lakning, fien: false });
                        }
                    }
                    e.strid = e.strid.max(1.0);
                }
            }
        }
        if tryck(ny, forra, knapp::PARERA) && s.parera <= 0.0 { s.parera = eg.parera; }
        // Strike: the third blow is heavy
        if tryck(ny, forra, knapp::SLAG) && s.slagvila <= 0.0 && s.ater <= 0.0 {
            let i = s.kombo as usize % 3;
            s.slagvila = SLAGTID[i]; s.slagkvar = 0.14; s.kombo = s.kombo.wrapping_add(1) % 3; s.slagidag = i as f32;
        }
        if s.slagvila <= 0.0 && ny & knapp::SLAG == 0 && s.kombo != 0 && self.tick % 40 == e.id % 40 { s.kombo = 0; }
        if s.slagkvar > 0.0 { s.slagkvar -= dt; if s.slagkvar <= 0.0 { self.slagtraff(e, &mut s, &eg, &ind); } }
        // The ram: a large animal at full speed is a heavy blow
        if let Some((sort, _)) = s.rider && let Some(r) = sort.def().rid {
            let fart = vec2(e.k.vel.x, e.k.vel.z).length();
            if r.ramm > 0.0 && fart > r.spring * 0.75 && self.tick % 10 == e.id % 10
                && !quays::sheltered(e.rum, e.k.pos) && !quays::sheltered(e.rum, p) {
                let mut m = vec![]; self.nara(e.rum, p, 4.0, |x| if x.s.id != e.id && x.s.pos.distance(p) < sort.def().r + x.s.sort.def().r + 1.0 { m.push(x.s.id); });
                for id in m { let mut f = Effekt::ny(id, e); f.skada = r.ramm; f.tyngd = 10.0; f.knuff = e.k.vel.normalize_or_zero() * 14.0 + Vec3::Y * 6.0; self.eff.push(f); }
            }
            // Wild animals throw you off when stamina runs out
            if !r.tam { s.ridork -= dt; if s.ridork <= 0.0 { self.kliv_av(e, &mut s, true); } }
            else if s.tamjer > 0.0 { self.first_ride(e, &mut s, sort, p); }
        }
        if tryck(ny, forra, knapp::ANVAND) { self.anvand(e, &mut s); }
        if s.lyft > 0.0 { s.lyft -= dt; }
        if tryck(ny, forra, knapp::VISSLA) && e.rum != 0 && e.spelare() { self.ge_order(e.rum, p, ind.yaw); }
        if tryck(ny, forra, knapp::VISSLA) && s.rider.is_none() && e.rum == 0 && e.strid <= 0.0 && !ar_under(p.y) && let Some(t) = s.mer.tam {
            let q = p + vec3(ind.yaw.cos() * 3.0, 0.5, -ind.yaw.sin() * 3.0);
            let mut m = Varelse::ny(self.nytt_id(), t, 0, q); m.agare = e.id; m.liv = 45.0; self.nytt.push(m);
        }
        e.sp = Some(s);
    }
    fn syn_av(&self, id: u64) -> Option<&Syn> { if let Some(&i) = self.ix.get(&id) { self.syn.get(i).filter(|s| s.s.id == id).or_else(|| self.syn.iter().find(|s| s.s.id == id)) } else { self.syn.iter().find(|s| s.s.id == id) } }
    pub fn zon(&self, rum: u32, p: Vec3) -> Zon { zon(rum, p) }

    fn faltverkan(&mut self, e: &mut Varelse, s: &mut Sp, dt: f32) {
        let p = e.k.pos;
        let (contact, lava) = self.exposure(e);
        if let Some(f) = contact {
            if f.f == Falt::Anga && s.nere <= 0.0 { e.hp = (e.hp + ANGA_LAKER * dt).min(e.maxhp); }
            if let Some(el) = falt_verkan(f.f) && s.nere <= 0.0 && !quays::sheltered(e.rum, p) {
                // Someone else's fire harms only those who may be harmed. Otherwise fire could become a way to torment beginners.
                let far = match (f.av, e.part()) { (Some(a), Some(b)) => a.id == b.id || el != El::Eld || far_skada(&a, &b, self.zon(e.rum, p), &self.par), (None, _) => el != El::Eld || self.zon(e.rum, p) != Zon::Fred, (Some(_), None) => el != El::Eld };
                if far { paverka(&KOTT, &mut e.st, el, true); }
            }
        }
        if lava && s.nere <= 0.0 { paverka(&KOTT, &mut e.st, El::Eld, true); e.hp -= 3.0; if e.hp <= 0.0 { e.hp = 0.0; self.fall(e, s, None); } }
    }

    fn slagtraff(&mut self, e: &mut Varelse, s: &mut Sp, eg: &Egenskaper, ind: &Indata) {
        let p = e.k.pos;
        if quays::sheltered(e.rum, p) { return; }
        let i = s.slagidag as usize;
        if s.fast != 0 { let mut f = Effekt::ny(s.fast, e); f.skada = SLAGSKADA[i] * eg.skada; f.tyngd = 2.0; f.knut = true; self.eff.push(f); return; }
        let fram = vec2(ind.yaw.sin(), ind.yaw.cos());
        let mut mal = vec![];
        self.nara(e.rum, p, 4.0, |x| {
            if x.s.id == e.id || x.s.hp <= 0.0 { return; }
            let d = vec2(x.s.pos.x - p.x, x.s.pos.z - p.z);
            let l = d.length() - x.s.sort.def().r;
            if l < 2.2 && (l < 0.4 || d.normalize_or_zero().dot(fram) > 0.35) && x.s.pos.y - p.y < 3.0 && p.y - x.s.pos.y < x.s.sort.def().h + 1.0 { mal.push((x.s.id, d.normalize_or_zero())); }
        });
        let mot = if s.motslag > 0.0 { s.motslag = 0.0; 2.2 } else { 1.0 };
        let luft = if !matches!(e.k.lage, Lage::Mark | Lage::Rulla) && e.k.vel.y < -3.0 { 1.5 } else { 1.0 };
        let traffade = !mal.is_empty();
        for (id, d) in mal { let mut f = Effekt::ny(id, e); f.skada = SLAGSKADA[i] * eg.skada * mot * luft; f.tyngd = if i == 2 || mot > 1.0 || luft > 1.0 { 2.0 } else { 1.0 }; f.knuff = vec3(d.x, 0.25, d.y) * if i == 2 { 7.0 } else { 2.0 }; self.eff.push(f); }
        // A full series against a reachable resource earns the material.
        if !traffade && e.rum == 0 && e.spelare() {
            let hand = verktyg::kroppsbas(p, s.rider.map(|r| r.0)) + Vec3::Y;
            let mut narmast: Option<(f32, Obj, Sak, Vec3)> = None;
            // The hand must reach a visible point on the correct level.
            // Five metres includes the 1.9 m reach plus the largest rock radius.
            self.varld.objekt_nara(hand, 5.0, |b| {
                if self.borta.contains_key(&b.id) { return; }
                let (Some(sak), Some(h)) = (b.ger(), b.hinder()) else { return };
                let (avst, ut) = h.avst(hand.x, hand.z);
                if (-ut).dot(fram) <= 0.2 { return; }
                // The lower 1.5 m of the legacy collider lies underground.
                let kant = hand.with_y(hand.y.clamp(b.pos.y, h.y1))
                    - vec3(ut.x, 0.0, ut.y) * avst.max(0.0);
                let d2 = hand.distance_squared(kant);
                if d2 < 1.9 * 1.9 && narmast.is_none_or(|q| d2 < q.0) {
                    narmast = Some((d2, *b, sak, kant));
                }
            });
            if self.strike_wood(e, s, hand, fram, narmast.as_ref().map_or(1.9 * 1.9, |n| n.0)) {
                return;
            }
            s.chopping = None;
            if let Some((_, b, sak, kant)) = narmast {
                if s.skord.0 != b.id { s.skord = (b.id, 0); }
                s.skord.1 += if i == 2 { 2 } else { 1 };
                self.handelse(e.rum, kant, 0, Hande::Small { pos: kant, vad: Handelse::Inget });
                if s.skord.1 >= 4 {
                    s.skord = (0, 0);
                    self.borta.insert(b.id, self.tid + 180.0); self.borta_nytt.push((b.id, 180.0));
                    let mut saker = vec![(sak, 2)];
                    if sak == Sak::Tra { saker.push((Sak::Bar, 1)); }
                    if sak == Sak::Sten && let Some(r) = region_vid(vec2(p.x, p.z)) { saker.push((VARA[r], 1)); }
                    self.op.push(Op::Fynd { till: e.id, saker, orsak: "skörd".into() });
                }
            }
        }
    }

    pub fn relieve(&mut self, owner: u64, sort: Sort) {
        let old: Vec<u64> = self.v.iter().filter(|o| o.agare == owner && o.sort == sort).map(|o| o.id).collect();
        for id in old { self.ta_bort(id); }
    }
    fn kliv_av(&mut self, e: &mut Varelse, s: &mut Sp, kastad: bool) {
        let Some((sort, hp)) = s.rider.take() else { return };
        s.tamjer = 0.0;
        let mut m = Varelse::ny(self.nytt_id(), sort, e.rum, e.k.pos + vec3(1.5, 0.2, 0.0));
        m.hp = hp; m.liv = if sort.def().lag == Lag::Kvav { 120.0 } else { 45.0 }; m.yaw = e.yaw;
        if kastad { m.mal = e.id; m.vakt = 10.0; m.vila = 2.5; e.k.vel = vec3(e.yaw.cos() * 7.0, 10.0, -e.yaw.sin() * 7.0); } else { m.agare = if s.mer.tam == Some(sort) { e.id } else { 0 }; e.k.vel.y = 6.0; }
        e.k.pos.y += 1.0; e.k.lage = Lage::Luft;
        self.nytt.push(m);
        e.sp = Some(Box::new(s.clone())); e.nystat(self.tid); e.sp = None;
    }

    /// The E key: the nearest thing that something can be done with.
    fn anvand(&mut self, e: &mut Varelse, s: &mut Sp) {
        let p = e.k.pos;
        if s.rider.is_some() { self.kliv_av(e, s, false); return; }
        if s.fast != 0 { return; }
        if e.on_foot(s) {
            if let Some(lot) = wards::door_at(p) {
                self.borta.insert(lot.id, self.tid + f64::from(DOOR_TIME));
                self.borta_nytt.push((lot.id, DOOR_TIME));
                return;
            }
            if wards::counter(p).is_some_and(|lot| lot.kind == 3) {
                if e.strid > 0. {
                    self.till.push((e.id, TillKlient::Nej("i_strid".into())));
                    return;
                }
                e.hp = e.maxhp;
                e.k.ork = av_fron(s.mer.fron).2;
                e.k.trott = 0.;
                self.till.push((e.id, TillKlient::Sag { nyckel: "stable_rest".into(), arg: vec![] }));
                return;
            }
        }
        if e.rum == 0 && e.spelare() {
            if let Some((_, mal)) = hiss(p) {
                if ar_under(mal.y) && !s.mer.valt {
                    self.till.push((e.id, TillKlient::Sag { nyckel: "g_valj_folk".into(), arg: vec![] }));
                    return;
                }
                if let Some((slot, _)) = passages::crossing(p) {
                    if !e.on_foot(s) { return; }
                    if ar_under(mal.y) {
                        if !self.saml.gap || self.saml.released & (1 << slot) == 0 {
                            let key = if self.saml.gap {"g_latched"} else {"g_four_leaves"};
                            self.till.push((e.id, TillKlient::Sag { nyckel: key.into(), arg: vec![] }));
                            return;
                        }
                    } else if s.mer.valt && self.saml.release(self.saml.cykel, slot) {
                        // Only the server can witness an ascent. The owner rejects
                        // delayed operations from the previous world cycle.
                        self.op.push(Op::Unbolt {cycle:self.saml.cykel, slot:slot as u8});
                    }
                }
                s.refuge = passages::refuge(mal);
                let mal = self.unload_at(e.id, mal);
                // The grip exists only at this station. A held E or
                // a delayed packet must not set off another ride.
                e.k = Kropp { pos: mal, ork: e.k.ork, yaw: e.k.yaw, trott: e.k.trott, ..Default::default() };
                s.utepos = mal;
                self.spara_nu.push(e.id);
                return;
            }
            if let Some(b) = self.back && let Some(grepp) = b.grepp(e.id, p) {
                self.beror.push(crate::ipc::Beroring::Hand(e.id, p, e.ind.yaw, Some(grepp)));
                return;
            }
        }
        let mut bast: Option<(f32, u64, Sort, bool, u16)> = None;
        self.nara(e.rum, p, 9.0, |x| {
            if x.s.id == e.id { return; }
            let d = x.s.pos.distance(p) - x.s.sort.def().r;
            let nere = x.s.flaggor >> bitar::LAGE & 7 == Lage::Nere as u16;
            let ok = match x.s.sort { Sort::Kista | Sort::Fro => d < 2.0 && x.s.hp > 0.0, Sort::Ledare | Sort::Folk => d < 2.6, Sort::Urandan => d < 3.6 && x.s.flaggor & flagga::STEL != 0, Sort::Spelare | Sort::Foljare => d < 2.4 && (nere || x.s.stat.rider.is_some_and(|r| r.def().rid.is_some_and(|r| r.platser > 1))), q => d < 2.8 && q.def().rid.is_some() && x.s.hp > 0.0 };
            if ok && bast.is_none_or(|b| if nere == b.3 { d < b.0 } else { nere }) { bast = Some((d, x.s.id, x.s.sort, nere, x.s.flaggor)); }
        });
        if e.on_foot(s) && !bast.is_some_and(|b| b.3)
            && let Some(site) = rescue::readable(p, |a, b| self.med(e.rum, p, |o| o.fri_sikt(a, b))) {
            if !s.sedda.contains(&site.event) {
                s.sedda.push(site.event);
                self.op.push(Op::Minne { id: e.id, spar: site.event });
            }
            self.till.push((e.id, TillKlient::Tal { vem: site.name.into(), nyckel: site.key.into() }));
            return;
        }
        if !bast.is_some_and(|b| b.3) && e.ind.knappar & SLAPPER == 0
            && let Some(m) = self.rum.get_mut(&e.rum).and_then(|r| r.mote.as_mut())
            && let Some(g) = m.grepp(e.id, p) {
            m.anvand(e.id, p, g);
            return;
        }
        let Some((_, id, sort, nere, _)) = bast else { return };
        // Open the conversation on the player's node, even when the worker
        // belongs to the neighbouring cell. Acceptance rechecks both bodies.
        if sort == Sort::Folk && e.rum == 0 && let Some(i) = crate::innehall::islands::worker(id) {
            let vem = karna::island_life::island_story(i).worker.into();
            self.till.push((e.id, TillKlient::Tal { vem, nyckel: format!("island_{i}") }));
            return;
        }
        // The nearest worker may belong to a neighbouring cell. A witness
        // speaks only to the visitor, without adding anything to the journal.
        if sort == Sort::Folk && e.rum == 0
            && let Some((vem, key)) = crate::innehall::casting_voice(id, self.saml.klapp) {
            self.till.push((e.id, TillKlient::Tal { vem, nyckel: key.into() }));
            return;
        }
        match sort {
            Sort::Urandan => { s.fast = id; }
            Sort::Spelare | Sort::Foljare if nere => { let mut f = Effekt::ny(id, e); f.lyft = true; self.eff.push(f); }
            Sort::Spelare | Sort::Foljare => { s.fast = id; }
            Sort::Kista => self.oppna_kista(e, id),
            Sort::Fro => { let nr = self.ix.get(&id).map(|&i| i); let _ = nr; let mut f = Effekt::ny(id, e); f.lyft = true; self.eff.push(f); }
            Sort::Ledare | Sort::Folk => { let mut f = Effekt::ny(id, e); f.lyft = true; self.eff.push(f); }
            _ => {
                if sort.def().rid.is_some_and(|r| r.tam) && (e.st.last() || s.nere > 0. || s.slagvila > 0.) {
                    self.ride_note(e.id, "ride_contact", vec![]);
                    return;
                }
                // The animal changes places with the rider. If another process owns it, that process must agree first.
                let mut f = Effekt::ny(id, e); f.lyft = true; f.kraft = 2.0; self.eff.push(f);
            }
        }
    }
    fn oppna_kista(&mut self, e: &Varelse, id: u64) {
        let Some(r) = self.rum.get(&e.rum) else { return };
        if r.klar { return; }
        let (mall, avd) = (r.mall, self.ix.get(&id).and_then(|_| self.syn_av(id)).map(|_| ()));
        if avd.is_none() { return; }
        let kvar = self.syn.iter().any(|x| x.s.rum == e.rum && x.s.hp > 0.0 && (x.s.stat.lag == Lag::Kvav && (x.s.sort != Sort::Skuggvakt || !x.s.stat.namn.is_empty()) || x.s.sort.knut()));
        if kvar { self.till.push((e.id, TillKlient::Sag { nyckel: "kista_last".into(), arg: vec![] })); return; }
        if r.mote.is_some_and(|m| !m.klar) {
            self.till.push((e.id, TillKlient::Sag { nyckel: "kista_vagn".into(), arg: vec![] }));
            return;
        }
        let spelare: Vec<u64> = self.syn.iter().filter(|x| x.s.rum == e.rum && x.s.sort == Sort::Spelare).map(|x| x.s.id).collect();
        let klapp = r.mote.and_then(|m| match m.vad {
            karna::mote::Vad::Vagn(v) => Some(!v.kilad),
            _ => None,
        });
        self.rum.get_mut(&e.rum).unwrap().klar = true;
        self.op.push(Op::Klarat { mall: mall as u8, spelare, klapp });
        let mut f = Effekt::ny(id, e); f.skada = 1e9; f.knut = true; self.eff.push(f);
    }

    fn fall(&mut self, e: &mut Varelse, s: &mut Sp, av: Option<(u64, Option<Part>)>) {
        if s.nere > 0.0 { return; }
        if s.rider.is_some() { self.kliv_av(e, s, false); }
        let z = self.zon(e.rum, e.k.pos);
        s.nere = if e.rum == 0 { 12.0 } else { 14.0 }; s.fast = 0; s.ater = 0.0; s.meal = Meal::Idle;
        e.hp = 0.0; e.st = Default::default(); e.k.lage = Lage::Nere;
        self.handelse(e.rum, e.k.pos, e.id, Hande::Dog { alias: 0 });
        if e.spelare() {
            let av = av.and_then(|(id, p)| p.map(|_| id));
            if let Some(a) = av && s.mer.duell == a { s.nere = 1.5; }
            self.op.push(Op::Dod { offer: e.id, av, zon: z as u8 });
        }
    }
    pub fn vakna(&mut self, e: &mut Varelse, s: &mut Sp) {
        s.nere = 0.0; e.hp = e.maxhp * 0.6; e.st = Default::default(); s.kit = Faltkit { kapacitet: s.kit.kapacitet, ..Default::default() }; e.k.vel = Vec3::ZERO; e.k.lage = Lage::Mark; e.k.ork = 100.0;
        if s.mer.duell != 0 { return; }
        if let Some(r) = self.rum.get(&e.rum) && let Rum::Instans(i) = &r.rum {
            let start = r.sista_eld.map_or(i.start, |n| r.eldar[n].pos);
            e.k.pos = start + vec3((e.id % 3) as f32 - 1.0, 0.1, 0.0);
            return;
        }
        let p = e.k.pos;
        if p.y > 125.0 || (!s.mer.valt && (e.rum != 0 || ar_under(p.y))) {
            e.k.pos = START;
            return;
        }
        if ar_under(p.y) {
            let here = vec2(p.x, p.z);
            let lane = deep_yard(here).map_or(here, |site| vec2(site.landmark.x, site.landmark.z));
            let home = if here.distance(NEDRE) < VALV_R { hissar()[1].1 }
                else if let Some(stop) = s.refuge { stop }
                // Keep travellers on the same excursion even if they fell
                // beyond the safe pressure ring. A nearby work yard is part
                // of that route. Death must not buy a trip to Old Survey.
                else if let Some((lift, _)) = regional_lifts().iter().zip(deep_sites()).find(|(lift, site)| {
                    const YARD_RADIUS: f32 = 64.;
                    let a = vec2(lift.bottom.x, lift.bottom.z);
                    let route = vec2(site.landmark.x, site.landmark.z) - a;
                    let q = lane - a;
                    let along = (q.dot(route) / route.length_squared()).clamp(0., 1.);
                    (q - route * along).length_squared() <= YARD_RADIUS.powi(2)
                }) {
                    lift.bottom
                } else if here.length() <= HEM_R {
                    vec3(0., hojd_under(0., 0.), 0.)
                } else {
                    // Legacy saves lack a visited station. Rescue in place on
                    // the sampled floor. Never grant a new exit or cross a wall.
                    vec3(p.x, under_floor(p.x,p.z), p.z)
                };
            e.k.pos = self.unload_at(e.id, home);
            s.utepos = e.k.pos;
            self.spara_nu.push(e.id);
            return;
        }
        let q = vec2(p.x, p.z);
        // Only pledged fighters have a field camp behind their own lines.
        if s.mer.valt && self.zon(e.rum, p) == Zon::Krig {
            let hem = (by(s.mer.folk as usize % 4) - q).normalize_or_zero();
            let sida = vec2(-hem.y, hem.x) * ((e.id % 9) as f32 - 4.0) * 1.5;
            for d in [60.0, 75.0, 45.0, 90.0] { let m = q + hem * d + sida; let h = hojd(m.x, m.y); if h > 0.3 { e.k.pos = vec3(m.x, h + 0.3, m.y); return; } }
        }
        // Leth and the home villages protect their squares. Before a pledge
        // every village can offer shelter, regardless of the character's origin.
        let mut shelter = LA;
        for i in 0..REGION.len() {
            if s.mer.valt && i != s.mer.folk as usize % REGION.len() { continue; }
            if q.distance(by(i)) < q.distance(shelter) { shelter = by(i); }
        }
        let m = shelter + vec2(5.0, 6.0);
        e.k.pos = vec3(m.x, hojd(m.x, m.y) + 0.3, m.y);
    }

    fn tank_medspelare(&mut self, e: &mut Varelse) {
        let p = e.k.pos;
        let zon = self.zon(e.rum, p);
        let mut sedda = vec![]; let mut ledare: Option<(f32, u64)> = None;
        self.nara(e.rum, p, 140.0, |x| {
            if x.s.id == e.id { return; }
            if x.s.sort == Sort::Spelare { let d = x.s.pos.distance(p); if ledare.is_none_or(|l| d < l.0) { ledare = Some((d, x.s.id)); } }
            let van = matches!(x.s.stat.lag, Lag::Folk(_));
            let fiende = matches!(x.s.stat.lag, Lag::Kvav) || (van && fiender(e.stat.lag, e.stat.part.as_ref(), x.s.stat.lag, x.s.stat.part.as_ref(), zon, &self.par));
            sedda.push(Sedd { id: x.s.id, sort: x.s.sort, fiende, van: van && !fiende, r: Rorelse { alias: 0, pos: x.s.pos, yaw: x.s.yaw, hp: x.s.hp, flaggor: x.s.flaggor, fas: x.s.fas } });
        });
        let j = e.jaglage();
        let roll = e.sp.as_ref().unwrap().roll;
        let mut t = self.tankar.remove(&e.id).unwrap_or_else(|| Tanke::ny(roll, e.id));
        let (mote, order) = self.rum.get(&e.rum).map_or((None, None), |r| (r.mote, r.order.get(&e.id).copied()));
        t.mal = match (order, ledare) {
            (_, None) => Mal::Vila,
            (Some(Order::Hall(k)), _) => Mal::Grepp(k),
            (Some(Order::Fanga), Some(l)) => Mal::Fanga(l.1),
            (Some(Order::Slapp), Some(l)) => Mal::Slapp(l.1),
            (None, Some(l)) => Mal::Folj(l.1),
        };
        e.ind = self.med(e.rum, p, |o| t.tank(&Sinnen { id: e.id, mote: mote.as_ref(), jag: &j, sedda: &sedda, o }, DT * 3.0));
        self.tankar.insert(e.id, t);
    }

    // ---- Everyone else ----
    fn mobsteg(&mut self, e: &mut Varelse, ordning: usize) {
        let dt = DT;
        let d = e.sort.def();
        e.liv -= dt;
        if e.hp <= 0.0 { return; }
        let brand = e.st.ticka(dt);
        if brand > 0.0 { e.hp -= if d.fast { brand * 1.6 } else { brand }; if e.hp <= 0.0 { if self.knaboj(e) { return; } let av = e.bidrag.last().map(|b| b.0); self.dog(e, av); return; } }
        if e.sparr_st != Tillstand::default() { e.sparr_st.ticka(dt); }
        e.vila = (e.vila - dt).max(0.0); e.vakt = (e.vakt - dt).max(0.0); e.strid = (e.strid - dt).max(0.0);
        if e.oppen > 0.0 {
            e.oppen -= dt;
            if e.oppen <= 0.0 { if e.sort == Sort::Urandan { e.hp = e.hp.max(e.maxhp * 0.45); } else if e.sort.boss() { e.sparr = Some(bossparr(e.sort)); e.sparr_st = Default::default(); } else if let Some(b) = self.own_shield(e) { e.sparr = Some(b); e.sparr_st = Default::default(); } }
        }
        // A party that retreats finds the leader whole again.
        if e.strid <= 0. && e.hp < e.maxhp && self.own_shield(e).is_some() { e.hp = (e.hp + e.maxhp * 0.04 * dt).min(e.maxhp); }
        if d.fast && d.hjarna != Hjarna::Skjuter { if (self.tick + e.id) % 15 == 0 && d.material.bransle > 0.0 { self.mark_mot_ting(e); } return; }
        let kna = e.sort == Sort::Urandan && e.oppen > 0.0;
        if !e.st.last() && !kna {
            if !self.break_pursuit(e) && (self.tick + ordning as u64) % 3 == 0 { self.tank_mob(e); }
            if let Some((a, kvar)) = e.attack {
                e.ind.dir = Vec2::ZERO;
                let k = kvar - dt;
                if k > 0.0 { e.attack = Some((a, k)); } else { e.attack = None; let att = &d.attacker[a as usize]; e.vila = att.vila * 0.55; self.anfall(e, att); }
            }
        } else { e.ind = Indata::default(); if e.st.frusen > 0.0 { e.attack = None; } }
        if (self.tick + e.id) % 10 == 0 { self.falt_mot_mob(e); }
        if d.fast { return; }
        let trog = if e.st.kyla > 0.0 { 0.55 } else { 1.0 };
        let fy = Fysik { r: d.r.min(2.4), h: d.h, ga: d.fart * trog, spring: d.fart * 1.4 * trog, hopp: 8.0, simmar: d.rid.is_some_and(|r| r.simmar), glider: false, klattrar: false, maxork: 100.0, i_strid: false, orkfaktor: 0.0, rider: true };
        let mut k = e.k; let mut ind = e.ind; let last = e.st.last() || kna;
        // A handler can check a fleeing animal, but cannot root it in place.
        if self.holds.contains_key(&e.id) { ind.dir *= 0.22; }
        // A creature that stands still on level ground need not be computed each step
        if ind.dir == Vec2::ZERO && k.vel.length_squared() < 0.01 && k.lage == Lage::Mark && (self.tick + e.id) % 15 != 0 { return; }
        let fore = k.pos;
        self.med(e.rum, k.pos, |o| kropp::steg(&mut k, &fy, &ind, o, last, dt));
        // The slow first step after a grazing stop is not a blocked path.
        if ind.dir != Vec2::ZERO && k.pos.distance(fore) < dt * 0.6 && (self.tick + e.id) % 12 == 0
            && !firebox::lone(e.id) && !crate::innehall::islands::on_round(e) { e.ind.knappar ^= knapp::HOPP; }
        e.k = k;
        if ind.dir != Vec2::ZERO && e.attack.is_none() { e.yaw = k.yaw; }
        if k.pos.y < -80.0 && !ar_under(k.pos.y) { e.k.pos = e.hem; }
    }
    fn mark_mot_ting(&mut self, e: &mut Varelse) {
        let p = e.k.pos; let l = faltlager(e.rum, p);
        let (cx, cz) = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
        if e.st.brand > 0. { return; }
        for i in -1..=1 { for j in -1..=1 {
            let (x, z) = (cx + i, cz + j);
            let Some(f) = self.falt.get(&(l.0, l.1, x, z)).copied() else { continue; };
            if f.f != Falt::Eld { continue; }
            // A vine can be the first obstruction. A wall in front of it
            // catches the heat even when both share a neighbouring cell.
            let from = vec3((x as f32 + 0.5) * RUTA, p.y, (z as f32 + 0.5) * RUTA);
            if l.1 == 2 && o_hojd(from).is_none() { continue; }
            let clear = self.med(e.rum, from, |o| {
                let y = o.mark(from);
                (y - p.y).abs() <= RUTA && forsta_stopp(o, from.with_y(y + 0.35), p + Vec3::Y * 0.35)
                    .is_none_or(|hit| self.fast_mal(e.rum, hit) == Some(e.id))
            });
            if !clear { continue; }
            self.eff.push(Effekt { mal: e.id, av: f.av.map_or(0, |a| a.id), part: f.av, sort: Sort::Spelare, skada: 0.0, tyngd: 1.0, el: Some(El::Eld), knuff: Vec3::ZERO, kraft: 1.0, knut: false, hopp: 0, lyft: false }); return;
        } }
    }
    fn falt_mot_mob(&mut self, e: &mut Varelse) {
        let (contact, lava) = self.exposure(e);
        if let Some(f) = contact {
            if f.f == Falt::Anga { e.hp = (e.hp + ANGA_LAKER * (10. * DT)).min(e.maxhp); }
            if let Some(el) = falt_verkan(f.f) {
                self.eff.push(Effekt { mal: e.id, av: f.av.map_or(0, |a| a.id), part: f.av, sort: Sort::Spelare, skada: 0.0, tyngd: 0.0, el: Some(el), knuff: Vec3::ZERO, kraft: 0.0, knut: false, hopp: 9, lyft: false });
            }
        }
        if lava {
            // Use the ordinary damage path for resistances, deaths and
            // knockout rules. No traveller earns credit for standing nearby.
            self.eff.push(Effekt { mal: e.id, av: 0, part: None, sort: Sort::Spelare,
                skada: 0., tyngd: 0., el: Some(El::Eld), knuff: Vec3::ZERO,
                kraft: 0., knut: false, hopp: 9, lyft: false });
        }
    }

    /// Surveyed scouts keep pursuing a known opponent. Each new traveller
    /// has to give themselves away, even if a companion started the fight.
    pub(crate) fn scout_notices(&self, scout: &Varelse, visitor: &Spoke) -> bool {
        if quays::sheltered(visitor.rum, visitor.pos) { return false; }
        if scout.mal == visitor.id || !matches!(visitor.sort, Sort::Spelare | Sort::Foljare) {
            return true;
        }
        let p = scout.k.pos;
        let delta = vec2(visitor.pos.x - p.x, visitor.pos.z - p.z);
        // A quiet walker can pass behind the patrol, but not within reach.
        // Swimming and gliding have their own quiet mount approaches.
        if visitor.quiet && riding::posture(visitor) == Lage::Mark
            && delta.length_squared() > 3.5 * 3.5
            && delta.dot(vec2(scout.yaw.sin(), scout.yaw.cos())) < 0.
        {
            return false;
        }
        self.med(scout.rum, p, |o| o.fri_sikt(p + Vec3::Y * 1.6, visitor.pos + Vec3::Y * 1.2))
    }

    fn tank_mob(&mut self, e: &mut Varelse) {
        let routed = crate::innehall::islands::steer(self, e);
        if self.read_approach(e, routed) || routed { return; }
        let d = e.sort.def();
        let p = e.k.pos;
        let hem = vec2(e.hem.x - p.x, e.hem.z - p.z);
        e.ind.knappar &= knapp::HOPP;
        if e.vagn() { self.vagn_tanke(e); return; }
        let z = self.zon(e.rum, p);
        // Who is worth caring about?
        let mut mal: Option<(f32, Vec3, u64)> = None;
        let mut larm = false;
        if !matches!(d.hjarna, Hjarna::Ingen) {
            let syn = if e.vakt > 0.0 { d.syn * 1.8 } else { d.syn };
            let scout = d.lag == Lag::Kvav && crate::innehall::islands::on_round(e);
            let mut kand = vec![];
            self.nara(e.rum, p, syn, |x| {
                if x.s.id == e.id || x.s.hp <= 0.0 || x.s.sort.def().fast { return; }
                let dd = x.s.pos.distance(p);
                if dd > syn || quays::sheltered(x.s.rum, x.s.pos) { return; }
                if firebox::lone(e.id) && !firebox::in_range(e, x.s.pos) { return; }
                let ok = match (e.stat.lag, x.s.stat.lag) {
                    (Lag::Kvav, Lag::Folk(_)) => x.s.sort != Sort::Ledare
                        && (!scout || self.scout_notices(e, &x.s)),
                    (Lag::Folk(_), Lag::Kvav) => d.hjarna == Hjarna::Jagar,
                    (Lag::Folk(_), Lag::Folk(_)) => d.hjarna == Hjarna::Jagar && fiender(e.stat.lag, e.stat.part.as_ref(), x.s.stat.lag, x.s.stat.part.as_ref(), if z == Zon::Fred { Zon::Ytan } else { z }, &self.par),
                    (Lag::Vild, Lag::Folk(_)) => true,
                    (Lag::Ting, Lag::Kvav) => true,
                    (Lag::Ting, Lag::Folk(_)) => x.s.stat.part.is_some_and(|q| q.klan != 0 && self.baser.iter().any(|b| b.klan == e.stat.klanid && b.skydd.sarbar(q.klan, self.tid))),
                    _ => false,
                };
                if ok { kand.push((dd / x.s.blick.max(0.01) - if x.s.id == e.mal { 3.0 } else { 0.0 }, x.s.pos, x.s.id, x.s.sort)); }
            });
            kand.sort_by(|a, b| a.0.total_cmp(&b.0));
            match d.hjarna {
                Hjarna::Smygvakt => {
                    let fram = vec2(e.yaw.sin(), e.yaw.cos());
                    for (_, q, id, _) in &kand {
                        let v = vec2(q.x - p.x, q.z - p.z);
                        let ser = e.vakt > 6.0 || v.length() < 2.0 || (v.length() < d.syn && v.normalize_or_zero().dot(fram) > 0.6);
                        if ser && self.med(e.rum, p, |o| o.fri_sikt(p + Vec3::Y * 1.6, *q + Vec3::Y * 1.2)) { mal = Some((v.length(), *q, *id)); if e.vakt <= 6.0 { larm = true; } break; }
                    }
                }
                Hjarna::Trog => { if e.mal != 0 && e.vakt > 0.0 { mal = kand.iter().find(|k| k.2 == e.mal).map(|k| (k.1.distance(p), k.1, k.2)); } }
                Hjarna::Skygg => {
                    // Flee from the fire and from whoever is fighting
                    // A grazer can hear a runner. A quiet traveller on foot
                    // can close the gap, unless someone else startles it.
                    if d.lag == Lag::Vild && let Some(k) = kand.iter().find(|k| {
                        e.vakt > 0. || k.0 < 5. && e.agare == 0
                            && self.syn_av(k.2).is_some_and(|x| !x.s.quiet)
                            && self.med(e.rum, p, |o| o.fri_sikt(p + Vec3::Y, k.1 + Vec3::Y))
                    }) {
                        e.ind.dir = vec2(p.x - k.1.x, p.z - k.1.z).normalize_or(Vec2::X);
                        if e.vakt > 0. { e.ind.knappar |= knapp::SPRING; }
                        if hem.length() > 60. { e.hem = p; }
                        return;
                    }
                }
                _ => { mal = kand.first().map(|k| (k.1.distance(p), k.1, k.2)); }
            }
        }
        if firebox::lone(e.id) && firebox::watch(self, e, mal.is_some()) { return; }
        if e.st.brand > 0.0 && d.hjarna == Hjarna::Skygg { e.vakt = 4.0; }
        if larm { e.vakt = 14.0; let (_, q, id) = mal.unwrap(); let mut v = vec![]; self.nara(e.rum, p, 26.0, |x| if x.s.sort == Sort::Skuggvakt { v.push(x.s.id); }); for m in v { let mut f = Effekt::ny(m, e); f.hopp = 8; f.knuff = q; f.kraft = -1.0; self.eff.push(f); } self.till.push((id, TillKlient::Sag { nyckel: "upptackt".into(), arg: vec![] })); }
        // Far from home: turn back
        let koppel = if e.rum != 0 { 1e9 } else { 48.0 };
        if hem.length() > koppel { e.mal = 0; e.vakt = 0.0; e.ind.dir = hem.normalize(); e.hp = (e.hp + e.maxhp * 0.02).min(e.maxhp); if hem.length() > 90.0 { e.k.pos = e.hem; } return; }
        let Some((avst, q, id)) = mal else {
            e.mal = 0;
            if e.vakt > 0.0 && d.hjarna == Hjarna::Smygvakt && e.sista.distance(p) > 1.5 { let v = self.mot(e, e.sista); e.ind.dir = v * 0.6; return; }
            // Wander a little
            if e.sort != Sort::Ledare && !d.fast && !e.sort.boss() {
                if self.slump.f() < 0.025 {
                    e.sista = e.hem + vec3(self.slump.mellan(-7.0, 7.0), 0.0, self.slump.mellan(-7.0, 7.0));
                    // Keep the fire lane and tool benches clear of casual foot traffic.
                    // A wandering resident can otherwise take the splash meant for a tray.
                    if e.sort == Sort::Folk && e.rum == 0 {
                        for [_, _, tray] in *uppdrag::worksites() {
                            if e.hem.distance_squared(tray) > 18. * 18. { continue; }
                            let sign = (e.hem.x - tray.x).signum();
                            if sign * (e.hem.x - tray.x) > 2.4 && sign * (e.sista.x - tray.x) < 3.2 {
                                e.sista.x = tray.x + sign * 3.2;
                            }
                        }
                    }
                }
                let v = vec2(e.sista.x - p.x, e.sista.z - p.z);
                e.ind.dir = if v.length() > 1.5 && d.hjarna != Hjarna::Skjuter { if e.rum != 0 { self.mot(e, e.sista) * 0.35 } else { v.normalize() * 0.35 } } else { Vec2::ZERO };
            } else { e.ind.dir = Vec2::ZERO; if e.sort.boss() && hem.length() > 3.0 { e.ind.dir = self.mot(e, e.hem); } if e.sort.boss() && e.strid <= 0.0 { e.hp = (e.hp + e.maxhp * 0.01).min(e.maxhp); } }
            return;
        };
        e.mal = id; e.strid = 6.0;
        let v = vec2(q.x - p.x, q.z - p.z);
        if e.attack.is_none() { e.yaw = v.x.atan2(v.y); }
        let kant = avst - d.r;
        if e.vila <= 0.0 && e.attack.is_none() {
            let n = d.attacker.len();
            if n > 0 {
                let i = (self.slump.n(n) + 0) % n;
                for a in [i, (i + 1) % n] {
                    let att = &d.attacker[a];
                    if kant < att.rack && (!matches!(att.form, Form::Skott { .. } | Form::Strale { .. }) || self.med(e.rum, p, |o| o.fri_sikt(p + Vec3::Y * d.h * 0.8, q + Vec3::Y * 1.2))) {
                        e.attack = Some((a as u8, att.sikta)); e.yaw = v.x.atan2(v.y); e.ind.dir = Vec2::ZERO; return;
                    }
                }
            }
        }
        let onskat = match d.hjarna { Hjarna::Skjuter if !d.fast => 9.0, _ => d.r * 0.2 + 1.2 };
        e.ind.dir = if d.fast || d.fart == 0.0 { Vec2::ZERO } else if d.hjarna == Hjarna::Skjuter && kant < 5.0 { -v.normalize_or_zero() } else if kant > onskat { self.mot(e, q) } else { Vec2::ZERO };
        // Spread out: no heap of enemies on the same point
        if e.ind.dir != Vec2::ZERO { let mut bort = Vec2::ZERO; self.nara(e.rum, p, 2.0, |x| if x.s.id != e.id && x.s.stat.lag == e.stat.lag { let w = vec2(p.x - x.s.pos.x, p.z - x.s.pos.z); if w.length() < d.r + x.s.sort.def().r { bort += w.normalize_or(Vec2::X); } }); e.ind.dir = (e.ind.dir + bort * 0.7).normalize_or_zero(); }
    }
    fn mot(&self, e: &Varelse, q: Vec3) -> Vec2 {
        let p = e.k.pos;
        if let Rum::Instans(i) = self.rum_av(e.rum) && p.distance(q) > 2.5 && !self.med(e.rum, p, |o| o.fri_sikt(p + Vec3::Y * 0.6, q + Vec3::Y * 0.8)) {
            let last: Vec<(i32, i32)> = self.syn.iter().filter(|x| x.s.rum == e.rum && matches!(x.s.sort, Sort::Dorr | Sort::Ranka) && x.s.hp > 0.0).map(|x| i.vid(x.s.pos.x, x.s.pos.z)).collect();
            return match i.vag(p, q, self.tid, |a, b| last.contains(&(a, b))) { Some(v) if v.len() > 1 => { let w = if v[0].distance(vec2(p.x, p.z)) < 0.8 { v[1] } else { v[0] }; (w - vec2(p.x, p.z)).normalize_or_zero() } Some(_) => vec2(q.x - p.x, q.z - p.z).normalize_or_zero(), None => Vec2::ZERO };
        }
        vec2(q.x - p.x, q.z - p.z).normalize_or_zero()
    }
    fn vagn_tanke(&mut self, e: &mut Varelse) {
        let p = e.k.pos;
        // The cart rolls only when someone of its own people walks along
        let Lag::Folk(folk) = e.stat.lag else { return };
        let mut eskort = false;
        self.nara(0, p, 40.0, |x| if x.s.sort == Sort::Spelare && x.s.stat.lag == Lag::Folk(folk) && x.s.hp > 0.0 && x.s.pos.distance(p) < 40.0 { eskort = true; });
        e.ind = Indata::default();
        if !eskort || e.strid > 0.0 { return; }
        let q = vec2(p.x, p.z);
        if e.vag.is_empty() { e.vag = fard(q, by(e.till as usize)); }
        while e.vag.len() > 1 && e.vag[0].distance(q) < 5.0 { e.vag.remove(0); }
        if e.vag.len() <= 1 && e.vag.first().is_none_or(|v| v.distance(q) < 34.0) { e.hp = 0.0; e.liv = 0.0; self.op.push(Op::VagnSlut { vagn: e.id, av: None }); return; }
        e.ind.dir = (e.vag[0] - q).normalize_or_zero();
    }

    fn anfall(&mut self, e: &mut Varelse, a: &'static Attack) {
        let p = e.k.pos;
        let z = self.zon(e.rum, p);
        let skada = a.skada * e.skala;
        match a.form {
            Form::Skott { fart } => {
                let Some(m) = self.syn_av(e.mal).map(|m| m.s.pos) else { return };
                let fran = p + Vec3::Y * e.sort.def().h * 0.75;
                let dir = (m + Vec3::Y - fran).normalize_or(Vec3::X);
                let fran = fran + dir * e.sort.def().r;
                self.puffar.push(Puff { nr: 0, rum: e.rum, pos: fran, vel: dir * fart, kvar: 34.0 / fart, el: a.el, av: e.id, part: e.part(), sort: e.sort, skada, kraft: 0.6, lakning: 1.0, fien: true });
                self.handelse(e.rum, p, e.id, Hande::Skott { fran, dir, fart, el: a.el });
            }
            Form::Strale { r } => self.strale(e, a, r, skada),
            form => {
                let mut m = vec![];
                self.nara(e.rum, p, 22.0, |x| if x.s.id != e.id && x.s.hp > 0.0 && i_form(form, p, e.yaw, x.s.pos, x.s.sort.def().r) && (matches!(x.s.sort, Sort::Ranka) || x.s.sort.knut() || fiender(e.stat.lag, e.stat.part.as_ref(), x.s.stat.lag, x.s.stat.part.as_ref(), z, &self.par)) { m.push((x.s.id, (x.s.pos - p).normalize_or(Vec3::X))); });
                for (id, d) in m { let mut f = Effekt::ny(id, e); f.skada = skada; f.el = a.el; f.tyngd = if skada > 15.0 { 2.0 } else { 1.0 }; f.knuff = d * a.knuff + Vec3::Y * 3.0; self.eff.push(f); }
                if let Form::Ring { r } = form { self.handelse(e.rum, p, e.id, Hande::Ring { pos: p, r }); }
            }
        }
    }

    /// A horizontal push of air makes room behind the steam. The first
    /// plume of steam takes the push. The same splash cannot be moved
    /// twice by a single movement, nor lengthened or copied.
    fn flytta_anga(&mut self, rum: u32, p: Vec3, v: Vec3, player: Option<u64>) -> bool {
        let l = faltlager(rum, p);
        let x = (p.x / RUTA).floor() as i32;
        let z = (p.z / RUTA).floor() as i32;
        let Some(&f) = self.falt.get(&(l.0, l.1, x, z)) else { return false; };
        if f.f != Falt::Anga || f.till <= self.tid { return false; }
        if v.x.abs().max(v.z.abs()) < v.y.abs() * 0.5 { return false; }
        let (dx, dz) = if v.x.abs() > v.z.abs() { (v.x.signum() as i32, 0) }
            else { (0, v.z.signum() as i32) };
        let (a, b) = (x + dx, z + dz);
        if self.falt.contains_key(&(l.0, l.1, a, b)) || !self.ager_falt(rum, x, z)
            || !self.ager_falt(rum, a, b) { return true; }
        let mitt = vec3((x as f32 + 0.5) * RUTA, p.y, (z as f32 + 0.5) * RUTA);
        let mal = mitt + vec3(dx as f32 * RUTA, 0., dz as f32 * RUTA);
        if l.1 == 2 && o_hojd(mal).is_none() { return true; }
        let fri = self.med(rum, mitt, |o| {
            let y = o.mark(mitt).max(o.vatten(mitt));
            let h = o.mark(mal).max(o.vatten(mal));
            (h - y).abs() <= 1. && inom_rackhall(o, mitt.with_y(y + 0.75), mal.with_y(h + 0.75))
        });
        if fri {
            self.satt_falt(l, x, z, self.after_steam(l, x, z), None);
            self.satt_falt(l, a, b, Some((Falt::Anga, (f.till - self.tid) as f32)), f.av);
            // This proof belongs to whoever steered the plume, even if a friend made it.
            if let Some(id) = player && l == (0, 0)
                && mal.with_y(0.) == uppdrag::worksites()[1][2].with_y(0.) {
                self.op.push(Op::Minne { id, spar: Spar::Worksite(1) });
            }
        }
        true
    }

    fn puffsteg(&mut self) {
        let mut puffar = std::mem::take(&mut self.puffar);
        puffar.retain_mut(|u| {
            let kvar = self.fortsatt_kast(u);
            if !kvar && !u.fien {
                self.handelse(u.rum, u.pos, u.av, Hande::Stopp { alias: 0, nr: u.nr, pos: u.pos });
            }
            kvar
        });
        puffar.append(&mut self.puffar);
        self.puffar = puffar;
    }

    /// The same surface for contact with the hand and for a throw in motion.
    fn fast_mal(&self, rum: u32, p: Vec3) -> Option<u64> {
        let mut traff: Option<(f32, u64)> = None;
        self.nara(rum, p, 7., |x| {
            if x.s.hp <= 0. { return; }
            let Some(h) = hinder_av(x.s.sort, x.s.pos, x.s.yaw) else { return };
            let avst = h.avst(p.x, p.z).0;
            if avst < 0.065 && p.y > h.y0 && p.y < h.y1
                && traff.is_none_or(|t| (avst, x.s.id) < t) { traff = Some((avst, x.s.id)); }
        });
        traff.map(|(_, id)| id)
    }

    fn fortsatt_kast(&mut self, u: &mut Puff) -> bool {
        let fran = u.pos;
        let dt = u.kvar.min(DT);
        if let (false, Some(el)) = (u.fien, u.el) {
            verktyg::steg(&mut u.pos, &mut u.vel, el, dt);
        } else {
            u.pos += u.vel * dt;
            u.vel.y -= 1.5 * dt;
        }
        u.kvar -= dt;
        let (mark, vat, vagg) = self.med(u.rum, u.pos, |o| {
            let golv = o.mark(u.pos);
            let vatten = o.vatten(u.pos);
            let slut = u.pos.with_y(u.pos.y.max(golv + 0.02));
            let stopp = if u.fien {
                (!o.fri_sikt(fran, u.pos + u.vel.normalize_or_zero() * 0.6)).then_some(u.pos)
            } else { forsta_stopp(o, fran, slut) };
            (golv, vatten, stopp)
        });
        // If the first obstacle is itself a gate, vine or building
        // its material must be tested. A target behind the wall takes no hit.
        if let Some(stopp) = vagg && !u.fien {
            u.pos = stopp;
            if let Some(id) = self.fast_mal(u.rum, stopp) {
                self.eff.push(Effekt { mal: id, av: u.av, part: u.part, sort: u.sort, skada: 0.,
                    tyngd: 1., el: u.el, knuff: Vec3::ZERO, kraft: u.kraft, knut: false, hopp: 0, lyft: false });
            }
            self.ljud(u);
            return false;
        }
        if vagg.is_none() && !u.fien && u.el == Some(El::Luft) && u.pos.y - mark.max(vat) < 2.2
            && self.flytta_anga(u.rum, u.pos, u.vel, (u.sort == Sort::Spelare).then_some(u.av)) { return false; }
        let mut traff: Option<(f32, u64)> = None;
        self.nara(u.rum, u.pos, 7.0, |x| {
            if x.s.id == u.av || x.s.hp <= 0.0 && x.s.sort != Sort::Kista || (u.fien && matches!(x.s.stat.lag, Lag::Kvav | Lag::Vild) && !x.s.sort.knut()) { return; }
            let d = x.s.sort.def();
            let q = u.pos - x.s.pos;
            let bred = if u.fien { 0.35 } else if u.el == Some(El::Blixt) { 0.45 } else { 0.65 };
            let hd = vec2(q.x, q.z).length() - d.r - bred;
            if hd < 0.0 && q.y > -0.8 && q.y < d.h + bred && traff.is_none_or(|t| hd < t.0) { traff = Some((hd, x.s.id)); }
        });
        if let Some((_, id)) = traff {
            let dir = u.vel.normalize_or_zero();
            self.eff.push(Effekt { mal: id, av: u.av, part: u.part, sort: u.sort, skada: if u.fien { u.skada } else { 0.0 }, tyngd: 1.0, el: u.el, knuff: dir * if u.fien { 2.0 } else { match u.el {
                Some(El::Luft) => 0.22 * u.kraft, Some(El::Kold) => 0.32,
                Some(El::Blixt) => 0., _ => 0.08,
            } }, kraft: u.kraft, knut: false, hopp: 0, lyft: false });
            // A splash that has hit a body makes no extra puddle.
            self.ljud(u);
            return false;
        }
        if u.rum != 0 && let Some(el) = u.el && self.mote_element(u.rum, fran, u.pos, 1.15, el) { self.ljud(u); return false; }
        if vagg.is_none() && u.rum == 0 && u.el == Some(El::Luft)
            && u.pos.distance_squared(karna::back::AXEL) < 3. * 3. {
            self.beror.push(crate::ipc::Beroring::Luft(fran, u.pos, u.kraft));
        }
        if u.pos.y < mark.max(vat) + 0.15 || vagg.is_some() || u.kvar <= 0.0 {
            let nara = u.pos.y - mark.max(vat) < if u.fien || u.el == Some(El::Luft) { 3.5 } else { 0.3 };
            if nara && !u.fien && u.el == Some(El::Blixt) && vagg.is_none() {
                self.discharge(u);
            } else if let (Some(el), true) = (u.el, nara && (!u.fien || el_tander(u.el)))
                && let Some(spar) = self.element_pa_mark(u.rum, u.pos, el, 0, u.part, u.lakning)
                && u.sort == Sort::Spelare && !u.fien {
                self.op.push(Op::Minne { id: u.av, spar });
            }
            self.ljud(u);
            return false;
        }
        true
    }
    /// Stealth guards hear where a puff lands and go there.
    fn ljud(&mut self, u: &Puff) {
        if u.rum == 0 || u.fien { return; }
        let (p, mut v) = (u.pos, vec![]);
        self.nara(u.rum, p, 18.0, |x| if x.s.sort == Sort::Skuggvakt { v.push(x.s.id); });
        for id in v { self.eff.push(Effekt { mal: id, av: 0, part: None, sort: Sort::Spelare, skada: 0.0, tyngd: 0.0, el: None, knuff: p, kraft: -2.0, knut: false, hopp: 8, lyft: false }); }
    }

    // ---- When something lands ----
    pub fn traffa(&mut self, e: &mut Varelse, f: &Effekt) {
        let d = e.sort.def();
        let p = e.k.pos;
        if f.hopp == 8 { e.sista = f.knuff; e.vakt = if f.kraft == -1.0 { 14.0 } else { e.vakt.max(5.0) }; return; }
        // Re-check the recipient on the owning worker. A projectile or a
        // remote hit can arrive after the player has crossed the ring.
        if !f.lyft && f.hopp != 7 && (e.sp.is_some() || e.stat.lag == Lag::Kvav)
            && quays::sheltered(e.rum, p) {
            if f.el == Some(El::Vatten) { e.st.brand = 0.; }
            return;
        }
        // Lightning that jumps hits each target once at most. Otherwise it bounces between wet friends until they die.
        if f.el == Some(El::Blixt) && f.hopp < 4 { let nyss = self.tid - e.kedjad < 0.6; if f.hopp > 0 && nyss { return; } e.kedjad = self.tid; }
        if f.hopp == 7 {
            e.take_saddle(f, self.tid);
            return;
        }
        if f.lyft { self.lyft(e, f); return; }
        if e.sp.is_some() { self.traffa_spelare(e, f); return; }
        if e.hp <= 0.0 { return; }
        // The people's own and the carts follow the rules of the war
        if let Lag::Folk(_) = e.stat.lag { let fran = f.sort.def().lag; let fran = if let Some(q) = f.part { Lag::Folk(q.folk) } else { fran }; if e.sort == Sort::Ledare || !fiender(fran, f.part.as_ref(), e.stat.lag, e.stat.part.as_ref(), self.zon(e.rum, p), &self.par) { if f.el == Some(El::Vatten) { e.st.brand = 0.0; } return; } }
        if e.sort.bygge() {
            let k = f.part.map_or(0, |q| q.klan);
            let ok = k != 0 && self.baser.iter().any(|b| b.klan == e.stat.klanid && b.skydd.sarbar(k, self.tid));
            if !ok { return; }
        }
        let person = false;
        // Shields, knots and the bands of The First Breath are material like everything else
        if e.sort == Sort::Urandan && f.knut {
            let Some(b) = e.sparr else { return };
            if e.oppen <= 0.0 { return; }
            let m = knutmaterial(b);
            let bruten = f.el.is_some_and(|el| paverka(&m, &mut e.sparr_st, el, false).bruten) || (f.skada > 0.0 && slag(&m, &mut e.sparr_st, f.skada, f.tyngd).bruten);
            if bruten {
                e.knutar += 1; e.sparr_st = Default::default(); e.oppen = 0.0;
                self.handelse(e.rum, p, e.id, Hande::Small { pos: p + Vec3::Y * 9.0, vad: Handelse::Bruten });
                if e.knutar >= 4 { e.sparr = None; e.hp = 0.0; self.dog(e, Some(f.av)); } else { e.hp = e.maxhp; e.sparr = Some(e.knutar); }
            }
            return;
        }
        // On its knees it takes no damage. Now the bands count, not the blows.
        if e.sort == Sort::Urandan && e.oppen > 0.0 { return; }
        if e.sort.boss() && self.rum.get(&e.rum).and_then(|r| r.mote).is_some_and(|m| m.oppen()) { return; }
        let mut faktor = 1.0;
        if let Some(b) = e.sparr && e.sort != Sort::Urandan {
            let m = knutmaterial(b);
            let bruten = f.el.is_some_and(|el| paverka(&m, &mut e.sparr_st, el, false).bruten) || (f.skada > 0.0 && slag(&m, &mut e.sparr_st, f.skada, f.tyngd).bruten);
            if bruten { e.sparr = None; e.oppen = 11.0; e.attack = None; e.st.stel = 1.2; self.handelse(e.rum, p, e.id, Hande::Small { pos: p + Vec3::Y * d.h * 0.6, vad: Handelse::Bruten }); }
            faktor = 0.08;
        }
        let kisthand = e.sort == Sort::Kista;
        if kisthand { if f.knut { e.hp = 0.0; } return; }
        let mut u = Utfall { skada: 0.0, vad: Handelse::Inget, bruten: false };
        if let Some(el) = f.el { u = paverka(&d.material, &mut e.st, el, person); u.skada *= f.kraft.max(0.5); }
        if f.skada > 0.0 { let s = slag(&d.material, &mut e.st, f.skada, f.tyngd); u.skada += s.skada; u.bruten |= s.bruten; if s.vad != Handelse::Inget { u.vad = s.vad; } }
        if e.sort.knut() || (e.sort == Sort::Fro && e.nr % 3 == 1) {
            if u.bruten { e.hp = 0.0; self.handelse(e.rum, p, e.id, Hande::Small { pos: p + Vec3::Y, vad: Handelse::Bruten }); }
            else if u.vad != Handelse::Inget { self.handelse(e.rum, p, e.id, Hande::Traff { alias: 0, skada: 0, vad: u.vad, kritisk: false }); }
            return;
        }
        if matches!(e.sort, Sort::Dorr | Sort::Fro) { return; }
        let mut skada = u.skada * faktor;
        if e.sort == Sort::Ranka && f.el != Some(El::Eld) { skada *= 0.25; }
        if e.sort.bygge() && f.tyngd >= 10.0 { skada *= 3.0; }
        if skada <= 0.0 && u.vad == Handelse::Inget { return; }
        // Lightning jumps on to everything wet or conducting
        if u.vad == Handelse::Kedja && f.hopp < 3 { self.kedja(e.id, e.rum, p, f); }
        if d.material.massa < KOLOSS && !d.fast { let m = d.material.massa; e.k.vel += f.knuff / m; if f.knuff.y > 2.0 / m { e.k.pos.y += 0.1; e.k.lage = Lage::Luft; } }
        if skada > 0.0 { e.hp -= skada; }
        if f.av != 0 && f.av != e.id {
            if f.part.is_some() { match e.bidrag.iter_mut().find(|b| b.0 == f.av) { Some(b) => b.1 += skada, None => e.bidrag.push((f.av, skada)) } }
            if skada > 0.0 || f.el.is_some() { e.vakt = 10.0; if e.mal == 0 || d.hjarna == Hjarna::Trog { e.mal = f.av; } e.strid = 6.0; }
            if e.sort == Sort::Skuggvakt { e.vakt = 14.0; }
        }
        if f.kraft > 0.0 || skada > 1.0 || u.vad != Handelse::Brand { self.handelse(e.rum, p, e.id, Hande::Traff { alias: 0, skada: skada.max(0.0) as u16, vad: u.vad, kritisk: f.tyngd >= 2.0 || u.vad == Handelse::Kross }); }
        if e.hp <= 0.0 {
            if e.sort == Sort::Urandan { e.hp = 1.0; e.oppen = 18.0; e.attack = None; e.sparr = Some(e.knutar); e.sparr_st = Default::default(); return; }
            if self.knaboj(e) { return; }
            self.dog(e, Some(f.av));
        }
    }
    fn kedja(&mut self, fran: u64, rum: u32, p: Vec3, f: &Effekt) {
        // A body arc can jump through open air. Solid walls still break it.
        let mut hits = vec![];
        self.nara(rum, p, KEDJA, |x| {
            let b = &x.s;
            let d = b.pos.distance_squared(p);
            if b.id != fran && d < KEDJA * KEDJA && b.hp > 0.
                && (b.flaggor & flagga::BLOT != 0 || b.sort.def().material.leder) {
                hits.push((d, b.id, b.pos));
            }
        });
        hits.sort_unstable_by(|a,b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
        let recipients = self.med(rum, p, |o| {
            let chest = Vec3::Y * 0.7;
            hits.into_iter().filter(|&(_, _, to)| inom_rackhall(o, p + chest, to + chest))
                .take(8).map(|(_, id, _)| id).collect::<Vec<_>>()
        });
        for id in recipients {
            let mut g = f.clone();
            g.mal = id;
            g.hopp = f.hopp + 1;
            g.skada = 0.;
            g.knuff = Vec3::ZERO;
            g.kraft = f.kraft * 0.8;
            self.eff.push(g);
        }
    }

    fn traffa_spelare(&mut self, e: &mut Varelse, f: &Effekt) {
        let p = e.k.pos;
        let mut s = e.sp.take().unwrap();
        let z = self.zon(e.rum, p);
        let far = match f.part { Some(a) => f.av == e.id || e.stat.part.is_some_and(|b| far_skada(&a, &b, z, &self.par)), None => f.sort != Sort::Spelare };
        let sjalv = f.av == e.id;
        if s.nere > 0.0 || e.hp <= 0.0 { e.sp = Some(s); return; }
        // Your own lightning can jump back to you if you are wet
        let studs = sjalv && f.el == Some(El::Blixt) && (1..=3).contains(&f.hopp);
        if (!far || sjalv) && !studs {
            // A friend can put out the fire with water
            if !sjalv { match f.el { Some(El::Vatten) if e.st.brand > 0.0 => { paverka(&KOTT, &mut e.st, El::Vatten, true); } _ => {} } }
            else if f.hopp == 9 && let Some(el) = f.el { paverka(&KOTT, &mut e.st, el, true); }
            e.sp = Some(s); return;
        }
        let eg = s.eg();
        // A dodge at the last moment gives a counterblow
        if e.k.rull > 0.0 && f.hopp != 9 { s.motslag = 2.5; e.sp = Some(s); return; }
        let slagen = f.skada > 0.0;
        if slagen && s.parera > 0.0 && f.hopp == 0 {
            s.parera = 0.0; s.motslag = 2.5;
            self.handelse(e.rum, p, e.id, Hande::Traff { alias: 0, skada: 0, vad: Handelse::Knuff, kritisk: true });
            if f.av != 0 { let mut g = Effekt::ny(f.av, e); g.skada = 6.0; g.tyngd = 2.0; self.eff.push(g); }
            e.sp = Some(s); return;
        }
        let m = if eg.metall { RUSTAD } else { KOTT };
        let mut skada = 0.0; let mut vad = Handelse::Inget;
        if let Some(el) = f.el {
            let skyddad = matches!(el, El::Kold) && s.varme > 0.0 || matches!(el, El::Eld) && s.svalka > 0.0;
            if !skyddad { let u = paverka(&m, &mut e.st, el, true); skada += u.skada; vad = u.vad; if u.vad == Handelse::Kedja && f.hopp < 3 { self.kedja(e.id, e.rum, p, f); } }
        }
        if slagen { let u = slag(&m, &mut e.st, f.skada, f.tyngd); skada += u.skada; if u.vad != Handelse::Inget { vad = u.vad; } }
        skada *= 1.0 - eg.skydd;
        if let (Some(a), Some(b)) = (f.part, e.stat.part) { skada *= pvp_faktor(&a, &b) * self.saml.balans(a.folk, b.folk); }
        if s.rider.is_some() { let r = s.rider.as_mut().unwrap(); r.1 -= skada * 0.5; skada *= 0.5; if r.1 <= 0.0 { self.kliv_av(e, &mut s, false); } }
        else if s.fast == 0 { e.k.vel += f.knuff; if f.knuff.y > 2.0 { e.k.pos.y += 0.1; e.k.lage = Lage::Luft; } if e.k.lage == Lage::Klattra && skada > 0.0 { e.k.lage = Lage::Luft; e.k.trott = 0.4; } }
        e.hp -= skada; e.strid = 6.0;
        if skada > 0.0 { s.interrupt_meal(); }
        self.handelse(e.rum, p, e.id, Hande::Traff { alias: 0, skada: skada as u16, vad, kritisk: f.tyngd >= 2.0 });
        if e.hp <= 0.0 { self.fall(e, &mut s, Some((f.av, f.part))); }
        e.sp = Some(s);
    }
    /// The E key from someone else: get up, talk, pick or ride.
    fn lyft(&mut self, e: &mut Varelse, f: &Effekt) {
        match e.sort {
            Sort::Spelare | Sort::Foljare => { let mut s = e.sp.take().unwrap(); if s.nere > 0.0 { s.nere = 0.0; e.hp = e.maxhp * 0.4; e.k.lage = Lage::Mark; self.handelse(e.rum, e.k.pos, e.id, Hande::Traff { alias: 0, skada: 0, vad: Handelse::Anga, kritisk: false }); } e.sp = Some(s); }
            Sort::Ledare if e.rum == 0 && (e.nr as usize) < uppdrag::alla().len() => {
                let nr = e.nr as u8;
                self.op.push(Op::Minne { id: f.av, spar: Spar::Motte(nr) });
                self.till.push((f.av, TillKlient::Tal { vem: e.stat.namn.clone(), nyckel: format!("arbete_{nr}") }));
            }
            Sort::Ledare | Sort::Folk => { let n = self.slump.n(3); let nyckel = format!("tal_{}_{}", if e.sort == Sort::Ledare { "ledare" } else { "folk" }, if e.sort == Sort::Ledare { e.nr as usize } else { (e.nr as usize % 5) * 3 + n }); self.till.push((f.av, TillKlient::Tal { vem: e.stat.namn.clone(), nyckel })); }
            // A frozen Sigh must be thawed first
            Sort::Fro => if e.nr % 3 != 1 || e.hp <= 0.0 { self.op.push(Op::Suck { id: f.av, nr: e.nr }); } else { self.till.push((f.av, TillKlient::Sag { nyckel: "suck_frusen".into(), arg: vec![] })); },
            q if q.def().rid.is_some() && e.hp > 0.0 && f.kraft == 2.0 => {
                if e.agare != 0 && e.agare != f.av { return; }
                if e.agare == 0 && !self.wild_contact(e, f.av) { return; }
                // The animal disappears here and appears under the rider at the same moment
                // A boarding reply carries the animal's footing for an incoming glider.
                self.eff.push(Effekt { mal: f.av, av: e.id, part: None, sort: e.sort, skada: e.hp, tyngd: 0.0, el: None, knuff: e.k.pos, kraft: 3.0, knut: false, hopp: 7, lyft: false });
                e.hp = 0.0; e.liv = 0.0;
            }
            _ => {}
        }
    }
    fn dog(&mut self, e: &mut Varelse, av: Option<u64>) {
        e.hp = 0.0; e.liv = 0.0;
        self.handelse(e.rum, e.k.pos, e.id, Hande::Dog { alias: 0 });
        if e.sort.bygge() { self.op.push(Op::ByggeHp { klan: e.stat.klanid, id: e.id, hp: 0.0, av: av.unwrap_or(0) as u32 }); }
        if e.vagn() { self.op.push(Op::VagnSlut { vagn: e.id, av: Some(av.unwrap_or(0)) }); return; }
        if e.sort.bygge() { return; }
        if e.rum == 0 && e.id >> 63 == 1 {
            let delay = if firebox::lone(e.id) { firebox::COOLDOWN }
                else if e.maxhp > 300.0 { 240.0 } else { 90.0 };
            self.dod_till.insert(e.id, self.tid + delay);
        }
        let grans = e.maxhp * 0.05;
        // Everyone who helped gets finds of their own. Then there is nothing to quarrel over or steal.
        let helpers: Vec<u64> = e.bidrag.iter().filter(|b| b.1 >= grans && b.0 >> 62 == 0).map(|b| b.0).collect();
        for till in helpers {
            let mut saker = vec![];
            for &(s, chans, n) in e.sort.def().byte { if self.slump.f() < chans { saker.push((s, 1 + self.slump.n(n as usize) as u32)); } }
            if e.rum == 0 && let Some(r) = region_vid(vec2(e.k.pos.x, e.k.pos.z)) && self.slump.f() < 0.4 { saker.push((VARA[r], 1)); }
            if e.rum == 0 && !e.sort.boss() && self.own_shield(e).is_some() { saker.push((Sak::Djupglod, 2)); }
            if e.rum == 0 && ar_under(e.k.pos.y) && self.slump.f() < 0.35 { saker.push((Sak::Djupglod, 1)); }
            if !saker.is_empty() { self.op.push(Op::Fynd { till, saker, orsak: format!("{:?}", e.sort) }); }
        }
    }

    // ---- Instanser ----
    pub fn oppna_rum(&mut self, rum: u32, mall: usize, n: u8, fyll: u8, folk: u8, grupp: u32) {
        if self.rum.contains_key(&rum) { return; }
        let i = Instans::ny(mall);
        let start = i.start;
        let antal = (n + fyll).max(1) as f32;
        let fynd = i.fynd(); let mote = Mote::ny(&i);
        let eldar = if mote.is_some() { moten::Lagereld::i_rum(&i) } else { vec![] };
        self.rum.insert(rum, RumI { eldar, sista_eld: None, rum: Rum::Instans(Box::new(i)), mall, klar: false, tom: 0.0, har_haft: false, mote, order: HashMap::new(), deltagare: antal as usize });
        for f in fynd {
            let mut e = Varelse::ny(self.nytt_id(), f.sort, rum, f.pos);
            e.avd = f.avdelning;
            if f.sort.boss() { e.maxhp *= antal / 5.0; e.hp = e.maxhp; e.skala = 0.8 + antal * 0.02; e.sparr = Some(if f.sort == Sort::Urandan { 0 } else { bossparr(f.sort) }); }
            else if f.sort.def().lag == Lag::Kvav { e.maxhp *= 0.6 + antal * 0.12; e.hp = e.maxhp; e.skala = 0.6 + antal.min(8.0) * 0.06; }
            if f.leader {
                let l = &karna::instans::LEADERS[mall];
                e.maxhp = LEADER_HP * (0.6 + antal * 0.12); e.hp = e.maxhp; e.sparr = Some(l.shield);
                let stat = Arc::make_mut(&mut e.stat); stat.namn = l.name.into(); stat.ver = 1;
            }
            self.lagg_till(e);
        }
        for k in 0..fyll {
            let id = self.nytt_id();
            let mut e = Varelse::ny(id, Sort::Foljare, rum, start + vec3((k % 5) as f32 * 0.8 - 1.6, 0.1, (k / 5) as f32 * 0.7));
            let roll = (k + 1) % 4;
            let niva = if mall >= 4 { 1 } else { 0 };
            let mer = JagMer { namn: ["Aster", "Bramble", "Cirrus", "Dot", "Ember", "Flint", "Gale", "Hazel", "Indigo", "Jess", "Kestrel", "Lark", "Moss", "Nell", "Oak"][k as usize % 15].into(), folk, valt: true, gruppid: grupp, fron: 6, drakt: Some(Sak::rustning(roll, 0, niva)), vapen: Some(Sak::rustning(roll, 1, niva)), ..Default::default() };
            let mut sp = Sp::ny(mer, 0, 0, 0); sp.roll = roll;
            e.sp = Some(Box::new(sp)); e.nystat(self.tid); e.hp = e.maxhp;
            self.lagg_till(e);
        }
    }
    /// The shield of a dungeon leader or of the old one in a pack. Nothing else
    /// of their kind bears a name.
    fn own_shield(&self, e: &Varelse) -> Option<u8> {
        if e.stat.lag != Lag::Kvav || e.stat.namn.is_empty() { return None; }
        if e.rum == 0 { return crate::innehall::reach::elder(e.id, e.sort).map(|o| o.1); }
        karna::instans::LEADERS.get(self.rum.get(&e.rum)?.mall).map(|l| l.shield)
    }
    fn rumsteg(&mut self) {
        let ids: Vec<u32> = self.rum.keys().copied().collect();
        for rum in ids {
            // A gate opens when everything in the section before it is solved
            let mut kvar = [false; 16]; let mut spelare = false;
            for e in self.v.iter().filter(|e| e.rum == rum) {
                if e.sort == Sort::Spelare { spelare = true; }
                if e.hp > 0.0 && (e.sort.def().lag == Lag::Kvav && (e.sort != Sort::Skuggvakt || !e.stat.namn.is_empty()) || e.sort.knut()) { kvar[e.avd as usize & 15] = true; }
            }
            let mut oppnade = vec![];
            for e in self.v.iter_mut().filter(|e| e.rum == rum && e.sort == Sort::Dorr && e.hp > 0.0) { if !kvar[..=e.avd as usize & 15].iter().any(|&k| k) { e.hp = 0.0; oppnade.push(e.k.pos); } }
            for p in oppnade { self.hande.push((rum, p, 0, Hande::Small { pos: p + Vec3::Y * 2.0, vad: Handelse::Bruten })); }
            let r = self.rum.get_mut(&rum).unwrap();
            r.har_haft |= spelare;
            r.tom = if spelare { 0.0 } else { r.tom + 0.5 };
            if spelare && !r.eldar.is_empty() { self.sakra_eld(rum, &kvar); }
        }
    }
    pub fn stang_rum(&mut self, rum: u32) {
        let v: Vec<u64> = self.v.iter().filter(|e| e.rum == rum && !e.spelare()).map(|e| e.id).collect();
        for id in v { self.ta_bort(id); self.tankar.remove(&id); }
        self.rum.remove(&rum); self.falt.retain(|k, _| k.0 != rum);
    }
}
impl Varelse { pub fn vagn(&self) -> bool { self.sort == Sort::Vagn } pub fn cell(&self) -> Cell { Cell::vid(self.rum, self.k.pos) } }
fn el_tander(el: Option<El>) -> bool { matches!(el, Some(El::Eld | El::Vatten | El::Kold)) }
/// Life of a dungeon leader before the size of the party counts.
const LEADER_HP: f32 = 420.;
pub(crate) fn bossparr(s: Sort) -> u8 { match s { Sort::Isfadern => 0, Sort::Glodfodd => 1, Sort::Slaggfadern => 2, _ => 3 } }
fn knutmaterial(b: u8) -> Material { [IS, GLODKNUT, SLAGG, GNISTKNUT][b as usize & 3] }

/// When this much of the meal is left the first bite has been taken
const TUGGA: f32 = MATTID - 1.0;
fn matverkan(hp: &mut f32, maxhp: f32, s: &mut Sp) {
    let sak = Sak(s.atersak);
    s.matt = MATT;
    *hp = (*hp + match sak { Sak::Bar => 20.0, Sak::Soppa => 70.0, _ => 50.0 }).min(maxhp);
    if sak == Sak::Varmsoppa { s.varme = 180.0; } if sak == Sak::Kallsoppa { s.svalka = 180.0; }
}
#[cfg(test)]
mod test {
    use super::*;
    use crate::ipc::Mesh;

    #[test]
    fn surface_respawn_after_a_fatal_fall_keeps_an_unpledged_traveller_near_old_kettle() {
        let mut sim = Sim::ny(0);
        let road = by(0) + Vec2::Y * 230.;
        let p = vec3(road.x, hojd(road.x, road.y) + 52., road.y);
        assert_eq!(zon(0, p), Zon::Ytan);
        let mut e = person(7, 0, p);
        e.sp.as_mut().unwrap().mer.valt = false;
        e.nystat(0.);
        e.k.lage = Lage::Luft;
        e.hp = e.maxhp;
        sim.lagg_till(e);
        for _ in 0..(5. / DT) as usize {
            sim.steg();
            if sim.v[0].sp.as_ref().unwrap().nere > 0. { break; }
        }
        assert_eq!(sim.v[0].hp, 0.);
        assert!(sim.op.iter().any(|op| matches!(op, Op::Dod { offer: 7, .. })));
        for _ in 0..(13. / DT) as usize { sim.steg(); }
        let e = &sim.v[0];
        let s = e.sp.as_ref().unwrap();
        assert!(e.hp > 0. && s.nere == 0.);
        assert!(!s.mer.valt);
        assert_eq!(s.utepos, e.k.pos);
        assert_eq!(zon(0, e.k.pos), Zon::Fred);
        assert!(e.k.pos.distance(uppdrag::start(1).unwrap()) < 4., "{:?}", e.k);
        assert_eq!(e.k.lage, Lage::Mark);
    }

    #[test]
    fn inkwell_extinguishes_creatures_only_in_the_water() {
        let mut sim = Sim::ny(1);
        let q = inkwell::position(51., -7.);
        let level = inkwell::level();
        assert!(sim.varld.hojd(q.x, q.y, true) < level - 1.);
        let swimmer = vec3(q.x, level - 0.9, q.y);
        for (room, pos, wet) in [
            (0, swimmer, true),
            (0, swimmer + Vec3::Y, false),
            (0, deep_sites()[4].landmark, false),
            (1, swimmer, false),
        ] {
            let mut creature = Varelse::ny(11, Sort::Buse, room, pos);
            creature.st.brand = 2.;
            sim.falt_mot_mob(&mut creature);
            assert_eq!(creature.st.blot > 0., wet);
            assert_eq!(creature.st.brand == 0., wet);
        }
    }

    #[test]
    fn surface_respawn_respects_pledges_and_other_layers() {
        let mut sim = Sim::ny(0);
        sim.oppna_rum(1, 0, 1, 0, 0, 0);
        let mut wake = |p, pledged, room, duel| {
            let mut e = person(7, 0, p);
            e.rum = room;
            let mut s = e.sp.take().unwrap();
            s.mer.valt = pledged;
            s.mer.duell = duel;
            sim.vakna(&mut e, &mut s);
            assert_eq!(s.mer.valt, pledged);
            e.k.pos
        };
        let ground = |q: Vec2| vec3(q.x, hojd(q.x, q.y), q.y);
        for place in (0..REGION.len()).map(by).chain([LA]) {
            let p = wake(ground(place * 1.5), false, 0, 0);
            assert!(vec2(p.x, p.z).distance(place) < 10.);
            assert_eq!(zon(0, p), Zon::Fred);
            assert!((p.y - hojd(p.x, p.z)).abs() < 0.5);
        }
        let west = ground(by(1));
        assert!(wake(west, true, 0, 0).distance(ground(by(0))) < 10.);
        assert_eq!(wake(west, false, 0, 11), west);
        let front = ground(vec2(-270., 0.));
        assert_eq!(zon(0, front), Zon::Krig);
        assert!(wake(front, false, 0, 0).distance(ground(by(1))) < 10.);
        assert!(wake(front, true, 0, 0).distance(front) < 100.);
        for pledged in [true, false] {
            assert_eq!(wake(hissar()[0].1, pledged, 0, 0), START);
            assert!(wake(west, pledged, 1, 0).distance(Instans::ny(0).start) < 2.);
        }
        let shelter = hissar()[1].1;
        let deep = shelter - Vec3::Z * (FICKA_R + 1.);
        assert_eq!(wake(deep, false, 0, 0), START);
        assert_eq!(wake(deep, true, 0, 0), shelter);
    }

    #[test]
    fn blixten_traffar_var_och_en_hogst_en_gang() {
        let mut s = Sim::ny(0);
        let p = vec3(500.0, karna::varld::hojd(500.0, 200.0), 200.0);
        for i in 0..6u64 { let mut e = Varelse::ny(100 + i, Sort::Buse, 0, p + vec3(i as f32 * 1.5, 0.0, 0.0)); e.st.blot = 9.0; e.hp = 1000.0; e.maxhp = 1000.0; s.lagg_till(e); }
        s.steg();
        let mut a = s.v[0].clone(); a.id = 9; a.sort = Sort::Stralare; let mut f = Effekt::ny(100, &a); f.el = Some(El::Blixt); f.hopp = 0; s.eff.push(f);
        for _ in 0..15 { s.steg(); }
        for e in &s.v { let t = 1000.0 - e.hp; assert!(t > 1.0 && t < 23.0, "{} fick {t}", e.id); }
    }
    #[test]
    fn varelsen_overlever_overlamningen() {
        let mut e = Varelse::ny(7, Sort::Spelare, 0, vec3(1.0, 2.0, 3.0));
        e.sp = Some(Box::new(Sp::ny(JagMer { namn: "A".into(), valt: true, tam: Some(Sort::Ragbock), saker: vec![(Sak::Tra, 3)], ..Default::default() }, 1, 2, 3)));
        e.sp.as_mut().unwrap().kit.fyll(El::Vatten, true);
        e.nystat(0.0); e.bidrag.push((3, 1.0)); e.vag.push(vec2(1.0, 2.0));
        let b = postcard::to_allocvec(&Mesh::Overlamna(Box::new(e.clone()))).unwrap();
        let Mesh::Overlamna(f) = postcard::from_bytes(&b).unwrap() else { panic!() };
        assert_eq!(format!("{e:?}"), format!("{f:?}"));
    }
    /// Every row of the chemistry table in SPELET.md, through the server's real way of hitting, for every kind in the game:
    /// players, folk, animals, enemies and bosses. No kind may have a rule of its own.
    #[test]
    fn varje_kemiregel_galler_varje_varelse() {
        let mut s = Sim::ny(0); s.tid = 100.0;
        let (mut spelare, mut folk, mut djur, mut fiender_n) = (0, 0, 0, 0);
        for nr in 0..Sort::ANTAL as u8 {
            let sort = Sort::fran(nr); let d = sort.def();
            // Leaders cannot be harmed at all. Things have materials of their own and are tried in karna. The First Breath is one state at a time.
            if sort == Sort::Ledare || d.lag == Lag::Ting || d.hp < 2.0 { continue; }
            match d.lag { _ if sort == Sort::Spelare => spelare += 1, Lag::Folk(_) => folk += 1, Lag::Vild => djur += 1, _ => fiender_n += 1 }
            let ny = || { let mut e = Varelse::ny(7, sort, 0, vec3(500.0, 40.0, 200.0)); e.hp = 5000.0; e.maxhp = 5000.0; e.sparr = None; if sort == Sort::Spelare { e.sp = Some(Box::new(Sp::ny(JagMer { namn: "A".into(), valt: true, ..Default::default() }, 1, 2, 3))); e.nystat(100.0); } e };
            let fran = Varelse::ny(9, if d.lag == Lag::Kvav { Sort::Vakt } else { Sort::Buse }, 0, vec3(502.0, 40.0, 200.0));
            let f = |el: Option<El>, skada: f32| { let mut f = Effekt::ny(7, &fran); f.el = el; f.skada = skada; f.knuff = if el == Some(El::Luft) { vec3(9.0, 0.0, 0.0) } else { Vec3::ZERO }; f };
            let n = d.namn[0]; let koloss = d.material.massa >= KOLOSS;
            let brinner = d.material.bransle > 0.0;
            // Fire lights, and what burns takes damage
            let mut e = ny(); s.traffa(&mut e, &f(Some(El::Eld), 0.0)); assert_eq!(e.st.brand > 0.0, brinner, "{n}: eld");
            // Air fans the fire
            if brinner { let b = e.st.brand; s.traffa(&mut e, &f(Some(El::Luft), 0.0)); assert!(e.st.brand > b, "{n}: air fans fire"); }
            // Water puts it out
            if brinner { s.traffa(&mut e, &f(Some(El::Vatten), 0.0)); assert_eq!(e.st.brand, 0.0, "{n}: water quenches"); }
            // Cold puts it out too
            let mut e = ny(); s.traffa(&mut e, &f(Some(El::Eld), 0.0)); s.traffa(&mut e, &f(Some(El::Kold), 0.0)); assert_eq!(e.st.brand, 0.0, "{n}: cold quenches");
            // Water makes things wet, and fire dries instead of lighting
            let mut e = ny(); s.traffa(&mut e, &f(Some(El::Vatten), 0.0)); assert!(e.st.blot > 0.0, "{n}: wet"); s.traffa(&mut e, &f(Some(El::Eld), 0.0)); assert!(e.st.blot == 0.0 && e.st.brand == 0.0, "{n}: fire on wet gives steam");
            // Cold on wet freezes, but a colossus only slows down. A blow on something frozen shatters it.
            let mut e = ny(); s.traffa(&mut e, &f(Some(El::Vatten), 0.0)); s.traffa(&mut e, &f(Some(El::Kold), 0.0));
            assert_eq!(e.st.frusen > 0.0, !koloss, "{n}: fryser"); if koloss { assert!(e.st.kyla > 0.0, "{n}: slow"); }
            if !koloss {
                if sort == Sort::Spelare { assert!(e.st.frusen <= 0.5, "a player must never be stuck for long"); }
                let hp = e.hp; s.traffa(&mut e, &f(None, 20.0)); let kross = hp - e.hp; let hp = e.hp; s.traffa(&mut e, &f(None, 20.0)); let vanlig = hp - e.hp;
                assert!((kross / vanlig - 2.5).abs() < 0.01, "{n}: fruset krossas {kross} mot {vanlig}");
                // Eld tinar
                let mut e = ny(); s.traffa(&mut e, &f(Some(El::Vatten), 0.0)); s.traffa(&mut e, &f(Some(El::Kold), 0.0)); s.traffa(&mut e, &f(Some(El::Eld), 0.0)); assert_eq!(e.st.frusen, 0.0, "{n}: eld tinar");
            }
            // Lightning strikes harder at what is wet
            let skada = |s: &mut Sim, blot: bool| { let mut e = ny(); e.kedjad = -9.0; if blot { s.traffa(&mut e, &f(Some(El::Vatten), 0.0)); } let hp = e.hp; s.traffa(&mut e, &f(Some(El::Blixt), 0.0)); hp - e.hp };
            let (torr, vat) = (skada(&mut s, false), skada(&mut s, true)); assert!(vat > torr && torr > 0.0, "{n}: lightning {torr} dry, {vat} wet");
            // Luft knuffar allt utom kolosser
            let mut e = ny(); s.traffa(&mut e, &f(Some(El::Luft), 0.0)); assert_eq!(e.k.vel.x > 0.0, !koloss && !d.fast, "{n}: knuff");
        }
        assert!(spelare == 1 && folk >= 2 && djur >= 4 && fiender_n >= 8, "spelare {spelare}, folk {folk}, djur {djur}, fiender {fiender_n}");
        println!("kemi: {spelare} spelare, {folk} sorters folk, {djur} djur, {fiender_n} fiender");
    }
    fn gras() -> Vec3 { let v = Varld::ny(); for i in 0..4000 { let (x, z) = (120.0 + (i % 60) as f32 * 7.0, 100.0 + (i / 60) as f32 * 7.0); if (0..9).all(|k| v.mark(x + (k % 3) as f32 * 12.0 - 12.0, z + (k / 3) as f32 * 12.0 - 12.0, false).brinner()) { return vec3(x, v.hojd(x, z, false), z); } } panic!() }
    #[test]
    fn branden_ar_oberoende_av_insattningsordning() {
        let p = gras();
        let mut a = Sim::ny(0);
        let mut b = Sim::ny(0);
        a.tid = 6010.0;
        b.tid = a.tid;
        a.element_pa_mark(0, p, El::Eld, 2, None, 1.0);
        assert!(a.falt.len() >= 4);
        for (&k, &f) in a.falt.iter().collect::<Vec<_>>().into_iter().rev() {
            b.falt.insert(k, f);
        }
        a.falt_nytt.clear();
        for s in [&mut a, &mut b] {
            s.slump = Slump(5729);
            for _ in 0..300 {
                s.tick += 1;
                s.tid += DT as f64;
                if s.tick % 5 == 0 { s.falt_tick(); }
            }
        }
        let spar = |s: &Sim| s.falt_nytt.iter()
            .map(|&(l, x, z, f, _)| (l, x, z, f)).collect::<Vec<_>>();
        assert!(!a.falt_nytt.is_empty());
        assert_eq!(spar(&a), spar(&b));
    }
    #[test]
    fn elden_sprids_med_vinden_och_vatten_stoppar_den() {
        let p = gras(); let ut = vec2(p.x, p.z).normalize();
        let mut driv = [0.0f32; 2];
        // The same fire on exhalation (the wind blows out from the Gap) and inhalation (it turns)
        for (i, tid) in [10.0, 40.0].into_iter().enumerate() {
            for fro in 0..12 {
                let mut s = Sim::ny(0); s.tid = 6000.0 + tid; s.slump = Slump(fro * 77 + 5);
                s.element_pa_mark(0, p, El::Eld, 1, None, 1.0); let fore = s.falt.len(); assert!(fore >= 4);
                for _ in 0..300 { s.tick += 1; s.tid += DT as f64; if s.tick % 5 == 0 { s.falt_tick(); } }
                assert!(s.falt.len() > fore, "elden sprids");
                for k in s.falt.keys() { driv[i] += (vec2((k.2 as f32 + 0.5) * RUTA, (k.3 as f32 + 0.5) * RUTA) - vec2(p.x, p.z)).dot(ut); }
            }
        }
        assert!(driv[0] > 40.0 && driv[1] < -40.0, "the fire follows the wind: {driv:?}");
        // Wet grass does not catch fire
        let mut s = Sim::ny(0); s.tid = 6010.0; s.element_pa_mark(0, p, El::Vatten, 2, None, 1.0); s.element_pa_mark(0, p, El::Eld, 1, None, 1.0);
        assert!(s.falt.values().all(|f| f.f != Falt::Eld) && s.falt.values().any(|f| f.f == Falt::Anga));
    }
    fn person(id: u64, folk: u8, p: Vec3) -> Varelse { let mut e = Varelse::ny(id, Sort::Spelare, 0, p); e.sp = Some(Box::new(Sp::ny(JagMer { namn: format!("P{id}"), folk, valt: true, ..Default::default() }, 1, 2, 3))); e.nystat(0.0); e }
    #[test]
    fn skord_kraver_att_slaget_nar_stammen_i_tre_dimensioner() {
        let mut sim = Sim::ny(0);
        let (x, z, y, r) = OAR[0];
        let mut trad = None;
        sim.varld.objekt_nara(vec3(x, y, z), r, |b| {
            if b.sort == Objekt::Lov && (b.pos.y - y).abs() < 1.0 {
                trad = Some(*b);
            }
        });
        let trad = trad.expect("Kite's End has a tree that can be felled");
        let stam = trad.hinder().unwrap();
        let nara = trad.pos - Vec3::Z * (stam.r + 0.8);
        let mut e = person(7, 0, nara);
        let mut sp = e.sp.take().unwrap();
        let eg = sp.eg();
        let ind = Indata { yaw: 0.0, ..Default::default() };
        // Straight below the island, just under the roots, above the crown and too far to the side.
        for p in [nara - Vec3::Y * 300., nara - Vec3::Y * 3.,
                  nara.with_y(stam.y1 + 6.), trad.pos - Vec3::Z * (stam.r + 2.1)] {
            e.k.pos = p;
            sim.slagtraff(&mut e, &mut sp, &eg, &ind);
            assert_eq!(sp.skord, (0, 0), "a blow from {p:?}");
            assert!(sim.hande.is_empty() && sim.op.is_empty());
        }
        // The same trunk can be hit high up and down by the ground.
        e.k.pos = nara.with_y(stam.y1 - 1.0);
        sim.slagtraff(&mut e, &mut sp, &eg, &ind);
        assert_eq!(sp.skord, (trad.id, 1));
        assert!((sim.hande[0].1.y - stam.y1).abs() < 0.01);
        e.k.pos = nara;
        for _ in 0..3 { sim.slagtraff(&mut e, &mut sp, &eg, &ind); }
        assert!(sim.borta.contains_key(&trad.id));
        assert!(matches!(sim.op.as_slice(), [Op::Fynd { till: 7, saker, .. }]
            if saker.contains(&(Sak::Tra, 2))));
    }
    #[test]
    fn anga_laker_van_som_fiende() {
        let p = gras(); let mut s = Sim::ny(0); s.tid = 6010.0;
        for (i, folk) in [0u8, 1, 2, 3].into_iter().enumerate() { let mut e = person(10 + i as u64, folk, p + vec3(i as f32 * 0.6 - 0.9, 0.0, 0.0)); e.hp = 30.0; s.lagg_till(e); }
        let mut m = Varelse::ny(20, Sort::Stenbagge, 0, p + vec3(0.0, 0.0, 1.2)); m.hp = 10.0; s.lagg_till(m);
        s.element_pa_mark(0, p, El::Eld, 2, None, 1.0); s.element_pa_mark(0, p, El::Vatten, 2, None, 1.0);
        assert!(s.falt.values().all(|f| f.f == Falt::Anga));
        for _ in 0..60 { s.steg(); }
        for e in &s.v { let fore = if e.id == 20 { 10.0 } else { 30.0 }; assert!(e.hp > fore + 5.0, "{} has {}", e.id, e.hp); }
    }
    #[test]
    fn blixten_kedjar_aven_till_den_som_kastade_den() {
        let p = gras(); let mut s = Sim::ny(0); s.tid = 6010.0;
        let jag = person(10, 0, p); let part = jag.stat.part;
        let mut a = jag; a.st.blot = 8.0; s.lagg_till(a);
        for i in 0..2u64 { let mut m = Varelse::ny(20 + i, Sort::Buse, 0, p + vec3(3.0 + 3.0 * i as f32, 0.0, 0.0)); m.st.blot = 8.0; m.hp = 500.0; m.maxhp = 500.0; s.lagg_till(m); }
        s.steg();
        let fran = s.v.iter().find(|e| e.id == 10).unwrap().clone(); let hp = fran.hp;
        let mut f = Effekt::ny(20, &fran); f.part = part; f.el = Some(El::Blixt); s.eff.push(f);
        for _ in 0..3 { s.steg(); }
        assert!(s.v.iter().find(|e| e.id == 21).unwrap().hp < 495.0, "the next wet target");
        assert!(s.v.iter().find(|e| e.id == 10).unwrap().hp < hp, "you too");
    }
}
