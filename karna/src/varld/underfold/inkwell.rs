//! A flooded pumping yard below Ladles. The lamp road stays on the high
//! bank. A dry gallery wraps the water, with a shallower ford to the intake.
use super::{Vec2, Vec3, YTTRE, vec2};
use crate::brus::mjuk;
use std::sync::OnceLock;

struct Basin {
    origin: Vec2,
    along: Vec2,
    level: f32,
}

fn basin() -> &'static Basin {
    static DATA: OnceLock<Basin> = OnceLock::new();
    DATA.get_or_init(|| {
        let port = YTTRE[7];
        let (_, b) = super::work_lane(7);
        let origin = (b * 0.5).round() * 2.;
        Basin {
            origin,
            along: (b - port.mitt).normalize(),
            level: super::super::under_base(b.x, b.y) - 5.,
        }
    })
}

/// Metres from the rim marker, across the lane and along it.
pub fn position(across: f32, along: f32) -> Vec2 {
    let b = basin();
    b.origin + b.along.perp() * across + b.along * along
}

fn local(p: Vec2) -> Vec2 {
    let b = basin();
    let d = p - b.origin;
    vec2(d.dot(b.along.perp()), d.dot(b.along))
}

fn radius(q: Vec2) -> f32 {
    let x = q.x - 51. + 2.7 * (q.y * 0.117).sin();
    vec2(x / 28., (q.y - 5.) / 39.).length()
}

pub fn level() -> f32 {
    basin().level
}

/// Snap to a terrain vertex so the shoal, journal and client's reef agree.
pub fn shoal() -> Vec3 {
    let c = (position(51., -7.) * 0.5).round() * 2.;
    Vec3::new(c.x, level(), c.y)
}

fn ford_centre(x: f32) -> f32 {
    10. + (x * 0.2).sin() * 1.7
}

/// Keep the corks a metre to the side of the shallow, winding pump road.
pub fn ford_marks() -> [Vec3; 4] {
    [34., 39., 44., 49.].map(|x: f32| {
        let q = position(x, ford_centre(x) - 1.);
        Vec3::new(q.x, level(), q.y)
    })
}

pub fn sounder() -> Vec3 {
    super::ground(position(17., -3.), true)
}

/// The water plane ends inside dry rock. The terrain (including its two
/// metre triangulation) determines the shoreline, even on the intake isle.
pub fn plane(p: Vec2) -> Option<f32> {
    let b = basin();
    if p.distance_squared(b.origin) > 110. * 110. {
        return None;
    }
    (radius(local(p)) <= 1.24).then_some(b.level)
}

pub fn deep_water(p: Vec3) -> Option<f32> {
    if !super::super::ar_under(p.y) {
        return None;
    }
    plane(vec2(p.x, p.z))
}

pub fn in_yard(p: Vec2) -> bool {
    if p.distance_squared(basin().origin) > 134. * 134. {
        return false;
    }
    let q = local(p);
    (7. ..112.).contains(&q.x) && (q.y - 5.).abs() < 74.
}

pub(in crate::varld) fn bed(p: Vec2, original: f32) -> f32 {
    if !in_yard(p) {
        return original;
    }
    let q = local(p);
    let extent = mjuk(7., 17., q.x) * mjuk(112., 92., q.x) * mjuk(74., 56., (q.y - 5.).abs());
    if extent == 0. {
        return original;
    }
    let r = radius(q);
    let water = level();
    // Raised end of the broken pump race, shallow submerged path, then a
    // drop into open water. The far side can be reached dry in either direction.
    let intake = (q - vec2(56., 10.)).length();
    let causeway = (q.y - ford_centre(q.x)).abs();
    let shelf = mjuk(6.5, 2.3, causeway) * mjuk(58., 53., q.x);
    let bottom = -4.7 + 0.27 * (q.x * 0.34 + q.y * 0.17).cos();
    let floor = bottom + (-0.55 - bottom) * shelf;
    let floor = floor.max(-4.8 + 6.2 * mjuk(12., 3., intake));
    let bank = 2.5 + 2.5 * mjuk(31., 14., q.x) + 0.45 * (q.y * 0.12 + q.x * 0.03).sin();
    let bank = bank + 13. * mjuk(81., 98., q.x) * mjuk(36., 7., q.y.abs());
    let target = water + floor + (bank - floor) * mjuk(0.61, 1.10, r);
    // A school floor lies just below the water. Keep its two-metre ground
    // triangles level under the desks and grade the old lane down to it.
    let hall = (q - crate::varld::school::CENTRE).abs();
    let edge = (hall.x - 5.85).max(hall.y - 5.45);
    let floor = water - crate::varld::school::WATERLINE;
    let target = target + (floor - target) * mjuk(4.5, 0., edge);
    original + (target - original) * extent
}

pub(in crate::varld) fn cleared(p: Vec2) -> bool {
    if p.distance_squared(basin().origin) > 115. * 115. {
        return false;
    }
    let q = local(p);
    radius(q) < 1.46 || (q.x > 5. && q.x < 32. && q.y.abs() < 45.)
}

/// The tower stands on the old intake island. The two stone indices on
/// the opposite shore mark the dry route when the crystals have been taken.
pub(in crate::varld) const PUMP: u32 = 0xe200_7000 | 0x580;
pub fn is_pump(o: &super::Obj) -> bool {
    o.id == PUMP && o.sort == super::Torn
}

