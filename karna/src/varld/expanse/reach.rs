//! The Reach beyond the home charts. All layers share these XZ addresses.
//! World coordinates and heights are in metres. Only the continental shelf
//! and the long axes of the ranges use kilometres.

mod ground;
pub mod waters;
use crate::brus::{brus, lerp, mjuk};
use crate::varld::HALF_WORLD;
use glam::{Vec2, vec2};
pub use ground::{Bed, climate, ground};

const OPEN_SEA: f32 = -16.;
const OUTER_SEAM: f32 = HALF_WORLD - 1000.;
const SPINE: Vec2 = vec2(-75_000., -195_000.);
const BASIN: Vec2 = vec2(260_000., 65_000.);
const BOWL: Vec2 = vec2(58_000., 236_000.);
const LARKWOOD: Vec2 = vec2(-246_000., -66_000.);

/// W-09, clockwise from the Pale Crossing. The first four are landfalls.
pub const SIGHTS: &[(&str, Vec2)] = &[
    ("Candlewick Reach", vec2(-18_000., -85_000.)),
    ("Pelican's Table", vec2(117_000., 17_000.)),
    ("Ovenbird Harbour", vec2(13_000., 103_000.)),
    ("The Split Quay", vec2(-96_000., -14_000.)),
    ("The Singing Floes", vec2(-5_350., -10_550.)),
    ("The Leeward Sail", vec2(16_150., 6_450.)),
    ("Coal Petrel Rock", vec2(7_350., 18_550.)),
    ("The Lantern Reef", vec2(-15_000., 600.)),
    ("Harp Spine", SPINE),
    ("Copper Basin", BASIN),
    ("The Ember Bowl", BOWL),
    ("Larkwood", LARKWOOD),
    ("The Winter Stair", vec2(95_000., -382_000.)),
    ("The Salt Ledge", vec2(383_650., -99_450.)),
    ("Sootveil", vec2(95_000., 382_000.)),
    ("Wispwater Fen", vec2(-385_450., -98_350.)),
    ("The Cold Anvil", vec2(-350_000., -340_000.)),
    ("The Sunken Crown", vec2(350_000., -340_000.)),
    ("The Cinder Hooks", vec2(350_000., 340_000.)),
    ("The Last Orchard", vec2(-350_000., 340_000.)),
];

// Signed value noise on two rotated grids to break up axis-aligned folds.
fn wave(p: Vec2, period: f32) -> f32 {
    let v = p / period;
    2. * brus(v.x, v.y) - 1.
}

fn turn(p: Vec2) -> Vec2 {
    vec2(0.8 * p.x + 0.6 * p.y, 0.8 * p.y - 0.6 * p.x)
}

/// Positive above the continental shelf. The broad basins and peninsulas
/// are fixed. Smaller folds carve coves and separate the outer skerries.
fn shelf(km: Vec2, inlets: f32, teeth: f32) -> f32 {
    let p = km
        + vec2(22. * wave(km, 48.), 28. * wave(turn(km), 69.))
        + vec2(7. * inlets, 10. * wave(km, 17.));
    let bank = |x, z, w, h| 1. - ((p - vec2(x, z)) / vec2(w, h)).length_squared();
    let north = bank(-62., -232., 166., 146.)
        .max(bank(-290., -312., 97., 65.))
        .max(bank(106., -333., 67., 95.));
    let east = bank(256., -15., 139., 185.)
        .max(bank(333., -250., 70., 125.))
        .max(bank(214., 172., 71., 72.));
    let south = bank(47., 236., 128., 135.)
        .max(bank(254., 325., 143., 51.))
        .max(bank(-98., 282., 102., 83.));
    let west = bank(-240., -12., 146., 163.)
        .max(bank(-315., -140., 100., 67.))
        .max(bank(-304., 242., 75., 144.));
    north.max(east).max(south).max(west)
        + 0.35 * wave(turn(km), 29.)
        + 0.19 * inlets
        + 0.085 * teeth
}

