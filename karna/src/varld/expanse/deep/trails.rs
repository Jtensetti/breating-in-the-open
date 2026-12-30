//! L-02 and ES-15. The old through galleries remain bare at the junctions.
//! Side tracks start on the sheltered flank and stop inside the fold.
use super::{SIGHTS, chamber_bearing, vistas::SHAPES};
use crate::brus::mjuk;
use crate::varld::segavst;
use glam::Vec2;
use std::sync::OnceLock;

#[derive(Clone, Copy)]
pub enum Grit {
    Slate,
    Salt,
    Cinder,
    Silt,
}

#[derive(Clone, Copy)]
pub(super) enum Traffic {
    Rescue,
    Inspection,
    Freight,
}

pub struct Trail {
    pub path: [Vec2; 5],
    pub grit: Grit,
    pub(super) traffic: Traffic,
}

pub fn trails() -> &'static [Trail; SIGHTS.len()] {
    use Grit::*;
    use Traffic::*;
    static TRAILS: OnceLock<[Trail; SIGHTS.len()]> = OnceLock::new();
    TRAILS.get_or_init(|| {
        // In metres along the chamber and towards the worn end of its ridge.
        // Leave the direct climb and both hidden shelves intact.
        let bends = [
            // Snuffed Wick: a change of bearers in the lee of the ice rib.
            (Slate, Rescue, [(21., 34.), (41., 40.), (69., 36.)]),
            // Salt Knife: room to turn a cart of sailcloth clear of the blade.
            (Salt, Freight, [(29., 39.), (53., 49.), (83., 43.)]),
            // Cold Kiln: check the steam openings beneath the drying hill.
            (Cinder, Inspection, [(17., 30.), (42., 33.), (62., 33.)]),
            // Joined Keels: the level transfer run for heavy freight at low tide.
            (Silt, Freight, [(25., 41.), (56., 41.), (85., 41.)]),
            // Broken Strings: change crews before crossing the broken ribs.
            (Slate, Rescue, [(32., 42.), (60., 55.), (81., 46.)]),
            // Inverted Cup: inspect the air return below the copper lip.
            (Salt, Inspection, [(16., 32.), (40., 38.), (74., 36.)]),
            // Clinker Ring: follow the vent rim around the hottest seam.
            (Cinder, Inspection, [(31., 40.), (57., 52.), (88., 44.)]),
            // Larkwood's Roots: drag long loads around the fork in the roots.
            (Silt, Freight, [(21., 33.), (47., 43.), (67., 37.)]),
            // Summer Steps: a sheltered handoff below the Winter Stair.
            (Slate, Rescue, [(24., 37.), (58., 43.), (81., 40.)]),
            // White Shelf: a wide outward swing for the salt train.
            (Salt, Freight, [(28., 44.), (54., 56.), (78., 45.)]),
            // Black Curtain: stay close to the warm wall to trace the draught.
            (Cinder, Inspection, [(20., 39.), (65., 40.), (89., 43.)]),
            // Lantern Pool: dry staging ground on the rim beneath the fen.
            (Silt, Rescue, [(25., 32.), (43., 41.), (65., 34.)]),
            // Hammer Scar: bearers shelter in the notch beside the scar.
            (Slate, Rescue, [(19., 34.), (55., 44.), (74., 37.)]),
            // Three Prongs: test the air before the three channels split.
            (Slate, Inspection, [(32., 44.), (51., 45.), (91., 46.)]),
            // Hooked Rift: swing clear of the hot inside bend on the return.
            (Cinder, Inspection, [(24., 37.), (46., 51.), (72., 41.)]),
            // Pith: broad turns for orchard panniers on the sunken ring.
            (Silt, Freight, [(28., 37.), (55., 48.), (82., 39.)]),
        ];
        std::array::from_fn(|i| {
            let (grit, traffic, [a, b, c]) = bends[i];
            let (_, depth, _, _, _, side) = SHAPES[i];
            let axis = chamber_bearing(i);
            let path = [(0., 0.), a, b, c, (0.67 * depth, 0.)]
                .map(|(x, y)| SIGHTS[i].1 + axis * x + axis.perp() * (y * side));
            Trail {
                path,
                grit,
                traffic,
            }
        })
    })
}

/// Only the packed centre of each track carries the rider's weight.
/// All hollows end within 120 metres of the junction. Allow for the apron.
pub fn packed(p: Vec2) -> bool {
    trails()
        .iter()
        .any(|t| p.distance_squared(t.path[0]) < 128. * 128. && t.wear(p) >= 0.5)
        || (p.abs().max_element() <= crate::varld::LOCAL_HALF
            && super::aprons().iter().any(|a| a.wear(p) >= 0.5))
        || super::roads().iter().any(|r| r.wear(p) >= 0.5)
}

impl Trail {
    /// Include the widest stretcher stop on both sides of a streaming seam.
    pub fn overlaps(&self, lo: Vec2, hi: Vec2) -> bool {
        let margin = Vec2::splat(6.);
        self.path.windows(2).any(|w| {
            w[0].min(w[1]).cmple(hi + margin).all() && w[0].max(w[1]).cmpge(lo - margin).all()
        })
    }

    /// The council's rescue teams changed bearers at the midway bend.
    /// Inspectors wore a single file ending in a work patch. Older cargo
    /// traffic spread over the full approach and turned in the hollow.
    pub fn wear(&self, p: Vec2) -> f32 {
        let d = self
            .path
            .windows(2)
            .map(|w| segavst(p, w[0], w[1]))
            .fold(f32::INFINITY, f32::min);
        let wear = match self.traffic {
            Traffic::Rescue => mjuk(3.4, 1.5, d).max(mjuk(6., 3., p.distance(self.path[2]))),
            Traffic::Inspection => mjuk(2.6, 0.9, d).max(mjuk(4., 1.8, p.distance(self.path[4]))),
            Traffic::Freight => mjuk(4.4, 2.4, d).max(mjuk(6., 3.5, p.distance(self.path[4]))),
        };
        wear * mjuk(5., 10., p.distance(self.path[0]))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::data::Sort;
    use crate::kropp::MANNISKA;
    use crate::proto::JagLage;
    use crate::strid::fysik;
    use crate::varld::{Varld, expanse::traverse::travel, under_floor};

    #[test]
    fn both_ways_through_the_lower_gallery() {
        let world = Varld::ny();
        let mount = fysik(&JagLage {
            rider: Some(Sort::Stenbagge),
            maxork: MANNISKA.maxork,
            orkfaktor: 1.,
            ..Default::default()
        });
        assert!(mount.rider && !mount.klattrar);
        let mut issues = Vec::new();
        for (i, trail) in trails().iter().enumerate() {
            let (name, junction) = SIGHTS[i];
            let ridge = junction + chamber_bearing(i) * SHAPES[i].3;
            assert_eq!(trail.wear(ridge), 0., "{name} marks the climb");
            assert!(
                !packed(junction) && !packed(ridge),
                "{name} outside the bypass"
            );
            assert!(
                trail.path[1..].iter().all(|&p| packed(p)),
                "{name} lost its packed centre"
            );
            let mut steps = trail.path;
            for direction in ["in", "out"] {
                for (mode, profile) in [("walk", &MANNISKA), ("ride", &mount)] {
                    let result = travel(&world, &steps, |p| under_floor(p.x, p.y), profile);
                    if result != Some(false) {
                        issues.push(format!("{name} {mode} {direction}: {result:?}"));
                    }
                }
                steps.reverse();
            }
        }
        assert!(issues.is_empty(), "{issues:#?}");
    }
}
