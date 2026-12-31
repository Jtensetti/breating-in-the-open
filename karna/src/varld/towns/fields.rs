//! The slope behind the Larkwood shed cannot take a plough. Its seed
//! beds sit on the side bench. The broad dry ground at the orchard can
//! still carry the last grafts, the bean crop and a separate strip of rye.
use super::{Use, all};
use crate::varld::{Hinder, expanse::reach, surface_floor};
use glam::{Vec2, Vec3, vec2};
use std::sync::LazyLock;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Crop {
    Grafts,
    Beans,
    Rye,
    Herbs,
    Roots,
    Stubs,
}
use Crop::*;

#[derive(Clone, Copy, Debug)]
pub struct Plot {
    pub barn: u32,
    pub centre: Vec2,
    pub x: Vec2,
    pub half: Vec2,
    pub crop: Crop,
    pub rows: i32,
}
impl Plot {
    pub fn at(self, x: f32, z: f32) -> Vec2 {
        self.centre + self.x * x + self.x.perp() * z
    }
    pub fn row(self, i: i32) -> f32 {
        self.half.x * ((i as f32 + 0.5) * 2. / self.rows as f32 - 1.)
    }
    pub(super) fn contains(self, point: Vec2, margin: f32) -> bool {
        let d = point - self.centre;
        d.dot(self.x).abs() < self.half.x + margin
            && d.dot(self.x.perp()).abs() < self.half.y + margin
    }

    /// The empty sockets are deliberate. One row of grafts is incomplete
    /// and the stools below the old sorting house have mostly died.
    pub fn supports(self, mut emit: impl FnMut(Vec2, f32, f32)) {
        let (count, radius, height) = match self.crop {
            Grafts => (5, 0.17, 2.1),
            Beans => (4, 0.065, 1.58),
            Stubs => (4, 0.23, 0.44),
            _ => return,
        };
        for i in 0..self.rows {
            for j in 0..count {
                if self.crop == Grafts && (i, j) == (1, 2)
                    || self.crop == Stubs && (i + j * 3) % 5 <= 1
                {
                    continue;
                }
                let z = self.half.y * ((j as f32 + 0.5) * 2. / count as f32 - 1.);
                let offset = if self.crop == Stubs {
                    (i - j) as f32 * 0.19
                } else {
                    0.
                };
                emit(vec2(self.row(i) + offset, z), radius, height);
            }
        }
    }
}

pub fn plots() -> &'static [Plot] {
    static PLOTS: LazyLock<Vec<Plot>> = LazyLock::new(|| {
        let mut out = vec![];
        for b in all()
            .iter()
            .flat_map(|t| &t.buildings)
            .filter(|b| b.kind == Use::Barn)
        {
            let mut add = |crop, rows, x, z, w, d| {
                let p = b.world(glam::vec3(x, 0., z));
                out.push(Plot {
                    barn: b.seed,
                    centre: vec2(p.x, p.z),
                    x: Vec2::from_angle(-b.yaw),
                    half: vec2(w, d),
                    crop,
                    rows,
                });
            };
            match b.seed {
                440000023 => add(Herbs, 4, -12., -1., 3.8, 5.8),
                760000043 => {
                    add(Grafts, 3, 0., -23., 8.5, 11.);
                    add(Roots, 5, -12., -3., 3.6, 5.5);
                    add(Herbs, 3, 12., -4., 3.2, 5.);
                }
                760040040 => add(Beans, 4, 0., -22., 7.8, 10.),
                760040340 => {
                    add(Rye, 10, 0., -23., 8.8, 11.);
                    add(Roots, 4, 13., -11., 3.35, 7.);
                }
                760800580 => add(Stubs, 3, 0., -26., 7., 8.),
                _ => (),
            }
        }
        out
    });
    &PLOTS
}

fn nearby(p: Vec3, margin: f32) -> bool {
    let q = vec2(p.x, p.z);
    (0.0..140.).contains(&p.y)
        && (q.distance_squared(reach::SIGHTS[11].1) < (85. + margin).powi(2)
            || q.distance_squared(reach::SIGHTS[19].1) < (220. + margin).powi(2))
}

