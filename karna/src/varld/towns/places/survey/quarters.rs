//! A pair of deed lists share the same two marked ends. Positive numbers
//! describe houses and negative numbers describe shop floors with flats above.
use super::*;
const TERRACE: u32 = 3_000_000_000;
const NEON: u32 = 3_100_000_000;
const GLASS: u32 = 3_200_000_000;

type Point = (i16, i16);
fn v(p: Point) -> Vec2 {
    vec2(p.0 as f32, p.1 as f32)
}
struct StreetBook {
    kind: u32,
    start: Point,
    end: Point,
    gap: f32,
    sides: [&'static [i8]; 2],
}
const fn street(
    kind: u32,
    start: Point,
    end: Point,
    gap: f32,
    a: &'static [i8],
    b: &'static [i8],
) -> StreetBook {
    StreetBook {
        kind,
        start,
        end,
        gap,
        sides: [a, b],
    }
}

fn plan(id: usize) -> Vec<StreetBook> {
    match id {
        0 => vec![
            street(
                TERRACE,
                (-184, -239),
                (-219, -284),
                4.45,
                &[2, -3, 3, 2, -4, 2],
                &[-3, 2, 4, 3, -2, 1],
            ),
            street(
                TERRACE,
                (-237, -254),
                (-282, -283),
                5.24,
                &[3, -4, -3, 2, 2, -3],
                &[1, 2, -2, 3, 4],
            ),
            street(
                TERRACE,
                (264, -77),
                (315, -104),
                4.08,
                &[-2, 3, 2, 3, 2, 4],
                &[3, 3, -3, -2, 3, -2],
            ),
        ],
        1 => vec![
            street(
                TERRACE,
                (-10, 300),
                (-36, 357),
                4.75,
                &[-3, 2, 3, 2, 4, -3, 1],
                &[2, 3, 4, -3, 3, 2],
            ),
            street(
                TERRACE,
                (13, 304),
                (78, 283),
                5.42,
                &[-3, -4, 3, -2, -4, 3, 2],
                &[3, 2, -4, -3, 3, -3, 2, -3],
            ),
            street(
                TERRACE,
                (68, 319),
                (132, 323),
                4.23,
                &[3, 2, -2, 3, -3, 3, 4],
                &[1, -3, 2, -3, 2, -2, 3],
            ),
            street(
                NEON,
                (111, -215),
                (148, -263),
                4.28,
                &[-4, -3, -5, -4, 3, -2],
                &[-3, -5, -4, -3, -4, -5, -3],
            ),
            street(
                NEON,
                (162, -277),
                (222, -277),
                5.32,
                &[-5, -4, -3, -4, -3, -5],
                &[-4, -2, -3, -5, -4, -3, -4],
            ),
            street(
                NEON,
                (158, -301),
                (147, -350),
                3.97,
                &[-3, -3, 4, -2, -4],
                &[-4, -5, -3, -3, -2],
            ),
        ],
        2 => vec![
            street(
                NEON,
                (286, -29),
                (340, -60),
                4.12,
                &[-2, -3, -4, -3, -5, -4],
                &[-4, -2, -3, -4, -3, -3, -5],
            ),
            street(
                NEON,
                (298, 1),
                (346, 33),
                5.04,
                &[-5, -4, -2, -3, -4, -2],
                &[-3, -3, -5, -4, 2, -4],
            ),
        ],
        3 => vec![
            street(
                TERRACE,
                (-43, -317),
                (-87, -338),
                4.68,
                &[-2, 4, 3, -4, 2],
                &[3, -3, -2, 3, 4],
            ),
            street(
                TERRACE,
                (-126, -377),
                (-180, -351),
                4.04,
                &[1, 2, 3, -2, 4, 3, 2],
                &[-2, 3, 2, -3, -3, 2],
            ),
        ],
        9 => vec![
            street(
                NEON,
                (-44, -142),
                (-34, -216),
                4.81,
                &[-4, -3, -5, -4, -3, -4, -2, -4],
                &[-5, -4, 3, -3, -2, -5, -4, -4],
            ),
            street(
                NEON,
                (-30, -238),
                (44, -279),
                5.47,
                &[-5, -3, -2, -4, -3, -4, -3, -4, -5],
                &[-4, -5, -4, -2, -3, -4, -5, -5],
            ),
            street(
                NEON,
                (-52, -234),
                (-120, -260),
                4.2,
                &[-5, -4, -5, -3, -4, 3, -4, -3],
                &[-3, -3, 4, -3, -3, -5, -3, -4],
            ),
            street(
                NEON,
                (-144, -253),
                (-147, -189),
                3.86,
                &[-4, -3, -4, -5, -2, -3, -4],
                &[-2, -3, -3, -4, -3, -5],
            ),
            street(
                NEON,
                (-163, -172),
                (-106, -138),
                4.36,
                &[-2, -3, 3, -4, -4, -3, -5],
                &[-3, -4, -3, -5, -4, -4, -3],
            ),
            street(
                TERRACE,
                (-111, 37),
                (-148, 91),
                4.57,
                &[-2, -3, 4, 3, 2, -3, 3],
                &[-3, -2, 2, -3, -4, 2, 1],
            ),
            street(
                TERRACE,
                (-156, 109),
                (-113, 139),
                4.97,
                &[-3, -4, -3, 3, 2, 1],
                &[-4, 3, 2, -4, 2],
            ),
        ],
        13 => vec![
            street(
                TERRACE,
                (-155, -34),
                (-207, -49),
                4.52,
                &[2, 3, -2, 3, 2, 1],
                &[3, -2, 3, 2, -2, 3],
            ),
            street(
                TERRACE,
                (-219, -54),
                (-256, -90),
                4.93,
                &[-3, 2, 2, -3, 3],
                &[1, 3, 2, 2, 3, -2],
            ),
        ],
        _ => vec![],
    }
}

fn block(
    g: &mut Ground,
    spaces: &[Space],
    book: &StreetBook,
    base: u32,
    a: Vec2,
    b: Vec2,
) -> Option<Vec<Building>> {
    let axis = (b - a).normalize();
    let mut buildings = Vec::<Building>::new();
    for (side, row) in book.sides.iter().enumerate() {
        let front = axis.perp() * if side == 0 { -1. } else { 1. };
        let seed = base + 1000 * side as u32;
        let width = |n: i8| {
            if n < 0 {
                8.32
            } else if n == 1 {
                6.34
            } else {
                7.84
            }
        };
        let extra = a.distance(b) - row.iter().copied().map(width).sum::<f32>();
        let weight = |i: usize| {
            if row[i] == 1 {
                0.12
            } else {
                0.21 + hash(seed as i32, 11 + i as i32)
            }
        };
        let total = (0..row.len()).map(weight).sum::<f32>();
        assert!(extra >= 0., "{base} short by {extra}");
        let mut along = 0.;
        for (i, &n) in row.iter().enumerate() {
            let seed = seed + 100 * i as u32 + (hash(seed as i32, 71 + i as i32) * 99.) as u32;
            let kind = if n < 0 { Use::Shop } else { Use::House };
            let style = if book.kind == NEON {
                [Style::Cinder, Style::Sail, Style::Vault, Style::Slate]
            } else {
                [Style::Timber, Style::Ochre, Style::Slate, Style::Salt]
            };
            let mut plot = design(kind, style[seed as usize % 4], seed);
            plot.floors = n.unsigned_abs();
            plot.hx = (width(n) + extra * weight(i) / total) * 0.5;
            plot.hz = 5.03 + hash(seed as i32, 6) * 1.3;
            let p = a + axis * (along + plot.hx) - front * (plot.hz + book.gap * 0.5);
            plot.yaw = front.x.atan2(front.y);
            plot.pos = vec3(p.x, 0., p.y);
            along += 2. * plot.hx;
            // The nearest representable centre at the Salt Ledge can be
            // 15 mm from its ideal station. Fit to the actual neighbouring
            // wall in local space so there is no slit of sky between roofs.
            if i > 0 {
                let neighbour = buildings.last()?;
                plot.hx = plot.local(neighbour.pos).x.abs() - neighbour.hx;
            }
            let lot = Space::lot(&plot);
            if spaces.iter().any(|a| a.touches(lot))
                || prospect::crosses_view(p, plot.hx.hypot(plot.hz) + 2.)
            {
                return None;
            }
            g.place(&mut plot)?;
            if plot.rise > 0.4 {
                return None;
            }
            buildings.push(plot);
        }
    }
    Some(buildings)
}

// Each tower has a set-out point and looks at a specific corner of its square.
struct Landmark {
    centre: Point,
    facing: Point,
    size: (f32, f32),
    floors: u8,
}
const fn glass(centre: Point, facing: Point, x: f32, z: f32, floors: u8) -> Landmark {
    Landmark {
        centre,
        facing,
        size: (x, z),
        floors,
    }
}
fn skyline(id: usize) -> Vec<Landmark> {
    match id {
        1 => vec![
            glass((191, -228), (172, -259), 8.1, 10.6, 11),
            glass((224, -235), (211, -255), 7.3, 8.5, 8),
            glass((257, -257), (232, -262), 10.4, 8.2, 3),
        ],
        9 => vec![
            glass((-96, -202), (-66, -215), 9.2, 8.5, 13),
            glass((-72, -177), (-70, -202), 7.3, 8.0, 9),
            glass((8, -173), (-14, -193), 8.3, 8.5, 10),
            glass((17, -210), (-3, -206), 10.4, 9.3, 12),
            glass((55, -230), (42, -249), 8.3, 7.6, 8),
            glass((86, -276), (66, -282), 10.9, 10.4, 4),
            glass((-12, -305), (-22, -284), 10.5, 9.3, 3),
        ],
        _ => vec![],
    }
}

fn landmarks(t: &mut Town, g: &mut Ground, spaces: &mut Vec<Space>, id: usize) {
    for (i, d) in skyline(id).iter().enumerate() {
        let seed = GLASS + id as u32 * 1_000_000 + i as u32 * 103;
        let mut b = design(
            if d.floors > 5 { Use::Tower } else { Use::Hall },
            Style::Vault,
            seed,
        );
        let front = (v(d.facing) - v(d.centre)).normalize();
        let at = t.centre + v(d.centre);
        b.pos = vec3(at.x, 0., at.y);
        b.yaw = front.x.atan2(front.y);
        b.hx = d.size.0;
        b.hz = d.size.1;
        b.floors = d.floors;
        let lot = Space::lot(&b);
        if spaces.iter().any(|a| a.touches(lot))
            || prospect::crosses_view(at, b.hx.hypot(b.hz) + 2.)
        {
            panic!("GLASS overlap {id}:{i}");
        }
        if g.place(&mut b).is_none() {
            panic!("GLASS terrain {id}:{i}");
        }
        spaces.push(lot);
        t.buildings.push(b);
        let stop = xz(b.world(vec3(0., 0., b.hz + 2.35)));
        pave(t, g, t.centre + v(d.facing), stop, 2.1);
    }
}

fn pave(t: &mut Town, g: &mut Ground, a: Vec2, b: Vec2, w: f32) {
    let link = paved_line(g, a, b, w);
    assert_eq!(
        link.len(),
        (a.distance(b) / 2.8).ceil() as usize,
        "{} {:?} {:?}",
        t.name,
        a - t.centre,
        b - t.centre
    );
    t.lanes.extend(link);
}

pub(super) fn extend(t: &mut Town, id: usize, g: &mut Ground, spaces: &mut Vec<Space>) {
    let c = t.centre;
    for (i, book) in plan(id).iter().enumerate() {
        let base = book.kind + id as u32 * 1_000_000 + i as u32 * 10_000;
        let a = c + v(book.start);
        let b = c + v(book.end);
        let plots =
            block(g, spaces, book, base, a, b).unwrap_or_else(|| panic!("no land for {id}:{i}"));
        let axis = (b - a).normalize();
        for plot in &plots {
            let start = xz(plot.world(vec3(0., 0., plot.hz + 0.9)));
            let end = xz(plot.world(vec3(0., 0., plot.hz + 2.35)));
            pave(t, g, start, end, 1.);
        }
        pave(
            t,
            g,
            (a - axis * 4.).round(),
            (b + axis * 4.).round(),
            book.gap * 0.5,
        );
        spaces.extend(plots.iter().map(Space::lot));
        t.buildings.extend(plots);
    }
    landmarks(t, g, spaces, id);
    for link in links(id) {
        for pair in link.windows(2) {
            pave(t, g, c + v(pair[0]), c + v(pair[1]), 1.10);
        }
    }
}

// Public entries, bends across the headlands, and cross streets between blocks.
// At both ports the new quarters have to turn before meeting the old wharf.
fn links(id: usize) -> Vec<&'static [Point]> {
    match id {
        0 => vec![
            &[(-153, -219), (-162, -252), (-182, -236)],
            &[(-221, -287), (-240, -285), (-217, -253), (-234, -252)],
            &[(260, -75), (236, -107), (230, -52)],
        ],
        1 => vec![
            &[(64, 243), (-28, 272), (-8, 296), (9, 305)],
            &[(82, 282), (90, 299), (66, 303), (64, 319)],
            &[(136, 323), (147, 266)],
            &[(158, -153), (153, -172), (109, -212)],
            &[(150, -266), (158, -277), (159, -297)],
            &[
                (150, -266),
                (172, -259),
                (211, -255),
                (232, -262),
                (226, -277),
            ],
        ],
        2 => vec![&[(228, -12), (263, -19), (283, -27), (295, -1)]],
        3 => vec![
            &[(-39, -315), (-3, -234)],
            &[(-91, -340), (-122, -379), (-94, -274)],
        ],
        9 => vec![
            &[(-45, -138), (-95, -135)],
            &[(-33, -220), (-33, -236), (-48, -233)],
            &[(-124, -261), (-144, -257)],
            &[(-137, -185), (-147, -185), (-157, -186), (-166, -174)],
            &[(-103, -136), (-95, -138)],
            &[(-109, 34), (-116, 0)],
            &[(-150, 94), (-159, 107)],
            &[
                (-66, -215),
                (-70, -202),
                (-48, -221),
                (-33, -220),
                (-20, -219),
                (-14, -193),
                (-3, -206),
            ],
            &[
                (-3, -206),
                (-1, -218),
                (42, -249),
                (54, -269),
                (47, -281),
                (66, -282),
            ],
            &[(-22, -284), (-40, -254), (-33, -236)],
        ],
        13 => vec![
            &[(-78, -8), (-75, -19), (-85, -35), (-151, -33)],
            &[(-211, -50), (-216, -51)],
        ],
        _ => vec![],
    }
}

