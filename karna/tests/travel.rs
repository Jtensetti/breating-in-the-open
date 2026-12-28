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
        (Some(Ragbock), 6., 14., 15.),
        (Some(Stenbagge), 6., 12., 22.),
        (Some(Flotare), 6., 9., 13.),
        (Some(Vindlopare), 6., 13., 15.),
        (Some(Jattebock), 10., 14., 25.),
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
    assert!(open > 5. && (open - shallow).abs() < 0.01, "{open} vs {shallow}");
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
