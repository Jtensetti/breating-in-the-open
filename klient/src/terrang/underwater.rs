//! Clip Underfold pools against the rendered, collidable terrain. The
//! solver provides a dry rim, so even mixed triangles retain the right
//! grade at all three corners. The terrain itself renders lava.
use super::Klar;
use karna::{Vec2, varld::expanse::deep::waters, vec2};

pub(super) fn draw(tile: &mut Klar, n: usize) {
    let row = n + 1;
    let vertices: Vec<_> = tile.p[..row * row]
        .iter()
        .map(|&bed| {
            let s = waters::sample(vec2(bed.x, bed.z)).filter(|s| !s.lava)?;
            let flow = s.current * 0.25 + Vec2::splat(0.5);
            let depth = ((s.level - bed.y) / 5.).clamp(0., 1.);
            let colour = [depth, if s.hot { 0.9 } else { 0.82 }, flow.x, flow.y];
            Some((bed.with_y(s.level), colour))
        })
        .collect();
    for j in 0..n {
        for i in 0..n {
            let a = j * row + i;
            // Keep the b–c diagonal shared by terrain, ice and collision.
            for face in [[a, a + 1, a + row], [a + row + 1, a + row, a + 1]] {
                let [Some(a), Some(b), Some(c)] = face.map(|k| vertices[k]) else {
                    continue;
                };
                if a.1[0] <= 0. && b.1[0] <= 0. && c.1[0] <= 0. {
                    continue;
                }
                for (p, colour) in [a, b, c] {
                    tile.vp.push(p);
                    tile.vf.push(colour);
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::{Order, RUTA, bygg};
    use super::*;
    use karna::{
        kemi::Mark,
        varld::{Varld, deep_water},
    };

    #[test]
    fn clipped_faces_match_the_bed_at_each_detail_and_leave_the_fault_exposed() {
        let world = Varld::ny();
        for (i, t) in [(2, 0.54), (6, 0.94), (11, 0.84)] {
            let course = &waters::courses()[i];
            let at = course.at(t);
            let block = (at / RUTA).floor().as_ivec2();
            let nyckel = (true, block.x, block.y);
            let mut reference = None;
            for lod in 0..=2 {
                let tile = bygg(Order { nyckel, lod }, &world);
                assert_eq!(tile.vp.len(), tile.vf.len());
                if course.lava {
                    assert!(tile.ground.contains(&Mark::Lava));
                    assert!(tile.vp.is_empty(), "water over a lava bed");
                    continue;
                }
                assert!(!tile.vp.is_empty(), "empty channel {i} LOD {lod}");
                assert!(
                    tile.vf
                        .chunks_exact(3)
                        .all(|face| face.iter().any(|c| c[0] > 0.))
                );
                let mut bank = false;
                let mut moving = false;
                for (&p, &c) in tile.vp.iter().zip(&tile.vf) {
                    assert_eq!(deep_water(p), Some(p.y));
                    let s = waters::sample(vec2(p.x, p.z)).unwrap();
                    let depth = p.y - world.hojd(p.x, p.z, true);
                    assert!((c[0] - (depth / 5.).clamp(0., 1.)).abs() < 0.0001);
                    assert_eq!(c[1], if s.hot { 0.9 } else { 0.82 });
                    let flow = vec2(c[2], c[3]) * 4. - Vec2::splat(2.);
                    assert!(flow.distance(s.current) < 0.0001);
                    assert!(c.into_iter().all(|v| (0.0..=1.0).contains(&v)));
                    moving |= flow.length() > 0.05;
                    bank |= depth < 0.;
                }
                assert!(
                    moving && bank,
                    "channel {i} lost a moving reach or clipped bank"
                );
                if let Some((points, colours)) = &reference {
                    assert_eq!(points, &tile.vp);
                    assert_eq!(colours, &tile.vf);
                } else {
                    reference = Some((tile.vp, tile.vf));
                }
            }
        }
    }
}
