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
        place_before_login(&world, start);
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

fn place_before_login(world: &Fixture, start: Vec3) {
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

#[test]
fn split_quay_save_on_the_gangway_and_finish_on_the_far_bank() {
    let deck = karna::varld::expanse::landings::gangway();
    let centre = vec3(deck.x, deck.y1, deck.z);
    let forward = vec3(deck.rot.cos(), 0., deck.rot.sin());
    let bank = |side: f32| {
        let v = centre + forward * side * (deck.hx + 4.);
        v.with_y(surface_floor(v.x, v.z))
    };
    assert!(surface_floor(centre.x, centre.z) < -2.);
    let mut world = Fixture::new();
    let id = {
        let server = world.start(None);
        server.login(PLAYER).id
    };
    // Place the test traveller once. Only normal session input and saves
    // are used from the near bank onwards, including both server restarts.
    place_before_login(&world, bank(-1.));
    let mut saved = bank(-1.);
    for to in [centre, bank(1.)] {
        let server = world.start(None);
        let mut s = server.login(PLAYER);
        assert_eq!(s.id, id);
        assert!(s.jag.kropp.pos.distance(saved) < 0.1);
        walk(from_mut(&mut s), to);
        wait(&mut s, "coming to rest", |s| {
            s.jag.kropp.vel.length() < 0.001
        });
        saved = s.jag.kropp.pos;
        assert!(saved.distance(to) < 0.75 && saved.y > 2.);
    }
    {
        let server = world.start(None);
        let s = server.login(PLAYER);
        assert_eq!(s.id, id);
        assert!(s.jag.kropp.pos.distance(saved) < 0.1);
    }
    world.audit();
}

#[test]
fn hooked_rift_cinder_road_survives_a_restart_in_both_directions() {
    use karna::kemi::Mark;
    use karna::varld::{BIT, expanse::deep};

    let road = deep::roads()
        .iter()
        .find(|r| r.from == "The Hooked Rift" && r.to == "The Black Curtain")
        .expect("outer circuit inspection road");
    // The first collision seam west of the junction lies about 16 m down
    // the packed cinder lane. Both stops are past the bare junction apron.
    let stop = |metres: f32| {
        let p = road.point(metres / road.length());
        vec3(p.x, under_floor(p.x, p.y), p.y)
    };
    let (near, far) = (stop(13.), stop(20.));
    let chunk = |p: Vec3| (p.x / BIT).floor();
    assert_eq!(chunk(near) - chunk(far), 1.);

    let mut world = Fixture::new();
    let id = {
        let server = world.start(None);
        server.login(PLAYER).id
    };
    let on_road = |s: &Session| {
        let p = s.jag.kropp.pos;
        assert_eq!(s.id, id);
        assert!(road.wear(vec2(p.x, p.z)) >= 0.5);
        assert_eq!(s.varld.mark(p.x, p.z, true), Mark::Aska);
        assert!((p.y - under_floor(p.x, p.z)).abs() < 0.1);
        p
    };

    place_before_login(&world, near);
    let mut saved = near;
    for goal in [far, near] {
        let server = world.start(None);
        let mut s = server.login(PLAYER);
        assert!(on_road(&s).distance(saved) < 0.1);
        walk(from_mut(&mut s), goal);
        wait(&mut s, "coming to rest", |s| {
            s.jag.kropp.vel.length() < 0.001
        });
        saved = on_road(&s);
        assert!(saved.distance(goal) < 0.75);
        assert_eq!(chunk(saved), chunk(goal));
    }
    {
        let server = world.start(None);
        let s = server.login(PLAYER);
        assert!(on_road(&s).distance(saved) < 0.1);
    }
    world.audit();
}
