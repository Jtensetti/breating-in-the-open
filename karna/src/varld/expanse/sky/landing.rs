//! Low ways in the High Drift. Coordinates on the survey are fractions of
//! the radius in the incoming wind frame. Use metres for the tracks so a
//! handcart leaves the same gauge on a small and a large island.
use super::{Isle, reach};
use crate::brus::mjuk;
use glam::{Vec2, vec2};

pub(super) const ARRIVAL: Vec2 = vec2(0.48, 0.);
pub(super) const BASIN: Vec2 = vec2(-0.4, -0.05);

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Exposure {
    Frost,
    Dry,
    Soot,
    Damp,
}

#[derive(Clone, Copy, Debug)]
enum Use {
    Tow,
    Sail,
    Rack,
    Gangway,
    Foot,
}

use Exposure::*;
use Use::*;

// The two headings out of the landing and into the basin, with a turning
// point where the path clears the shoulder. The four harbour approaches
// share work with the landfalls beneath them (ES-15).
type Survey = (Exposure, Use, f32, [(f32, f32); 3]);
#[rustfmt::skip]
const WAYS: [Survey; super::SIGHTS.len()] = [
    (Frost, Tow,     1.65, [(0.38, -0.26), (0.09, -0.40), (-0.20, -0.30)]), // Wick Above
    (Dry,   Sail,    1.18, [(0.33, -0.23), (0.06, -0.31), (-0.22, -0.26)]), // Diver's Perch
    (Soot,  Rack,    1.50, [(0.35, -0.30), (0.11, -0.42), (-0.18, -0.31)]), // Ovenbird Roost
    (Damp,  Gangway, 1.32, [(0.32, -0.21), (0.14, -0.38), (-0.15, -0.24)]), // Keel in the Clouds
    (Frost, Foot,    1.05, [(0.39, -0.27), (0.03, -0.35), (-0.12, -0.26)]), // White Pennant
    (Dry,   Sail,    1.24, [(0.34, -0.26), (0.10, -0.40), (-0.19, -0.21)]), // Spinnaker
    (Soot,  Foot,    1.08, [(0.31, -0.23), (0.13, -0.34), (-0.20, -0.27)]), // Coalwing
    (Damp,  Foot,    1.34, [(0.37, -0.23), (0.14, -0.32), (-0.16, -0.31)]), // Lamplighter
    (Frost, Foot,    1.19, [(0.33, -0.22), (0.12, -0.37), (-0.16, -0.20)]), // Sounding Board
    (Dry,   Rack,    1.61, [(0.38, -0.26), (0.06, -0.43), (-0.24, -0.28)]), // Tarnished Cup
    (Soot,  Foot,    1.28, [(0.34, -0.21), (0.02, -0.33), (-0.23, -0.21)]), // Ash Crown
    (Damp,  Tow,     1.53, [(0.35, -0.28), (0.12, -0.37), (-0.11, -0.31)]), // Sky Larch
    (Frost, Foot,    1.09, [(0.38, -0.25), (0.15, -0.42), (-0.16, -0.28)]), // Winter Loft
    (Dry,   Tow,     1.44, [(0.35, -0.24), (0.05, -0.34), (-0.19, -0.29)]), // Saltglass
    (Soot,  Foot,    1.02, [(0.36, -0.25), (0.11, -0.36), (-0.12, -0.22)]), // Cinder Adrift
    (Damp,  Foot,    1.25, [(0.32, -0.24), (0.01, -0.38), (-0.17, -0.30)]), // Wick Basket
    (Frost, Rack,    1.55, [(0.39, -0.31), (0.04, -0.39), (-0.21, -0.25)]), // Bellows
    (Dry,   Foot,    1.12, [(0.33, -0.26), (0.09, -0.32), (-0.15, -0.27)]), // Last Light
    (Soot,  Foot,    1.17, [(0.37, -0.28), (0.14, -0.41), (-0.20, -0.23)]), // Sickle
    (Damp,  Rack,    1.49, [(0.39, -0.23), (0.09, -0.41), (-0.23, -0.31)]), // Apple Pip
];

