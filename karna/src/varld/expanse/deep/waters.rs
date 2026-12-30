//! Underfold drainage follows seams exposed in the side of a chamber or
//! cut by a haul gallery. The basin, banks, chemistry and moving water
//! share a cross-section in absolute metres, independent of tile order.
use super::{SIGHTS, chamber_bearing, passage, reach, roads, substrate};
use crate::brus::{brus, lerp, mjuk};
use crate::kemi::Mark;
use glam::Vec2;
use std::collections::HashMap;
use std::f32::consts::PI;
use std::sync::OnceLock;

#[derive(Clone, Copy, Debug)]
pub struct Sample {
    pub level: f32,
    pub current: Vec2,
    pub hot: bool,
    pub lava: bool,
    edge: f32,
    depth: f32,
    bed: Source,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Source {
    Melt,
    Brine,
    Seep,
    Thermal,
    Fissure,
}

#[derive(Debug)]
pub struct Course {
    pub hot: bool,
    pub lava: bool,
    source: Source,
    head: Vec2,
    axis: Vec2,
    span: f32,
    bend: f32,
    width: f32,
    basin: f32,
    rise: f32,
    level: f32,
    lo: Vec2,
    hi: Vec2,
}

const RIM: f32 = 12.;
const BLEND: f32 = 44.;

impl Course {
    fn new(a: Vec2, b: Vec2, source: Source, bend: f32, width: f32, basin: f32) -> Self {
        // Survey the undisturbed rock before cutting any channels. Both
        // endpoints are independent of changes to the water above.
        let floor = |p| super::dry_height(p, reach::dry_height(p));
        let (ha, hb) = (floor(a), floor(b));
        let (head, end) = if ha >= hb { (a, b) } else { (b, a) };
        let span = a.distance(b);
        let rise = (ha - hb).abs().clamp(2.4, span * 0.17);
        let level = ((ha + hb - rise) * 0.5 - 1.6).clamp(-764., -414. - rise);
        let extent = Vec2::splat(1.45 * bend.abs() + basin + BLEND);
        Self {
            hot: source == Source::Thermal,
            lava: source == Source::Fissure,
            source,
            head,
            axis: (end - head) / span,
            span,
            bend,
            width,
            basin,
            rise,
            level,
            lo: a.min(b) - extent,
            hi: a.max(b) + extent,
        }
    }

    /// From the seep or open fault (0) to the level basin (1).
    pub fn at(&self, t: f32) -> Vec2 {
        let phase = PI * t;
        self.head
            + self.axis * (self.span * t)
            + self.axis.perp() * self.bend * (phase.sin() + 0.42 * (2. * phase).sin())
    }

    fn station(&self, p: Vec2) -> f32 {
        ((p - self.head).dot(self.axis) / self.span).clamp(0., 1.)
    }

    fn level_at(&self, t: f32) -> f32 {
        self.level + self.rise * mjuk(0.84, 0.07, t)
    }

    // The host and the client intersect the same two-metre triangles.
    // Evaluating the continuous curve inside a triangle can freeze a dry
    // bank or thaw a traveller just outside the rendered mineral water.
    fn waterline(&self, p: Vec2, t: f32) -> f32 {
        let grid = (p * 0.5).floor() * 2.;
        if self.lava || grid == p {
            return self.level_at(t);
        }
        let uv = (p - grid) * 0.5;
        let levels = [Vec2::ZERO, Vec2::X, Vec2::Y, Vec2::ONE]
            .map(|offset| self.level_at(self.station(grid + offset * 2.)));
        crate::varld::Bit::triangle(levels, uv.x, uv.y)
    }

