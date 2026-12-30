//! W-02, W-08 and W-11. The far Underfold shares the Reach's XZ coordinates.
//! The inverted relief, galleries and their approaches are all part of the
//! collision height field. There is no separate floor mesh for the paths.
mod apron;
mod substrate;
mod trails;
mod trunk;
mod vistas;
pub mod waters;
pub use apron::{Apron, aprons};
pub(in crate::varld) use apron::{approach_grade, approach_mark, cleared};
pub use substrate::ground;
pub use trails::{Grit, Trail, packed, trails};
pub use trunk::{Road, roads};
pub use vistas::chamber_bearing;

use super::reach;
use crate::brus::{brus, lerp, mjuk};
use crate::varld::HALF_WORLD;
use glam::{Vec2, vec2};

pub const SIGHTS: &[(&str, Vec2)] = &[
    ("The Snuffed Wick", reach::SIGHTS[0].1),
    ("The Salt Knife", reach::SIGHTS[1].1),
    ("The Cold Kiln", reach::SIGHTS[2].1),
    ("The Joined Keels", reach::SIGHTS[3].1),
    ("Broken Strings", reach::SIGHTS[8].1),
    ("The Inverted Cup", reach::SIGHTS[9].1),
    ("The Clinker Ring", reach::SIGHTS[10].1),
    ("Larkwood's Roots", reach::SIGHTS[11].1),
    ("Summer Steps", reach::SIGHTS[12].1),
    ("The White Shelf", reach::SIGHTS[13].1),
    ("The Black Curtain", reach::SIGHTS[14].1),
    ("The Lantern Pool", reach::SIGHTS[15].1),
    ("The Hammer Scar", reach::SIGHTS[16].1),
    ("The Three Prongs", reach::SIGHTS[17].1),
    ("The Hooked Rift", reach::SIGHTS[18].1),
    ("The Pith", reach::SIGHTS[19].1),
];

const SEAM: f32 = -530.;

// Compress the strata across their grain. A long fault can change direction
// and break into isolated spurs without rotating abruptly at a biome line.
fn strata(p: Vec2) -> f32 {
    let north = mjuk(100_000., -220_000., p.y);
    let east = mjuk(-190_000., 170_000., p.x);
    let u = p.dot(vec2(0.8, 0.6));
    let v = p.dot(vec2(-0.6, 0.8));
    let warp = brus(u / 16_000., v / 9300.) - 0.5;
    let fold = brus((u + warp * 5200.) / 2900., v / 11_000.);
    let cross = brus((v + warp * 2300.) / 1320., u / 3170.);
    let stone = brus(p.x / 390., p.y / 340.);

    // In the north the upturned seams form narrow high ridges. South of
    // the basalt beds they fracture into trenches and round, split rims.
    let seam = (fold + 0.23 * (cross - 0.5) + 0.06 * (stone - 0.5) - 0.5).abs();
    let ridge = 61. * mjuk(0.138, 0.009, seam) - 15.;
    let vent = 24. * mjuk(0.12, 0., (seam - 0.23).abs()) - 49. * mjuk(0.124, 0.014, seam);
    // West of the divide the rock swells in broad rolls. Eastwards,
    // horizontal beds produce steps instead of an uninterrupted slope.
    let roll = 46. * (cross - 0.5);
    let steps = 18. * mjuk(0.25, 0.35, cross) + 23. * mjuk(0.62, 0.715, cross) - 20.;
    let chipped = 10. * (stone - 0.5) + 3. * (brus(u / 87., v / 39.) - 0.5);
    lerp(vent, ridge, north) + lerp(roll, steps, east) + chipped
}

/// Broad terrain slopes in the opposite direction to the Reach. A river
/// cutting a surface valley leaves a raised causeway directly beneath it.
pub fn height(p: Vec2, ground: f32) -> f32 {
    waters::carve(p, dry_height(p, ground))
}

fn dry_height(p: Vec2, ground: f32) -> f32 {
    let edge = p.abs().max_element();
    let radius = p.length();
    if radius <= 5700. || edge >= HALF_WORLD - 500. {
        return SEAM;
    }
    let rock = -595. - ground * 0.76 + strata(p);
    let floor = galleries(p, rock) + 0.74 * (brus(p.x / 12., p.y / 17.) - 0.5);
    let blend = mjuk(5700., 8100., radius) * mjuk(HALF_WORLD - 500., HALF_WORLD - 3000., edge);
    lerp(SEAM, floor.clamp(-779., -401.), blend)
}

