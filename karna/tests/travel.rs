//! Speed is measured from the moving body after network input quantisation.
use karna::{
    DT, Vec2,
    data::Sort,
    instans::Rum,
    kropp::*,
    proto::{JagLage, avkvantisera, kvantisera},
    strid::fysik,
    varld::{Hinder, LA, Varld},
    vec3,
};

fn profile(rider: Option<Sort>) -> Fysik {
    fysik(&JagLage {
        rider,
        maxork: 100.,
        orkfaktor: 1.,
        ..Default::default()
    })
}

#[test]
fn actual_ground_speeds_include_every_mount() {
    use Sort::*;
    let v = Varld::ny();
    let o = Omgivning {
        varld: &v,
        rum: &Rum::Varld,
        tid: 28.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    for (rider, walk, jog, rush) in [
        (None, 5., 9., 24.),
        (Some(Ragbock), 6., 26., 45.),
        (Some(Stenbagge), 6., 21., 34.),
        (Some(Flotare), 6., 16., 26.),
        (Some(Vindlopare), 6., 20., 30.),
        (Some(Jattebock), 10., 23., 39.),
        (Some(Buse), 10., 12., 25.),
        (Some(Stenrygg), 10., 14., 25.),
        (Some(Sandval), 10., 15., 25.),
    ] {
        for (knappar, expected) in [(knapp::WALK, walk), (0, jog), (knapp::SPRING, rush)] {
            let fy = profile(rider);
            let mut k = Kropp {
                pos: vec3(LA.x, v.hojd(LA.x, LA.y, false), LA.y),
                ork: 100.,
                ..Default::default()
            };
            let ind = avkvantisera(&kvantisera(&Indata {
                dir: Vec2::X,
                knappar,
                ..Default::default()
            }));
            for _ in 0..30 {
                steg(&mut k, &fy, &ind, &o, false, DT);
            }
            assert_eq!(k.lage, Lage::Mark);
            let kmh = k.vel.length() * 3.6;
            assert!(
                (kmh - expected).abs() < 0.03,
                "{rider:?} expected {expected}, got {kmh}"
            );
        }
    }
}

#[test]
fn flight_uses_gear_gravity_and_a_following_wave() {
    let v = Varld::ny();
    for (rider, time, pitch, buttons, target) in [
        (None, 27., 0., 0, 57.6),
        (Some(Sort::Vindlopare), 27., 0., 0, 96.),
        (None, 27., 0., knapp::WALK, 37.8),
        (None, 27., -1., knapp::SPRING, 162.5),
        (Some(Sort::Vindlopare), 6., -1., knapp::SPRING, 191.3),
        (Some(Sort::Vindlopare), 36., -1., knapp::SPRING, 162.5),
        (None, 27., 0., knapp::SPRING, 57.6),
    ] {
        let o = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: time,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let fy = profile(rider);
        let mut k = Kropp {
            pos: vec3(500., 850., 0.),
            vel: vec3(0., -2., 0.),
            luft: 1.,
            lage: Lage::Glid,
            ork: 100.,
            ..Default::default()
        };
        let ind = avkvantisera(&kvantisera(&Indata {
            dir: Vec2::X,
            knappar: knapp::HOPP | buttons,
            pitch,
            ..Default::default()
        }));
        for n in 0..210 {
            steg(&mut k, &fy, &ind, &o, false, DT);
            assert_eq!(k.lage, Lage::Glid);
            if pitch < 0. && n <= 30 {
                assert!(k.vel.length() < 17., "instant dive acceleration");
            }
        }
        let speed = if pitch < 0. { k.vel.length() } else { k.vel.x };
        println!(
            "Flight {rider:?} wind clock {time} pitch {pitch} speed {:.2} km/h, lost {:.2} m",
            speed * 3.6,
            850. - k.pos.y
        );
        assert!((speed * 3.6 - target).abs() < 0.05);
        assert!(if pitch < 0. {
            k.pos.y < 780.
        } else {
            k.pos.y > 835.
        });
        assert!(k.ork < 100.);
    }
}

#[test]
fn tucking_in_a_live_updraft_releases_lift_gradually() {
    let v = Varld::ny();
    let o = Omgivning {
        varld: &v,
        rum: &Rum::Varld,
        tid: 6.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let start = karna::varld::vindbrunn(12).unwrap() + vec3(0., 12., 0.);
    let fy = profile(None);
    let climb = |pitch| {
        let mut k = Kropp {
            pos: start,
            vel: vec3(14., 0., 0.),
            luft: 1.,
            lage: Lage::Glid,
            ork: 100.,
            ..Default::default()
        };
        let ind = avkvantisera(&kvantisera(&Indata {
            dir: Vec2::X,
            knappar: knapp::HOPP | knapp::SPRING,
            pitch,
            ..Default::default()
        }));
        for _ in 0..6 {
            assert!(o.uppvind(k.pos) > 14.);
            steg(&mut k, &fy, &ind, &o, false, DT);
            assert_eq!(k.lage, Lage::Glid);
        }
        k.vel.y
    };

    // Adjacent network inputs on either side of the -0.23 radian threshold.
    let open = climb(-18. / 80.);
    let shallow = climb(-19. / 80.);
    assert!(
        open > 5. && (open - shallow).abs() < 0.01,
        "{open} vs {shallow}"
    );
    let partial = climb(-44. / 80.);
    assert!(partial > 0. && partial < shallow);
    assert!(climb(-1.) < 0., "full tuck must dive even over the vent");
}

#[test]
fn fast_flight_cannot_cross_a_narrow_lintel_in_one_tick() {
    let v = Varld::ny();
    let wall = Hinder::lada(501., 0., 0.08, 4., 0., 844., 853.);
    let o = Omgivning {
        varld: &v,
        rum: &Rum::Varld,
        tid: 8.,
        extra: &[wall],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut k = Kropp {
        pos: vec3(500., 850., 0.),
        vel: vec3(48., -22., 0.),
        luft: 1.,
        lage: Lage::Glid,
        ork: 100.,
        ..Default::default()
    };
    steg(
        &mut k,
        &profile(None),
        &Indata {
            dir: Vec2::X,
            knappar: knapp::HOPP | knapp::SPRING,
            pitch: -1.,
            ..Default::default()
        },
        &o,
        false,
        DT,
    );
    assert!(k.pos.x <= 501. - 0.08 - MANNISKA.r + 0.001, "{k:?}");
}

#[test]
fn a_full_gallop_can_stop_at_a_thin_rail_and_pull_away_again() {
    let v = Varld::ny();
    let start = vec3(LA.x, v.hojd(LA.x, LA.y, false), LA.y);
    let fence = Hinder::lada(
        start.x + 7.,
        start.z,
        0.04,
        4.,
        0.,
        start.y - 2.,
        start.y + 4.,
    );
    let o = Omgivning {
        varld: &v,
        rum: &Rum::Varld,
        tid: 28.,
        extra: &[fence],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    for kind in [Sort::Ragbock, Sort::Stenbagge, Sort::Jattebock] {
        let f = profile(Some(kind));
        let mut k = Kropp {
            pos: start,
            ork: 100.,
            ..Default::default()
        };
        let mut peak = 0_f32;
        for _ in 0..45 {
            let press = Indata {
                dir: Vec2::X,
                knappar: knapp::SPRING,
                ..Default::default()
            };
            steg(&mut k, &f, &press, &o, false, DT);
            peak = peak.max(k.vel.x);
            assert!(k.pos.x <= start.x + 7. - f.r + 0.001);
        }
        assert!(peak > 0.95 * f.spring, "{kind:?} peak {peak}");
        assert!(k.vel.x.abs() < 0.01, "no charge at a standstill");
        let leave = Indata {
            dir: -Vec2::X,
            ..Default::default()
        };
        for _ in 0..12 {
            steg(&mut k, &f, &leave, &o, false, DT);
        }
        assert!(k.vel.x < -0.95 * f.ga);
    }
}

#[test]
fn ash_costs_more_off_the_cart_road_and_a_deck_spares_the_mount() {
    use karna::{kemi::Mark, varld::vag_avst, vec2};
    let world = Varld::ny();
    let o = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 28.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    // Sample the Old Kettle road and a patch of the very same ash beside it.
    let find = |x: f32| {
        (640..810)
            .step_by(4)
            .find_map(|z| {
                let z = z as f32;
                let p = vec3(x, world.hojd(x, z, false), z);
                (o.marktyp(p) == Mark::Aska
                    && o.normal(p).y > 0.94
                    // The step goes along +Z. Past 0.18 a climb has its own cost,
                    // and the road out of the village now climbs at the first sample.
                    && o.normal(p).z > -0.17
                    && o.vatten(p) < p.y
                    && (vag_avst(vec2(x, z)) < 3.) == (x == 0.))
                    .then_some(p)
            })
            .expect("traversable ash near the road")
    };
    let (road, ash) = (find(0.), find(18.));
    let cost = |p, rider, sprint, scene: &Omgivning| {
        let mut k = Kropp {
            pos: p,
            ork: 80.,
            ..Default::default()
        };
        let press = Indata {
            dir: Vec2::Y,
            knappar: sprint,
            ..Default::default()
        };
        steg(&mut k, &profile(rider), &press, scene, false, DT);
        (80. - k.ork) / DT
    };
    let deck = Hinder::lada(ash.x, ash.z, 3., 3., 0., ash.y, ash.y + 1.);
    let raised = Omgivning {
        extra: &[deck],
        ..o
    };
    let mount = Some(Sort::Ragbock);
    for (p, scene, rate) in [
        (road, &o, 11.),
        (ash, &o, 16.),
        (ash + karna::Vec3::Y, &raised, 11.),
    ] {
        assert!((cost(p, mount, knapp::SPRING, scene) - rate).abs() < 0.01);
        assert!((cost(p, None, knapp::SPRING, scene) - 17.).abs() < 0.01);
        assert!((cost(p, mount, 0, scene) + 8.).abs() < 0.01);
    }
}

#[test]
fn bonding_unlocks_cruise_without_changing_reach_or_top_speed() {
    for kind in [
        Sort::Ragbock,
        Sort::Stenbagge,
        Sort::Flotare,
        Sort::Vindlopare,
        Sort::Jattebock,
    ] {
        let mut j = JagLage {
            rider: Some(kind),
            tamjer: 1.,
            maxork: 100.,
            orkfaktor: 1.,
            ..Default::default()
        };
        let first = fysik(&j);
        j.tamjer = 0.;
        let riding = fysik(&j);
        assert!(first.ga < riding.ga && riding.ga > JOG);
        assert_eq!(first.spring, riding.spring);
        assert!(riding.spring > SPRINT && riding.spring > 1.4 * riding.ga);
        assert_eq!(first.r, riding.r);
        assert_eq!(first.h, riding.h);
    }
}

/// How long a traveller jogs along the home roads before something new comes
/// within sixty metres. Woods, stones and plain growth do not count.
#[test]
fn the_roads_keep_giving_a_jogging_traveller_something_new() {
    use karna::varld::{Objekt::*, vagar};
    const JOG: f32 = 2.5;
    let v = Varld::ny();
    let (mut waits, mut length, mut empty) = (vec![], 0., 0.);
    let (mut last, mut met) = (Vec2::ZERO, std::collections::HashSet::new());
    for (a, b) in vagar() {
        // A bend goes on with the same wait, another road starts afresh.
        if a != last { waits.push(empty / JOG); empty = 0.; met.clear(); }
        last = b;
        let steps = (a.distance(b) / 4.).ceil() as usize;
        for i in 0..steps {
            let p = a.lerp(b, i as f32 / steps as f32);
            let at = vec3(p.x, v.hojd(p.x, p.y, false), p.y);
            let before = met.len();
            v.objekt_nara(at, 60., |o| {
                if o.pos.distance(at) < 60. && !matches!(o.sort, Lov | Gran | Sten | Dod | Svamptrad | Palm | Stubbe | Windfall | Alder | Fir | Rush | Litter | Askvaxt) { met.insert(o.id); }
            });
            length += a.distance(b) / steps as f32;
            empty += a.distance(b) / steps as f32;
            if met.len() > before { waits.push(empty / JOG); empty = 0.; }
        }
        v.glom(vec3(b.x, 0., b.y), 200.);
    }
    waits.push(empty / JOG);
    waits.sort_by(f32::total_cmp);
    let at = |share: f32| waits[((waits.len() - 1) as f32 * share) as usize];
    assert!(at(0.95) < 60. && at(1.) < 150., "{:.0} s at p95, {:.0} s at most", at(0.95), at(1.));
    println!("{length:.0} m of road, a new sight after {:.0} s in the middle, {:.0} s at p95, {:.0} s at most", at(0.5), at(0.95), at(1.));
}
