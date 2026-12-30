//! The shared square beyond the home chart. World metres in all three strata.
pub mod deep;

// Keep the Underfold independent of later erosion at the surface.
pub(crate) fn underground(p: glam::Vec2) -> f32 {
    deep::height(p, reach::dry_height(p))
}
pub mod landings;
pub mod prospect;
pub mod reach;
pub mod sky;
#[cfg(test)]
mod traverse;

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::*;
    use glam::{vec2, vec3};
    #[test]
    fn one_square_with_an_unbroken_home_seam() {
        assert_eq!(HALF_WORLD, 400_000.);
        for sign in [-1., 1.] {
            for i in -200..=200 {
                let v = i as f32 * 20.;
                for p in [vec2(v, sign * LOCAL_HALF), vec2(sign * LOCAL_HALF, v)] {
                    assert_eq!(hojd(p.x, p.y), reach::height(p));
                    assert_eq!(hojd_under(p.x, p.y), deep::height(p, hojd(p.x, p.y)));
                }
            }
        }
    }

    #[test]
    fn addresses_match_on_the_render_grid_and_saved_floors() {
        let v = Varld::ny();
        assert_eq!(sky::SIGHTS.len(), reach::SIGHTS.len());
        for &(_, p) in reach::SIGHTS {
            assert!(p.abs().max_element() < HALF_WORLD);
            let above = o_yta(p.x, p.y).unwrap();
            assert!(above > 150.);
            let ground = surface_floor(p.x, p.y);
            assert!(ground > 0. && ground < above);
            assert_eq!(o_hojd(vec3(p.x, ground, p.y)), None);
            for offset in [-1.125, 0., 0.875] {
                let q = p + vec2(offset, -offset);
                assert_eq!(v.hojd(q.x, q.y, false), surface_floor(q.x, q.y));
                assert_eq!(v.hojd(q.x, q.y, true), under_floor(q.x, q.y));
            }
        }
    }

    #[test]
    fn distant_islands_do_not_clip_each_other_or_the_boundary() {
        for (i, o) in sky::all().iter().enumerate() {
            assert!(o.centre.abs().max_element() + o.radius < HALF_WORLD);
            assert!(o.centre.abs().max_element() - o.radius > LOCAL_HALF);
            assert!(o.base + o.rings()[6].1 > 150.);
            assert_eq!(o_yta(o.centre.x, o.centre.y), Some(o.base + o.rings()[0].1));
            for other in &sky::all()[..i] {
                assert!(
                    o.centre.distance_squared(other.centre) > (o.radius + other.radius).powi(2)
                );
            }
        }
    }
}
