//! The street, the courtyard and the skyline share their dimensions with the host.
//! Coordinates stay local to the plot until the caller batches the mesh.
use crate::bygg::{B, BLIND, GLOD, LAMP_PANE, M4, PANE};
use crate::kit::{BRONS, VAV};
use karna::varld::towns::{
    Building, Front, Part, Roof, RoofKind, STOREY, Style, Tag, Use, parts, roofs,
};
use karna::{Vec3, vec3};
use std::f32::consts::FRAC_PI_2;

mod dress;
pub(crate) use dress::lamplight;
pub use dress::draw as dress;
pub(crate) use skyline::smoke;
mod facade;
mod frontage;
mod furnishings;
mod infill;
mod monumental;
mod neon;
mod outlying;
mod ports;
mod relief;
mod rows;
mod skyline;
mod terrace;

const X: Vec3 = Vec3::X;
const Y: Vec3 = Vec3::Y;
const Z: Vec3 = Vec3::Z;
const BRASS: u32 = 0xe6a953;
const IRON: u32 = 0x3e3442;
const LINEN: u32 = 0xf5dfb6;

struct Pigment {
    lime: u32,
    stone: u32,
    beam: u32,
    roof: u32,
    dye: u32,
    trim: u32,
    board: u32,
}

fn mix(a: u32, b: u32, w: u32) -> u32 {
    let channel = |i: u32| ((((a >> i) & 255) * (256 - w) + ((b >> i) & 255) * w) >> 8) << i;
    channel(16) | channel(8) | channel(0)
}

fn paints(h: &Building) -> Pigment {
    use Style::*;
    use Use::*;
    // Lime, skirts, structural wood, roof, guild colour, edging. Nearby
    // workshops buy from the same kiln, but repair with different batches.
    let [lime, stone, beam, roof, dye, trim] = match h.style {
        Timber => [0xe9ca93, 0x897364, 0x58372e, 0x426953, 0x9f4333, 0xe9ae56],
        Slate => [0xddcdb3, 0x7d7981, 0x473842, 0x45516b, 0x962f3d, 0xe5bd77],
        Salt => [0xffe9bd, 0x988875, 0x543d3a, 0x3b8285, 0xc55229, 0xf5d99e],
        Ochre => [0xe2a05c, 0x9d6450, 0x67343a, 0x963c38, 0x246e7e, 0xfedb91],
        Frost => [0xd7d4be, 0x747687, 0x4e3a35, 0x733945, 0x426b86, 0xe7c991],
        Cinder => [0xb69b87, 0x594a50, 0x3e2e33, 0x783c34, 0xd78c38, 0xf5bc64],
        Sail => [0xf2dfb6, 0x9c8375, 0x73442e, 0xc54227, 0x287a82, 0xefb85b],
        Vault => [0xa49da1, 0x535164, 0x393246, 0x32606e, 0xb05538, 0xf2b65b],
    };
    let s = h.seed.wrapping_mul(0x9e3779b9);
    let dressed = matches!(h.kind, Hall | Palace | Castle);
    let board = mix(beam, 0xe39c51, 80 + (s & 63));
    let dye = match (s >> 17) & 7 {
        0 => mix(dye, 0x5d4578, 138),
        1 => mix(dye, 0xc88b37, 145),
        2 => mix(dye, 0x3a6e58, 127),
        _ => dye,
    };
    let lime = match h.kind {
        Barn | Stable => mix(board, lime, 38),
        Forge => mix(stone, lime, 100),
        Tower | Castle | Ruin | Dungeon => mix(stone, lime, 59),
        Palace => mix(lime, 0xffefd7, 140),
        _ => mix(
            lime,
            if s & 512 == 0 { stone } else { trim },
            (s >> 20) & 63,
        ),
    };
    let roof = match h.kind {
        Tent => mix(dye, LINEN, (s >> 9) & 127),
        Forge => mix(roof, IRON, 90),
        Palace => mix(roof, 0x389486, 113),
        Barn if matches!(h.style, Timber | Ochre | Salt) => 0xae773a,
        _ => mix(roof, if s & 256 == 0 { beam } else { trim }, (s >> 10) & 63),
    };
    Pigment {
        lime,
        stone,
        beam,
        roof,
        dye,
        trim: if dressed { BRASS } else { trim },
        board,
    }
}

