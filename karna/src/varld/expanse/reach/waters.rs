//! Runoff for the outer Reach. The catchment graph is generated once, from
//! the original relief. Streaming a tile never decides where a stream ends.
use super::{SIGHTS, bedrock, climate, dry_height};
use crate::brus::{lerp, mjuk};
use glam::{Vec2, vec2};
use std::sync::OnceLock;
mod drainage;
#[cfg(test)]
mod tests;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Head {
    Spring,
    Ice,
    Rain,
    Hot,
    Fissure,
    Tributary,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Outlet {
    Sea,
    Lake,
    Fen,
    Join,
    Crust,
}

#[derive(Debug, Clone, Copy)]
pub struct Run {
    pub from: Vec2,
    pub to: Vec2,
    pub high: f32,
    pub low: f32,
    pub head: Head,
    pub outlet: Outlet,
    /// Run index following this one at a confluence.
    pub next: Option<usize>,
    width: f32,
    bend: f32,
    fall: f32,
}

#[derive(Clone, Copy, Debug)]
pub struct Sample {
    pub level: f32,
    pub current: Vec2,
    pub hot: bool,
    pub lava: bool,
    pub glacier: bool,
    pub marsh: bool,
    pub cascade: f32,
    pub lip: f32,
    depth: f32,
    fade: f32,
    mouth: f32,
}

// Index short parts of each reach. No 800 km height map in memory.
const CELL: f32 = 512.;
const SIDE: i32 = 1564;
fn square(p: Vec2) -> glam::IVec2 {
    (p / CELL).floor().as_ivec2()
}
fn key(p: glam::IVec2) -> i32 {
    p.y * SIDE + p.x
}
struct Chart {
    runs: Vec<Run>,
    bins: std::collections::HashMap<i32, Vec<u32>>,
}

impl Run {
    pub fn length(&self) -> f32 {
        self.from.distance(self.to)
    }
    pub fn has_fall(&self) -> bool {
        self.fall > 0.
    }
    // A bend and a second, shorter meander. The displacement vanishes
    // at both ends, keeping tributaries pinned to the same junction.
    pub fn at(&self, t: f32) -> Vec2 {
        if t == 1. {
            return self.to;
        }
        let d = self.to - self.from;
        let x = t * std::f32::consts::TAU;
        let walk = x.sin() + 0.36 * (x * 2.0 + self.high).sin() + 0.14 * (x * 5.0).sin();
        self.from + d * t + d.normalize().perp() * self.bend * (4. * t * (1. - t)) * walk
    }
    fn tail(&self) -> f32 {
        match self.outlet {
            Outlet::Lake => (self.length() * 0.16).min(108.),
            Outlet::Fen => (self.length() * 0.21).min(135.),
            Outlet::Sea => 26.,
            Outlet::Crust => 12.,
            Outlet::Join => 0.,
        }
    }
    fn cross(&self, p: Vec2, best: f32) -> Option<(f32, f32, Vec2)> {
        let d = self.to - self.from;
        let t = ((p - self.from).dot(d) / d.length_squared()).clamp(0., 1.);
        let offset = p - self.at(t);
        let dist = offset.length_squared();
        if dist >= best {
            return None;
        }
        Some((t, dist, offset))
    }
    fn profile(&self, t: f32, offset: Vec2) -> Sample {
        let length = self.length();
        let along = t * length;
        let left = (1. - t) * length;
        let tail = self.tail();
        let distance = offset.length();
        let source = self.head != Head::Tributary;
        let lava = self.head == Head::Fissure;
        let tangent =
            (self.at((t + 0.001).min(1.)) - self.at((t - 0.001).max(0.))).normalize_or_zero();
        let drop = self.high - self.low;
        let lip = (t - 0.54) * length;
        let spill = mjuk(-3., 3., lip);
        let cascade = mjuk(9., 2., lip.abs()) * self.fall;
        let still = matches!(self.outlet, Outlet::Lake | Outlet::Fen | Outlet::Crust);
        let pool = if still {
            mjuk(tail * 1.65, tail * 0.52, left)
        } else {
            0.
        };
        let inlet = if source { mjuk(26., 5., along) } else { 0. };
        let ramp = mjuk(if source { 11. } else { 0. }, length - tail * 0.92, along);
        let level = if ramp == 1. && spill == 1. {
            self.low
        } else {
            (self.high - ((drop - self.fall) * ramp + self.fall * spill)).clamp(self.low, self.high)
        };
        let mouth = if self.outlet == Outlet::Sea {
            mjuk(160., 0., left)
        } else {
            0.
        };
        let marsh = self.outlet == Outlet::Fen && pool > 0.22;
        // A shared neck at a confluence keeps both incoming banks flush
        // with the receiving stream, including its bed and dry shoulders.
        let mut channel = self.width;
        let phase = if source {
            along
        } else {
            along * mjuk(16., 80., along)
        };
        let mut width = channel * (1. + 0.11 * (phase * 0.045 + self.low).sin());
        if let Some(j) = self.next
            && left < 80.
        {
            let below = &runs()[j];
            let weight = mjuk(80., 16., left);
            channel = lerp(channel, below.width, weight);
            width = lerp(width, below.width * (1. + 0.11 * below.low.sin()), weight);
        }
        let width = width + 4. * inlet + 8. * mouth + pool * tail * 0.56;
        let lip_distance = distance - width;
        let fen = self.outlet == Outlet::Fen;
        let peat = if fen { mjuk(0., 0.4, pool) } else { 0. };
        let depth = if lava {
            0.08
        } else {
            let neck = (channel * 0.19).clamp(0.74, 4.1);
            let bed = lerp(neck, if fen { 0.67 } else { 5.4 }, pool);
            bed + 0.65 * inlet + mouth * 4. + cascade.min(2.) * 0.36
        };
        // Ease the bog shelf into the stream. Its material boundary
        // must never double as a step in the collision surface.
        let shelf = lerp((width * 0.48).clamp(4.5, 12.), 24., peat);
        let mut bed = lerp(
            -depth,
            lerp(1.7, 0.59, peat),
            mjuk(-shelf.min(width * 0.73), shelf, lip_distance),
        );
        let mut inland = lip_distance;
        let mut ice = false;
        if self.head == Head::Ice && t == 0. {
            let behind = -offset.dot(tangent);
            let side = offset.perp_dot(tangent);
            // Give the whole tongue a graded apron. A sharp ellipse here
            // used to reveal the uncut cliff directly under the ice rim.
            let edge = vec2(behind - behind.clamp(0., 86.), side).length() - 23.;
            inland = lerp(inland, inland.min(edge), mjuk(0., 18., behind));
            let x = (behind - 44.) / 43.;
            let y = side / (20. + 1.5 * (behind * 0.21).sin());
            let cap = (1. - x * x - y * y).max(0.).powi(2) * mjuk(3., 12., behind);
            let top = 2.8 + behind * 0.10 + 0.55 * (behind * 0.7 + side * 0.18).sin();
            bed += cap * top;
            ice = cap > 0.001 && bed > 0.;
        }
        let fade = mjuk(shelf + if lava { 28. } else { 64. }, shelf + 1., inland);
        let drift = (0.32 + 0.014 * self.width + drop / length * 16. + cascade * 0.23).min(1.94)
            * mjuk(width + 1., width * 0.38, distance)
            * (1. - 0.87 * inlet)
            * (1. - pool)
            * (1. - mouth);
        Sample {
            level,
            current: if lava || ice {
                Vec2::ZERO
            } else {
                tangent * drift
            },
            hot: self.head == Head::Hot && along < 27.,
            lava,
            glacier: ice,
            marsh,
            cascade,
            lip: lip_distance,
            depth: bed,
            fade,
            mouth,
        }
    }
}

impl Sample {
    fn carve(self, original: f32) -> f32 {
        let bed = self.level + self.depth;
        if self.mouth > 0. {
            // A tidal fan may remove a bar. It must not lift the sea bed.
            return lerp(
                original,
                lerp(bed, bed.min(original), mjuk(0., 0.45, self.mouth)),
                self.fade,
            );
        }
        lerp(original, bed, self.fade)
    }
}

fn chart() -> &'static Chart {
    static DATA: OnceLock<Chart> = OnceLock::new();
    DATA.get_or_init(|| {
        let runs = drainage::network();
        let mut bins = std::collections::HashMap::<i32, Vec<u32>>::new();
        for (i, r) in runs.iter().enumerate() {
            let apron = if r.head == Head::Ice { 180. } else { 125. };
            let pad = Vec2::splat(apron + r.width + r.tail() * 0.60 + r.bend.abs() * 1.55);
            let a = square(r.from.min(r.to) - pad);
            let b = square(r.from.max(r.to) + pad);
            for y in a.y..=b.y {
                for x in a.x..=b.x {
                    bins.entry(key(glam::ivec2(x, y)))
                        .or_default()
                        .push(i as u32);
                }
            }
        }
        Chart { runs, bins }
    })
}

