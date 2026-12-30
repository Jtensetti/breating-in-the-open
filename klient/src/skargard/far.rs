//! Distant High Drift terrain, in metres relative to the owning island.
use super::*;
use expanse::sky::{self, Isle, SIDES};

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
    let mut m = Himmelo {
        mitt: vec3(c.x, o.base, c.y),
        p: vec![],
        n: vec![],
        f: vec![],
        ix: vec![],
        gras: vec![],
        grass_range: 0.,
        spring: None,
    };
    // Clockwise from outside. Flat normals match the plane used by support().
    let mut emit = |a: Vec3, b: Vec3, d: Vec3, material: Mark| {
        let n = (d - a).cross(b - a).normalize();
        let at = m.p.len() as i32;
        for p in [a, b, d] {
            m.p.push(p);
            m.n.push(n);
            m.f.push(markfarg(material, c.x + p.x, c.y + p.z));
        }
        m.ix.extend([at, at + 1, at + 2]);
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

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn faces_match_remote_footing() {
        for o in sky::all().iter().step_by(37) {
            let m = mesh(o);
            assert!(m.n.iter().all(|v| v.is_normalized()));
            assert!(m.n[0].y > 0. && m.n.last().unwrap().y < 0.);
            for t in m.ix.chunks_exact(3).take(SIDES * (2 * sky::STEPS - 1)) {
                let p =
                    m.mitt + (m.p[t[0] as usize] + m.p[t[1] as usize] + m.p[t[2] as usize]) / 3.;
                let (y, n) = sky::support(p).unwrap();
                // Position rounding at 400 km shifts XZ by up to 2 cm.
                // Compare at the exact XZ represented in the game.
                let local = vec3(p.x, y, p.z) - m.mitt;
                let plane = (local - m.p[t[0] as usize]).dot(m.n[t[0] as usize]);
                assert!(plane.abs() < 0.0001, "{t:?} {p:?} {n:?} {plane}");
                assert!(n.dot(m.n[t[0] as usize]) > 0.99);
            }
        }
    }
}
