//! Long profiles of the twelve outer coasts in W-09, in metres. Work in a
//! port's frame before blending districts so a contour can cross a seam.
//! The existing noise supplies erosion along the profiles, not their layout.
use super::{Vec2, YTTRE, cairnfall, lerp, mjuk, vec2};
use crate::varld::wards;

/// The island chain ends at r = 1860. Preserve existing road cuts and
/// approaches where they meet the coastal circuit. The final pass still
/// grades roads, opens each quay and carves the riverbeds through the relief.
pub(super) fn influence(p: Vec2, r: f32, road: f32, yard: f32, i: usize, j: usize) -> f32 {
    let edge = mjuk(1860., 2050., r) * mjuk(3780., 3540., r);
    let margin = edge * mjuk(26., 110., road.min(yard));
    if margin <= 0. {
        return 0.;
    }
    // A ward extends back along a 216 m spur. Neighbouring shoulders
    // must not spill onto either ward as the nearest port switches.
    let wards = wards::all();
    let distance = p.distance(wards[i].centre).min(p.distance(wards[j].centre));
    let mut weight = margin * mjuk(248., 370., distance);
    if i == 4 || j == 4 {
        // Keep the entire hand-cut fracture, broken span and salvage yard.
        let quarry = p - cairnfall::ROAD[0] - vec2(132., 52.);
        weight *= mjuk(260., 370., quarry.abs().max_element());
    }
    weight
}

// Flat or narrow crown, then a shoulder down to the local base level.
fn ridge(offset: f32, crown: f32, foot: f32) -> f32 {
    mjuk(foot, crown, offset.abs())
}