/// A narrow strip in a local elevation, front facing +Z. A strip as wide as
/// a timber has an adzed ridge, so its two sides take the light differently.
fn line(b: &mut B, a: Vec3, z: Vec3, radius: f32) {
    let n = Z.cross(z - a).normalize_or_zero() * radius;
    if radius < 0.09 {
        b.fyr(a - n, z - n, z + n, a + n);
        return;
    }
    let m = Z * radius * 0.55;
    b.fyr(a - n, z - n, z + m, a + m);
    b.fyr(a + m, z + m, z + n, a + n);
}

fn slab(b: &mut B, c: Vec3, e: Vec3) {
    b.lada(c, e.x, e.y, e.z);
}

/// Someone lives behind roughly two windows in five. The choice belongs to
/// the house, so a lamp seen from the ridge is still there at the doorstep.
fn lamp(h: &Building, part: Part) -> Option<u32> {
    if !matches!(h.kind, Use::House | Use::Shop | Use::Hall | Use::Palace) {
        return None;
    }
    let c = part.centre * 7.3;
    let q = h
        .seed
        .wrapping_add((c.x as i32 as u32).wrapping_mul(0x9e37_79b9))
        .wrapping_add((c.y as i32 as u32).wrapping_mul(0x85eb_ca6b))
        .wrapping_add((c.z as i32 as u32).wrapping_mul(0xc2b2_ae35));
    let q = (q ^ (q >> 15)).wrapping_mul(0x2c1b_3c6d);
    let q = q ^ (q >> 13);
    (q % 5 < 2).then(|| [0xffb45a, 0xffc677, 0xf79a48, 0xffd592][(q >> 8) as usize & 3])
}

/// Far off the opening is a sheet of glass. Up close it stays open by day,
/// with a rolled blind at its head. Cloth never blocks the simulation.
fn glaze(b: &mut B, h: &Building, part: Part, lod: u8, dark: u32) {
    let (x, y) = (part.half.x, part.half.y);
    let lit = lamp(h, part);
    if lod != 0 {
        let at = Z * (part.half.z + 0.07);
        let mask = if lit.is_some() { LAMP_PANE } else { PANE };
        b.f(lit.unwrap_or(dark)).mask(mask).fyr(
            at - X * x - Y * y,
            at + X * x - Y * y,
            at + X * x + Y * y,
            at - X * x + Y * y,
        );
    } else if let Some(colour) = lit {
        let led = b.led;
        b.led[1] = b.m.p(Y * (y - 0.12)).y;
        b.f(colour).mask(BLIND).duk(
            X * -x - Y * y,
            X * x - Y * y,
            X * x + Y * y,
            X * -x + Y * y,
        );
        b.led = led;
    }
}