/// Split a fjord, a sand spit, a lava breakwater or a reef into steps
/// leading towards the next coast. Keep a deep channel clear all the way
/// from the home islands up to the beach at the head of each inlet.
fn crossing(p: Vec2, mut h: f32, teeth: f32, surf: f32) -> f32 {
    for (i, &(_, port)) in SIGHTS[..4].iter().enumerate() {
        let outward = port.normalize();
        let along = p.dot(outward);
        let side = p.perp_dot(outward);
        if along < 0. || side.abs() > 15_000. {
            continue;
        }
        let end = along - port.length();
        let width =
            mjuk(15_000., 3_000., side.abs()) * mjuk(12_000., 200., end) * mjuk(0., 5500., along);
        let rough = wave(p, 3500.);
        let arc = ((side - 3500. * rough).abs() - 4900.).abs();
        let crest = mjuk(4100., 0., arc + 950. * teeth);
        let lift = [22., 14., 44., 9.][i];
        let reef = -15. + crest * (16. + lift * (0.28 + 0.72 * teeth)) + 3. * surf;
        // A spur of solid ground behind each quay joins the mainland.
        let spur = mjuk(0., 700., end)
            * mjuk(16_000., 8900., end)
            * mjuk(3900., 800., (side + 850. * rough).abs());
        let cape = 8. + 4. * rough + 1.8 * teeth + 1.3 * surf;
        h = lerp(h, h.max(reef), width);
        h = lerp(h, h.max(cape), spur);
        let bed = -24. + 6. * rough + 1.6 * surf;
        let shoal = 5. + 11. * mjuk(35., 830., end) + 2. * surf;
        let dock = lerp(bed, shoal, mjuk(-295., -38., end));
        let reach = mjuk(2600., 480., side.abs()) * mjuk(4200., 500., end);
        h = lerp(h, dock, reach);
    }
    h
}

/// Shape individual watersheds. Each interval uses a different scale of
/// erosion so walking across a ridge also reveals smaller ribs and gullies.
fn relief(p: Vec2, fold: f32, teeth: f32, surf: f32) -> f32 {
    let a = turn(p);
    let ribs = wave(a, 392.) + 0.24 * surf;
    let stone = wave(p, 32.) + 0.35 * wave(a, 11.);
    let ridge = 1. - (teeth + 0.3 * ribs).abs().min(1.);
    let high = mjuk(-0.55, 0.55, fold);
    let north = 5.
        + high * (28. + 47. * ridge * ridge + 19. * mjuk(0.1, 0.28, ribs))
        + 10. * ribs
        + 6. * surf
        + 3.2 * stone;
    let woodland =
        3. + high * (26. + 11. * teeth + 9. * ribs) + 4.2 * ribs + 2.8 * surf + 1.6 * stone;
    // Wind scours out salt flats between sandstone benches.
    let ledge = fold + 0.36 * teeth + 0.16 * ribs + 0.045 * surf;
    let east = 4.
        + 22. * mjuk(0.21, 0.27, ledge)
        + 23. * mjuk(0.48, 0.57, ledge)
        + 12. * mjuk(0.74, 0.81, ledge)
        + 1.1 * ribs
        + 0.7 * surf
        + 0.3 * stone;
    // Eroded cones with a sunken throat. The fault cuts through their rims.
    let cone = (teeth + 0.24 * ribs + 0.06 * surf).abs();
    let south = 8.
        + high * (9. + 65. * mjuk(0.32, 0.76, cone) - 54. * mjuk(0.77, 0.98, cone))
        + 6. * ribs
        + 3.8 * surf
        + 2.5 * stone;
    // Broad overlaps let ranges run into their neighbouring lowlands.
    let (e, s, vertical) = exposure(p, fold, teeth);
    lerp(lerp(woodland, east, e), lerp(north, south, s), vertical)
}

fn exposure(p: Vec2, fold: f32, teeth: f32) -> (f32, f32, f32) {
    let axis = p / p.length();
    let e = mjuk(-0.24, 0.24, axis.x + 0.14 * fold);
    let s = mjuk(-0.24, 0.24, axis.y + 0.12 * teeth);
    let vertical = mjuk(-0.31, 0.31, axis.y.abs() - axis.x.abs() + 0.19 * fold);
    (e, s, vertical)
}

