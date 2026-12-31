//! Allt som sägs mellan klient och server.
use crate::data::{Lag, Sak, Sort};
use crate::kemi::{El, Handelse, Tillstand};
use crate::kropp::{Indata, Kropp, Lage};
use crate::samhalle::{Belagring, Brott, Vindpelare};
use glam::{Vec2, Vec3, vec2, vec3};
use serde::{Deserialize, Serialize};

// Town walls, roof profiles and steps must agree on both peers.
pub const VERSION: u16 = 14;

/// An optional visual profile. The server keeps armour, names and pledges
/// separate. Wire tags are stable even if the order in a menu changes.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub enum Silhouette {
    #[default]
    Traveller,
    Ramfolk,
    Finfolk,
    Owlkin,
    Jackalfolk,
}

impl Silhouette {
    pub fn from_calling(calling: i32) -> Self {
        match calling {
            0 => Self::Ramfolk,
            1 => Self::Finfolk,
            2 => Self::Owlkin,
            3 => Self::Jackalfolk,
            _ => Self::Traveller,
        }
    }

    pub fn calling(self) -> i32 { self as i32 - 1 }
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum FranKlient {
    Logga { namn: String, nyckel: String, version: u16 },
    /// Ta med en karaktär från en annan värld. Bara om serverägaren tillåter det.
    Importera { namn: String, nyckel: String, data: Vec<u8> },
    Kmd(Kmd),
    /// Optional birthplace for a new character. Append to keep existing packet tags stable.
    StartAt { namn: String, nyckel: String, version: u16, origin: u8 },
    // The old unversioned Importera tag stays reserved for an explicit rejection.
    ImportAt { namn: String, nyckel: String, data: Vec<u8>, version: u16 },
    /// Sent alone after Framme so earlier workers can ignore this extension.
    Appearance(Silhouette),
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Kanal { Nara, Folk, Grupp, Klan, Varlden, Viska }
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum Kmd {
    ValjFolk(u8),
    Tillverka(Sak), Ata(Sak), Utrusta(Sak), TaAv(u8),
    Chatt { kanal: Kanal, till: String, text: String },
    Blockera(String), Rapportera { namn: String, text: String },
    GruppBjud(String), GruppJa, GruppLamna,
    /// Gå in i den dungeon eller raid du står vid. `fyll` = låt datorstyrda följeslagare fylla gruppen.
    GaIn { fyll: u8 }, GaUt,
    Kalla(u8), SkickaHem,
    KlanGrunda(String), KlanBjud(String), KlanJa, KlanLamna,
    BasGrunda, Bygg { sort: Sort, x: f32, z: f32, rot: f32 }, BasTimme(u8), Belagra(u32),
    BytBjud(String), BytLagg(Vec<(Sak, u32)>), BytKlar, BytAvbryt,
    Salj { sak: Sak, antal: u32, pris: u32 }, Kop { id: u64, antal: u32 }, SeMarknad,
    Karavan(u8), Duell(String), DuellJa,
    VaknaUpp, Exportera,
    /// Klienten är redo att byta till den nya servern.
    Framme,
    Arbete { nr: u8, svar: crate::uppdrag::Svar },
    /// Accept the current worker's offer. Only the island index comes from the client.
    Barter(u16),
}

/// The UI and the ledger both quote one unit of the worker's local material.
/// A timber-to-berries round trip always costs more than it returns.
pub fn barter_terms(island: usize) -> Option<(Sak, u16, Sak)> {
    crate::varld::OAR.get(island)?;
    let reward = crate::island_life::island_story(island).material;
    let (price, count) = match reward {
        Sak::Bar => (Sak::Tra, 1),
        Sak::Tra | Sak::Sten | Sak::Vass => (Sak::Bar, 2),
        Sak::Malm | Sak::Frostglas => (Sak::Bar, 4),
        _ => return None,
    };
    Some((price, count, reward))
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum TillKlient {
    Valkommen { id: u64, adress: String, token: u64 },
    /// Byt server utan laddningsskärm: anslut dit och släpp den gamla.
    Flytta { adress: String, token: u64 },
    Har { id: u64, tid: f64 },
    Ser(Box<Ser>), Borta(Vec<u32>),
    Falt(Vec<(i32, i32, Option<u8>)>),
    Fallda(Vec<(u32, bool)>),
    Hande(Hande),
    Jag(Box<JagMer>), Varlden(Box<VarldMer>),
    Instans(Option<u8>),
    Chatt { kanal: Kanal, fran: String, text: String },
    /// Text ur tabellen i `text.rs`, så att varje spelare får sitt språk.
    Sag { nyckel: String, arg: Vec<String> },
    Tal { vem: String, nyckel: String },
    Marknad(Vec<Bud>), Byte(Option<BytLage>),
    Karaktar(Vec<u8>),
    Nej(String),
    Back(crate::back::Back),
    RensaFalt,
    Journal(crate::uppdrag::Journal),
    Mote(Box<crate::mote::Mote>),
    /// Only sent to peers that announced Appearance on this connection.
    Dressed(Box<Ser>, Silhouette),
    /// Nearby harvests. A reset begins a replacement after entry or handoff.
    Coppice { reset: bool, changes: Vec<(u64,bool)> },
}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Bud { pub id: u64, pub sak: u16, pub antal: u32, pub pris: u32, pub saljare: String, pub egen: bool }
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct BytLage { pub med: String, pub mitt: Vec<(Sak, u32)>, pub ditt: Vec<(Sak, u32)>, pub jag_klar: bool, pub du_klar: bool }
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Ser { pub alias: u32, pub id: u64, pub sort: Sort, pub namn: String, pub lag: Lag, pub drakt: u16, pub vapen: u16, pub rider: Option<Sort>, pub klan: String, pub grupp: u32, pub markt: bool, pub fientlig: bool, pub pos: Vec3, pub bo: Option<Boende> }
/// A resident with a permanent place in the world. The seed never changes.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Boende { pub seed: u32, pub syssla: Syssla }
/// What a resident is doing right now, by world time.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum Syssla { #[default] Walk, Sleep, Cook, Guard, Talk, Eat, Hammer, Chop, Weave, Wash, Feed, Saw, Carve, Store }
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum Hande {
    Stopp { alias: u32, nr: u32, pos: Vec3 },
    Puff { alias: u32, nr: u32, fran: Vec3, vel: Vec3, el: El, kraft: f32, kvar: f32 },
    Skott { fran: Vec3, dir: Vec3, fart: f32, el: Option<El> },
    Strale { fran: Vec3, till: Vec3 },
    Traff { alias: u32, skada: u16, vad: Handelse, kritisk: bool },
    Small { pos: Vec3, vad: Handelse },
    Ring { pos: Vec3, r: f32 },
    Dog { alias: u32 },
    Fyllde { alias: u32, el: Option<El> },
}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct JagMer { pub namn: String, pub folk: u8, pub valt: bool, pub saker: Vec<(Sak, u32)>, pub drakt: Option<Sak>, pub vapen: Option<Sak>, pub fron: u16, pub brott: Brott, pub klan: u32, pub klannamn: String, pub grupp: Vec<(u64, String)>, pub gruppid: u32, pub tam: Option<Sort>, pub klarat: u16,
    #[serde(default)] pub duell: u64, #[serde(default)] pub blockerade: Vec<String>, #[serde(default)] pub suckar: Vec<u16>, #[serde(default)] pub hem: Vec3 }
impl JagMer {
    pub fn antal(&self, s: Sak) -> u32 { self.saker.iter().find(|x| x.0 == s).map_or(0, |x| x.1) }
    pub fn styrka(&self) -> f32 { crate::data::styrka(self.drakt, self.vapen, self.fron) }
    /// Den som inte valt folk än är inte part i någon strid.
    pub fn part(&self, id: u64, nu: f64) -> Option<crate::strid::Part> { self.valt.then(|| crate::strid::Part { folk: self.folk, grupp: self.gruppid, klan: self.klan, styrka: self.styrka(), markt: self.brott.markt(nu), duell: self.duell, id }) }
}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct VarldMer { #[serde(default)] pub fyrar: Vec<u8>, pub klapp: Option<bool>, pub par: [f32; 6], pub vindpelare: [Vindpelare; 5], pub vackta: [bool; 4], pub gap: bool, #[serde(default)] pub released: u16, pub utandning: bool, pub overmakt: Option<u8>, pub cykel: u32, pub baser: Vec<(u32, String, Vec2, Option<Belagring>)>, pub inloggade: u32 }

/// Hela den egna kroppen, skickas i varje läge så att klienten kan rätta sin förutsägelse.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct JagLage {
    pub kropp: Kropp, pub hp: f32, pub maxhp: f32, pub kit: crate::verktyg::Faltkit, pub st: Tillstand,
    pub matt: f32, pub ater: f32, pub rider: Option<Sort>, pub tamjer: f32, pub strid: bool, pub tryck: f32, pub fast: u64, pub nere: f32, pub maxork: f32, pub orkfaktor: f32,
}

// ---- Andra varelsers lägen: 14 byte var ----
pub mod bitar {
    pub const PARERAR: u16 = 1 << 9;
    pub const ATER: u16 = 1 << 10;
    pub const LAGE: u16 = 6;
    pub const ATTACK: u16 = 11;
    pub const SPARR: u16 = 13;
    // En spelare eller följare har inga bossknutar. Dela tre bitar med
    // spärren. Fasens översta bit skiljer verktyg från en riktig spärr.
    pub const VERKTYG: u8 = 128;
}
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Rorelse { pub alias: u32, pub pos: Vec3, pub yaw: f32, pub hp: f32, pub flaggor: u16, /** Tid kvar till attacken träffar, i trettiondelar. */ pub fas: u8 }
pub const KVAR_PAKET: usize = 1160;
impl Rorelse {
    pub fn lage(&self) -> Lage { Lage::fran((self.flaggor >> bitar::LAGE & 7) as u8) }
    /// Vilken attack som laddas (index) och hur länge det är kvar.
    pub fn attack(&self) -> Option<(usize, f32)> { let a = self.flaggor >> bitar::ATTACK & 3; (a > 0).then(|| (a as usize - 1, (self.fas & !bitar::VERKTYG) as f32 / 30.0)) }
    /// 0–3 = is, glöd, slagg, gnist. None = ingen sköld uppe.
    pub fn verktyg(&self) -> u8 {
        if self.fas & bitar::VERKTYG != 0 { (self.flaggor >> bitar::SPARR & 7) as u8 } else { 0 }
    }
    pub fn sparr(&self) -> Option<u8> { if self.fas & bitar::VERKTYG != 0 { return None; } let s = self.flaggor >> bitar::SPARR & 7; (s > 0).then(|| s as u8 - 1) }
}
pub const MAX_RORELSER: usize = 62;
pub fn skriv_lage(tick: u32, tid: f64, ack: u32, jag: &JagLage, r: &[Rorelse]) -> Vec<u8> {
    let mut v = Vec::with_capacity(200 + r.len() * 15);
    v.extend(tick.to_le_bytes());
    v.extend(tid.to_le_bytes());
    v.extend(ack.to_le_bytes());
    let j = postcard::to_allocvec(jag).unwrap();
    v.push(j.len() as u8);
    v.extend(j);
    let m = jag.kropp.pos;
    for x in r {
        let a = x.alias.to_le_bytes();
        v.extend(&a[..3]);
        for d in [x.pos.x - m.x, x.pos.y - m.y, x.pos.z - m.z] { v.extend(((d * 32.0).clamp(-32767.0, 32767.0) as i16).to_le_bytes()); }
        v.push((x.yaw.rem_euclid(std::f32::consts::TAU) / std::f32::consts::TAU * 256.0) as u8);
        v.push(if x.hp <= 0.0 { 0 } else { (x.hp * 255.0).clamp(1.0, 255.0) as u8 });
        v.extend(x.flaggor.to_le_bytes());
        v.push(x.fas);
    }
    v
}
pub struct Lagesbild { pub tick: u32, pub tid: f64, pub ack: u32, pub jag: JagLage, pub andra: Vec<Rorelse> }
pub fn las_lage(p: &[u8]) -> Option<Lagesbild> {
    let tick = u32::from_le_bytes(p.get(..4)?.try_into().ok()?);
    let tid = f64::from_le_bytes(p.get(4..12)?.try_into().ok()?);
    let ack = u32::from_le_bytes(p.get(12..16)?.try_into().ok()?);
    let n = *p.get(16)? as usize;
    let jag: JagLage = postcard::from_bytes(p.get(17..17 + n)?).ok()?;
    let m = jag.kropp.pos;
    let andra = p[17 + n..].chunks_exact(14).map(|c| {
        let i = |k: usize| i16::from_le_bytes([c[k], c[k + 1]]) as f32 / 32.0;
        Rorelse { alias: u32::from_le_bytes([c[0], c[1], c[2], 0]), pos: m + vec3(i(3), i(5), i(7)), yaw: c[9] as f32 / 256.0 * std::f32::consts::TAU, hp: c[10] as f32 / 255.0, flaggor: u16::from_le_bytes([c[11], c[12]]), fas: c[13] }
    }).collect();
    Some(Lagesbild { tick, tid, ack, jag, andra })
}

/// Indata skickas med de senaste stegen upprepade, så att ett tappat paket inte märks.
pub fn skriv_indata(seq: u32, senaste: &[Indata]) -> Vec<u8> {
    let n = senaste.len().min(12);
    let mut v = Vec::with_capacity(5 + n * 7);
    v.extend(seq.to_le_bytes());
    v.push(n as u8);
    for i in &senaste[senaste.len() - n..] { let q = kvantisera(i); v.extend(q); }
    v
}
pub fn kvantisera(i: &Indata) -> [u8; 7] {
    let y = (i.yaw.rem_euclid(std::f32::consts::TAU) / std::f32::consts::TAU * 65536.0) as u32 as u16;
    let k = i.knappar.to_le_bytes();
    [(i.dir.x * 100.0) as i8 as u8, (i.dir.y * 100.0) as i8 as u8, y as u8, (y >> 8) as u8, (i.pitch * 80.0) as i8 as u8, k[0], k[1]]
}
pub fn avkvantisera(c: &[u8]) -> Indata {
    Indata { dir: vec2(c[0] as i8 as f32, c[1] as i8 as f32) / 100.0, yaw: u16::from_le_bytes([c[2], c[3]]) as f32 / 65536.0 * std::f32::consts::TAU, pitch: c[4] as i8 as f32 / 80.0, knappar: u16::from_le_bytes([c[5], c[6]]) }.tvatta()
}
/// (sekvensnummer för sista steget, stegen i ordning)
pub fn las_indata(p: &[u8]) -> Option<(u32, Vec<Indata>)> {
    let seq = u32::from_le_bytes(p.get(..4)?.try_into().ok()?);
    let n = *p.get(4)? as usize;
    if n > 12 || p.len() < 5 + n * 7 { return None; }
    Some((seq, p[5..5 + n * 7].chunks_exact(7).map(avkvantisera).collect()))
}
pub fn pack<T: Serialize>(t: &T) -> Vec<u8> { postcard::to_allocvec(t).unwrap() }
pub fn packa_upp<'a, T: Deserialize<'a>>(b: &'a [u8]) -> Option<T> { postcard::from_bytes(b).ok() }

#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn appearance_is_a_separate_optional_v7_message() {
        for id in 0..4 {
            let look = Silhouette::from_calling(id);
            let wire = pack(&FranKlient::Appearance(look));
            assert_eq!(wire, [5, (id + 1) as u8]);
            assert_eq!(look.calling(), id);
            assert_eq!(packa_upp(&wire), Some(FranKlient::Appearance(look)));
        }
        for id in [i32::MIN, -2, -1, 4, 255, i32::MAX] {
            assert_eq!(Silhouette::from_calling(id), Silhouette::Traveller);
        }
        assert_eq!(packa_upp::<FranKlient>(&[5]), None);
        assert_eq!(packa_upp::<FranKlient>(&[5, 5]), None);
        assert_eq!(packa_upp::<FranKlient>(&[5, 255, 1]), None);
        assert_eq!(pack(&FranKlient::Kmd(Kmd::ValjFolk(3))), [2, 0, 3]);
    }

    #[test]
    fn lagen_overlever_resan() {
        let mut jag = JagLage { hp: 80.0, rider: Some(Sort::Ragbock), ..Default::default() };
        jag.kropp.pos = vec3(900.0, 12.0, -400.0);
        let r: Vec<_> = (0..MAX_RORELSER as u32).map(|i| Rorelse { alias: 70_000 + i, pos: jag.kropp.pos + vec3(i as f32, -3.0, 90.0), yaw: 1.0, hp: 0.5, flaggor: 0b010_01_0_0_011_000101, fas: 9 }).collect();
        let b = skriv_lage(5, 77.5, 9, &jag, &r);
        assert!(b.len() < 1160, "{} byte", b.len());
        let l = las_lage(&b).unwrap();
        assert_eq!((l.tick, l.ack, l.jag, l.andra.len()), (5, 9, jag, r.len()));
        assert!(l.andra.iter().zip(&r).all(|(a, b)| a.alias == b.alias && a.pos.distance(b.pos) < 0.06 && (a.yaw - b.yaw).abs() < 0.03));
        assert_eq!((l.andra[0].lage(), l.andra[0].attack(), l.andra[0].sparr()), (Lage::Klattra, Some((0, 0.3)), Some(1)));
    }
    /// Inget i protokollet tar slut när många spelar: nummer rymmer miljarder.
    #[test]
    fn protokollet_har_inget_tak_for_antalet_spelare() {
        for id in [1u64, 70_000, 5_000_000_000, 1 << 61] {
            let m = vec![TillKlient::Valkommen { id, adress: "a:1".into(), token: 1 }, TillKlient::Har { id, tid: 1.0 }];
            assert_eq!(packa_upp::<Vec<TillKlient>>(&pack(&m)).unwrap(), m);
        }
    }
    #[test]
    fn indata_gar_inte_att_blasa_upp() {
        let i = avkvantisera(&[127, 127, 0, 0, 127, 255, 255]);
        assert!(i.dir.length() <= 1.0001 && i.pitch <= 1.5);
        assert!(las_indata(&[0, 0, 0, 0, 200, 1, 2]).is_none() && las_indata(&[]).is_none() && las_lage(&[1; 40]).is_none());
        let a = Indata { dir: vec2(0.6, -0.8), yaw: 2.0, pitch: -0.3, knappar: 0x305 };
        let (s, v) = las_indata(&skriv_indata(44, &[a; 20])).unwrap();
        assert!(s == 44 && v.len() == 12 && (v[0].yaw - 2.0).abs() < 0.001 && v[0].knappar == 0x305);
    }
}
