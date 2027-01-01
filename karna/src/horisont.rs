//! Low-resolution height map for a place and its nearest neighbours.
//! The game client itself still uses its older detail net for the starting land.
use crate::adress::{Adress, OMRADE_MM, Omrade};
use crate::kust::Kust;
use std::collections::BTreeMap;

pub const STEG: usize = 32;
pub const SIDA: usize = STEG + 1;
const MM: i64 = OMRADE_MM as i64 / STEG as i64;
pub type Blad = [i32; SIDA * SIDA];

pub struct Horisont {
    kust: Kust,
    blad: BTreeMap<Omrade, Box<Blad>>,
}

impl Horisont {
    pub fn ny(kust: Kust) -> Self {
        Self {
            kust,
            blad: BTreeMap::new(),
        }
    }

    pub fn blad(&self, vid: Omrade) -> Option<&Blad> {
        self.blad.get(&vid).map(Box::as_ref)
    }

    pub fn antal(&self) -> usize {
        self.blad.len()
    }

    /// Every sheet holds its own eastern and southern edges. Samples from
    /// adjoining sheets must be comparable even in separate processes.
    /// At the limit of representation the previous window is left untouched.
    pub fn flytta(&mut self, till: Adress) -> Option<usize> {
        let mitt: Omrade = till.ruta();
        mitt.granne(-1, -1)?;
        mitt.granne(2, 2)?; // the south-east corner of the last sheet
        let mut behov = [mitt; 9];
        for (i, plats) in behov.iter_mut().enumerate() {
            *plats = mitt.granne(i as i64 % 3 - 1, i as i64 / 3 - 1)?;
        }
        self.blad.retain(|p, _| behov.contains(p));
        let nya = 9 - self.blad.len();
        for p in behov {
            self.blad.entry(p).or_insert_with(|| {
                let origo = p.ursprung(0);
                let mut blad = Box::new([0; SIDA * SIDA]);
                for (i, h) in blad.iter_mut().enumerate() {
                    let x = (i % SIDA) as i64 * MM;
                    let z = (i / SIDA) as i64 * MM;
                    let q = origo.flytta_mm([x, 0, z]).expect("kontrollerad utbredning");
                    *h = self.kust.hojd_mm(q);
                }
                blad
            });
        }
        Some(nya)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::adress::{Axel, Hojdlager::*};
    use crate::kust::VERSION;
    #[test]
    fn delar_kanter_men_inte_lager() {
        let mut vy = Horisont::ny(Kust::ny(42, VERSION).unwrap());
        for x in [-1_000_000_000, -1, 0, 1_000_000_000] {
            let p = Adress {
                x: Axel::ny(x, 0).unwrap(),
                ..Adress::noll(None, Reach)
            };
            let mitt: Omrade = p.ruta();
            assert_eq!(vy.flytta(p), Some(9));
            assert_eq!(vy.flytta(p), Some(0));
            let b = vy.blad(mitt).unwrap();
            let v = vy.blad(mitt.granne(-1, 0).unwrap()).unwrap();
            let s = vy.blad(mitt.granne(0, 1).unwrap()).unwrap();
            for i in 0..SIDA {
                assert_eq!(b[i * SIDA], v[(i + 1) * SIDA - 1]);
                assert_eq!(b[STEG * SIDA + i], s[i]);
            }
            assert_eq!(vy.flytta(p.flytta_mm([-1, 0, 0]).unwrap()), Some(3));
            assert_eq!(vy.flytta(p.flytta_mm([0, 0, -1]).unwrap()), Some(5));
            assert_eq!(
                vy.flytta(Adress {
                    lager: Underfold,
                    ..p
                }),
                Some(9)
            );
            assert!(vy.blad(mitt).is_none());
            assert_eq!(vy.antal(), 9);
        }
    }
    #[test]
    fn sista_adressen_bevarar_senaste_underlag() {
        let mut vy = Horisont::ny(Kust::ny(0, VERSION).unwrap());
        let p = Adress::noll(None, HighDrift);
        vy.flytta(p).unwrap();
        assert_eq!(
            vy.flytta(Adress {
                x: Axel::ny(i64::MAX - 1, 0).unwrap(),
                ..p
            }),
            None
        );
        assert!(vy.blad(p.ruta()).is_some());
        assert_eq!(vy.antal(), 9);
    }
}
