//! Side chambers off the main gallery. Keep the two through passages clear
//! and put the blind side of each fold in the widest gap between them.
use crate::brus::mjuk;
use glam::Vec2;

// Bearing in degrees from +X, distance to the high formation, its rise,
// distance to the first crest, skew and the side of the shallow approach.
// Positions follow deep::SIGHTS. All distances and heights are in metres.
pub(super) const SHAPES: [(f32, f32, f32, f32, f32, f32); 16] = [
    (-20., 140., 53., 52., -0.15, 1.),  // Wick
    (-77., 164., 56., 63., 0.21, -1.),  // Knife
    (167., 126., 45., 47., 0.04, -1.),  // Kiln
    (104., 158., 49., 66., -0.12, 1.),  // Keels
    (187., 177., 67., 60., 0.27, 1.),   // Strings
    (73., 137., 51., 58., -0.14, -1.),  // Cup
    (-16., 168., 60., 68., 0.11, 1.),   // Ring
    (-74., 143., 46., 50., -0.26, 1.),  // Roots
    (-88., 154., 55., 62., -0.11, -1.), // Steps
    (-2., 174., 61., 57., 0.17, 1.),    // Shelf
    (88., 165., 52., 69., -0.20, -1.),  // Curtain
    (182., 132., 44., 49., 0.10, 1.),   // Pool
    (226., 143., 56., 57., 0.21, -1.),  // Scar
    (-44., 177., 66., 70., -0.23, 1.),  // Prongs
    (42., 159., 56., 53., -0.15, -1.),  // Hook
    (135., 151., 48., 64., 0.15, 1.),   // Pith
];

/// Look from SIGHTS[i] towards the exposed tip across the intervening fold.
pub fn chamber_bearing(i: usize) -> Vec2 {
    Vec2::from_angle(SHAPES[i].0.to_radians())
}

// Different erosion patterns echo the much larger surrounding hall.
// The origin here is the tip. Negative x faces the traveller.
fn formation(i: usize, x: f32, y: f32) -> f32 {
    let edge = |d: f32, w: f32| mjuk(w, 0., d.abs());
    let oval = |x: f32, y: f32| edge(x.hypot(y), 1.);
    let r = x.hypot(y);
    match i {
        0 => oval(x / 22., (y + 0.013 * x * x) / 19.).max(0.47 * oval(x / 34., (y - 12.) / 27.)),
        1 => edge(x - 0.39 * y, 24.) * edge(y, 86.),
        2 => edge(r, 36.).max(0.57 * edge((x - 42.).hypot(y) - 42., 19.)),
        3 => edge(y.abs() - 0.78 * x, 29.) * edge(x, 76.),
        4 => edge(x + y * 0.28, 30.) * edge(y, 92.) * (0.56 + 0.44 * (y / 6.).cos()),
        5 => oval(x / 34., y / 49.).sqrt(),
        6 => edge((x - 45.).hypot(y) - 45., 26.) * (0.68 + 0.32 * edge(y, 57.)),
        7 => edge(y.abs() - 0.013 * x * x, 24.) * edge(x, 39.),
        8 => 0.45 * edge(x, 31.) * edge(y, 36.) + 0.55 * edge(x - 7., 36.) * edge(y + 11., 69.),
        9 => mjuk(-19., -3., x) * mjuk(63., 0., x) * edge(y, 95.),
        10 => edge(x + 10. * (y / 12.).sin(), 23.) * edge(y, 92.),
        11 => oval(x / 26., y / 44.) - 0.21 * oval((x + 14.) / 17., (y - 28.) / 41.),
        12 => oval(x / 21., y / 20.).max(0.69 * edge(x - 0.22 * y, 32.) * edge(y, 92.)),
        13 => oval(x / 30., y / 26.).max(0.8 * oval((x - 6.) / 19., (y.abs() - 35.) / 21.)),
        14 => edge((x - 22.).hypot(y + 38.) - 44., 22.) * mjuk(-67., -16., y),
        _ => edge(r, 34.).max(0.32 * edge(r - 27., 9.)),
    }
}

