//! Three Underfold excursions below the northern ports.
//! The existing terrain, collision grid and pressure rules are unchanged.
//! New fixed IDs occupy previously unused slots in the coastal range.
use super::{Obj, Objekt, YTTRE, Vec2, Vec3, hojd, hojd_under, vec2, vec3};
use std::sync::OnceLock;

#[derive(Clone, Copy, Debug)]
pub struct DeepSite {
    pub name: &'static str,
    pub camp: Vec3,
    pub landmark: Vec3,
    direction: Vec2,
}

fn ground(p: Vec2, below: bool) -> Vec3 {
    // Place on a native two-metre terrain vertex, not the continuous
    // surface between vertices. The same footing is used on both layers.
    let p = (p * 0.5).round() * 2.;
    let y = if below { hojd_under(p.x, p.y) } else { hojd(p.x, p.y) };
    vec3(p.x, y, p.y)
}

pub fn deep_sites() -> &'static [DeepSite; 3] {
    static SITES: OnceLock<[DeepSite; 3]> = OnceLock::new();
    SITES.get_or_init(|| std::array::from_fn(|i| {
        let port = YTTRE[i];
        let delta = port.mal(0) - port.mitt;
        DeepSite {
            name: ["The Rib Vault", "The Green Lid", "The Silent Span"][i],
            camp: ground(port.mitt + vec2(4., -4.), true),
            landmark: ground(port.mitt + delta * 0.36, true),
            direction: delta.normalize(),
        }
    }))
}

// Metres to either side of the branch and along it, measured from the
// landmark. The approach is deliberately left open in both directions.
type Piece = (Objekt, f32, f32, f32);
use Objekt::*;

const RIBS: &[Piece] = &[
    (Obelisk,-10.,-34.,1.4), (Obelisk,12.,-34.,1.8),
    (Obelisk,-13.,-18.,2.8), (Obelisk,13.,-18.,2.1),
    (Obelisk,-15.,0.,3.2), (Obelisk,14.,2.,3.5),
    (Obelisk,-12.,21.,2.6), (Obelisk,12.,24.,2.2),
    (Sten,-20.,13.,2.6), (Sten,-16.,32.,1.9),
    (Kristall,10.,11.,1.2), (Kristall,16.,15.,0.9),
    (Lager,-9.,-5.,1.), (Glodlok,-7.,-23.,1.3),
    (Glodlok,7.,-3.,1.2), (Glodlok,-7.,18.,1.4),
    (Glodlok,7.,37.,1.1),
];

// A roof made by organisms rather than masonry. Trunks leave a
// passage below the canopy. The working edge is smaller than the grove.
const LID: &[Piece] = &[
    (Svamptrad,-14.,-36.,4.7), (Svamptrad,17.,-23.,3.6),
    (Svamptrad,-13.,-9.,5.0), (Svamptrad,15.,5.,4.3),
    (Svamptrad,-19.,21.,3.8), (Svamptrad,12.,34.,4.6),
    (Svamptrad,-24.,-16.,1.8), (Svamptrad,24.,16.,1.5),
    (Svamptrad,-10.,29.,1.3), (Svamptrad,10.,-40.,1.1),
    (Glodlok,7.,-26.,1.4), (Glodlok,-7.,-3.,1.5),
    (Glodlok,7.,19.,1.3), (Glodlok,-7.,40.,1.1),
    (Kristall,11.,-12.,0.9), (Kristall,-12.,11.,1.1),
    (Lager,10.,17.,1.),
];

// A former crossing. The walls run beside, never across, the route.
// The asymmetry and loose stone show an unfinished repair.
const SPAN: &[Piece] = &[
    (Torn,-15.,-27.,2.4), (Torn,15.,-24.,1.6),
    (Torn,16.,28.,2.2), (Obelisk,-15.,28.,0.9),
    (Mur,-13.,-10.,1.4), (Mur,-13.,3.,1.2),
    (Mur,13.,10.,1.7), (Mur,13.,21.,1.0),
    (Sten,-10.,15.,2.1), (Sten,-19.,19.,1.6),
    (Kristall,-11.,-20.,1.), (Kristall,10.,-6.,1.2),
    (Lager,9.,32.,1.), (Glodlok,7.,-34.,1.2),
    (Glodlok,-7.,-2.,1.3), (Glodlok,7.,15.,1.4),
    (Glodlok,-7.,37.,1.2),
];

pub(super) fn add_to(objects: &mut Vec<(bool, Obj)>) {
    for (i, site) in deep_sites().iter().enumerate() {
        let centre = vec2(site.landmark.x, site.landmark.z);
        let forward = site.direction;
        let side = forward.perp();
        let yaw = forward.y.atan2(forward.x);
        let mut place = |slot: u32, kind, p, scale, below, rot| {
            let id = 0xe200_0000 | ((i as u32) << 12) | slot;
            objects.push((below, Obj {
                sort: kind, pos: ground(p, below), s: scale, rot, id,
            }));
        };
        let pieces = [RIBS, LID, SPAN][i];
        for (n, &(kind, x, z, scale)) in pieces.iter().enumerate() {
            place(448 + n as u32, kind, centre + side * x + forward * z,
                  scale, true, yaw);
        }
        // Three irregularly spaced lamps lead from the old port toward
        // the new excursion; the return reads the same lamps backwards.
        let camp = YTTRE[i].mitt;
        for (n, (t, x)) in [(0.22, -9.), (0.46, 8.), (0.70, -8.)].into_iter().enumerate() {
            place(472 + n as u32, Glodlok, camp.lerp(centre, t) + side * x,
                  1.15, true, yaw);
        }
        // Above the same address, each old industry left a different
        // trace. No new shaft is implied by these surface remains.
        let (kind, scale) = [(Obelisk, 1.3), (Svamptrad, 1.5), (Torn, 1.2)][i];
        place(480, kind, centre + side * 13., scale, false, yaw);
        place(481, Sten, centre + side * 19. + forward * 5., 1.2, false, yaw);
        place(482, Glodlok, centre - side * 8., 0.9, false, yaw);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;
    #[test]
    fn new_excursions_keep_the_old_objects_and_leave_a_corridor() {
        let mut old = Vec::new();
        super::super::ytter::anlagg(&mut old);
        let mut ids: HashSet<_> = old.iter().map(|(_, o)| o.id).collect();
        let mut new = Vec::new();
        add_to(&mut new);
        assert_eq!(new.len(), 69);
        for (below, o) in new {
            assert!(ids.insert(o.id), "Object ID reused: {:?}", o);
            let site = &deep_sites()[((o.id >> 12) & 15) as usize];
            let centre = vec2(site.landmark.x, site.landmark.z);
            assert_eq!(o.pos.y, ground(vec2(o.pos.x, o.pos.z), below).y);
            assert_eq!(below, super::super::ar_under(o.pos.y));
            if let Some(h) = o.hinder() {
                for j in -44..=44 {
                    let p = centre + site.direction * j as f32;
                    assert!(h.avst(p.x, p.y).0 > 3.5, "Blocked path: {:?}", o);
                }
            }
        }
        for site in deep_sites() {
            assert!(site.camp.distance(site.landmark) > 100.);
            assert!(site.camp.distance(site.landmark) < 280.);
            assert!(super::super::ar_under(site.landmark.y));
        }
    }
}
