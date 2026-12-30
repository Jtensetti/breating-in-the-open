//! Distant High Drift terrain, in metres relative to the owning island.
use super::*;
use expanse::sky::{self, Crust, Exposure, Isle, Landing, SIDES};

pub(super) fn tiles(key: (i32, i32)) -> Vec<Himmelo> {
    static TILES: OnceLock<HashMap<(i32, i32), Vec<Isle>>> = OnceLock::new();
    TILES
        .get_or_init(|| {
            let mut tiles = HashMap::<_, Vec<Isle>>::new();
            for island in sky::all() {
                let p = (island.centre / RUTA).floor();
                tiles
                    .entry((p.x as i32, p.y as i32))
                    .or_default()
                    .push(*island);
            }
            tiles
        })
        .get(&key)
        .into_iter()
        .flatten()
        .map(mesh)
        .collect()
}

fn mesh(o: &Isle) -> Himmelo {
    let c = o.centre;
    let landing = o.landing();
    let mut m = Himmelo {
        mitt: vec3(c.x, o.base, c.y),
        ground: vec![],
        p: vec![],
        n: vec![],
        f: vec![],
        ix: vec![],
        trail: landing.as_ref().map(|_| Vec::new()),
        gras: vec![],
        grass_range: 0.,
        spring: o.run().map(|course| meltwater(*o, course)),
    };
    // Clockwise from outside. Flat normals match the plane used by support().
    let mut emit = |a: Vec3, b: Vec3, d: Vec3, material: Mark| {
        let n = (d - a).cross(b - a).normalize();
        if let Some(way) = &landing
            && material == Mark::Gras
        {
            let ids = [a, b, d].map(|p| turf(&mut m, o, way, p, n));
            refine(&mut m, o, way, ids, n);
        } else {
            let at = m.p.len() as i32;
            for p in [a, b, d] {
                m.p.push(p);
                m.n.push(n);
                m.f.push(if material == Mark::Gras {
                    let crust = o.crust(p, n, None);
                    m.ground.push(crust.ground);
                    colour(o, p, crust)
                } else {
                    m.ground.push(material);
                    markfarg(material, c.x + p.x, c.y + p.z)
                });
            }
            if let Some(weights) = &mut m.trail {
                weights.extend([0.; 3]);
            }
            m.ix.extend([at, at + 1, at + 2]);
        }
    };
    let mut inner = [o.top(0, 0); SIDES];
    for k in 1..=sky::STEPS {
        let outer: [Vec3; SIDES] = std::array::from_fn(|j| o.top(j, k));
        for j in 0..SIDES {
            let next = (j + 1) % SIDES;
            emit(inner[j], outer[j], outer[next], Mark::Gras);
            if k > 1 {
                emit(inner[j], outer[next], inner[next], Mark::Gras);
            }
        }
        inner = outer;
    }
    for pair in o.cliff().windows(2) {
        let ((u, h), (v, k)) = (pair[0], pair[1]);
        for j in 0..SIDES {
            let a = o.outline(j);
            let b = o.outline(j + 1);
            let point = |p: karna::Vec2, t: f32, y: f32| vec3(p.x * t, y, p.y * t);
            if v > 0. {
                emit(point(a, u, h), point(a, v, k), point(b, v, k), Mark::Sten);
            }
            emit(point(a, u, h), point(b, v, k), point(b, u, h), Mark::Sten);
        }
    }
    m
}

// The mouth of the seep, the downhill reach and the sink each have their
// own plane. Put a whole row at each grade change, extending the dry outer
// edge under the bank. The shared spring shader takes care of moving water.
fn meltwater(o: Isle, course: sky::Run) -> springs::Run {
    let mut sheet = springs::Run::default();
    let (a, b) = course.bounds();
    let mut prev = a;
    const COLS: i32 = 16;
    for (end, n) in [
        (0., 4),
        (sky::Run::HEAD, 3),
        (sky::Run::SINK, 18),
        (1., 4),
        (b, 5),
    ] {
        let first = if sheet.p.is_empty() { 0 } else { 1 };
        for j in first..=n {
            let t = prev + (end - prev) * (j as f32 / n as f32);
            let level = course.level(t);
            for k in 0..=COLS {
                let q = course.sheet(t, k as f32 / COLS as f32);
                let floor = o.deck(q).expect("perched water inside the cliff").0;
                let id = sheet.p.len() as i32;
                sheet.p.push(vec3(q.x, level, q.y));
                sheet.f.push(course.flow(q, o.base + level - floor).0);
                if id > COLS && k > 0 {
                    let before = id - COLS - 1;
                    sheet
                        .ix
                        .extend([before - 1, id, before, before - 1, id - 1, id]);
                }
            }
        }
        prev = end;
    }
    sheet
}

