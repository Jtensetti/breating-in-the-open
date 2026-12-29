//! Repeat an upgrade login from a closed world. Optionally create and reopen
//! the original with the actual previous archive's server.
use super::*;
use karna::varld::{strand, surface_floor};

fn save_position(dir: &Fixture) -> Vec3 {
    let c = rusqlite::Connection::open(dir.0.join("wayside.db")).unwrap();
    let p: String = c
        .query_row(
            "SELECT json_extract(data, '$.pos') FROM kar WHERE namn = ?1",
            [PLAYER],
            |row| row.get(0),
        )
        .unwrap();
    serde_json::from_str(&p).unwrap()
}

#[test]
fn swimmer_returns_on_dry_land_without_changing_the_previous_world() {
    let q = strand::islands()[3].centre;
    let land = vec3(q.x, surface_floor(q.x, q.y), q.y);
    assert!(land.y > 2.);
    rehearse("VEYR_PRE_STRAIT_SERVER",vec3(q.x, -0.9, q.y),land);
}

#[test]
fn the_previous_salt_pan_reopens_on_the_load_and_can_roll_back() {
    let w = &karna::varld::wards::all()[3];
    let old = w.yard();
    let top = vec3(old.x,w.screen().y1,old.z);
    assert!(top.y > old.y+1.5);
    rehearse("VEYR_PRE_YARD_SERVER",old,top);
}

fn rehearse(previous: &str, before_upgrade: Vec3, land: Vec3) {
    let old = std::env::var_os(previous).map(PathBuf::from);
    let source = old.clone().unwrap_or_else(server_binary);
    assert!(source.is_absolute() && source.is_file());
    let mut origin = Fixture::new();
    let (id, belongings) = {
        let server = origin.launch(None, &source);
        let s = server.login(PLAYER);
        (s.id, s.mer.saker.clone())
    };
    let file = origin.0.join("wayside.db");
    {
        let db = rusqlite::Connection::open(&file).unwrap();
        let pos = serde_json::to_string(&before_upgrade).unwrap();
        assert_eq!(
            db.execute(
                "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE id = ?2",
                rusqlite::params![pos, id]
            )
            .unwrap(),
            1
        );
    }
    let visit = |host: &Server<'_>| {
        let mut s = host.login(PLAYER);
        let start = s.tick;
        wait(&mut s, "restored traveller", |p| p.tick >= start + 24);
        assert_eq!(s.id, id);
        assert_eq!(s.mer.saker, belongings);
        assert!(s.journal.aktiva.is_empty() && s.journal.klara.is_empty());
    };
    if old.is_some() {
        visit(&origin.launch(None, &source));
        assert!(save_position(&origin).distance(before_upgrade) < 0.35);
    }
    let mut restored = Fixture::new();
    let dest = restored.0.join("wayside.db");
    rusqlite::Connection::open(&file)
        .unwrap()
        .execute("VACUUM INTO ?1", [dest.to_str().unwrap()])
        .unwrap();
    let before = std::fs::read(&file).unwrap();
    for _ in 0..2 {
        visit(&restored.start(None));
        let p = save_position(&restored);
        assert!(
            p.distance(land) < 0.35,
            "After upgrade expected {land:?}, saved {p:?}"
        );
    }
    restored.audit();
    assert_eq!(std::fs::read(&file).unwrap(), before);
    if old.is_some() {
        visit(&origin.launch(None, &source));
        assert!(save_position(&origin).distance(before_upgrade) < 0.35);
    }
}
