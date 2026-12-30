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
    gait::step(m, field, o.rain(at.with_y(floor)))
}

// Match the b–c diagonal used for both terrain triangles and collision.
// Reversing it makes the overlay disappear into saddles and float over rills.
pub const FACE: [usize; 6] = [0, 1, 3, 2, 3, 1];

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
