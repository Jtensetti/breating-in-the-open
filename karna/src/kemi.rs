//! Världens kemi.
//!
//! Ingenting i spelet har en egen "vad händer om"-kod. Allt (mark, spelare, monster, dörrar, murar,
//! knutar) har ett `Material` och ett `Tillstand`, och `paverka` är den enda platsen där
//! element möter materia. Ny sak i världen = ny rad data, inte ny kod.
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum El { Luft, Eld, Vatten, Kold, Blixt }
impl El {
    pub const ALLA: [El; 5] = [El::Luft, El::Eld, El::Vatten, El::Kold, El::Blixt];
    pub fn fran(n: u8) -> El { El::ALLA[(n as usize).min(4)] }
}

/// Fasta egenskaper. Ändras aldrig under spelet.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Material {
    /// Hur länge det kan brinna, sekunder. 0 = brinner inte.
    pub bransle: f32,
    /// Leder blixt även torrt (metall).
    pub leder: bool,
    /// Är gjort av is: eld förstör det i stället för att tända det.
    pub is: bool,
    /// Glöder av sig självt. Går bara sönder av nedkylning + slag, eller en ramm.
    pub glodande: bool,
    /// Brinner för evigt tills något släcker det.
    pub evig_eld: bool,
    /// Väntar på en laddning.
    pub laddbar: bool,
    /// Kan bli blött och frysa fast.
    pub vater: bool,
    /// Vikt. Avgör knuffar. Över `KOLOSS` fryser den aldrig fast.
    pub massa: f32,
}
pub const KOLOSS: f32 = 50.0;
const BAS: Material = Material { bransle: 0.0, leder: false, is: false, glodande: false, evig_eld: false, laddbar: false, vater: true, massa: 1.0 };
pub const KOTT: Material = Material { bransle: 4.0, ..BAS };
pub const RUSTAD: Material = Material { bransle: 2.0, leder: true, massa: 1.6, ..BAS };
pub const TUNGT: Material = Material { bransle: 4.0, massa: 6.0, ..BAS };
pub const JATTE: Material = Material { bransle: 3.0, massa: 80.0, ..BAS };
pub const STENJATTE: Material = Material { massa: 200.0, ..BAS };
pub const TRA: Material = Material { bransle: 14.0, massa: 100.0, ..BAS };
pub const RANKA: Material = Material { bransle: 3.0, massa: 100.0, ..BAS };
pub const STEN: Material = Material { vater: false, massa: 1000.0, ..BAS };
pub const IS: Material = Material { is: true, vater: false, massa: 1000.0, ..BAS };
pub const SLAGG: Material = Material { glodande: true, vater: false, massa: 1000.0, ..BAS };
pub const GLODKNUT: Material = Material { evig_eld: true, vater: false, massa: 1000.0, ..BAS };
pub const GNISTKNUT: Material = Material { laddbar: true, vater: false, massa: 1000.0, ..BAS };

/// Det som ändras. Alla värden är sekunder kvar.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Tillstand {
    pub brand: f32,
    pub blot: f32,
    pub frusen: f32,
    pub kyla: f32,
    pub stel: f32,
    /// Spröd: nedkylt glödande material som kan krossas.
    pub skor: f32,
    /// Skydd mot att frysas igen direkt.
    pub tinad: f32,
}
pub mod flagga {
    pub const BRAND: u16 = 1;
    pub const BLOT: u16 = 2;
    pub const FRUSEN: u16 = 4;
    pub const KYLA: u16 = 8;
    pub const STEL: u16 = 16;
    pub const SKOR: u16 = 32;
}
impl Tillstand {
    pub fn flaggor(&self) -> u16 {
        let f = |v: f32, b: u16| if v > 0.0 { b } else { 0 };
        f(self.brand, 1) | f(self.blot, 2) | f(self.frusen, 4) | f(self.kyla, 8) | f(self.stel, 16) | f(self.skor, 32)
    }
    /// Låt tiden gå. Returnerar brandskada.
    pub fn ticka(&mut self, dt: f32) -> f32 {
        let skada = BRANDSKADA * self.brand.min(dt).max(0.0);
        for v in [&mut self.brand, &mut self.blot, &mut self.kyla, &mut self.stel, &mut self.skor, &mut self.tinad] { *v = (*v - dt).max(0.0); }
        if self.frusen > 0.0 { self.frusen = (self.frusen - dt).max(0.0); if self.frusen == 0.0 { self.tinad = 2.0; } }
        skada
    }
    pub fn last(&self) -> bool { self.frusen > 0.0 || self.stel > 0.0 }
}
pub const BRANDSKADA: f32 = 4.0;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Handelse { Brand, Tinade, Anga, Blot, Slackt, Fryst, Trog, Kyla, Kedja, Stot, Knuff, Flakt, Skor, Bruten, Kross, Inget }

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Utfall { pub skada: f32, pub vad: Handelse, pub bruten: bool }
const fn ut(skada: f32, vad: Handelse) -> Utfall { Utfall { skada, vad, bruten: false } }
const BROTT: Utfall = Utfall { skada: 0.0, vad: Handelse::Bruten, bruten: true };

