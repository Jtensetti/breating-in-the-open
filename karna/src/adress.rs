//! Platsadress enligt T-01 och gemensamma kanter enligt T-02.
//!
//! Positiv x pekar österut och positiv z söderut. Varje axel delas i områden
//! om 1 024 m: området är ett tecknat 64-bitars heltal, läget inom det hela
//! millimeter. All flytt är kontrollerad. `None` betyder att inget har ändrats,
//! och att anroparens tidigare adress fortfarande gäller.
//!
//! Flyttal används bara nära ett gemensamt origo, efter subtraktionen.
use crate::Vec3;
use serde::{Deserialize, Serialize};
use std::num::NonZeroU32;

/// Ett områdes sida i millimeter.
pub const OMRADE_MM: u32 = 1_024_000;

/// Euklidiskt steg i en axel med `sida` lägen per område.
fn hopp(omrade: i64, lokal: u32, steg: i64, sida: u32) -> Option<(i64, u32)> {
    if lokal >= sida {
        return None;
    }
    let nasta = i64::from(lokal).checked_add(steg)?;
    let sida = i64::from(sida);
    Some((
        omrade.checked_add(nasta.div_euclid(sida))?,
        nasta.rem_euclid(sida) as u32,
    ))
}

/// Läge längs en axel. Fälten är privata så att varje plats har exakt en
/// skrivning, även när adressen kommer från nät eller fil.
#[derive(
    Clone, Copy, Debug, Default, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize,
)]
#[serde(try_from = "(i64, u32)", into = "(i64, u32)")]
pub struct Axel {
    omrade: i64,
    mm: u32,
}

impl Axel {
    pub fn ny(omrade: i64, mm: u32) -> Option<Self> {
        (mm < OMRADE_MM).then_some(Self { omrade, mm })
    }
    pub fn omrade(self) -> i64 {
        self.omrade
    }
    pub fn mm(self) -> u32 {
        self.mm
    }
    pub fn steg(self, mm: i64) -> Option<Self> {
        hopp(self.omrade, self.mm, mm, OMRADE_MM).map(|(omrade, mm)| Self { omrade, mm })
    }
    /// Avstånd i mm. 128 bitar rymmer hela vägen mellan de yttersta områdena.
    pub fn minus(self, fran: Self) -> i128 {
        (i128::from(self.omrade) - i128::from(fran.omrade)) * i128::from(OMRADE_MM)
            + i128::from(self.mm)
            - i128::from(fran.mm)
    }
}
impl TryFrom<(i64, u32)> for Axel {
    type Error = &'static str;
    fn try_from((omrade, mm): (i64, u32)) -> Result<Self, Self::Error> {
        Self::ny(omrade, mm).ok_or("lokal position utanför området")
    }
}
impl From<Axel> for (i64, u32) {
    fn from(a: Axel) -> Self {
        (a.omrade, a.mm)
    }
}

/// Lagret är en egen uppgift och räknas aldrig fram ur höjden. Ett hopp förbi
/// en höjdgräns byter alltså inte skydd. Ordningen är sparformat: ändra den inte.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[repr(u8)]
pub enum Hojdlager {
    HighDrift = 0,
    Reach = 1,
    Underfold = 2,
}

/// Instansens nummer. `None` är den öppna världen, dagens rum 0.
pub type Rum = Option<NonZeroU32>;

/// En plats i världen. `y_mm` räknas från samma nollhöjd i alla tre lager.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub struct Adress {
    pub rum: Rum,
    pub lager: Hojdlager,
    pub x: Axel,
    pub z: Axel,
    pub y_mm: i32,
}

/// Det som blev över under en millimeter, per axel (x, y, z). Hör ihop med en
/// viss adress och ska sparas med den om rörelsen ska kunna spelas upp igen.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Rest([f64; 3]);

