//! A drover can ride the line before taking a job. Record each pass in the
//! original worksite encoding, above the river slots, independently of order.
use super::{Arbete, Mal::*, Spar, Spar::*, waterline};
use crate::{
    Vec2, Vec3,
    data::Sak,
    varld::{hojd, wards},
    vec2, vec3,
};
use std::sync::OnceLock;

pub const FIRST: u8 = 47;
const SLOT: u8 = 128;
pub const HALF_WIDTH: f32 = 4.25;

pub struct Pass {
    pub clue: &'static str,
    pub point: Vec3,
    pub heading: Vec2,
    pub theme: usize,
    pub verge: Vec2,
}

impl Pass {
    fn new(clue: &'static str, p: Vec2, heading: Vec2, theme: usize, axis: Vec2) -> Self {
        Self {
            clue,
            point: vec3(p.x, hojd(p.x, p.y), p.y),
            heading,
            theme,
            verge: axis.perp(),
        }
    }
}

pub fn passes() -> &'static [Pass] {
    static PASSES: OnceLock<Vec<Pass>> = OnceLock::new();
    PASSES.get_or_init(|| {
        let mut v = Vec::new();
        for village in 0..4 {
            let (stable, road) = wards::home(village);
            v.push(Pass::new(
                "Ride down the stable road towards the village",
                stable + road * 55.,
                road,
                12 + village,
                road,
            ));
            v.push(Pass::new(
                "Ride back up the road towards the stable",
                stable + road * 27.,
                -road,
                12 + village,
                -road,
            ));
        }
        let mut gate = |ward: usize, x, z, clue| {
            let w = &wards::all()[ward];
            let p = w.point(x, z);
            let axis = if ward == 9 || (ward == 6 && x > 0.) {
                w.right
            } else {
                w.back
            };
            v.push(Pass::new(clue, vec2(p.x, p.z), Vec2::ZERO, ward, axis));
        };
        gate(6, 0., 180., "Ride along the rise above the Ash Tables");
        gate(6, 34., 64., "Ride past the casks in Ink Yard");
        gate(9, 18., 53., "Ride the loading track at the Jury Pens");
        gate(
            0,
            -104.,
            74.,
            "Ride the high road past the tower by the firs",
        );
        gate(0, -104., -77., "Ride to the inn at Watchman’s Rest");
        gate(
            3,
            -96.,
            82.,
            "Ride between the first tower and the Salt Steps",
        );
        gate(3, -96., -76., "Ride to the fork outside the Returning Inn");
        gate(3, -140., 4., "Ride the outer road between the towers");
        v
    })
}

pub fn bearing(event: Spar) -> Option<&'static Pass> {
    let Worksite(i) = event else { return None };
    passes().get(i.checked_sub(SLOT)? as usize)
}

/// The simulation already checks the rider, contact with the ground and world.
/// Project speed on the road so a stationary mount or a sideways pass cannot
/// carry the post. The outer checkpoints allow either direction of travel.
pub fn visit(p: Vec3, velocity: Vec3) -> Option<Spar> {
    let travel = vec2(velocity.x, velocity.z);
    if !(-2.0..125.).contains(&p.y) || travel.length_squared() < 1.5 * 1.5 {
        return None;
    }
    passes()
        .iter()
        .position(|gate| {
            let d = p - gate.point;
            let offset = vec2(d.x, d.z);
            let axis = -gate.verge.perp();
            // The server samples every six ticks. At 45 km/h that is 2.5 m
            // between samples, so allow a little over half a stride each way.
            d.y.abs() < 2.
                && offset.dot(gate.verge).abs() <= HALF_WIDTH
                && offset.dot(axis).abs() <= 1.6
                && if gate.heading == Vec2::ZERO {
                    travel.dot(axis).abs() >= 1.5
                } else {
                    travel.dot(gate.heading) >= 1.5
                }
        })
        .map(|i| Worksite(SLOT + i as u8))
}

#[test]
fn each_pass_uses_the_gap_between_its_cloths() {
    let flat = |v: Vec2| vec3(v.x, 0., v.y);
    for (i, gate) in passes().iter().enumerate() {
        let along = -flat(gate.verge.perp()) * 12.5;
        let across = flat(gate.verge);
        let credit = Some(Worksite(SLOT + i as u8));
        assert_eq!(visit(gate.point, along), credit);
        assert_eq!(
            visit(gate.point, -along),
            if gate.heading == Vec2::ZERO {
                credit
            } else {
                None
            }
        );
        assert_eq!(visit(gate.point, across * 8.), None);
        for side in [-1., 1.] {
            assert_eq!(
                visit(gate.point + across * (HALF_WIDTH + 0.2) * side, along),
                None
            );
            assert_eq!(visit(gate.point + along * (0.1 * side), along), credit);
        }
    }
}

/// Stand out of the doorway, within sight of anyone using the stable.
fn keeper(theme: usize) -> Vec3 {
    let stall = wards::estates()[theme]
        .iter()
        .rev()
        .find(|l| l.kind == 3)
        .unwrap();
    stall.point(4., stall.depth + 3.5)
}