pub(in crate::varld) fn works(out: &mut Vec<(bool, super::Obj)>) {
    use super::{Obj, Objekt::*};
    let pieces = [
        (Torn, 56., 10., 1.),
        (Glodlok, 52., 13., 1.5),
        (Lager, 16., 5., 1.),
        (Glodlok, 18., 16., 1.6),
        (Mur, 37., -19., 1.4),
        (Mur, 48., -23., 1.1),
        (Obelisk, 73., -20., 1.6),
        (Obelisk, 89., 19., 1.3),
        (Kristall, 70., 29., 2.1),
        (Kristall, 64., -35., 1.5),
        (Kristall, 87., 8., 1.3),
        (Lager, 76., -29., 1.),
        (Svamptrad, 31., 45., 3.6),
        (Svamptrad, 68., 49., 4.1),
        (Svamptrad, 34., -44., 3.2),
        (Svamptrad, 90., -22., 4.4),
        (Glodlok, 43., -38., 1.6),
        (Glodlok, 60., 42., 1.2),
        (Glodlok, 83., -5., 1.3),
        (Glodlok, 41., 14., 2.1),
    ];
    let f = basin().along;
    for (n, (sort, x, z, s)) in pieces.into_iter().enumerate() {
        out.push((
            true,
            Obj {
                sort,
                pos: super::ground(position(x, z), true),
                s,
                rot: f.y.atan2(f.x),
                id: PUMP + n as u32,
            },
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kemi::{Falt, Mark};
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg};
    use crate::varld::{Varld, hojd_under};
    use crate::{DT, HZ, vec3};

    #[test]
    fn orange_line_clears_the_swim_lane_and_marks_the_wade() {
        let c = shoal();
        for x in -5..=4 {
            for z in -3..=2 {
                let p = c + vec3(2. * x as f32, 0., 2. * z as f32);
                assert_eq!(deep_water(p), Some(c.y));
                assert!(c.y - hojd_under(p.x, p.z) > 4.3);
            }
        }
        assert!(sounder().y > level() + 1.);
        let world = Varld::ny();
        for p in ford_marks() {
            assert_eq!(deep_water(p), Some(level()));
            let depth = level() - world.hojd(p.x, p.z, true);
            assert!((0.2..1.1).contains(&depth), "marker at {p} in {depth} m");
        }
    }

    #[test]
    fn inkwell_rim_seals_the_water_and_the_shoal_can_freeze() {
        let w = Varld::ny();
        let env = Omgivning {
            varld: &w,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for x in 7..100 {
            for z in -60..65 {
                let p = position(x as f32, z as f32);
                if (1.13..1.28).contains(&radius(local(p))) {
                    assert!(w.hojd(p.x, p.y, true) > level() + 0.3, "open rim {x}, {z}");
                }
            }
        }
        let shoal = position(38., 11.);
        let at = vec3(shoal.x, hojd_under(shoal.x, shoal.y), shoal.y);
        assert!(deep_water(at.with_y(9.)).is_none());
        assert_eq!(env.marktyp(at), Mark::Vatten);
        assert!((0.2..1.1).contains(&(level() - env.mark(at))));
        assert_eq!(env.vatten(at), level());
        let ice = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..env
        };
        assert_eq!(ice.mark(at), level() + 0.12);
        let mut ids = std::collections::HashSet::new();
        let mut pump_count = 0;
        w.objekt_nara(at, 125., |o| {
            assert!(ids.insert(o.id), "duplicate object {o:?}");
            if is_pump(o) {
                pump_count += 1;
                assert!(o.pos.y > level() + 0.4);
            }
        });
        assert_eq!(pump_count, 1);
    }

    #[test]
    fn inkwell_walk_the_gallery_wade_to_the_intake_and_swim_back() {
        let w = Varld::ny();
        let env = Omgivning {
            varld: &w,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let start = position(0., 0.);
        let mut body = Kropp {
            pos: vec3(start.x, w.hojd(start.x, start.y, true), start.y),
            ork: MANNISKA.maxork,
            ..Default::default()
        };
        let mut swam = false;
        let mut wet = false;
        let mut go = |x, z, dry: bool, allow_swim: bool| {
            let goal = position(x, z);
            for _ in 0..60 * HZ {
                let delta = goal - vec2(body.pos.x, body.pos.z);
                if delta.length() < 0.8 {
                    return;
                }
                let input = Indata {
                    dir: delta.normalize(),
                    ..Default::default()
                };
                steg(&mut body, &MANNISKA, &input, &env, false, DT);
                let d = level() - body.pos.y;
                wet |= d > 0.1 && deep_water(body.pos).is_some();
                swam |= body.lage == Lage::Sim;
                assert!(
                    !dry || env.vatten(body.pos) < body.pos.y,
                    "wet at {:?} toward {x},{z}",
                    body.pos
                );
                assert!(
                    allow_swim || body.lage != Lage::Sim,
                    "swam at {:?} toward {x},{z}",
                    body.pos
                );
                assert!(
                    body.duns < 10.,
                    "hard landing {:?} toward {x},{z}",
                    local(vec2(body.pos.x, body.pos.z))
                );
            }
            panic!(
                "blocked at {:?} toward {x},{z}",
                local(vec2(body.pos.x, body.pos.z))
            );
        };
        for (x, z) in [
            (16., 0.),
            (20., -28.),
            (36., -37.),
            (58., -39.),
            (76., -34.),
            (85., -16.),
            (85., 16.),
            (75., 35.),
            (53., 46.),
            (32., 40.),
            (18., 31.),
            (18., 10.),
        ] {
            go(x, z, true, false);
        }
        for (x, z) in [(32., 10.), (39., 11.7), (47., 10.), (52., 9.)] {
            go(x, z, false, false);
        }
        for (x, z) in [(51., -6.), (37., -7.), (20., -5.), (0., 0.)] {
            go(x, z, false, true);
        }
        assert!(wet && swam);
    }
}
