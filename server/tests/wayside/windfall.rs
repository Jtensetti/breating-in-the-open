//! Rejoin in Pearwood after the river trip exercised in steg2::waterline.
use super::*;
use karna::kropp::Lage;
use karna::uppdrag::waterline::{self, JOB as HETTIE};

#[test]
fn the_net_is_shared_but_hettie_pays_only_the_witness() {
    let mut world = Fixture::new();
    let pair = |host: &Server<'_>| {
        [
            host.login(PLAYER),
            host.traveller("Linn", "windfall-neighbour", 0),
        ]
    };
    let ids = {
        let host = world.start(None);
        let c = pair(&host);
        [c[0].id, c[1].id]
    };
    // Place both at the cart road. Only Perry has made the trip. Keep the
    // conversation, acceptance, payment and common lamp entirely live.
    let river = waterline::pip();
    let swim = |p: Vec3| waterline::visit(p - Vec3::Y * 0.9, Lage::Sim).unwrap();
    let traces = [
        Spar::Vatten,
        waterline::draw(river.nodes[0] - Vec3::Y * 0.9).unwrap(),
        swim(river.nodes[5]),
        swim(waterline::mouth(river)),
    ];
    {
        let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
        let here = arbete(HETTIE).unwrap().pos;
        for (i, id) in ids.iter().enumerate() {
            let pos = serde_json::to_string(&(here + Vec3::Z * [-1., 3.][i])).unwrap();
            assert_eq!(
                db.execute(
                    "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE id = ?2",
                    rusqlite::params![pos, id],
                )
                .unwrap(),
                1
            );
        }
        assert_eq!(
            db.execute(
                "UPDATE kar SET data = json_set(data, '$.journal.minnen', json(?1)) WHERE id = ?2",
                rusqlite::params![serde_json::to_string(&traces).unwrap(), ids[0]],
            )
            .unwrap(),
            1
        );
    }
    let paid = |c: &[Session]| {
        c.iter().all(|s| s.vmer.fyrar == [HETTIE])
            && c[0].journal.klara == [HETTIE]
            && c[0].journal.aktiva.is_empty()
            && c[0].mer.antal(Sak::Bris) == 36
    };
    {
        let host = world.start(None);
        let mut c = pair(&host);
        until(&mut c, "both in Pearwood", |c| {
            c[1].andra.contains_key(&c[0].id)
        });
        assert!(traces.iter().all(|t| c[0].journal.minnen.contains(t)));
        assert!(!c[0].journal.minnen.contains(&Spar::Motte(HETTIE)));
        talk(&mut c, HETTIE);
        accept(&mut c, HETTIE);
        assert!(
            c.iter()
                .all(|s| s.vmer.fyrar.is_empty() && s.mer.antal(Sak::Bris) == 0)
        );
        c[0].kmd(Kmd::Arbete {
            nr: HETTIE,
            svar: Svar::Lamna,
        });
        until(&mut c, "shared net and one payment", paid);
        assert!(c[1].journal.klara.is_empty() && c[1].journal.aktiva.is_empty());
        assert_eq!(c[1].mer.antal(Sak::Bris), 0);
    }
    {
        let host = world.start(None);
        let mut c = pair(&host);
        assert_eq!([c[0].id, c[1].id], ids);
        until(&mut c, "saved net and receipt", paid);
        talk(&mut c, HETTIE);
        rejected(&mut c, HETTIE, "arbete_klart");
        assert!(paid(&c));
        assert!(c.iter().all(|s| s.mer.antal(Sak::Vass) == 0));
        assert_eq!(c[1].mer.antal(Sak::Bris), 0);
        assert!(c[1].journal.klara.is_empty());
    }
    world.audit();
}
