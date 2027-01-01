//! Contact cues for the local player. The simulation owns the support,
//! liquid level and cover rules. Nothing here changes the world.
use crate::gait::{self, Disturbance};
use karna::{
    Vec2, Vec3,
    kemi::Mark,
    kropp::{Omgivning, ground},
    varld::o_yta,
    vec2, vec3,
};

/// Stable sound and particle positions in world coordinates. Select the
/// layer before testing distance. A mine can sit under a thermal spring.
pub fn river_signs(p: Vec3) -> Option<(Vec3, i32)> {
    use karna::varld::{
        LOCAL_HALF, ar_under,
        expanse::{deep, reach::waters, sky},
        rivers,
    };
    let q = vec2(p.x, p.z);
    let far = q.abs().max_element() > LOCAL_HALF;
    let cue = |at: Vec2, y: f32, kind: i32| {
        let v = vec3(at.x, y, at.y);
        (p.distance_squared(v) < if kind == 2 { 85. * 85. } else { 46. * 46. }).then_some((v, kind))
    };
    if ar_under(p.y) {
        if !far {
            return None;
        }
        let mut nearest = None;
        let mut sq = 46. * 46.;
        for c in deep::waters::courses() {
            if c.at(0.5).distance_squared(q) > 400. * 400. {
                continue;
            }
            for k in 0..=16 {
                let v = c.at(k as f32 / 16.);
                let d = q.distance_squared(v);
                if d < sq {
                    sq = d;
                    nearest = Some(v);
                }
            }
        }
        let v = nearest?;
        let s = deep::waters::sample(v)?;
        return cue(
            v,
            s.level,
            if s.lava {
                4
            } else if s.hot {
                3
            } else {
                1
            },
        );
    }
    if ground::sky_field(p) {
        if far {
            let island = sky::all()
                .iter()
                .find(|i| q.distance_squared(i.centre) < (i.radius + 46.).powi(2))?;
            let run = island.run()?;
            let t = (0..=8).map(|i| i as f32 / 8.).min_by(|a, b| {
                let dist = |u| q.distance_squared(island.centre + run.spine(u));
                dist(*a).total_cmp(&dist(*b))
            })?;
            return cue(island.centre + run.spine(t), island.base + run.level(t), 1);
        }
        if q.distance_squared(vec2(120., 307.)) < 60. * 60. {
            let edge = if p.x < 120. { 86.73 } else { 153.27 };
            return if (p.x - edge).abs() < 13. {
                cue(vec2(edge, 307.), 330.12, 2)
            } else {
                cue(vec2(120., 307.), 330.12, 1)
            };
        }
        let h = karna::varld::spring_water(p)?;
        return cue(q, h, 1);
    }
    if far {
        let (r, t, _) = waters::nearest(q)?;
        let point = |u, kind| {
            let a = r.at(u);
            cue(a, waters::sample(a)?.level, kind)
        };
        if r.has_fall() && (t - 0.54).abs() * r.length() < 80. {
            return point(0.54 + 3. / r.length(), 2);
        }
        if r.head == waters::Head::Hot && t * r.length() < 39. {
            return point(0., 3);
        }
        if r.head == waters::Head::Fissure {
            return point(t, 4);
        }
        let s = waters::sample(r.at(t))?;
        return (s.current.length_squared() > 0.01)
            .then(|| point(t, 1))
            .flatten();
    }
    for x in [80.66, 159.31] {
        let v = vec2(x, 307.);
        if q.distance_squared(v) < 85. * 85. {
            if let Some(pool) = rivers::sample(v) {
                if let Some(sound) = cue(v, pool.level, 2) {
                    return Some(sound);
                }
            }
        }
    }
    for r in rivers::all() {
        if q.cmplt(r.low).any() || q.cmpgt(r.high).any() {
            continue;
        }
        let v = r
            .nodes
            .windows(2)
            .map(|pair| {
                let d = pair[1] - pair[0];
                pair[0] + d * ((p - pair[0]).dot(d) / d.length_squared()).clamp(0., 1.)
            })
            .min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)))?;
        return cue(vec2(v.x, v.z), v.y, 1);
    }
    None
}

pub fn tread(o: &Omgivning, at: Vec3) -> (&'static str, Disturbance) {
    let mut nearby = Vec::new();
    o.hinder(at, 0.05, &mut nearby);
    let (floor, _, support) = o.stod(at, &nearby);
    let (bed, field) = o.footing(at, support);
    let m = if o.vatten(at) > floor + 0.03 {
        Mark::Vatten
    } else {
        bed
    };
    gait::step(m, field, o.standing(at.with_y(floor), m))
}

// Match the b–c diagonal used for both terrain triangles and collision.
// Reversing it makes the overlay disappear into saddles and float over rills.
pub const FACE: [usize; 6] = [0, 1, 3, 2, 3, 1];

pub const UV: [[f32; 2]; 4] = [[0., 0.], [1., 0.], [1., 1.], [0., 1.]];

/// Four sides as one 8-bit colour channel, always above the 0.5 that marks a
/// field in the shaders. North, east, south, west. See skuggor/falt.gdshaderinc.
pub fn sides(same: [bool; 4]) -> f32 {
    let n = (0..4).fold(0, |n, i| n | u8::from(same[i]) << i);
    (140. + 7. * f32::from(n)) / 255.
}

