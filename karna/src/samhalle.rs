//! The peoples, the trust meter, the war, crimes, caravans and sieges. Pure rules. `hjarta` in the server owns the state.
use serde::{Deserialize, Serialize};
use std::collections::HashMap;

pub const PAR: [(u8, u8); 6] = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)];
pub fn par(a: u8, b: u8) -> usize { PAR.iter().position(|&(x, y)| (x, y) == (a, b) || (y, x) == (a, b)).unwrap_or(0) }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Relation { Fientliga, Vaksamma, Allierade }
pub fn relation(v: f32) -> Relation { if v < 33.0 { Relation::Fientliga } else if v >= 67.0 { Relation::Allierade } else { Relation::Vaksamma } }

pub const TIMME: f64 = 3600.0;
pub const DYGN: f64 = 86400.0;

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Samhalle {
    /// Who has had their signal light lit again. Lasts across world cycles.
    #[serde(default)] pub fyrar: Vec<u8>,
    /// The trust meter: trust 0–100 for each pair of peoples.
    pub par: [f32; 6],
    /// Who holds each Windspire on the plain, and how far a capture has come.
    pub vindpelare: [Vindpelare; 5],
    /// Which Breath Pillars are awake in this cycle.
    pub vackta: [bool; 4],
    pub gap: bool,
    /// Lower catches released during this cycle. An old save starts sealed.
    #[serde(default)] pub released: u16,
    /// The world breathes out until this time: truce and plenty.
    pub utandning_till: f64,
    /// Old Kettle has been given a whole clapper (true), a casting pattern
    /// (false) or nothing in this cycle.
    #[serde(default)] pub klapp: Option<bool>,
    pub cykel: u32,
    pub nasta_kvav: f64,
    /// The last time a given pair of players moved the meter, so that two friends cannot feed it.
    #[serde(default)] pub nyss: HashMap<(u64, u64), (f64, u8)>,
}
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Vindpelare { pub agare: Option<u8>, pub angripare: Option<u8>, pub tag: f32 }
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub enum Gemensamt { Handel, Dungeon, Raid, Karavanskydd }
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub enum Svek { Drap, Ran, Erovring }

impl Default for Samhalle { fn default() -> Self { Samhalle { fyrar: Vec::new(), par: [28.0, 40.0, 50.0, 50.0, 30.0, 42.0], vindpelare: Default::default(), vackta: [false; 4], gap: false, released: 0, utandning_till: 0.0, klapp: None, cykel: 1, nasta_kvav: 0.0, nyss: HashMap::new() } } }
impl Samhalle {
    /// Called by the world owner after an ascent, including from another worker.
    pub fn release(&mut self, cycle: u32, slot: usize) -> bool {
        if self.cykel != cycle || !self.gap || slot >= crate::varld::passages::COUNT { return false; }
        let bit = 1 << slot;
        let new = self.released & bit == 0;
        self.released |= bit;
        new
    }
    pub fn andra(&mut self, a: u8, b: u8, d: f32) { if a != b { let v = &mut self.par[par(a, b)]; *v = (*v + d).clamp(0.0, 100.0); } }
    /// Two players do something good together. The same pair counts three times a day at most, with falling value.
    pub fn samarbete(&mut self, a: (u64, u8), b: (u64, u8), vad: Gemensamt, nu: f64) -> bool {
        if a.1 == b.1 || a.0 == b.0 { return false; }
        let nyckel = (a.0.min(b.0), a.0.max(b.0));
        let e = self.nyss.entry(nyckel).or_insert((nu, 0));
        if nu - e.0 > DYGN { *e = (nu, 0); }
        if e.1 >= 3 { return false; }
        let vikt = 0.5f32.powi(e.1 as i32);
        e.1 += 1;
        let d = match vad { Gemensamt::Handel => 0.6, Gemensamt::Dungeon => 1.2, Gemensamt::Raid => 0.8, Gemensamt::Karavanskydd => 1.0 };
        self.andra(a.1, b.1, d * vikt);
        true
    }
    pub fn svek(&mut self, a: u8, b: u8, vad: Svek) { self.andra(a, b, match vad { Svek::Drap => -0.25, Svek::Ran => -6.0, Svek::Erovring => -4.0 }); }
    /// Trust is drawn slowly towards the middle, and old memories are forgotten.
    pub fn ticka(&mut self, nu: f64, dt: f32) {
        for v in &mut self.par { *v += (46.0 - *v) * (dt / (5.0 * 86400.0)); }
        if self.nyss.len() > 50_000 { self.nyss.retain(|_, e| nu - e.0 < DYGN); }
        // After the exhalation The Hush creeps back, one pillar at a time
        if self.utandning_till > 0.0 && nu > self.utandning_till && nu > self.nasta_kvav {
            if let Some(i) = self.vackta.iter().position(|&v| v) { self.vackta[i] = false; self.nasta_kvav = nu + 2.0 * TIMME; }
            else { self.gap = false; self.released = 0; self.utandning_till = 0.0; self.cykel += 1; self.klapp = None; }
        }
    }
    pub fn relation(&self, a: u8, b: u8, nu: f64) -> Relation {
        if a == b || nu < self.utandning_till { return Relation::Allierade; }
        relation(self.par[par(a, b)])
    }
    /// The pair values that combat uses. During the exhalation there is a truce.
    pub fn strids_par(&self, nu: f64) -> [f32; 6] { if nu < self.utandning_till { [100.0; 6] } else { self.par } }
    /// The people that holds too much. Everyone else gets 15 % more damage against them.
    pub fn overmakt(&self) -> Option<u8> { (0..4u8).find(|&f| self.vindpelare.iter().filter(|p| p.agare == Some(f)).count() >= 4) }
    pub fn balans(&self, angripare: u8, offer: u8) -> f32 { if self.overmakt() == Some(offer) && angripare != offer { 1.15 } else { 1.0 } }