// Keep alpha reserved for the terrain shader. F8 reads only the UV2 mask.
// The substrate shows through at the margins. The scoured stone in the
// middle carries local iron, spilled cargo or the imprint of wheels.
fn colour(o: &Isle, local: Vec3, crust: Crust) -> [f32; 4] {
    use crate::bygg::rgb;
    use Exposure::*;
    let p = vec3(o.centre.x + local.x, o.base + local.y, o.centre.y + local.z);
    let mut surface = markfarg(crust.ground, p.x, p.z);
    if crust.ground == Mark::Sno && o.run().is_some_and(|r| r.ice(vec2(local.x, local.z))) {
        let ice = rgb(if brus(local.x * 0.32, local.z * 0.21) < 0.46 {
            0x76adce
        } else {
            0xb7e4ea
        });
        surface[..3].copy_from_slice(&ice[..3]);
    }
    if crust.wear == 0. {
        return surface;
    }
    let (stone, trace) = match o.exposure {
        Frost => (0x4c6076, 0x952f19),
        Dry => (0xac5731, 0xe6a12c),
        Soot => (0xe9b789, 0xb8612a),
        Damp => (0xb7cabf, 0xac4c31),
    };
    let (stone, trace) = (rgb(stone), rgb(trace));
    let weather = 0.91 + 0.15 * brus(p.x * 0.21, p.z * 0.21);
    for i in 0..3 {
        let worn = stone[i] + crust.trace * (trace[i] - stone[i]);
        surface[i] += crust.wear * (weather * worn - surface[i]);
    }
    surface
}

fn turf(m: &mut Himmelo, o: &Isle, way: &Landing, p: Vec3, normal: Vec3) -> i32 {
    let crust = o.crust(p, normal, Some(way));
    let idx = m.p.len() as i32;
    m.p.push(p);
    m.n.push(normal);
    m.trail.as_mut().unwrap().push(crust.wear);
    m.ground.push(crust.material());
    m.f.push(colour(o, p, crust));
    idx
}