pub fn runs() -> &'static [Run] {
    &chart().runs
}

pub fn nearest(p: Vec2) -> Option<(&'static Run, f32, Vec2)> {
    if p.abs().max_element() <= 4000. {
        return None;
    }
    let chart = chart();
    let mut best = 205. * 205.;
    let mut hit = None;
    for &id in chart.bins.get(&key(square(p)))? {
        let r = &chart.runs[id as usize];
        if let Some((t, sq, offset)) = r.cross(p, best) {
            best = sq;
            // The new channel owns the current at a shared vertex.
            hit = Some(match r.next {
                Some(next) if t == 1. && sq == 0. => (&chart.runs[next], 0., offset),
                _ => (r, t, offset),
            });
        }
    }
    hit
}

fn profile(p: Vec2) -> Option<Sample> {
    let (r, t, d) = nearest(p)?;
    let s = r.profile(t, d);
    (s.fade > 0. || s.glacier).then_some(s)
}

/// 0 on a bank, 1 where no channel can feel a change in the land.
pub(super) fn dry_margin(p: Vec2) -> f32 {
    nearest(p).map_or(1., |(r, t, d)| (1. - r.profile(t, d).fade) * mjuk(90., 205., d.length()))
}

pub fn near_tile(origin: Vec2, size: f32) -> bool {
    let hi = origin + Vec2::splat(size);
    if origin.abs().max_element() + size <= 4000. {
        return false;
    }
    let a = square(origin);
    let b = square(hi);
    let data = chart();
    for y in a.y..=b.y {
        for x in a.x..=b.x {
            if let Some(ids) = data.bins.get(&key(glam::ivec2(x, y))) {
                for id in ids {
                    let r = &data.runs[*id as usize];
                    let mid = origin + Vec2::splat(size * 0.5);
                    let apron = if r.head == Head::Ice { 180. } else { 96. };
                    let radius =
                        size * 0.71 + apron + r.width + r.tail() * 0.6 + r.bend.abs() * 1.55;
                    let axis = r.to - r.from;
                    let closest = r.from
                        + axis * ((mid - r.from).dot(axis) / axis.length_squared()).clamp(0., 1.);
                    if closest.distance_squared(mid) < radius * radius {
                        return true;
                    }
                }
            }
        }
    }
    false
}

