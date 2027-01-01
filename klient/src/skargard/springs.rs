//! A single extra draw for the stream. Rocks, timber and brass share
//! the existing island mesh. No per-frame CPU updates or particle nodes.
use super::{Himmelo, SEGMENT, markfarg};
use crate::bygg::{B, rgb};
use crate::rita::plats;
use godot::classes::{Material, Shader, ShaderMaterial};
use godot::prelude::*;
use karna::brus::hash;
use karna::varld::{OAR, Spring, o_marktyp, o_normal, o_relief};
use karna::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;

#[derive(Default)]
pub(super) struct Run {
    pub p: Vec<Vec3>,
    pub f: Vec<[f32; 4]>,
    pub ix: Vec<i32>,
}

pub(super) fn material() -> Gd<Material> {
    let mut shader = Shader::new_gd();
    shader.set_code(include_str!("spring.gdshader"));
    let mut material = ShaderMaterial::new_gd();
    material.set_shader(&shader);
    material.upcast()
}

// The polar grid is too coarse across the channel. Bisect locally,
// applying the same split rule on either side of every shared edge.
// Keep the original coastline and the cliff indices entirely intact.
struct Banks {
    island: usize,
    spring: Spring,
    rim: i32,
    resolution: f32,
    split: HashMap<(i32, i32), i32>,
}

impl Banks {
    fn triangle(&mut self, o: &mut Himmelo, indices: [i32; 3]) {
        let q = indices.map(|k| {
            let p = o.p[k as usize];
            vec2(p.x, p.z)
        });
        let mut which = None;
        let mut longest = self.resolution.powi(2);
        for k in 0..3 {
            let next = (k + 1) % 3;
            let length = q[k].distance_squared(q[next]);
            if length <= longest {
                continue;
            }
            let edge = |j| j >= self.rim && j < self.rim + SEGMENT as i32;
            if edge(indices[k]) && edge(indices[next]) {
                continue;
            }
            let mid = (q[k] + q[next]) * 0.5;
            // Keep detail along both shorelines, coarsen gradually inland.
            if self.spring.clearance(mid) > 2. + 0.65 * length.sqrt() {
                continue;
            }
            let spacing = self.resolution + (self.spring.bank(mid) - 0.76).max(0.) * 0.62;
            if length > spacing * spacing {
                longest = length;
                which = Some((k, mid));
            }
        }
        let Some((k, mid)) = which else {
            o.ix.extend(indices);
            return;
        };
        let [a, b, c] = [indices[k], indices[(k + 1) % 3], indices[(k + 2) % 3]];
        let m = *self.split.entry((a.min(b), a.max(b))).or_insert_with(|| {
            let id = o.p.len() as i32;
            let i = self.island;
            o.p.push(vec3(mid.x, 0.03 + o_relief(i, mid), mid.y));
            o.n.push(o_normal(i, mid));
            let material = o_marktyp(i, mid);
            o.ground.push(material);
            o.f.push(markfarg(
                material,
                o.mitt.x + mid.x,
                o.mitt.z + mid.y,
            ));
            id
        });
        self.triangle(o, [a, m, c]);
        self.triangle(o, [m, b, c]);
    }
}