/// Den enda regeln för element mot materia. `person` = styrd av en människa.
pub fn paverka(m: &Material, t: &mut Tillstand, el: El, person: bool) -> Utfall {
    use Handelse::*;
    match el {
        El::Eld => {
            if m.is { return BROTT; }
            if m.glodande || m.evig_eld { t.skor = 0.0; return ut(0.0, Inget); }
            if t.frusen > 0.0 { t.frusen = 0.0; t.blot = 4.0; t.tinad = 2.0; return ut(0.0, Tinade); }
            if t.blot > 0.0 { t.blot = 0.0; return ut(0.0, Anga); }
            if m.bransle > 0.0 { t.brand = t.brand.max(m.bransle); t.kyla = 0.0; return ut(6.0, Brand); }
            ut(0.0, Inget)
        }
        El::Vatten => {
            if m.evig_eld { return BROTT; }
            if m.glodande { t.skor = 9.0; return ut(0.0, Skor); }
            if t.brand > 0.0 { t.brand = 0.0; t.blot = 6.0; return ut(0.0, Anga); }
            if m.vater { t.blot = 8.0; return ut(0.0, Blot); }
            ut(0.0, Inget)
        }
        El::Kold => {
            if m.evig_eld { return BROTT; }
            if m.glodande { t.skor = 9.0; return ut(0.0, Skor); }
            if t.brand > 0.0 { t.brand = 0.0; return ut(0.0, Slackt); }
            if !m.vater { return ut(0.0, Inget); }
            if t.blot > 0.0 || t.kyla > 0.0 {
                let blot = t.blot > 0.0;
                t.blot = 0.0;
                if m.massa >= KOLOSS { t.kyla = 5.0; return ut(8.0, Trog); }
                if t.tinad > 0.0 { t.kyla = 3.0; return ut(4.0, Kyla); }
                t.kyla = 0.0;
                t.frusen = if person { 0.5 } else if blot { 4.5 } else { 2.2 };
                return ut(5.0, Fryst);
            }
            t.kyla = 4.0;
            ut(4.0, Kyla)
        }
        El::Blixt => {
            if m.laddbar { return BROTT; }
            if m.massa >= 1000.0 { return ut(0.0, Inget); }
            let trog = person || m.massa >= KOLOSS;
            if t.blot > 0.0 { t.blot = 0.0; t.stel = if trog { 0.4 } else { 1.4 }; return ut(22.0, Kedja); }
            if m.leder { t.stel = if trog { 0.4 } else { 1.2 }; return ut(17.0, Kedja); }
            t.stel = if trog { 0.0 } else { 0.4 };
            ut(9.0, Stot)
        }
        El::Luft => {
            if t.brand > 0.0 { t.brand += 1.5; return ut(0.0, Flakt); }
            ut(0.0, Knuff)
        }
    }
}