pub fn draw(b: &mut B, h: &Building, lod: u8) {
    if (3_400_000_000..4_000_000_000).contains(&h.seed)
        && matches!(h.kind, Use::House | Use::Shop | Use::Hall)
    {
        outlying::draw(b, h, lod);
        infill::draw(b, h, lod);
        return;
    }
    if matches!(h.front(), Front::Glass | Front::Court) {
        monumental::draw(b, h, lod);
        return;
    }
    if matches!(h.front(), Front::Terrace | Front::Neon) {
        rows::draw(b, h, lod);
        return;
    }
    let mut p = paints(h);
    ports::paint(h, &mut p);
    let ton = b.ton;
    b.ton = 0.034;
    let broken = matches!(h.kind, Use::Ruin | Use::Monument);
    let mut flue = None;
    if lod < 2 || broken {
        parts(h, |part| {
            if matches!(part.tag, Tag::Hearth | Tag::Forge) {
                flue = Some(part.centre);
            }
            // The roof survey already includes the shaft of every turret.
            let turret = part.tag == Tag::Post
                && part.centre.y > STOREY * h.floors as f32
                && part.half.x > 0.6;
            if turret {
                return;
            }
            let porch = h.kind == Use::Palace && part.centre.z > h.hz;
            if lod == 1 && !broken && !porch {
                // In the street-distance band, keep measured openings and the
                // silhouette but omit anything behind the facade.
                if !matches!(part.tag, Tag::Base | Tag::Door | Tag::Window)
                    && !(part.tag == Tag::Step && part.centre.z > h.hz)
                    && !(matches!(part.tag, Tag::Post | Tag::Wall)
                        && part.centre.y > STOREY * h.floors as f32)
                {
                    return;
                }
            }
            let at = M4::flytt(part.centre).mul(&M4::ry(part.yaw));
            b.med(at, |b| {
                if porch && part.tag == Tag::Post {
                    facade::court_column(b, &p, part.half, lod == 0);
                } else {
                    component(b, h, &p, part, lod);
                }
            });
        });
    }
    roofs(h, |r| {
        let turret = r.centre.x != 0. || r.centre.z != 0.;
        if turret {
            b.under_sky(|b| skyline::turret(b, h, &p, r, lod));
        } else {
            if lod != 0 && !broken {
                let half = (r.centre.y + if lod == 2 { h.foundation } else { 0. }) * 0.5;
                let colour = if h.kind == Use::Tent { p.roof } else { p.lime };
                b.f(colour).lada(r.centre - Y * half, h.hx, half, h.hz);
            }
            if lod < 2 {
                relief::draw(b, h, &p, lod);
                facade::exterior(b, h, &p, r, lod);
                ports::facade(b, h, &p, r, lod);
                if let Some(at) = flue {
                    skyline::chimney(b, h, &p, r, at, lod);
                }
            }
        }
        b.under_sky(|b| { b.vid(r.centre, |b| {
            if ports::swept(h) && matches!(r.kind, RoofKind::Hip | RoofKind::Spire) {
                ports::cover(b, &p, r, lod);
            } else {
                skyline::cover(b, h, &p, r, lod);
            }
        }); });
    });
    if !broken && h.kind != Use::Tent && lod < 2 {
        // The ends of the joists fall in a continuous shadow band. It
        // survives the cut from the walkable house to its street profile.
        for i in 1..h.floors {
            let at = Y * (i as f32 * STOREY - 0.10);
            for s in [-1., 1.] {
                b.f(p.beam)
                    .lada(at + Z * s * (h.hz + 0.1), h.hx + 0.24, 0.128, 0.16);
                b.lada(at + X * s * (h.hx + 0.1), 0.16, 0.128, h.hz);
            }
        }
    }
    b.ton = ton;
}