pub fn reserved(p: Vec3, margin: f32) -> bool {
    nearby(p, margin)
        && plots()
            .iter()
            .any(|plot| plot.contains(vec2(p.x, p.z), margin + 0.65))
}

pub fn obstacles(p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    if !nearby(p, r) {
        return;
    }
    static POSTS: LazyLock<Vec<Hinder>> = LazyLock::new(|| {
        let mut posts = vec![];
        for &plot in plots() {
            plot.supports(|q, r, h| {
                let p = plot.at(q.x, q.y);
                let floor = surface_floor(p.x, p.y);
                let mut post = Hinder::cyl(p.x, p.y, r, floor - 0.18, floor + h);
                post.klattra = false;
                posts.push(post);
            })
        }
        posts
    });
    out.extend(POSTS.iter().copied().filter(|h| h.avst(p.x, p.z).0 < r));
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{self, expanse::prospect, towns};
    #[test]
    fn dry_beds_leave_the_barn_doors_and_original_sled_paths_open() {
        assert_eq!(plots().len(), 8);
        let mut stems = 0;
        for &plot in plots() {
            for x in -12..=12 {
                for z in -16..=16 {
                    let p = plot.at(plot.half.x * x as f32 / 12., plot.half.y * z as f32 / 16.);
                    let y = surface_floor(p.x, p.y);
                    let q = glam::vec3(p.x, y, p.y);
                    assert!(reserved(q, 0.));
                    assert!(
                        y > 1.
                            && reach::contact(p).is_none_or(|s| y > s.level + 0.30 && !s.glacier)
                    );
                    assert!(varld::vag_avst(p) > 4.);
                    assert!(
                        !towns::parcel(q).is_some_and(|c| c.reserved(q, 0.5)),
                        "{plot:?} at {p:?}"
                    );
                    for other in plots() {
                        assert!(other.centre == plot.centre || !other.contains(p, 0.5));
                    }
                }
            }
            plot.supports(|q, _, h| {
                let p = plot.at(q.x, q.y);
                if h > 1.9 {
                    assert!(!prospect::crosses_view(p, 2.));
                }
                let mut solids = vec![];
                obstacles(
                    glam::vec3(p.x, surface_floor(p.x, p.y), p.y),
                    0.4,
                    &mut solids,
                );
                assert_eq!(solids.len(), 1);
                stems += 1;
            });
        }
        assert_eq!(stems, 36);
        println!(
            "{} fields, {stems} physical trunks, stools and stakes",
            plots().len()
        );
    }
}

/// Low crops, in arm's reach of the kitchen. The survey rejects any
/// proposed bed that would block a passage, overlap a deed or flood.
pub(crate) fn kitchen(b: &super::Building) -> Plot {
    let pick = b.seed.wrapping_mul(0x9e3779b9).rotate_right(11);
    let half = vec2(
        3.35 + (pick % 5) as f32 * 0.53,
        3.7 + ((pick >> 4) % 5) as f32 * 0.61,
    );
    let p = b.world(glam::vec3(0., 0., -b.hz - 2.7 - half.y));
    let crop = match b.style {
        super::Style::Frost | super::Style::Slate => [Roots, Rye, Roots],
        super::Style::Cinder | super::Style::Ochre => [Herbs, Roots, Herbs],
        _ => [Rye, Herbs, Roots],
    }[(pick >> 11) as usize % 3];
    Plot {
        barn: b.seed,
        centre: vec2(p.x, p.z),
        x: Vec2::from_angle(-b.yaw),
        half,
        crop,
        rows: (half.x / 0.86).floor() as i32,
    }
}

pub fn garden(b: &super::Building) -> Option<Plot> {
    if !matches!(b.seed / 100_000_000, 35 | 38) {
        return None;
    }
    static SEEDS: LazyLock<Vec<u32>> = LazyLock::new(|| {
        include_bytes!("places/gardens.bin")
            .chunks_exact(4)
            .map(|w| u32::from_le_bytes(w.try_into().unwrap()))
            .collect()
    });
    SEEDS.binary_search(&b.seed).ok().map(|_| kitchen(b))
}