impl Adress {
    /// Världens nollpunkt i ett givet rum och lager.
    pub fn noll(rum: Rum, lager: Hojdlager) -> Self {
        Self {
            rum,
            lager,
            x: Axel::default(),
            z: Axel::default(),
            y_mm: 0,
        }
    }
    /// Flytta (x, y, z) hela millimeter. Alla axlar lyckas, eller ingen.
    pub fn flytta_mm(self, [x, y, z]: [i64; 3]) -> Option<Self> {
        Some(Self {
            x: self.x.steg(x)?,
            z: self.z.steg(z)?,
            y_mm: i64::from(self.y_mm).checked_add(y)?.try_into().ok()?,
            ..self
        })
    }
    /// Flytta ett steg i meter. Skicka in föregående rest så att långsam
    /// rörelse inte avrundas bort, eller `Rest::default()` för en fristående flytt.
    pub fn flytta(self, meter: Vec3, rest: Rest) -> Option<(Self, Rest)> {
        let (mut hela, mut ny) = ([0i64; 3], [0f64; 3]);
        for (i, m) in meter.to_array().into_iter().enumerate() {
            let mm = f64::from(m) * 1000. + rest.0[i];
            let hel = mm.round();
            // Falskt även för NaN. Annars skulle `as` tyst klippa steget.
            if !(rest.0[i].abs() <= 0.5 && hel.abs() < i64::MAX as f64) {
                return None;
            }
            hela[i] = hel as i64;
            ny[i] = mm - hel;
        }
        Some((self.flytta_mm(hela)?, Rest(ny)))
    }
    /// Skillnad (x, y, z) i mm. Skilda rum saknar gemensamt avstånd.
    pub fn mm_fran(self, origo: Self) -> Option<[i128; 3]> {
        (self.rum == origo.rum).then(|| {
            [
                self.x.minus(origo.x),
                i128::from(self.y_mm) - i128::from(origo.y_mm),
                self.z.minus(origo.z),
            ]
        })
    }
    /// Lokala meter för kropp och bild. Lagren får skilja sig, så att en ö kan
    /// ritas från marken. Millimetern syns bara nära origo: flytta det i tid.
    pub fn relativ(self, origo: Self) -> Option<Vec3> {
        self.mm_fran(origo)
            .map(|d| Vec3::from_array(d.map(|v| (v as f64 / 1000.) as f32)))
    }
    /// Områdets hörn på nollhöjd. Origo flyttas mellan sådana hela områden.
    pub fn omradesorigo(self) -> Self {
        self.ruta::<OMRADE_MM>().ursprung(0)
    }
    pub fn ruta<const MM: u32>(self) -> Ruta<MM> {
        let del = |a: Axel| (a.omrade, (a.mm / (OMRADE_MM / Ruta::<MM>::ANTAL)) as u8);
        Ruta {
            rum: self.rum,
            lager: self.lager,
            x: del(self.x),
            z: del(self.z),
        }
    }
    pub fn cell(self) -> Agarcell {
        self.ruta()
    }
    pub fn bit(self) -> Terrangbit {
        self.ruta()
    }
}

/// En kvadratisk ruta med sidan `MM`. Index räknas inom området, eftersom ett
/// globalt rutnummer inte ryms i 64 bitar längst ut.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(try_from = "RaRuta", into = "RaRuta")]
pub struct Ruta<const MM: u32> {
    rum: Rum,
    lager: Hojdlager,
    x: (i64, u8),
    z: (i64, u8),
}
type RaRuta = (Rum, Hojdlager, (i64, u8), (i64, u8));

/// 64 m, 16 per områdessida. Ägs av en process.
pub type Agarcell = Ruta<64_000>;
/// 32 m, 32 per områdessida.
pub type Terrangbit = Ruta<32_000>;
/// 1 024 m. Samma kantregler för större terrängdrag.
pub type Omrade = Ruta<OMRADE_MM>;

