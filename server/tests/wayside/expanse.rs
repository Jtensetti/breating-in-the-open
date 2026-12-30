//! Jump only between runs of the temporary server. All walking and
//! subsequent saves go through the ordinary game session.
use super::*;
use karna::varld::{expanse::reach, o_yta, surface_floor, under_floor};

#[test]
fn three_floors_at_one_distant_address_survive_a_real_walk_and_restart() {
    let mut world = Fixture::new();
    let id = {
        let server = world.start(None);
        server.login(PLAYER).id
    };
    let (_, p) = reach::SIGHTS[16];
    // Walk across the same north/south collision chunk boundary three times.
    assert_eq!(p.y.rem_euclid(32.), 0.);
    for layer in 0..3 {
        let floor = |z| match layer {
            0 => surface_floor(p.x, z),
            1 => o_yta(p.x, z).unwrap(),
            _ => under_floor(p.x, z),
        };
        let start = vec3(p.x, floor(p.y - 2.), p.y - 2.);
        let goal = vec3(p.x, floor(p.y + 2.), p.y + 2.);
        {
            let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
            let position = serde_json::to_string(&start).unwrap();
            let changed = db
                .execute(
                    "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE namn = ?2",
                    [position.as_str(), PLAYER],
                )
                .unwrap();
            assert_eq!(changed, 1);
        }
        let stopped = {
            let server = world.start(None);
            let mut s = server.login(PLAYER);
            assert_eq!(s.id, id);
            assert!(s.jag.kropp.pos.distance(start) < 0.1);
            walk(from_mut(&mut s), goal);
            wait(&mut s, "coming to rest", |s| {
                s.jag.kropp.vel.length() < 0.001
            });
            let at = s.jag.kropp.pos;
            assert!(at.distance(goal) < 0.75 && at.z > p.y);
            assert!((at.y - floor(at.z)).abs() < 0.1);
            at
        };
        let server = world.start(None);
        let s = server.login(PLAYER);
        assert_eq!(s.id, id);
        assert!(s.jag.kropp.pos.distance(stopped) < 0.1);
    }
    world.audit();
}
