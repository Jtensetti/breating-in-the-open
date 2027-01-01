//! Compare the same input on real, reachable two-metre cells. Use the
//! controller and its fixed tick, including server-side rider dimensions.
use glam::Vec3Swizzles;
use super::*;
use crate::{
    DT,
    data::Sort,
    kropp::{Indata, Kropp, Lage, MANNISKA, knapp, steg},
    proto::JagLage,
    strid::fysik,
    varld::{Varld, surface_floor},
    vec3,
};
use Mark::*;

const PATCHES: [(Mark, f32, f32); 8] = [
    (Sten, 21., -19.),
    (Sand, -641., -69.),
    (Lera, -637., -73.),
    (Jord, -587., 89.),
    (Grus, 105., -645.),
    (Torv, -2061., -71.),
    (Gras, 27., -25.),
    (Mineral, 1047., -41.),
];

fn outside(world: &Varld) -> Omgivning<'_> {
    Omgivning {
        varld: world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    }
}

#[test]
fn braking_on_eight_dry_and_wet_beds_with_boots_and_hooves() {
    let v = Varld::ny();
    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: 100.,
        orkfaktor: 1.,
        ..Default::default()
    });
    for (m, x, z) in PATCHES {
        let p = vec3(x, surface_floor(x, z), z);
        for f in [MANNISKA, mount] {
            let stop = |field| {
                let read = |_, _| field;
                let o = Omgivning {
                    falt: &read,
                    ..outside(&v)
                };
                assert_eq!(o.marktyp(p), m);
                let mut k = Kropp {
                    pos: p,
                    vel: Vec3::X * 2.5,
                    ork: 100.,
                    ..Default::default()
                };
                for _ in 0..30 {
                    steg(&mut k, &f, &Indata::default(), &o, false, DT);
                    assert_eq!(o.marktyp(k.pos), m, "{p:?} to {:?}", k.pos);
                    assert_eq!(k.lage, Lage::Mark);
                    assert_eq!(k.vagg, Vec3::ZERO, "{m:?} at {p:?}");
                }
                (k.pos.x - x, k.vel.x)
            };
            let (dry, _) = stop(None);
            let (wet, final_speed) = stop(Some(Falt::Blott));
            println!(
                "Stop {m:?} mounted={} dry={dry:.3} m wet={wet:.3} m",
                f.rider
            );
            assert!(
                dry > 0.08 && wet > 0.08 && final_speed.abs() < 0.14,
                "{m:?}"
            );
            if m == Sand {
                assert!(wet < dry);
            } else {
                assert!(wet > dry);
            }
        }
    }
}

#[test]
fn a_rain_band_has_a_dry_side_and_cannot_reach_roofed_cells() {
    let v = Varld::ny();
    let p = vec3(-2061., surface_floor(-2061., -71.), -71.);
    let mut scene = outside(&v);
    assert_eq!(scene.marktyp(p), Torv);
    let time = (0..1200).find(|t| rain(p, *t as f64) > 0.85).unwrap() as f64;
    assert!(rain(p, 0.) < 0.05);
    scene.tid = time;
    assert!(scene.rain(p) > 0.85);
    assert_eq!(scene.rain(p.with_y(-610.)), 0.);
    let beam = Hinder::lada(p.x, p.z, 2., 4., 0.4, p.y + 3., p.y + 3.4);
    let shelter = Omgivning {
        extra: &[beam],
        ..scene
    };
    assert_eq!(shelter.rain(p), 0.);
    assert!(shelter.rain(p + Vec3::X * 6.) > 0.7);
    let sprint = |o: &Omgivning| {
        let f = fysik(&JagLage {
            rider: Some(Sort::Stenbagge),
            maxork: 100.,
            orkfaktor: 1.,
            ..Default::default()
        });
        let mut k = Kropp {
            pos: p,
            ork: 100.,
            ..Default::default()
        };
        for _ in 0..5 {
            steg(
                &mut k,
                &f,
                &Indata {
                    dir: Vec2::X,
                    knappar: knapp::SPRING,
                    ..Default::default()
                },
                o,
                false,
                DT,
            );
        }
        (k.pos.x - p.x, k.ork)
    };
    let dry = sprint(&outside(&v));
    let wet = sprint(&scene);
    let covered = sprint(&shelter);
    println!("Peat, 5 ticks (m, stamina) dry {dry:?} wet {wet:?} covered {covered:?}");
    assert!(dry.0 > wet.0 && dry.1 > wet.1);
    assert_eq!(dry, covered);
}

