use super::{SIGHTS, VENTS, world};
use crate::brus::mjuk;
use crate::varld::{andning, surface_floor};
use glam::{Vec3, vec2, vec3};
use std::sync::OnceLock;

// The windward landing is at 252 m. Allow a 200 m glide from the top
// at normal wing speed, with a little headroom for the return wind.
const TOP: f32 = 290.;
struct Plume {
    mouth: Vec3,
    strength: f32,
    merge: Vec3,
}
impl Plume {
    fn active(p: Vec3, time: f64) -> Option<Self> {
        if !(-2.0..TOP).contains(&p.y) || vec2(p.x, p.z).distance_squared(SIGHTS[2].1) > 340. * 340.
        {
            return None;
        }
        let flow = andning(time);
        if flow.abs() <= 0.01 {
            return None;
        }
        static MOUTHS: OnceLock<[Vec3; 2]> = OnceLock::new();
        let vents = MOUTHS.get_or_init(|| {
            VENTS.map(|v| {
                let c = world(2, v);
                vec3(c.x, surface_floor(c.x, c.y), c.y)
            })
        });
        Some(Self {
            mouth: vents[usize::from(flow < 0.)],
            strength: flow.abs(),
            merge: vents[0].lerp(vents[1], 0.5),
        })
    }

    fn centre(&self, height: f32) -> Vec3 {
        self.mouth
            .lerp(self.merge, mjuk(5., 20., height))
            .with_y(self.mouth.y + height)
    }

    fn heat(&self, height: f32) -> f32 {
        self.strength * mjuk(TOP, TOP - 12., self.mouth.y + height)
    }
}

/// Follow the rising wisps from the current crack into the chimney.
/// Particle seeds and lift share the same centreline and pressure phase.
pub fn steam(p: Vec3, time: f64) -> impl Iterator<Item = (Vec3, f32)> {
    Plume::active(p, time).into_iter().flat_map(move |plume| {
        let h = p.y - plume.mouth.y;
        let first = ((h - 65.) / 8.).ceil().max(0.) as usize;
        let last = ((h + 65.) / 8.).floor() as usize;
        (first..=last).filter_map(move |i| {
            let y = i as f32 * 8.;
            let flow = plume.heat(y);
            (flow > 0.01).then(|| (plume.centre(y), flow))
        })
    })
}

pub(crate) fn draft(p: Vec3, time: f64) -> f32 {
    let Some(plume) = Plume::active(p, time) else {
        return 0.;
    };
    let height = p.y - plume.mouth.y;
    if height < -0.3 {
        return 0.;
    }
    let spread = mjuk(1., 9., height);
    let radius = 3.2 + 5. * spread + 10. * mjuk(24., 53., height);
    let d = p - plume.centre(height);
    let core = 1.35 + 4.65 * spread + 5. * mjuk(24., 53., height);
    (9. + 7. * spread) * plume.heat(height) * mjuk(radius, core, d.x.hypot(d.z))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        DT, HZ,
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, WING, knapp, steg},
        varld::{Varld, expanse::sky, vind},
    };
    use glam::Vec2;

    #[test]
    fn ovenbird_wisps_trace_the_same_bounded_current_as_the_wing() {
        let c = SIGHTS[2].1;
        let here = vec3(c.x, 6., c.y);
        let source = Plume::active(here, 10.).unwrap();
        for height in [0., 8., 16., 24., 160., 272.] {
            let at = source.centre(height);
            for t in [10., 40.] {
                let wisps: Vec<_> = steam(at, t).collect();
                assert!(!wisps.is_empty());
                for (p, _) in wisps {
                    assert!(draft(p, t) > 0.);
                    assert_eq!(draft(p + Vec3::X * 25., t), 0.);
                }
            }
            for t in [28., 58.] {
                assert!(steam(at, t).next().is_none());
                assert_eq!(draft(at, t), 0.);
            }
        }
        assert_eq!(draft(source.centre(TOP), 10.), 0.);
    }

    #[derive(Debug)]
    enum Leg {
        Climb,
        Cross,
        Rest,
        Leave,
        Drop,
    }

    #[test]
    fn ovenbird_rack_to_roost_and_back() {
        let map = Varld::ny();
        let here = SIGHTS[2].1;
        let roost = sky::approach(here);
        let yard = world(2, super::super::OVENBIRD[10]);
        // Launch as the first wisps gather at either crack. Leave the
        // third flight early to verify a safe return after missing the turn.
        for (start, abort) in [(2., false), (32., false), (10., true)] {
            let mut env = Omgivning {
                varld: &map,
                rum: &Rum::Varld,
                tid: start,
                extra: &[],
                falt: &|_, _| None,
                borta: &|_| false,
            };
            let source = Plume::active(vec3(here.x, 5., here.y), start).unwrap();
            let mut k = Kropp {
                pos: source.mouth,
                ork: MANNISKA.maxork,
                ..Default::default()
            };
            let mut leg = Leg::Climb;
            let mut cleared = false;
            for step in 0..100 * HZ {
                env.tid = start + step as f64 * DT as f64;
                let here = vec2(k.pos.x, k.pos.z);
                let steer = |to: Vec2| {
                    ((to - here) * 1.3 - vind(k.pos, env.tid) * 2.).clamp_length_max(WING) / WING
                };
                let input = |dir: Vec2, hold| Indata {
                    dir,
                    knappar: if hold { knapp::HOPP } else { 0 },
                    ..Default::default()
                };
                let controls = match leg {
                    Leg::Climb => {
                        // Point a little way up the column to anticipate its bend.
                        let target = source.centre(k.pos.y - source.mouth.y + 4.);
                        if abort && k.pos.y > 85. {
                            leg = Leg::Leave;
                        } else if k.pos.y > 276. {
                            leg = Leg::Cross;
                        }
                        input(steer(vec2(target.x, target.z)), true)
                    }
                    Leg::Cross => {
                        if k.lage == Lage::Mark {
                            assert!(sky::support(k.pos).is_some() && here.distance(roost) < 4.);
                            println!(
                                "Ovenbird {start}s launch, roost after {}s at {:.1}m",
                                step / HZ,
                                k.pos.y
                            );
                            leg = Leg::Rest;
                        }
                        input(steer(roost), true)
                    }
                    Leg::Rest => {
                        if k.ork > 99. {
                            leg = Leg::Leave;
                        }
                        input(Vec2::ZERO, false)
                    }
                    Leg::Leave => {
                        if here.distance(yard) < 4. {
                            leg = Leg::Drop;
                        }
                        input(steer(yard), true)
                    }
                    Leg::Drop => {
                        // Fold over the clear end of the run and re-open
                        // about twenty metres above the yard.
                        if k.lage == Lage::Mark {
                            assert!(here.distance(yard) < 4. && k.pos.y < 20.);
                            println!(
                                "Ovenbird {start}s launch, back at yard after {}s",
                                step / HZ
                            );
                            cleared = true;
                            break;
                        }
                        input(steer(yard), k.pos.y < 26.)
                    }
                };
                steg(&mut k, &MANNISKA, &controls, &env, false, DT);
                assert!(k.ork > 0. && k.duns < 6. && k.lage != Lage::Sim);
            }
            assert!(cleared, "{start}s launch stalled on {leg:?} at {:?}", k.pos);
        }
    }
}