#[test]
fn continuous_party_walls_and_facing_doors() {
    let mut runs = 0;
    let mut joints = 0;
    let mut crowns = [false; 3];
    for (id, t) in crate::varld::towns::all().iter().enumerate() {
        for (i, book) in plan(id).iter().enumerate() {
            let base = book.kind + id as u32 * 1_000_000 + i as u32 * 10_000;
            let a = t.centre + v(book.start);
            let b = t.centre + v(book.end);
            let axis = (b - a).normalize();
            for (side, row) in book.sides.iter().enumerate() {
                let group = base / 1000 + side as u32;
                let lots = t
                    .buildings
                    .iter()
                    .filter(|b| b.seed / 1000 == group)
                    .collect::<Vec<_>>();
                assert_eq!(lots.len(), row.len());
                let front = axis.perp() * if side == 0 { -1. } else { 1. };
                let mut previous = None::<&Building>;
                for (&n, l) in row.iter().zip(lots) {
                    assert_eq!(n.unsigned_abs(), l.floors);
                    assert_eq!(n < 0, l.kind == Use::Shop);
                    let d = xz(l.pos) - a;
                    assert!(Vec2::from_angle(-l.yaw).perp().distance(front) < 1.0e-5);
                    if let Some(p) = previous {
                        let gap = l.local(p.pos).x.abs() - l.hx - p.hx;
                        assert!(
                            gap.abs() < 0.00001,
                            "party wall misses neighbour by {gap} m: {l:?}"
                        );
                    } else {
                        assert!((d.dot(axis) - l.hx).abs() < 0.03);
                    }
                    assert!(
                        (d.dot(front) + l.hz + book.gap * 0.5).abs() < 0.025,
                        "lost street line {l:?}"
                    );
                    assert!(l.rise <= 0.4);
                    previous = Some(l);
                }
                let last = previous.unwrap();
                assert!(((b - xz(last.pos)).dot(axis) - last.hx).abs() < 0.1);
                joints += row.len() - 1;
            }
            runs += 1;
        }
        for b in t.buildings.iter().filter(|b| b.seed >= TERRACE) {
            assert!(b.pos.y + b.floors as f32 * 3.4 + 11.1 < 150.);
            if b.seed >= GLASS && b.kind == Use::Tower {
                crowns[(b.seed % 3) as usize] = true;
                assert!((8..=13).contains(&b.floors));
            }
        }
    }
    assert!(crowns.iter().all(|&b| b));
    assert!(runs >= 20 && joints >= 200);
    println!("{runs} streets, {joints} joined pairs");
}