#[test]
fn a_supported_deck_and_a_hard_lane_carry_weight_over_soft_ground() {
    let v = Varld::ny();
    let p = vec3(-2061., surface_floor(-2061., -71.), -71.);
    let o = outside(&v);
    let input = Indata {
        dir: Vec2::X,
        ..Default::default()
    };
    let platform = Hinder::lada(p.x, p.z, 4., 4., 0., p.y + 0.8, p.y + 1.);
    let deck = Omgivning {
        extra: &[platform],
        ..o
    };
    let mut k = Kropp {
        pos: p + Vec3::Y,
        ork: 100.,
        ..Default::default()
    };
    for _ in 0..25 {
        steg(&mut k, &MANNISKA, &input, &deck, false, DT);
    }
    assert!((k.vel.x - MANNISKA.ga).abs() < 0.005);
    assert_eq!(k.pos.y, p.y + 1.);
    for (m, _, _) in PATCHES {
        let iced = Contact::new(m, Some(Falt::Is), 0., false, true);
        let wet = Contact::new(m, Some(Falt::Blott), 1., false, true);
        let solid = Contact::new(m, None, 0., true, true);
        assert!(iced.grip < wet.grip && iced.drag < wet.drag);
        assert_eq!(solid.pace, 1.);
        assert_eq!(solid.resistance(0.), 0.);
        let slope = vec3(-0.5, 0.8660254, 0.);
        assert!(
            wet.traverse(Vec2::X, Vec2::ZERO, slope).0 < wet.traverse(Vec2::Y, Vec2::ZERO, slope).0
        );
        assert!(
            wet.traverse(Vec2::ZERO, -Vec2::X, slope).1
                < wet.traverse(Vec2::ZERO, Vec2::Y, slope).1
        );
    }
}

#[test]
fn passing_front_respects_western_fens_and_the_salt_shadow() {
    let sample = |i: usize| {
        let q = expanse::reach::SIGHTS[i].1;
        let p = vec3(q.x, 5., q.y);
        (0..3600).filter(|s| rain(p, *s as f64) > 0.55).count()
    };
    let (fens, salt, frost) = (sample(15), sample(9), sample(8));
    println!(
        "Seconds of steady rain in one hour, Wispwater {fens}, Copper Basin {salt}, Harp Spine {frost}"
    );
    assert!(fens > salt * 3 && fens > 1000);
    assert_eq!(frost, 0);
}

#[test]
fn the_same_wet_peat_catches_boots_and_hooves_on_three_different_floors() {
    use crate::varld::under_floor;
    let v = Varld::ny();
    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: 100.,
        orkfaktor: 1.,
        ..Default::default()
    });
    let patches = [
        (
            "Wispwater Fen",
            vec3(-385491., surface_floor(-385491., -98313.), -98313.),
        ),
        (
            "The Keel in the Clouds",
            vec3(-96063., o_yta(-96063., -14071.).unwrap(), -14071.),
        ),
        (
            "The Joined Keels",
            vec3(-96025., under_floor(-96025., -13973.), -13973.),
        ),
    ];
    for (name, p) in patches {
        let start = |rider, field| {
            let wet = |_, _| field;
            let mut o = Omgivning {
                falt: &wet,
                ..outside(&v)
            };
            assert_eq!(o.marktyp(p), Torv, "{name}");
            assert!(o.vatten(p) < p.y);
            o.tid = (0..1200)
                .step_by(10)
                .find(|t| standing(Torv, p, *t as f64) == 0.)
                .unwrap() as f64;
            let mut k = Kropp {
                pos: p,
                ork: 100.,
                ..Default::default()
            };
            for _ in 0..3 {
                let input = Indata {
                    dir: Vec2::X,
                    knappar: knapp::SPRING,
                    ..Default::default()
                };
                steg(
                    &mut k,
                    if rider { &mount } else { &MANNISKA },
                    &input,
                    &o,
                    false,
                    DT,
                );
                assert_eq!(k.lage, Lage::Mark, "{name}");
                assert_eq!(k.vagg, Vec3::ZERO, "{name}");
                assert_eq!(o.marktyp(k.pos), Torv, "{name}");
            }
            k
        };
        for rider in [false, true] {
            let dry = start(rider, None);
            let damp = start(rider, Some(Falt::Blott));
            assert!(
                damp.vel.x > 0. && damp.vel.x < dry.vel.x && damp.ork < dry.ork,
                "{name} rider {rider} dry {dry:?} soaked {damp:?}"
            );
        }
    }
}

