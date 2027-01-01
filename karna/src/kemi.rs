//! The chemistry of the world.
//!
//! Nothing in the game has "what happens if" code of its own. Everything (ground, players, monsters, doors, walls,
//! knots) has a `Material` and a `Tillstand`, and `paverka` is the only place where
//! element meets matter. A new thing in the world = a new row of data, not new code.
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum El { Luft, Eld, Vatten, Kold, Blixt }
impl El {
    pub const ALLA: [El; 5] = [El::Luft, El::Eld, El::Vatten, El::Kold, El::Blixt];
    pub fn fran(n: u8) -> El { El::ALLA[(n as usize).min(4)] }
}

/// Fixed properties. Never change during play.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Material {
    /// How long it can burn, in seconds. 0 = does not burn.
    pub bransle: f32,
    /// Conducts lightning even when dry (metal).
    pub leder: bool,
    /// Is made of ice: fire destroys it instead of lighting it.
    pub is: bool,
    /// Glows by itself. Breaks only from cooling and a blow, or a ram.
    pub glodande: bool,
    /// Burns for ever until something puts it out.
    pub evig_eld: bool,
    /// Waits for a charge.
    pub laddbar: bool,
    /// Can get wet and freeze fast.
    pub vater: bool,
    /// Weight. Decides pushes. Above `KOLOSS` it never freezes fast.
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

/// What changes. All values are seconds left.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Tillstand {
    pub brand: f32,
    pub blot: f32,
    pub frusen: f32,
    pub kyla: f32,
    pub stel: f32,
    /// Brittle: cooled glowing material that can be shattered.
    pub skor: f32,
    /// Protection against being frozen again at once.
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
    /// Let time pass. Returns burn damage.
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

/// The only rule for element against matter. `person` = steered by a human.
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

/// A blow or a ram. `tyngd` 1 = ordinary blow, 2 = heavy, 10 = ram by something large.
pub fn slag(m: &Material, t: &mut Tillstand, bas: f32, tyngd: f32) -> Utfall {
    if m.is { return if tyngd >= 2.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if m.glodande { return if tyngd >= 10.0 || t.skor > 0.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if m.evig_eld || m.laddbar { return if tyngd >= 10.0 { BROTT } else { ut(0.0, Handelse::Inget) }; }
    if t.frusen > 0.0 { t.frusen = 0.0; t.tinad = 2.0; return ut(bas * 2.5, Handelse::Kross); }
    ut(bas, Handelse::Inget)
}

/// How far lightning jumps between wet or conducting targets.
pub const KEDJA: f32 = 9.0;

// Ground types are part of the shared terrain mesh. Append new codes only.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[repr(u8)]
pub enum Mark { Gras, Ljung, Sno, Aska, Sand, Sten, Vatten, Lava, Tra, Moss, Lera, Jord, Grus, Torv, Mineral }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[repr(u8)]
pub enum Falt { Eld, Blott, Is, Kol, Anga, Kvav }
impl Falt { pub fn fran(n: u8) -> Falt { [Falt::Eld, Falt::Blott, Falt::Is, Falt::Kol, Falt::Anga, Falt::Kvav][(n as usize).min(5)] } }
pub const RUTA: f32 = 2.0;

/// Game seconds for one flaskful, one patch of frost and one dry ignition.
/// A slow-burning peat bank retains more water than a shallow root mat.
/// Loose gravel drains first. Mineral marks a conductive seam.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct GroundChemistry {
    pub wet: f32,
    pub frost: f32,
    pub burn: f32,
}

/// What the bed is made of, for a boot, a shower and a fire alike.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct GroundPhysics {
    /// Tonnes in a loose cubic metre. Light beds fly further off a heel.
    pub density: f32,
    /// 0 holds every drop on top, 1 lets a light rain straight through.
    pub drain: f32,
    /// Heat through the bed in W/mK. Steam settles soonest on a cold slab.
    pub conductivity: f32,
    /// The dry load it bears, in kPa, before a foot sinks.
    pub strength: f32,
}