// Four routes from the old sea floor to the distant ports, then through
// each mountain or basin to the far shores. The last eight legs form a
// circuit via the four corners, giving every stop two ways out.
const HOME: Vec2 = Vec2::ZERO;
const LEGS: [(Vec2, Vec2); 20] = {
    let mut legs = [(HOME, HOME); 20];
    let mut i = 0;
    while i < 4 {
        let port = SIGHTS[i].1;
        let inland = SIGHTS[i + 4].1;
        let shore = SIGHTS[i + 8].1;
        let corner = SIGHTS[i + 12].1;
        legs[i] = (HOME, port);
        legs[i + 4] = (port, inland);
        legs[i + 8] = (inland, shore);
        legs[i + 12] = (corner, shore);
        legs[i + 16] = (shore, SIGHTS[12 + (i + 1) % 4].1);
        i += 1;
    }
    legs
};

// Twist each passage across the straight line between stops. The bends
// are zero at both ends. Measure in the local cross-section so evaluating
// the floor does not require searching thousands of small line segments.
fn bend(t: f32, along: f32) -> f32 {
    4. * t
        * (1. - t)
        * (3500. * (along / 19_000.).sin()
            + 270. * (along / 1250.).sin()
            + 22. * (along / 128.).sin())
}

fn passage(p: Vec2) -> f32 {
    let mut nearest = 300.;
    for &(a, b) in &LEGS {
        let span = b - a;
        let rel = p - a;
        // Outside a 5 km margin neither bends nor banks can reach the point.
        if (rel * 2. - span)
            .abs()
            .cmpgt(span.abs() + Vec2::splat(10_000.))
            .any()
        {
            continue;
        }
        let length = span.length();
        let axis = span / length;
        let x = rel.dot(axis).clamp(0., length);
        let y = bend(x / length, x);
        let d = (rel - x * axis - y * axis.perp()).length();
        nearest = d.min(nearest);
    }
    nearest
}

// Contrasting chamber silhouettes at the actual addresses above. Here
// 'x' runs away from home, 'y' is transverse. All crests are cut through
// by the passages after shaping the chamber.
fn chamber(i: usize, delta: Vec2) -> f32 {
    let axis = SIGHTS[i].1.normalize();
    let x = delta.dot(axis);
    let y = delta.dot(axis.perp());
    let r = delta.length();
    let rib = |d: f32, w: f32| mjuk(w, 0., d.abs());
    match i {
        0 => 72. * rib(y - 110. * (x / 230.).sin(), 155.) - 38. * rib(r, 820.),
        1 => 41. * mjuk(50., 187., y) - 25. * mjuk(110., 265., -y),
        2 => 65. * rib(r - 570., 192.) - 48. * rib(r, 480.),
        3 => 68. * rib(y.abs() - 0.41 * x.abs(), 195.) - 23.,
        4 => -58. * rib(x, 1300.) + 43. * (y / 76.).cos() * rib(x - y * 0.4, 880.),
        5 => 74. * rib(r, 870.) - 32. * rib(r - 1030., 184.),
        6 => 46. * rib(r - 870., 168.) - 63. * rib(r - 560., 170.),
        7 => -54. * rib(y.abs() - 0.0007 * x * x, 114.) + 24. * rib(x + y, 288.),
        8 => -52. * mjuk(0., 186., x) + 35. * mjuk(-554., -743., x),
        9 => 34. * mjuk(-382., -235., y) - 86. * mjuk(122., 237., y),
        10 => 69. * rib(x - 86. * (y / 93.).sin(), 257.) - 51. * rib(x + 410., 310.),
        11 => -54. * rib((x * 0.63).hypot(y), 830.) + 41. * rib(r - 1080., 229.),
        12 => -82. * rib(x + y * 0.32, 215.) + 29. * rib(y - 420., 300.),
        13 => 73. * rib(y.abs() - x * 0.55, 190.) + 58. * rib(y, 145.) - 38.,
        14 => -81. * rib(r - 594., 145.) * mjuk(-520., 0., x) + 32. * rib(y, 316.),
        _ => 81. * rib(r, 388.) - 41. * rib(r - 500., 201.) + 31. * rib(r - 980., 192.),
    }
}

