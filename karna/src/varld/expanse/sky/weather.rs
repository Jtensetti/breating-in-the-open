//! Deposits on the High Drift. Both walkers and meshes sample the same
//! triangle, in metres relative to the island's base.
use super::{Exposure, Isle, Landing, deck_at};
use crate::{
    brus::{brus, mjuk},
    kemi::Mark,
};
use glam::{Vec3, vec2, vec3};

#[derive(Clone, Copy, Debug)]
pub struct Crust {
    /// Undisturbed ground beneath the margins of the path.
    pub ground: Mark,
    pub wear: f32,
    pub trace: f32,
}

impl Crust {
    pub fn material(self) -> Mark {
        if self.wear >= 0.5 {
            Mark::Sten
        } else {
            self.ground
        }
    }
}

impl Isle {
    /// Local triangle position and face normal. Pass the surveyed landing
    /// when present, or None to sample the undisturbed surface.
    pub fn crust(self, p: Vec3, n: Vec3, landing: Option<&Landing>) -> Crust {
        let q = vec2(p.x, p.z);
        let x = q.dot(self.wind);
        let y = q.dot(self.wind.perp());
        // Long streaks parallel to the incoming wind. The high rim, bare
        // faces and windward lip lose sediment first. The lee retains it.
        let streak = brus(x * 0.038 + self.phase, y * 0.133) - 0.5;
        let height = p.y / self.radius;
        let scour = x / self.radius + streak * 0.23 + 0.8 * (1. - n.y);
        let shelter = mjuk(0.36, -0.3, scour);
        let exposed =
            n.y < 0.78 || height > 0.105 + 0.025 * streak || height < 0.004 || scour > 0.48;
        // Higher trains hold snow even near the exposed shoulder.
        let frost = (self.base - 245.) / 204.;
        // Gravel collects at the foot of the windward shoulder.
        // On the sheltered flank, spring-fed hummocks form only where
        // a low bench can actually hold the drifting fines.
        let bank = if y > 0. {
            self.run().and_then(|r| r.deposit(q, p.y, n.y))
        } else {
            None
        };
        let ground = match self.exposure {
            _ if let Some(material) = bank => material,
            _ if exposed => Mark::Sten,
            _ if n.y < 0.88 && scour > 0.13 => Mark::Grus,
            Exposure::Dry | Exposure::Soot if scour > 0.16 && streak.abs() < 0.065 => Mark::Mineral,
            Exposure::Damp if n.y > 0.97 && shelter > 0.7 && height < 0.019 && y > 0. => Mark::Torv,
            Exposure::Damp if shelter < 0.52 && streak < -0.15 => Mark::Jord,
            Exposure::Frost if shelter + 0.44 * frost > 0.38 => Mark::Sno,
            Exposure::Frost => Mark::Ljung,
            Exposure::Dry if shelter > 0.32 => Mark::Sand,
            Exposure::Soot if shelter > 0.47 => Mark::Aska,
            Exposure::Dry | Exposure::Soot => Mark::Sten,
            Exposure::Damp if shelter > 0.52 => Mark::Moss,
            Exposure::Damp => Mark::Gras,
        };
        let (wear, trace) = landing.map_or((0., 0.), |way| way.imprint(q));
        Crust {
            ground,
            wear,
            trace,
        }
    }
}

pub fn footing(p: Vec3) -> Option<Mark> {
    let (o, q, h, n) = deck_at(p)?;
    let local = vec3(q.x, h - o.base, q.y);
    Some(o.crust(local, n, o.landing().as_ref()).material())
}

#[cfg(test)]
mod tests {
    use super::super::{all, nearby, reach};
    use super::*;