// The carpenter won the race. Thin offcuts of Beck’s stone now pave the
// walk from his yard to the wooden bridge, then on to the fire and forge.
// Sample the same hillside at each corner so the stones follow the slope.
fn quarry_walk(b: &mut B) {
    for (from, to, count) in [
        (vec2(5.76, 3.32), vec2(5.63, -5.8), 11),
        (vec2(5.63, -5.8), vec2(7.5, -8.67), 4),
        (vec2(15.68, -8.48), vec2(17.25, -5.6), 4),
        (vec2(17.25, -5.6), vec2(15.51, 0.4), 7),
        (vec2(15.51, 0.4), vec2(16.65, 5.74), 6),
    ] {
        let step = (to - from) / count as f32;
        let across = step.normalize().perp();
        for j in 0..count {
            let q = from + step * (j as f32 + 0.5) + across * (0.08 * (j as f32).sin());
            let w = 0.44 + 0.12 * hash(j, 23);
            let corner = |l: f32, t: f32| {
                let p = q + across * w * l + step * t;
                vec3(p.x, o_relief(23, p) + 0.084, p.y)
            };
            let cap = [
                corner(-1., -0.414),
                corner(1., -0.38),
                corner(0.91, 0.415),
                corner(-0.94, 0.432),
            ];
            b.f([0xd7b690, 0xb99377, 0xe6c79c, 0xc69573][j as usize % 4]);
            b.fyr(cap[0], cap[1], cap[2], cap[3]);
            let skirt = Vec3::Y * 0.158;
            b.f(0x826055);
            for k in 0..4 {
                let (a, c) = (cap[k], cap[(k + 1) % 4]);
                b.fyr(c, a, a - skirt, c - skirt);
            }
            if j % 4 == 0 {
                for n in -1..=1 {
                    let x = 0.2 * n as f32;
                    let mark = |l, t| corner(l, t) + Vec3::Y * 0.014;
                    b.f(0x743c35).fyr(
                        mark(x - 0.04, -0.33),
                        mark(x + 0.04, -0.33),
                        mark(x + 0.04, -0.07),
                        mark(x - 0.04, -0.07),
                    );
                }
            }
        }
    }
}

fn boards(o: &mut Himmelo, i: usize, s: Spring, far: bool) {
    let origin = vec3(s.center.x, s.deck(), s.center.y);
    let span = s.span();
    let mut b = B::ny();
    // Two dark stringers beneath split ash boards. Flush bindings keep
    // both sides open to a wader. The deck collider spans the same box.
    if far {
        b.f(0xa27146)
            .lada(origin - Vec3::Y * 0.09, span, 0.09, 1.05);
    } else {
        for side in [-1., 1.] {
            b.f(0x573b33)
                .lada(origin + vec3(0., -0.13, side * 0.76), span, 0.05, 0.12);
        }
        let count = (span * 5.).ceil() as usize;
        let step = span * 2. / count as f32;
        for k in 0..count {
            let x = (k as f32 + 0.5) * step - span;
            let stain = [0xa96742, 0xba8454, 0xb5774a, 0xc58b50, 0x985e3f][k % 5];
            b.f(stain)
                .lada(origin + vec3(x, -0.04, 0.), step * 0.5 - 0.009, 0.04, 1.05);
        }
        for side in [-1., 1.] {
            b.f(0x65443a)
                .lada(origin + vec3(0., 0.013, side * 0.94), span, 0.013, 0.054);
            for end in [-1., 1.] {
                let v = origin + vec3(end * (span - 0.31), 0.025, side * 0.94);
                b.f(0xd19c52).lada(v, 0.117, 0.012, 0.070);
                b.f(0x463537).lada(v + Vec3::Y * 0.017, 0.025, 0.006, 0.025);
            }
        }
    }
    if i == 23 && !far {
        quarry_walk(&mut b);
    }
    let base = o.p.len() as i32;
    o.p.extend(b.nat.p);
    o.n.extend(b.nat.n);
    o.f.extend(b.nat.f.into_iter().map(|[r, g, b, _]| [r, g, b, 0.]));
    o.ix.extend(base..o.p.len() as i32);
}

// A few low caps among bankside sedges. Their base vertices follow
// the slope independently so their edges cannot hover over the water.
fn pebble(o: &mut Himmelo, i: usize, q: Vec2, r: f32, tint: u32) {
    let c = rgb(tint);
    let apex = o.p.len() as i32;
    o.p.push(vec3(
        q.x,
        o_relief(i, q) + 0.03 + (r * 0.52).min(0.137),
        q.y,
    ));
    o.n.push(o_normal(i, q));
    o.f.push([c[0], c[1], c[2], 0.]);
    for j in 0..6 {
        let angle = q.x + j as f32 * std::f32::consts::TAU / 6.;
        let d = vec2(angle.cos(), angle.sin() * 0.72);
        let edge = q + d * r * (0.78 + 0.39 * hash(apex, j));
        o.p.push(vec3(edge.x, o_relief(i, edge) - 0.07, edge.y));
        o.n.push((o_normal(i, edge) + vec3(d.x, 0., d.y)).normalize());
        o.f.push([c[0] * 0.64, c[1] * 0.64, c[2] * 0.64, 0.]);
        o.ix.extend([apex, apex + 1 + j, apex + 1 + (j + 1) % 6]);
    }
}

