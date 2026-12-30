//! Old work leaves a footprint outside the road. Sample it in the same frame
//! as the shoreline, including the rig feet and the actual steam outlets.
use super::{
    CANDLEWICK, CART, CUT, HALF_SPAN, OVENBIRD, PELICAN, STANDS, VENTS, local, mjuk, segavst,
};
use crate::kemi::Mark;
use glam::{Vec2, vec2};

type Trace = (Mark, u32, f32);

/// Ground material under the strongest deposit, its sRGB colour and cover.
/// The caller keeps water, cliffs and raised decks above these bed marks.
pub fn wear(p: Vec2) -> Option<Trace> {
    let (port, q) = local(p)?;
    // Local X increases inland. All four yards lie seaward of the passes.
    if q.x > 0. || q.x < -115. {
        return None;
    }
    let trace = match port {
        0 => candlewick(q),
        1 => pelican(q),
        2 => ovenbird(q),
        3 => quay(q),
        _ => return None,
    };
    (trace.2 > 0.).then_some(trace)
}

fn road_distance(q: Vec2, path: &[Vec2]) -> f32 {
    path.windows(2)
        .map(|w| segavst(q, w[0], w[1]))
        .fold(f32::INFINITY, f32::min)
}

// A snow bank has closed around the stranded spars. Three short cuts in
// the bank open onto the sled run. The two cradles at the new cove sit on
// scraped, snow-free ground, above the reach of the old line.
fn candlewick(q: Vec2) -> Trace {
    let mut snow = 0_f32;
    let mut haul = 0_f32;
    for s in STANDS.iter().filter(|s| s.port == 0) {
        let d = q - s.at;
        if s.old {
            snow = snow.max(mjuk(1., 0.48, vec2(d.x / 5.3, d.y / 9.5).length()));
        }
        let x = if s.old {
            CANDLEWICK[3].x
        } else {
            CANDLEWICK[6].x
        };
        let pull = segavst(q, s.at, vec2(x, s.at.y));
        haul = haul.max(mjuk(3.1, 1., pull) * if s.old { mjuk(0., 4., d.x) } else { 1. });
    }
    if haul > snow {
        (Mark::Sten, 0x536d78, haul)
    } else {
        (Mark::Sno, 0xe0f3ff, snow)
    }
}

// Seeds pile up against the six pockets, tapering to a point out towards
// the incoming wind. The narrow end remains loose sand. The thick dry
// wrack can catch fire just like other dry litter.
fn pelican(q: Vec2) -> Trace {
    let mut drag = 0_f32;
    let mut pods = 0_f32;
    for s in STANDS.iter().filter(|s| s.port == 1) {
        if s.old {
            drag = mjuk(3.5, 0.9, segavst(q, s.at, PELICAN[3]));
        } else {
            let d = q - s.at;
            let seaward = -d.x;
            let half = s.size.x + 1.5 - 0.17 * seaward;
            let width = mjuk(half + 1.2, half - 0.8, (d.y + 0.18 * seaward).abs());
            pods = width * mjuk(-1.6, 0.4, seaward) * mjuk(17., 4., seaward);
        }
    }
    if pods > drag {
        (
            if pods >= 0.63 {
                Mark::Ljung
            } else {
                Mark::Sand
            },
            0xe5a535,
            pods,
        )
    } else {
        (Mark::Sand, 0xa1734a, drag)
    }
}

// Both mouths leave mineral crusts, even at the quiet part of a cycle.
// Wheel marks in the ash start by the abandoned axle and stop at the
// upper rack. The far side of the run remains ordinary coast.
fn ovenbird(q: Vec2) -> Trace {
    let mut r = f32::INFINITY;
    for vent in VENTS {
        let d = q - vent;
        r = r.min(vec2(d.x * 1.2, d.y).length());
    }
    let crust = mjuk(6.6, 3.8, r);
    let offset = road_distance(q, &OVENBIRD[3..=8]);
    let mut ash = mjuk(2.5, 0.65, (offset - 1.6).abs());
    for s in STANDS.iter().filter(|s| s.port == 2 && s.old) {
        ash = ash.max(mjuk(3.2, 1., segavst(q, s.at, OVENBIRD[3])));
    }
    if crust >= ash {
        (Mark::Sten, if r < 2.2 { 0x4a3733 } else { 0xe3bc7d }, crust)
    } else {
        (Mark::Aska, 0x544445, ash)
    }
}