    /// Presence at a Windspire decides. Equal sides lock it. More people help, with diminishing effect.
    pub fn erovra(&mut self, i: usize, narvaro: [u32; 4], dt: f32, nu: f64) -> Option<(Option<u8>, u8)> {
        if nu < self.utandning_till { return None; }
        let p = self.vindpelare[i];
        let bast = (0..4u8).max_by_key(|&f| narvaro[f as usize]).unwrap();
        let (mest, nast) = (narvaro[bast as usize], (0..4).filter(|&f| f != bast as usize).map(|f| narvaro[f]).max().unwrap());
        let takt = if mest > nast { ((mest - nast) as f32).sqrt().min(6.0) * dt / 45.0 } else { 0.0 };
        let q = &mut self.vindpelare[i];
        if mest == 0 || p.agare == Some(bast) { q.tag = (q.tag - if mest == 0 { dt / 60.0 } else { takt * 2.0 }).max(0.0); if q.tag == 0.0 { q.angripare = None; } return None; }
        if takt == 0.0 { return None; }
        if q.angripare != Some(bast) { q.tag -= takt * 2.0; if q.tag <= 0.0 { q.tag = 0.0; q.angripare = Some(bast); } return None; }
        q.tag += takt;
        if q.tag < 1.0 { return None; }
        *q = Vindpelare { agare: Some(bast), angripare: None, tag: 0.0 };
        if let Some(g) = p.agare { self.svek(bast, g, Svek::Erovring); }
        Some((p.agare, bast))
    }
    /// A successful new casting can replace a pattern. Another
    /// group's mishap never takes a whole clapper down from the village bell.
    pub fn aterlamna(&mut self, hel: bool) -> bool {
        if self.klapp == Some(true) || self.klapp == Some(hel) { return false; }
        self.klapp = Some(hel);
        true
    }
    pub fn vack(&mut self, i: usize) -> bool { let ny = !self.vackta[i]; self.vackta[i] = true; if self.vackta == [true; 4] { self.gap = true; } ny }
    pub fn befria(&mut self, nu: f64) { self.utandning_till = nu + 3.0 * DYGN; self.nasta_kvav = self.utandning_till; }
}

// ---- Marking someone who hunts beginners ----
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Brott { pub markt_till: f64, pub antal: u16 }
impl Brott {
    pub fn markt(&self, nu: f64) -> bool { nu < self.markt_till }
    pub fn begatt(&mut self, nu: f64) { self.antal = self.antal.saturating_add(1); self.markt_till = self.markt_till.max(nu) + 1800.0 * self.antal.min(6) as f64; }
}
/// The reward is taken from the marked player's own pocket. Two friends can therefore never profit by taking turns:
/// what they gain is what they lose.
pub fn skottpengar(den_marktes_bris: u32) -> u32 { (den_marktes_bris / 4).min(200) }

