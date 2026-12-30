//! W-01, W-09. Follow the local cargo between existing inter-regional
//! shipments. A relay displays a load without spawning extra consumables.
use super::*;
use Scene::*;

// First workplace, second workplace, supplies that cross to the next
// harbour. Read each pair from the market out to the place of work.
#[rustfmt::skip]
const WORK: [[[Scene; 2]; 3]; 12] = [
    [[Rope, Net],     [Sail, Signal],   [Net, Sail]],    // Hullfast ice boats
    [[Net, Jar],      [Rope, Post],     [Loom, Rope]],   // Fens, peat and wet fibre
    [[Post, Signal],  [Rope, Bell],     [Rope, Cloth]],  // Easting bridge crews
    [[Loom, Cloth],   [Pen, Sail],      [Jar, Cart]],    // Salt Hoof shade and herds
    [[Bake, Bell],    [Stone, Rope],    [Stone, Jar]],   // Cairnfall procession
    [[Glass, Jar],    [Stone, Glass],   [Jar, Forge]],   // Kilnsea glaze
    [[Stone, Forge],  [Net, Jar],       [Forge, Jar]],   // Greasewater soot and ink
    [[Net, Post],     [Rope, Jar],      [Jar, Pen]],     // Ladles well crews
    [[Orchard, Net],  [Cart, Orchard],  [Net, Orchard]], // White Pippin harvest
    [[Post, Bell],    [Sail, Pen],      [Sail, Signal]], // Fenmarket boat court
    [[Glass, Signal], [Jar, Glass],     [Glass, Signal]],// Needle Port beacons
    [[Pen, Rope],     [Post, Sail],     [Rope, Post]],   // Winter Ferry rafts
];

// Old freight stops and the exposed bends vary along each road.
// Fractions are in thousandths along the authored coast curve.
const BENDS: [&[u16]; 12] = [
    &[213, 277, 429, 489, 549, 616, 777],
    &[197, 271, 434, 521, 601, 754, 837, 927],
    &[192, 272, 436, 512, 592, 779],
    &[202, 277, 443, 517, 613, 702, 798, 901],
    &[201, 269, 434, 524, 608, 781],
    &[194, 275, 428, 512, 592, 777],
    &[196, 270, 438, 522, 613, 701, 792, 936],
    &[201, 270, 428, 511, 604, 773],
    &[196, 278, 428, 506, 584, 778],
    &[189, 267, 424, 509, 594, 681, 777, 872, 948],
    &[91, 178, 264, 421, 501, 591, 668, 747, 815],
    &[88, 182, 264, 437, 501, 566, 623, 762, 849, 931],
];

pub(super) fn place(mut stop: impl FnMut(usize, Vec2, Vec2, usize, f32)) {
    let cargo = |scene| LOADS.iter().position(|&s| s == scene).unwrap();
    // The broken Merefolk causeway stays open to swimmers. The nets
    // and the waiting rope face each other from the two dry banks.
    for (i, cues) in [
        &[(0.47, Stone)][..],
        &[(0.18, Net)],
        &[(0.39, Post), (0.823, Signal)],
        &[],
    ]
    .into_iter()
    .enumerate()
    {
        let home = by(i);
        let out = home.normalize();
        let base = FIRST_RELAY + i * 8;
        for (k, &(t, scene)) in cues.iter().enumerate() {
            stop(
                base + k,
                home.lerp(REGION[i].mitt, t),
                out,
                cargo(scene),
                1.,
            );
        }
        let trail = INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y);
        for (k, vertex) in [2, 3, 4, 5, 1].into_iter().enumerate() {
            stop(
                base + 3 + k,
                trail[vertex],
                trail[vertex + 1] - trail[vertex - 1],
                4 * i + [1, 2, 1, 3, 0][k],
                0.96,
            );
        }
    }
    for (i, town) in YTTRE.iter().enumerate() {
        let base = FIRST_RELAY + 32 + i * 32;
        for (k, pair) in WORK[i][..2].iter().enumerate() {
            let d = town.mal(k) - town.mitt;
            // Keep the original shipment near the halfway point. Three
            // bog, pump and tarn slopes lost it to wet or steep ground.
            let sites: &[f32] = match (i, k) {
                (1 | 7 | 11, 1) => &[0.20, 0.40, 0.60, 0.80],
                (10, 0) => &[0.29, 0.79],
                _ if d.length() > 560. => &[0.18, 0.36, 0.77],
                _ => &[0.25, 0.76],
            };
            for (j, &t) in sites.iter().enumerate() {
                let scene = if j == 0 {
                    pair[0]
                } else if j + 1 == sites.len() {
                    pair[1]
                } else if j == 1 {
                    Cart
                } else {
                    Rope
                };
                stop(base + 4 * k + j, town.mitt + t * d, d, cargo(scene), 0.94);
            }
        }
        let [supply, shipment] = WORK[i][2];
        let [local, onward] = WORK[(i + 1) % 12][0];
        for (k, &bearing) in BENDS[i].iter().enumerate() {
            let t = f32::from(bearing) * 0.001;
            let p = coast_road(i, t);
            let scene = match bearing {
                0..=133 => WORK[i][0][1],
                134..=228 => supply,
                229..=360 => shipment,
                361..=462 => Cart,
                463..=540 => Post,
                541..=650 => local,
                651..=725 => onward,
                726..=805 => WORK[(i + 1) % 12][1][0],
                806..=900 => WORK[(i + 1) % 12][1][1],
                _ => Post,
            };
            stop(
                base + 8 + k,
                p,
                coast_road(i, t + 0.001) - p,
                cargo(scene),
                1.,
            );
        }
    }
}