fn gallery_width(p: Vec2) -> f32 {
    10. + 36. * brus(p.x / 550., p.y / 820.)
}

fn galleries(p: Vec2, mut rock: f32) -> f32 {
    let dist = passage(p);
    let site = SIGHTS
        .iter()
        .position(|&(_, q)| p.distance_squared(q) < 2100. * 2100.);
    if dist >= 300. && site.is_none() {
        return rock;
    }
    // A single gently varying datum at junctions prevents steps when
    // ownership of the nearest gallery changes.
    let mut grade = -616.
        + 59. * (brus(p.x / 5970., p.y / 7100.) - 0.5)
        + 11. * (brus(p.x / 391., p.y / 465.) - 0.5);
    let mut vista = None;
    if let Some(i) = site {
        let local = p - SIGHTS[i].1;
        let weight = mjuk(2100., 1130., local.length());
        // Under Harp Spine and the Ember Bowl's rim the path descends.
        // Beneath Copper Basin and the Larkwood valley it crests instead.
        grade += weight
            * match i {
                4 => -58.,
                5 => 31.,
                6 => -48.,
                7 => 13.,
                _ => 0.,
            };
        rock = lerp(rock, grade + chamber(i, local), weight);
        vista = vistas::shape(i, local, dist);
    }
    let width = gallery_width(p);
    let floor = lerp(rock, grade, mjuk(width + 238., width, dist));
    vista.map_or(floor, |(height, weight)| {
        lerp(floor, grade + height, weight)
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn floor(p: Vec2) -> f32 {
        height(p, reach::height(p))
    }

    #[test]
    fn both_seams_are_level_and_continuous() {
        for axis in [Vec2::X, -Vec2::X, Vec2::Y, -Vec2::Y] {
            for along in [-1., -0.5, 0., 0.5, 1.] {
                let ray = axis + along * axis.perp();
                assert_eq!(floor(ray * 4000.), SEAM);
                assert_eq!(floor(ray * (HALF_WORLD - 500.)), SEAM);
                assert_eq!(floor(ray * HALF_WORLD), SEAM);
                assert!((floor(ray * (HALF_WORLD - 502.)) - SEAM).abs() < 0.002);
                assert!((floor(ray.normalize() * 5702.) - SEAM).abs() < 0.002);
            }
        }
    }

    #[test]
    fn mountains_sink_and_drainage_rises_across_the_continent() {
        let mut inverted = 0;
        let mut low = SEAM;
        let mut high = SEAM;
        for i in -39..=39 {
            for j in -39..=39 {
                let p = vec2(i as f32 * 10_000. + 121., j as f32 * 10_000. - 17.);
                let y = floor(p);
                assert!(y > -780. && y < -400., "{p:?} at {y}");
                assert_eq!(y, floor(p));
                low = low.min(y);
                high = high.max(y);
                if height(p, 0.) - height(p, 100.) > 75. {
                    inverted += 1;
                }
            }
        }
        assert!(inverted > 6000);
        assert!(high - low > 170.);
    }

    #[test]
    fn every_stop_has_two_approaches_and_a_distinct_chamber() {
        for &(name, q) in SIGHTS {
            assert!(LEGS.iter().filter(|&&(a, b)| a == q || b == q).count() >= 2);
            let mut extent = 0_f32;
            for x in -6..=6 {
                for z in -6..=6 {
                    let p = q + vec2(x as f32, z as f32) * 160.;
                    extent = extent.max((floor(p) - floor(q)).abs());
                }
            }
            assert!(extent > 25., "{name} has only {extent} m of relief");
        }
    }

    #[test]
    fn through_passages_have_walkable_grades_at_two_metre_spacing() {
        for &(a, b) in &LEGS {
            let axis = (b - a).normalize();
            let span = a.distance(b);
            let n = (span / 350.).ceil() as i32;
            for k in 0..=n {
                let t = k as f32 / n as f32;
                let path = a.lerp(b, t) + bend(t, t * span) * axis.perp();
                for side in [-4., 4.] {
                    let p = path + side * axis.perp();
                    let h = floor(p);
                    for stride in [2. * Vec2::X, 2. * Vec2::Y] {
                        assert!((floor(p + stride) - h).abs() < 0.45, "{p:?}");
                    }
                }
            }
        }
    }
}
