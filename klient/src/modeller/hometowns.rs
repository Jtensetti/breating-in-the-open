//! W-04 through W-07. The same village objects and collision bounds
//! are used by the server, the local world and both rendering distances.
//! Styles 0–9 belong to ordinary buildings, the islands and outer ports.
use crate::bygg::{B, M4};
use karna::varld::villages::{self, House, SMALL};
use karna::varld::{Obj, Objekt, by};
use karna::{Vec3, vec2};

pub(crate) mod gabled;
pub(crate) mod kettle;

pub(crate) const FIRST: u8 = 10;
/// The styles of the four villages. Cypresses and the schools come after them.
pub(crate) const ALL: std::ops::Range<u8> = FIRST..FIRST + 4 * STRIDE;
const STRIDE: u8 = 6; // Workshop or post, cottage, inn or landmark. Two LODs each.

pub(crate) fn style(o: &Obj) -> Option<u8> {
    if !(-5. ..=150.).contains(&o.pos.y)
        || !matches!(o.sort, Objekt::Hydda | Objekt::Stall | Objekt::Smedja | Objekt::Torn)
    {
        return None;
    }
    let p = vec2(o.pos.x, o.pos.z);
    if o.sort == Objekt::Torn {
        let town = (0..4).find(|&i| p.distance_squared(by(i)) < 160. * 160.)?;
        let (_, s) = villages::towers(town).find(|(q, _)| q.distance_squared(p) < 0.25)?;
        return Some(FIRST + town as u8 * STRIDE + if s > 1. { 4 } else { 0 });
    }
    // A planned house says what it is for.
    let (town, h) = villages::house(p)?;
    Some(FIRST + town as u8 * STRIDE + match h.house { House::Inn => 4, House::Cottage => 2, _ => 0 })
}

pub(crate) fn town(style: u8) -> usize {
    ((style - FIRST) / STRIDE) as usize
}

/// The object renderer uses Godot yaw. The door faces the street in the plan.
pub(crate) fn facing(o: &Obj) -> f32 {
    villages::house(vec2(o.pos.x, o.pos.z)).map_or(0., |(_, h)| h.yaw)
}

pub(super) fn build(b: &mut B, sort: Objekt, detail: u32) {
    let id = detail as u8;
    let home = town(id);
    let variant = (id - FIRST) % STRIDE / 2;
    let close = id & 1 != 0;
    // Models are made in metres and the object carries a scale.
    let shrink = |s: f32| M4 { x: Vec3::X / s, y: Vec3::Y / s, z: Vec3::Z / s, o: Vec3::ZERO };
    if sort == Objekt::Torn {
        match (home, variant) {
            (0, _) => kettle::pier(b, close),
            (_, 2) => { b.med(shrink(villages::towers(home).map(|t| t.1).fold(0., f32::max)), |b| gabled::landmark(b, home, close)); }
            _ => { b.med(shrink(if home == 3 { villages::CHIME } else { SMALL }), |b| gabled::post(b, home, close)); }
        }
        return;
    }
    let house = match (sort, variant) {
        (Objekt::Smedja, _) => House::Forge,
        (Objekt::Stall, _) => House::Barn,
        (_, 1) => House::Cottage,
        (_, 2) => House::Inn,
        _ => House::Oven,
    };
    b.med(shrink(villages::scale(home, house)), |b| if home == 0 { kettle::build(b, house, close) } else { gabled::build(b, home, house, close) });
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::{varld::Varld, vec3};

    /// The ring locked every door to the fire in the middle. In a planned
    /// village the door belongs to the street in front of it instead.
    #[test]
    fn houses_open_on_their_street_and_keep_their_outline() {
        let world = Varld::ny();
        let mut faults = vec![];
        for home in 0..4 {
            let at = by(home);
            let mut seen = [0; 2];
            let mut all = vec![];
            world.objekt_nara(vec3(at.x, 10., at.y), 150., |o| all.push(*o));
            for o in &all {
                let Some(style) = style(o) else { continue };
                assert_eq!(town(style), home);
                let tower = o.sort == Objekt::Torn;
                seen[tower as usize] += 1;
                let form = villages::house(vec2(o.pos.x, o.pos.z)).and_then(|(i, h)| villages::form(i, h.house));
                if !tower && o.pos.distance(vec3(at.x, 10., at.y)) < 84. {
                    let front = M4::ry(facing(o)).v(Vec3::Z) * (form.map_or(o.s * 2.6, |f| f[1]) + 2.);
                    let door = vec2(o.pos.x + front.x, o.pos.z + front.z);
                    assert!(villages::off_street(door) < 4.5, "{o:?}");
                }
                let bound = o.hinder().unwrap();
                // Horns, flags and lanterns reach a little past what carries weight.
                let top = form.map_or(bound.y1 + 0.35, |f| o.pos.y + f[3] + 2.);
                let turn = M4::ry(facing(o));
                for (lod, most) in [(0, 1500), (1, 9000)] {
                    let m = crate::modeller::objekt(o.sort, style as u32 + lod);
                    if m.p.len() / 3 >= most { faults.push(format!("{:?} {style} {lod}: {} triangles", o.sort, m.p.len() / 3)); }
                    assert!(m.n.iter().all(|n| n.is_normalized()));
                    let flag = |i: usize| m.uv[i][0] == crate::bygg::HUNG;
                    for (i, p) in m.p.iter().enumerate().filter(|&(i, _)| !flag(i)) {
                        let q = turn.v(*p * o.s);
                        let out = bound.avst(o.pos.x + q.x, o.pos.z + q.z).0;
                        if o.pos.y + q.y > top || out > 1.25 { faults.push(format!("{:?} {style} {lod} {i} {} {out}", o.sort, *p * o.s)); break; }
                    }
                }
            }
            if seen != [villages::houses(home).len(), villages::towers(home).count()] { faults.push(format!("village {home}: {seen:?}, planned {} towers", villages::towers(home).count())); }
        }
        faults.sort();
        faults.dedup();
        assert!(faults.is_empty(), "\n{}", faults.join("\n"));
    }

    #[test]
    fn leth_keeps_its_own_houses() {
        let leth = vec3(karna::varld::LA.x, 11., karna::varld::LA.y);
        Varld::ny().objekt_nara(leth, 44., |o| assert!(style(o).is_none()));
    }
}
