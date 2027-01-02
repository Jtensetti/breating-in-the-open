//! Cliffs use the same brush and world-space grain as the meadow. The wall
//! starts at the actual turf indices, so the lip is continuous even in shadow.
use super::{Himmelo, SEGMENT, radial};
use crate::bygg::rgb;
use karna::brus::{brus, hash};
use karna::kemi::Mark;
use karna::varld::{KLIPPA, OAR, klippdjup, cliff_radius, o_marktyp};
use karna::{Vec3, vec2};

fn paint(hex: u32) -> Vec3 {
    Vec3::from_array(rgb(hex))
}

fn vertex(o: &mut Himmelo, p: Vec3, n: Vec3, c: Vec3) -> i32 {
    let i = o.p.len() as i32;
    o.p.push(p);
    o.n.push(n);
    o.f.push(c.min(Vec3::ONE).extend(0.).to_array());
    i
}

// Limestone in the orchard, streaks of iron over the ash coast, glacial
// blue on the northern route. Sheltered patches retain their meadow fringe.
fn colours(ground: Mark, i: usize) -> [Vec3; 5] {
    // Sunlit break, shadow, deep rock, root, tip.
    match ground {
        Mark::Sno => [0xe3eff2, 0x85a4ba, 0x405278, 0x75b4cc, 0xe9ffff],
        Mark::Aska => [0xbd7958, 0x76505b, 0x3e354e, 0x6a3b33, 0xd98036],
        Mark::Sand => [0xffda92, 0xbe795a, 0x69465b, 0x886532, 0xf3b24a],
        Mark::Moss => [0xc1cfaa, 0x62847e, 0x34465e, 0x2a5953, 0x9ca94e],
        Mark::Sten => [0xdad1c2, 0x867b85, 0x3a3f56, 0x68534a, 0xd6aa52],
        Mark::Ljung => [0xe4c6c1, 0x95727d, 0x454161, 0x614667, 0xdf88a4],
        _ if i % 4 == 1 => [0xf8d6a5, 0x9e766c, 0x50445e, 0x843d2a, 0xff9941],
        _ if i % 4 == 2 => [0xdbd9be, 0x798486, 0x3e505e, 0x355d44, 0xcac73d],
        _ => [0xf2dfb6, 0x9c8375, 0x444661, 0x4c632e, 0xe4b841],
    }
    .map(paint)
}

