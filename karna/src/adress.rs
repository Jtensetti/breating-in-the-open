//! Place addresses under T-01 and shared edges under T-02.
//!
//! Positive x points east and positive z south. Each axis is divided into areas
//! of 1,024 m. The area is a signed 64-bit integer and the position inside it whole
//! millimetres. Every move is checked. `None` means that nothing changed
//! and that the caller's earlier address still holds.
//!
//! Floats are used only near a shared origin, after the subtraction.
use crate::Vec3;
use serde::{Deserialize, Serialize};
use std::num::NonZeroU32;

/// The side of an area in millimetres.
pub const OMRADE_MM: u32 = 1_024_000;

/// Euclidean step on an axis with `sida` positions per area.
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

/// Position along an axis. The fields are private so that each place has exactly one
/// spelling, even when the address comes from the network or a file.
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
    /// Distance in mm. 128 bits hold the whole way between the outermost areas.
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

/// The layer is its own piece of data and is never derived from height. A jump past
/// a height limit does not change protection. The order is a save format. Do not change it.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[repr(u8)]
pub enum Hojdlager {
    HighDrift = 0,
    Reach = 1,
    Underfold = 2,
}

/// The instance number. `None` is the open world, today's room 0.
pub type Rum = Option<NonZeroU32>;

/// A place in the world. `y_mm` counts from the same datum in all three layers.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub struct Adress {
    pub rum: Rum,
    pub lager: Hojdlager,
    pub x: Axel,
    pub z: Axel,
    pub y_mm: i32,
}

/// What was left over below a millimetre, per axis (x, y, z). It belongs to one
/// address and must be saved with it if the movement is to be replayed.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Rest([f64; 3]);

impl Adress {
    /// The world's origin in a given room and layer.
    pub fn noll(rum: Rum, lager: Hojdlager) -> Self {
        Self {
            rum,
            lager,
            x: Axel::default(),
            z: Axel::default(),
            y_mm: 0,
        }
    }
    /// Move (x, y, z) whole millimetres. Every axis succeeds, or none.
    pub fn flytta_mm(self, [x, y, z]: [i64; 3]) -> Option<Self> {
        Some(Self {
            x: self.x.steg(x)?,
            z: self.z.steg(z)?,
            y_mm: i64::from(self.y_mm).checked_add(y)?.try_into().ok()?,
            ..self
        })
    }
    /// Move a step in metres. Pass in the previous remainder so that slow
    /// movement is not rounded away, or `Rest::default()` for a single move.
    pub fn flytta(self, meter: Vec3, rest: Rest) -> Option<(Self, Rest)> {
        let (mut hela, mut ny) = ([0i64; 3], [0f64; 3]);
        for (i, m) in meter.to_array().into_iter().enumerate() {
            let mm = f64::from(m) * 1000. + rest.0[i];
            let hel = mm.round();
            // False for NaN too. Otherwise `as` would silently clip the step.
            if !(rest.0[i].abs() <= 0.5 && hel.abs() < i64::MAX as f64) {
                return None;
            }
            hela[i] = hel as i64;
            ny[i] = mm - hel;
        }
        Some((self.flytta_mm(hela)?, Rest(ny)))
    }
    /// Difference (x, y, z) in mm. Separate rooms share no distance.
    pub fn mm_fran(self, origo: Self) -> Option<[i128; 3]> {
        (self.rum == origo.rum).then(|| {
            [
                self.x.minus(origo.x),
                i128::from(self.y_mm) - i128::from(origo.y_mm),
                self.z.minus(origo.z),
            ]
        })
    }
    /// Local metres for body and picture. The layers may differ, so that an island can
    /// be drawn from the ground. A millimetre shows only near the origin. Move it in time.
    pub fn relativ(self, origo: Self) -> Option<Vec3> {
        self.mm_fran(origo)
            .map(|d| Vec3::from_array(d.map(|v| (v as f64 / 1000.) as f32)))
    }
    /// The corner of the area at zero height. The origin moves between such whole areas.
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

/// A square tile with side `MM`. The index counts inside the area, since a
/// global tile number does not fit in 64 bits at the far edge.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(try_from = "RaRuta", into = "RaRuta")]
pub struct Ruta<const MM: u32> {
    rum: Rum,
    lager: Hojdlager,
    x: (i64, u8),
    z: (i64, u8),
}
type RaRuta = (Rum, Hojdlager, (i64, u8), (i64, u8));

/// 64 m, 16 to a side of the area. Owned by one process.
pub type Agarcell = Ruta<64_000>;
/// 32 m, 32 to a side of the area.
pub type Terrangbit = Ruta<32_000>;
/// 1,024 m. The same edge rules for larger landforms.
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
    /// (area, index inside the area)
    pub fn x(self) -> (i64, u8) {
        self.x
    }
    pub fn z(self) -> (i64, u8) {
        self.z
    }
    /// The tile `dx` steps east and `dz` south in the same room and layer.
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
    /// The tile's north-west corner at a given height.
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
    /// Fixed byte order for database and seed: side, room, layer, x, z. Comparing
    /// bytes gives the same order as `Ord`. The format does not depend on Rust's `Hash`.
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

/// The edge between two neighbouring tiles as the ordered pair. Both sides get the same
/// edge, key and sample points whoever asks first.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct Kant<const MM: u32> {
    forsta: Ruta<MM>,
    andra: Ruta<MM>,
}

impl<const MM: u32> Kant<MM> {
    /// `None` if the tiles do not share a whole side in the same room and layer.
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
    /// A point on the edge, counted from its northern or western end. `langs_mm`
    /// runs from 0 to `MM` inclusive. The end point is the corner that four tiles share.
    pub fn punkt(self, langs_mm: u32, y_mm: i32) -> Option<Adress> {
        if langs_mm > MM {
            return None;
        }
        let d = i64::from(langs_mm);
        // The other tile's north-west corner always lies on the shared edge.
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
        // A failed axis must not let the others through.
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
        // Across the area boundary, and between the outermost points of the world.
        assert_eq!(
            plats(ax(0, 0), ax(0, 0)).relativ(plats(ax(-1, 1_023_999), ax(0, 0))),
            Some(vec3(0.001, 0., 0.))
        );
        assert_eq!(
            ax(i64::MAX, 1_023_999).minus(ax(i64::MIN, 0)),
            (1i128 << 64) * 1_024_000 - 1
        );
        // Layers share a map. Rooms do not.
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
        // Layer, room and side give separate keys at the same map point.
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
        // The byte order follows the map, across zero and at the far edge too.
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
        // Fixed answers. If they change, saved keys have changed meaning.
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
                    // A missing neighbour is allowed only at the outermost edge of the number range.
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
                        // The point belongs to one side and the millimetre before it to the other.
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
        // Index 16 exists among 32 terrain tiles but not among 16 owner cells.
        let ra: RaRuta = (None, Reach, (0, 16), (0, 0));
        let b = postcard::to_allocvec(&ra).unwrap();
        assert!(postcard::from_bytes::<Agarcell>(&b).is_err());
        assert!(postcard::from_bytes::<Terrangbit>(&b).is_ok());
    }
}