impl Mark {
    pub fn physics(self) -> GroundPhysics {
        use Mark::*;
        let (density, drain, conductivity, strength) = match self {
            Sten => (2.6, 0.4, 2.8, 5000.),
            Sand => (1.6, 1., 1.0, 40.),
            Lera => (1.8, 0., 1.3, 35.3),
            Jord => (1.3, 0., 0.9, 600.),
            Grus => (1.9, 1., 0.7, 109.),
            Torv => (0.4, 0., 0.4, 26.1),
            Gras | Ljung => (1.2, 0.4, 0.6, 600.),
            Tra => (0.6, 0.4, 0.2, 5000.),
            Moss => (0.3, 0.4, 0.4, 600.),
            Mineral => (4.2, 0.4, 4.0, 5000.),
            Sno => (0.3, 0., 0.2, 600.),
            Aska => (0.7, 1., 0.3, 600.),
            Vatten => (1.0, 0., 0.6, 0.),
            Lava => (2.7, 0., 1.5, 600.),
        };
        GroundPhysics { density, drain, conductivity, strength }
    }

    /// The share of free pace a boot loses in the dry bed. Nothing above 600 kPa gives.
    pub fn sink(self) -> f32 {
        let bears = self.physics().strength;
        if bears <= 0. { 0. } else { (6. / bears - 0.01).max(0.) }
    }

    /// Seconds a puff of steam stays over the bed.
    pub fn steam(self) -> f32 {
        (7. * (0.6 / self.physics().conductivity).sqrt()).clamp(5., 9.)
    }

    pub fn chemistry(self) -> GroundChemistry {
        use Mark::*;
        let (wet, frost, burn) = match self {
            Sten => (11., 16., 0.),
            Sand => (14., 18., 0.),
            Lera => (36., 31., 0.),
            Jord => (26., 22., 0.),
            Grus => (7., 10., 0.),
            Torv => (48., 34., 12.),
            Gras | Ljung | Tra | Moss => (20., 25., 6.),
            Mineral => (9., 13., 0.),
            Vatten => (0., 30., 0.),
            Sno | Aska | Lava => (20., 25., 0.),
        };
        GroundChemistry { wet, frost, burn }
    }

    pub fn brinner(self) -> bool { self.chemistry().burn > 0. }

    /// Rain is a film, never an inventory source. Only an impact can turn
    /// that film into a local patch of steam or ice. A stored field wins.
    pub fn wet_film(self, field: Option<Falt>, rain: f32) -> bool {
        field == Some(Falt::Blott)
            || (field.is_none() && !matches!(self, Mark::Vatten | Mark::Lava | Mark::Sno) && rain >= 0.55)
    }

    /// A finite charge can pass through continuous wet ground or exposed
    /// ore. Ice and the other overlying fields interrupt direct contact.
    pub fn conducts(self, field: Option<Falt>, rain: f32) -> bool {
        self.wet_film(field, rain) || (field.is_none() && matches!(self, Mark::Vatten | Mark::Mineral))
    }

