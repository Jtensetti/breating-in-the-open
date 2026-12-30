//! W-02 / W-09. The seabed forms a high divide. Beyond it each harbour
//! opens onto a different cross-section of the old coast. All dimensions
//! are metres, prior to the small, inhabited cuts made in grade().
use super::{PORTS, Vec2, YTTRE};
use crate::brus::{brus, lerp, mjuk};
use crate::varld::{UNDER, ytter};

// Two long slopes with a narrow crest underneath the strait. Keep the
// crown within its drowned centre, even where the channel bends. Shallow
// saddles allow crossings towards each port. At a district boundary
// |across| is already >350 m, so the crown itself has no district seams.
fn divide(p: Vec2, radius: f32, across: f32) -> f32 {
    let crest = 1670. + 48. * (brus(p.x * 0.002, p.y * 0.002) - 0.5);
    let offset = radius - crest;
    let pass = across + 220. * (brus(p.x * 0.001, p.y * 0.001) - 0.5);
    let rise = 14. + 42. * mjuk(27., 225., pass.abs());
    rise * mjuk(-195., -16., offset) * mjuk(299., 23., offset)
}

// Distance outward from the port to the low line. x is measured clockwise
// from the *outer workplace*, not the port. Every bend thus passes through
// the address directly under the destination in the Reach.
fn bend(i: usize, x: f32) -> f32 {
    match i {
        0 => 78. * (x / 185.).sin(),
        1 => 54. * mjuk(0., 332., x.abs()),
        2 => 118. * mjuk(0., 445., -x),
        3 => -0.15 * x,
        4 => 70. * (x / 94.).sin() - 0.07 * x,
        5 => 0.14 * x + 24. * (x / 83.).sin(),
        6 => -95. * mjuk(0., 480., x),
        7 => 38. * (x / 140.).sin(),
        8 => 97. * mjuk(0., 295., x.abs()),
        9 => -65. * (x / 235.).sin(),
        10 => 42. * (x / 118.).sin() + 0.08 * x,
        _ => -0.12 * x - 70. * mjuk(0., 501., -x),
    }
}

// Cross sections run along both sides of the low line. The paired ramps
// out of each basin are part of the rock, so there is no separate path
// mesh or collision surface. Atlas 3799, 3803 and 3816-18.
fn section(i: usize, x: f32, side: f32) -> f32 {
    let d = side.abs();
    let bank = |offset: f32, width: f32| mjuk(width, 0., (side - offset).abs());
    let channel = |bed: f32, rim: f32| mjuk(rim, bed, d);
    match i {
        // Rimewake. Low ice floor flanked by staggered whale ribs.
        0 => {
            -29. * channel(90., 191.)
                + 41. * bank(226., 121.) * mjuk(0.1, 0.9, (x / 68.).cos().abs())
                + 32. * bank(-165., 76.)
        }
        // Peat shelf. A second, higher hollow drains into the first.
        1 => {
            -22. * channel(70., 145.) - 13. * bank(243., 155.)
                + 18. * bank(165., 84.) * mjuk(38., 143., (x + 265.).abs())
        }
        // Parallel knife edges divided by a deep sound.
        2 => 50. * bank(111., 80.) + 31. * bank(-95., 73.) - 56. * channel(27., 109.),
        // Buried Oar. A broad salt floor with just one upturned lip.
        3 => -17. * channel(156., 312.) + 29. * bank(-262., 138.),
        // The Small Door. Two alternating buttresses pinch the floor.
        4 => {
            let neck = mjuk(187., 0., (x - 232.).abs());
            let half = 80. - 62. * neck;
            -57. * channel(half, half + 95.)
                + 53. * bank(half + 97., 96.)
                + 38. * bank(-half - 87., 84.)
        }
        // Glaze Run. A high side fissure joins the main crack.
        5 => -69. * channel(21., 105.) - 37. * bank(72. + 180. * mjuk(138., 592., x), 62.),
        // The mill stands inside the open side of a tilted scarp.
        6 => 52. * mjuk(-245., -131., side) - 78. * mjuk(-123., -23., side),
        // Inkwell. Shallow stepped strand, with a higher dry terrace.
        7 => -16. * channel(105., 154.) + 20. * mjuk(145., 211., side),
        // Long Cellar. Eroded side of the outer ledge.
        8 => {
            -35. * channel(45., 194.) + 32. * bank(191., 110.)
                - 20. * bank(191., 152.) * mjuk(173., 29., (x + 405.).abs())
        }
        // Deep Jury. A sunken oval, broken rim and two opposite exits.
        9 => {
            let r = (side * side + (0.66 * (x - 280.)).powi(2)).sqrt();
            -71. * mjuk(329., 112., r) + 39. * mjuk(116., 0., (r - 334.).abs()) * mjuk(37., 143., d)
        }
        // Wax Galleries. Parallel ribs interrupted at different points.
        10 => {
            -43. * channel(26., 114.)
                + 41. * bank(108., 71.) * mjuk(12., 88., (x + 298.).abs())
                + 27. * bank(-133., 91.) * mjuk(0., 92., (x + 93.).abs())
                + 28. * bank(284., 78.)
        }
        // Blue Orchard. Glacial steps descend towards the tarn.
        _ => {
            -28. * channel(188., 275.) - 39. * channel(66., 124.)
                + 39. * bank(290., 101.) * mjuk(203., 439., -x)
        }
    }
}

