use super::*;
use karna::varld::towns::all;

// Intersect a street-facing ray with the actual triangles, including
// shutters, display signs, cloth and every other non-solid detail.
fn entrance_open(b: &B, z: f32, eye: f32) -> bool {
    for t in b.nat.p.chunks_exact(3) {
        if t.iter().all(|v| v.z < z - 0.65) || t.iter().all(|v| v.z > z + 2.42) {
            continue;
        }
        let (a, u, v) = (t[0], t[1] - t[0], t[2] - t[0]);
        let det = u.cross(v).z;
        if det.abs() < 0.00001 {
            continue;
        }
        let q = Y * eye - a;
        let s = q.cross(v).z / det;
        let w = u.cross(q).z / det;
        if s >= 0. && w >= 0. && s + w <= 1. {
            let at = a.z + s * u.z + w * v.z;
            if (z - 0.65..=z + 2.42).contains(&at) {
                return false;
            }
        }
    }
    true
}

#[test]
fn streets_have_open_thresholds_and_stable_silhouettes() {
    let mut count = 0;
    let mut total = [0; 3];
    let mut seen = std::collections::BTreeMap::new();
    for h in all().iter().flat_map(|t| &t.buildings) {
        let mut high = [f32::NEG_INFINITY; 3];
        let mut tris = [0; 3];
        for lod in 0..3 {
            let mut b = B::ny();
            draw(&mut b, h, lod as u8);
            let n = &b.nat;
            assert!(!n.tom(), "{h:?} at {lod}");
            assert_eq!(n.p.len(), n.uv.len());
            assert_eq!(n.p.len(), n.n.len());
            assert_eq!(n.p.len(), n.led.len());
            assert_eq!(n.p.len(), n.f.len());
            assert!(n.p.iter().all(|v| v.is_finite()));
            if matches!(h.front(), Front::Terrace | Front::Neon) {
                // Both sides of the lane can carry a projecting sign. Keep
                // the party walls clear and the cylinders of light apart.
                for v in &n.p {
                    assert!(
                        v.x.abs() <= h.hx + 0.051 && v.z <= h.hz + 1.90 && v.z >= -h.hz - 0.4,
                        "outside attached plot {h:?} at {lod}: {v:?}"
                    );
                }
            }
            assert!(n.n.iter().all(|v| v.is_normalized()));
            if lod == 0 && !matches!(h.kind, Use::Ruin | Use::Monument) {
                for y in [0.23, 1.63] {
                    assert!(entrance_open(&b, h.hz, y), "{h:?}, y={y}");
                }
            }
            if lod == 0 && h.kind == Use::Palace {
                for y in [0.23, 1.63] {
                    assert!(
                        entrance_open(&b, h.hz, y + STOREY),
                        "{h:?} on the balcony, y={y}"
                    );
                }
            }
            high[lod] = n.p.iter().map(|v| v.y).fold(f32::NEG_INFINITY, f32::max);
            tris[lod] = n.p.len() / 3;
            total[lod] += tris[lod];
        }
        assert!((high[0] - high[1]).abs() < 0.85, "{h:?} {high:?}");
        assert!((high[0] - high[2]).abs() < 1.25, "{h:?} {high:?}");
        count += 1;
        let (num, cost) = seen.entry(h.kind).or_insert((0, [0usize; 3]));
        *num += 1;
        for i in 0..3 {
            cost[i] += tris[i];
        }
    }
    assert!(count > 0);
    for (k, (n, cost)) in seen {
        eprintln!("{k:?} ({n}) {:?}", cost.map(|v| v / n));
    }
    let mean = total.map(|v| v / count);
    eprintln!("{count} structures, mean triangles {mean:?}");
    assert!(mean[0] < 3200 && mean[1] < 400 && mean[2] < 100);
}