    /// A seam conducts a charge but cannot fill a capacitor.
    /// Only materials available to a tool within reach are listed here.
    pub fn material(self) -> Option<El> {
        match self { Mark::Sno => Some(El::Kold), Mark::Vatten => Some(El::Vatten), Mark::Lava => Some(El::Eld), _ => None }
    }
}
/// Local field and duration after a hit. Some(None) clears the cell.
pub fn paverka_mark(m: Mark, nu: Option<Falt>, el: El) -> Option<Option<(Falt, f32)>> {
    use Falt::*;
    match (el, nu) {
        (El::Eld, Some(Blott)) => Some(Some((Anga, m.steam()))),
        (El::Eld, Some(Is)) => Some(if m == Mark::Vatten { None } else { Some((Blott, m.chemistry().wet.min(12.))) }),
        (El::Eld, Some(Kol | Eld | Anga | Kvav)) => None,
        (El::Eld, None) if m.brinner() => Some(Some((Eld, m.chemistry().burn))),
        (El::Vatten | El::Kold, Some(Eld)) => Some(Some(if el == El::Vatten { (Anga, 8.0) } else { (Kol, 40.0) })),
        (El::Vatten, None | Some(Kol)) if m == Mark::Lava => Some(Some((Anga, 8.0))),
        (El::Vatten, None | Some(Kol)) if m != Mark::Vatten => Some(Some((Blott, m.chemistry().wet))),
        (El::Kold, Some(Anga)) => Some(Some((Blott, if m == Mark::Vatten { 12. } else { m.chemistry().wet.min(12.) }))),
        (El::Kold, Some(Blott)) => Some(Some((Is, m.chemistry().frost))),
        (El::Kold, None) if m == Mark::Vatten => Some(Some((Is, m.chemistry().frost))),
        (El::Luft, Some(Anga | Kvav)) => Some(None),
        _ => None,
    }
}
/// Steam needs condensation before it can be bottled.
pub fn falt_material(f: Falt) -> Option<El> {
    match f { Falt::Eld => Some(El::Eld), Falt::Blott => Some(El::Vatten), Falt::Is => Some(El::Kold), _ => None }
}
/// What a field does to whoever stands in it.
pub fn falt_verkan(f: Falt) -> Option<El> {
    match f { Falt::Eld => Some(El::Eld), Falt::Blott => Some(El::Vatten), _ => None }
}
pub const ANGA_LAKER: f32 = 5.0; // hp per second, to everyone standing in it

#[cfg(test)]
mod test {
    use super::*;
    fn t() -> Tillstand { Tillstand::default() }

