//! The keel shelves. Boards on two struts, a fuel stack, and a davit on
//! the turf for hauling it down. Soot marks where the heat meets the rock.
use super::Himmelo;
use crate::bygg::B;
use karna::varld::{OAR, cliff_radius, keel, klippdjup, o_relief, strandradie};
use karna::{Vec3, vec2, vec3};

pub(super) fn append(o: &mut Himmelo, i: usize, far: bool) {
    // shortcut: soot tints the cliff's own vertices, about three metres apart. Give it a decal if the rings look coarse
    let fires: Vec<_> = (0..keel::count(i)).map(|k| keel::fire(i, k)).collect();
    for (p, f) in o.p.iter().zip(&mut o.f) {
        if p.y > -0.4 { continue; }
        let near = fires.iter().map(|(_, q)| vec2(p.x - q.x, p.z - q.z).length()).fold(9., f32::min);
        let soot = 1. - 0.68 * karna::brus::mjuk(5.5, 2., near) * karna::brus::mjuk(-14., -3., p.y);
        for c in &mut f[..3] { *c *= soot; }
    }
    let mut b = B::ny();
    let depth = klippdjup(OAR[i].3, i);
    for (d, p) in fires {
        let out = vec3(d.x, 0., d.y);
        let side = Vec3::Y.cross(out);
        b.f(0x8a5a3c).ror(p - Vec3::Y * 0.16, p, keel::SHELF, keel::SHELF, if far { 6 } else { 10 });
        // Each strut meets the rock below, wherever the cliff has narrowed to.
        let low = (5.5 / depth).min(0.6);
        let foot = out * (cliff_radius(i, d, low) - 0.3) - Vec3::Y * (low * depth);
        for s in [-1., 1.] {
            b.f(0x573b33).ror(foot + side * (0.5 * s), p + out * 0.9 + side * (1.05 * s) - Vec3::Y * 0.1, 0.17, 0.13, 4);
        }
        if far { continue; }
        for (k, (across, up)) in [(-0.17, 0.1), (0.17, 0.1), (0., 0.3)].into_iter().enumerate() {
            let at = p + side * 1.28 + out * across + Vec3::Y * up;
            b.f([0x7a5138, 0x6a4430, 0x8a5f41][k]).ror(at - out * 0.4 * (1. - 0.2 * k as f32) - side * 0.1, at + out * 0.4, 0.1, 0.1, 5);
        }
        // The davit stands a pace inland and leans over the shelf.
        let q = d * (strandradie(i, d) - 0.9) + vec2(side.x, side.z) * 1.5;
        let base = vec3(q.x, o_relief(i, q) - 0.2, q.y);
        let head = base + Vec3::Y * 2.5;
        let tip = head + out * 1.7 - side * 0.5 + Vec3::Y * 0.25;
        let hook = tip.with_y(p.y + 0.55);
        b.f(0x65443a).ror(base, head, 0.09, 0.07, 5).ror(head - Vec3::Y * 0.5, tip, 0.07, 0.05, 4);
        b.f(0xd19c52).ror(tip - side * 0.06, tip + side * 0.06, 0.13, 0.13, 8);
        b.f(0xb9a47c).ror(hook, tip, 0.018, 0.018, 3);
        b.f(0xa98452).ror(hook - Vec3::Y * 0.45, hook, 0.2, 0.27, 7);
    }
    let base = o.p.len() as i32;
    o.p.extend(b.nat.p);
    o.n.extend(b.nat.n);
    o.f.extend(b.nat.f.into_iter().map(|[r, g, b, _]| [r, g, b, 0.]));
    o.ix.extend(base..o.p.len() as i32);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shelf_struts_reach_rock_on_every_island() {
        for i in 0..OAR.len() {
            for k in 0..keel::count(i) {
                let (d, p) = keel::fire(i, k);
                let depth = klippdjup(OAR[i].3, i);
                let low = (5.5 / depth).min(0.6);
                assert!(low * depth > keel::DROP + 1., "island {i}");
                assert!(cliff_radius(i, d, low) < vec2(p.x, p.z).length(), "island {i} fire {k}");
            }
        }
    }
}