    fn survey(&self, p: Vec2) -> Option<Sample> {
        if p.cmplt(self.lo).any() || p.cmpgt(self.hi).any() {
            return None;
        }
        let t = self.station(p);
        let offset = p - self.at(t);
        let phase = PI * t;
        let slope = self.bend * PI / self.span * (phase.cos() + 0.84 * (2. * phase).cos());
        let tangent = (self.axis + self.axis.perp() * slope).normalize();
        let head = mjuk(0.23, 0.06, t);
        // Keep the terminal pool level even on a short, steep arm.
        let pocket = mjuk(0.68, 0.95, t);
        let radius = lerp(self.width + head * 2.7, self.basin, pocket);
        let edge = offset.length() - radius;
        if edge > BLEND {
            return None;
        }
        let level = self.waterline(p, t);
        let depth = match self.source {
            Source::Fissure => 0.26 + 0.12 * pocket,
            Source::Thermal => 0.52 + 0.28 * pocket,
            Source::Brine => 0.69 + 0.15 * head + 1.25 * pocket,
            Source::Melt | Source::Seep => 0.77 + 0.35 * head + 3.4 * pocket,
        };
        // Flow stops against the solid rim of the fault and in the sump.
        let drift = (0.31 + 7.5 * self.rise / self.span)
            * mjuk(0., -self.width, edge)
            * mjuk(0.03, 0.2, t)
            * mjuk(0.84, 0.66, t);
        let current = tangent * drift * if self.lava { 0.17 } else { 1. };
        Some(Sample {
            level,
            current,
            hot: self.hot,
            lava: self.lava,
            edge,
            depth,
            bed: self.source,
        })
    }
}

// One hydrographic profile for each chamber, in the order of SIGHTS.
// Offsets are measured past the two concealed shelves along the exposed
// formation. The final two lengths are stream and terminal pool radii.
fn chambers() -> Vec<Course> {
    use Source::*;
    [
        (Melt, 181., 14., 6., 21.),     // The Snuffed Wick, beneath the ice rib
        (Brine, 145., -9., 5., 14.),    // The Salt Knife
        (Thermal, 121., 8., 6., 18.),   // The Cold Kiln, flooded hearth
        (Seep, 217., -24., 8., 35.),    // The Joined Keels
        (Melt, 242., 23., 6., 20.),     // Broken Strings
        (Brine, 193., -21., 6., 25.),   // The Inverted Cup
        (Fissure, 212., 17., 7., 27.),  // The Clinker Ring, open basalt trough
        (Seep, 274., 36., 7., 24.),     // Larkwood's Roots
        (Thermal, 142., -8., 5., 15.),  // Summer Steps, a thaw below the ice
        (Brine, 185., 8., 5., 19.),     // The White Shelf
        (Fissure, 149., -13., 6., 16.), // The Black Curtain
        (Seep, 328., 31., 8., 48.),     // The Lantern Pool
        (Thermal, 136., 13., 5., 16.),  // The Hammer Scar
        (Brine, 116., -9., 5., 13.),    // The Three Prongs
        (Fissure, 226., 17., 6., 21.),  // The Hooked Rift
        (Seep, 247., -25., 8., 32.),    // The Pith
    ]
    .into_iter()
    .enumerate()
    .map(|(i, (source, length, bend, width, basin))| {
        let axis = chamber_bearing(i);
        let a = SIGHTS[i].1 + axis * 308.;
        Course::new(a, a + axis * length, source, bend, width, basin)
    })
    .collect()
}

// The crew follows a gently graded haul road, so its transverse cuts
// expose perched water. A low pocket on the downhill side collects
// runoff. Reject dry shelves, reversed slopes and any crossing gallery.
fn side_cuts(courses: &mut Vec<Course>) {
    use Source::*;
    for road in roads() {
        // Survey independent stretches. Never feed an offset affected by
        // float rounding back into the next kilometre of the gallery.
        for stretch in 0..(road.length() / 6900.) as usize {
            let anchor = 3450. + 6900. * stretch as f32;
            let station = |d| road.point(d / road.length());
            let score = |d| {
                let p = station(d);
                super::strata(p)
            };
            let d = [anchor - 1630., anchor, anchor + 1630.]
                .into_iter()
                .min_by(|&a, &b| score(a).total_cmp(&score(b)))
                .unwrap();
            let at = station(d);
            let grain = brus(at.x / 390., at.y / 340.);
            let axis = (station(d + 20.) - at).normalize();
            if at.length() < 11200. {
                continue;
            }
            let fold = brus(at.x / 5000., at.y / 3400.);
            let side = if fold > 0.5 { 1. } else { -1. };
            let across = axis.perp() * side;
            let a = at + across * 119.;
            let b = at + across * (229. + 103. * grain) + axis * (fold - 0.5) * 133.;
            // The rock that feeds the seep can differ from the grit
            // brought along the road by the passing freight crews.
            let beds = substrate::beds(b, None);
            let source = if beds.z > 0.5 {
                if grain > 0.65 { Fissure } else { Thermal }
            } else if beds.x > 0.5 {
                if fold < 0.21 { Thermal } else { Melt }
            } else if beds.y > 0.5 {
                if grain < 0.45 {
                    continue;
                }
                Brine
            } else {
                Seep
            };
            let cut = Course::new(
                a,
                b,
                source,
                39. * (grain - 0.5),
                4.8 + 2.6 * fold,
                12. + 19. * grain,
            );
            if cut.head != b || cut.rise <= 2.4 {
                continue;
            }
            let clear = (0..=10).all(|n| passage(cut.at(n as f32 / 10.)) > 90.);
            if clear {
                courses.push(cut);
            }
        }
    }
}

const CELL: f32 = 1024.;
struct Chart {
    runs: Vec<Course>,
    cells: HashMap<(i32, i32), Vec<usize>>,
}

fn cell(p: Vec2) -> (i32, i32) {
    ((p.x / CELL).floor() as i32, (p.y / CELL).floor() as i32)
}

fn chart() -> &'static Chart {
    static CHART: OnceLock<Chart> = OnceLock::new();
    CHART.get_or_init(|| {
        let mut runs = chambers();
        side_cuts(&mut runs);
        let mut cells = HashMap::<_, Vec<_>>::new();
        for (i, c) in runs.iter().enumerate() {
            let (x, z) = cell(c.lo);
            let (xx, zz) = cell(c.hi);
            for j in z..=zz {
                for k in x..=xx {
                    cells.entry((k, j)).or_default().push(i);
                }
            }
        }
        Chart { runs, cells }
    })
}