#[test]
fn releasing_the_controls_keeps_the_downhill_braking_penalty() {
    // Same shingle, same entry speed, no held direction to tell the solver
    // which way the body is travelling after the reins go slack.
    let world = Varld::ny();
    let o = outside(&world);
    let p = vec3(-1103., world.hojd(-1103., -899., false), -899.);
    assert_eq!(o.marktyp(p), Grus);
    assert!(!on_road(p));
    let n = o.normal(p);
    let downhill = n.with_y(0.).normalize();
    assert!(o.mark(p + downhill * 0.75) < p.y - 0.2 && n.y > 0.7);
    let mount = fysik(&JagLage {
        rider: Some(Sort::Stenbagge),
        maxork: 100.,
        orkfaktor: 1.,
        ..Default::default()
    });
    for f in [MANNISKA, mount] {
        for field in [None, Some(Falt::Blott)] {
            let film = |_, _| field;
            let o = Omgivning { falt: &film, ..o };
            let stop = |dir: Vec3| {
                let mut k = Kropp {
                    pos: p,
                    vel: dir * 2.5,
                    ork: 100.,
                    ..Default::default()
                };
                for _ in 0..30 {
                    steg(&mut k, &f, &Indata::default(), &o, false, DT);
                    assert_eq!(o.marktyp(k.pos), Grus);
                    assert_eq!(k.vagg, Vec3::ZERO);
                    assert_eq!(k.lage, Lage::Mark);
                }
                (k.pos - p).dot(dir)
            };
            let (down, up) = (stop(downhill), stop(-downhill));
            println!(
                "Shingle mounted={} {field:?} up={up:.3} m down={down:.3} m",
                f.rider
            );
            assert!(down > up * 1.2 && down < 0.8);
        }
    }
}

#[test]
fn the_eight_ward_spans_keep_their_own_grip_above_ice() {
    let v = Varld::ny();
    let mut stone = 0;
    let mut timber = 0;
    for w in wards::all() {
        let Some((mid, _, _)) = w.span() else {
            continue;
        };
        let o = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..outside(&v)
        };
        let mut h = vec![];
        o.hinder(mid, 0.2, &mut h);
        let (height, _, support) = o.stod(mid, &h);
        assert_eq!(height, mid.y);
        let bed = wards::deck(mid).unwrap();
        if bed == Sten {
            stone += 1;
        } else {
            assert_eq!(bed, Tra);
            timber += 1;
        }
        let c = o.contact(mid, &h, support, false);
        assert!(!c.ice, "ice beneath span {}", w.index);
        let expected = Contact::new(bed, None, wetness(bed, None, o.standing(mid, bed)), false, false);
        assert_eq!(c.grip, expected.grip, "span {} {bed:?}", w.index);
    }
    assert_eq!((stone, timber), (4, 4));
}

#[test]
fn wet_duff_loses_grip_and_fern_brakes_slow_the_feet_below_a_deck() {
    use crate::varld::{ecology::Kind, expanse::reach};
    let world = Varld::ny();
    let mut scene = outside(&world);
    let at = reach::SIGHTS[11].1;
    let mut duff = None;
    let mut brake = None;
    world.plants_near(vec3(at.x, 30., at.y), 96., |plant| {
        if !matches!(scene.marktyp(plant.pos), Gras | Moss | Jord | Ljung) {
            return;
        }
        match plant.kind {
            Kind::Litter | Kind::Needle => duff = Some(plant.pos),
            Kind::Fern => brake = Some(plant.pos),
            _ => {}
        }
    });
    let (a, b) = (duff.unwrap(), brake.unwrap());
    for mounted in [false, true] {
        scene.falt = &|_, _| Some(Falt::Blott);
        let wet = scene.contact(a, &[], None, mounted);
        assert!(
            wet.grip < Contact::new(scene.marktyp(a), Some(Falt::Blott), 1., false, mounted).grip
        );
        let brush = scene.contact(b, &[], None, mounted);
        assert!(
            brush.pace < Contact::new(scene.marktyp(b), Some(Falt::Blott), 1., false, mounted).pace
        );
        assert_eq!(scene.contact(b, &[], Some(Tra), mounted).pace, 1.);
        scene.falt = &|_, _| Some(Falt::Is);
        assert!(scene.contact(a, &[], None, mounted).ice);
        assert_eq!(scene.contact(b, &[], None, mounted).pace, 1.);
    }
}

