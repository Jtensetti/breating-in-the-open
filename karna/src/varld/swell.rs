//! Long, soft folds in the open country, the hill after hill of plates A3, C1
//! and I1. Three crossing waves bend each other, so no crest runs straight and
//! no step follows a grid line. The steepest slope stays near one in three.
use super::{Vec2, mjuk, towns};
use glam::{IVec2, Vec3Swizzles};
use std::{collections::HashMap, sync::OnceLock};

/// Height to add in metres, between about -13 and 13, with a mean near zero.
pub(super) fn at(p: Vec2) -> f32 {
    let q = p + 46. * Vec2::new((p.y / 97.).sin(), (p.x / 113. + 1.3).sin());
    let wave = |x: f32, z: f32, metres: f32| ((q.x * x + q.y * z) / metres).sin();
    6.5 * wave(0.83, 0.56, 61.) + 4.5 * wave(-0.42, 0.91, 37.) + 1.5 * wave(0.97, -0.24, 15.)
}

const CELL: f32 = 160.;

/// 0 at a wall or a lane, 1 where no surveyed town can feel the land move.
/// The survey book stores the height of every floor, so the ground under it stays.
pub(super) fn clear_of_towns(p: Vec2) -> f32 {
    type Book = HashMap<IVec2, Vec<Vec2>>;
    static BOOK: OnceLock<Book> = OnceLock::new();
    let book = BOOK.get_or_init(|| {
        let mut book = Book::new();
        for town in towns::atlas().filter(|t| t.layer == towns::Layer::Reach) {
            let walls = town.buildings.iter().map(|b| b.pos.xz());
            let lanes = town.lanes.iter().flat_map(|&(a, b, _)| {
                let n = (a.distance(b) / 30.).ceil().max(1.) as u32;
                (0..=n).map(move |i| a.lerp(b, i as f32 / n as f32).xz())
            });
            for q in walls.chain(lanes) {
                book.entry((q / CELL).floor().as_ivec2()).or_default().push(q);
            }
        }
        book
    });
    let cell = (p / CELL).floor().as_ivec2();
    let mut near = CELL * CELL;
    for i in 0..9 {
        for &q in book.get(&(cell + IVec2::new(i % 3 - 1, i / 3 - 1))).into_iter().flatten() {
            near = near.min(p.distance_squared(q));
        }
    }
    mjuk(45., CELL, near.sqrt())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn folds_are_tall_enough_to_hide_a_traveller_and_soft_enough_to_walk() {
        for start in [Vec2::ZERO, Vec2::new(-349_580., 340_252.)] {
            let (mut low, mut high, mut steep) = (0f32, 0f32, 0f32);
            for i in 0..400 {
                for j in 0..400 {
                    let p = start + Vec2::new(i as f32, j as f32) * 4.;
                    let h = at(p);
                    (low, high) = (low.min(h), high.max(h));
                    steep = steep.max((at(p + Vec2::X * 2.) - h).abs() / 2.);
                    steep = steep.max((at(p + Vec2::Y * 2.) - h).abs() / 2.);
                }
            }
            assert!(high - low > 18. && steep < 0.6, "{low} to {high}, slope {steep}");
        }
    }
}
