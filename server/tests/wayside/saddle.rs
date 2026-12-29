//! Start with a closed test save containing a bonded animal. Exercise the
//! whistle, mount, pass and return through the hosted game protocol.
use super::*;
use karna::{
    Vec2,
    varld::{hojd, wards},
};

fn pair(host: &Server<'_>) -> [Session; 2] {
    let mut c = [
        host.login_at(PLAYER, 4),
        host.traveller("Pip", "second-reins", 4),
    ];
    until(&mut c, "both drovers on the lane", |c| {
        c[1].andra.contains_key(&c[0].id)
    });
    c
}

fn ride(c: &mut [Session], direction: Vec2, marker: Spar) {
    // Whistle three metres along the open lane, then approach on foot.
    let yaw = (-direction.y).atan2(direction.x);
    tick(
        c,
        Indata {
            yaw,
            knappar: knapp::VISSLA,
            ..Default::default()
        },
    );
    until(c, "called animal", |c| {
        c[0].andra
            .values()
            .any(|a| a.ser.sort == Sort::Ragbock && a.r.pos.distance(c[0].jag.kropp.pos) < 4.)
    });
    for _ in 0..16 {
        tick(
            c,
            Indata {
                dir: direction,
                ..Default::default()
            },
        );
    }
    tick(
        c,
        Indata {
            knappar: knapp::ANVAND,
            ..Default::default()
        },
    );
    until(c, "both clients see one rider", |c| {
        c[0].jag.rider == Some(Sort::Ragbock)
            && c[1]
                .andra
                .get(&c[0].id)
                .is_some_and(|a| a.ser.rider == Some(Sort::Ragbock))
    });
    let mut top = 0_f32;
    for _ in 0..240 {
        tick(
            c,
            Indata {
                dir: direction,
                knappar: knapp::SPRING,
                ..Default::default()
            },
        );
        let v = c[0].jag.kropp.vel;
        top = top.max(vec2(v.x, v.z).dot(direction));
        if c[0].journal.minnen.contains(&marker) {
            break;
        }
    }
    assert!(top > 11.5 && top < 12.6, "replicated gallop {top}");
    assert!(c[0].journal.minnen.contains(&marker));
    assert!(!c[1].journal.minnen.contains(&marker));
    for _ in 0..16 {
        tick(c, Indata::default());
    }
}

#[test]
fn the_return_ride_can_finish_on_a_restored_host() {
    let mut original = Fixture::new();
    let (a, b) = (Spar::Worksite(134), Spar::Worksite(135));
    let (stable, road) = wards::home(3);
    let ids = {
        let host = original.start(None);
        let c = pair(&host);
        [c[0].id, c[1].id]
    };
    let file = original.0.join("wayside.db");
    {
        let db = rusqlite::Connection::open(&file).unwrap();
        for (i, id) in ids.iter().enumerate() {
            let p = stable + road * (20. - 4. * i as f32);
            let pos = serde_json::to_string(&vec3(p.x, hojd(p.x, p.y), p.y)).unwrap();
            let animal = serde_json::to_string(&(i == 0).then_some(Sort::Ragbock)).unwrap();
            assert_eq!(db.execute(
                "UPDATE kar SET data = json_set(data, '$.pos', json(?1), '$.mer.tam', json(?2)) WHERE id = ?3",
                rusqlite::params![pos,animal,id],
            ).unwrap(), 1);
        }
    }
    {
        let host = original.start(None);
        let mut c = pair(&host);
        assert_eq!(c[0].mer.tam, Some(Sort::Ragbock));
        ride(&mut c, road, a);
        assert!(!c[0].journal.minnen.contains(&b));
    }
    original.audit();
    let mut copy = Fixture::new();
    let new = copy.0.join("wayside.db");
    rusqlite::Connection::open(&file)
        .unwrap()
        .execute("VACUUM INTO ?1", [new.to_str().unwrap()])
        .unwrap();
    let baseline = std::fs::read(&file).unwrap();
    {
        let host = copy.start(None);
        let mut c = pair(&host);
        assert_eq!([c[0].id, c[1].id], ids);
        assert_eq!(c[0].mer.tam, Some(Sort::Ragbock));
        assert!(c[1].mer.tam.is_none() && c[0].jag.rider.is_none());
        assert!(c[0].journal.minnen.contains(&a));
        assert!(!c[1].journal.minnen.contains(&a));
        ride(&mut c, -road, b);
    }
    copy.audit();
    assert_eq!(std::fs::read(file).unwrap(), baseline);
}
