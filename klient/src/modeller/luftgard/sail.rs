//! Sail crown for the High Drift lighthouses. Two unequal sails cup a turning
//! copper lens like hands around a flame: a tall one on local -X, a low one
//! on +X. The gap between them faces the door on local +Z.
//! The crown stands on the brass rim at y = 5.54 and stays within the
//! 9 m collision height and a radius of 2.5 m.
use crate::bygg::{B, GLOD, TYG};
use crate::kit::BRONS;
use karna::{Vec3, vec3};
use std::f32::consts::{PI, TAU};

const RIM: f32 = 5.54;
const LENS: f32 = 6.8;
/// Woven surface in figur.gdshader that ignores the dye of the instance.
const CANVAS: f32 = 6.;
const CREAM: [u32; 2] = [0xf8e9c8, 0xecd5a8];
const OCHRE: u32 = 0xc67d2c;
const COPPER: u32 = 0xc36a39;
const BRASS: u32 = 0xefb85b;
const TIMBER: u32 = 0x663827;
const ROPE: u32 = 0xd8b47a;
/// Azimuths from local +Z towards +X.
const MAST: f32 = 3.6;
const SPRIT: f32 = 2.75;
const MAST_TOP: f32 = 8.84;
const SPRIT_TOP: f32 = 7.75;

const TALL: Sail = Sail {
    luff: MAST,
    sweep: 2.3,
    foot: (5.95, 6.2),
    head: (8.66, 7.95),
    taper: 0.55,
    belly: 0.36,
    glow: (0.42, 6.95),
};
const LOW: Sail = Sail {
    luff: SPRIT,
    sweep: -1.75,
    foot: (5.92, 6.02),
    head: (7.55, 6.85),
    taper: 0.5,
    belly: 0.3,
    glow: (0.45, 6.7),
};

/// Heights are given at the luff and the leech. `glow` marks where the lens
/// shines through, as a fraction across the cloth and a height.
struct Sail {
    luff: f32,
    sweep: f32,
    foot: (f32, f32),
    head: (f32, f32),
    taper: f32,
    belly: f32,
    glow: (f32, f32),
}

impl Sail {
    /// `u` runs from luff to leech and `v` from foot to head.
    fn at(&self, u: f32, v: f32) -> Vec3 {
        let low = mix(self.foot.0, self.foot.1, u);
        let y = mix(low, mix(self.head.0, self.head.1, u), v);
        let angle = self.luff + self.sweep * u * (1. - self.taper * v * v);
        let billow = self.belly * (PI * u).sin() * (PI * v).sin();
        polar(angle, rake(y) + billow, y)
    }

    fn cloth(&self, b: &mut B, columns: &[Strip], rows: &[Strip]) {
        for c in columns {
            for r in rows {
                let (u, v) = ((c.from + c.to) / 2., (r.from + r.to) / 2.);
                let far = ((u - self.glow.0) / 0.3).powi(2)
                    + ((self.at(u, v).y - self.glow.1) / 0.62).powi(2);
                // Seams stay opaque and draw dark lines across the lamplight.
                let (colour, mask) = if c.seam || r.seam {
                    (OCHRE, CANVAS)
                } else if far < 0.4 {
                    (0xd0a05f, GLOD)
                } else if far < 1. {
                    (0xb88a52, GLOD)
                } else {
                    (CREAM[c.panel % 2], CANVAS)
                };
                b.f(colour).mask(mask).duk(
                    self.at(c.from, r.from),
                    self.at(c.to, r.from),
                    self.at(c.to, r.to),
                    self.at(c.from, r.to),
                );
            }
        }
    }
}

struct Strip {
    from: f32,
    to: f32,
    panel: usize,
    seam: bool,
}

/// Split 0..1 into cloth panels, each ending in a narrow stitched seam.
/// The last seam doubles as the hem.
fn strips(panels: usize, parts: usize, seam: f32) -> Vec<Strip> {
    let mut out = Vec::with_capacity(panels * (parts + 1));
    for panel in 0..panels {
        let start = panel as f32 / panels as f32;
        let end = (panel + 1) as f32 / panels as f32;
        let stitch = end - seam;
        for k in 0..parts {
            out.push(Strip {
                from: mix(start, stitch, k as f32 / parts as f32),
                to: mix(start, stitch, (k + 1) as f32 / parts as f32),
                panel,
                seam: false,
            });
        }
        out.push(Strip {
            from: stitch,
            to: end,
            panel,
            seam: true,
        });
    }
    out
}

fn mix(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}