pub(super) fn floor(p: Vec2, original: f32) -> f32 {
    let r = p.length();
    if !(1450.0..3720.0).contains(&r) {
        return original;
    }
    let i = ytter::bygd(p);
    let port = YTTRE[i];
    let out = port.mitt.normalize();
    let across = p.dot(out.perp());
    let h = if r < 2000. {
        original + divide(p, r, across)
    } else {
        original
    };

    // Fade before the Voronoi split (sin 15° > .25). No independently
    // generated walls at chunk edges. Keep all harbour addresses in old rock.
    let width = mjuk(0.25, 0.17, across.abs() / r);
    let along = (p - port.mitt).dot(out);
    if width == 0. {
        return h;
    }
    if along < -110. {
        // Above the six existing yards the original mirrored approach,
        // relief, beds and trails must remain bit-for-bit unchanged.
        if PORTS.contains(&i) {
            return h;
        }
        let q = p - port.mal(0);
        let x = q.dot(out.perp());
        let y = q.dot(out);
        let cut = |w: f32, l: f32| mjuk(1., 0., (x / w).powi(2) + (y / l).powi(2));
        let relief = match i {
            3 => -11. * cut(459., 302.),
            4 => -55. * cut(233., 485.),
            5 => -42. * cut(401., 117.),
            9 => 30. * cut(381., 244.),
            10 => -63. * cut(175., 299.),
            _ => -31. * cut(349., 303.),
        };
        return h + relief * width * mjuk(-110., -260., along);
    }

    // Workings extend furthest seaward in the Green Lid.
    let start = if i == 1 { 310. } else { 145. };
    let extent = width * mjuk(start, start + 120., along) * mjuk(3720., 3520., r);
    if extent == 0. {
        return h;
    }
    let q = p - port.mal(1);
    let x = q.dot(out.perp());
    let side = q.dot(out) - bend(i, x);
    // Keep the large inverted profile but damp abrupt surface cliffs in
    // the worn floor. Both mouths open out to the surrounding rock.
    let floor = lerp(h, UNDER, 0.94 * mjuk(175., 18., side.abs()));
    lerp(h, floor + section(i, x, side), extent)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        varld::{Varld, ar_under, hojd_under, under_base},
        vec2,
    };

    // Follow the worn floor from the middle towards the two neighbouring
    // coves. x is clockwise distance from the quay, not the workplace.
    fn bed(i: usize, x: f32, side: f32) -> Vec2 {
        let o = YTTRE[i];
        let out = o.mitt.normalize();
        let delta = x - (o.mal(1) - o.mitt).dot(out.perp());
        o.mal(1) + out.perp() * delta + out * (bend(i, delta) + side)
    }

    #[test]
    fn both_exits_from_each_basin_are_connected_on_walkable_ground() {
        use crate::{
            instans::Rum,
            kropp::{MANNISKA, Omgivning},
            vec3,
        };
        let world = Varld::ny();
        let env = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 0.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let mut obstacles = vec![];
        for (i, o) in YTTRE.iter().enumerate() {
            let mut lowest = 0f32;
            // Thirteen one-metre tracks. A walker may move one track
            // sideways each step. Inflate the radius by half the longest
            // diagonal so that blockers between samples count too.
            let mut reachable = [true; 13];
            for x in -490..=490 {
                let prev = reachable;
                for (j, open) in reachable.iter_mut().enumerate() {
                    let side = j as i32 - 6;
                    let p = bed(i, x as f32, side as f32);
                    let pos = vec3(p.x, world.hojd(p.x, p.y, true), p.y);
                    env.hinder(pos, MANNISKA.r + 1.1, &mut obstacles);
                    *open = prev[j] || prev[j.saturating_sub(1)] || prev[(j + 1).min(12)];
                    *open &= env.normal(pos).y > 0.75
                        && env.vatten(pos) < pos.y
                        && obstacles
                            .iter()
                            .all(|h| h.y1 <= pos.y || h.y0 >= pos.y + MANNISKA.h);
                }
                assert!(reachable.contains(&true), "{} blocked at {x}", o.land);
                let p = bed(i, x as f32, 0.);
                let delta = hojd_under(p.x, p.y) - under_base(p.x, p.y);
                lowest = lowest.min(delta);
            }
            assert!(lowest < -14., "{} {lowest}", o.land);
        }
    }

    #[test]
    fn pinch_can_be_walked_both_ways() {
        // Follow the shoulder around the rock in the middle, with
        // existing growth and collisions enabled in both directions.
        let path: Vec<_> = (-175..=-35)
            .step_by(10)
            .map(|x| vec2(x as f32, 3.))
            .collect();
        super::super::retrace_path(
            "The Small Door",
            &path,
            |q| bed(4, q.x, q.y),
            |p, _| {
                assert_eq!(ytter::bygd(p), 4);
            },
        );
    }

    #[test]
    fn outer_workplaces_overlie_the_floor_and_inner_relief_keeps_its_sign() {
        for (i, o) in YTTRE.iter().enumerate() {
            let outer = o.mal(1);
            let above = (outer - o.mitt).dot(o.mitt.normalize().perp());
            assert!(outer.distance(bed(i, above, 0.)) < 0.01);
            let h = hojd_under(outer.x, outer.y);
            assert!(h < UNDER - 12., "{} {h}", o.land);
            if !PORTS.contains(&i) {
                let p = o.mal(0);
                let delta = hojd_under(p.x, p.y) - under_base(p.x, p.y);
                if i == 9 {
                    assert!(delta > 20.);
                } else {
                    assert!(delta < -10., "{} {delta}", o.land);
                }
            }
        }
    }

    #[test]
    fn undersea_divide_has_a_saddle_and_two_slopes_at_every_port() {
        for o in YTTRE {
            let axis = o.mitt.normalize();
            let centre = axis * 1670.;
            let rise = |p: Vec2| hojd_under(p.x, p.y) - under_base(p.x, p.y);
            assert!(
                (11. ..39.).contains(&rise(centre)),
                "{} {}",
                o.land,
                rise(centre)
            );
            for flank in [-352., 352.] {
                let p = (centre + axis.perp() * flank).normalize() * 1670.;
                assert!(
                    rise(p) > rise(centre) + 10.,
                    "{} {} {}",
                    o.land,
                    rise(p),
                    rise(centre)
                );
            }
            assert_eq!(rise(axis * 1450.), 0.);
            assert!(rise(axis * 1970.) < rise(centre));
        }
    }

    #[test]
    fn shafts_and_workings_stay_in_old_rock() {
        for o in YTTRE {
            for x in (-720..=720).step_by(12) {
                for y in (-720..=720).step_by(12) {
                    let p = o.mitt + vec2(x as f32, y as f32);
                    if p.distance(o.mitt) < 70. || super::super::deep_yard(p).is_some() {
                        assert_eq!(floor(p, UNDER), UNDER, "{} {p}", o.land);
                    }
                }
            }
        }
    }

    #[test]
    fn macro_height_stays_continuous_across_district_seams() {
        for (i, o) in YTTRE.iter().enumerate() {
            let axis = (o.mitt + YTTRE[(i + 1) % 12].mitt).normalize();
            for r in (1430..=3740).step_by(2) {
                let p = axis * r as f32;
                let left = floor(p - axis.perp(), UNDER);
                let right = floor(p + axis.perp(), UNDER);
                assert!(ar_under(left) && ar_under(right));
                assert!((left - right).abs() < 1., "{} {p} {left} {right}", o.land);
            }
        }
    }
}