// Four named formations. Work in a local frame so narrow passes and lips
// do not need a denser continent mesh or any saved sample grids.
fn landmark(p: Vec2, h: f32, teeth: f32, surf: f32) -> f32 {
    let north = p - SPINE;
    if north.length_squared() < 36_000. * 36_000. {
        // The glacial valley has one long high wall and a broken moraine.
        let wall =
            north.y + 0.33 * north.x + 1200. * wave(north, 6800.) + 190. * teeth + 32. * surf;
        let spine = mjuk(4600., 460., wall.abs());
        let pass = mjuk(130., 1900., (north.x - 5400. + 170. * teeth).abs());
        let trough = mjuk(3300., 220., (wall - 5100.).abs());
        let cliff = 15. * mjuk(250., -60., wall - 1140.);
        let ridge = 32. + 35. * pass + cliff + 6. * teeth + 4. * surf;
        let profile = lerp(h, 6. + 2. * surf, trough);
        return lerp(
            h,
            lerp(profile, ridge + 0.39 * h, spine),
            mjuk(36_000., 22_000., north.length()),
        );
    }
    let east = p - BASIN;
    if east.length_squared() < 24_000. * 24_000. {
        let shore = vec2(east.x, 1.47 * east.y).length() + 530. * teeth + 89. * surf;
        let breach = mjuk(230., 1400., (east.y - 0.44 * east.x + 340. * teeth).abs());
        let steps = 18. * mjuk(5280., 5500., shore) + 32. * mjuk(8400., 8580., shore);
        let rim = 4. + 0.85 * surf + breach * steps + 0.5 * teeth;
        return lerp(h, rim, mjuk(21_000., 11_000., shore));
    }
    let south = p - BOWL;
    if south.length_squared() < 14_000. * 14_000. {
        // The viewpoint is on the rim, with its back to a breached vent.
        let vent = south + vec2(0., 2700.);
        let radius = vent.length() + 280. * teeth + 52. * surf;
        let rim = mjuk(1480., 2480., radius) * mjuk(7800., 2950., radius);
        let notch = mjuk(-1500., -2380., vent.y) * mjuk(780., 100., (vent.x + 285. * teeth).abs());
        let cone = -6. + 102. * rim * (1. - 0.75 * notch) + 4. * surf + 6. * teeth;
        return lerp(h, cone, mjuk(9900., 3500., radius));
    }
    let west = p - LARKWOOD;
    if west.length_squared() < 25_000. * 25_000. {
        // Interlocking spurs overlook a narrow wet valley.
        let bed = west.y + 1980. + 670. * wave(west, 3200.) + 170. * teeth + 23. * surf;
        let spur = mjuk(170., 870., bed.abs());
        let hill = 0.5 * h + 18. + 7. * teeth + 2.8 * surf;
        let glen = lerp(-2.2 + surf, hill, spur);
        return lerp(
            h,
            glen,
            mjuk(25_000., 2800., west.length()) * mjuk(5800., 1300., bed.abs()),
        );
    }
    h
}

/// Intersect the actual liquid triangles, including the b-c diagonal used
/// by the bed. The continuous profile still drives drainage and currents.
/// Sampling it directly at a steep lip used to leave a swimmer in midair.
pub fn contact(p: Vec2) -> Option<waters::Sample> {
    let mut s = waters::sample(p)?;
    let lo = (p * 0.5).floor() * 2.;
    if !s.lava && lo != p {
        let corners = [lo, lo + Vec2::X * 2., lo + Vec2::Y * 2., lo + Vec2::splat(2.)];
        let levels = corners.map(|q| waters::sample(q).filter(|v| !v.lava).map_or(0., |v| v.level));
        let d = (p - lo) * 0.5;
        s.level = super::super::Bit::triangle(levels, d.x, d.y);
    }
    Some(s)
}

pub fn height(p: Vec2) -> f32 {
    let dry = dry_height(p);
    waters::carve(p, dry + folds(p, dry))
}

// Open country rolls. Banks, trails, landings and the salt basin keep their level,
// and the channels above keep the datum they were surveyed on.
fn folds(p: Vec2, dry: f32) -> f32 {
    let inland = mjuk(2.5, 16., dry) * mjuk(135., 118., dry);
    if inland <= 0. { return 0.; }
    let apart = |q: Vec2, near: f32, far: f32| mjuk(near * near, far * far, p.distance_squared(q));
    let sights = SIGHTS.iter().map(|s| apart(s.1, 620., 1100.)).fold(1., f32::min);
    let open = inland * sights * apart(BASIN, 4000., 8000.)
        * mjuk(10., 90., super::prospect::trail_distance(p));
    if open <= 0. { return 0.; }
    open * waters::dry_margin(p) * crate::varld::swell::clear_of_towns(p) * crate::varld::swell::at(p)
}

// The Underfold keeps this datum when a new channel cuts the surface.
pub(super) fn dry_height(p: Vec2) -> f32 {
    super::landings::grade(p, super::prospect::shape(p, bedrock(p)))
}