pub(super) fn append(v: &mut Vec<Arbete>) {
    assert_eq!(v.len(), FIRST as usize);
    let ride = |i| Bevittna(Worksite(SLOT + i));
    let mut add = |theme, namn, ort, titel, fraga, svar, mal, lon, vara| {
        v.push(Arbete {
            nr: v.len() as u8,
            namn,
            ort,
            pos: keeper(theme),
            titel,
            fraga,
            svar,
            mal,
            lon,
            vara,
            hos: None,
            efter: &[],
            rival: None,
        });
    };
    add(
        12,
        "Pella Bridle",
        "Old Kettle",
        "Crusts for the road",
        "Nella’s boy insists a loaf can get here while it’s still singing. Ride the stable road both ways. Ask Nella about that first batch, or try cooking something yourself. Come back and tell me if you’d risk a second load.",
        "I’ll take six. If there’s a crackle left in them when I reach Ink Yard, I’ll save the boy a heel.",
        vec![ride(0), Antingen(Motte(0), Kok), ride(1)],
        19,
        Sak::Kallsoppa,
    );
    add(
        13,
        "Cam Sluice",
        "Brindlewick",
        "The wet saddle",
        "The rings on my saddle are eating the leather. Ride into Brindlewick along this lane and back. Edda knows the knot I want. If you’ve already spliced her net, you know it too.",
        "That twist leaves a gap for the rain to drain away. I’ll send the pattern down to the Jury Pens.",
        vec![ride(2), Antingen(Motte(1), Worksite(1)), ride(3)],
        18,
        Sak::Vass,
    );
    add(
        14,
        "Venn Two-Coats",
        "Crow's Rest",
        "A runner short",
        "A splinter went right through my boot. Try the stable road to the village and back on a mount. Bring one piece of timber for a new runner. You can have my share of the soup.",
        "Good wood. Two more pegs and this sledge will make it all the way up the High Moor.",
        vec![ride(4), ride(5), Lamna(Sak::Tra, 1)],
        22,
        Sak::Varmsoppa,
    );
    add(
        15,
        "Moss Tiller",
        "Reedle",
        "The dry wager",
        "Toma’s got the town betting on rain. Ride the stable lane both ways. If you meet him, ask who’s holding the purse. If you can make his gauge drip, I’ll take that as an answer.",
        "Oh, he’s good. Last year he sold me shade at noon. You’ll find his cousins under the awnings at Saltmirror.",
        vec![ride(6), Antingen(Motte(3), Worksite(3)), ride(7)],
        21,
        Sak::Dansten,
    );

    add(
        6,
        "Dory Blackcap",
        "Clinker Hill",
        "A stain on the cask",
        "The coopers blame the climb from the Ash Tables. Ride the rise and the loading lane beside our casks in Ink Yard. Bring me a piece of ore for a fresh hoop when you get back.",
        "See the stain? It starts below the hoop. One tap right here should save the ink.",
        vec![ride(8), ride(9), Lamna(Sak::Malm, 1)],
        34,
        Sak::Kallsoppa,
    );
    add(
        9,
        "Tib Netmaker",
        "The Reed Exchange",
        "A basket too deep",
        "Our last creel came in with a flag caught in it. Ride the track by the Jury Pens. Look over the bridge towards Goose Island, or swim beneath it. Come back to the stable if you see where the flags hang.",
        "Below the parapet! The baskets were fine. I’ll pay the children to lift the flags at high water.",
        vec![
            ride(10),
            Antingen(waterline::records(9).deck, waterline::records(9).below),
        ],
        33,
        Sak::Frostglas,
    );
    add(
        0,
        "Ona Mitten",
        "The High Moor",
        "The last bed",
        "One of our runners gets cold too quickly to take the long road. Ride the high street from the tower by the firs to the fork outside the Watchman’s Rest. Come back to the High Fold. I’m keeping a bed for him.",
        "I’ll put him on the inn run. He can warm his feet while they load the sledge.",
        vec![ride(11), ride(12)],
        31,
        Sak::Varmsoppa,
    );
    add(
        3,
        "Jory Canvas",
        "The Salt Steps",
        "A tent on the move",
        "At noon the shade reaches the first tower. By supper we need a fresh awning up. Ride past the first tower, then try the street up to the Returning Inn or the outer track between the towers. I’ll be at the Broad Stable.",
        "Time enough. We’ll move the posts first and let the old cloth hang until the very last minute.",
        vec![ride(13), Antingen(Worksite(SLOT + 14), Worksite(SLOT + 15))],
        34,
        Sak::Kallsoppa,
    );
}

pub fn is_keeper(nr: u8) -> bool {
    (FIRST..FIRST + 8).contains(&nr)
}

/// A rider who has made the coastal run can bring news back to the village.
/// No distant trip is ever a condition for taking or settling local work.
pub fn returning(nr: u8, journal: &super::Journal) -> Option<&'static str> {
    let i = nr.checked_sub(FIRST)?;
    if i >= 4 || !journal.klara.contains(&(nr + 4)) || journal.klara.contains(&nr) {
        return None;
    }
    Some(
        [
            "You’ve seen Dory’s ink casks? Good. Now try the stable road both ways. Ask Nella about her first batch, or try cooking yourself. I wonder if a hot loaf would survive that trip.",
            "You’ve seen the flags under their bridge! Try our stable lane both ways. I need Edda’s knot for this saddle. Ask her about it, or help splice her net.",
            "Ona found the runner a bed, then? We still need a piece of timber. Ride the road into the village and back so I know it’s clear for the sledge.",
            "Jory got the awning up! Now ride our stable road both ways. Ask Toma about that wager or make his gauge drip.",
        ][i as usize],
    )
}