impl<const MM: u32> Ruta<MM> {
    const ANTAL: u32 = {
        assert!(MM != 0 && OMRADE_MM % MM == 0 && OMRADE_MM / MM <= 256);
        OMRADE_MM / MM
    };
    pub fn rum(self) -> Rum {
        self.rum
    }
    pub fn lager(self) -> Hojdlager {
        self.lager
    }
    /// (område, index inom området)
    pub fn x(self) -> (i64, u8) {
        self.x
    }
    pub fn z(self) -> (i64, u8) {
        self.z
    }
    /// Rutan `dx` steg österut och `dz` söderut i samma rum och lager.
    pub fn granne(self, dx: i64, dz: i64) -> Option<Self> {
        let steg = |(o, nr): (i64, u8), d| {
            hopp(o, u32::from(nr), d, Self::ANTAL).map(|(o, nr)| (o, nr as u8))
        };
        Some(Self {
            x: steg(self.x, dx)?,
            z: steg(self.z, dz)?,
            ..self
        })
    }
    /// Rutans nordvästra hörn på given höjd.
    pub fn ursprung(self, y_mm: i32) -> Adress {
        let axel = |(omrade, nr): (i64, u8)| Axel {
            omrade,
            mm: u32::from(nr) * MM,
        };
        Adress {
            rum: self.rum,
            lager: self.lager,
            x: axel(self.x),
            z: axel(self.z),
            y_mm,
        }
    }
    /// Fast byteföljd för databas och frö: sida, rum, lager, x, z. Bytevis
    /// jämförelse ger samma ordning som `Ord`. Formatet beror inte på Rusts `Hash`.
    pub fn nyckel(self) -> [u8; 27] {
        let mut n = [0; 27];
        n[..4].copy_from_slice(&MM.to_be_bytes());
        n[4..8].copy_from_slice(&self.rum.map_or(0, NonZeroU32::get).to_be_bytes());
        n[8] = self.lager as u8;
        for (i, (omrade, nr)) in [self.x, self.z].into_iter().enumerate() {
            let j = 9 + i * 9;
            n[j..j + 8].copy_from_slice(&((omrade as u64) ^ (1 << 63)).to_be_bytes());
            n[j + 8] = nr;
        }
        n
    }
}
impl<const MM: u32> TryFrom<RaRuta> for Ruta<MM> {
    type Error = &'static str;
    fn try_from((rum, lager, x, z): RaRuta) -> Result<Self, Self::Error> {
        if u32::from(x.1.max(z.1)) >= Self::ANTAL {
            return Err("rutans index utanför området");
        }
        Ok(Self { rum, lager, x, z })
    }
}
impl<const MM: u32> From<Ruta<MM>> for RaRuta {
    fn from(r: Ruta<MM>) -> Self {
        (r.rum, r.lager, r.x, r.z)
    }
}

/// Kanten mellan två grannrutor som det ordnade paret. Båda sidor får samma
/// kant, samma nyckel och samma provpunkter oavsett vem som frågar först.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct Kant<const MM: u32> {
    forsta: Ruta<MM>,
    andra: Ruta<MM>,
}