pub(super) fn profile(i: usize, p: Vec2, a: f32, b: f32, old: f32) -> f32 {
    let port = YTTRE[i].mitt;
    let axis = port.normalize();
    // Positive x follows the circuit clockwise, positive z faces open sea.
    let x = (p - port).dot(axis.perp());
    let z = (p - port).dot(axis);
    let drift = (a - 0.5) * 78.;
    let cut = (b - 0.5) * 20.;
    match i {
        0 => {
            // Rimewake. The shelf buckles in two long arcs. A low transverse
            // gap breaks the higher pressure ridge west of White Net.
            let fold = z + 405. - x * x * 0.00052 + drift;
            let gap = ridge(x + 254., 21., 138.);
            let shelf = 25. * mjuk(-146., -56., fold) * mjuk(304., 88., fold);
            let crest = 45. * ridge(fold + cut, 5., 97.) * (1. - 0.89 * gap);
            let floe = 33. * ridge(fold - 670. - 0.23 * x, 47., 174.);
            lerp(old, -5. + shelf + crest + floe + cut, 0.71)
        }
        1 => {
            // Velvet Fens. Two swollen banks of peat flank a narrow,
            // wandering runnel. The hollows widen toward the sea.
            let spine = x - 165. * (z * 0.0058).sin() + drift;
            let bog = 9. * ridge(spine + 158., 37., 205.) + 6. * ridge(spine - 222., 50., 227.);
            let pool = ridge(spine + cut, 20., 77. + 68. * mjuk(-490., 470., z));
            lerp(old, 0.6 + bog - 6. * pool + cut * 0.22, 0.69)
        }
        2 => {
            // Kerrith Sound. A drowned inlet coming from the inner strait
            // narrows between two cliffs and closes beneath the ring road.
            let inlet = x + 215. + 0.22 * (z + 375.) + drift + cut;
            let half = 44. + 88. * mjuk(-180., -730., z);
            let lip = inlet.abs() - half;
            let wall = mjuk(-22., 31., lip) * mjuk(336., 67., lip);
            let head = mjuk(82., -180., z);
            let bluff = 67. + 23. * mjuk(-110., 130., inlet);
            let neck = x + 423. - 0.27 * z + drift;
            let cape = 63. * ridge(neck, 46., 182.) + 31. * ridge(neck + 262., 15., 87.);
            let outer = lerp(old, -8. + cape + cut, mjuk(70., 305., z) * 0.73);
            lerp(outer, -13. + bluff * wall + cut, head * 0.84)
        }
        3 => {
            // Ochre Reach. The former seabed is almost level. Two old
            // beach lines rise only a few metres at the edge of the pan.
            let rim = vec2(x * 0.84, z + 342.).length() + 0.38 * drift;
            let lip = 2.8 * mjuk(317., 387., rim) + 2.5 * mjuk(556., 648., rim);
            lerp(old, 4.1 + lip + 0.12 * a, 0.85)
        }
        4 => {
            // Cairnfall. Two offset mountain chains frame a hanging
            // valley. Their saddles lie on opposite sides of the pass.
            let valley = x - 0.36 * z + 104. * (z * 0.0048).sin() + drift;
            let west =
                ridge(valley + 229. + cut, 4., 221.) * (1. - 0.78 * ridge(z + 342., 15., 146.));
            let east =
                ridge(valley - 323. - cut, 10., 266.) * (1. - 0.66 * ridge(z - 210., 27., 188.));
            let floor = 14. + 17. * mjuk(540., -460., z);
            lerp(old, floor + 78. * west.max(east) + 0.56 * cut, 0.79)
        }
        5 => {
            // Porcelain Hills. Nested terraces of clay surround a basin,
            // breached at the lower end by a curving fracture.
            let bowl = vec2((x - 110.) * 0.76, z + 386.).length() + drift;
            let shelves = 21. * mjuk(148., 211., bowl) + 24. * mjuk(273., 322., bowl)
                - 31. * mjuk(464., 716., bowl);
            let crack = x - 96. + 0.38 * (z + 386.) + drift + cut;
            let breach = 52. * ridge(crack, 9., 67.) * mjuk(-347., -153., z);
            lerp(old, 11. + shelves - breach + cut * 0.75, 0.72)
        }
        6 => {
            // Black Aprons. The sea has eaten through the western rim
            // of a caldera. Ash tables descend toward the outer harbour.
            let radius = vec2(x - 243., (z + 367.) * 1.18).length() + drift;
            let broken = mjuk(-92., 74., x + 0.64 * (z + 367.));
            let wall = 74. * ridge(radius - 318. + cut, 19., 161.) * broken;
            let table = 16. * mjuk(160., 224., radius) + 14. * mjuk(180., 330., z)
                - 19. * mjuk(521., 577., z + 0.21 * x + drift);
            lerp(old, -7. + wall + table + cut * 0.42, 0.76)
        }
        7 => {
            // Thirsting Coast. A recurved spit shields a long shallow
            // lagoon. The shorter offshore bar ends before the inlet.
            let shore = z + 356. - x * x * 0.00074 - 0.14 * x + drift * 0.55;
            let spit = 13. * ridge(shore, 24., 108.);
            let bar = 11. * ridge(shore + 181. + x * 0.18, 12., 73.) * mjuk(326., 109., x);
            let beach = 10. * mjuk(96., 258., shore);
            lerp(old, -6. + spit + bar + beach + cut * 0.14, 0.83)
        }
        8 => {
            // Tern Orchard. Interlocking wooded slopes ease into a broad
            // grassy hollow that curves between them.
            let hollow = x + 141. * ((z - 186.) * 0.005).sin() + drift * 0.41;
            let west = ridge(hollow + 260., 26., 306.) * ridge(z + 295., 30., 765.);
            let east = ridge(hollow - 289., 24., 310.) * ridge(z - 230., 36., 927.);
            lerp(old, 5. + 39. * west + 31. * east + cut * 0.26, 0.76)
        }
        9 => {
            // Low Republic. A branching tideway cuts off long low islands
            // between the inner strait and the open estuary.
            let axis = x - 253. + 81. * (z * 0.007).sin() + drift;
            let fork = 161. * ridge(z + 308., 51., 402.);
            let edge = (axis.abs() - fork).abs();
            let channel = ridge(edge, 20., 79.);
            let levee = 3.6 * ridge(edge - 93., 10., 75.);
            let floodplain = 3.8 + levee + 0.18 * cut - 8.7 * channel;
            lerp(old, floodplain, 0.81)
        }
        10 => {
            // Gannetglass. Tilted reefs break into narrow sea stacks.
            // Two lower joints interrupt the ridge on its way offshore.
            let line = x - 0.46 * z + drift;
            let joint = ridge(z + 344., 29., 80.).max(ridge(z - 328., 36., 121.));
            let spine = 99. * ridge(line + 227. + cut, 13., 109.) * (1. - joint);
            let reef = 46. * ridge(line - 146. - cut, 23., 141.);
            lerp(old, -10. + spine + reef + 0.87 * cut, 0.76)
        }
        11 => {
            // Thawing March. A glacier gouged a broad U-shaped valley.
            // A terminal moraine separates the tarn from the strait.
            let trough = (x - 187. + 0.29 * z + drift).abs();
            let sides = 72. * mjuk(92., 286., trough) * mjuk(610., 350., trough);
            let lake = 18. * ridge(z + 395., 88., 241.) * ridge(trough, 31., 157.);
            let sill = 26. * ridge(z + 595. + drift, 10., 84.);
            lerp(old, 7. + sides + sill - lake + 0.66 * cut, 0.78)
        }
        _ => unreachable!("unknown district"),
    }
}