fn polar(angle: f32, r: f32, y: f32) -> Vec3 {
    vec3(r * angle.sin(), y, r * angle.cos())
}

/// Shared bend of masts and luffs: out over the rim, then in at the tip.
fn rake(y: f32) -> f32 {
    let t = (y - RIM) / 3.36;
    1.92 + 0.22 * (PI * t).sin() - 0.5 * t * t
}

pub(super) fn crown(b: &mut B, near: bool) {
    b.f(TIMBER).kon(Vec3::Y * RIM, 2.1, 2.06, 0.07, 10);
    lens(b, near);
    mast(b, MAST, MAST_TOP, 0.115, if near { 5 } else { 3 }, near);
    mast(b, SPRIT, SPRIT_TOP, 0.09, if near { 3 } else { 2 }, near);
    if near {
        TALL.cloth(b, &strips(4, 2, 0.018), &strips(2, 3, 0.024));
        LOW.cloth(b, &strips(3, 2, 0.022), &strips(2, 2, 0.034));
    } else {
        // Wider seams keep the ochre lines visible from a glider.
        TALL.cloth(b, &strips(3, 2, 0.04), &strips(1, 3, 0.06));
        LOW.cloth(b, &strips(2, 2, 0.06), &strips(1, 2, 0.09));
    }
    rigging(b, near);
    streamer(b, if near { 3 } else { 2 });
}

/// Stacked prisms separated by copper ledges. Bone 13 turns the lens and its
/// ribs around the tower axis, so the ribs sweep across the light.
fn lens(b: &mut B, near: bool) {
    b.f(COPPER)
        .mask(BRONS)
        .kon(Vec3::Y * (RIM + 0.05), 0.7, 0.42, 0.37, 8);
    b.f(COPPER)
        .mask(BRONS)
        .kon(Vec3::Y * (LENS + 0.84), 0.62, 0., 0.5, 8);
    b.ben(13, Vec3::ZERO, -99.);
    if near {
        lathe(
            b,
            &[
                (0.34, -0.86),
                (0.56, -0.80),
                (0.44, -0.58),
                (0.66, -0.52),
                (0.54, -0.30),
                (0.76, -0.24),
                (0.80, 0.),
                (0.76, 0.24),
                (0.54, 0.30),
                (0.66, 0.52),
                (0.44, 0.58),
                (0.56, 0.80),
                (0.34, 0.86),
            ],
        );
        for k in 0..3 {
            let a = k as f32 * TAU / 3.;
            let waist = polar(a, 0.84, LENS);
            b.f(COPPER)
                .mask(BRONS)
                .ror(polar(a, 0.6, LENS - 0.82), waist, 0.04, 0.05, 3)
                .ror(waist, polar(a, 0.6, LENS + 0.82), 0.05, 0.04, 3);
        }
    } else {
        lathe(
            b,
            &[
                (0.36, -0.86),
                (0.68, -0.50),
                (0.80, 0.),
                (0.68, 0.50),
                (0.36, 0.86),
            ],
        );
    }
    b.kropp();
}

/// Turn (radius, height) pairs around the tower axis, from the bottom up.
fn lathe(b: &mut B, profile: &[(f32, f32)]) {
    let q = |(r, y): (f32, f32), i: usize| polar((i % 8) as f32 * TAU / 8., r, LENS + y);
    for pair in profile.windows(2) {
        let (low, high) = (pair[0], pair[1]);
        let ledge = high.1 - low.1 < 0.1;
        let (colour, mask) = if ledge {
            (COPPER, BRONS)
        } else if low.1.abs().min(high.1.abs()) < 0.01 {
            (0xffe29a, GLOD)
        } else {
            (0xffb954, GLOD)
        };
        b.f(colour).mask(mask);
        for i in 0..8 {
            b.fyr(q(low, i), q(low, i + 1), q(high, i + 1), q(high, i));
        }
    }
}

fn mast(b: &mut B, angle: f32, top: f32, r: f32, parts: usize, near: bool) {
    let y = |k: usize| mix(RIM, top, k as f32 / parts as f32);
    let width = |k: usize| r * (1. - 0.5 * k as f32 / parts as f32);
    let at = |y: f32| polar(angle, rake(y), y);
    b.f(TIMBER);
    for k in 0..parts {
        b.ror(
            at(y(k)),
            at(y(k + 1)),
            width(k),
            width(k + 1),
            if near { 5 } else { 4 },
        );
    }
    b.f(BRASS).mask(BRONS).kon(at(top), 0.1, 0., 0.14, 5);
    if near {
        b.kon(at(RIM), r + 0.09, r + 0.05, 0.24, 6);
    }
}