pub(super) fn bedrock(p: Vec2) -> f32 {
    let edge = p.abs().max_element();
    let r = p.length();
    if r <= 5700. || edge >= OUTER_SEAM {
        return OPEN_SEA;
    }
    let a = turn(p);
    let inlets = wave(a, 6200.);
    let teeth = wave(p, 1270.) + 0.37 * wave(a, 830.);
    let surf = wave(p, 124.) + 0.44 * wave(a, 68.);
    let coast = shelf(p * 0.001, inlets, teeth) + 0.035 * surf;
    let bed = -6. - 57. * mjuk(-0.035, -0.61, coast) + 8. * inlets + 4. * teeth;
    let mut h = bed;
    if coast > -0.12 {
        let fold = inlets + 0.41 * wave(p, 2400.);
        h = lerp(bed, relief(p, fold, teeth, surf), mjuk(-0.12, 0.16, coast));
    }
    if r < 140_000. {
        h = crossing(p, h, teeth, surf);
    } else {
        h = landmark(p, h, teeth, surf);
    }
    // Vary the last headlands before fading to a guaranteed sea margin.
    let inset = 4600. * (1. + inlets) * mjuk(384_000., 396_000., edge);
    let weight = mjuk(5700., 6800., r) * mjuk(OUTER_SEAM, 386_000., edge + inset);
    lerp(OPEN_SEA, h, weight).clamp(-92., 135.)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn span(p: Vec2, radius: f32) -> f32 {
        let (mut low, mut high) = (f32::INFINITY, f32::NEG_INFINITY);
        for x in -4..=4 {
            for z in -4..=4 {
                let h = height(p + vec2(x as f32, z as f32) * (radius / 4.));
                low = low.min(h);
                high = high.max(h);
            }
        }
        high - low
    }

    #[test]
    fn old_square_and_outer_boundary_meet_open_sea() {
        for normal in [Vec2::X, -Vec2::X, Vec2::Y, -Vec2::Y] {
            for i in -64..=64 {
                let t = i as f32 / 64.;
                let ray = normal + t * normal.perp();
                assert_eq!(height(ray * 4000.), OPEN_SEA);
                assert_eq!(height(ray * HALF_WORLD), OPEN_SEA);
                assert_eq!(height(ray * OUTER_SEAM), OPEN_SEA);
                assert!((height(ray * (OUTER_SEAM - 1.)) - OPEN_SEA).abs() < 0.001);
                assert!((height(ray.normalize() * 5701.) - OPEN_SEA).abs() < 0.001);
            }
        }
    }

    #[test]
    fn four_sea_lanes_reach_dry_quays() {
        for &(name, port) in &SIGHTS[..4] {
            let outward = port.normalize();
            for metres in (5700..port.length() as usize - 300).step_by(50) {
                for offset in [-200., 0., 200.] {
                    let p = outward * metres as f32 + outward.perp() * offset;
                    assert!(height(p) < -10., "blocked approach to {name} at {p}");
                }
            }
            assert!(height(port - outward * 300.) < -10.);
            assert!(height(port) > 2.);
            assert!(height(port + outward * 500.) > 7.);
        }
    }

    #[test]
    fn land_and_deep_water_in_each_quadrant() {
        for x in [-1., 1.] {
            for z in [-1., 1.] {
                let (mut land, mut deep, mut high) = (0, 0, 0);
                for i in 1..=64 {
                    for j in 1..=64 {
                        let h = height(vec2(x * i as f32, z * j as f32) * 6200.);
                        assert!((-92.0..=135.).contains(&h));
                        land += i32::from(h > 0.);
                        deep += i32::from(h < -35.);
                        high += i32::from(h > 60.);
                    }
                }
                assert!(land > 1600 && deep > 150 && high > 2);
            }
        }
    }

    #[test]
    fn sights_have_walkable_ground_and_local_relief() {
        for &(name, p) in SIGHTS {
            assert!(height(p) > 2., "submerged viewpoint at {name}");
            assert!(span(p, 20.) > 0.15, "flat ground at {name}");
            assert!(span(p, 200.) > 0.9, "no local relief at {name}");
            assert!(span(p, 20_000.) > 32., "no regional relief at {name}");
        }
        assert!(span(BASIN, 2000.) < 4.);
        assert!(span(SPINE, 2000.) > 55.);
        assert!(span(LARKWOOD, 2000.) > 20.);
        assert!(height(BOWL - vec2(0., 2700.)) < 0.);
        assert!(height(BOWL) > 80.);
    }
}
