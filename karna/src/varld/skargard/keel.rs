//! Keel fires. Heat trapped under the overhang holds an island up, so
//! every rim carries a few fires on shelves below the turf. They are
//! ordinary hearths: the same column lifts a wing up the cliff.
use super::{OAR, Obj, Objekt, Vec2, Vec3, strandradie, vec2, vec3};
use crate::brus::hash;
use crate::varld::Hinder;

/// Shelf radius, and its depth below the turf. A step down, a short climb up.
pub const SHELF: f32 = 1.75;
pub const DROP: f32 = 2.4;

/// Larger islands need more heat. No fire sits under the middle.
pub fn count(i: usize) -> usize {
    (2 + (OAR[i].3 / 40.) as usize).min(6)
}

/// The outward direction and the coal bed, in island coordinates.
pub fn fire(i: usize, k: usize) -> (Vec2, Vec3) {
    use std::f32::consts::TAU;
    let n = count(i) as f32;
    // An uneven ring: weight is spread, and no two islands look alike.
    let a = TAU * (k as f32 + 0.55 * hash(i as i32, 900 + k as i32)) / n
        + TAU * hash(i as i32, 899);
    let d = vec2(a.cos(), a.sin());
    let q = d * (strandradie(i, d) + SHELF - 0.1);
    (d, vec3(q.x, -DROP, q.y))
}

pub(super) fn light(v: &mut Vec<(bool, Obj)>) {
    for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
        for k in 0..count(i) {
            let (d, p) = fire(i, k);
            v.push((false, Obj {
                sort: Objekt::Lager,
                pos: vec3(x, y, z) + p,
                s: 1.,
                rot: d.x.atan2(d.y),
                id: 0xd703_0000 | ((i as u32) << 8) | k as u32,
            }));
        }
    }
}

/// The boards around the coal bed.
pub fn shelf(i: usize, k: usize) -> Hinder {
    let (x, z, y, _) = OAR[i];
    let p = vec3(x, y, z) + fire(i, k).1;
    Hinder::cyl(p.x, p.z, SHELF, p.y - 0.3, p.y)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, knapp, steg};
    use crate::varld::Varld;

    #[test]
    fn keel_fires_hang_from_the_rim_and_lift_a_wing_past_it() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v, rum: &Rum::Varld, tid: 28., extra: &[],
            falt: &|_, _| None, borta: &|_| false,
        };
        for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
            let mut heading = Vec2::ZERO;
            for k in 0..count(i) {
                let (d, p) = fire(i, k);
                heading += d;
                let at = vec3(x, y, z) + p;
                assert!(super::super::fot(at.with_y(y + 1.)).is_none(), "island {i} fire {k} is ashore");
                // The column still lifts level with the turf and beyond it.
                assert!(o.uppvind(at.with_y(y + 4.)) > 6., "island {i} fire {k}");
            }
            assert!(heading.length() < count(i) as f32 * 0.8, "island {i} leans");
        }
        // Stand on a shelf at Kite's End, then open the wing.
        let (x, z, y, _) = OAR[0];
        let at = vec3(x, y, z) + fire(0, 0).1;
        let mut k = Kropp { pos: at + Vec3::Y * 0.5, ork: 100., ..Default::default() };
        for _ in 0..60 { steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT); }
        assert_eq!(k.lage, Lage::Mark);
        assert!((k.pos.y - at.y).abs() < 0.05, "stands at {}", k.pos.y - at.y);
        let open = Indata { knappar: knapp::HOPP, ..Default::default() };
        let mut peak = k.pos.y;
        for _ in 0..180 {
            steg(&mut k, &MANNISKA, &open, &o, false, crate::DT);
            peak = peak.max(k.pos.y);
        }
        assert!(peak > y + 8., "rose to {} above the turf", peak - y);
    }
}
