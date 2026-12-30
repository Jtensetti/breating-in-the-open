//! L-02 and ES-15. The rock follows the folded beds beneath the Reach.
//! At the stations the feet of bearers, cargo and vent crews have stripped
//! the growing surface in different places. The trail layer adds the polish.
use super::{Grit, Trail, roads, trails, trails::Traffic};
use crate::brus::{brus, lerp, mjuk};
use crate::kemi::Mark;
use glam::{Vec2, Vec3, Vec4, vec2, vec3, vec4};

// Proportions of slate, salt, cinder and river silt, respectively. Warp
// the divides along the same 3:4 strike as the large folds in deep::strata.
pub(super) fn beds(p: Vec2, chamber: Option<&Trail>) -> Vec4 {
    let a = p.dot(vec2(0.8, 0.6));
    let b = p.dot(vec2(-0.6, 0.8));
    let fault = 46000. * (brus(a / 31000., b / 14600.) - 0.5);
    let south_east = mjuk(-33000., 33000., p.x + p.y + fault);
    let north_east = mjuk(-33000., 33000., p.x - p.y + fault);
    let mut mix = vec4(
        (1. - south_east) * north_east,
        south_east * north_east,
        south_east * (1. - north_east),
        (1. - south_east) * (1. - north_east),
    );
    // The hauled stone is also exposed in the chamber walls. Carry its
    // influence as far as the surrounding rock cut in deep::galleries.
    if let Some(t) = chamber {
        let local = match t.grit {
            Grit::Slate => Vec4::X,
            Grit::Salt => Vec4::Y,
            Grit::Cinder => Vec4::Z,
            Grit::Silt => Vec4::W,
        };
        mix = mix.lerp(local, mjuk(2100., 1130., p.distance(t.path[0])));
    }
    mix
}

fn grit_floor(grit: Grit) -> Mark {
    match grit {
        Grit::Slate | Grit::Silt => Mark::Sten,
        Grit::Salt => Mark::Sand,
        Grit::Cinder => Mark::Aska,
    }
}

// Read the traffic in the marks on the ground beside the modern path.
// Anchor them to the working end of each bend so they stay aligned if the
// inspection, relay or turning yard moves.
fn worksite(t: &Trail, p: Vec2) -> (f32, Vec3) {
    let stop = match t.traffic {
        Traffic::Rescue => 2,
        Traffic::Inspection | Traffic::Freight => 4,
    };
    let axis = (t.path[stop] - t.path[stop - 1]).normalize();
    let delta = p - t.path[stop];
    let x = delta.dot(axis);
    let y = delta.dot(axis.perp());
    match t.traffic {
        // Sheltered exchanges leave two parallel runner marks beside the bay.
        Traffic::Rescue => {
            let tracks = mjuk(2.4, 0.7, ((y.abs() - 8.).abs() - 1.8).abs());
            (tracks * mjuk(12., 6., x.abs()), vec3(154., 171., 180.))
        }
        // Soot settles in a fan beyond the inspector's last foothold.
        Traffic::Inspection => {
            let fan = mjuk(-3., 4., x) * mjuk(24., 11., x);
            let edge = mjuk(1., 0.5, y.abs() / (4. + 0.43 * x.max(0.)));
            (fan * edge, vec3(51., 39., 44.))
        }
        // The outside wheel swings past the end of the polished lane.
        Traffic::Freight => {
            let turn = mjuk(3.2, 0.6, (delta.length() - 9.).abs());
            (turn * mjuk(-7., 1., x), vec3(167., 128., 80.))
        }
    }
}

fn colour(rgb: Vec3) -> u32 {
    let c = rgb.round().as_uvec3();
    (c.x << 16) | (c.y << 8) | c.z
}