// ---- Karavaner ----
pub const KARAVAN_INSATS: u32 = 40;
/// The gain grows with distance. A robber never gets more than three quarters of the stake,
/// so two friends cannot profit by robbing each other.
pub fn karavan_varde(avstand: f32) -> u32 { KARAVAN_INSATS + (avstand / 12.0) as u32 }
pub fn ran_byte(varde: u32) -> u32 { (varde / 2).min(KARAVAN_INSATS * 3 / 4) }

// ---- Clan bases and sieges ----
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Belagring { pub av: u32, pub start: f64, pub slut: f64 }
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Basskydd { pub belagring: Option<Belagring>, pub fri_till: f64, /** The hour (UTC) when the defenders want to fight. */ pub timme: u8 }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Nej { EgenBas, RedanBelagrad, Skyddad, ForNybildad }
impl Basskydd {
    /// Give notice of a siege: at least 20 hours ahead, at the defenders' chosen hour, one hour long.
    pub fn forklara(&mut self, av: u32, agare: u32, angripare_bildad: f64, nu: f64) -> Result<Belagring, Nej> {
        if av == agare { return Err(Nej::EgenBas); }
        if self.belagring.is_some_and(|b| nu < b.slut) { return Err(Nej::RedanBelagrad); }
        if nu < self.fri_till { return Err(Nej::Skyddad); }
        if nu - angripare_bildad < 3.0 * DYGN { return Err(Nej::ForNybildad); }
        let tidigast = nu + 20.0 * TIMME;
        let mut start = (tidigast / DYGN).floor() * DYGN + self.timme as f64 * TIMME;
        if start < tidigast { start += DYGN; }
        let b = Belagring { av, start, slut: start + TIMME };
        self.belagring = Some(b);
        self.fri_till = b.slut + 5.0 * DYGN;
        Ok(b)
    }
    /// Buildings can be damaged only by the attacking clan, during the appointed hour.
    pub fn sarbar(&self, av: u32, nu: f64) -> bool { self.belagring.is_some_and(|b| b.av == av && nu >= b.start && nu < b.slut) }
}
pub const BAS_AVSTAND: f32 = 90.0;
/// Where a base may be built. There is no cap on the number of bases: the whole wilderness is open.
pub fn far_bygga_bas(p: glam::Vec2, andra: impl Iterator<Item = glam::Vec2>) -> bool {
    use crate::varld::*;
    let h = hojd(p.x, p.y);
    let jamnt = (0..8).all(|i| { let a = i as f32 * 0.785; (hojd(p.x + a.cos() * 14.0, p.y + a.sin() * 14.0) - h).abs() < 5.0 });
    h > 2.0 && jamnt && p.length() > KRIG_R * 0.75 && p.length() < VARLD_R - 80.0 && p.distance(LA) > 160.0
        && farled_fri(p)
        && (0..4).all(|i| p.distance(by(i)) > 200.0 && p.distance(REGION[i].mitt) > 90.0 && p.distance(dungeon(i)) > 60.0) && andra.into_iter().all(|q| q.distance(p) > BAS_AVSTAND)
}

pub const MARKNADSSKATT: u32 = 20; // every twentieth bris disappears