fn component(b: &mut B, h: &Building, p: &Pigment, part: Part, lod: u8) {
    use Tag::*;
    let d = part.half;
    let near = lod == 0;
    if near
        && h.floors > 1
        && part.centre.z.abs() < h.hz
        && (matches!(part.tag, Step | Rail) || part.tag == Post && d.x < 0.08)
    {
        rows::flight(b, h, p, part);
        if part.tag == Step {
            furnishings::finish(b, h, p, part);
        }
        return;
    }
    let colour = match part.tag {
        Base | Plinth | Rubble => p.stone,
        Wall => p.lime,
        Post | Beam => {
            if matches!(
                h.kind,
                Use::Dungeon | Use::Ruin | Use::Monument | Use::Castle | Use::Tower
            ) {
                p.stone
            } else {
                p.beam
            }
        }
        Floor | Step => {
            if matches!(
                h.kind,
                Use::Castle | Use::Ruin | Use::Palace | Use::Hall | Use::Dungeon | Use::Monument
            ) {
                mix(p.stone, p.lime, 104)
            } else {
                p.board
            }
        }
        Rail if near => p.beam,
        Cloth => p.roof,
        Door | Window => {
            frontage::opening(b, h, p, part, lod);
            return;
        }
        Rail | Roof => return,
        _ => {
            if near {
                furnishings::fixture(b, h, p, part);
            }
            return;
        }
    };
    if near
        && part.half.z < 0.15
        && h.kind != Use::Ruin
        && matches!(part.tag, Wall | Cloth)
        && ((part.centre.z.abs() + d.z - h.hz).abs() < 0.04
            || (part.yaw.abs() > 1. && (part.centre.x.abs() + d.z - h.hx).abs() < 0.04))
    {
        // Only the two plaster faces are exposed. The joinery closes
        // the reveals. Keep the corner returns of the long walls.
        b.f(colour);
        for s in [-1., 1.] {
            let a = X * (s * d.x);
            let z = Z * (s * d.z);
            let u = Y * d.y;
            b.f(if s < 0. {
                mix(colour, IRON, 135)
            } else {
                colour
            });
            b.fyr(z - a - u, z + a - u, z + a + u, z - a + u);
            if (part.centre.z.abs() + d.z - h.hz).abs() < 0.04
                && (part.centre.x + part.yaw.cos() * a.x).abs() > h.hx - 0.05
            {
                b.fyr(a + z - u, a - z - u, a - z + u, a + z + u);
            }
        }
        facade::panel(b, h, p, part);
        return;
    }
    slab(b.f(colour), Vec3::ZERO, d);
    if !near {
        return;
    }
    if matches!(part.tag, Base | Floor | Step) && !matches!(h.kind, Use::Ruin | Use::Monument) {
        furnishings::finish(b, h, p, part);
    }
    if h.kind == Use::Ruin || h.kind == Use::Monument {
        facade::relic(b, h, p, part);
    }
    match part.tag {
        Base if d.y > 0.14 => {
            // A damp course under the floor, extending around the corners.
            b.f(mix(p.stone, p.beam, 104))
                .lada(Y * (d.y - 0.085), d.x + 0.048, 0.07, d.z + 0.048);
        }
        Post if d.y > 0.8 => {
            let stone = matches!(
                h.kind,
                Use::Castle | Use::Palace | Use::Dungeon | Use::Monument | Use::Ruin
            );
            let colour = if stone { p.lime } else { p.board };
            b.f(colour).tapp(
                -Y * d.y,
                (d.x + 0.096, d.z + 0.096),
                (d.x + 0.04, d.z + 0.04),
                0.28,
            );
            b.f(if stone { p.stone } else { p.trim }).lada(
                Y * (d.y - 0.19),
                d.x + 0.055,
                0.058,
                d.z + 0.055,
            );
        }
        Rubble => {
            let moss = match h.style {
                Style::Frost => 0xdde8ec,
                Style::Vault => 0x527777,
                Style::Salt | Style::Ochre | Style::Cinder => 0xb18466,
                _ => 0x748142,
            };
            b.f(moss).tapp(
                Y * (d.y - 0.035),
                (d.x * 0.94, d.z * 0.84),
                (d.x * 0.58, d.z * 0.77),
                0.09,
            );
        }
        Plinth => {
            b.f(p.beam)
                .lada(Y * (d.y - 0.12), d.x + 0.055, 0.065, d.z + 0.055);
            b.f(p.trim)
                .mask(BRONS)
                .lada(Y * (d.y - 0.038), d.x + 0.065, 0.021, d.z + 0.065);
        }
        _ => {}
    }
}

#[cfg(test)]
mod tests;

/// Sample below the fascia, clear of the rolling shutter and the upper floor.
pub(crate) fn shop_light(h: &Building) -> (Vec3, u32) {
    let seed = h.seed.wrapping_mul(0x9e37_79b9).rotate_left(11);
    let at = h.world(vec3(0., 2.85, h.hz + 1.12));
    (at, neon::paint(seed).dye)
}