pub(super) fn exposure(anchor: usize) -> Exposure {
    WAYS[anchor].0
}

#[derive(Debug)]
pub struct Landing {
    /// Local XZ metres, following the lower way from windward to leeward.
    pub points: [Vec2; 8],
    pub exposure: Exposure,
    traffic: Use,
    width: f32,
}

impl Isle {
    pub(super) fn local(self, q: Vec2) -> Vec2 {
        (self.wind * q.x + self.wind.perp() * q.y) * self.radius
    }

    /// Only the named islands have cargo tracks.
    pub fn landing(self) -> Option<Landing> {
        let i = reach::SIGHTS.iter().position(|&(_, p)| self.centre == p)?;
        let (exposure, traffic, width, bends) = WAYS[i];
        let [a, b, c] = bends.map(|(x, y)| vec2(x, y));
        // Cut the corners of the survey lines before walking or drawing
        // them. A wheeled rack needs more room to turn than a porter.
        let cut = match traffic {
            Tow | Rack => 0.26,
            _ => 0.15,
        };
        let points = [
            ARRIVAL,
            a.lerp(ARRIVAL, cut),
            a.lerp(b, cut),
            b.lerp(a, cut),
            b.lerp(c, cut),
            c.lerp(b, cut),
            c.lerp(BASIN, cut),
            BASIN,
        ]
        .map(|q| self.local(q));
        Some(Landing {
            points,
            exposure,
            traffic,
            width,
        })
    }
}

impl Landing {
    /// Euclidean distance to the way, including its two round ends.
    pub fn distance(&self, q: Vec2) -> f32 {
        self.points
            .windows(2)
            .map(|p| {
                let v = p[1] - p[0];
                let t = ((q - p[0]).dot(v) / v.length_squared()).clamp(0., 1.);
                q.distance_squared(p[0] + v * t)
            })
            .fold(f32::INFINITY, f32::min)
            .sqrt()
    }

    /// Track and local traces of the last few metres of handling cargo.
    pub fn wear(&self, q: Vec2) -> f32 {
        self.imprint(q).0
    }

    /// The broad area cleared by traffic and the smaller traces inside it.
    pub(super) fn imprint(&self, q: Vec2) -> (f32, f32) {
        let d = self.distance(q);
        let path = mjuk(self.width, 0.45 * self.width, d);
        let end = self.points[7];
        let v = (end - self.points[6]).normalize();
        let delta = q - end;
        let across = v.perp_dot(delta).abs();
        let along = -v.dot(delta);
        let wear = match self.traffic {
            // Dragging a buoy or log, then slewing it around in the hollow.
            Tow => path.max(mjuk(3.2, 1.3, delta.length()) * 0.85),
            // Cloth and seed spill fan out as the sail is laid flat.
            Sail => {
                let fan = mjuk(9., 0., along) * mjuk(-1., 0., along);
                path.max(fan * mjuk(3.6, 1.4, across))
            }
            // Two wheel grooves, with a trampled strip between them.
            Rack => (path * 0.60).max(mjuk(0.52, 0.14, (d - 0.88).abs())),
            // The gangway ends rest on separate pads on the same contour.
            Gangway => path.max(mjuk(1.05, 0.48, (across - 2.).hypot(along))),
            Foot => path,
        };
        let trace = match self.traffic {
            // The tow rope scours an arc where the buoy is turned.
            Tow => mjuk(0.61, 0.13, (delta.length() - 1.48).abs()) * mjuk(-0.2, 0.6, -along),
            // Seeds collect inside the trailing hem of the sail.
            Sail => {
                mjuk(5., 1., along)
                    * mjuk(-0.2, 0.6, along)
                    * mjuk(1., 0.3, (across - 1.85 + 0.33 * along).abs())
            }
            Rack => mjuk(0.42, 0.10, (d - 0.88).abs()),
            Gangway => mjuk(0.8, 0.28, (across - 2.).hypot(along)),
            Foot => 0.,
        };
        (wear, trace * wear)
    }
}
