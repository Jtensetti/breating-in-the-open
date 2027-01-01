//! Low-resolution map probe. Compare the output of two fresh processes with cmp.
//! The first argument can be baklanges, for reverse order. No populated cells are created.
use karna::adress::{Adress, Axel, Hojdlager::*, Kant, Omrade};
use karna::horisont::{Blad, Horisont, SIDA, STEG};
use karna::kust::{Kust, VERSION};
use std::io::{self, Write};

fn main() -> io::Result<()> {
    let bak = std::env::args().nth(1).as_deref() == Some("baklanges");
    let kust = Kust::ny(5729, VERSION).unwrap();
    let mut vy = Horisont::ny(kust);
    let mut blad = 0;
    let mut kanter = 0;
    let mut topp = 0;
    let mut ut = io::BufWriter::new(io::stdout().lock());
    // In each direction of travel, first from the origin and then far away.
    // The same route in the opposite order must give exactly the same sample profile.
    for avstand in [0_i64, 1_000_000_000] {
        for (dx, dz) in [
            (0, 1),
            (1, 1),
            (1, 0),
            (1, -1),
            (0, -1),
            (-1, -1),
            (-1, 0),
            (-1, 1),
        ] {
            for lager in [Reach, HighDrift, Underfold] {
                let start = Adress {
                    x: Axel::ny(dx * avstand, 0).unwrap(),
                    z: Axel::ny(dz * avstand, 0).unwrap(),
                    ..Adress::noll(None, lager)
                };
                // Keep only this row's check values in memory. The length
                // of the journey does not affect the terrain's working memory.
                let mut prov = [[0_i32; 12]; 128];
                for i in 0..128 {
                    let k = if bak { 127 - i } else { i };
                    let ruta: Omrade = start.ruta::<1_024_000>().granne(k * dx, k * dz).unwrap();
                    let p = ruta.ursprung(0);
                    blad += vy.flytta(p).unwrap();
                    topp = topp.max(vy.antal());
                    let mitt = vy.blad(ruta).unwrap();
                    let mut rad = [0; 12];
                    for (n, (x, z)) in [(1, 0), (0, 1)].into_iter().enumerate() {
                        let granne = ruta.granne(x, z).unwrap();
                        let g = vy.blad(granne).unwrap();
                        for j in 0..SIDA {
                            let (a, b) = if x == 1 {
                                (j * SIDA + STEG, j * SIDA)
                            } else {
                                (STEG * SIDA + j, j)
                            };
                            assert_eq!(mitt[a], g[b]);
                        }
                        kanter += 1;
                        let kant = Kant::mellan(ruta, granne).unwrap();
                        let q = kust.passage(kant);
                        let matchning = kust.passage(Kant::mellan(granne, ruta).unwrap());
                        assert_eq!(q, matchning);
                        let v = kust.prov(q);
                        assert_eq!(v.hojd_mm, q.y_mm);
                        rad[6 * n..6 * n + 6].copy_from_slice(&[
                            q.x.mm() as i32,
                            q.z.mm() as i32,
                            v.hojd_mm,
                            v.normal[0],
                            v.normal[2],
                            i32::from(v.hav),
                        ]);
                    }
                    prov[k as usize] = rad;
                }
                for rad in prov {
                    for v in rad {
                        ut.write_all(&v.to_le_bytes())?;
                    }
                }
            }
        }
    }
    ut.flush()?;
    eprintln!(
        "{blad} byggda blad, {kanter} kontrollerade kanter med {SIDA} höjder, högst {topp} blad ({} byte rena höjddata)",
        topp * size_of::<Blad>()
    );
    Ok(())
}
