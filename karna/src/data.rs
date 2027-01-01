//! All content as data. A new creature, item or stone is a row here, not new code.
#![allow(non_upper_case_globals)]
use crate::kemi::*;
use serde::{Deserialize, Serialize};

/// Which side someone is on.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Lag { Folk(u8), Kvav, Vild, Ting }

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum Sort {
    Spelare, Folk, Vakt, Ledare, Foljare,
    Kvaving, Buse, Blasare, Skuggvakt, Stralare, Stenrygg, Sandval,
    Ragbock, Stenbagge, Flotare, Vindlopare, Jattebock,
    Slaggfadern, Gnistmodern, Isfadern, Glodfodd, Urandan,
    IsKnut, GlodKnut, SlaggKnut, GnistKnut, Dorr, Ranka, Kista, Vagn, Fro,
    Byggmur, Byggport, Byggtorn, Byggsmedja, Hjartsten,
}
impl Sort {
    pub const ANTAL: usize = 36;
    pub fn fran(n: u8) -> Sort { ALLA[(n as usize).min(ALLA.len() - 1)] }
    pub fn def(self) -> &'static Def { &DEF[self as usize] }
    pub fn boss(self) -> bool { matches!(self, Sort::Slaggfadern | Sort::Gnistmodern | Sort::Isfadern | Sort::Glodfodd | Sort::Urandan) }
    pub fn knut(self) -> bool { matches!(self, Sort::IsKnut | Sort::GlodKnut | Sort::SlaggKnut | Sort::GnistKnut) }
    pub fn bygge(self) -> bool { matches!(self, Sort::Byggmur | Sort::Byggport | Sort::Byggtorn | Sort::Byggsmedja | Sort::Hjartsten) }
}
const ALLA: [Sort; Sort::ANTAL] = {
    use Sort::*;
    [Spelare, Folk, Vakt, Ledare, Foljare, Kvaving, Buse, Blasare, Skuggvakt, Stralare, Stenrygg, Sandval, Ragbock, Stenbagge, Flotare, Vindlopare, Jattebock,
     Slaggfadern, Gnistmodern, Isfadern, Glodfodd, Urandan, IsKnut, GlodKnut, SlaggKnut, GnistKnut, Dorr, Ranka, Kista, Vagn, Fro, Byggmur, Byggport, Byggtorn, Byggsmedja, Hjartsten]
};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Hjarna {
    /// Stands still.
    Ingen,
    /// Chases and fights.
    Jagar,
    /// Keeps its distance and shoots.
    Skjuter,
    /// Grazes, flees from fire and fighting.
    Skygg,
    /// Walks its round and raises the alarm if it sees someone.
    Smygvakt,
    /// Wanders slowly and minds only the one who strikes first.
    Trog,
    /// The same brain as the robot players (`hjarna.rs`).
    Medspelare,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Form { Kon { r: f32, halv: f32 }, Cirkel { r: f32 }, /** A ring along the ground: jump over it. */ Ring { r: f32 }, Skott { fart: f32 }, Strale { r: f32 } }
/// An attack always gives warning for `sikta` seconds before it lands.
#[derive(Clone, Copy, Debug)]
pub struct Attack { pub form: Form, pub skada: f32, pub el: Option<El>, pub sikta: f32, pub vila: f32, pub rack: f32, pub knuff: f32 }
#[derive(Clone, Copy, Debug)]
pub struct Rid { pub tam: bool, /** How many people it takes to tame it. */ pub hjalp: u8, pub ga: f32, pub spring: f32, pub hopp: f32, pub simmar: bool, pub glider: bool, pub ramm: f32, pub sits: f32, pub platser: u8, pub ork: f32 }
impl Rid {
    /// Until the animal trusts the rider, leave room for a measured stop.
    pub fn first_trot(self) -> f32 { self.ga.min(14. / 3.6) }
}
pub struct Def {
    pub namn: [&'static str; 2], pub lag: Lag, pub hp: f32, pub r: f32, pub h: f32, pub material: Material, pub fart: f32,
    pub hjarna: Hjarna, pub syn: f32, pub attacker: &'static [Attack], pub rid: Option<Rid>, pub byte: &'static [(Sak, f32, u16)], pub fast: bool,
}
const fn a(form: Form, skada: f32, sikta: f32, vila: f32, rack: f32) -> Attack { Attack { form, skada, el: None, sikta, vila, rack, knuff: 6.0 } }
const fn ae(form: Form, skada: f32, sikta: f32, vila: f32, rack: f32, el: El) -> Attack { Attack { el: Some(el), ..a(form, skada, sikta, vila, rack) } }
use Form::*;
const KLOR: &[Attack] = &[a(Kon { r: 2.3, halv: 0.9 }, 9.0, 0.45, 1.5, 2.0)];
const KLUBBA: &[Attack] = &[a(Kon { r: 3.6, halv: 1.1 }, 22.0, 0.8, 1.9, 3.0), a(Cirkel { r: 4.2 }, 18.0, 1.0, 3.5, 3.2)];
const SPOTT: &[Attack] = &[ae(Skott { fart: 15.0 }, 10.0, 0.6, 2.4, 20.0, El::Vatten)];
const STRALE: &[Attack] = &[ae(Strale { r: 26.0 }, 26.0, 1.5, 3.0, 26.0, El::Eld)];
const HUGG: &[Attack] = &[a(Kon { r: 2.7, halv: 1.0 }, 14.0, 0.4, 1.2, 2.3)];
const STAMP: &[Attack] = &[a(Ring { r: 11.0 }, 24.0, 1.1, 3.2, 8.0), a(Kon { r: 7.0, halv: 0.9 }, 30.0, 1.0, 2.8, 6.0)];
const fn rid(tam: bool, hjalp: u8, ga: f32, spring: f32, hopp: f32, sits: f32) -> Rid { Rid { tam, hjalp, ga, spring, hopp, simmar: false, glider: false, ramm: 0.0, sits, platser: 1, ork: 0.0 } }

const T: Def = Def { namn: ["", ""], lag: Lag::Ting, hp: 1.0, r: 0.6, h: 1.8, material: KOTT, fart: 0.0, hjarna: Hjarna::Ingen, syn: 0.0, attacker: &[], rid: None, byte: &[], fast: false };
const KNUT: Def = Def { hp: 1e6, r: 1.2, h: 2.4, fast: true, ..T };
const M: Def = Def { lag: Lag::Kvav, hjarna: Hjarna::Jagar, syn: 20.0, ..T };
const BOSS: Def = Def { lag: Lag::Kvav, hp: 1500.0, r: 2.6, h: 6.0, material: JATTE, fart: 3.4, hjarna: Hjarna::Jagar, syn: 60.0, byte: &[(Sak::Djupglod, 1.0, 3)], ..T };

pub static DEF: [Def; Sort::ANTAL] = [
    Def { namn: ["Player", "Player"], lag: Lag::Folk(0), hp: 100.0, r: 0.4, h: 1.7, fart: crate::kropp::JOG, ..T },
    Def { namn: ["Villager", "Villager"], lag: Lag::Folk(0), hp: 60.0, r: 0.4, h: 1.7, fart: 2.0, hjarna: Hjarna::Skygg, ..T },
    Def { namn: ["Guard", "Guard"], lag: Lag::Folk(0), hp: 160.0, r: 0.45, h: 1.8, fart: 5.2, hjarna: Hjarna::Jagar, syn: 24.0, attacker: HUGG, material: RUSTAD, byte: &[(Sak::Bris, 1.0, 6)], ..T },
    Def { namn: ["Leader", "Leader"], lag: Lag::Folk(0), hp: 1e5, r: 0.5, h: 1.9, ..T },
    Def { namn: ["Companion", "Companion"], lag: Lag::Folk(0), hp: 160.0, r: 0.4, h: 1.8, fart: 5.6, hjarna: Hjarna::Medspelare, syn: 30.0, ..T },
    Def { namn: ["Stifling", "Stifling"], hp: 38.0, r: 0.5, h: 1.2, fart: 5.0, attacker: KLOR, byte: &[(Sak::Bris, 0.9, 3), (Sak::Bar, 0.3, 1)], ..M },
    Def { namn: ["Grudgeback", "Grudgeback"], hp: 150.0, r: 1.0, h: 3.0, material: Material { leder: true, ..TUNGT }, fart: 4.2, attacker: KLUBBA, byte: &[(Sak::Bris, 1.0, 14), (Sak::Malm, 0.5, 2)],
        rid: Some(Rid { ork: 11.0, ramm: 20.0, ..rid(false, 1, 12./3.6, 25./3.6, 6.0, 2.7) }), ..M },
    Def { namn: ["Bellower", "Bellower"], hp: 46.0, r: 0.6, h: 1.6, fart: 3.6, hjarna: Hjarna::Skjuter, syn: 24.0, attacker: SPOTT, byte: &[(Sak::Bris, 1.0, 5), (Sak::Vass, 0.4, 1)], ..M },
    Def { namn: ["Shade Warden", "Shade Warden"], hp: 90.0, r: 0.5, h: 1.9, fart: 5.6, hjarna: Hjarna::Smygvakt, syn: 13.0, attacker: HUGG, byte: &[(Sak::Bris, 1.0, 8)], ..M },
    Def { namn: ["Beamer", "Beamer"], hp: 70.0, r: 0.8, h: 2.2, material: Material { leder: true, massa: 60.0, ..STENJATTE }, hjarna: Hjarna::Skjuter, syn: 26.0, attacker: STRALE, byte: &[(Sak::Malm, 1.0, 1)], ..M },
    Def { namn: ["Orrumbel", "Orrumbel"], lag: Lag::Vild, hp: 700.0, r: 3.2, h: 6.5, material: STENJATTE, fart: 3.0, hjarna: Hjarna::Trog, syn: 26.0, attacker: STAMP, byte: &[(Sak::Malm, 1.0, 10), (Sak::Dansten, 1.0, 4)],
        rid: Some(Rid { ork: 7.0, ramm: 40.0, platser: 5, ..rid(false, 1, 14./3.6, 25./3.6, 0.0, 6.4) }), ..M },
    Def { namn: ["Siltwhale", "Siltwhale"], lag: Lag::Vild, hp: 420.0, r: 2.6, h: 2.6, material: JATTE, fart: 7.5, hjarna: Hjarna::Trog, syn: 22.0, attacker: &[a(Cirkel { r: 5.0 }, 26.0, 1.2, 3.0, 4.0)], byte: &[(Sak::Dansten, 1.0, 5)],
        rid: Some(Rid { ork: 9.0, ramm: 30.0, platser: 3, ..rid(false, 1, 15./3.6, 25./3.6, 0.0, 2.4) }), ..M },
    Def { namn: ["Brindlehorn", "Brindlehorn"], lag: Lag::Vild, hp: 80.0, r: 0.8, h: 1.8, material: TUNGT, fart: 7.0, hjarna: Hjarna::Skygg, syn: 14.0, rid: Some(rid(true, 1, 26./3.6, 45./3.6, 9.5, 1.5)), ..T },
    Def { namn: ["Copperjaw", "Copperjaw"], lag: Lag::Vild, hp: 220.0, r: 1.1, h: 1.7, material: Material { massa: 12.0, ..RUSTAD }, fart: 4.0, hjarna: Hjarna::Trog, syn: 9.0, attacker: KLUBBA, rid: Some(Rid { ramm: 40.0, ..rid(true, 1, 21./3.6, 34./3.6, 5.0, 1.7) }), ..T },
    Def { namn: ["Gullump", "Gullump"], lag: Lag::Vild, hp: 140.0, r: 1.3, h: 1.4, material: TUNGT, fart: 3.0, hjarna: Hjarna::Skygg, syn: 6.0, rid: Some(Rid { simmar: true, platser: 2, ..rid(true, 1, 16./3.6, 26./3.6, 5.0, 1.4) }), ..T },
    Def { namn: ["Skerrick", "Skerrick"], lag: Lag::Vild, hp: 45.0, r: 0.6, h: 2.2, fart: 9.0, hjarna: Hjarna::Skygg, syn: 18.0, rid: Some(Rid { glider: true, ..rid(true, 2, 20./3.6, 30./3.6, 13.0, 1.9) }), ..T },
    Def { namn: ["Bellowram", "Bellowram"], lag: Lag::Vild, hp: 600.0, r: 1.8, h: 3.6, material: Material { massa: 40.0, ..TUNGT }, fart: 5.0, hjarna: Hjarna::Trog, syn: 12.0, attacker: KLUBBA, rid: Some(Rid { ramm: 45.0, platser: 2, ..rid(true, 5, 23./3.6, 39./3.6, 7.0, 3.1) }), ..T },
    Def { namn: ["Orrek, the Ever-Burning", "Orrek, the Ever-Burning"], attacker: &[ae(Ring { r: 14.0 }, 24.0, 1.3, 4.0, 14.0, El::Eld), a(Kon { r: 8.0, halv: 0.8 }, 28.0, 1.0, 2.4, 7.0)], ..BOSS },
    Def { namn: ["The Sparkmother", "The Sparkmother"], attacker: &[ae(Skott { fart: 14.0 }, 16.0, 0.8, 1.8, 30.0, El::Blixt), a(Cirkel { r: 8.0 }, 26.0, 1.3, 3.6, 7.0)], ..BOSS },
    Def { namn: ["The Icefather", "The Icefather"], attacker: &[ae(Kon { r: 11.0, halv: 0.7 }, 20.0, 1.1, 2.8, 10.0, El::Kold), a(Ring { r: 14.0 }, 26.0, 1.2, 4.2, 14.0)], ..BOSS },
    Def { namn: ["The Emberborn", "The Emberborn"], attacker: &[ae(Skott { fart: 13.0 }, 16.0, 0.8, 2.0, 30.0, El::Eld), a(Kon { r: 8.0, halv: 1.0 }, 26.0, 1.0, 2.6, 7.0)], ..BOSS },
    Def { namn: ["The First Breath", "The First Breath"], hp: 1000.0, r: 5.0, h: 13.0, material: STENJATTE, fart: 2.6, attacker: &[a(Ring { r: 20.0 }, 26.0, 1.5, 4.0, 18.0), a(Kon { r: 13.0, halv: 0.8 }, 32.0, 1.3, 3.0, 11.0), ae(Skott { fart: 13.0 }, 18.0, 0.9, 2.6, 40.0, El::Kold)],
        rid: Some(Rid { ork: 6.0, platser: 16, ..rid(false, 1, 0.0, 0.0, 0.0, 13.0) }), ..BOSS },
    Def { namn: ["Frozen Knot", "Frozen Knot"], material: IS, ..KNUT },
    Def { namn: ["Burning Knot", "Burning Knot"], material: GLODKNUT, ..KNUT },
    Def { namn: ["Molten Knot", "Molten Knot"], material: SLAGG, ..KNUT },
    Def { namn: ["Silent Knot", "Silent Knot"], material: GNISTKNUT, ..KNUT },
    Def { namn: ["Gate", "Gate"], material: STEN, r: 1.6, h: 6.0, ..KNUT },
    Def { namn: ["Choking Vine", "Choking Vine"], hp: 11.0, r: 1.5, h: 5.0, material: RANKA, fast: true, ..T },
    Def { namn: ["Chest", "Chest"], hp: 1e6, r: 0.7, h: 0.9, material: STEN, fast: true, ..T },
    Def { namn: ["Trade Wagon", "Trade Wagon"], hp: 500.0, r: 1.5, h: 2.4, material: Material { massa: 60.0, ..TRA }, fart: 3.4, ..T },
    Def { namn: ["Sigh", "Sigh"], hp: 1e6, r: 0.6, h: 1.0, material: STEN, ..T },
    Def { namn: ["Wall", "Wall"], hp: 600.0, r: 2.0, h: 4.0, material: TRA, fast: true, ..T },
    Def { namn: ["Gate", "Gate"], hp: 400.0, r: 2.0, h: 4.0, material: TRA, fast: true, ..T },
    Def { namn: ["Watchtower", "Watchtower"], hp: 500.0, r: 1.8, h: 8.0, material: TRA, hjarna: Hjarna::Skjuter, syn: 32.0, attacker: &[a(Skott { fart: 22.0 }, 14.0, 0.7, 1.8, 32.0)], fast: true, ..T },
    Def { namn: ["Forge", "Forge"], hp: 500.0, r: 2.4, h: 3.4, material: STEN, fast: true, ..T },
    Def { namn: ["Heartstone", "Heartstone"], hp: 1500.0, r: 1.2, h: 3.0, material: Material { massa: 900.0, ..STEN }, fast: true, ..T },
];

// ---- Saker ----
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub struct Sak(pub u16);
impl Sak {
    pub const Bris: Sak = Sak(0);
    pub const Tra: Sak = Sak(1);
    pub const Sten: Sak = Sak(2);
    pub const Malm: Sak = Sak(3);
    pub const Vass: Sak = Sak(4);
    pub const Frostglas: Sak = Sak(5);
    pub const Dansten: Sak = Sak(6);
    pub const Bar: Sak = Sak(7);
    pub const Djupglod: Sak = Sak(8);
    pub const Soppa: Sak = Sak(9);
    pub const Varmsoppa: Sak = Sak(10);
    pub const Kallsoppa: Sak = Sak(11);
    pub const Fro: Sak = Sak(12);
    pub const GRUND: u16 = 13;
    pub const fn rustning(inr: u8, plats: u8, niva: u8) -> Sak { Sak(100 + inr as u16 * 6 + plats as u16 * 3 + niva as u16) }
    /// (path, slot, tier)
    pub fn utr(self) -> Option<(u8, u8, u8)> { (100..124).contains(&self.0).then(|| { let n = self.0 - 100; ((n / 6) as u8, (n % 6 / 3) as u8, (n % 3) as u8) }) }
    pub fn giltig(self) -> bool { self.0 < Self::GRUND || self.utr().is_some() }
    pub fn mat(self) -> bool { matches!(self, Sak::Bar | Sak::Soppa | Sak::Varmsoppa | Sak::Kallsoppa) }
    pub fn namn(self) -> [String; 2] {
        // N-01 and I-01. Proper names, items and finishes follow their id when the language changes.
        const N: [&str; 13] = ["Breeze", "Timber", "Stone", "Ore", "Mere Reed", "Frostglass", "Thunderstone", "Berries", "Deepglow", "Soup", "Warming Soup", "Cooling Soup", "Sigh"];
        let namn = if let Some((i, p, n)) = self.utr() {
            let niva = ["Plain", "Fine", "Deepforged"][n as usize];
            let vad = [["Ward Armour", "Ward Hammer"], ["Weaver Cloak", "Weaver Staff"], ["Wind Garb", "Wind Spear"], ["Steamer Coat", "Steamer Ladle"]][i as usize][p as usize];
            format!("{niva} {vad}")
        } else {
            N.get(self.0 as usize).unwrap_or(&"?").to_string()
        };
        [namn.clone(), namn]
    }
}
/// The region's own goods. The other peoples need them.
pub const VARA: [Sak; 4] = [Sak::Malm, Sak::Vass, Sak::Frostglas, Sak::Dansten];

/// Recipes: (what, [what it costs]).
pub fn recept() -> Vec<(Sak, Vec<(Sak, u16)>)> {
    let mut v = vec![
        (Sak::Soppa, vec![(Sak::Bar, 3)]),
        (Sak::Varmsoppa, vec![(Sak::Bar, 2), (Sak::Malm, 1)]),
        (Sak::Kallsoppa, vec![(Sak::Bar, 2), (Sak::Frostglas, 1)]),
    ];
    for i in 0..4u8 {
        for p in 0..2u8 {
            // Always one material of your own and one foreign. That is why trade is needed.
            let (egen, annan) = (VARA[i as usize], VARA[(i as usize + 1 + p as usize) % 4]);
            v.push((Sak::rustning(i, p, 0), vec![(Sak::Tra, 4), (egen, 2)]));
            v.push((Sak::rustning(i, p, 1), vec![(Sak::rustning(i, p, 0), 1), (egen, 8), (annan, 6)]));
            v.push((Sak::rustning(i, p, 2), vec![(Sak::rustning(i, p, 1), 1), (annan, 12), (Sak::Djupglod, 6)]));
        }
    }
    v
}

/// The paths. The sum of what you carry, never a locked choice.
pub const INRIKTNING: [[&str; 2]; 4] = [["Ward", "Ward"], ["Weaver", "Weaver"], ["Windshot", "Windshot"], ["Steamer", "Steamer"]];
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Egenskaper { pub skada: f32, pub skydd: f32, pub handlag: f32, pub verkanskraft: f32, pub rackvidd: f32, pub lakning: f32, pub blick: f32, pub metall: bool, pub parera: f32 }
pub fn egenskaper(drakt: Option<Sak>, vapen: Option<Sak>) -> Egenskaper {
    let mut e = Egenskaper { skada: 1.0, skydd: 0.0, handlag: 1.0, verkanskraft: 1.0, rackvidd: 1.0, lakning: 1.0, blick: 1.0, metall: false, parera: 0.25 };
    for s in [drakt, vapen].into_iter().flatten() {
        let Some((i, p, n)) = s.utr() else { continue };
        let n = n as f32 + 1.0;
        match (i, p) {
            (0, 0) => { e.skydd += 0.12 + 0.07 * n; e.metall = true; e.blick += 2.0; }
            (0, _) => { e.skada += 0.2 * n; e.parera += 0.05 * n; e.blick += 1.0; }
            (1, 0) => { e.handlag += 0.15 * n; }
            (1, _) => { e.verkanskraft += 0.18 * n; }
            (2, 0) => { e.skydd += 0.04 * n; e.handlag += 0.08 * n; }
            (2, _) => { e.rackvidd += 0.25 * n; e.skada += 0.1 * n; }
            (3, 0) => { e.skydd += 0.05 * n; e.lakning += 0.15 * n; }
            (_, _) => { e.lakning += 0.3 * n; }
        }
    }
    e
}
/// Combined strength, for the protection of beginners.
pub fn styrka(drakt: Option<Sak>, vapen: Option<Sak>, fron: u16) -> f32 {
    [drakt, vapen].into_iter().flatten().filter_map(|s| s.utr()).map(|(_, _, n)| 1.0 + n as f32).sum::<f32>() + fron as f32 * 0.25
}
/// Seeds give hearts, larger containers and stamina in turn.
pub fn av_fron(n: u16) -> (f32, usize, f32) { let steg = n / 3; (100.0 + 20.0 * (steg.div_ceil(3)) as f32, 1 + ((steg + 1) / 3).min(2) as usize, 100.0 + 20.0 * (steg / 3) as f32) }

#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn veyr_namn_foljer_id_och_inte_sprak() {
        for s in (0..Sak::GRUND).chain(100..124).map(Sak) {
            let [sv, en] = s.namn();
            assert_eq!(sv, en);
            assert_ne!(sv, "?");
        }
        assert_eq!(Sak(105).namn()[0], "Deepforged Ward Hammer");
        for (id, namn) in [(6, "Grudgeback"), (10, "Orrumbel"), (11, "Siltwhale"), (12, "Brindlehorn"),
            (13, "Copperjaw"), (14, "Gullump"), (15, "Skerrick"), (16, "Bellowram"), (21, "The First Breath")] {
            assert_eq!(Sort::fran(id).def().namn, [namn; 2]);
        }
        for r in crate::varld::REGION {
            assert_eq!(r.namn[0], r.namn[1]);
            assert_eq!(r.folk[0], r.folk[1]);
        }
        for mall in &crate::instans::MALLAR { assert_eq!(mall.namn[0], mall.namn[1]); }
        assert_eq!(crate::instans::MALLAR[0].namn[0], "The Bellfoundry");
        assert_eq!(crate::instans::MALLAR[4].namn[0], "The Crucible of Kharoven");
    }
    #[test]
    fn tabellen_stammer() {
        for (i, s) in ALLA.iter().enumerate() { assert_eq!(*s as usize, i); assert!(!DEF[i].namn[0].is_empty() && !DEF[i].namn[1].is_empty()); }
        for (s, k) in recept() { assert!(s.giltig() && k.iter().all(|x| x.0.giltig() && x.1 > 0)); }
    }
    #[test]
    fn allt_som_ror_sig_gar_att_rida() {
        for d in DEF.iter().filter(|d| matches!(d.lag, Lag::Vild)) { assert!(d.rid.is_some(), "{}", d.namn[0]); }
        assert!(Sort::Buse.def().rid.is_some() && Sort::Urandan.def().rid.is_some());
    }
    #[test]
    fn varje_attack_forvarnas() { for d in &DEF { for a in d.attacker { assert!(a.sikta >= 0.4, "{}", d.namn[0]); } } }
    #[test]
    fn veteranen_ar_starkare_men_inte_oslagbar() {
        let v = egenskaper(Some(Sak::rustning(0, 0, 2)), Some(Sak::rustning(0, 1, 2)));
        assert!(v.skada <= 1.7 && v.skydd <= 0.4);
    }
}
