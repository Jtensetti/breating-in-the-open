//! Exercise the real streaming worker against a separate host world. The
//! expected set comes from actor queries, never the client's scatter loop.
use super::*;
use ecology::{Kind, Plant};
use std::collections::BTreeMap;

fn stream(worker: &Fabrik, nyckel: Nyckel, lod: u8) -> Klar {
    worker.order.send(Order { nyckel, lod }).unwrap();
    let tile = worker.klara.recv().unwrap();
    assert_eq!((tile.nyckel, tile.lod), (nyckel, lod));
    tile
}

fn xz(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}

fn origin((_, x, z): Nyckel) -> Vec2 {
    vec2(x as f32, z as f32) * RUTA
}

fn owns(key: Nyckel, p: Vec3) -> bool {
    let q = xz(p) - origin(key);
    q.cmpge(Vec2::ZERO).all() && q.cmplt(Vec2::splat(RUTA)).all()
}

fn layer(p: Vec3) -> usize {
    if ar_under(p.y) {
        2
    } else {
        usize::from(p.y > 150.)
    }
}

fn address(p: Vec3) -> (usize, u32, u32) {
    (layer(p), p.x.to_bits(), p.z.to_bits())
}

fn host_roots(host: &Varld, key: Nyckel) -> Vec<Plant> {
    let mid = origin(key) + Vec2::splat(RUTA * 0.5);
    let mut roots = vec![];
    // A disk enclosing all four corners, clipped back to the half-open
    // square. A Reach query alone must not pick up a tree on the island.
    for y in [10., 350., UNDER] {
        if ar_under(y) != key.0 {
            continue;
        }
        let eye = vec3(mid.x, y, mid.y);
        host.plants_near(eye, RUTA * 0.71, |plant| {
            assert_eq!(layer(plant.pos), layer(eye));
            if owns(key, plant.pos) {
                roots.push(*plant);
            }
        });
    }
    roots
}

// Intersect the actual indexed face, including any material splits. The
// generator can retain a finer grid at junctions, streams and shoulders.
fn drawn_height(tile: &Klar, p: Vec3) -> f32 {
    let step = tile.p[1].x - tile.p[0].x;
    let n = (RUTA / step) as usize;
    assert_eq!(tile.land_indices, n * n * 6);
    let q = (xz(p) - origin(tile.nyckel)) / step;
    let cell = 6 * (q.y as usize * n + q.x as usize);
    for f in tile.ix[cell..cell + 6].chunks_exact(3) {
        let a = tile.p[f[0] as usize];
        let b = tile.p[f[1] as usize] - a;
        let c = tile.p[f[2] as usize] - a;
        let v = xz(p - a);
        let area = xz(b).perp_dot(xz(c));
        let u = v.perp_dot(xz(c)) / area;
        let w = xz(b).perp_dot(v) / area;
        if u >= 0. && w >= 0. && u + w <= 1. {
            return a.y + b.y * u + c.y * w;
        }
    }
    panic!("No ground triangle under {p:?}");
}

fn retained(kind: Kind, lod: u8) -> bool {
    use Kind::*;
    match lod {
        0 => true,
        1 => !matches!(kind, Litter | Needle | Fern | Moss | Heath | Thistle),
        _ => matches!(kind, Oak | Birch | Fir | Pine | Alder | Palm | Snag | Cap),
    }
}

#[test]
fn streamed_roots_match_the_host_across_layers_seams_and_detail_changes() {
    let worker = Fabrik::ny(1);
    let host = Varld::ny();
    // Larkwood, Sky Larch and Larkwood's Roots share a chart address.
    // The west neighbour cuts through the island. The outer stand also
    // exercises the coarser triangle mesh away from the named junction.
    let at = (expanse::reach::SIGHTS[11].1 / RUTA).floor().as_ivec2();
    let mut visible = [[0; 3]; 3];
    let mut moved = false;
    let mut fine = [0; 3];
    for (x, z) in [(at.x - 1, at.y), (at.x, at.y), (at.x - 16, at.y + 16)] {
        for below in [false, true] {
            let key = (below, x, z);
            let host_plants = host_roots(&host, key);
            for lod in [2, 1, 0] {
                let tile = stream(&worker, key, lod);
                for plant in &tile.accents {
                    assert_eq!(lod, 0);
                    assert!(owns(key, plant.pos));
                    assert!(plant.obstacle().is_none() && plant.yield_item().is_none());
                    fine[layer(plant.pos)] += 1;
                }
                let mut drawn = BTreeMap::new();
                for &plant in &tile.vegetation {
                    assert!(owns(key, plant.pos), "Crossed a seam {key:?} {plant:?}");
                    assert!(
                        drawn.insert(address(plant.pos), plant).is_none(),
                        "Duplicate {plant:?}"
                    );
                }
                for &original in &host_plants {
                    if !retained(original.kind, lod) {
                        continue;
                    }
                    let mut expected = original;
                    if layer(original.pos) == 1 {
                        let top = expanse::sky::support(original.pos).unwrap().0;
                        assert_eq!(original.pos.y, top);
                    } else {
                        let y = drawn_height(&tile, original.pos);
                        let dy = (y - original.pos.y).abs();
                        if lod == 0 {
                            assert!(dy < 0.0002, "Unrooted {original:?} at {y}");
                        } else {
                            if dy > 1.5 {
                                continue;
                            }
                            moved |= dy > 0.001;
                            expected.pos.y = y;
                        }
                    }
                    let mut actual = drawn
                        .remove(&address(original.pos))
                        .unwrap_or_else(|| panic!("Missing {expected:?} on {key:?}, detail {lod}"));
                    if lod > 0 && layer(original.pos) != 1 {
                        // Barycentric projection and the b-c formula round in
                        // different orders. Keep the near roots bit-exact.
                        assert!(
                            (actual.pos.y - expected.pos.y).abs() < 0.0002,
                            "Unrooted {actual:?}, expected {expected:?}"
                        );
                        actual.pos.y = expected.pos.y;
                    }
                    assert_eq!(actual, expected, "Tile {key:?}, detail {lod}");
                    visible[lod as usize][layer(original.pos)] += 1;
                }
                assert!(
                    drawn.is_empty(),
                    "Extra plant at {key:?} detail {lod}: {:?}",
                    drawn.first_key_value()
                );
            }
        }
    }
    assert!(visible.iter().flatten().all(|&n| n > 0), "{visible:?}");
    assert!(fine.into_iter().all(|n| n > 0), "{fine:?}");
    assert!(moved, "No coarse-ground reprojection exercised");
}

#[test]
fn home_objects_keep_their_ids_and_transforms_without_double_planting() {
    let host = Varld::ny();
    let worker = Fabrik::ny(1);
    for below in [false, true] {
        let key = (below, -2, 1);
        assert!(host_roots(&host, key).is_empty());
        let mut objects = vec![];
        for z in 0..4 {
            for x in 0..4 {
                objects.extend_from_slice(&host.bit(below, key.1 * 4 + x, key.2 * 4 + z).obj);
            }
        }
        assert!(!objects.is_empty());
        for lod in 0..=2 {
            let tile = stream(&worker, key, lod);
            assert!(tile.vegetation.is_empty());
            let identity = |o: &Obj| (o.id, o.sort, o.pos, o.s, o.rot);
            let expected: Vec<_> = objects
                .iter()
                .filter(|o| lod == 0 || !matches!(o.sort, Objekt::Rush | Objekt::Litter))
                .map(identity)
                .collect();
            assert_eq!(tile.obj.iter().map(identity).collect::<Vec<_>>(), expected);
        }
    }
}