impl<const MM: u32> Kant<MM> {
    /// `None` om rutorna inte delar en hel sida i samma rum och lager.
    pub fn mellan(a: Ruta<MM>, b: Ruta<MM>) -> Option<Self> {
        let (forsta, andra) = (a.min(b), a.max(b));
        [(1, 0), (0, 1)]
            .into_iter()
            .any(|(dx, dz)| forsta.granne(dx, dz) == Some(andra))
            .then_some(Self { forsta, andra })
    }
    pub fn par(self) -> (Ruta<MM>, Ruta<MM>) {
        (self.forsta, self.andra)
    }
    pub fn nyckel(self) -> [[u8; 27]; 2] {
        [self.forsta.nyckel(), self.andra.nyckel()]
    }
    /// Punkt på kanten, räknad från dess norra eller västra ände. `langs_mm`
    /// går från 0 till och med `MM`. Ändpunkten är hörnet som fyra rutor delar.
    pub fn punkt(self, langs_mm: u32, y_mm: i32) -> Option<Adress> {
        if langs_mm > MM {
            return None;
        }
        let d = i64::from(langs_mm);
        // Den andra rutans nordvästra hörn ligger alltid på den delade kanten.
        self.andra
            .ursprung(y_mm)
            .flytta_mm(if self.forsta.x != self.andra.x {
                [0, 0, d]
            } else {
                [d, 0, 0]
            })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::vec3;
    use Hojdlager::*;

    fn ax(omrade: i64, mm: u32) -> Axel {
        Axel::ny(omrade, mm).unwrap()
    }
    fn plats(x: Axel, z: Axel) -> Adress {
        Adress {
            x,
            z,
            ..Adress::noll(None, Reach)
        }
    }

    #[test]
    fn tabellen_i_t01() {
        assert_eq!(ax(0, 0).steg(-1), Some(ax(-1, 1_023_999)));
        assert_eq!(ax(-1, 1_023_999).steg(1), Some(ax(0, 0)));
        assert_eq!(ax(7, 250).steg(-2_048_500), Some(ax(4, 1_023_750)));
        assert_eq!(ax(1_000_000_000, 42).steg(1), Some(ax(1_000_000_000, 43)));
        let sist = plats(ax(i64::MAX, 1_023_999), ax(3, 4));
        let fore = sist;
        assert_eq!(sist.x.steg(1), None);
        // En misslyckad axel får inte släppa igenom de andra.
        assert_eq!(sist.flytta_mm([1, 5, 5]), None);
        assert_eq!(sist, fore);
    }

    #[test]
    fn granser_avvisas() {
        assert_eq!(Axel::ny(0, OMRADE_MM), None);
        assert_eq!(ax(i64::MIN, 0).steg(-1), None);
        assert_eq!(ax(0, 1).steg(i64::MAX), None);
        let topp = Adress {
            y_mm: i32::MAX,
            ..Adress::noll(None, HighDrift)
        };
        assert_eq!(topp.flytta_mm([0, 1, 0]), None);
        for d in [f32::NAN, f32::INFINITY, f32::MAX] {
            assert_eq!(topp.flytta(vec3(d, 0., 0.), Rest::default()), None);
        }
    }

    #[test]
    fn lokala_flyttal_behaller_millimetern() {
        for o in [i64::MIN, -1_000_000_000, -1, 0, 1_000_000_000, i64::MAX] {
            let a = plats(ax(o, 42), ax(o, 1_023_999));
            let b = a.flytta_mm([1, -2, -3]).unwrap();
            assert_eq!(b.relativ(a), Some(vec3(0.001, -0.002, -0.003)));
            assert_eq!(a.omradesorigo(), plats(ax(o, 0), ax(o, 0)));
        }
        // Över områdesgränsen, och mellan världens yttersta punkter.
        assert_eq!(
            plats(ax(0, 0), ax(0, 0)).relativ(plats(ax(-1, 1_023_999), ax(0, 0))),
            Some(vec3(0.001, 0., 0.))
        );
        assert_eq!(
            ax(i64::MAX, 1_023_999).minus(ax(i64::MIN, 0)),
            (1i128 << 64) * 1_024_000 - 1
        );
        // Lager delar karta, rum gör det inte.
        let mark = Adress::noll(None, Reach);
        assert!(Adress::noll(None, HighDrift).relativ(mark).is_some());
        assert_eq!(Adress::noll(NonZeroU32::new(1), Reach).relativ(mark), None);
    }

    #[test]
    fn delsteg_forsvinner_inte() {
        for o in [-1_000_000_000, 0, 1_000_000_000] {
            for (steg, vantat) in [(0.0004, ax(o, 400)), (-0.0004, ax(o - 1, 1_023_600))] {
                let (mut a, mut rest) = (plats(ax(o, 0), ax(0, 0)), Rest::default());
                for _ in 0..1000 {
                    (a, rest) = a.flytta(vec3(steg, 0., 0.), rest).unwrap();
                }
                assert_eq!(a.x, vantat);
            }
        }
    }

    #[test]
    fn rutornas_index_och_nycklar() {
        let a = plats(ax(-1, 1_023_999), ax(0, 64_000));
        assert_eq!((a.cell().x(), a.cell().z()), ((-1, 15), (0, 1)));
        assert_eq!((a.bit().x(), a.bit().z()), ((-1, 31), (0, 2)));
        assert_eq!(plats(ax(0, 63_999), ax(0, 31_999)).cell().x(), (0, 0));
        assert_eq!((HighDrift as u8, Reach as u8, Underfold as u8), (0, 1, 2));
        // Lager, rum och sida ger skilda nycklar på samma kartpunkt.
        let nycklar = [
            a.cell().nyckel(),
            a.bit().nyckel(),
            Adress {
                lager: Underfold,
                ..a
            }
            .cell()
            .nyckel(),
            Adress {
                rum: NonZeroU32::new(1),
                ..a
            }
            .cell()
            .nyckel(),
        ];
        for i in 0..4 {
            for j in 0..i {
                assert_ne!(nycklar[i], nycklar[j]);
            }
        }
        // Byteordningen följer kartan, även över noll och ytterst.
        let rad: Vec<_> = [
            (i64::MIN, 0),
            (-1, 0),
            (-1, 1_023_999),
            (0, 0),
            (0, 64_000),
            (i64::MAX, 0),
        ]
        .map(|(o, mm)| plats(ax(o, mm), ax(0, 0)).cell())
        .into();
        assert!(
            rad.windows(2)
                .all(|p| p[0] < p[1] && p[0].nyckel() < p[1].nyckel())
        );
        // Fast facit. Ändras det har sparade nycklar bytt betydelse.
        assert_eq!(
            a.cell().nyckel(),
            [
                0, 0, 250, 0, 0, 0, 0, 0, 1, 127, 255, 255, 255, 255, 255, 255, 255, 15, 128, 0, 0,
                0, 0, 0, 0, 0, 1
            ]
        );
    }

    fn prova_kanter<const MM: u32>() {
        let n = Ruta::<MM>::ANTAL;
        let lagen: Vec<Axel> = [i64::MIN, -1_000_000_000, -1, 0, 7, i64::MAX]
            .into_iter()
            .flat_map(|o| [0, n / 2, n - 1].map(|nr| ax(o, nr * MM + MM / 2)))
            .collect();
        for &x in &lagen {
            for &z in &lagen {
                let a = plats(x, z).ruta::<MM>();
                assert_eq!(Kant::mellan(a, a), None);
                for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
                    // Saknad granne är tillåten bara vid talområdets yttersta kant.
                    let Some(b) = a.granne(dx, dz) else {
                        let (o, d) = if dx != 0 {
                            (x.omrade(), dx)
                        } else {
                            (z.omrade(), dz)
                        };
                        assert_eq!(o, if d > 0 { i64::MAX } else { i64::MIN });
                        continue;
                    };
                    let (fram, ater) = (Kant::mellan(a, b).unwrap(), Kant::mellan(b, a).unwrap());
                    assert_eq!(fram, ater);
                    assert_eq!(fram.nyckel(), ater.nyckel());
                    assert_eq!(fram.par(), if dx + dz > 0 { (a, b) } else { (b, a) });
                    for langs in [0, 1, MM - 1] {
                        let p = fram.punkt(langs, 5).unwrap();
                        assert_eq!(ater.punkt(langs, 5), Some(p));
                        // Punkten hör till ena sidan, millimetern före till den andra.
                        let bak = if dx != 0 { [-1, 0, 0] } else { [0, 0, -1] };
                        assert_eq!(p.ruta::<MM>(), fram.par().1);
                        assert_eq!(p.flytta_mm(bak).unwrap().ruta::<MM>(), fram.par().0);
                    }
                    assert_eq!(fram.punkt(MM, 5), ater.punkt(MM, 5));
                    assert_eq!(fram.punkt(MM + 1, 5), None);
                }
            }
        }
    }
    #[test]
    fn delad_kant_ar_lika_fran_bada_hall() {
        prova_kanter::<64_000>();
        prova_kanter::<32_000>();
        prova_kanter::<OMRADE_MM>();
    }

