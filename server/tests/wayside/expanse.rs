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
    place_character(world, PLAYER, start);
}

fn place_character(world: &Fixture, name: &str, start: Vec3) {
    let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
    let position = serde_json::to_string(&start).unwrap();
    let changed = db
        .execute(
            "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE namn = ?2",
            [position.as_str(), name],
        )
        .unwrap();
    assert_eq!(changed, 1);
}

#[test]
fn two_players_share_the_felled_birch_and_only_one_keeps_the_wood_after_reload() {
    use karna::varld::ecology::Kind;
    let woods = Varld::ny();
    let q = reach::SIGHTS[11].1;
    let mut first = None;
    woods.plants_near(vec3(q.x, 30., q.y), 128., |p| {
        if first.is_none() && p.kind == Kind::Birch {
            first = Some(*p);
        }
    });
    let tree = first.unwrap();
    let key = tree.key();
    let at = tree.pos - Vec3::Z * (tree.obstacle().unwrap().r + 0.95);
    let at = at.with_y(surface_floor(at.x, at.z));
    let watch = at + Vec3::X * 5.;
    let watch = watch.with_y(surface_floor(watch.x, watch.z));
    let mut world = Fixture::new();
    let other = "Fenn";
    {
        let server = world.start(None);
        let _one = server.login(PLAYER);
        let _two = server.login(other);
    }
    place_character(&world, PLAYER, at);
    place_character(&world, other, watch);

    let wood = |s: &Session| s.mer.antal(Sak::Tra);
    let balance;
    {
        let server = world.start(None);
        let mut pair = [server.login(PLAYER), server.login(other)];
        assert!(pair[0].jag.kropp.pos.distance(at) < 0.2);
        balance = [wood(&pair[0]), wood(&pair[1])];
        assert!(pair.iter().all(|s| !s.varld.cut_down(key)));
        // Ordinary attack input over the socket, including releases.
        for frame in 0..96 {
            let press = frame % 16 == 0;
            tick(
                &mut pair,
                Indata {
                    knappar: if press { knapp::SLAG } else { 0 },
                    ..Default::default()
                },
            );
            if pair[0].varld.cut_down(key) {
                break;
            }
        }
        until(&mut pair, "shared cut and wood", |c| {
            c.iter().all(|s| s.varld.cut_down(key)) && wood(&c[0]) == balance[0] + 2
        });
        assert_eq!(wood(&pair[1]), balance[1]);
    }
    {
        let server = world.start(None);
        for (name, expected) in [(other, balance[1]), (PLAYER, balance[0] + 2)] {
            let mut s = server.login(name);
            wait(&mut s, "harvest after restart", |s| s.varld.cut_down(key));
            assert_eq!(wood(&s), expected);
        }
    }
    world.audit();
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

#[test]
fn save_beside_a_bed_at_thimble_wood_and_walk_back_to_the_farm_lane_after_restart() {
    use karna::varld::towns::{StationKind, destination, fields};
    let (house, bed) = destination(3_511_000_143, 0, 0).unwrap();
    assert_eq!(bed.kind, StationKind::Bed);
    assert!(fields::garden(house).is_some());
    let p = house.world(vec3(0., 0., house.hz + 2.86));
    let lane = p.with_y(surface_floor(p.x, p.z));
    let turn = house.world(bed.stand.with_x(0.));
    let stop = house.world(bed.stand);
    let mut world = Fixture::new();
    let id = {
        let server = world.start(None);
        server.login(PLAYER).id
    };
    place_before_login(&world, lane);
    let saved = {
        let server = world.start(None);
        let mut s = server.login(PLAYER);
        assert!(s.jag.kropp.pos.distance(lane) < 0.1);
        for at in [house.pos, turn, stop] {
            walk(from_mut(&mut s), at);
        }
        wait(&mut s, "beside the bed", |s| {
            s.jag.kropp.vel.length() < 0.001
        });
        assert!(s.jag.kropp.pos.distance(stop) < 0.65);
        s.jag.kropp.pos
    };
    {
        let server = world.start(None);
        let mut s = server.login(PLAYER);
        assert_eq!(s.id, id);
        assert!(s.jag.kropp.pos.distance(saved) < 0.1);
        for at in [turn, house.pos, lane] {
            walk(from_mut(&mut s), at);
        }
    }
    world.audit();
}