// Use the existing wind and character-responsive grass batch. Broad
// gaps at either pool provide a clean approach for a collecting tool.
fn bankside(o: &mut Himmelo, i: usize, s: Spring) {
    let (x, z, _, _) = OAR[i];
    let (leaf, stone, flower) = if z < -860. {
        (0x83989e, 0xd4d3cb, 0.50)
    } else if z > 860. {
        (0xac7948, 0x775d5d, 0.25)
    } else if x < -860. {
        (0x457269, 0x708476, 0.75)
    } else if x > 860. {
        (0xb79c58, 0xb38b6d, 0.25)
    } else {
        (0x4c8472, 0xa69985, 0.50)
    };
    let c = rgb(leaf);
    for j in 0..24 {
        let pick = |k| hash(i as i32 * 23 + j, k);
        let side = if j % 2 == 0 { 1. } else { -1. };
        let base = if j < 12 { -1. } else { 1. };
        // Six uneven shelves per bank. Keep the centre clear for wading.
        let t = base * (0.35 + ((j % 12 / 2) as f32 + 0.12 + 0.77 * pick(2)) * 0.102);
        let line = s.line(t);
        let q = line + Vec2::X * side * (s.width(t) + 0.065 + pick(1) * 0.16);
        let r = 0.20 + pick(4) * 0.235;
        pebble(o, i, q, r, if j % 3 == 0 { 0xc3b69a } else { stone });
        pebble(
            o,
            i,
            q + vec2(-0.15 * side, 0.27 * base),
            r * 0.70,
            0x6e625d,
        );
        pebble(
            o,
            i,
            q + vec2(0.29 * side, -0.22 * base),
            r * 0.52,
            0x9a8d7e,
        );
        if pick(0) < 0.20 {
            continue;
        }
        for k in 0..9 {
            let t = t + 0.078 * (pick(9 + k) - 0.5);
            let u = pick(18 + k);
            let q = s.line(t) + Vec2::X * side * (s.width(t) + 0.12 + u * 0.48);
            let height = 0.77 + pick(35 + k) * 0.84 + 0.39 * u;
            plats(
                &mut o.gras,
                vec3(q.x, o_relief(i, q) + 0.01, q.y),
                pick(42 + k) * 6.28,
                height,
            );
            let shade = 0.84 + 0.32 * pick(50 + k);
            o.gras.extend([
                c[0] * shade,
                c[1] * shade,
                c[2] * shade,
                if k % 3 == 0 { flower } else { 0. },
            ]);
        }
    }
}

fn water(i: usize, s: Spring, far: bool) -> Run {
    let mut run = Run::default();
    let (rows, cols) = if far { (12, 4) } else { (48, 8) };
    for j in 0..=rows {
        let v = j as f32 / rows as f32;
        let t = v * 2. - 1.;
        let level = s.level(t);
        for k in 0..=cols {
            let u = k as f32 / cols as f32;
            let q = s.line(t) + Vec2::X * (2. * u - 1.) * s.width(t);
            let depth = (level - o_relief(i, q)).clamp(0., 1.);
            let a = run.p.len() as i32;
            run.p.push(vec3(q.x, level + 0.044, q.y));
            // The channel coordinate v advances along local Z. Its curved
            // rows already follow the bend. Store dv/dt in the spare alpha
            // byte, scaled for slow currents on long islands.
            let flow = s.current(q).y * 32. / s.length;
            run.f.push([depth, u, v, flow]);
            if j > 0 && k > 0 {
                let b = a - cols - 1;
                if j > 1 {
                    run.ix.extend([b - 1, b, a]);
                }
                if j < rows {
                    run.ix.extend([b - 1, a, a - 1]);
                }
            }
        }
    }
    run
}