    #[test]
    fn fyra_kanter_delar_horn_men_diagonaler_och_lager_delar_ingen_kant() {
        for o in [-1_000_000_000, 0, 1_000_000_000] {
            let so = plats(ax(o, 0), ax(o, 0)).bit();
            let [sv, no, nv] = [(-1, 0), (0, -1), (-1, -1)].map(|(x, z)| so.granne(x, z).unwrap());
            let horn = so.ursprung(0);
            for (a, b, langs) in [(so, sv, 0), (so, no, 0), (nv, no, 32_000), (nv, sv, 32_000)] {
                assert_eq!(Kant::mellan(a, b).unwrap().punkt(langs, 0), Some(horn));
            }
            assert_eq!(Kant::mellan(nv, so), None);
            assert_eq!(
                Kant::mellan(
                    Adress {
                        lager: Underfold,
                        ..horn
                    }
                    .bit(),
                    sv
                ),
                None
            );
            assert_eq!(
                Kant::mellan(
                    Adress {
                        rum: NonZeroU32::new(1),
                        ..horn
                    }
                    .bit(),
                    sv
                ),
                None
            );
        }
    }

    #[test]
    fn inlasning_avvisar_ogiltig_adress() {
        let a = Adress {
            rum: NonZeroU32::new(9),
            y_mm: -600_000,
            ..plats(ax(i64::MIN, 7), ax(i64::MAX, 1_023_999))
        };
        let las = |b: &[u8]| postcard::from_bytes::<Adress>(b).unwrap();
        assert_eq!(las(&postcard::to_allocvec(&a).unwrap()), a);
        let fel = postcard::to_allocvec(&(0i64, OMRADE_MM)).unwrap();
        assert!(postcard::from_bytes::<Axel>(&fel).is_err());
        // Index 16 finns bland 32 terrängbitar men inte bland 16 ägarceller.
        let ra: RaRuta = (None, Reach, (0, 16), (0, 0));
        let b = postcard::to_allocvec(&ra).unwrap();
        assert!(postcard::from_bytes::<Agarcell>(&b).is_err());
        assert!(postcard::from_bytes::<Terrangbit>(&b).is_ok());
    }
}
