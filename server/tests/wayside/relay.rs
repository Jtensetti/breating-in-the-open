//! Move two travellers between regions only while the host is closed. Every
//! reading, including the second traveller's, comes from live interaction.
use super::*;
use karna::{kropp::Lage, varld::rescue::sites};

fn pair(host: &Server<'_>) -> [Session; 2] {
    let mut c = [
        host.login(PLAYER),
        host.traveller("Lark", "relay-witness", 0),
    ];
    until(&mut c, "both readers on the ground", |c| {
        c.iter()
            .all(|s| s.jag.kropp.lage == Lage::Mark && s.jag.rider.is_none())
            && c[0].andra.contains_key(&c[1].id)
            && c[1].andra.contains_key(&c[0].id)
    });
    c
}

fn readings(s: &Session) -> [usize; 3] {
    std::array::from_fn(|i| {
        s.journal
            .minnen
            .iter()
            .filter(|&&m| m == sites()[i].event)
            .count()
    })
}

fn read_at(world: &mut Fixture, ids: [u64; 2], index: usize, mut expected: [usize; 3]) {
    let site = &sites()[index];
    // Both profiles stand within reach. Proximity alone must give neither
    // one this mark, even while the other handles the rings.
    {
        let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
        let pos = serde_json::to_string(&site.approach).unwrap();
        assert_eq!(
            db.execute(
                "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE id IN (?2, ?3)",
                rusqlite::params![pos, ids[0], ids[1]],
            )
            .unwrap(),
            2
        );
    }
    let host = world.start(None);
    let mut c = pair(&host);
    assert_eq!([c[0].id, c[1].id], ids);
    assert!(
        c.iter()
            .all(|s| s.jag.kropp.pos.distance(site.approach) < 0.6)
    );
    assert_eq!(readings(&c[0]), expected);
    assert_eq!(readings(&c[1]), [0; 3]);
    expected[index] = 1;
    let d = site.pos - site.approach;
    let press = Indata {
        yaw: d.x.atan2(d.z),
        knappar: knapp::ANVAND,
        ..Default::default()
    };
    tick(&mut c, press);
    until(&mut c, "personal rescue mark", |c| {
        readings(&c[0]) == expected
    });
    for _ in 0..4 {
        tick(&mut c, Indata::default());
    }
    tick(&mut c, press);
    for _ in 0..8 {
        tick(&mut c, Indata::default());
    }
    assert_eq!(readings(&c[0]), expected);
    assert_eq!(readings(&c[1]), [0; 3]);
    assert!(
        c.iter()
            .all(|s| s.journal.aktiva.is_empty() && s.journal.klara.is_empty())
    );
}

#[test]
fn rescue_marks_follow_the_reader_across_layers_and_a_restored_host() {
    let mut source = Fixture::new();
    let ids = {
        let host = source.start(None);
        let mut c = pair(&host);
        for s in &mut c {
            s.kmd(Kmd::ValjFolk(2));
        }
        until(&mut c, "ready for the descent", |c| {
            c.iter().all(|s| s.mer.valt)
        });
        [c[0].id, c[1].id]
    };
    read_at(&mut source, ids, 2, [0, 0, 0]);
    read_at(&mut source, ids, 0, [0, 0, 1]);
    source.audit();
    let mut restored = Fixture::new();
    let old = source.0.join("wayside.db");
    let new = restored.0.join("wayside.db");
    rusqlite::Connection::open(&old)
        .unwrap()
        .execute("VACUUM INTO ?1", [new.to_str().unwrap()])
        .unwrap();
    let before = std::fs::read(&old).unwrap();
    read_at(&mut restored, ids, 1, [1, 0, 1]);
    {
        let host = restored.start(None);
        let mut c = pair(&host);
        assert_eq!([c[0].id, c[1].id], ids);
        assert_eq!(readings(&c[0]), [1; 3]);
        assert_eq!(readings(&c[1]), [0; 3]);
        c.swap(0, 1);
        let d = sites()[1].pos - c[0].jag.kropp.pos;
        tick(
            &mut c,
            Indata {
                yaw: d.x.atan2(d.z),
                knappar: knapp::ANVAND,
                ..Default::default()
            },
        );
        until(&mut c, "the second reader's first mark", |c| {
            readings(&c[0]) == [0, 1, 0]
        });
        assert_eq!(readings(&c[1]), [1; 3]);
    }
    {
        let host = restored.start(None);
        let c = pair(&host);
        assert_eq!(readings(&c[0]), [1; 3]);
        assert_eq!(readings(&c[1]), [0, 1, 0]);
    }
    restored.audit();
    assert_eq!(std::fs::read(old).unwrap(), before);
}