    /// Every rule of chemistry in SPELET.md, for players, folk, animals and enemies.
    #[test]
    fn samma_regler_for_alla() {
        for (namn, m, person) in [("spelare", KOTT, true), ("folk", KOTT, false), ("djur", KOTT, false), ("fiende", KOTT, false), ("rustad", RUSTAD, false)] {
            let mut s = t();
            assert_eq!(paverka(&m, &mut s, El::Eld, person).vad, Handelse::Brand, "{namn}");
            assert_eq!(paverka(&m, &mut s, El::Vatten, person).vad, Handelse::Anga, "{namn}: water on fire gives steam");
            assert_eq!(s.brand, 0.0);
            assert_eq!(paverka(&m, &mut s, El::Kold, person).vad, Handelse::Fryst, "{namn}: cold on wet freezes");
            assert!(s.frusen <= if person { 0.5 } else { 4.5 });
            let u = slag(&m, &mut s, 10.0, 2.0);
            assert_eq!((u.skada, u.vad), (25.0, Handelse::Kross), "{namn}: shatters for 2.5 times");
            let mut s = t();
            paverka(&m, &mut s, El::Vatten, person);
            let u = paverka(&m, &mut s, El::Blixt, person);
            assert_eq!(u.vad, Handelse::Kedja, "{namn}: lightning on wet chains");
            assert!(u.skada > paverka(&KOTT, &mut t(), El::Blixt, person).skada);
            let mut s = t();
            assert_eq!(paverka(&m, &mut s, El::Luft, person).vad, Handelse::Knuff);
            paverka(&m, &mut s, El::Eld, person);
            assert_eq!(paverka(&m, &mut s, El::Luft, person).vad, Handelse::Flakt, "{namn}: air fans fire");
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
    /// Every barrier can be solved in at least two ways.
    #[test]
    fn varje_sparr_har_minst_tva_losningar() {
        for (namn, m) in [("is", IS), ("embers", GLODKNUT), ("slagg", SLAGG), ("gnist", GNISTKNUT)] {
            let mut n = 0;
            for el in El::ALLA { let mut s = t(); if paverka(&m, &mut s, el, false).bruten { n += 1; } else if slag(&m, &mut s, 10.0, 1.0).bruten { n += 1; } }
            if slag(&m, &mut t(), 10.0, 10.0).bruten { n += 1; }
            assert!(n >= 2, "{namn} has {n}");
        }
    }
    #[test]
    fn marken_foljer_kemin() {
        assert_eq!(paverka_mark(Mark::Gras, None, El::Eld), Some(Some((Falt::Eld, 6.0))));
        assert_eq!(paverka_mark(Mark::Gras, Some(Falt::Blott), El::Eld), Some(Some((Falt::Anga, 7.0))), "wet grass does not burn");
        assert!(matches!(paverka_mark(Mark::Gras, Some(Falt::Eld), El::Vatten), Some(Some((Falt::Anga, _)))));
        assert!(matches!(paverka_mark(Mark::Vatten, None, El::Kold), Some(Some((Falt::Is, _)))), "lakes freeze to ice");
        assert!(matches!(paverka_mark(Mark::Gras, Some(Falt::Blott), El::Kold), Some(Some((Falt::Is, _)))));
        assert_eq!(paverka_mark(Mark::Sten, None, El::Eld), None);
        assert_eq!(paverka_mark(Mark::Vatten, Some(Falt::Is), El::Eld), Some(None));
        assert_eq!(paverka_mark(Mark::Gras, Some(Falt::Anga), El::Luft), Some(None));
    }
    #[test]
    fn one_measure_drains_before_the_next_surface_and_never_charges_a_tool() {
        use Mark::*;
        let mut last = (0., 0.);
        for m in [Grus, Mineral, Sten, Sand, Gras, Jord, Lera, Torv] {
            let wet = paverka_mark(m, None, El::Vatten).unwrap().unwrap();
            let frozen = paverka_mark(m, Some(wet.0), El::Kold).unwrap().unwrap();
            let thaw = paverka_mark(m, Some(frozen.0), El::Eld).unwrap().unwrap();
            assert_eq!((wet.0, frozen.0, thaw.0), (Falt::Blott, Falt::Is, Falt::Blott));
            assert!(wet.1 > last.0 && thaw.1 <= wet.1);
            assert!(frozen.1 > 0. && frozen.1 != last.1);
            last = (wet.1, frozen.1);
            assert_eq!(m.material(), None);
            assert_eq!(m.brinner(), matches!(m, Gras | Torv));
            assert_eq!(m.conducts(None, 0.), m == Mineral);
            assert!(m.conducts(None, 0.55));
            assert!(m.conducts(Some(Falt::Blott), 0.));
            assert!(!m.conducts(Some(Falt::Is), 1.));
            assert_eq!(paverka_mark(m, None, El::Kold), None);
            assert_eq!(paverka_mark(m, None, El::Blixt), None);
        }
        assert!(Torv.chemistry().burn > Gras.chemistry().burn);
        assert!(Vatten.conducts(None, 0.));
        assert!(!Vatten.conducts(Some(Falt::Is), 1.));
        assert!(!Lava.conducts(None, 1.));
    }

    #[test]
    fn every_bed_has_values_of_its_own_and_a_boot_and_steam_feel_them() {
        use Mark::*;
        let beds = [Gras, Ljung, Sno, Aska, Sand, Sten, Vatten, Lava, Tra, Moss, Lera, Jord, Grus, Torv, Mineral];
        for (i, a) in beds.iter().enumerate() {
            let p = a.physics();
            assert!(p.density > 0. && (0. ..=1.).contains(&p.drain) && p.conductivity > 0., "{a:?}");
            for b in &beds[i + 1..] {
                // Heather grows on the same turf as grass.
                assert!(p != b.physics() || (*a, *b) == (Gras, Ljung), "{a:?} and {b:?}");
            }
        }
        assert!([Torv, Lera, Sand, Grus].windows(2).all(|w| w[0].sink() > w[1].sink()));
        assert!([Sten, Tra, Mineral, Gras].iter().all(|m| m.sink() == 0.));
        assert!(Mineral.steam() < Jord.steam() && Jord.steam() < Torv.steam());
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