// No teleport between corners or assistance from the climbing controller.
#[test]
fn walk_the_shopping_streets_and_their_approaches() {
    use crate::{
        instans::Rum,
        kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg},
        varld::towns,
    };
    let world = varld::Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut travel = 0.;
    let mut blocked = vec![];
    for (id, t) in towns::all().iter().enumerate() {
        let mut paths: Vec<Vec<_>> = links(id)
            .iter()
            .map(|l| l.iter().map(|&p| t.centre + v(p)).collect())
            .collect();
        for book in plan(id) {
            let start = t.centre + v(book.start);
            let end = t.centre + v(book.end);
            let tail = (end - start).normalize() * 4.;
            paths.push(vec![(start - tail).round(), (end + tail).round()]);
        }
        for (d, b) in skyline(id)
            .iter()
            .zip(t.buildings.iter().filter(|b| b.seed >= GLASS))
        {
            paths.push(vec![
                t.centre + v(d.facing),
                xz(b.world(vec3(0., 0., b.hz + 2.35))),
            ]);
        }
        for path in paths {
            let start = path[0];
            let h = varld::surface_floor(start.x, start.y);
            let mut body = Kropp {
                pos: vec3(start.x, h, start.y),
                ork: MANNISKA.maxork,
                ..Default::default()
            };
            for &target in path.iter().skip(1).chain(path.iter().rev().skip(1)) {
                let p = xz(body.pos);
                let d = p.distance(target);
                let ticks = ((4. + 2. * d / MANNISKA.ga) / crate::DT).ceil() as usize;
                for _ in 0..ticks {
                    let delta = target - xz(body.pos);
                    if delta.length() < 0.30 {
                        break;
                    }
                    let input = Indata {
                        dir: delta.normalize(),
                        ..Default::default()
                    };
                    steg(&mut body, &MANNISKA, &input, &env, false, crate::DT);
                    assert!(
                        !matches!(body.lage, Lage::Klattra | Lage::Sim),
                        "{} {:?}",
                        t.name,
                        body.pos
                    );
                }
                if target.distance(xz(body.pos)) >= 0.30 {
                    blocked.push((
                        t.name,
                        p - t.centre,
                        target - t.centre,
                        xz(body.pos) - t.centre,
                    ));
                    break;
                }
                travel += d;
            }
        }
    }
    println!("New streets and approaches, {travel:.1} m on foot");
    assert!(blocked.is_empty(), "{blocked:?}");
}
