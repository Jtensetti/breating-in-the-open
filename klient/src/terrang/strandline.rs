//! Shingle and mineral bands follow the same world coordinates in each tile.
//! Small pieces of sea glass are part of the near ground draw, not actors.
use super::*;

const BEACH: [(u32, u32); 12] = [
    (0x50798a, 0xc0e0ec),
    (0x867758, 0xd7b978),
    (0x1d2933, 0x596073),
    (0xe5847c, 0xffd5bd),
    (0xae532c, 0xec975a),
    (0xc1916c, 0xf6e0a6),
    (0x23212a, 0x564350),
    (0xf9cd89, 0xffedcc),
    (0xac7945, 0xe9c579),
    (0x726952, 0xd9ca99),
    (0x348b86, 0xc0d7c7),
    (0x738794, 0xf0f6f1),
];

pub(super) fn tint(p: Vec2, h: f32, f: &mut [f32; 4]) {
    let Some(a) = strand::at(p) else { return };
    let d = p.distance(a.centre);
    if d > 132. {
        return;
    }
    let i = a.index;
    let (dark, light) = BEACH[i];
    let mut sediment = brus(p.x * 0.16, p.y * 0.16);
    let mut strength = mjuk(3.4, 1.7, h) * mjuk(-5., 0., h);
    if h > 2. && matches!(i, 0 | 2 | 4 | 5 | 6 | 11) {
        let bed = h + 1.4 * brus(p.x * 0.045, p.y * 0.045) + p.x * 0.11;
        sediment = 0.46 * sediment + 0.54 * mjuk(-0.49, 0.12, (bed * 0.78).sin());
        strength = strength.max(mjuk(3., 7., h) * if i == 4 { 0.95 } else { 0.68 });
    }
    let damp = mjuk(0.92, 0.05, h) * 0.20;
    for ((c, l), r) in f[..3].iter_mut().zip(rgb(dark)).zip(rgb(light)) {
        *c = lerp(
            *c,
            lerp(l, r, sediment) * (1. - damp),
            strength * mjuk(132., 103., d),
        );
    }
}

// One small faceted stone per selected two-metre triangle. Stay at least
// one radius from each edge so a seam never clips the raised crown.
pub(super) fn glass(r: &mut Klar, n: usize) {
    let centre = vec2(r.nyckel.1 as f32 + 0.5, r.nyckel.2 as f32 + 0.5) * RUTA;
    if !strand::islands()
        .iter()
        .any(|a| a.centre.distance_squared(centre) < 220. * 220.)
    {
        return;
    }
    for j in 0..n {
        for i in 0..n {
            let k = j * (n + 1) + i;
            let a = r.p[k];
            if !(-0.22..1.35).contains(&a.y) || r.n[k].y < 0.92 {
                continue;
            }
            let p = vec2(a.x, a.z);
            let Some(isle) = strand::at(p).filter(|s| s.beach(p)) else {
                continue;
            };
            let noise = |t: i32| hash(a.x as i32 * 31 + t * 7, a.z as i32 * 71 + t * 17);
            let many = matches!(isle.index, 5 | 10);
            if noise(0) > if many { 0.86 } else { 0.22 } {
                continue;
            }
            let (u, v) = (r.p[k + 1] - a, r.p[k + n + 1] - a);
            let up = v.cross(u).normalize();
            if up.y < 0.9 {
                continue;
            }
            let base = if many {
                [0x3fada1, 0x89c7de, 0xe7833d, 0x2b6477, 0xf3dcad, 0xb74747]
                    [(noise(1) * 6.) as usize % 6]
            } else {
                BEACH[isle.index].0
            };
            let col = rgb(base);
            let c = a + u * (0.19 + 0.21 * noise(2)) + v * (0.19 + 0.18 * noise(3));
            let axis = u.normalize();
            let size = 0.053 + noise(4) * 0.094;
            let first = r.p.len() as i32;
            for l in 0..6 {
                let (s, t) = (l as f32 * std::f32::consts::TAU / 5. + noise(5) * 6.).sin_cos();
                let ray = axis * t + up.cross(axis) * s * 0.71;
                let peak = l == 5;
                r.p.push(
                    c + if peak {
                        up * (size * 0.63)
                    } else {
                        ray * size - up * 0.01
                    },
                );
                r.n.push(if peak { up } else { (up + ray).normalize() });
                let light = if peak { 1.28 } else { 0.9 };
                let [red, g, b] = col.map(|t| (t * light).min(1.));
                r.f.push([red, g, b, 0.]);
                if !peak {
                    r.ix.extend([first + 5, first + (l + 1) % 5, first + l]);
                }
            }
        }
    }
}

#[test]
fn glass_rides_real_shore_triangles_only_in_the_near_mesh() {
    let v = Varld::ny();
    let mut total = 0;
    for a in strand::islands() {
        let p = a.track(-84.);
        let key = (
            false,
            (p.x / RUTA).floor() as i32,
            (p.y / RUTA).floor() as i32,
        );
        for lod in 0..=2 {
            let tile = bygg(Order { nyckel: key, lod }, &v);
            let n = [64, 16, 8][lod as usize];
            let base = (n + 1) * (n + 1) + 8 * (n + 1);
            let extra = tile.p.len() - base;
            assert_eq!(extra % 6, 0);
            assert!(lod == 0 || extra == 0);
            assert_eq!(tile.p.len(), tile.n.len());
            assert_eq!(tile.p.len(), tile.f.len());
            assert!(tile.ix.iter().all(|&i| (i as usize) < tile.p.len()));
            total += extra / 6;
            for c in tile.p[base..].chunks_exact(6) {
                let tip = c[5];
                let d = tip.y - v.hojd(tip.x, tip.z, false);
                assert!(d > 0. && d < 0.13, "loose pebble {d} above {}", a.name);
            }
        }
    }
    assert!(total > 64);
}