#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn falangmataren_gar_inte_att_mata() {
        let mut s = Samhalle::default();
        let fore = s.par[par(0, 1)];
        for i in 0..1000 { s.samarbete((1, 0), (2, 1), Gemensamt::Handel, i as f64); }
        assert!(s.par[par(0, 1)] - fore < 1.1, "two friends hardly move it");
        assert!(!s.samarbete((1, 0), (3, 0), Gemensamt::Raid, 0.0), "the same people does not count");
        for i in 0..200 { s.samarbete((10 + i, 0), (1000 + i, 1), Gemensamt::Dungeon, 0.0); }
        assert_eq!(s.relation(0, 1, 0.0), Relation::Allierade, "many different players make a difference");
        for _ in 0..12 { s.svek(1, 0, Svek::Ran); }
        assert_eq!(s.relation(0, 1, 0.0), Relation::Fientliga);
    }
    #[test]
    fn balansregeln_galler_bara_den_starkaste() {
        let mut s = Samhalle::default();
        for i in 0..3 { s.vindpelare[i].agare = Some(2); }
        assert_eq!(s.overmakt(), None);
        s.vindpelare[3].agare = Some(2);
        assert_eq!((s.balans(0, 2), s.balans(2, 0), s.balans(0, 1)), (1.15, 1.0, 1.0));
    }
    #[test]
    fn erovring_kraver_overtag() {
        let mut s = Samhalle::default();
        for _ in 0..1000 { assert!(s.erovra(0, [3, 3, 0, 0], 1.0, 0.0).is_none()); }
        let t = (0..1000).position(|_| s.erovra(0, [1, 0, 0, 0], 1.0, 0.0).is_some()).unwrap();
        assert!((40..60).contains(&t), "one alone needs {t} s");
        assert_eq!(s.vindpelare[0].agare, Some(0));
        let t = (0..1000).position(|_| s.erovra(0, [0, 500, 0, 0], 1.0, 0.0).is_some()).unwrap();
        assert!(t >= 6, "a horde must not take it at once: {t}");
        let fore = s.par[par(0, 1)];
        assert!(fore < Samhalle::default().par[par(0, 1)], "conquest lowers trust");
        s.befria(0.0);
        assert!((0..1000).all(|_| s.erovra(0, [0, 0, 9, 0], 1.0, 5.0).is_none()), "vapenvila");
    }
    #[test]
    fn varldens_cykel() {
        let mut s = Samhalle::default();
        for i in 0..4 { assert!(!s.gap); assert!(s.vack(i)); assert!(!s.vack(i)); }
        assert!(s.gap);
        s.befria(100.0);
        assert_eq!(s.relation(0, 1, 200.0), Relation::Allierade);
        let mut nu = 100.0 + 3.0 * DYGN + 1.0;
        for _ in 0..200 { s.ticka(nu, 1.0); nu += TIMME; }
        assert_eq!((s.gap, s.vackta, s.cykel), (false, [false; 4], 2));
    }
    #[test]
    fn skottpengar_kan_inte_skapa_pengar() {
        for b in [0, 3, 100, 5000] { assert!(skottpengar(b) <= b); }
        let mut b = Brott::default();
        b.begatt(0.0); assert!(b.markt(1700.0) && !b.markt(1900.0));
        b.begatt(0.0); assert!(b.markt_till > 3600.0, "repeated crimes are punished harder");
    }
    #[test]
    fn belagring_kan_inte_overrumpla() {
        let mut b = Basskydd { timme: 19, ..Default::default() };
        assert_eq!(b.forklara(5, 5, -1e9, 0.0), Err(Nej::EgenBas));
        assert_eq!(b.forklara(6, 5, 0.0, 10.0), Err(Nej::ForNybildad), "skenklaner stoppas");
        let g = b.forklara(6, 5, -1e9, 10.0 * TIMME).unwrap();
        assert!(g.start >= 30.0 * TIMME && (g.start / TIMME) % 24.0 == 19.0);
        assert_eq!(b.forklara(7, 5, -1e9, 11.0 * TIMME), Err(Nej::RedanBelagrad));
        assert!(!b.sarbar(6, g.start - 1.0) && b.sarbar(6, g.start + 1.0) && !b.sarbar(7, g.start + 1.0) && !b.sarbar(6, g.slut));
        assert_eq!(b.forklara(7, 5, -1e9, g.slut + DYGN), Err(Nej::Skyddad), "rest afterwards");
    }
    #[test]
    fn baser_har_inget_tak_men_kraver_plats() {
        let mut baser: Vec<glam::Vec2> = vec![];
        for i in -14..14 { for j in -14..14 { let p = glam::vec2(i as f32 * 95.0, j as f32 * 95.0); if far_bygga_bas(p, baser.iter().copied()) { baser.push(p); } } }
        assert!(baser.len() > 100, "{}", baser.len());
        assert!(!far_bygga_bas(baser[0] + glam::vec2(5.0, 0.0), baser.iter().copied()));
        assert!(!far_bygga_bas(crate::varld::by(0), std::iter::empty()));
    }
    #[test]
    fn ran_ar_aldrig_en_pengamaskin() { for d in [100.0, 800.0, 2000.0] { let v = karavan_varde(d); assert!(ran_byte(v) < v); assert!(ran_byte(v) < KARAVAN_INSATS, "friends gain by robbing each other"); } }
}
