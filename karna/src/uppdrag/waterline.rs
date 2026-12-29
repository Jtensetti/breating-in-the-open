//! A river can be discovered at either end, with or without a request.
//! Keep the journal encoding compatible with the original workshop records.
use super::Spar;
use crate::{
    Vec3,
    kropp::Lage,
    varld::{rivers, wards},
    vec2,
};

pub const JOB: u8 = 41;
pub const ORCHARD: usize = 8;

// Reserve four slots per district, even if it is currently dry. Adding a river
// between two others in the atlas must never move a traveller's earlier work.
pub struct Survey {
    pub spring: Spar,
    pub deck: Spar,
    pub below: Spar,
    pub mouth: Spar,
}

pub fn records(district: usize) -> Survey {
    let n = 32 + 4 * district as u8;
    Survey {
        spring: Spar::Worksite(n),
        deck: Spar::Worksite(n + 1),
        below: Spar::Worksite(n + 2),
        mouth: Spar::Worksite(n + 3),
    }
}

pub fn pip() -> &'static rivers::River {
    rivers::all().iter().find(|r| r.index == ORCHARD).expect("The Pip")
}

// The chart pins the tidal reach. The last three segments are already at sea.
pub fn mouth(r: &rivers::River) -> Vec3 {
    r.nodes[r.nodes.len() - 4]
}

// Call only after a successful draw from permanent water. The lip is close
// enough to dip a bottle without jumping in. Puddles yield no sample.
pub fn draw(p: Vec3) -> Option<Spar> {
    rivers::all().iter().find_map(|r| {
        let d = p - r.nodes[0];
        (d.y.abs() < 1.7 && d.x * d.x + d.z * d.z <= 12. * 12.)
            .then(|| records(r.index).spring)
    })
}

pub fn visit(p: Vec3, state: Lage) -> Option<Spar> {
    if !matches!(state, Lage::Mark | Lage::Sim)
        || !(-2.0..120.).contains(&p.y)
        || p.x * p.x + p.z * p.z < 2840. * 2840.
    {
        return None;
    }
    let flat = vec2(p.x, p.z);
    for r in rivers::all() {
        if flat.cmplt(r.low).any() || flat.cmpgt(r.high).any() {
            continue;
        }
        let book = records(r.index);
        let ward = &wards::all()[r.index];
        let (deck, width, _) = ward.span()?;
        let rel = flat - vec2(deck.x, deck.z);
        if state == Lage::Sim {
            let at = mouth(r);
            if p.distance_squared(at) <= 9. * 9. && p.y < at.y {
                return Some(book.mouth);
            }
            if rel.dot(ward.right).abs() <= width
                && rel.dot(ward.back).abs() < 7.
                && p.y < r.nodes[5].y
            {
                return Some(book.below);
            }
        } else if rel.length_squared() <= 5. * 5. && wards::deck(p).is_some() {
            return Some(book.deck);
        }
    }
    None
}