/// Return height relative to the local gallery datum, and a blend weight.
pub(super) fn shape(i: usize, local: Vec2, passage_distance: f32) -> Option<(f32, f32)> {
    if local.length_squared() > 400. * 400. || passage_distance <= 9. {
        return None;
    }
    let (_, depth, rise, crest, skew, side) = SHAPES[i];
    let axis = chamber_bearing(i);
    let x = local.dot(axis);
    let y = local.dot(axis.perp()) * side;
    let weight = mjuk(9., 26., passage_distance)
        * mjuk(6., 27., x)
        * mjuk(depth + 163., depth + 64., x)
        * mjuk(164., 82., y.abs());
    if weight <= 0. {
        return None;
    }

    // Scour a short steep face and a long dip slope. The worn end towards
    // +y falls away early so a traveller can remain on the level.
    let cut = x - crest - y * skew - 0.004 * y * y;
    let end = if y > 0. { depth * 0.232 } else { depth * 0.375 };
    let height = 0.66 * rise * crest / depth;
    let cap = height
        * mjuk(-8., 0., cut)
        * mjuk(0.22 * depth, 0., cut)
        * mjuk(end, 0.07 * depth, y.abs());

    // Two low rock shelves are concealed from the junction. One projects
    // from the far wall, the other stands free at the foot of the spire.
    let spur = |u: f32, v: f32, a: f32, b: f32| {
        let v = y - v * depth;
        mjuk(1., 0., ((x - u * depth + v * skew) / a).hypot(v / b))
    };
    let shelves = (6. + 7. * skew) * spur(0.72, 0.16, 15., 13.)
        + (8. - 6. * skew) * spur(0.78, -0.19, 19., 23.);
    // Bed seams a few strides apart at the fork. The outer one bends into
    // the bypass so the two approaches have different rhythms underfoot.
    let seam = |d: f32| mjuk(7., 0., d.abs());
    let ribs = (0.9 * seam(x - 0.38 * crest + y * skew)
        + 1.4 * seam(x - 0.64 * crest - 0.011 * y * y))
        * mjuk(0.42 * depth, 0.18 * depth, y.abs());
    let skyline = rise * formation(i, x - depth, y);
    Some((cap + shelves + ribs + skyline, weight))
}

#[cfg(test)]
mod tests {
    use super::super::SIGHTS;
    use super::*;
    use crate::varld::{Varld, expanse::traverse::traverse, under_floor};

    fn floor(p: Vec2) -> f32 {
        under_floor(p.x, p.y)
    }

    // Sample the collision triangles every half metre at standing eye level.
    fn visible(a: Vec2, b: Vec2) -> bool {
        let start = floor(a) + 1.65;
        let end = floor(b) + 0.45;
        let n = (a.distance(b) * 2.).ceil() as usize;
        (1..n).all(|j| {
            let t = j as f32 / n as f32;
            floor(a.lerp(b, t)) < start + t * (end - start)
        })
    }

    #[test]
    fn each_gallery_hides_two_shelves_until_a_climb_or_a_detour() {
        assert_eq!(SIGHTS.len(), SHAPES.len());
        let world = Varld::ny();
        let mut issues = Vec::new();
        for (i, &(name, junction)) in SIGHTS.iter().enumerate() {
            let (_, d, rise, crest, _, side) = SHAPES[i];
            let axis = chamber_bearing(i);
            let at = |x, y| junction + axis * x + axis.perp() * (y * side);
            let peak = at(d, 0.);
            let ridge = at(crest, 0.);
            let turn = at(crest + 0.12 * d, 0.26 * d);
            let join = at(0.67 * d, 0.);
            let shelves = [at(0.72 * d, 0.16 * d), at(0.78 * d, -0.19 * d)];
            let high = traverse(&world, &[junction, ridge, join], floor);
            let low = traverse(
                &world,
                &[junction, at(0.17 * d, 0.255 * d), turn, join],
                floor,
            );
            // The approach is a band, not a single lucky camera pixel. Look
            // for the upper face above the fold while its foot stays hidden.
            let framed = [-2., 0., 2.].into_iter().all(|offset| {
                let eye = at(0., offset);
                !visible(eye, join)
                    && (0..=10).any(|j| {
                        let p = peak - axis * j as f32;
                        floor(p) > floor(eye) + 0.79 * rise && visible(eye, p)
                    })
            });
            let views = [junction, ridge, turn].map(|p| shelves.map(|q| visible(p, q)));
            let bend = super::super::trails()[i].path[3];
            assert!(shelves.iter().all(|&q| visible(bend, q)), "{name}: bend hides a shelf");
            if !framed
                || views != [[false; 2], [true; 2], [true; 2]]
                || high != Some(true)
                || low != Some(false)
            {
                issues.push(format!(
                    "{name}: framed={framed} {views:?} high={high:?} low={low:?}"
                ));
            }
        }
        assert!(issues.is_empty(), "{issues:#?}");
    }
}
