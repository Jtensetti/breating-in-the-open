//! Rehearse a hosted-world return from a closed database in a different directory.
use super::*;
use karna::kropp::Lage;
use karna::uppdrag::{SHOAL_ICE, SHOAL_SWIM};
use karna::varld::inkwell::{shoal, sounder};

const ORIN: u8 = 38;
const OBSERVER: &str = "Aster";

fn pair(server: &Server<'_>) -> [Session; 2] {
    let mut clients = [
        server.login(PLAYER),
        server.traveller(OBSERVER, "inkwell-second-profile", 0),
    ];
    until(&mut clients, "two neighbours", |c| {
        c[0].andra.contains_key(&c[1].id) && c[1].andra.contains_key(&c[0].id)
    });
    clients
}

fn swim_and_return(c: &mut [Session]) {
    // The target follows the solver's natural swimming depth. Keep the
    // observer connected and verify what their actual neighbour stream saw.
    let target = shoal() - Vec3::Y * 0.9;
    walk(c, target);
    until(c, "witnessed swim", |c| {
        c[0].journal.minnen.contains(&SHOAL_SWIM)
            && c[1].andra.get(&c[0].id).is_some_and(|peer| {
                peer.r.lage() == Lage::Sim && peer.r.pos.distance(shoal()) < 4.5
            })
    });
    assert!(!c[0].journal.minnen.contains(&SHOAL_ICE));
    talk(c, ORIN);
}

fn trade(c: &mut [Session]) {
    for s in c.iter_mut() {
        s.ut.clear();
    }
    c[0].kmd(Kmd::BytBjud(OBSERVER.into()));
    until(c, "invitation", |c| {
        c[1].ut
            .iter()
            .any(|m| matches!(m, TillKlient::Sag { nyckel, .. } if nyckel == "bjuden_byt"))
    });
    c[1].kmd(Kmd::BytBjud(PLAYER.into()));
    until(c, "two open trade windows", |c| {
        c.iter()
            .all(|s| s.ut.iter().any(|m| matches!(m, TillKlient::Byte(Some(_)))))
    });
    c[0].kmd(Kmd::BytLagg(vec![(Sak::Frostglas, 1)]));
    c[1].kmd(Kmd::BytLagg(vec![(Sak::Bar, 1)]));
    until(c, "both offers visible to both players", |c| {
        c.iter().enumerate().all(|(i, s)| {
            let mine = [Sak::Frostglas, Sak::Bar][i];
            let theirs = [Sak::Bar, Sak::Frostglas][i];
            s.ut.iter().any(|m| {
                matches!(m, TillKlient::Byte(Some(b))
                if b.mitt == [(mine, 1)] && b.ditt == [(theirs, 1)])
            })
        })
    });
    for s in c.iter_mut() {
        s.kmd(Kmd::BytKlar);
    }
    until(c, "settled exchange", exchanged);
}

fn exchanged(c: &[Session]) -> bool {
    c[0].mer.antal(Sak::Bar) == 6
        && c[1].mer.antal(Sak::Bar) == 4
        && c.iter().all(|s| s.mer.antal(Sak::Frostglas) == 1)
}

#[test]
fn the_orange_line_survives_trade_and_host_restore() {
    let mut original = Fixture::new();
    let ids = {
        let host = original.start(None);
        let mut c = pair(&host);
        for s in &mut c {
            s.kmd(Kmd::ValjFolk(2));
        }
        until(&mut c, "chosen travellers", |c| {
            c.iter().all(|s| s.mer.valt)
        });
        [c[0].id, c[1].id]
    };
    // Only the fresh starting positions change. All changes below this
    // point come through the normal server and two network sessions.
    {
        let db = rusqlite::Connection::open(original.0.join("wayside.db")).unwrap();
        for (i, id) in ids.iter().enumerate() {
            let mut p = sounder() + Vec3::Z * [-2., 2.][i];
            p.y = Varld::ny().hojd(p.x, p.z, true);
            let pos = serde_json::to_string(&p).unwrap();
            assert_eq!(
                db.execute(
                    "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE id = ?2",
                    rusqlite::params![pos, id],
                )
                .unwrap(),
                1
            );
        }
    }
    {
        let host = original.start(None);
        let mut c = pair(&host);
        assert!(c.iter().all(|s| s.jag.kropp.pos.distance(sounder()) < 3.));
        swim_and_return(&mut c);
        assert!(c[0].journal.aktiva.is_empty());
        accept(&mut c, ORIN);
        c[0].kmd(Kmd::Arbete {
            nr: ORIN,
            svar: Svar::Varor,
        });
        until(&mut c, "one light and one personal reward", |c| {
            c.iter().all(|s| s.vmer.fyrar == [ORIN])
                && c[0].journal.klara == [ORIN]
                && c[0].mer.antal(Sak::Frostglas) == 2
        });
        assert!(!c[1].journal.minnen.contains(&SHOAL_SWIM));
        assert_eq!(c[1].mer.antal(Sak::Frostglas), 0);
        trade(&mut c);
        c.swap(0, 1);
        talk(&mut c, ORIN);
        accept(&mut c, ORIN);
        rejected(&mut c, ORIN, "arbete_saknas");
    }
    original.audit();
    let mut restored = Fixture::new();
    let old = original.0.join("wayside.db");
    let new = restored.0.join("wayside.db");
    rusqlite::Connection::open(&old)
        .unwrap()
        .execute("VACUUM INTO ?1", [new.to_str().expect("UTF-8 temp path")])
        .unwrap();
    let before = std::fs::read(&old).unwrap();
    {
        let host = restored.start(None);
        let mut c = pair(&host);
        until(&mut c, "restored trade and shared light", |c| {
            exchanged(c) && c.iter().all(|s| s.vmer.fyrar == [ORIN])
        });
        assert_eq!([c[0].id, c[1].id], ids);
        assert_eq!(c[0].journal.klara, [ORIN]);
        assert!(c[0].journal.minnen.contains(&SHOAL_SWIM));
        assert_eq!(c[1].journal.aktiva, [ORIN]);
        assert!(!c[1].journal.minnen.contains(&SHOAL_SWIM));
        assert!(c.iter().all(|s| s.jag.kropp.pos.distance(sounder()) < 4.));
        talk(&mut c, ORIN);
        rejected(&mut c, ORIN, "arbete_klart");
        c.swap(0, 1);
        swim_and_return(&mut c);
        c[0].kmd(Kmd::Arbete {
            nr: ORIN,
            svar: Svar::Lamna,
        });
        until(&mut c, "second payment, same world", |c| {
            c[0].mer.antal(Sak::Bris) == 26
                && c[1].mer.antal(Sak::Bris) == 0
                && c.iter()
                    .all(|s| s.vmer.fyrar == [ORIN] && s.journal.klara == [ORIN])
        });
        c.swap(0, 1);
        assert!(exchanged(&c));
    }
    restored.audit();
    assert_eq!(std::fs::read(&old).unwrap(), before);
}