pub fn courses() -> &'static [Course] {
    &chart().runs
}

pub fn near_tile(origin: Vec2, size: f32) -> bool {
    let end = origin + Vec2::splat(size);
    courses()
        .iter()
        .any(|c| origin.cmple(c.hi).all() && end.cmpge(c.lo).all())
}

fn profile(p: Vec2) -> Option<Sample> {
    let chart = chart();
    chart
        .cells
        .get(&cell(p))?
        .iter()
        .find_map(|&i| chart.runs[i].survey(p))
}

/// A dry rim supports mesh clipping. Compare the actual triangle height
/// against level before applying the contact effect.
pub fn sample(p: Vec2) -> Option<Sample> {
    profile(p).filter(|s| s.edge <= RIM)
}

pub(super) fn carve(p: Vec2, floor: f32) -> f32 {
    let Some(s) = profile(p) else {
        return floor;
    };
    let rim = 1.5 + 0.8 * brus(p.x / 19., p.y / 23.);
    let relief = if s.edge < 0. {
        -s.depth * mjuk(0., -3.8, s.edge)
    } else {
        rim * mjuk(0., 4.6, s.edge)
    };
    lerp(s.level + relief, floor, mjuk(RIM, BLEND, s.edge))
}

pub(super) fn ground(p: Vec2, h: f32, ny: f32) -> Option<(Mark, u32)> {
    let s = sample(p)?;
    if h < s.level {
        return Some(if s.lava {
            (Mark::Lava, 0xff6214)
        } else {
            (Mark::Vatten, 0x457683)
        });
    }
    if s.edge > 6. || ny < 0.72 {
        return None;
    }
    Some(match s.bed {
        Source::Fissure if s.edge < 3. => (Mark::Sten, 0x372e38),
        Source::Fissure => (Mark::Aska, 0x5b3933),
        Source::Thermal => (Mark::Mineral, 0x82b7a3),
        Source::Brine => (Mark::Sand, 0xe2d5b8),
        Source::Melt => (Mark::Grus, 0x798c9f),
        Source::Seep if s.edge < 2.8 => (Mark::Lera, 0x79594c),
        Source::Seep => (Mark::Torv, 0x504139),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{expanse::deep, under_floor};

    #[test]
    fn wet_courses_have_continuous_downhill_arms_and_protected_galleries() {
        let mut hot = 0;
        let mut lava = 0;
        for (i, c) in courses().iter().enumerate() {
            let mouth = c.at(0.94);
            if i < SIGHTS.len() {
                println!(
                    "{} {:?}, {:?} to {:?}, pool {:?} {} m",
                    SIGHTS[i].0,
                    c.source,
                    c.at(0.),
                    c.at(1.),
                    mouth,
                    under_floor(mouth.x, mouth.y)
                );
            }
            hot += usize::from(c.hot);
            lava += usize::from(c.lava);
            let mut last = f32::INFINITY;
            let steps = c.span.ceil() as i32;
            for k in 0..=steps {
                let t = k as f32 / steps as f32;
                let p = c.at(t);
                let s = sample(p).expect("continuous waterline");
                let h = under_floor(p.x, p.y);
                assert!(s.level <= last + 0.001, "{i} at {p:?} uphill");
                assert!(h < s.level - 0.1, "{i} at {p:?} dry {h} m at {}", s.level);
                let tag = deep::ground(p, h, 1.).0;
                assert_eq!(
                    tag,
                    if c.lava { Mark::Lava } else { Mark::Vatten },
                    "{i} at {p:?}"
                );
                if t > 0.10 && t < 0.7 {
                    assert!(s.current.dot(c.axis) > 0., "{i} stagnant");
                }
                if t > 0.9 {
                    assert_eq!(s.current, Vec2::ZERO);
                }
                last = s.level;
                assert!(
                    passage(p) > s.depth + c.basin + BLEND + 6.,
                    "{i} overlaps a gallery"
                );
            }
        }
        println!(
            "{} courses, {hot} geothermal, {lava} basalt",
            courses().len()
        );
        assert!(hot >= 3 && lava >= 3 && courses().len() > SIGHTS.len());
    }

    #[test]
    fn both_banks_meet_the_rendered_water_triangle_and_only_hot_water_thaws() {
        use crate::{
            varld::{deep_water, thermal},
            vec3,
        };
        let mut wet = 0;
        let mut dry = 0;
        for c in courses().iter().filter(|c| !c.lava) {
            for step in 0..=20 {
                let t = step as f32 / 20.;
                let centre = c.at(t);
                let width = -sample(centre).unwrap().edge;
                for side in [-1., 1.] {
                    for d in [-1., -0.1, 0., 0.1, 1.] {
                        let p = centre + c.axis.perp() * side * (width + d);
                        let a = (p * 0.5).floor() * 2.;
                        let f = (p - a) * 0.5;
                        let mark = |v| sample(a + v * 2.).unwrap().level;
                        let b = mark(Vec2::X);
                        let e = mark(Vec2::Y);
                        let shown = if f.x + f.y < 1. {
                            mark(Vec2::ZERO) * (1. - f.x - f.y) + b * f.x + e * f.y
                        } else {
                            mark(Vec2::ONE) * (f.x + f.y - 1.) + b * (1. - f.y) + e * (1. - f.x)
                        };
                        let ground = vec3(p.x, under_floor(p.x, p.y), p.y);
                        let actual = deep_water(ground).unwrap();
                        assert!((actual - shown).abs() < 0.0003, "{p:?} {actual} {shown}");
                        if actual > ground.y {
                            wet += 1;
                        } else {
                            dry += 1;
                        }
                        assert_eq!(
                            thermal(ground),
                            (c.hot && actual > ground.y).then_some(Mark::Vatten)
                        );
                        assert_eq!(thermal(ground.with_y(330.)), None);
                    }
                }
            }
        }
        assert!(wet > 10000 && dry > 10000);
    }

    #[test]
    fn source_pool_and_banks_are_tile_independent() {
        for c in courses() {
            for t in [0., 0.35, 0.96, 1.] {
                let p = c.at(t);
                let origin = (p / 64.).floor() * 64.;
                assert!(near_tile(origin, 64.));
                let s = sample(p).unwrap();
                for side in [-1., 1.] {
                    let q = p + c.axis.perp() * side * (-s.edge + 5.);
                    let shore = sample(q).unwrap();
                    let h = under_floor(q.x, q.y);
                    assert!(h > shore.level, "{:?} at {q:?}", c.source);
                    let mark = deep::ground(q, h, 1.).0;
                    assert!(!matches!(mark, Mark::Lava | Mark::Vatten));
                }
            }
        }
    }
}