fn rigging(b: &mut B, near: bool) {
    let tip = polar(MAST, rake(MAST_TOP), MAST_TOP);
    let sprit = polar(SPRIT, rake(SPRIT_TOP), SPRIT_TOP);
    let n = if near { 4 } else { 3 };
    // The upper yard bends with the head of the tall sail.
    b.f(TIMBER);
    edge(b, n, 0.045, n, |t| TALL.at(t, 1.));
    // One stay joins both masts and closes the silhouette at the back.
    b.f(ROPE)
        .ror(tip, sprit, if near { 0.02 } else { 0.032 }, 0.02, 3);
    if !near {
        return;
    }
    b.f(TIMBER);
    edge(b, 4, 0.05, 4, |t| TALL.at(t, 0.));
    b.f(ROPE);
    edge(b, 3, 0.03, 3, |t| LOW.at(t, 0.));
    edge(b, 4, 0.026, 3, |t| TALL.at(1., t));
    let deck = |angle: f32| polar(angle, 2.02, RIM + 0.05);
    for (from, to) in [
        (tip, TALL.at(1., 1.)),
        (tip, deck(3.15)),
        (sprit, deck(3.2)),
        (TALL.at(1., 0.), deck(6.02)),
        (LOW.at(1., 1.), deck(0.78)),
    ] {
        b.ror(from, to, 0.02, 0.02, 3);
    }
}

fn edge(b: &mut B, parts: usize, r: f32, sides: usize, at: impl Fn(f32) -> Vec3) {
    for k in 0..parts {
        let (from, to) = (k as f32 / parts as f32, (k + 1) as f32 / parts as f32);
        b.ror(at(from), at(to), r, r, sides);
    }
}

/// The streamer takes the dye of the instance. Its hoist stays fixed to the
/// mast while bone 6 moves the loose cloth.
fn streamer(b: &mut B, parts: usize) {
    let hoist = polar(MAST, rake(8.55), 8.55);
    let first = b.nat.p.len();
    let at = |k: usize, side: f32| {
        let t = k as f32 / parts as f32;
        let wave = 0.09 * (1.5 * PI * t).sin();
        let half = 0.2 - 0.13 * t;
        hoist + vec3(1.5 * t, wave - 0.32 * t + side * half, -0.2 * t)
    };
    b.f(0xffebce).mask(TYG);
    for k in 0..parts {
        b.duk(at(k, -1.), at(k + 1, -1.), at(k + 1, 1.), at(k, 1.));
    }
    // Vertices follow in the order they were added, two triangles per face.
    // Compare in mesh space, since the caller may have moved the crown.
    let fixed = [b.m.p(at(0, -1.)), b.m.p(at(0, 1.))];
    for i in first..b.nat.p.len() {
        if fixed.iter().all(|p| p.distance(b.nat.p[i]) > 0.001) {
            b.nat.uv[i][0] = 6.;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn crown_stays_in_bounds_and_keeps_its_outline_at_a_distance() {
        let mut count = [0; 2];
        let mut size = [(0f32, 0f32); 2];
        for (lod, near) in [false, true].into_iter().enumerate() {
            let mut b = B::ny();
            crown(&mut b, near);
            let mesh = &b.nat;
            count[lod] = mesh.p.len() / 3;
            for p in &mesh.p {
                assert!(p.is_finite() && p.y > 5.5, "{p}");
                size[lod].0 = size[lod].0.max(p.x.hypot(p.z));
                size[lod].1 = size[lod].1.max(p.y);
            }
            assert!(mesh.n.iter().all(|n| n.is_normalized()));
            for mask in [CANVAS, GLOD, BRONS, TYG] {
                assert!(mesh.uv.iter().any(|u| u[1] == mask));
            }
            assert!(size[lod].0 <= 2.5 && size[lod].1 <= 9., "{size:?}");
            // The tall sail rises well above the low one on the other side.
            let cloth = |side: f32| {
                (0..mesh.p.len())
                    .filter(|&i| mesh.uv[i][1] == CANVAS && mesh.p[i].x * side > 1.)
                    .map(|i| mesh.p[i].y)
                    .fold(0., f32::max)
            };
            assert!(cloth(-1.) > cloth(1.) + 0.6);
        }
        eprintln!("Sail crown triangles {count:?}, radius and top {size:?}");
        assert!(count[0] < 600 && count[1] < 1500, "{count:?}");
        assert!((size[0].0 - size[1].0).abs() < 0.12);
        assert!((size[0].1 - size[1].1).abs() < 0.01);
    }
}