/// The pool below the brook on Kite's End, and the two sheets that spill into it.
/// Colours follow vatten.gdshader: depth over 7 m, then the kind of water.
pub(super) fn pool() -> Run {
    use karna::back::{POOL_LEVEL, garden, pool_bank};
    const SPOKES: i32 = 48;
    let mut run = Run::default();
    let mid = vec2(0., 12.2);
    let add = |run: &mut Run, q: Vec2, y: f32, kind: f32| {
        run.p.push(vec3(q.x, y, q.y));
        run.f.push([(y - garden(q)).max(0.02) / 7., kind, 0.5, 0.5]);
    };
    add(&mut run, mid, POOL_LEVEL, 0.28);
    for ring in 1..=4 {
        for j in 0..SPOKES {
            let a = j as f32 * std::f32::consts::TAU / SPOKES as f32;
            let d = vec2(a.cos(), a.sin());
            // The shore lies on a ray from the middle, so one step lands on it.
            let edge = 1. - pool_bank(mid + d);
            add(&mut run, mid + d * (edge + 0.12) * ring as f32 / 4., POOL_LEVEL, 0.28);
            let next = (j + 1) % SPOKES;
            let (a, b) = (1 + (ring - 1) * SPOKES + j, 1 + (ring - 1) * SPOKES + next);
            if ring == 1 { run.ix.extend([0, a, b]); }
            else { run.ix.extend([a - SPOKES, a, b, a - SPOKES, b, b - SPOKES]); }
        }
    }
    for (x, half) in [(-1.9, 0.55), (0.9, 0.8)] {
        let first = run.p.len() as i32;
        for (z, y) in [(8.3, 0.125), (8.62, 0.11), (8.85, -0.03), (9.35, POOL_LEVEL + 0.01)] {
            for s in [-1., 1.] { add(&mut run, vec2(x + s * half, z), y, 0.60); }
        }
        for k in 0..3 { let a = first + k * 2; run.ix.extend([a, a + 1, a + 3, a, a + 3, a + 2]); }
    }
    run
}