    #[test]
    fn windward_rock_and_sheltered_deposits_on_every_train() {
        for &island in all() {
            let sheltered = match island.exposure {
                Exposure::Frost => Mark::Sno,
                Exposure::Dry => Mark::Sand,
                Exposure::Soot => Mark::Aska,
                Exposure::Damp => Mark::Moss,
            };
            let sample = |x, y| {
                let w = island.centre + island.local(vec2(x, y));
                footing(vec3(w.x, island.base, w.y))
            };
            // No progress through the keel when falling under an island.
            let p = island.centre;
            assert_eq!(footing(vec3(p.x, island.base - 1., p.y)), None);
            assert_eq!(sample(1.1, 0.), None);
            // Even the deeply scalloped islands have these inner banks.
            assert!(
                [-0.15, -0.22, -0.30, -0.38]
                    .iter()
                    .any(|&x| [-0.06, -0.12, -0.22, -0.32]
                        .iter()
                        .any(|&y| sample(x, y) == Some(sheltered))),
                "{island:?}"
            );
            let rim = island.top(0, super::super::STEPS);
            assert_eq!(island.crust(rim, Vec3::Y, None).ground, Mark::Sten);
        }
    }

    #[test]
    fn working_routes_are_clear_across_all_four_climates() {
        for (i, &(_, p)) in reach::SIGHTS.iter().enumerate() {
            let island = nearby(p, 0.).unwrap().0;
            let way = island.landing().unwrap();
            let climate = [
                Exposure::Frost,
                Exposure::Dry,
                Exposure::Soot,
                Exposure::Damp,
            ][i % 4];
            assert_eq!(island.exposure, climate);
            assert_eq!(way.exposure, climate);
            for &q in &way.points {
                let w = island.centre + q;
                let (h, n) = island.deck(w - island.centre).unwrap();
                let local = vec3(w.x - p.x, h - island.base, w.y - p.y);
                let actual = footing(vec3(w.x, h, w.y));
                assert_eq!(actual, Some(Mark::Sten));
                assert_eq!(actual, Some(island.crust(local, n, Some(&way)).material()));
            }
        }
    }

    #[test]
    fn a_mounted_sprint_costs_less_on_the_cleared_approaches() {
        use crate::kropp::{Indata, Kropp, MANNISKA, Omgivning, knapp, steg};
        use crate::{data::Sort, instans::Rum, proto::JagLage, strid::fysik, varld::Varld};
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mount = fysik(&JagLage {
            rider: Some(Sort::Stenbagge),
            maxork: MANNISKA.maxork,
            orkfaktor: 1.,
            ..Default::default()
        });
        let input = Indata {
            dir: glam::Vec2::X,
            knappar: knapp::SPRING,
            ..Default::default()
        };
        for &(name, centre) in reach::SIGHTS.iter().take(4) {
            let island = nearby(centre, 0.).unwrap().0;
            let burst = |q: glam::Vec2| {
                let w = centre + q;
                let (h, _) = island.deck(w - centre).unwrap();
                let mut body = Kropp {
                    pos: vec3(w.x, h, w.y),
                    ork: mount.maxork,
                    ..Default::default()
                };
                steg(&mut body, &mount, &input, &env, false, crate::DT);
                mount.maxork - body.ork
            };
            let clear = burst(island.landing().unwrap().points[7]);
            let bank = burst(island.local(vec2(-0.25, -0.07)));
            assert!(clear > 0.);
            // Moss at the western quay supports the usual gait.
            if island.exposure == Exposure::Damp {
                assert_eq!(clear, bank);
            } else {
                assert!(clear < bank, "{name} {clear} {bank}");
            }
        }
    }

    #[test]
    fn cargo_marks_follow_the_last_turn_of_each_port_track() {
        let stain = |index: usize, back: f32, across: f32| {
            let island = nearby(reach::SIGHTS[index].1, 0.).unwrap().0;
            let way = island.landing().unwrap();
            let end = way.points[7];
            let v = (end - way.points[6]).normalize();
            let q = end - v * back + v.perp() * across;
            let (height, n) = island.deck(q).unwrap();
            island
                .crust(vec3(q.x, height - island.base, q.y), n, Some(&way))
                .trace
        };
        assert!(stain(0, -1.48, 0.) > 0.75 && stain(0, 0., 0.) == 0.);
        assert!(stain(1, 1., 1.52) > 0.80 && stain(1, 1., 0.) == 0.);
        for sign in [-1., 1.] {
            assert!(stain(2, 2., sign * 0.88) > 0.9 && stain(2, 2., 0.) == 0.);
            assert!(stain(3, 0., sign * 2.) > 0.9 && stain(3, 0., 0.) == 0.);
        }
    }
}