// Outer spokes can be over 20 metres apart. Bisect locally in the original
// plane, preserving its exact normal and the welded edge of the cliff.
// The split decision uses only the edge, so neighbours agree on each cut.
fn refine(m: &mut Himmelo, o: &Isle, way: &Landing, [a, b, c]: [i32; 3], normal: Vec3) {
    let mut cut = None;
    let mut longest = 0.6_f32.powi(2);
    for [u, v, w] in [[a, b, c], [b, c, a], [c, a, b]] {
        let p = m.p[u as usize];
        let q = m.p[v as usize];
        let length = (p - q).with_y(0.).length_squared();
        if length <= longest || (p.y == 0. && q.y == 0.) {
            continue;
        }
        let mid = (p + q) * 0.5;
        // A broad unloading apron fits within four metres of the survey.
        // Include long edges that span the whole trail between samples.
        if way.distance(vec2(mid.x, mid.z)) <= 4. + 0.65 * length.sqrt() {
            longest = length;
            cut = Some((u, v, w, mid));
        }
    }
    if let Some((u, v, w, mid)) = cut {
        let r = turf(m, o, way, mid, normal);
        refine(m, o, way, [u, r, w], normal);
        refine(m, o, way, [r, v, w], normal);
    } else {
        m.ix.extend([a, b, c]);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn outer_spring_faces_meet_the_waders_waterline() {
        let mut springs = 0;
        for o in sky::all().iter().step_by(9) {
            let Some(course) = o.run() else {
                assert!(mesh(o).spring.is_none());
                continue;
            };
            let run = mesh(o).spring.unwrap();
            springs += 1;
            assert_eq!(run.p.len(), run.f.len());
            assert!(run.p.len() < 600);
            let mut wet = 0;
            let mut moving = 0;
            for (p, c) in run.p.iter().zip(&run.f) {
                let q = vec2(p.x, p.z);
                let floor = o.deck(q).unwrap().0;
                let depth = o.base + p.y - floor;
                assert!((c[0] - depth.clamp(0., 1.)).abs() < 0.0001);
                assert!(c.iter().all(|n| (0.0..=1.0).contains(n)));
                if c[3] > 0. {
                    moving += 1;
                }
                if c[2] <= sky::Run::HEAD || c[2] >= sky::Run::SINK {
                    assert!(c[3] < 0.0001);
                }
            }
            // Sample inside rendered triangles, including all grade breaks.
            for tri in run.ix.chunks_exact(3) {
                let [a, b, c] = [tri[0], tri[1], tri[2]].map(|i| run.p[i as usize]);
                let p = (a + b + c) / 3.;
                let q = vec2(p.x, p.z);
                assert!((b - a).cross(c - a).length_squared() > 0.00001);
                let w = o.centre + q;
                let floor = o.deck(w - o.centre).unwrap().0;
                let depth = o.base + p.y - floor;
                if depth.abs() < 0.02 {
                    continue;
                }
                let actual = sky::water(vec3(w.x, floor, w.y));
                assert_eq!(actual.is_some(), depth > 0.);
                if let Some((height, _)) = actual {
                    assert!((height - o.base - p.y).abs() < 0.01);
                    wet += 1;
                }
            }
            assert!(wet > 0 && moving > 0, "missing run at {:?}", o.centre);
            for t in [0., 1.] {
                let q = course.spine(t);
                let centre = o.centre + q;
                let (_, drift) = sky::water(vec3(centre.x, o.base, centre.y)).unwrap();
                assert_eq!(drift, karna::Vec2::ZERO);
            }
        }
        assert!(springs > 0);
    }

    #[test]
    fn faces_match_remote_footing() {
        for o in sky::all().iter().step_by(37) {
            let m = mesh(o);
            assert!(m.n.iter().all(|v| v.is_normalized()));
            assert!(m.n[0].y > 0. && m.n.last().unwrap().y < 0.);
            assert_eq!(m.trail.is_some(), o.landing().is_some());
            for t in
                m.ix.chunks_exact(3)
                    .take_while(|t| m.n[t[0] as usize].y > 0.)
            {
                // Refined slivers can be thinner than 2 cm at 400 km.
                // Compare each original plane at the exact local centroid.
                let p = (m.p[t[0] as usize] + m.p[t[1] as usize] + m.p[t[2] as usize]) / 3.;
                let (y, n) = o.deck(vec2(p.x, p.z)).unwrap();
                let local = vec3(p.x, y - m.mitt.y, p.z);
                let plane = (local - m.p[t[0] as usize]).dot(m.n[t[0] as usize]);
                assert!(plane.abs() < 0.0001, "{t:?} {p:?} {n:?} {plane}");
                assert!(n.dot(m.n[t[0] as usize]) > 0.99);
            }
        }
    }

    // Sample the indexed triangles and the UV2 values sent to the renderer,
    // including points between vertices. A painted vertex alone can disappear
    // into the gaps between spokes.
    fn rendered(m: &Himmelo, q: karna::Vec2) -> Option<(f32, f32)> {
        let mask = m.trail.as_ref()?;
        let xz = |i: usize| vec2(m.p[i].x, m.p[i].z);
        for t in m.ix.chunks_exact(3) {
            let (i, j, k) = (t[0] as usize, t[1] as usize, t[2] as usize);
            if mask[i] == 0. && mask[j] == 0. && mask[k] == 0. {
                continue;
            }
            let a = xz(i);
            let b = xz(j) - a;
            let c = xz(k) - a;
            let det = b.perp_dot(c);
            let u = (q - a).perp_dot(c) / det;
            let v = b.perp_dot(q - a) / det;
            let w = 1. - u - v;
            if u.min(v).min(w) >= -0.0001 {
                return Some((
                    w * m.p[i].y + u * m.p[j].y + v * m.p[k].y + m.mitt.y,
                    w * mask[i] + u * mask[j] + v * mask[k],
                ));
            }
        }
        None
    }

    #[test]
    fn named_landings_keep_visible_wear_on_the_supporting_mesh() {
        for o in sky::all() {
            let Some(way) = o.landing() else { continue };
            let m = mesh(o);
            assert_eq!(m.ground.len(), m.p.len());
            let weights = m.trail.as_ref().unwrap();
            assert_eq!(weights.len(), m.p.len());
            assert!(weights.iter().all(|w| (0.0..=1.0).contains(w)));
            let mut exposed = 0;
            for (i, &w) in weights.iter().enumerate() {
                if m.n[i].y <= 0. {
                    assert_eq!(w, 0.);
                } else if w > 0.75 {
                    assert_eq!(m.ground[i], Mark::Sten);
                    let bare = o.crust(m.p[i], m.n[i], None);
                    let turf = colour(o, m.p[i], bare);
                    let delta = (0..3).map(|k| (turf[k] - m.f[i][k]).abs()).sum::<f32>();
                    assert!(delta > 0.04 && m.f[i][3] == turf[3], "{o:?} {w} {delta}");
                    exposed += 1;
                }
            }
            assert!(exposed > 100, "{o:?} {exposed}");
            for step in way.points.windows(2) {
                for k in 0..=6 {
                    let p = o.centre + step[0].lerp(step[1], k as f32 / 6.);
                    let (h, w) = rendered(&m, p - o.centre).unwrap();
                    let (support, _) = sky::support(vec3(p.x, o.base, p.y)).unwrap();
                    assert!(
                        (h - support).abs() < 0.0001 && w > 0.5,
                        "{o:?} {p:?} {h} {support} {w}"
                    );
                }
            }
        }
    }
}
