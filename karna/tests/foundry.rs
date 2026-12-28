//! Walk over the old haul line with the same ground, input and obstacles as a player.
use karna::{
    DT, Vec2, Vec3,
    instans::Rum,
    kemi::Mark,
    kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, WALK, knapp, steg},
    proto::{avkvantisera, kvantisera},
    varld::{Obj, Objekt, Varld, by, dungeon, foundry, vag_avst},
    vec2, vec3,
};

fn outdoors(world: &Varld) -> Omgivning<'_> {
    Omgivning {
        varld: world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    }
}

fn ground(world: &Varld, p: Vec2) -> Vec3 {
    vec3(p.x, world.hojd(p.x, p.y, false), p.y)
}

fn spill(world: &Varld, index: usize) -> Obj {
    let p = ground(world, foundry::SPILL[index]);
    let mut placed = None;
    world.objekt_nara(p, 1., |o| {
        if o.sort == Objekt::Spill && o.pos.distance(p) < 0.05 {
            assert!(placed.replace(*o).is_none(), "duplicate spill at {p:?}");
        }
    });
    let object = placed.unwrap_or_else(|| panic!("missing grounded spill at {p:?}"));
    assert_eq!(object.id, 0xd400_0000 + index as u32);
    object
}

#[test]
fn climb_the_unmarked_haul_line_and_rejoin_the_cart_road() {
    let world = Varld::ny();
    let mut env = outdoors(&world);
    let mut walker = Kropp {
        pos: ground(&world, foundry::LANE[1]),
        ork: MANNISKA.maxork,
        ..Default::default()
    };
    let bell = spill(&world, 2);
    let suspension = bell.pos + Vec3::Y * 1.67;
    let yard = ground(&world, foundry::LANE[6].lerp(foundry::LANE[7], 0.5)) + Vec3::Y * 0.2;
    let haul = |metres: f32| by(0) + (dungeon(0) - by(0)).normalize() * metres;
    let junction = vec2(-280., 744.);
    assert_eq!(foundry::LANE.last(), Some(&junction));
    let mut walk = |goal: Vec2| {
        let flat = |p: Vec3| vec2(p.x, p.z);
        let limit = ((goal.distance(flat(walker.pos)) + 2.) / (WALK * DT)).ceil() as usize;
        for _ in 0..limit {
            let d = goal - flat(walker.pos);
            if d.length() < 0.15 {
                return walker.pos;
            }
            let input = avkvantisera(&kvantisera(&Indata {
                dir: d.normalize(),
                yaw: d.x.atan2(d.y),
                pitch: -0.12,
                knappar: knapp::WALK,
            }));
            steg(&mut walker, &MANNISKA, &input, &env, false, DT);
            env.tid += DT as f64;
            assert_eq!(walker.lage, Lage::Mark, "lost footing at {:?}", walker.pos);
            assert!(!matches!(
                env.marktyp(walker.pos),
                Mark::Lava | Mark::Vatten
            ));
            assert_eq!(walker.ork, MANNISKA.maxork);
        }
        panic!("blocked at {:?} towards {goal:?}", walker.pos);
    };

    // The low approach hides the fallen bell. The ridge gives a view down
    // into the yard from well outside the worn and cleared strip of road.
    let approach = walk(haul(151.));
    let crest = walk(haul(202.));
    let descent = walk(haul(267.));
    let back = walk(junction);
    assert!(crest.y > approach.y.max(descent.y) + 7.);
    assert!(vag_avst(vec2(crest.x, crest.z)) > 25.);
    assert!(vag_avst(vec2(back.x, back.z)) < 0.2);
    for target in [suspension, yard] {
        assert!(
            !env.fri_sikt(approach + Vec3::Y * 1.6, target),
            "early view of {target:?}"
        );
        assert!(
            env.fri_sikt(crest + Vec3::Y * 1.6, target),
            "lost view of {target:?}"
        );
    }
}

#[test]
fn cart_mould_and_bell_have_solid_unobstructed_footings() {
    let world = Varld::ny();
    let env = outdoors(&world);
    let mut nearby = Vec::new();
    for i in 0..3 {
        let object = spill(&world, i);
        let solid = object.hinder().expect("a spill must block movement");
        let base = object.pos;
        assert!(solid.r > MANNISKA.r && solid.y1 > base.y + 0.9);
        // Include the space taken by a walker inspecting the object.
        env.hinder(base, solid.r + 2. * MANNISKA.r, &mut nearby);
        let touching: Vec<_> = nearby
            .iter()
            .filter(|h| h.y1 > base.y && h.y0 < base.y + MANNISKA.h)
            .map(|h| h.id)
            .collect();
        assert_eq!(touching, [object.id], "blocked spill {i} at {base:?}");
        for k in 0..16 {
            let dir = Vec2::from_angle(std::f32::consts::TAU * k as f32 / 16.);
            let foot = ground(&world, foundry::SPILL[i] + dir * solid.r);
            assert!(
                (foot.y - base.y).abs() < 0.2,
                "uneven footing {i}: {base:?} to {foot:?}"
            );
            assert!(!matches!(env.marktyp(foot), Mark::Lava | Mark::Vatten));
        }
    }
}

#[test]
fn the_bronze_run_descends_from_mould_to_bell() {
    let v = Varld::ny();
    let [_, start, end] = foundry::SPILL;
    let mut last = v.hojd(start.x, start.y, false);
    let top = last;
    for n in 1..=200 {
        let q = start.lerp(end, n as f32 / 200.);
        let y = v.hojd(q.x, q.y, false);
        assert!(
            y <= last + 0.0001,
            "spill goes uphill at {q:?} from {last} to {y}"
        );
        if n < 200 {
            assert!(foundry::slag(q));
        }
        last = y;
    }
    assert!(top - last > 0.8);
}
