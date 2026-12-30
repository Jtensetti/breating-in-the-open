//! The haul roads from the home chart to the outer circuit share the gallery's graded cross-section.
//! Neither their wear nor their working bays cut into a chamber wall.
use super::{Grit, LEGS, SIGHTS, bend, gallery_width, strata};
use crate::brus::mjuk;
use glam::Vec2;
use std::sync::OnceLock;

#[derive(Clone, Copy)]
pub struct Road {
    start: Vec2,
    end: Vec2,
    axis: Vec2,
    length: f32,
    offset: f32,
    pub from: &'static str,
    pub to: &'static str,
    pub grit: Grit,
}

pub fn roads() -> &'static [Road; LEGS.len()] {
    static ROADS: OnceLock<[Road; LEGS.len()]> = OnceLock::new();
    ROADS.get_or_init(|| {
        std::array::from_fn(|i| {
            // Keep the first four inland journeys stable for the survey.
            let leg = if i < 8 { i ^ 4 } else { i };
            let (start, end) = LEGS[leg];
            let name = |p| {
                SIGHTS
                    .iter()
                    .find(|(_, q)| *q == p)
                    .map_or("Home shelf", |s| s.0)
            };
            let grit = [Grit::Slate, Grit::Salt, Grit::Cinder, Grit::Silt];
            // The handover is on the coast. The same crews run both legs
            // from their corner depots to the adjacent shores.
            let crew = if leg >= 16 { (leg + 1) % 4 } else { leg % 4 };
            let length = start.distance(end);
            let mut road = Road {
                start,
                end,
                length,
                axis: (end - start) / length,
                grit: grit[crew],
                from: name(start),
                to: name(end),
                offset: 0.,
            };
            // Keep the original bend phase, clipping only the part inside
            // the square home chart. The four mouths lie on its flat shelf.
            if leg < 4 {
                let (mut lo, mut hi) = (0., 5700.);
                for _ in 0..22 {
                    let mid = (lo + hi) * 0.5;
                    if road.point(mid / length).abs().max_element() < crate::varld::LOCAL_HALF {
                        lo = mid;
                    } else {
                        hi = mid;
                    }
                }
                road.offset = hi;
            }
            road
        })
    })
}

impl Road {
    /// Length along the straight axis, not the distance walked around bends.
    pub fn length(&self) -> f32 {
        self.length - self.offset
    }

    pub fn point(&self, t: f32) -> Vec2 {
        let t = self.offset / self.length * (1. - t) + t;
        self.start.lerp(self.end, t) + self.axis.perp() * bend(t, t * self.length)
    }

    // One projection pair. Reject remote cells before evaluating any sines.
    // The three bend amplitudes sum to 3792 m, leaving 8 m for the verge.
    fn section(&self, p: Vec2, radius: f32) -> Option<(f32, f32)> {
        let local = p - self.start;
        let x = local.dot(self.axis);
        let y = local.dot(self.axis.perp());
        if x < self.offset - radius || x > self.length + radius || y.abs() > 3800. + radius {
            return None;
        }
        let x = x.clamp(self.offset, self.length);
        Some((x, (y - bend(x / self.length, x)).abs()))
    }

    pub fn overlaps(&self, lo: Vec2, hi: Vec2) -> bool {
        let r = 0.5 * (hi - lo).length();
        // On these >86 km legs, |bend'| < 0.76 including the end taper.
        // Over a tile radius r the offset changes by at most r + 0.76r.
        self.section((lo + hi) * 0.5, r)
            .is_some_and(|(_, d)| d <= r * 1.77 + 7.)
    }

    pub fn wear(&self, p: Vec2) -> f32 {
        let Some((x, d)) = self.section(p, 0.) else {
            return 0.;
        };
        if d >= 6. {
            return 0.;
        }
        let wear = match self.grit {
            // Stretcher teams swap at the widened relay stops under Harp Spine.
            Grit::Slate => {
                // Exchange a loaded stretcher where the gallery opens out.
                let bay = mjuk(35., 41., gallery_width(p));
                mjuk(3.8 + 2.2 * bay, 1.8 + 1.6 * bay, d)
            }
            // Wheels polish two lanes on either side of the salt cart's team.
            Grit::Salt => mjuk(5., 3., d) * (0.8 + 0.2 * mjuk(1.7, 0.3, (d - 2.).abs())),
            // An inspector carries tools single file and pauses at heat checks.
            Grit::Cinder => {
                // Follow the low seams of the same fractured basalt as the floor.
                let bay = mjuk(-18., -35., strata(p));
                mjuk(3.1 + 1.4 * bay, 1.45 + bay, d)
            }
            // Larkwood's long logs scour the middle and brush both verges.
            Grit::Silt => 0.65 * mjuk(5.8, 3.1, d) + 0.35 * mjuk(3., 1., d),
        };
        wear * mjuk(5., 10., (x - self.offset).min(self.length - x))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn all_roads_follow_the_old_grade_between_bare_junctions() {
        for (i, road) in roads().iter().enumerate() {
            let leg = if i < 8 { i ^ 4 } else { i };
            let (origin, b) = LEGS[leg];
            let a = road.point(0.);
            if leg < 4 {
                assert!((a.abs().max_element() - crate::varld::LOCAL_HALF).abs() < 0.01);
                assert!(road.wear(a - road.axis * 12.) == 0.);
            } else {
                assert_eq!(a, origin);
            }
            assert_eq!(road.point(1.), b);
            assert_eq!(road.wear(a), 0.);
            assert_eq!(road.wear(b), 0.);
            for m in 10..=(road.length() as usize - 10) {
                let p = road.point(m as f32 / road.length());
                assert!(road.wear(p) >= 0.6, "road {i} at {m}");
            }
        }
    }

    #[test]
    fn road_tiles_include_both_verges_and_leave_the_fold_alone() {
        for road in roads() {
            let side = road.axis.perp();
            for m in (12..road.length() as usize - 12).step_by(71) {
                let p = road.point(m as f32 / road.length());
                assert!(super::super::passage(p) < 0.1);
                for sign in [-1., 1.] {
                    let q = p + side * sign;
                    assert!(road.wear(q) > 0.6);
                    assert_eq!(road.wear(p + side * (sign * 9.)), 0.);
                    let tile = Vec2::splat(128.);
                    let lo = (q / tile).floor() * tile;
                    assert!(road.overlaps(lo, lo + tile));
                    assert!(road.overlaps(q, q + tile));
                    assert!(road.overlaps(q - tile, q));
                }
                let far = p + side * 2000.;
                assert!(!road.overlaps(far, far + Vec2::splat(128.)));
            }
        }
    }
}