pub(super) fn append(o: &mut Himmelo, i: usize, s: Spring, far: bool) -> usize {
    let rings = super::base_rings(OAR[i].3, far);
    let turf = 3 * SEGMENT * (2 * rings - 1);
    let mut banks = Banks {
        island: i,
        spring: s,
        rim: (1 + (rings - 1) * SEGMENT) as i32,
        resolution: if far && i == 177 { 3.65 } else if far { 3.08 } else { 0.9 },
        split: HashMap::new(),
    };
    let original = std::mem::take(&mut o.ix);
    o.ix.reserve(original.len());
    for tri in original[..turf].chunks_exact(3) {
        banks.triangle(o, [tri[0], tri[1], tri[2]]);
    }
    let bank_end = o.ix.len();
    o.ix.extend_from_slice(&original[turf..]);
    boards(o, i, s, far);
    if !far {
        bankside(o, i, s);
    }
    o.spring = Some(water(i, s, far));
    bank_end
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::skargard::form;
    use karna::varld::{island_spring, spring_water};

    #[test]
    fn both_spring_meshes_carry_the_current_and_rest_in_the_end_pools() {
        let mut count = 0;
        for i in 0..OAR.len() {
            let Some(s) = island_spring(i) else { continue };
            count += 1;
            for far in [false, true] {
                let mesh = water(i, s, far);
                let mut head = 0;
                let mut sink = 0;
                let mut moving = 0;
                for (p, &[depth, u, v, flow]) in mesh.p.iter().zip(&mesh.f) {
                    let q = vec2(p.x, p.z);
                    let t = s.along(q);
                    assert!((v * 2. - 1. - t).abs() < 0.00001);
                    assert!(
                        (p.x - s.line(t).x - (u * 2. - 1.) * s.width(v * 2. - 1.)).abs() < 0.0001
                    );
                    assert!((depth - (s.level(t) - o_relief(i, q)).clamp(0., 1.)).abs() < 0.0001);
                    assert!((0.0..=1.0).contains(&flow), "spring {i} clips at {flow}");
                    let decoded = (flow * 255.).round() / 255. * s.length / 32.;
                    assert!((decoded - s.current(q).y).abs() <= s.length / (32. * 510.) + 1e-6);
                    if t.abs() >= 0.77 {
                        assert_eq!(flow, 0.);
                        if t < 0. {
                            head += 1;
                        } else {
                            sink += 1;
                        }
                    }
                    if u == 0.5 && t.abs() < 0.25 {
                        assert!(decoded > 0.);
                        moving += 1;
                    }
                }
                assert!(head > 0 && sink > 0 && moving > 0);
            }
        }
        assert_eq!(count, 39);
    }

    #[test]
    fn bounded_spring_mesh_matches_bed_surface_and_walkway() {
        for far in [false, true] {
            let mut max_extra = 0;
            let mut max_vertices = 0;
            for (i, &(_, _, _, r)) in OAR.iter().enumerate() {
                let Some(s) = island_spring(i) else {
                    continue;
                };
                let mut o = form(i, far);
                let vertices = o.p.len();
                let triangles = o.ix.len() / 3;
                let rings = crate::skargard::base_rings(r, far);
                let turf = SEGMENT * (2 * rings - 1);
                let old_cliff = o.ix[3 * turf..].to_vec();
                append(&mut o, i, s, far);
                let water = o.spring.as_ref().unwrap();
                max_extra = max_extra.max((o.ix.len() + water.ix.len()) / 3 - triangles);
                max_vertices = max_vertices.max(o.p.len() + water.p.len() - vertices);
                assert_eq!(o.p.len(), o.n.len());
                assert_eq!(o.p.len(), o.f.len());
                assert!(o.n.iter().all(|n| n.is_normalized()));
                assert!(o.f.iter().all(|f| f[3] == 0.));
                assert!(o.ix.iter().all(|&k| (k as usize) < o.p.len()));
                // Every interior edge has two neighbours, with no cracks
                // where different levels of subdivision meet.
                let end =
                    o.ix.chunks_exact(3)
                        .position(|tri| tri == &old_cliff[..3])
                        .unwrap()
                        * 3;
                assert_eq!(&o.ix[end..end + old_cliff.len()], &old_cliff);
                let mut edges = HashMap::new();
                for tri in o.ix[..end].chunks_exact(3) {
                    let [a, b, c] = [0, 1, 2].map(|j| o.p[tri[j] as usize]);
                    assert!(
                        (b - a).cross(c - a).y < 0.,
                        "folded turf, island {i}, far {far}"
                    );
                    for j in 0..3 {
                        let (u, v) = (tri[j], tri[(j + 1) % 3]);
                        *edges.entry((u.min(v), u.max(v))).or_insert(0) += 1;
                    }
                }
                assert_eq!(edges.values().filter(|&&c| c == 1).count(), SEGMENT);
                assert!(edges.values().all(|&c| c <= 2));
                let deck = &o.ix[end + old_cliff.len()..];
                let first = deck[0] as usize;
                for p in &o.p[vertices..first] {
                    assert!((p.y - o_relief(i, vec2(p.x, p.z)) - 0.03).abs() < 0.001);
                }
                let top = s.bridge(i).y1 - o.mitt.y;
                for p in &o.p[first..] {
                    let q = vec2(p.x, p.z);
                    if (q.y - s.center.y).abs() > 1.051 {
                        assert!(!far);
                        assert!((p.y - o_relief(i, q)).abs() <= 0.17);
                        continue;
                    }
                    assert!(p.y >= top - 0.181 && p.y <= top + 0.05);
                    assert!((p.x - s.center.x).abs() <= s.span() + 0.001);
                    assert!((p.z - s.center.y).abs() <= 1.051);
                }
                assert_eq!(water.p.len(), water.f.len());
                for (p, f) in water.p.iter().zip(&water.f) {
                    if f[0] > 0.05 {
                        let y = spring_water(o.mitt + *p).unwrap();
                        assert!((p.y + o.mitt.y - y - 0.044).abs() < 0.001);
                    }
                }
                for tri in water.ix.chunks_exact(3) {
                    let [a, b, c] = [0, 1, 2].map(|j| water.p[tri[j] as usize]);
                    assert!((b - a).cross(c - a).y < 0.);
                }
            }
            eprintln!(
                "far={far} max added bank + bridge + water: {max_vertices} vertices, {max_extra} triangles"
            );
            assert!(max_extra <= if far { 900 } else { 5500 });
        }
    }
}
