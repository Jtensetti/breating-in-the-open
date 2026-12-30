//! The old lift shafts predate the four longer journeys. Follow the
//! unworked rock between the coastal basins and cut a broad sloping
//! exit through the steep rim. The shaft lock and pressure rules stay put.
use super::{Grit, roads};
use crate::brus::{lerp, mjuk};
use crate::kemi::Mark;
use crate::varld::{LOCAL_HALF, YTTRE, segavst, underfold};
use glam::Vec2;
use std::sync::OnceLock;

pub struct Apron {
    pub path: [Vec2; 9],
    pub grit: Grit,
    pub port: usize,
    lo: Vec2,
    hi: Vec2,
    landing: f32,
}

pub fn aprons() -> &'static [Apron; 4] {
    static ALL: OnceLock<[Apron; 4]> = OnceLock::new();
    ALL.get_or_init(|| {
        // Along and across the seaward axis, in metres from the lower quay.
        // Leave the six existing work lanes open on their inland side.
        let turns = [
            // Hullfast. Keep the rescue sled on the far side of the whale ribs.
            (
                0,
                [
                    (58., -10.),
                    (117., -158.),
                    (122., -386.),
                    (237., -746.),
                    (516., -850.),
                    (739., -908.),
                    (1039., -851.),
                ],
            ),
            // Easting. Loaded sailcloth turns wide beyond the knife edge.
            (
                2,
                [
                    (66., 15.),
                    (140., 199.),
                    (107., 412.),
                    (191., 747.),
                    (538., 886.),
                    (855., 912.),
                    (1098., 1145.),
                ],
            ),
            // Greasewater. The narrow inspection way falls away from the mill.
            (
                6,
                [
                    (73., 6.),
                    (154., -180.),
                    (92., -339.),
                    (217., -694.),
                    (505., -852.),
                    (747., -928.),
                    (1075., -642.),
                ],
            ),
            // White Pippin. Bring long timber down in sweeping bends.
            (
                8,
                [
                    (63., 25.),
                    (105., 206.),
                    (94., 497.),
                    (197., 743.),
                    (505., 856.),
                    (829., 959.),
                    (1036., 1328.),
                ],
            ),
        ];
        std::array::from_fn(|i| {
            let (port, bends) = turns[i];
            let start = YTTRE[port].mitt;
            let axis = start.normalize();
            let exit = roads()[4 + i];
            let mut path = [start; 9];
            for (p, (x, y)) in path[1..8].iter_mut().zip(bends) {
                *p = start + x * axis + y * axis.perp();
            }
            path[8] = exit.point(0.);
            let lo = path.into_iter().fold(start, Vec2::min);
            let hi = path.into_iter().fold(start, Vec2::max);
            // station_grade samples the old floor directly. Calling
            // regional_lifts here would recursively enter the height field.
            Apron {
                path,
                port,
                grit: exit.grit,
                lo,
                hi,
                landing: underfold::station_grade(start, 0.),
            }
        })
    })
}

impl Apron {
    pub fn overlaps(&self, lo: Vec2, hi: Vec2) -> bool {
        let edge = Vec2::splat(7.);
        self.path
            .windows(2)
            .any(|s| s[0].min(s[1]).cmple(hi + edge).all() && s[0].max(s[1]).cmpge(lo - edge).all())
    }
    fn distance(&self, p: Vec2) -> f32 {
        if (p - p.clamp(self.lo, self.hi)).length_squared() > 48. * 48. {
            return f32::INFINITY;
        }
        self.path
            .windows(2)
            .map(|s| segavst(p, s[0], s[1]))
            .fold(f32::INFINITY, f32::min)
    }
    pub fn wear(&self, p: Vec2) -> f32 {
        let d = self.distance(p);
        if d >= 6. || p.abs().max_element() > LOCAL_HALF {
            return 0.;
        }
        let width = match self.grit {
            Grit::Slate => 4.6,
            Grit::Salt => 5.3,
            Grit::Cinder => 3.4,
            Grit::Silt => 5.8,
        };
        mjuk(width, width - 1.6, d) * mjuk(3., 9., p.distance(self.path[0]))
    }
    pub fn material(&self) -> Mark {
        match self.grit {
            Grit::Slate | Grit::Silt => Mark::Sten,
            Grit::Salt => Mark::Sand,
            Grit::Cinder => Mark::Aska,
        }
    }
}
pub(in crate::varld) fn cleared(p: Vec2) -> bool {
    p.length_squared() > 2600. * 2600. && aprons().iter().any(|a| a.distance(p) < 7.)
}
pub(in crate::varld) fn approach_mark(p: Vec2) -> Option<Mark> {
    if p.length_squared() < 2600. * 2600. {
        return None;
    }
    aprons()
        .iter()
        .find(|a| a.wear(p) > 0.12)
        .map(Apron::material)
}
pub(in crate::varld) fn approach_grade(p: Vec2, old: f32) -> f32 {
    let r = p.length();
    if !(2600. ..3780.).contains(&r) {
        return old;
    }
    for a in aprons() {
        let d = a.distance(p);
        if d >= 48. {
            continue;
        }
        let run = p.distance(a.path[0]);
        let floor = lerp(a.landing, -596., mjuk(36., 330., run));
        let shelf = lerp(floor, -530., mjuk(3440., 3760., r));
        return lerp(old, shelf, mjuk(48., 8., d) * mjuk(5., 11., run));
    }
    old
}
