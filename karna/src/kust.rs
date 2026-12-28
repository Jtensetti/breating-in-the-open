//! Provvärld för T-02 och W-11. En fråga läser bara frö och adress.
//! Inga kartblad, besökta områden eller slumptillstånd behålls.
//!
//! Höjden i The Reach är botten eller mark, relativt havets nollplan.
//! Övriga lager ger referenshöjder för framtida öar och hålrum, inte en
//! garanti att det finns en ö eller grotta vid varje punkt. Den befintliga
//! spelvärldens handlagda platser ingår inte i den här generatorn.
use crate::adress::{Adress, Axel, Hojdlager, Kant, OMRADE_MM};

pub const VERSION: u32 = 1;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Kust {
    fro: u64,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Prov {
    pub hojd_mm: i32,
    /// Onormaliserad normal. Y är 1 000, längden av differensens bas i mm.
    pub normal: [i32; 3],
    pub hav: bool,
}

// SplitMix64:s slutblandning. Alla bitar i ett rutnummer ska påverka,
// även för rutor mindre än ett område vid i64::MIN och i64::MAX.
fn blanda(mut x: u64) -> u64 {
    x = (x ^ (x >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27)).wrapping_mul(0x94d049bb133111eb);
    x ^ (x >> 31)
}

fn nyckel(fro: u64, x: i128, z: i128) -> u64 {
    let axel = |a: i128| blanda(a as u64) ^ blanda((a >> 64) as u64).rotate_left(17);
    blanda(blanda(fro ^ axel(x)) ^ axel(z))
}

fn mm(a: Axel) -> i128 {
    i128::from(a.omrade()) * i128::from(OMRADE_MM) + i128::from(a.mm())
}

// Fast punkt med 24 bråkbitar. Även det grövsta nätet har upplösning
// under 1 mm. Runda först vid interpolation, undvik ett flyttalsorigo.
const ETT: i64 = 1 << 24;

fn mellan(a: i64, b: i64, t: i64) -> i64 {
    a + (((b - a) * t + ETT / 2) >> 24)
}

fn relief(fro: u64, x: i128, z: i128, sida: i128, amplitud: i64) -> i32 {
    let del = |u: i128| {
        let t = (u.rem_euclid(sida) * i128::from(ETT) / sida) as i64;
        // Kubisk utjämning med vågrät tangent i vardera änden.
        let w = (((t * t) >> 24) * (3 * ETT - 2 * t)) >> 24;
        (u.div_euclid(sida), w)
    };
    let (i, tx) = del(x);
    let (j, tz) = del(z);
    let nod = |u, v| (((nyckel(fro, u, v) >> 32) as i32 as i64) * amplitud) >> 31;
    let rad = |v| mellan(nod(i, v), nod(i + 1, v), tx);
    mellan(rad(j), rad(j + 1), tz) as i32
}

impl Kust {
    /// Spara både frö och version. En okänd kust får aldrig byta läge
    /// genom att en ny algoritm tyst väljs vid inläsning.
    pub fn ny(fro: u64, version: u32) -> Option<Self> {
        match version {
            1 => Some(Self {
                fro: blanda(fro ^ 0x5645595200000001),
            }),
            _ => None,
        }
    }

    fn grund(self, p: Adress) -> u64 {
        blanda(self.fro ^ u64::from(p.rum.map_or(0, |r| r.get())))
    }

    // Beräkna också på andra sidan en adressgräns. Mellanvärdena
    // är högst 85 bitar. Ingen återgång till kartans motsatta kant.
    fn y(fro: u64, x: i128, z: i128, lager: Hojdlager) -> i32 {
        let land = relief(fro, x, z, 6_144_000, 126_000);
        let vik = relief(fro ^ 1, x + 354_000, z - 967_000, 1_536_000, 57_000);
        let berg = relief(fro ^ 2, x - 49_000, z + 201_000, 384_000, 24_000);
        let klippa = relief(fro ^ 3, x + 31_000, z + 27_000, 96_000, 5_000);
        let mark = land + vik + berg + klippa;
        match lager {
            Hojdlager::Reach => mark,
            Hojdlager::HighDrift => 310_000 + mark / 2 + berg,
            Hojdlager::Underfold => -640_000 + mark / 3 - berg,
        }
    }

    pub fn hojd_mm(self, p: Adress) -> i32 {
        Self::y(self.grund(p), mm(p.x), mm(p.z), p.lager)
    }

    pub fn prov(self, p: Adress) -> Prov {
        let (x, z, fro) = (mm(p.x), mm(p.z), self.grund(p));
        let h = |dx: i128, dz: i128| Self::y(fro, x + dx, z + dz, p.lager);
        let hojd_mm = h(0, 0);
        Prov {
            hojd_mm,
            normal: [h(-500, 0) - h(500, 0), 1000, h(0, -500) - h(0, 500)],
            hav: p.lager == Hojdlager::Reach && hojd_mm <= 0,
        }
    }

    /// Samma passage från båda sidor, i alla lager. Sök en flack korsning
    /// 32 m på ömse sidor om kanten. Föredra land, annars en möjlig sjöled.
    /// En reserverad punkt, ännu ingen garanti om en farbar led inom området.
    pub fn passage(self, kant: Kant<OMRADE_MM>) -> Adress {
        let (a, b) = kant.par();
        let punkt = b.ursprung(0);
        let fro = self.grund(punkt);
        let ost = a.x() != b.x();
        let (dx, dz) = if ost { (32_000, 0) } else { (0, 32_000) };
        let val = nyckel(fro ^ if ost { 31 } else { 41 }, mm(punkt.x), mm(punkt.z));
        // Fyra åtskilda band, inga hörn. Även yttersta området har alltid
        // alla fyra punkter. Lika kostnad avgörs från norr eller väster.
        let mut bast = (i32::MAX, punkt);
        for i in 0..4 {
            let lucka = ((val >> (16 * i)) & 0xffff) as u32;
            let langs = i * 256_000 + 32_000 + lucka * 3;
            let p = kant.punkt(langs, 0).expect("punkt innanför kanten");
            let (x, z) = (mm(p.x), mm(p.z));
            let h = |d: i128| Self::y(fro, x + dx * d, z + dz * d, Hojdlager::Reach);
            let (vanster, mitt, hoger) = (h(-1), h(0), h(1));
            let kostnad = (vanster - mitt).abs()
                + (hoger - mitt).abs()
                + if vanster.min(mitt).min(hoger) <= 0 {
                    1_000_000
                } else {
                    0
                };
            if kostnad < bast.0 {
                bast = (kostnad, p);
            }
        }
        Adress {
            y_mm: self.hojd_mm(bast.1),
            ..bast.1
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use Hojdlager::*;

    fn plats(x: i64, z: i64, lager: Hojdlager) -> Adress {
        Adress {
            x: Axel::ny(x, 0).unwrap(),
            z: Axel::ny(z, 0).unwrap(),
            ..Adress::noll(None, lager)
        }
    }

    #[test]
    fn fast_kust_och_sjoled_i_version_ett() {
        assert!(Kust::ny(73, 0).is_none());
        assert!(Kust::ny(73, 2).is_none());
        let k = Kust::ny(73, 1).unwrap();
        let p = plats(1_000_000_000, -1, Reach)
            .flytta_mm([0, 0, 19])
            .unwrap();
        assert_eq!(
            k.prov(p),
            Prov {
                hojd_mm: -128_162,
                normal: [-5, 1000, -17],
                hav: true
            }
        );
        let a = p.ruta::<OMRADE_MM>();
        let kant = Kant::mellan(a, a.granne(-1, 0).unwrap()).unwrap();
        assert_eq!(
            k.passage(kant),
            a.ursprung(-158_609).flytta_mm([0, 0, 855_890]).unwrap()
        );
        assert_ne!(k.prov(p), Kust::ny(74, 1).unwrap().prov(p));
        assert_eq!(
            k.prov(p),
            k.prov(Adress {
                y_mm: i32::MAX,
                ..p
            })
        );
    }

    #[test]
    fn samma_kust_over_alla_sommar() {
        let k = Kust::ny(42, VERSION).unwrap();
        // Referensprovet behöver en halv meter även efter sista hörnet.
        for x in [
            i64::MIN + 1,
            -1_000_000_000,
            -1,
            0,
            1,
            1_000_000_000,
            i64::MAX - 1,
        ] {
            for z in [-9, 0, 782_000_000] {
                for lager in [HighDrift, Reach, Underfold] {
                    let p = plats(x, z, lager);
                    let a = p.ruta::<OMRADE_MM>();
                    for (dx, dz) in [(-1, 0), (0, -1)] {
                        let b = a.granne(dx, dz).unwrap();
                        let fram = Kant::mellan(a, b).unwrap();
                        let bak = Kant::mellan(b, a).unwrap();
                        let pass = k.passage(fram);
                        assert_eq!(pass, Kust::ny(42, VERSION).unwrap().passage(bak));
                        assert_eq!(pass.y_mm, k.hojd_mm(pass));
                        assert_eq!(pass.ruta::<OMRADE_MM>(), a);
                        assert_eq!(pass.flytta_mm([dx, 0, dz]).unwrap().ruta::<OMRADE_MM>(), b);
                        for d in [0, 1, 512_000, OMRADE_MM - 1, OMRADE_MM] {
                            let s = fram.punkt(d, 0).unwrap();
                            let t = b
                                .ursprung(0)
                                .flytta_mm([
                                    if dx == 0 { d as i64 } else { OMRADE_MM as i64 },
                                    0,
                                    if dz == 0 { d as i64 } else { OMRADE_MM as i64 },
                                ])
                                .unwrap();
                            let h = |i, j| k.hojd_mm(t.flytta_mm([i, 0, j]).unwrap());
                            let prov = k.prov(s);
                            assert_eq!(prov, k.prov(t));
                            assert_eq!(
                                prov.normal,
                                [h(-500, 0) - h(500, 0), 1000, h(0, -500) - h(0, 500)]
                            );
                            assert!((h(dx, dz) - prov.hojd_mm).abs() <= 4);
                        }
                    }
                }
            }
        }
    }

    #[test]
    fn gemensam_lodlinje_och_inga_omslag() {
        let k = Kust::ny(73, VERSION).unwrap();
        for x in [i64::MIN, -1, 0, i64::MAX] {
            let prov = |o, d| {
                k.prov(Adress {
                    x: Axel::ny(o, d).unwrap(),
                    ..plats(0, x, Reach)
                })
            };
            assert_ne!(prov(i64::MIN, 0), prov(i64::MAX, OMRADE_MM - 1));
            let [o, m, u] = [HighDrift, Reach, Underfold].map(|lager| {
                let a = plats(x, 0, lager).ruta::<OMRADE_MM>();
                k.passage(Kant::mellan(a, a.granne(0, 1).unwrap()).unwrap())
            });
            assert_eq!((o.x, o.z), (m.x, m.z));
            assert_eq!((u.x, u.z), (m.x, m.z));
            assert!(o.y_mm > m.y_mm && m.y_mm > u.y_mm);
            assert_eq!(
                o.y_mm - 310_000 - m.y_mm / 2,
                -(u.y_mm + 640_000 - m.y_mm / 3)
            );
        }
    }
}