/// Every bed is as wet as the shower while it falls. Afterwards gravel dries
/// first and peat last, never more than it got, and salt air takes it sooner.
#[test]
fn a_passed_shower_leaves_each_bed_in_its_own_time() {
    let p = vec3(-2061., 20., -71.);
    let top = (0..600).max_by(|a, b| rain(p, *a as f64).total_cmp(&rain(p, *b as f64))).unwrap() as f64;
    assert!(rain(p, top) > 0.9);
    let end = (0..900).map(|s| top + s as f64).find(|t| rain(p, *t) == 0.).unwrap();
    let mut last = 0;
    for m in [Grus, Sten, Sand, Gras, Jord, Lera, Torv] {
        assert!((standing(m, p, top) - rain(p, top)).abs() < 0.02, "{m:?}");
        let dry = (0..400).find(|s| standing(m, p, end + *s as f64) == 0.).unwrap();
        assert!(dry >= last, "{m:?} dried after {dry} s, before the one ahead of it");
        for s in 0..400 {
            let t = end + s as f64;
            let most = (0..=(3. * m.chemistry().wet) as usize).map(|k| rain(p, t - k as f64)).fold(0f32, f32::max);
            assert!(standing(m, p, t) <= most + 1e-3);
        }
        last = dry;
    }
    assert!(last > 60, "peat was dry after {last} s");
    assert_eq!(standing(Torv, vec3(p.x, crate::varld::UNDER, p.z), top), 0.);
}

/// A shower lifts the river, never the sea, and the land gives the water back.
/// Snow country swells in the afternoon instead, and the Underfold ten minutes late.
#[test]
fn rivers_swell_after_rain_and_fall_back() {
    let p = vec3(-2061., 20., -71.);
    let rise: Vec<f32> = (0..3000).map(|t| high_water(p, t as f64)).collect();
    let top = rise.iter().copied().fold(0., f32::max);
    assert!((0.25..=HIGH_WATER).contains(&top), "{top}");
    assert!(rise.contains(&0.), "the river never falls back");
    assert!(rise.windows(2).all(|w| (w[1] - w[0]).abs() < 0.02), "a wave runs down the river");
    assert_eq!((lifted(0., top), lifted(6., top)), (0., 6. + top));
    let under = vec3(p.x, crate::varld::UNDER, p.z);
    assert!((600..3000).all(|t| high_water(under, t as f64) == rise[t - 600]));

    let snow = (-390..390).step_by(10).flat_map(|x| (-390..390).step_by(10).map(move |z| vec3(x as f32 * 1e3, 5., z as f32 * 1e3)))
        .filter(|p| p.xz().abs().max_element() > LOCAL_HALF)
        .max_by(|a, b| expanse::reach::climate(a.xz()).x.total_cmp(&expanse::reach::climate(b.xz()).x)).unwrap();
    let at = |hour: f64| high_water(snow, (hour / 24. - 0.36 + 1.) * DAY);
    assert!(at(15.) > 0.2 && at(3.) < 0.02, "{} {}", at(15.), at(3.));
}

/// The dry half of the year has fewer wet hours than the wet half.
#[test]
fn the_year_has_a_wet_and_a_dry_half() {
    let p = vec3(-2061., 20., -71.);
    let wet = |from: f64| (0..2000).filter(|k| rain(p, (from + *k as f64 * 0.007) * DAY) > 0.25).count();
    let (first, second) = (wet(0.5), wet(15.5));
    assert!(first > second * 11 / 10, "{first} {second}");
    assert_eq!(season(0.), 0.);
}

#[test]
fn pack_ice_is_slippery_and_keeps_off_the_roads() {
    use crate::varld::{HEM_R, YTTRE, floe, vag_avst};
    let world = Varld::ny();
    let (c, mut sheets, mut best) = (YTTRE[0].mitt, 0, (0, Vec2::ZERO));
    for i in -40..40 {
        for j in -40..40 {
            let q = c + vec2(i as f32, j as f32) * 12.;
            if !floe(q) { continue; }
            assert!(q.length() > HEM_R && vag_avst(q) > 11., "{q:?}");
            let p = vec3(q.x, world.hojd(q.x, q.y, false), q.y);
            if world.mark(q.x, q.y, false) != Mark::Sno { continue; }
            sheets += 1;
            assert!(ground_ice(p) && !ground_ice(p.with_y(-600.)), "{q:?}");
            let round = (0..120).filter(|k| floe(q + Vec2::from_angle(*k as f32 * 2.4) * (*k as f32 * 0.25))).count();
            if round > best.0 { best = (round, q); }
        }
    }
    assert!(sheets > 60, "{sheets}");
    eprintln!("widest floe {best:?}, {sheets} samples");
}