pub fn top(bed: f32, water: f32, ice: bool) -> f32 {
    if ice && water > bed {
        water + 0.12
    } else {
        bed.max(water)
    }
}

// A fixed local texture follows the traveller in whole metres. Only the
// shader interpolates an eave. Hoof, boot and tool effects query exact cover.
pub const SIDE: usize = 21;
#[derive(Default)]
pub struct Cover {
    pub corner: Vec2,
    pub dirty: bool,
    pub mask: Vec<u8>,
    sky: bool,
    sampled_at: f64,
}
impl Cover {
    pub fn update(&mut self, o: &Omgivning, p: Vec3) {
        let sky = ground::sky_field(p);
        let half = (SIDE / 2) as f32;
        let corner = vec2(p.x, p.z).floor() - Vec2::splat(half);
        if sky == self.sky
            && !self.mask.is_empty()
            && corner == self.corner
            && (0.0..0.4).contains(&(o.tid - self.sampled_at))
        {
            return;
        }
        self.corner = corner;
        self.sky = sky;
        self.sampled_at = o.tid;
        self.dirty = true;
        self.mask.resize(SIDE * SIDE, 255);
        let mut obstacles = vec![];
        o.hinder(p, (half + 1.) * std::f32::consts::SQRT_2, &mut obstacles);
        for (i, pixel) in self.mask.iter_mut().enumerate() {
            let at = corner + vec2((i % SIDE) as f32 + 0.5, (i / SIDE) as f32 + 0.5);
            let floor = if sky {
                let Some(y) = o_yta(at.x, at.y) else {
                    *pixel = 255;
                    continue;
                };
                y
            } else {
                o.varld.hojd(at.x, at.y, false)
            };
            *pixel = if ground::exposed(vec3(at.x, floor, at.y), &obstacles) {
                255
            } else {
                0
            };
        }
    }

    pub fn open(&self, at: Vec3) -> bool {
        let q = vec2(at.x, at.z).floor() - self.corner;
        if q.min_element() < 0. || q.max_element() >= SIDE as f32 {
            return true;
        }
        self.mask.get(q.x as usize + q.y as usize * SIDE).copied() != Some(0)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_set_of_sides_survives_an_eight_bit_channel() {
        for n in 0..16u8 {
            let c = sides([0, 1, 2, 3].map(|i| n >> i & 1 == 1));
            assert!(c > 0.5 && c <= 1.);
            let stored = (c * 255.) as u8 as f32 / 255.;
            assert_eq!(((stored * 255. - 140.) / 7.).round() as u8, n);
        }
    }
    use karna::{
        instans::Rum,
        kemi::Falt,
        varld::{Hinder, Varld},
    };

    #[test]
    fn deck_over_ice_keeps_the_plank_step_and_the_sky_outside_stays_wet() {
        let world = Varld::ny();
        let p = vec3(-2061., world.hojd(-2061., -71., false), -71.);
        let deck = Hinder::lada(p.x, p.z, 2., 4., 0.4, p.y + 1., p.y + 1.35);
        let time = (0..1000)
            .find(|t| ground::rain(p, *t as f64) > 0.9)
            .unwrap() as f64;
        let o = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: time,
            extra: &[deck],
            falt: &|_, _| Some(Falt::Is),
            borta: &|_| false,
        };
        assert_eq!(tread(&o, p).0, "step_ice");
        assert_eq!(tread(&o, p.with_y(deck.y1)).0, "step_plank");
        let stone = Hinder {
            surface: Mark::Sten,
            ..deck
        };
        let rock = Omgivning {
            extra: &[stone],
            ..o
        };
        assert_eq!(tread(&rock, p.with_y(stone.y1)).0, "step_stone");
        let mut cover = Cover::default();
        cover.update(&o, p);
        let outside = p + Vec3::X * 6.;
        assert!(!cover.open(p));
        assert!(cover.open(outside));
        assert!(o.rain(outside) > 0.7);
        cover.dirty = false;
        cover.update(&o, p);
        assert!(!cover.dirty);
        cover.update(&o, outside);
        assert!(cover.dirty && !cover.open(p) && cover.open(outside));
        // A removed cover is reflected even if the player stands still.
        let later = Omgivning {
            tid: time + 0.5,
            extra: &[],
            ..o
        };
        cover.update(&later, outside);
        assert!(cover.open(p));
    }

    #[test]
    fn frozen_banks_follow_the_floor_at_each_corner() {
        assert_eq!(top(7.5, 7.2, true), 7.5);
        assert_eq!(top(7.1, 7.2, true), 7.2 + 0.12);
        assert_eq!(top(5., 7.2, true), 7.2 + 0.12);
        assert_eq!(top(7., 7.2, false), 7.2);
        // A saddle with two opposing high corners. The terrain centre
        // belongs on the shared, low edge of the two triangles.
        let heights = [2., 0., 2., 0.];
        assert_eq!(heights[FACE[1]] + heights[FACE[2]], 0.);
        assert_eq!(heights[FACE[4]] + heights[FACE[5]], 0.);
    }
}
