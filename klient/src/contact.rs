//! The dark line where things meet the ground. The list that stops a body also
//! says where every wall, trunk and rock stands, so nothing is placed by hand.
//! skuggor/contact.gdshader darkens the drawn ground inside each box.
use crate::rita::{TAL, plats};
use karna::{Vec2, Vec3, kropp::Omgivning, varld::Hinder, vec2};

pub(super) const REACH: f32 = 42.;
const MOST: usize = 220;

#[derive(Default)]
pub(super) struct Feet {
    at: Option<Vec3>,
    age: f32,
    fixed: Vec<f32>,
}

impl Feet {
    /// Walls and trunks are looked up again after three metres, or when a tree
    /// may have fallen. Everything that walks is added every frame.
    pub fn buffer(&mut self, o: &Omgivning, eye: Vec3, dt: f32, walkers: &[(Vec3, f32)]) -> Vec<f32> {
        self.age += dt;
        if self.age > 2. || self.at.is_none_or(|p| p.distance_squared(eye) > 9.) {
            (self.at, self.age) = (Some(eye), 0.);
            let mut near = vec![];
            o.hinder(eye, REACH, &mut near);
            near.sort_by(|a, b| a.avst(eye.x, eye.z).0.total_cmp(&b.avst(eye.x, eye.z).0));
            self.fixed.clear();
            near.iter().filter_map(|h| standing(o, h, eye.y)).take(MOST).for_each(|row| self.fixed.extend(row));
        }
        let mut all = self.fixed.clone();
        for &(p, r) in walkers.iter().filter(|(p, _)| p.distance_squared(eye) < REACH * REACH) {
            let ground = o.mark(p);
            // Over a deck the terrain lies far below, and the feet are the best guide.
            let lift = if p.y - ground < 1.4 { (p.y - ground).max(0.) } else { 0. };
            all.extend(row(p.with_y(p.y - lift), Vec2::ZERO, r, 0., Vec2::ZERO, 1. - lift / 1.4));
        }
        // Counted from the eye, which keeps the numbers small far from the origin.
        for f in all.chunks_exact_mut(TAL) { f[3] -= eye.x; f[7] -= eye.y; f[11] -= eye.z; }
        all
    }
}

fn standing(o: &Omgivning, h: &Hinder, height: f32) -> Option<Vec<f32>> {
    // The list also holds what stands on an island far overhead.
    if h.y0 > height + REACH || h.y1 < height - REACH { return None; }
    let p = Vec3::new(h.x, height.max(h.y0), h.z);
    let ground = o.mark(p);
    // A beam overhead or a kerb below the turf meets no ground.
    if h.y0 > ground + 0.5 || h.y1 < ground + 0.2 || ground < o.vatten(p) { return None; }
    let n = o.normal(p.with_y(ground));
    let slope = vec2(-n.x, -n.z) / n.y.max(0.3);
    Some(row(p.with_y(ground), vec2(h.hx, h.hz), h.r, h.rot, slope, 1.))
}

/// One box in the multimesh: place and turn, rise per metre along its own axes
/// and strength as colour, then half size, radius and the width of the shade.
fn row(p: Vec3, half: Vec2, r: f32, rot: f32, slope: Vec2, strength: f32) -> Vec<f32> {
    let mut b = Vec::with_capacity(TAL);
    plats(&mut b, p, -rot, 1.);
    let (s, c) = rot.sin_cos();
    let wide = (0.35 + 0.35 * half.max_element().max(r)).min(1.1);
    b.extend([slope.x * c + slope.y * s, slope.y * c - slope.x * s, strength, 0.]);
    b.extend([half.x, half.y, r, wide]);
    b
}

#[test]
fn every_wall_and_trunk_near_the_bell_has_a_foot() {
    let world = karna::varld::Varld::ny();
    let o = Omgivning {
        varld: &world, rum: &karna::instans::Rum::Varld, tid: 0.,
        extra: &[], falt: &|_, _| None, borta: &|_| false,
    };
    let q = karna::varld::by(0);
    let eye = Vec3::new(q.x, world.hojd(q.x, q.y, false) + 1.6, q.y);
    let mut feet = Feet::default();
    let still = feet.buffer(&o, eye, 0., &[]);
    assert!(still.len() >= 8 * TAL && still.len() % TAL == 0);
    for f in still.chunks_exact(TAL) {
        assert!(f.iter().all(|v| v.is_finite()));
        let ground = world.hojd(eye.x + f[3], eye.z + f[11], false);
        assert!((eye.y + f[7] - ground).abs() < 0.6, "a foot {} m off the ground", eye.y + f[7] - ground);
    }
    // A walker adds one foot, and leaping weakens it.
    let p = eye.with_y(eye.y - 1.6);
    let walk = feet.buffer(&o, eye, 0.1, &[(p, 0.38)]);
    let leap = feet.buffer(&o, eye, 0.1, &[(p + Vec3::Y * 0.7, 0.38)]);
    assert_eq!(walk.len(), still.len() + TAL);
    assert!(leap[still.len() + 14] < walk[still.len() + 14]);
}