pub(super) fn carve(p: Vec2, h: f32) -> f32 {
    let Some((r, t, offset)) = nearest(p) else {
        return h;
    };
    let bed = r.profile(t, offset).carve(h);
    // Several feeders may enter the same zero contour. The nearest
    // centreline can switch in the middle of a fan. Feather their beds
    // across the bisector without altering a channel's own centreline.
    if r.low != 0. || p.distance_squared(r.to) >= 210. * 210. {
        return bed;
    }
    let distance = offset.length();
    let overlap = mjuk(2., 8., distance) * mjuk(210., 162., p.distance(r.to));
    if overlap == 0. {
        return bed;
    }
    let data = chart();
    let mut total = bed;
    let mut weight = 1.;
    for &idx in &data.bins[&key(square(p))] {
        let other = &data.runs[idx as usize];
        if std::ptr::eq(r, other) || other.low != 0. || p.distance_squared(other.to) >= 210. * 210.
        {
            continue;
        }
        let Some((u, sq, d)) = other.cross(p, (distance + 18.).powi(2)) else {
            continue;
        };
        let w =
            overlap * mjuk(18., 0., sq.sqrt() - distance) * mjuk(210., 162., p.distance(other.to));
        total += w * other.profile(u, d).carve(h);
        weight += w;
    }
    total / weight
}

pub fn sample(p: Vec2) -> Option<Sample> {
    profile(p).filter(|s| s.fade >= 0.999)
}

pub fn ground(p: Vec2, h: f32, ny: f32) -> Option<(crate::kemi::Mark, u32)> {
    use crate::kemi::Mark::*;
    let s = super::contact(p)?;
    if s.glacier && h >= s.level {
        return Some((Sno, 0x93d4e4));
    }
    if h < s.level {
        return Some(if s.lava {
            (Lava, 0xfa5612)
        } else {
            (Vatten, 0x47787b)
        });
    }
    if s.lava {
        return Some((Sten, 0x352e39));
    }
    if s.hot {
        return Some((Mineral, 0xdbbc80));
    }
    if s.marsh {
        return Some(if h - s.level < 0.24 {
            (Lera, 0x665038)
        } else {
            (Torv, 0x544b35)
        });
    }
    if ny < 0.74 {
        return Some((Sten, 0x827c74));
    }
    if s.mouth > 0.3 {
        return Some((Sand, 0xe5ca84));
    }
    Some(if s.current.length() > 0.5 || ny < 0.93 {
        (Grus, 0x8e8477)
    } else {
        (Lera, 0x977153)
    })
}

// Broad, opposing gyres between the four coasts. The navigable shallows
// taper to still water before a character puts a foot on the beach.
pub fn sea_current(p: Vec2) -> Vec2 {
    let q = p * 0.000024;
    vec2(q.y.sin() * q.x.cos(), -q.x.sin() * q.y.cos()) * (0.39 * mjuk(6100., 11000., p.length()))
}
