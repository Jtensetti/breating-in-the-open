//! The cut rail beside the Tuning Gate and its mate in the flooded classroom.
//! Measurements are shared by the client mesh, physics and the traveller's notes.
use super::{Hinder, Obj, Objekt, hojd, inkwell};
use crate::uppdrag::Spar;
use crate::{Vec2, Vec3, vec2, vec3};

pub const GATE: Vec3 = vec3(106., 330., 297.);
pub const SEAT: Vec3 = vec3(-2.78, 0., 1.34);
pub const EYE: Vec3 = vec3(2.15, 0., 0.);
pub const WATERLINE: f32 = 0.43;
pub const CENTRE: Vec2 = vec2(55., -25.);
pub const RAIL_HALF: f32 = 1.77;
pub const REAR: f32 = 2.71;
pub const JOB: u8 = 37;
const FIRST: u32 = 0xe302_0000;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Remnant {
    Rail,
    Register,
    Hall,
}

pub fn remnant(o: &Obj) -> Option<Remnant> {
    if o.sort != Objekt::Mur {
        return None;
    }
    match o.id.wrapping_sub(FIRST) {
        0 => Some(Remnant::Rail),
        1 => Some(Remnant::Register),
        2 => Some(Remnant::Hall),
        _ => None,
    }
}

pub fn clerk() -> Vec3 {
    vec3(3069., hojd(3069., 1488.), 1488.)
}

pub fn hall(x: f32, z: f32) -> Vec3 {
    // Positive local Z faces the pump. The left-handed survey coordinates
    // use positive "across" to the left of the old freight lane.
    let p = inkwell::position(CENTRE.x - x, CENTRE.y + z);
    vec3(p.x, inkwell::level() - WATERLINE, p.y)
}

pub(super) fn place(out: &mut Vec<(bool, Obj)>) {
    let a = hall(0., 0.);
    let e = hall(1., 0.) - a;
    let desk = vec3(3068., hojd(3068., 1486.), 1486.);
    for (i, (pos, rot)) in [(GATE, 0.), (desk, 0.), (a, e.z.atan2(e.x))]
        .into_iter()
        .enumerate()
    {
        out.push((
            i == 2,
            Obj {
                pos,
                sort: Objekt::Mur,
                rot,
                s: 1.,
                id: FIRST + i as u32,
            },
        ));
    }
}

pub fn visit(p: Vec3) -> Option<Spar> {
    // Called only for a grounded traveller. Either side of the rail is legible.
    if (p.y - GATE.y).abs() < 0.65
        && (p.x - GATE.x).abs() < RAIL_HALF + 0.32
        && (p.z - GATE.z).abs() < 1.45
    {
        return Some(Spar::GateRail);
    }
    if p.y > -300. || !inkwell::in_yard(vec2(p.x, p.z)) {
        return None;
    }
    if p.distance_squared(hall(SEAT.x, SEAT.z)) < 1.6 * 1.6 {
        return Some(Spar::SchoolSeat);
    }
    if p.distance_squared(hall(EYE.x, EYE.z)) < 1.35 * 1.35 {
        return Some(Spar::BellRope);
    }
    None
}

// Slabs around a real hole in the roof. The gap allows a vertical exit.
// Every pair is a centre and half extents, in metres above the classroom floor.
pub const ROOF: [(Vec3, Vec3); 4] = [
    (vec3(-1.36, 3.54, 0.), vec3(2.26, 0.12, 3.05)),
    (vec3(3.51, 3.54, 0.), vec3(0.11, 0.12, 3.05)),
    (vec3(2.15, 3.54, -2.15), vec3(1.25, 0.12, 0.9)),
    (vec3(2.15, 3.54, 2.15), vec3(1.25, 0.12, 0.9)),
];
pub const POSTS: [Vec3; 4] = [
    vec3(-3.28, 1.56, 2.66),
    vec3(3.28, 1.56, 2.66),
    vec3(-3.28, 1.56, -2.66),
    vec3(3.28, 1.56, -2.66),
];
pub const POST_HALF: Vec3 = vec3(0.16, 1.9, 0.16);

pub(super) fn bounds(o: &Obj, part: Remnant) -> Hinder {
    let (w, d, h) = match part {
        Remnant::Rail => (RAIL_HALF, 0.18, 1.12),
        Remnant::Register => (1.04, 0.52, 1.12),
        Remnant::Hall => (3.62, 3.05, 3.66),
    };
    Hinder {
        id: o.id,
        ..Hinder::lada(o.pos.x, o.pos.z, w, d, o.rot, o.pos.y - 0.42, o.pos.y + h)
    }
}

pub(crate) fn obstacles(o: &Obj, p: Vec3, r: f32, out: &mut Vec<Hinder>) {
    let (sin, cos) = o.rot.sin_cos();
    let mut add = |c: Vec3, h: Vec3| {
        let q = o.pos + vec3(cos * c.x - sin * c.z, c.y, sin * c.x + cos * c.z);
        let hit = Hinder {
            id: o.id,
            ..Hinder::lada(q.x, q.z, h.x, h.z, o.rot, q.y - h.y, q.y + h.y)
        };
        if hit.avst(p.x, p.z).0 < r {
            out.push(hit);
        }
    };
    for c in POSTS {
        add(c, POST_HALF);
    }
    for (c, h) in ROOF {
        add(c, h);
    }
    add(vec3(0., 0.43, REAR), vec3(RAIL_HALF, 0.69, 0.18));
    add(SEAT + Vec3::Y * 0.31, vec3(0.4, 0.36, 0.39));
    add(SEAT + vec3(0., 0.97, 0.33), vec3(0.38, 0.30, 0.06));
}

// Retain the outdoor step for the rest of the caves. The classroom roof is
// only 24 cm thick. Sample it at the same interval as a lodge partition.
pub(crate) fn crosses_hall(a: Vec3, b: Vec3) -> bool {
    if !super::ar_under(a.y.min(b.y)) {
        return false;
    }
    let at = hall(0., 0.);
    let lo = a.min(b) - at;
    let hi = a.max(b) - at;
    lo.y <= 3.66 && hi.y >= -0.42 && lo.x <= 5. && hi.x >= -5. && lo.z <= 5. && hi.z >= -5.
}

#[test]
fn the_torn_roof_admits_a_line_only_inside_the_hole() {
    use crate::{instans::Rum, kropp::Omgivning, varld::Varld};
    let world = Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    for x in [-2., 0., EYE.x] {
        let floor = hall(x, 0.);
        assert!((env.mark(floor) - floor.y).abs() < 0.04);
        let above = floor + Vec3::Y * 6.;
        for h in [0.9, 1.1, 1.6, 1.83] {
            let below = floor + Vec3::Y * h;
            assert_eq!(env.fri_sikt(below, above), x == EYE.x, "x={x}, h={h}");
            assert_eq!(env.fri_sikt(above, below), x == EYE.x);
        }
    }
}