/// Ett slag eller en ramm. `tyngd` 1 = vanligt slag, 2 = tungt, 10 = ramm av något stort.
pub fn slag(m: &Material, t: &mut Tillstand, bas: f32, tyngd: f32) -> Utfall {
    if m.is { return if tyngd >= 2.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if m.glodande { return if tyngd >= 10.0 || t.skor > 0.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if m.evig_eld || m.laddbar { return if tyngd >= 10.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if t.frusen > 0.0 { t.frusen = 0.0; t.tinad = 2.0; return ut(bas * 2.5, Handelse::Kross); }
    ut(bas, Handelse::Inget)
}

/// Hur långt blixten hoppar mellan blöta eller ledande mål.
pub const KEDJA: f32 = 9.0;

// ---- Marken följer samma regler, som rutor på 2 x 2 meter ----
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[repr(u8)]
pub enum Mark { Gras, Ljung, Sno, Aska, Sand, Sten, Vatten, Lava, Tra, Moss }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum Falt { Eld, Blott, Is, Kol, Anga, Kvav }
impl Falt { pub fn fran(n: u8) -> Falt { [Falt::Eld, Falt::Blott, Falt::Is, Falt::Kol, Falt::Anga, Falt::Kvav][(n as usize).min(5)] } }
pub const RUTA: f32 = 2.0;

impl Mark {
    pub fn brinner(self) -> bool { matches!(self, Mark::Gras | Mark::Ljung | Mark::Tra | Mark::Moss) }
    /// Material som kan tas med ett verktyg inom räckhåll.
    pub fn material(self) -> Option<El> {
        match self { Mark::Sno => Some(El::Kold), Mark::Vatten => Some(El::Vatten), Mark::Lava => Some(El::Eld), _ => None }
    }
}
/// Vad en ruta blir när ett element träffar den: (nytt fält, sekunder). `Some(None)` = fältet tas bort.
pub fn paverka_mark(m: Mark, nu: Option<Falt>, el: El) -> Option<Option<(Falt, f32)>> {
    use Falt::*;
    match (el, nu) {
        (El::Eld, Some(Blott)) => Some(Some((Anga, 7.0))),
        (El::Eld, Some(Is)) => Some(if m == Mark::Vatten { None } else { Some((Blott, 12.0)) }),
        (El::Eld, Some(Kol | Eld | Anga | Kvav)) => None,
        (El::Eld, None) if m.brinner() => Some(Some((Eld, 6.0))),
        (El::Vatten | El::Kold, Some(Eld)) => Some(Some(if el == El::Vatten { (Anga, 8.0) } else { (Kol, 40.0) })),
        (El::Vatten, None | Some(Kol)) if m == Mark::Lava => Some(Some((Anga, 8.0))),
        (El::Vatten, None | Some(Kol)) if m != Mark::Vatten => Some(Some((Blott, 20.0))),
        (El::Kold, Some(Anga)) => Some(Some((Blott, 12.0))),
        (El::Kold, Some(Blott)) => Some(Some((Is, 25.0))),
        (El::Kold, None) if m == Mark::Vatten => Some(Some((Is, 30.0))),
        (El::Luft, Some(Anga | Kvav)) => Some(None),
        _ => None,
    }
}
/// Ånga kräver kondens innan den kan tappas på flaska.
pub fn falt_material(f: Falt) -> Option<El> {
    match f { Falt::Eld => Some(El::Eld), Falt::Blott => Some(El::Vatten), Falt::Is => Some(El::Kold), _ => None }
}
/// Vad ett fält gör med den som står i det.
pub fn falt_verkan(f: Falt) -> Option<El> {
    match f { Falt::Eld => Some(El::Eld), Falt::Blott => Some(El::Vatten), _ => None }
}
pub const ANGA_LAKER: f32 = 5.0; // hp per sekund, till alla som står i den

#[cfg(test)]
mod test {
    use super::*;
    fn t() -> Tillstand { Tillstand::default() }

    /// Varje kemiregel i SPELET.md, för spelare, folk, djur och fiender.
    #[test]
    fn samma_regler_for_alla() {
        for (namn, m, person) in [("spelare", KOTT, true), ("folk", KOTT, false), ("djur", KOTT, false), ("fiende", KOTT, false), ("rustad", RUSTAD, false)] {
            let mut s = t();
            assert_eq!(paverka(&m, &mut s, El::Eld, person).vad, Handelse::Brand, "{namn}");
            assert_eq!(paverka(&m, &mut s, El::Vatten, person).vad, Handelse::Anga, "{namn}: vatten på eld ger ånga");
            assert_eq!(s.brand, 0.0);
            assert_eq!(paverka(&m, &mut s, El::Kold, person).vad, Handelse::Fryst, "{namn}: köld på blött fryser");
            assert!(s.frusen <= if person { 0.5 } else { 4.5 });
            let u = slag(&m, &mut s, 10.0, 2.0);
            assert_eq!((u.skada, u.vad), (25.0, Handelse::Kross), "{namn}: krossas 2,5 gånger");
            let mut s = t();
            paverka(&m, &mut s, El::Vatten, person);
            let u = paverka(&m, &mut s, El::Blixt, person);
            assert_eq!(u.vad, Handelse::Kedja, "{namn}: blixt på blött kedjar");
            assert!(u.skada > paverka(&KOTT, &mut t(), El::Blixt, person).skada);
            let mut s = t();
            assert_eq!(paverka(&m, &mut s, El::Luft, person).vad, Handelse::Knuff);
            paverka(&m, &mut s, El::Eld, person);
            assert_eq!(paverka(&m, &mut s, El::Luft, person).vad, Handelse::Flakt, "{namn}: luft fläktar eld");
        }
    }
    #[test]
    fn spelare_kan_inte_frysas_om_och_om_igen() {
        let mut s = t();
        paverka(&KOTT, &mut s, El::Vatten, true);
        assert_eq!(paverka(&KOTT, &mut s, El::Kold, true).vad, Handelse::Fryst);
        s.ticka(0.6);
        paverka(&KOTT, &mut s, El::Vatten, true);
        assert_ne!(paverka(&KOTT, &mut s, El::Kold, true).vad, Handelse::Fryst);
    }
    #[test]
    fn kolosser_fryser_aldrig_fast() {
        let mut s = t();
        paverka(&JATTE, &mut s, El::Vatten, false);
        assert_eq!(paverka(&JATTE, &mut s, El::Kold, false).vad, Handelse::Trog);
        assert_eq!(s.frusen, 0.0);
    }
    /// Varje spärr går att lösa på minst två sätt.
    #[test]
    fn varje_sparr_har_minst_tva_losningar() {
        for (namn, m) in [("is", IS), ("glöd", GLODKNUT), ("slagg", SLAGG), ("gnist", GNISTKNUT)] {
            let mut n = 0;
            for el in El::ALLA { let mut s = t(); if paverka(&m, &mut s, el, false).bruten { n += 1; } else if slag(&m, &mut s, 10.0, 1.0).bruten { n += 1; } }
            if slag(&m, &mut t(), 10.0, 10.0).bruten { n += 1; }
            assert!(n >= 2, "{namn} har {n}");
        }
    }
    #[test]
    fn marken_foljer_kemin() {
        assert_eq!(paverka_mark(Mark::Gras, None, El::Eld), Some(Some((Falt::Eld, 6.0))));
        assert_eq!(paverka_mark(Mark::Gras, Some(Falt::Blott), El::Eld), Some(Some((Falt::Anga, 7.0))), "blött gräs brinner inte");
        assert!(matches!(paverka_mark(Mark::Gras, Some(Falt::Eld), El::Vatten), Some(Some((Falt::Anga, _)))));
        assert!(matches!(paverka_mark(Mark::Vatten, None, El::Kold), Some(Some((Falt::Is, _)))), "sjöar fryser till is");
        assert!(matches!(paverka_mark(Mark::Gras, Some(Falt::Blott), El::Kold), Some(Some((Falt::Is, _)))));
        assert_eq!(paverka_mark(Mark::Sten, None, El::Eld), None);
        assert_eq!(paverka_mark(Mark::Vatten, Some(Falt::Is), El::Eld), Some(None));
        assert_eq!(paverka_mark(Mark::Gras, Some(Falt::Anga), El::Luft), Some(None));
    }
    #[test]
    fn brand_gor_skada_och_slocknar() {
        let mut s = t();
        paverka(&KOTT, &mut s, El::Eld, false);
        let sum: f32 = (0..300).map(|_| s.ticka(1.0 / 30.0)).sum();
        assert!((sum - 16.0).abs() < 0.2, "{sum}");
        assert_eq!(s.brand, 0.0);
    }
}