#[test]
fn return_routes_keep_work_or_a_break_in_the_causeway_in_sight() {
    use crate::{
        instans::Rum,
        kropp::{Omgivning, WALK},
    };
    let map = Varld::ny();
    let env = Omgivning {
        varld: &map,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let clues: Vec<_> = map
        .platser
        .values()
        .flatten()
        .filter(|o| {
            (o.sort == Objekt::Waypost && o.id >> 24 == ROAD_ID >> 24)
                || (o.pos.y.abs() < 140.
                    && matches!(o.sort, Objekt::Hydda | Objekt::Smedja | Objekt::Stall))
        })
        .collect();
    // Check both bearings, using only a short forward view of a rig or working roof and
    // the real collision line of sight. Count a break only where the
    // Merefolk causeway actually disappears under water.
    let check = |name: &str, path: &[Vec2], causeway: bool| {
        let mut worst = 0_f32;
        for returning in [false, true] {
            let mut quiet = 0.;
            for k in 1..path.len() {
                let (from, to) = if returning {
                    (path[path.len() - k], path[path.len() - k - 1])
                } else {
                    (path[k - 1], path[k])
                };
                let length = from.distance(to);
                let heading = (to - from).normalize();
                let count = (length / 4.).ceil() as usize;
                for j in 1..=count {
                    let p = from.lerp(to, j as f32 / count as f32);
                    let h = map.hojd(p.x, p.y, false);
                    let eye = vec3(p.x, h.max(0.) + 1.47, p.y);
                    let visible = clues.iter().any(|o| {
                        let d = vec2(o.pos.x, o.pos.z) - p;
                        if d.length_squared() > 35. * 35. || d.dot(heading) < d.length() * 0.72 {
                            return false;
                        }
                        let target = if o.sort == Objekt::Waypost {
                            o.pos + vec3(o.rot.sin() * 0.4, 3.55, -o.rot.cos() * 0.4) * o.s
                        } else {
                            // Stop at the near eave, outside the building's own collision.
                            let side = d.normalize_or_zero() * 2.65;
                            o.pos + vec3(-side.x, 3., -side.y) * o.s
                        };
                        (target.y - eye.y).abs() < d.length() * 0.5 && env.fri_sikt(eye, target)
                    });
                    quiet += length / count as f32;
                    worst = worst.max(quiet);
                    if visible || (causeway && h < 0.) {
                        quiet = 0.;
                    }
                }
            }
        }
        println!("Road view {name} {:.1} metres", worst);
        assert!(worst <= 120. * WALK, "{name} lost sight for {worst} m");
    };
    for (i, r) in REGION.iter().enumerate() {
        let mut lane = if i == 0 {
            foundry::LANE.to_vec()
        } else {
            vec![by(i)]
        };
        lane.push(dungeon(i));
        check(r.namn[0], &lane, false);
        check(r.namn[0], &[by(i), r.mitt], i == 1);
        let out = by(i).normalize();
        check(
            r.namn[0],
            &INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y),
            false,
        );
    }
    for (i, town) in YTTRE.iter().enumerate() {
        let path: Vec<_> = (0..=512).map(|k| coast_road(i, k as f32 / 512.)).collect();
        check(town.ort, &path, false);
        for k in 0..2 {
            check(town.leder[k], &[town.mitt, town.mal(k)], false);
        }
    }
}