/// Shared collision material and packed RGB mineral tint. Height is the
/// actual Underfold floor in metres. Damp seams support moss but do not
/// introduce water, ice or heat without a corresponding simulation volume.
pub fn ground(p: Vec2, h: f32, ny: f32) -> (Mark, u32) {
    if let Some(bed) = super::waters::ground(p, h, ny) {
        return bed;
    }
    let home = mjuk(5700., 8100., p.length());
    let grains = brus(p.x * 0.03, p.y * 0.03);
    let station = trails()
        .iter()
        .position(|t| p.distance_squared(t.path[0]) < 2100. * 2100.);
    let chamber = station.map(|i| &trails()[i]);
    let w = beds(p, chamber);
    // The old cuttings survive under the graded path. Follow the actual
    // ring, fork or broken ribs around each chamber to find exposed veins.
    let exposure = station.map_or(0., |i| {
        let local = p - trails()[i].path[0];
        let relief = super::chamber(i, local);
        mjuk(2100., 1130., local.length()) * (relief / 65.).clamp(-1., 1.)
    });
    let along = p.dot(vec2(0.8, 0.6));
    let across = p.dot(vec2(-0.6, 0.8));
    let seam = brus(along / 104., across / 19. + h / 11.);
    let band = mjuk(0.18, 0.02, (seam - 0.49).abs());
    let low = mjuk(-574., -671., h);
    let sheltered = mjuk(0.76, 0.98, ny);
    // Fissures retain silt. Salt and hot basalt interrupt the fuel bed.
    let damp = 0.46 * w.w + 0.13 * w.x + 0.23 * low + 0.21 * band + 0.23 * grains
        - 0.34 * (w.y + w.z)
        - 0.12 * exposure;
    let mut rock = vec3(65., 82., 116.) * w.x
        + vec3(171., 135., 89.) * w.y
        + vec3(99., 49., 49.) * w.z
        + vec3(58., 92., 88.) * w.w;
    rock *= 0.76 + 0.29 * grains + 0.25 * band + 0.18 * exposure;
    let mut mark = if lerp(grains, damp * sheltered, home) > 0.5 {
        Mark::Moss
    } else if home < 1. && grains <= (1. - home) * 0.5 {
        Mark::Aska
    } else if sheltered * (0.65 + 0.32 * grains + 0.21 * low) * w.y > 0.54 {
        Mark::Sand
    } else if sheltered * (0.67 + 0.26 * band + 0.31 * low) * w.z > 0.61 {
        Mark::Aska
    } else {
        Mark::Sten
    };
    if ny < 0.72 {
        return (Mark::Sten, colour(rock * 0.80));
    }

    // Follow the folded seam where an exposed band carries conductive
    // mineral inclusions. Water drains to the deeper, flatter silt beds.
    // The hauled road and the swept turn have final say over these deposits.
    if home > 0.5 {
        // Keep windblown ash intact on the hot raised rim. At the
        // bottom of a cut the mineral stratum can show through it.
        let exposed = mark == Mark::Sten || exposure < -0.25;
        mark = if exposed && band > 0.82 && (w.x + w.z) > 0.62 && grains < 0.67 {
            Mark::Mineral
        } else if ny < 0.88 {
            Mark::Grus
        } else if w.w > 0.56 && ny > 0.95 && low > 0.36 {
            // Only the deepest hollows (at least half a rib below the
            // grade) can be waterlogged enough to break up the turf.
            if damp > 0.81 && exposure < -0.5 {
                Mark::Lera
            } else if damp > 0.73 && grains > 0.60 {
                Mark::Torv
            } else if damp < 0.62 {
                Mark::Jord
            } else {
                mark
            }
        } else {
            mark
        };
    }

    // Only the worn lanes and turning areas are swept clear. Keep the
    // junction bare so the inspection branch and trunk do not merge.
    let mut wear = 0.12;
    for road in roads() {
        let traffic = road.wear(p);
        if traffic > wear {
            mark = grit_floor(road.grit);
            wear = traffic;
        }
    }
    if let Some(t) = chamber.filter(|t| p.distance_squared(t.path[0]) <= 160. * 160.) {
        let (scour, tint) = worksite(t, p);
        rock = rock.lerp(tint, scour);
        let branch = t.wear(p);
        if p.distance_squared(t.path[0]) < 5. * 5. {
            mark = Mark::Sten;
        } else if (branch > 0.12 && branch >= wear) || scour > 0.35 {
            mark = match t.traffic {
                Traffic::Inspection => Mark::Aska,
                _ => grit_floor(t.grit),
            };
        }
    }
    rock = match mark {
        Mark::Mineral => rock.lerp(vec3(89., 191., 166.), band * 0.82),
        Mark::Grus => rock.lerp(vec3(142., 131., 124.), 0.45),
        Mark::Lera => rock.lerp(vec3(108., 71., 53.), 0.74),
        Mark::Torv => rock.lerp(vec3(66., 51., 39.), 0.75),
        Mark::Jord => rock.lerp(vec3(138., 90., 59.), 0.69),
        Mark::Moss => rock.lerp(vec3(43., 126., 101.), mjuk(0.44, 0.89, damp) * 0.85),
        _ => rock,
    };
    (mark, colour(rock))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn chambers_keep_the_junction_bare_and_traffic_marks_at_the_working_end() {
        for (i, t) in trails().iter().enumerate() {
            assert_eq!(ground(t.path[0], -620., 1.).0, Mark::Sten, "junction {i}");
            let stop = if matches!(t.traffic, Traffic::Rescue) {
                2
            } else {
                4
            };
            let axis = (t.path[stop] - t.path[stop - 1]).normalize();
            let (offset, expected) = match t.traffic {
                Traffic::Rescue => (axis.perp() * 9.8, Mark::Sten),
                Traffic::Inspection => (axis * 8., Mark::Aska),
                Traffic::Freight => (axis * 9., grit_floor(t.grit)),
            };
            let p = t.path[stop] + offset;
            assert!(worksite(t, p).0 > 0.95, "faint evidence at {i}");
            assert_eq!(worksite(t, t.path[stop] + axis * 30.).0, 0.);
            for q in [p, t.path[2]] {
                let (mark, tint) = ground(q, -620., 1.);
                assert_eq!(mark, expected, "station {i}");
                assert!(!mark.brinner());
                assert!(mark.material().is_none());
                assert!((1..=0xff_ffff).contains(&tint));
            }
        }
    }

    #[test]
    fn dry_travel_crosses_other_beds_without_turning_into_a_seep() {
        for road in roads() {
            for t in [0.25, 0.5, 0.75] {
                let p = road.point(t);
                assert!(road.wear(p) > 0.5);
                assert_eq!(ground(p, -710., 1.).0, grit_floor(road.grit));
            }
        }
    }

    #[test]
    fn only_damp_sheltered_beds_support_a_fuel_layer() {
        let off_road = |i: usize| {
            let centre = trails()[i].path[0];
            [vec2(430., 460.), vec2(-260., 450.), vec2(50., -720.)]
                .into_iter()
                .map(|offset| centre + offset)
                .find(|&p| roads().iter().all(|road| road.wear(p) == 0.))
                .unwrap()
        };
        let silt = off_road(3); // Joined Keels
        let salt = off_road(1); // Salt Knife
        let basalt = off_road(2); // Cold Kiln
        assert!(ground(silt, -675., 1.).0.brinner());
        assert_eq!(ground(salt, -675., 1.).0, Mark::Sand);
        assert_eq!(ground(basalt, -675., 1.).0, Mark::Aska);
        for p in [silt, salt, basalt] {
            assert_eq!(ground(p, -675., 0.46).0, Mark::Sten);
        }
    }
}