#[cfg(test)]
mod tests {
    use super::super::{blockout, hojd, ring};
    use super::*;
    use crate::varld::rivers;

    fn point(i: usize, x: f32, z: f32) -> Vec2 {
        let port = YTTRE[i].mitt;
        let axis = port.normalize();
        port + axis.perp() * x + axis * z
    }

    fn level(i: usize, x: f32, z: f32) -> f32 {
        let p = point(i, x, z);
        blockout(p, p.length())
    }

    #[test]
    fn relief_extends_across_all_districts() {
        for (i, port) in YTTRE.iter().enumerate() {
            let mut changed = 0;
            let mut count = 0;
            for x in (-490..=490).step_by(20) {
                for z in (-650..=750).step_by(20) {
                    let p = point(i, x as f32, z as f32);
                    let h = blockout(p, p.length());
                    assert!(h.is_finite() && h < 120., "{p:?} = {h}");
                    count += 1;
                    if (h - hojd(p, p.length())).abs() > 0.75 {
                        changed += 1;
                    }
                }
            }
            eprintln!("{} changed {changed}/{count}", port.land);
            assert!(changed > count / 4, "isolated contours in {}", port.land);
        }
    }

    #[test]
    fn protected_routes_keep_their_grades() {
        let check = |p: Vec2| {
            assert_eq!(blockout(p, p.length()), hojd(p, p.length()), "{p:?}");
        };
        for (i, port) in YTTRE.iter().enumerate() {
            for j in 0..=160 {
                let t = j as f32 / 160.;
                check(ring(i, t).0);
                for target in [port.mal(0), port.mal(1), port.kaj()] {
                    check(port.mitt.lerp(target, t));
                }
                check(port.mal(1).lerp(wards::all()[i].centre, t));
                if i % 3 == 0 {
                    check(port.mitt.lerp(port.mitt.normalize() * 1450., t));
                }
            }
        }
        for river in rivers::all() {
            for pair in river.nodes.windows(2) {
                for j in 0..10 {
                    let p = pair[0].lerp(pair[1], j as f32 / 10.);
                    check(vec2(p.x, p.z));
                }
            }
        }
    }

    #[test]
    fn neighbouring_profiles_blend_along_the_whole_district_seam() {
        for (i, port) in YTTRE.iter().enumerate() {
            let next = YTTRE[(i + 1) % YTTRE.len()].mitt;
            let along = (next - port.mitt).normalize();
            let mid = port.mitt.lerp(next, 0.5);
            let mut worst = 0_f32;
            for step in (-710..=1100).step_by(5) {
                let centre = mid - along.perp() * step as f32;
                let sample = |p: Vec2| blockout(p, p.length());
                let jump = (sample(centre - along * 0.02) - sample(centre + along * 0.02)).abs();
                worst = worst.max(jump);
            }
            eprintln!("{} worst seam {worst}", port.land);
            assert!(worst < 0.25, "abrupt cliff along {}", port.land);
        }
    }

    #[test]
    fn transects_cross_salt_pan_hills_and_mountain_chains() {
        // A broad dry pan, a rolling hollow, then a valley between two
        // ridges, all at the same distance inward from the coastal road.
        let span = |i, start, end| {
            let mut high = f32::NEG_INFINITY;
            let mut low = f32::INFINITY;
            for x in (start..=end).step_by(4) {
                let h = level(i, x as f32, -450.);
                high = high.max(h);
                low = low.min(h);
            }
            high - low
        };
        assert!(span(3, 104, 300) < 1.);
        assert!((11. ..40.).contains(&span(8, -300, 300)));
        let floor = level(4, -100., -450.);
        assert!(level(4, -350., -450.) > floor + 40.);
        assert!(level(4, 300., -450.) > floor + 40.);
    }

    #[test]
    fn coastal_cliffs_sandbars_and_glacial_sill_flank_deep_water() {
        let sound = |x| level(2, x, -450.);
        assert!(sound(-350.) > 40. && sound(-200.) < -5. && sound(-50.) > 45.);
        let spit = |z| level(7, 0., z);
        assert!(spit(-550.) > 2. && spit(-450.) < -1. && spit(-350.) > 4.);
        let valley = |z| level(11, 300., z);
        assert!(valley(-550.) > 4. && valley(-450.) < -2. && valley(-350.) < -2.);
    }
}
