//! Two neighbours have sold the air rights above a side passage. Keep the
//! original skew walls. Each course of the addition ends at the far wall,
//! which may be several metres nearer at the back than at the front.
use super::{Building, Style, outer};
use crate::{Vec3, kemi::Mark, varld::Hinder, vec3};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Addition {
    Granary,
    Flue,
    Cistern,
    DryLoft,
}

#[derive(Clone, Copy, Debug)]
pub struct Infill {
    pub neighbour: u32,
    pub kind: Addition,
    pub side: f32,
    pub front: f32,
    pub back: f32,
    pub sill: f32,
    pub height: f32,
    near: f32,
    width: f32,
    taper: f32,
}
impl Infill {
    /// Centre and half-width of a cut at local z.
    pub fn cut(&self, z: f32) -> (f32, f32) {
        let w = (self.width + self.taper * z) * 0.5;
        (self.side * (self.near + w), w)
    }
    /// The shortest stair in the masonry is still above cart height.
    /// Use short bays so the skew end stays within the thickness of the
    /// neighbour's wall. Neither occupier loses any interior floor area.
    pub fn courses(&self, mut add: impl FnMut(Vec3, Vec3)) {
        let n = ((self.front - self.back) / 0.42).ceil() as i32;
        let dz = (self.front - self.back) / (2. * n as f32);
        for i in 0..n {
            let z = self.back + (1 + 2 * i) as f32 * dz;
            let (x, w) = self.cut(z);
            add(
                vec3(x, self.sill + self.height * 0.5, z),
                vec3(w + 0.075, self.height * 0.5, dz),
            );
            // The old stone corbels survived the removal of the street wall.
            for sign in [-1., 1.] {
                for j in 0..2 {
                    let reach = w * if j == 0 { 0.34 } else { 0.19 };
                    add(
                        vec3(
                            x + sign * (w - reach),
                            self.sill - 0.18 - j as f32 * 0.36,
                            z,
                        ),
                        vec3(reach, 0.18, dz),
                    );
                }
            }
        }
    }
}

pub fn infill(a: &Building) -> Option<Infill> {
    if !matches!(a.seed / 100_000_000, 34 | 37) || a.floors < 2 {
        return None;
    }
    // Successive deeds were granted along one side of the same lane.
    let index = (a.seed % 1_000_000) as usize;
    let t = outer()
        .iter()
        .find(|t| t.buildings.get(index).is_some_and(|b| b.seed == a.seed))?;
    let b = t.buildings.get(index + 1)?;
    if b.seed != a.seed + 1 || b.floors < 2 {
        return None;
    }
    let v = a.local(b.pos);
    if v.y.abs() > 0.62 || v.z.abs() > 7. || v.x.abs() > 24. {
        return None;
    }
    let side = v.x.signum();
    let (sin, cos) = (b.yaw - a.yaw).sin_cos();
    if cos < 0.939 {
        return None;
    }
    let far = a.local(b.world(vec3(-side * b.hx, 0., 0.)));
    let lo = (-a.hz + 0.92).max(far.z - (b.hz - 0.92) * cos);
    let hi = (a.hz - 0.92).min(far.z + (b.hz - 0.92) * cos);
    let k = a.seed.wrapping_mul(2654435761).rotate_right(8);
    let depth = (hi - lo).min(3.2 + ((k >> 4) % 41) as f32 * 0.135);
    if depth < 2.95 {
        return None;
    }
    let back = lo + (hi - lo - depth) * (k % 9) as f32 / 8.;
    let kind = match (a.style, k % 4) {
        (Style::Cinder, 0..=2) | (Style::Slate, 0) => Addition::Flue,
        (Style::Sail | Style::Ochre, 0..=2) | (Style::Salt, 0) => Addition::Cistern,
        (Style::Timber | Style::Frost, 0..=2) | (_, 3) => Addition::Granary,
        _ => Addition::DryLoft,
    };
    let sill = 4.12
        + v.y.max(0.)
        + if a.floors.min(b.floors) >= 3 && k & 64 != 0 {
            3.4
        } else {
            0.
        };
    let add = Infill {
        neighbour: b.seed,
        kind,
        side,
        front: back + depth,
        back,
        sill,
        height: match kind {
            Addition::Flue => 0.76,
            Addition::Cistern => 1.38,
            Addition::DryLoft => 1.88,
            Addition::Granary => 2.16,
        },
        near: a.hx,
        width: side * (far.x - far.z * sin / cos) - a.hx,
        taper: side * sin / cos,
    };
    for z in [back, back + depth] {
        let w = add.cut(z).1 * 2.;
        if !(2.48..=8.6).contains(&w) {
            return None;
        }
    }
    Some(add)
}

pub(super) fn solids(b: &Building, out: &mut Vec<Hinder>) {
    if let Some(add) = infill(b) {
        add.courses(|p, d| {
            let c = b.world(p);
            let mut wall = Hinder::lada(c.x, c.z, d.x, d.z, -b.yaw, c.y - d.y, c.y + d.y);
            wall.surface =
                if p.y < add.sill || matches!(add.kind, Addition::Cistern | Addition::Flue) {
                    Mark::Sten
                } else {
                    Mark::Tra
                };
            wall.klattra = true;
            out.push(wall);
        });
    }
}

#[cfg(test)]
#[test]
fn old_passages_still_clear_the_cart_and_meet_both_walls() {
    let mut total = [0; 4];
    for t in outer() {
        let mut count = 0;
        for (i, b) in t.buildings.iter().enumerate() {
            let Some(add) = infill(b) else { continue };
            let next = &t.buildings[i + 1];
            assert_eq!(add.neighbour, next.seed);
            for z in [add.front, add.back] {
                let (x, w) = add.cut(z);
                let foot = b.world(vec3(x, 0., z));
                let at = next.local(b.world(vec3(x + w * add.side, 0., z)));
                assert!((at.x.abs() - next.hx).abs() < 0.11 && at.z.abs() < next.hz);
                let cell = super::parcel(foot).unwrap();
                assert!(cell.houses().any(|h| h.seed == b.seed));
                assert!(cell.houses().any(|h| h.seed == next.seed));
                let y = super::super::surface_floor(foot.x, foot.z);
                assert!(b.pos.y + add.sill - 0.72 - y > 2.65, "{:?}", b.seed);
            }
            if count == 0 {
                eprintln!("{} {} {add:?}", t.name, b.seed);
            }
            total[add.kind as usize] += 1;
            count += 1;
        }
    }
    eprintln!("Overbuilds by use {total:?}");
    assert!(total.into_iter().all(|n| n > 30));
}
