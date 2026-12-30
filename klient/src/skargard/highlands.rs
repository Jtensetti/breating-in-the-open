//! At a spoke spacing of up to 31 m a player can be swallowed by a
//! straight chord across a hillside. Refine both sides of each broken
//! edge in the same pass, keeping the cliff and bridge indices unchanged.
use super::{Himmelo, SEGMENT, markfarg};
use karna::kemi::Mark;
use karna::varld::{OAR, o_marktyp, o_normal, o_relief};
use karna::{vec2, vec3};
use std::collections::HashMap;

pub(super) fn refine(o: &mut Himmelo, i: usize, turf: usize) -> usize {
    let rim = 1 + (super::base_rings(OAR[i].3, false) as i32 - 1) * SEGMENT as i32;
    let outer = rim..rim + SEGMENT as i32;
    // Small springs sit against much steeper flanks than the wide
    // valleys on the Downs and the Loom. Resolve those banks locally.
    let small = OAR[i].3 < 150.;
    let min_edge = if small { 0.125_f32 } else { 0.5 };
    let tolerance = if small { 0.12 } else { 0.18 };
    let quarter_sample_squared = if small { 0.25 } else { 4. };
    let tail = o.ix.split_off(turf);
    let mut buffer = Vec::new();
    let mut finished = Vec::with_capacity(turf * 2);
    let mut edges = HashMap::new();
    let paved = |p: karna::Vec3| o_marktyp(i, vec2(p.x, p.z)) == Mark::Sten;
    let mut stone = o.p.iter().copied().map(paved).collect::<Vec<_>>();
    // Four halvings take a 30 m segment below two metres. Small
    // foundations can require further cuts to meet the hillside.
    let passes = if small { 12 } else { 7 };
    for _ in 0..passes {
        edges.clear();
        buffer.clear();
        std::mem::swap(&mut o.ix, &mut buffer);
        for triangle in buffer.chunks_exact(3) {
            let v = [triangle[0], triangle[1], triangle[2]];
            let mut bisect = |k: usize| {
                let (a, b) = (v[k], v[(k + 1) % 3]);
                if outer.contains(&a) && outer.contains(&b) {
                    return None;
                }
                let (a, b) = (a.min(b), a.max(b));
                let (p, q) = (o.p[a as usize], o.p[b as usize]);
                let length = (p - q).with_y(0.).length_squared();
                if length <= min_edge * min_edge {
                    return None;
                }
                *edges.entry((a, b)).or_insert_with(|| {
                    let mid = (p + q) * 0.5;
                    let local = vec2(mid.x, mid.z);
                    let h = o_relief(i, local) + 0.03;
                    // Do not interpolate a whole 5 m road away between two
                    // radial spokes, even where the ground is entirely flat.
                    let road = stone[a as usize];
                    let crossing = length > 9.
                        && (road != stone[b as usize]
                            || length > 16. && paved(mid) != road
                            || length > 64.
                                && [0.25, 0.75]
                                    .into_iter()
                                    .any(|t| paved(p.lerp(q, t)) != road));
                    if !crossing
                        && (mid.y - h).abs() <= tolerance
                        && (length <= quarter_sample_squared
                            || [0.25, 0.75].into_iter().all(|t| {
                                let r = p.lerp(q, t);
                                (r.y - o_relief(i, vec2(r.x, r.z)) - 0.03).abs() < tolerance + 0.04
                            }))
                    {
                        return None;
                    }
                    let id = o.p.len() as i32;
                    o.p.push(vec3(mid.x, h, mid.z));
                    o.n.push(o_normal(i, local));
                    let material = o_marktyp(i, local);
                    stone.push(material == Mark::Sten);
                    o.ground.push(material);
                    o.f.push(markfarg(material, o.mitt.x + mid.x, o.mitt.z + mid.z));
                    Some(id)
                })
            };
            let mid = [bisect(0), bisect(1), bisect(2)];
            // Rotate the winding until the bisected edges come first.
            if let [Some(x), Some(y), Some(z)] = mid {
                let [a, b, c] = v;
                o.ix.extend([a, x, z, x, b, y, z, y, c, x, y, z]);
            } else if let Some(k) = (0..3).find(|&j| mid[j].is_some() && mid[(j + 2) % 3].is_none())
            {
                let (a, b, c) = (v[k], v[(k + 1) % 3], v[(k + 2) % 3]);
                let x = mid[k].unwrap();
                if let Some(y) = mid[(k + 1) % 3] {
                    // Keep the shorter diagonal. A long sliver can keep
                    // crossing a house foundation even after seven passes.
                    let len = |j: i32, k: i32| {
                        (o.p[j as usize] - o.p[k as usize])
                            .with_y(0.)
                            .length_squared()
                    };
                    if len(x, c) <= len(a, y) {
                        o.ix.extend([a, x, c, x, b, y, x, y, c]);
                    } else {
                        o.ix.extend([a, x, y, x, b, y, a, y, c]);
                    }
                } else {
                    o.ix.extend([a, x, c, x, b, c]);
                }
            } else {
                // Splits depend on the edge alone. A later pass on a
                // neighbour can never require a new vertex here.
                finished.extend(v);
            }
        }
        if o.ix.is_empty() {
            break;
        }
    }
    finished.append(&mut o.ix);
    let end = finished.len();
    finished.extend(tail);
    o.ix = finished;
    end
}

#[test]
fn large_island_terrain_tracks_the_footing() {
    use super::{Order, RUTA, bygg, form};
    for (i, budget) in [(177, 32_000), (179, 100_000)] {
        let (x, z, y, r) = OAR[i];
        let rings = super::base_rings(r, false);
        let cliff = form(i, false).ix[3 * SEGMENT * (2 * rings - 1)..][..3].to_vec();
        let tile = (false, (x / RUTA).floor() as i32, (z / RUTA).floor() as i32);
        let mesh = bygg(Order {
            nyckel: tile,
            lod: 1,
        })
        .into_iter()
        .find(|m| m.mitt == vec3(x, y, z))
        .unwrap();
        assert_eq!(mesh.p.len(), mesh.f.len());
        assert_eq!(mesh.p.len(), mesh.n.len());
        assert!(mesh.grass_range > r && !mesh.gras.is_empty());
        let mut worst = 0_f32;
        let mut road = 0_f32;
        let mut triangles = 0;
        let mut edge_count = HashMap::<_, usize>::new();
        for tri in mesh.ix.chunks_exact(3).take_while(|t| *t != cliff) {
            let [a, b, c] = [0, 1, 2].map(|j| mesh.p[tri[j] as usize]);
            assert!((b - a).cross(c - a).y < 0.);
            for (u, v) in [(tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])] {
                *edge_count.entry((u.min(v), u.max(v))).or_default() += 1;
            }
            let p = (a + b + c) / 3.;
            let q = vec2(p.x, p.z);
            let error = (p.y - 0.03 - o_relief(i, q)).abs();
            worst = worst.max(error);
            if o_marktyp(i, q) == Mark::Sten {
                road = road.max(error);
            }
            triangles += 1;
        }
        eprintln!(
            "island {i}: {triangles} turf triangles, worst centroid error {worst:.2} m, stone {road:.2} m"
        );
        // Only the unbroken 64-edge cliff rim can occur once.
        assert_eq!(edge_count.values().filter(|&&c| c == 1).count(), SEGMENT);
        assert!(edge_count.values().all(|&c| c <= 2));
        assert!(triangles <= budget && worst < 0.5 && road < 0.25);
    }
}
