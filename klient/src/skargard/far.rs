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
    let rings = o.rings();
    for (band, pair) in rings.windows(2).enumerate() {
        let ((u, h), (v, k)) = (pair[0], pair[1]);
        for j in 0..SIDES {
            let a = o.outline(j);
            let b = o.outline(j + 1);
            let point = |p: karna::Vec2, t: f32, y: f32| vec3(p.x * t, y, p.y * t);
            let quad = [
                point(a, u, h),
                point(a, v, k),
                point(b, v, k),
                point(b, u, h),
            ];
            let start = m.p.len() as i32;
            let normal = (quad[2] - quad[0]).cross(quad[1] - quad[3]).normalize();
            for p in quad {
                m.p.push(p);
                m.n.push(normal);
                m.f.push(markfarg(
                    if band < 3 { Mark::Gras } else { Mark::Sten },
                    c.x + p.x,
                    c.y + p.z,
                ));
            }
            // Clockwise faces when looking from above or outside the cliff.
            if v > 0. {
                m.ix.extend([start, start + 1, start + 2]);
            }
            if u > 0. {
                m.ix.extend([start, start + 2, start + 3]);
            }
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
            for t in m.ix.chunks_exact(3).take(SIDES * 5) {
                let p =
                    m.mitt + (m.p[t[0] as usize] + m.p[t[1] as usize] + m.p[t[2] as usize]) / 3.;
                let (y, n) = sky::support(p).unwrap();
                assert!((y - p.y).abs() < 0.03);
                assert!(n.dot(m.n[t[0] as usize]) > 0.99);
            }
        }
    }
}