// Rope scour links the paired ferrules to their own ends of the crossing.
// Heavy loads went around the inlet. Two ground-down lanes survive the
// whole detour, even where the former grass verge has grown back.
fn quay(q: Vec2) -> Trace {
    let mut scour = 0_f32;
    for s in STANDS.iter().filter(|s| s.port == 3) {
        let foot = CUT + vec2(0., (s.at.y - CUT.y).signum() * HALF_SPAN);
        scour = scour.max(mjuk(3.7, 1.3, segavst(q, s.at, foot)));
    }
    let rut = mjuk(2.7, 0.65, (road_distance(q, CART) - 2.).abs());
    if scour > rut {
        (Mark::Sten, 0x94afa3, scour)
    } else {
        (Mark::Sten, 0x67594b, rut)
    }
}

#[cfg(test)]
mod tests {
    use super::super::{fixtures, gangway, steam, world};
    use super::*;
    use crate::kemi::{El, Falt, paverka_mark};
    use crate::varld::expanse::reach::SIGHTS;
    use glam::vec3;

    #[test]
    fn both_render_vertices_and_physical_cells_intersect_every_work_site() {
        for fixture in fixtures() {
            let at = vec2(fixture.solid.x, fixture.solid.z);
            // The renderer samples even metres. Chemistry samples at the
            // odd metre in the middle of the same two-metre square.
            for offset in [0., 1.] {
                let origin = (at / 2.).floor() * 2. + Vec2::splat(offset);
                let mut marked = 0;
                for x in -2..=2 {
                    for y in -2..=2 {
                        let p = origin + vec2(x as f32, y as f32) * 2.;
                        if let Some((_, _, cover)) = wear(p) {
                            assert!((0.0..=1.0).contains(&cover));
                            if cover >= 0.6 && p.distance(at) < 4.5 {
                                marked += 1;
                            }
                        }
                    }
                }
                assert!(marked >= 2, "lost work marks at {at}, offset {offset}");
            }
        }
        for &(_, p) in SIGHTS {
            assert_eq!(wear(p), None);
        }
    }

    #[test]
    fn stranded_buoys_and_the_new_repair_stands_leave_different_ground() {
        for s in STANDS.iter().filter(|s| s.port == 0) {
            let (material, _, _) = wear(world(0, s.at)).unwrap();
            if s.old {
                assert_eq!(material.material(), Some(El::Kold));
                assert_eq!(wear(world(0, s.at + vec2(5., 0.))).unwrap().0, Mark::Sten);
            } else {
                assert_eq!(material, Mark::Sten);
            }
        }
    }

    #[test]
    fn wind_piles_tinder_against_the_front_of_the_sail() {
        let sail = STANDS.iter().find(|s| s.port == 1 && !s.old).unwrap();
        let sand = |offset: Vec2| wear(world(1, sail.at + offset));
        let near = sand(vec2(-2., 0.)).unwrap();
        assert!(matches!(
            paverka_mark(near.0, None, El::Eld),
            Some(Some((Falt::Eld, _)))
        ));
        let tip = sand(vec2(-12., -2.)).unwrap();
        assert!(tip.2 < near.2 && !tip.0.brinner());
        assert_eq!(sand(vec2(-12., 3.)), None);
        assert_eq!(sand(vec2(3., 0.)), None);
    }

    #[test]
    fn the_dry_crust_survives_the_quiet_phase_and_the_channel_stays_open() {
        let p = world(2, OVENBIRD[7]);
        let at = vec3(p.x, 6., p.y);
        assert!(steam(at, 28.).next().is_none());
        for time in [10., 40.] {
            let (vent, _) = steam(at, time).next().unwrap();
            let q = vec2(vent.x, vent.z);
            assert_eq!(wear(q).unwrap().0, Mark::Sten);
            assert_ne!(wear(q).unwrap().1, wear(q + vec2(0., 3.)).unwrap().1);
        }
        let deck = gangway();
        assert_eq!(wear(vec2(deck.x, deck.z)), None);
        for sign in [-1., 1.] {
            let foot = world(3, CUT + vec2(0., sign * deck.hx));
            assert_eq!(wear(foot).unwrap().0, Mark::Sten);
        }
    }
}