// Retain each collision breakpoint and the principal vein at both ranges.
const CLOSE: &[usize] = &[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
const FAR: &[usize] = &[1, 3, 5, 7, 9, 11, 12];

pub(super) fn append(o: &mut Himmelo, i: usize, far: bool) {
    let depth = klippdjup(OAR[i].3, i);
    let rim = o.p.len() - SEGMENT;
    let levels = if far { FAR } else { CLOSE };
    let count = levels.len();
    let foot = rim + SEGMENT * (count + 1);
    o.p.reserve(SEGMENT * count + 1);
    o.n.reserve(SEGMENT * count + 1);
    o.f.reserve(SEGMENT * count + 1);
    o.ix.reserve(SEGMENT * (2 * count + 1) * 3);
    let [_, (a, _), (b, _), (c, _), (d, _), (e, _)] = KLIPPA;
    let mut bottom = Vec3::ZERO;
    for j in 0..SEGMENT {
        let v = radial(j);
        let edge = o.p[rim + j];
        let dir = vec2(v.x, v.z);
        let mark = o_marktyp(i, vec2(edge.x, edge.z));
        let [light, shade, slate, root, _] = colours(mark, i);
        bottom += slate;
        // Low-frequency bedding dips round a headland. A separate narrow
        // fracture cuts across the beds rather than tinting a whole column.
        let noise = |scale: f32, k: f32| brus(v.x * scale + i as f32 * 7.1, v.z * scale + k);
        let fold = noise(2.2, 18.);
        let crack = noise(6.7, 43.);
        let fault = (0.50 - crack).max(0.) * 1.65;
        let loam = ((0.52 + 2.3 * fold * fold) / depth).min(a * 0.65);
        let band = a + (b - a) * (0.10 + 0.70 * noise(2.9, 60.));
        let grain = noise(4.3, 29.);
        let face = shade.lerp(light, (0.32 + grain * 0.72) * (1. - fault));
        let base = slate.lerp(shade, 0.14 + fold * 0.55);
        // Turf and creepers hang over the lip in aprons, between bare headlands.
        let apron = karna::brus::mjuk(0.40, 0.62, noise(3.1, 77.));
        let turf = Vec3::from_slice(&o.f[rim + j][..3]);
        // Additional cuts stay on the corresponding straight profile segment.
        // Narrow lips and spalls never form a second landing surface.
        let green = turf.lerp(root, 0.35);
        let rows = [
            (loam * 0.30, 0.10, turf.lerp(root, 0.32)),
            (loam, 0.03, root.lerp(shade, 0.47) * 0.86),
            (loam + 0.012, -0.07, shade.lerp(slate, 0.45)),
            (a, 0., face.lerp(green, apron * 0.9)),
            (band, 0.13, (face.lerp(shade, fold) * 0.91).lerp(green, apron * 0.6)),
            (band + 0.013, 0.08, face.lerp(light, grain)),
            (band + 0.021, -0.09, base * 0.80),
            (b, 0., base.lerp(face, 0.17 + 0.68 * grain)),
            (
                b + (c - b) * (0.12 + fold * 0.74),
                0.17,
                base * (0.77 + crack * 0.4),
            ),
            (c, 0., base.lerp(face, 0.52 * crack)),
            (
                c + (d - c) * (0.09 + grain * 0.79),
                0.13,
                slate.lerp(shade, 0.35 * grain),
            ),
            (d, 0., slate.lerp(base, grain)),
            (e, 0., slate * 0.80),
        ];
        for &k in levels {
            let (t, flake, colour) = rows[k];
            let p = v * (cliff_radius(i, dir, t) + flake * (1. - fault)) - Vec3::Y * (t * depth);
            vertex(o, p, v, colour);
        }
    }
    vertex(
        o,
        -Vec3::Y * depth,
        Vec3::NEG_Y,
        bottom * (0.8 / SEGMENT as f32),
    );
    let idx = |j: usize, k| rim + SEGMENT + (j % SEGMENT) * count + k;
    for j in 0..SEGMENT {
        let mut u = rim + j;
        let mut v = rim + (j + 1) % SEGMENT;
        for k in 0..count {
            let l = idx(j, k);
            let r = idx(j + 1, k);
            let across = o.p[r] - o.p[idx(j + SEGMENT - 1, k)];
            let below = if k + 1 < count { l + 1 } else { foot };
            let n = across.cross(o.p[u] - o.p[below]).normalize_or(radial(j));
            o.n[l] = if k == 0 {
                n.lerp(Vec3::Y, 0.29).normalize()
            } else {
                n
            };
            o.ix.extend([l, v, r, l, u, v].map(|x| x as i32));
            (u, v) = (l, r);
        }
        o.ix.extend([foot, u, v].map(|x| x as i32));
    }
    fringe(o, i, rim, far);
}

// A tapered fold, with a bright outer ridge and a shaded return. Shared
// positions on the reverse keep a paper-thin frond visible on ascent too.
fn fold(o: &mut Himmelo, a: Vec3, b: Vec3, width: Vec3, n: Vec3, dark: Vec3, light: Vec3) {
    let m = a.lerp(b, 0.31);
    let p = vertex(o, a, n, dark);
    let l = vertex(o, m - width, n, dark.lerp(light, 0.28));
    let r = vertex(o, m + width, n, dark.lerp(light, 0.65));
    let t = vertex(o, b, n, light);
    let h = vertex(o, m + n * (0.63 * width.length()), n, light);
    for tri in [[p, l, h], [p, h, r], [l, t, h], [h, t, r]] {
        let [a, b, c] = tri;
        o.ix.extend([a, b, c, a, c, b]);
    }
}

fn fringe(o: &mut Himmelo, i: usize, rim: usize, far: bool) {
    // Cascades grow in small colonies with clear stretches of bare stone.
    // Main drops survive at distance. Only the near mesh carries side leaves.
    for patch in 0..8 {
        let roll = |k| hash(71 * i as i32 + patch, k);
        let j = (patch as usize * 8 + (roll(0) * 7.) as usize) % SEGMENT;
        let edge = o.p[rim + j];
        let v = radial(j);
        let side = Vec3::Y.cross(v);
        let q = vec2(edge.x, edge.z);
        let mark = o_marktyp(i, q);
        let [_, _, _, root, tip] = colours(mark, i);
        let ice = mark == Mark::Sno;
        let dry = matches!(mark, Mark::Aska | Mark::Sand | Mark::Sten);
        let slope = if dry {
            0.16
        } else if ice {
            0.32
        } else {
            0.56
        };
        let length = (1.7 + q.length().min(36.) * slope * roll(1)) * (0.68 + roll(2) * 0.59);
        let spread = (q.length() * 0.047).min(1.37);
        let n = if dry { 2 } else { 3 + (3. * roll(3)) as i32 };
        for s in 0..n {
            let k = 10 + 7 * s;
            let sign = if s % 2 == 0 { 1. } else { -1. };
            // Keep each crown attached to the exact polygon on either side
            // of its origin, including the scalloped outline of larger islands.
            let next = if sign < 0. { j + SEGMENT - 1 } else { j + 1 };
            let from = edge.lerp(o.p[rim + next % SEGMENT], 0.11 * s as f32);
            let h = length * if s == 0 { 1. } else { 0.24 + 0.61 * roll(k) };
            let start = from - v * 0.09;
            let wind = if ice { 0. } else { sign * 0.44 * roll(k + 1) };
            let drop = start + v * (0.43 + 0.28 * roll(k + 2)) - Vec3::Y * h + side * wind;
            let w = spread * (0.19 + 0.34 * roll(k + 3));
            let bright = root.lerp(tip, 0.29 + roll(k + 4) * 0.64);
            fold(o, start, drop, side * w, v, root, bright);
            if far {
                continue;
            }
            // Small swept caps and tips. They remain below ankle height on
            // the walking side and leave trails, buildings and lift clear.
            let top = from + v * 0.19;
            fold(
                o,
                from - v * 0.44,
                top - Vec3::Y * 0.38,
                side * (w * 1.28).min(0.61),
                (v + Vec3::Y).normalize(),
                bright,
                tip,
            );
            if ice {
                continue;
            }
            let leaves = (h * 1.6).clamp(2., 9.) as usize;
            for l in 0..leaves {
                let t = (l as f32 + 0.27) / leaves as f32;
                let ridge = (t / 0.31).min((1. - t) / 0.69);
                let branch = start.lerp(drop, t) + v * (w * ridge * 0.63);
                let dir = if l % 2 == 0 { side } else { -side };
                let leaf = (0.25 + 0.80 * w) * (1. - 0.65 * t);
                let end = branch + (dir * 1.39 - Vec3::Y + v * 0.63) * leaf;
                let accent = if l == 1 && roll(8) > 0.55 {
                    tip
                } else {
                    bright
                };
                fold(
                    o,
                    branch,
                    end,
                    (dir + Vec3::Y) * (0.32 * leaf),
                    v,
                    root,
                    accent,
                );
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::skargard::form;
    use karna::varld::strandradie;

    #[test]
    fn both_distances_hold_the_same_climbable_profile() {
        for (far, levels) in [(true, FAR), (false, CLOSE)] {
            let mut max_triangles = 0;
            let mut max_vertices = 0;
            for (i, &(_, _, _, r)) in OAR.iter().enumerate() {
                let mesh = form(i, far);
                let rings = crate::skargard::base_rings(r, far);
                let turf = 1 + SEGMENT * rings;
                let top = SEGMENT * (2 * rings - 1);
                let foot = turf + SEGMENT * levels.len();
                let depth = klippdjup(r, i);
                let wall = SEGMENT * (2 * levels.len() + 1);
                let triangles = mesh.ix.len() / 3 - top;
                max_triangles = max_triangles.max(triangles);
                max_vertices = max_vertices.max(mesh.p.len() - turf);
                assert_eq!(mesh.p.len(), mesh.n.len());
                assert_eq!(mesh.p.len(), mesh.f.len());
                assert!(mesh.n.iter().all(|n| n.is_normalized()));
                assert!(mesh.ix.iter().all(|&x| (x as usize) < mesh.p.len()));
                assert!(mesh.f.iter().all(|c| c[3] == 0.));
                assert_eq!(mesh.p[foot], -Vec3::Y * depth);
                assert!(mesh.p[foot + 1..].iter().all(|p| p.y < 0.30));
                for j in 0..SEGMENT {
                    let v = radial(j);
                    let dir = vec2(v.x, v.z);
                    let width = strandradie(i, dir);
                    let start = turf + j * levels.len();
                    let column = &mesh.p[start..start + levels.len()];
                    assert!(column.windows(2).all(|p| p[0].y > p[1].y));
                    for &(t, k) in &KLIPPA[1..] {
                        let radius = cliff_radius(i, dir, t);
                        assert!(radius <= width * k + 0.001);
                        let p = v * radius - Vec3::Y * (t * depth);
                        assert!(column.iter().any(|q| p.distance(*q) < 0.001));
                    }
                    for p in column {
                        let y = -p.y / depth;
                        let error = vec2(p.x, p.z).length() - cliff_radius(i, dir, y);
                        assert!(error.abs() <= 0.171, "collision gap on {i} at {p}");
                    }
                }
                for tri in mesh.ix[3 * top..3 * (top + wall)].chunks_exact(3) {
                    let [a, b, c] = [0, 1, 2].map(|j| mesh.p[tri[j] as usize]);
                    let outward = (c - a).cross(b - a);
                    let radial = Vec3::new(a.x + b.x + c.x, 0., a.z + b.z + c.z);
                    if tri[0] == foot as i32 {
                        assert!(outward.y < 0.);
                    } else {
                        assert!(outward.dot(radial) > 0., "inverted wall on island {i}");
                    }
                }
            }
            eprintln!(
                "far={far} max cliffs including foliage: {max_vertices} vertices, {max_triangles} triangles"
            );
            assert!(max_triangles <= if far { 1280 } else { 5300 });
            assert!(max_vertices <= if far { 650 } else { 3100 });
        }
    }
}
