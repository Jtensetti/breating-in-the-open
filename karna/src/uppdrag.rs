//! Only world processes can record events in a journal.
//! A traveller may have done the work before anyone asked.
use crate::{
    Vec3,
    data::Sak,
    varld::{LA, OAR, YTTRE, by, hojd},
    vec2, vec3,
};
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

pub mod saddle;
pub mod story;
pub mod waterline;

// The two observations use the existing journal encoding. Slots 0–3
// still describe the four home workshops, with their original meanings.
pub const SHOAL_SWIM: Spar = Spar::Worksite(4);
pub const SHOAL_ICE: Spar = Spar::Worksite(5);

pub const O_NAMN: [&str; 7] = [
    "Reedwake",
    "Cinder Fold",
    "Spindle Reach",
    "Pearfall",
    "The Rookery",
    "Salt Lantern",
    "Far Loom",
];

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Journal {
    pub aktiva: Vec<u8>,
    pub klara: Vec<u8>,
    pub minnen: Vec<Spar>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Spar {
    Vatten,
    Glod,
    Slag,
    Stig,
    Smedja,
    Kok,
    Ritt,
    Schakt,
    Handel,
    Klattring,
    Motte(u8),
    Gard(u8, u8),
    O(u8),
    Kindled,
    Quenched,
    Worksite(u8),
    // Append: existing serialized journal variants retain their indices.
    DeepSite(u8),
    GateRail,
    SchoolSeat,
    BellRope,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Svar {
    Ta,
    Lamna,
    Avsta,
    Varor,
}

#[derive(Clone, Copy, Debug)]
pub enum Mal {
    Bevittna(Spar),
    Antingen(Spar, Spar),
    Lamna(Sak, u32),
    Gjuteriet,
    Suck,
    /// Any one of these instance victories, as bits in `JagMer::klarat`.
    Vunnit(u16),
    /// True of the world around the host as the work is handed in.
    Nu(Moment),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Moment {
    Rain,
    Night,
    /// At least one Breath Pillar is awake.
    Awake,
}

impl Moment {
    pub fn holds(self, at: Vec3, time: f64, awake: &[bool; 4]) -> bool {
        match self {
            Moment::Rain => crate::kropp::ground::rain(at, time) > 0.1,
            Moment::Night => crate::varld::towns::people::dark(time),
            Moment::Awake => awake.contains(&true),
        }
    }
}

pub type Rad = &'static str;
#[derive(Clone, Debug)]
pub struct Arbete {
    pub nr: u8,
    pub namn: &'static str,
    pub ort: &'static str,
    pub pos: Vec3,
    pub titel: Rad,
    pub fraga: Rad,
    pub svar: Rad,
    pub mal: Vec<Mal>,
    pub lon: u32,
    pub vara: Sak,
    /// The resident who tells this chapter, if somebody else's number.
    pub hos: Option<u8>,
    /// Any one of these has to be settled first. Empty means none.
    pub efter: &'static [u8],
    /// Settling that one rules this one out.
    pub rival: Option<u8>,
}

impl Journal {
    pub fn se(&mut self, spar: Spar) -> bool {
        if self.minnen.contains(&spar) {
            return false;
        }
        self.minnen.push(spar);
        true
    }
    pub fn uppfyllt(&self, m: Mal, jag: &crate::proto::JagMer) -> bool {
        match m {
            Mal::Bevittna(a) => self.minnen.contains(&a),
            Mal::Antingen(a, b) => self.minnen.contains(&a) || self.minnen.contains(&b),
            Mal::Lamna(s, n) => jag.antal(s) >= n,
            Mal::Gjuteriet => jag.klarat & 1 != 0,
            Mal::Suck => !jag.suckar.is_empty(),
            Mal::Vunnit(any) => jag.klarat & any != 0,
            // Needs the world. See `Arbete::redo`.
            Mal::Nu(_) => false,
        }
    }
}

/// The server chooses a safe spot on the square, irrespective of allegiance.
pub fn start(origin: u8) -> Option<Vec3> {
    match origin {
        0 => Some(crate::varld::START),
        1..=4 => {
            let b = by(usize::from(origin - 1)) + vec2(4., 8.);
            Some(vec3(b.x, hojd(b.x, b.y) + 0.15, b.y))
        }
        _ => None,
    }
}

pub fn arbete(nr: u8) -> Option<&'static Arbete> {
    alla().get(nr as usize).filter(|a| a.nr == nr)
}

pub fn alla() -> &'static [Arbete] {
    static LISTA: OnceLock<Vec<Arbete>> = OnceLock::new();
    LISTA.get_or_init(katalog)
}

pub fn gard(i: u8, k: u8) -> Vec3 {
    let q = YTTRE[i as usize].mal(k as usize);
    vec3(q.x, hojd(q.x, q.y), q.y)
}

// Only these stepping stones carry journal facts. All other islands remain free exploration.
pub const WAYSTOPS: [(u8, &str); 9] = [
    (51, "Mothwake"), (52, "The Widow’s Comb"), (68, "Pearl Button"),
    (83, "Pip"), (84, "Salt Pan"), (91, "The Pin"),
    (116, "Turnspit"), (117, "Breadboard"), (133, "Briar Hook"),
];

pub fn island_name(i: u8) -> Option<&'static str> {
    match i {
        11 => Some("Little Kettle"),
        12..=18 => Some(O_NAMN[i as usize - 12]),
        _ => WAYSTOPS.iter().find(|row| row.0 == i).map(|row| row.1),
    }
}

/// Water, cut ice, working surface. The two-metre frame follows the simulation grid.
pub fn worksites() -> &'static [[Vec3; 3]; 4] {
    static SITES: OnceLock<[[Vec3; 3]; 4]> = OnceLock::new();
    SITES.get_or_init(|| std::array::from_fn(|i| {
        [vec2(-5., -5.), vec2(5., -5.), vec2(1., -13.)].map(|offset| {
            let p = by(i) + offset;
            vec3(p.x, hojd(p.x, p.y), p.y)
        })
    }))
}

/// Keep the bearing and the proof on the same landmark. Do not grant a roof
/// inspection for landing at the far end of an island.
fn landmark(i: u8) -> Option<Vec3> {
    let (x, z, _, r) = OAR[i as usize];
    let q = match i {
        52 => vec2(r * 0.48 - 3.3, r * 0.19),
        68 => vec2(-r * 0.46 + 3.3, r * 0.21),
        117 => vec2(5., 4.),
        133 => vec2(-5., 4.),
        _ => return None,
    };
    let (x, z) = (x + q.x, z + q.y);
    // The terrain samples offsets after conversion to world coordinates.
    Some(vec3(x, crate::varld::o_yta(x, z).expect("island landmark on land"), z))
}

pub fn oplats(i: u8) -> Vec3 {
    if let Some(site) = landmark(i) { return site; }
    let (x, z, y, r) = OAR[i as usize];
    if i >= 19 { return vec3(x, y, z + 5.); }
    vec3(x + r * 0.05, y, z + r * 0.42)
}

// Skip distant farm elevation queries near the old shore.
pub fn markbesok(p: Vec3) -> Option<Spar> {
    if let Some(trace) = crate::varld::school::visit(p) { return Some(trace); }
    let q = vec2(p.x, p.z);
    if p.y > 125. {
        for i in (11..=18).chain(WAYSTOPS.iter().map(|row| row.0 as usize)) {
            let (x, z, y, r) = OAR[i];
            if q.distance_squared(vec2(x, z)) < r * r
                && q.distance_squared(vec2(x, z)) < crate::varld::strandradie(i, q - vec2(x, z)).powi(2)
                && (p.y - y - crate::varld::o_relief(i, q - vec2(x, z))).abs() < 1.
                && landmark(i as u8).is_none_or(|site| site.distance_squared(p) < 5. * 5.) {
                return Some(Spar::O(i as u8));
            }
        }
    } else if p.y < -300. {
        if p.distance(crate::varld::hissar()[1].1) < 15. {
            return Some(Spar::Schakt);
        }
        if q.length_squared() > 1900.0f32.powi(2) {
            for (i, site) in crate::varld::deep_sites().iter().enumerate() {
                let at = site.landmark;
                if q.distance_squared(vec2(at.x, at.z)) < 7. * 7.
                    && (p.y - at.y).abs() < 3. {
                    return Some(Spar::DeepSite(i as u8));
                }
            }
        }
    } else if q.length_squared() > 1900.0f32.powi(2) {
        for (i, ort) in YTTRE.iter().enumerate() {
            if q.distance_squared(ort.mitt) > 780.0f32.powi(2) {
                continue;
            }
            for k in 0..2 {
                let plats = ort.mal(k);
                if q.distance_squared(plats) <= 23. * 23.
                    && (p.y - hojd(plats.x, plats.y)).abs() < 7.
                {
                    return Some(Spar::Gard(i as u8, k as u8));
                }
            }
        }
    }
    None
}

fn katalog() -> Vec<Arbete> {
    use Mal::*;
    use Spar::*;
    let mut v = Vec::new();
    let add = |v: &mut Vec<Arbete>, nr, namn, ort, pos, titel, fraga, svar, mal, lon, vara| {
        assert_eq!(v.len(), nr as usize);
        v.push(Arbete {
            nr,
            namn,
            ort,
            pos,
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
    let folk = |i| {
        let q = (if i == 4 { LA } else { by(i) })
            + vec2(if i == 4 { 3. } else { 4. }, if i == 4 { 4. } else { 3. });
        vec3(q.x, hojd(q.x, q.y), q.y)
    };
    add(
        &mut v,
        0,
        "Nella Voss",
        "Old Kettle",
        folk(0),
        "The last crust",
        "My father’s last loaf has gone hard. A little steam in the copper tray north of the fire might save it. Have you a bowl of soup to go with it?",
        "Hear that crackle? He’d cut the first slice so thin you could read through it. Here, have the heel.",
        vec![Bevittna(Worksite(0)), Lamna(Sak::Soppa, 1)],
        12,
        Sak::Malm,
    );
    add(
        &mut v,
        1,
        "Edda Quill",
        "Brindlewick",
        folk(1),
        "The widow’s knot",
        "That net north of the fire was my sister’s. Tar’s set in the knot. I need steam blown in from the side. One spark under the net and I lose the lot.",
        "I can feel where she spliced it. Left-handed, just like me.",
        vec![Bevittna(Worksite(1))],
        18,
        Sak::Vass,
    );
    add(
        &mut v,
        2,
        "Tallis Reed",
        "Crow's Rest",
        folk(2),
        "A bed for the runners",
        "The rescue sled’s caught on the copper rails north of the fire. We need a skin of ice between them. A loose block will tip the whole thing over.",
        "The sled’s moving. Hear that whistle? That’s the other crew answering.",
        vec![Bevittna(Worksite(2))],
        15,
        Sak::Frostglas,
    );
    add(
        &mut v,
        3,
        "Toma Rill",
        "Reedle",
        folk(3),
        "Rain under a clear sky",
        "My mother won a year’s rent betting she could make it rain under a clear sky. I’ve made the same bet. The gauge is north of the fire. The judge knows a splash from a drop.",
        "One drop. That’s all she ever promised them. I owe you a dry roof.",
        vec![Bevittna(Worksite(3))],
        18,
        Sak::Dansten,
    );
    add(
        &mut v,
        4,
        "Bram Oakes",
        "Leth",
        folk(4),
        "A scale in each hand",
        "Buy something in the square. Ask Nella or Iven who weighs the fruit on its way here.",
        "Ah. They weigh the basket twice.",
        vec![Bevittna(Handel), Antingen(Motte(0), Motte(6))],
        20,
        Sak::Frostglas,
    );
    add(
        &mut v,
        5,
        "Mara Finch",
        "Kite's End",
        vec3(129., 330., 305.),
        "A seam in the wind",
        "Feel the grate tremble? Open your wing just above it. If you’d rather stay on the ground, listen for a change in the gate bell.",
        "That’s the moment to leave. Aim for the grass beside the next grate, or the wind will carry you straight past.",
        vec![Antingen(Stig, Slag)],
        8,
        Sak::Vass,
    );
    add(
        &mut v,
        6,
        "Iven Pike",
        "Kite's End",
        vec3(109.65, 330., 314.4),
        "One for the road",
        "Five mouths and four berries. Can you spare one? Take some water for the road while you’re here. The brook runs under the bridge.",
        "The fifth one’s mine. I drive the cart. Keep the water handy near Orla’s fire.",
        vec![Bevittna(Vatten), Lamna(Sak::Bar, 1)],
        6,
        Sak::Tra,
    );
    add(
        &mut v,
        7,
        "Orla Wick",
        "Kite's End",
        vec3(125., 330., 295.),
        "Where smoke rises",
        "See the grass beyond the stones? Put an ember there and watch the air lift. Ride the warm air, or put the fire out before it spreads.",
        "Even a small fire can lift a wing. Mara will show you where to land.",
        vec![Bevittna(Kindled), Antingen(Stig, Quenched)],
        8,
        Sak::Sten,
    );
    add(
        &mut v,
        8,
        "Kit Alder",
        "Little Kettle",
        vec3(8., OAR[11].2, 567.),
        "Two baskets down",
        "The west lift goes down to Old Kettle. Cross to the east cage for the lower quay. See if it’s clear, then ask Nella about my baskets.",
        "I'll lash the second one to the first.",
        vec![Bevittna(Schakt), Bevittna(Motte(0))],
        16,
        Sak::Vass,
    );
    add(
        &mut v,
        9,
        "Fen Moss",
        O_NAMN[0],
        oplats(12),
        "Before the ash falls",
        "My apron hasn't a whole seam left. Sparks rise even on a still day. For Cinder Fold I wait till the grate stirs. Will you try the crossing before we risk the glass?",
        "Then we can send the glass up tomorrow.",
        vec![Bevittna(Stig), Bevittna(O(13))],
        15,
        Sak::Frostglas,
    );
    add(
        &mut v,
        10,
        "Hester Vale",
        O_NAMN[1],
        oplats(13),
        "The colour of ash",
        "Test the tongs in a fire and look in on the quarry at Spindle Reach, or try your hand at the forge.",
        "I'll keep the blue ash for Mara.",
        vec![Bevittna(Glod), Antingen(O(14), Smedja)],
        18,
        Sak::Malm,
    );
    add(
        &mut v,
        11,
        "Roe Flint",
        O_NAMN[2],
        oplats(14),
        "Singing stone",
        "Two stones for my chimes. Try the cliff face or listen to the gate bell before you choose. The old counterweight crew at Easting used stone from here; their foreman went below after the road broke.",
        "Two notes. All we need now is rain.",
        vec![Lamna(Sak::Sten, 2), Antingen(Klattring, Slag)],
        11,
        Sak::Vass,
    );
    add(
        &mut v,
        12,
        "June Crabtree",
        O_NAMN[3],
        oplats(15),
        "Red beaks",
        "Crows took the crop. Look for their nests at The Rookery and save two berries for bait.",
        "They can have the last tree in the row.",
        vec![Bevittna(O(16)), Lamna(Sak::Bar, 2)],
        13,
        Sak::Tra,
    );
    add(
        &mut v,
        13,
        "Perrin Glass",
        O_NAMN[4],
        oplats(16),
        "Through the lens",
        "Take a look from Pearfall and Salt Lantern. I need a clear view from both.",
        "There's the gap. Just room for a light.",
        vec![Bevittna(O(15)), Bevittna(O(17))],
        21,
        Sak::Frostglas,
    );
    add(
        &mut v,
        14,
        "Alba Spool",
        O_NAMN[5],
        oplats(17),
        "Saddle or sail",
        "Know how a beast takes a turn? Try riding, or catch a rising wind. Ask Mara about the seam.",
        "The strap can run free through the loop.",
        vec![Antingen(Ritt, Stig), Bevittna(Motte(5))],
        19,
        Sak::Vass,
    );
    add(
        &mut v,
        15,
        "Wren Ash",
        O_NAMN[6],
        oplats(18),
        "A weight in the weave",
        "Have you forged anything or spoken to Hester Vale? Bring a piece of ore. This weight has to last the winter.",
        "Here. Feel the weight settle in your palm.",
        vec![Antingen(Smedja, Motte(10)), Lamna(Sak::Malm, 1)],
        22,
        Sak::Dansten,
    );
    hamnar(&mut v);
    add(
        &mut v,
        28,
        "Orris Flax",
        "Mothwake",
        oplats(51),
        "Two halves of a coat",
        "My daughters keep their horses on different islands. One on the Comb to the north, one on Pearl Button to the northeast. If you land on both, will you tell me whose roof still needs felt?",
        "Both of them? Good thing I kept my winter coat.",
        vec![Bevittna(O(52)), Bevittna(O(68))],
        26,
        Sak::Tra,
    );
    add(
        &mut v,
        29,
        "Sal Veer",
        "Pip",
        oplats(83),
        "The shorter straw",
        "Loser buys supper. I took the long way to Pip. My brother swears he came by Salt Pan in the east. Or was it the Pin up north? See if either landing would take a wing.",
        "So he did beat me fair. I’ll put the pan on. Stay for supper?",
        vec![Antingen(O(84), O(91)), Bevittna(Stig)],
        19,
        Sak::Bar,
    );
    add(
        &mut v,
        30,
        "Joby Wren",
        "Turnspit",
        oplats(116),
        "A pie for nobody",
        "There’s a place set every evening on Breadboard, due south. I’d leave a pie if I knew who ate it. Look in on Briar Hook to the southwest or ask June Crabtree at Pearfall about her missing crop.",
        "Blue crumbs on a white beak. That’ll settle it.",
        vec![Bevittna(O(117)), Antingen(O(133), Motte(12))],
        22,
        Sak::Vass,
    );
    add(
        &mut v,
        31,
        "Sera Rime",
        "The Rib Vault",
        crate::varld::deep_sites()[0].camp,
        "A bone for the dark",
        "The old rescue stones stand on the inland trail beneath White Net. Follow the little lamps. There is a second road round the quarry; the old forge stands below the rim. Bring me one piece of deepglow after you have seen the tall pair. Any vein will do.",
        "We used to count those stones on our way home. The shortest one marks the first winter we lost a sled.",
        vec![Bevittna(DeepSite(0)), Lamna(Sak::Djupglod, 1)],
        24,
        Sak::Frostglas,
    );
    add(
        &mut v,
        32,
        "Merrin Fen",
        "The Green Lid",
        crate::varld::deep_sites()[1].camp,
        "A roof without beams",
        "Follow the lamps under Mosswater to the spore rack. There’s deadwood on the high ledge. Beyond it, the Crown Walk returns past the old pickers’ houses. Bring me a piece of wood from wherever you please. Leave the big stems standing.",
        "Good. We can mend the rack. When the air went still, the pickers slept in those houses. The watchtower was the last light on the way home.",
        vec![Bevittna(DeepSite(1)), Lamna(Sak::Tra, 1)],
        22,
        Sak::Vass,
    );
    add(
        &mut v,
        33,
        "Tess Cable",
        "The Silent Span",
        crate::varld::deep_sites()[2].camp,
        "Where the road went",
        "Follow the lamps inland below Grey Fiddle. One bank of the old works is still standing. Turn at the far lamps for the new counterweight road. Have you seen the rescue stones beneath White Net, or the great caps below Mosswater? I want to know whether the old road was used as far as those places.",
        "Then the path is older than our ropes. I'll keep the loose stones off it.",
        vec![Bevittna(DeepSite(2)), Antingen(DeepSite(0), DeepSite(1))],
        38,
        Sak::Malm,
    );
    add(
        &mut v, 34, "Edda Soot", "The Buried Mill",
        crate::varld::deep_sites()[3].camp,
        "The lower yard",
        "Walk inland beneath the road to Whetstone. The high bank hides the mill. Beyond the lamps, take the upper yard or follow the old dry race. The west road goes past the millstones to the lodgings; both ends return here. Bring timber for the hearth after seeing the mill.",
        "The millrace is dry now. The workers built across it when the roof came down. That hearth kept both banks warm.",
        vec![Bevittna(DeepSite(3)), Lamna(Sak::Tra, 1)], 28, Sak::Malm,
    );
    add(
        &mut v, 35, "Mara Chalk", "The Inkwell",
        crate::varld::deep_sites()[4].camp,
        "Pale seams in the dark",
        "The old pump stands in the water beneath Orphan Spit. The brass wheel marks the shallows. Walk the high bank if you want to keep dry. Two tracks behind the far bank lead up to the Dry Gauge and the survey tower. Bring me one piece of deepglow from any vein.",
        "My grandmother drew the well's edges with that mineral. The map survived the pump.",
        vec![Bevittna(DeepSite(4)), Lamna(Sak::Djupglod, 1)], 30, Sak::Vass,
    );
    add(
        &mut v, 36, "Rowan Wicker", "The Long Cell",
        crate::varld::deep_sites()[5].camp,
        "Under the orchard",
        "Follow the lamps beneath the road to The Roost. The old retaining walls hold a much stranger orchard now. The east walk goes behind the tall caps. The west lamps lead to the Split Root and the Dry Kiln; you can return by the Watch of Last Light. Look at the tall caps, then tell me if you have seen the mill or the mineral bowl on the southern coast.",
        "Then the old path can carry travellers again. I'll leave the hearth lit for them.",
        vec![Bevittna(DeepSite(5)), Antingen(DeepSite(3), DeepSite(4))], 42, Sak::Frostglas,
    );
    add(
        &mut v, 37, "Etta Brill", "The Low Ferry",
        crate::varld::school::clerk(),
        "One Chair Too Many",
        "Mara Finch found a receipt for twenty-eight small life jackets. Calder copied twenty-nine names. Look under the rail west of the Tuning Gate on Kite’s End. The crew at Ladles took a cast of the floor at The Drowned Bells. They rebuilt the room below the pump at the Inkwell. Take the freight cage down.",
        "Twenty-eight stepped off. The ferryman went back for the bell. I’ll leave his line open.",
        vec![Bevittna(GateRail), Antingen(SchoolSeat, BellRope)], 46, Sak::Frostglas,
    );
    add(
        &mut v, 38, "Orin Plumb", "The Inkwell",
        crate::varld::inkwell::sounder(),
        "The orange line",
        "My son walked out to the pump in fog. He went one step wide and the water took his cap. See those orange fish between the wheel and the school? Swim among them or stand on ice above them. I’ll mark the safe crossing.",
        "Four corks along the shallow lip. My boy picked the colour. He says the fish can keep his cap.",
        vec![Antingen(SHOAL_SWIM, SHOAL_ICE)], 26, Sak::Frostglas,
    );
    add(
        &mut v, 39, "Neris Plait", "The Counterweight Yard",
        crate::varld::silent_span::resident(0),
        "A stone in three places",
        "The weights at the Silent Span came from the quarry on Spindle Reach. The last delivery was recorded at Grey Fiddle above Easting. I have the broken weight. Tell me if the quarry and the old tower still stand. Then look at the Span itself.",
        "Then we can make another weight without taking apart the old tower. Leave the broken one where the first crew put it.",
        vec![Bevittna(O(14)), Bevittna(Gard(2, 0)), Bevittna(DeepSite(2))], 48, Sak::Frostglas,
    );
    add(
        &mut v, 40, "Milo Brake", "The Lantern Terrace",
        crate::varld::silent_span::resident(1),
        "The night shift",
        "Neris keeps the lower yard. Ask her which weights came from above. Copperjaws have been nosing around the ore on the saddle. The lamps up here take deepglow; bring one piece from any vein, and leave the beasts alone if you can.",
        "That will last the night. The lamps mark the rim road both ways. You needn't take the short crossing if the beasts are in your way.",
        vec![Bevittna(Motte(39)), Lamna(Sak::Djupglod, 1)], 28, Sak::Malm,
    );
    let pip = waterline::records(waterline::ORCHARD);
    add(
        &mut v, waterline::JOB, "Hettie Purl", "Pearwood",
        crate::varld::wards::all()[waterline::ORCHARD].point(-6., 10.),
        "The first windfall",
        "Mother says I let the apples slip when I washed them. Draw a bottle at The Hollow Pear. Look over the bridge or swim under it, then swim out to the apples at Windfall Cove. If the water runs clear at the spring, where do you reckon they fell in?",
        "Right off the cart! See how the basket leans on the turn? We’ll catch the fruit in the net. Mother owes me a pie.",
        vec![Bevittna(pip.spring), Antingen(pip.deck, pip.below), Bevittna(pip.mouth)],
        36, Sak::Vass,
    );
    add(
        &mut v, 42, "Iris Spool", "The Split Root",
        crate::varld::cell_west_resident(0),
        "The empty cradle",
        "Rowan knows what used to grow above these roots. A crib fell down with the orchard and we used its slats for the first drying rack. Ask Rowan about the old orchard and bring me a piece of timber. The ridge road is longer, but you can avoid the herd.",
        "The slats were marked in inches. My father could never work out why. We still dry the wood the way he did.",
        vec![Bevittna(Motte(36)), Lamna(Sak::Tra, 1)],
        25, Sak::Vass,
    );
    add(
        &mut v, 43, "Silas Flint", "The Dry Kiln",
        crate::varld::cell_west_resident(1),
        "The last warm place",
        "Iris keeps the rack in the hollow. We take dry loads up here. Have you met her? Bring one piece of deepglow for the night lamp. The watch at the end of the road has the old rescue markers. They counted the loads in both directions.",
        "One more shift. See those three lamps below the rim? They lead to our first firebox. Take water. The Bellows Widow still tends that flame.",
        vec![Bevittna(Motte(42)), Lamna(Sak::Djupglod, 1)],
        31, Sak::Malm,
    );
    add(
        &mut v, 44, "Nella Gauge", "The Dry Gauge",
        crate::varld::inkwell::east_resident(),
        "A line above the flood",
        "Orin keeps the orange corks down at the pump. The old surveyors walked the dry rim up here instead. Have you met him? Bring me one piece of deepglow for the spare lamp. The tower on the far ridge was built to be seen through the spray.",
        "The water took their low road, not their measurements. We still read the old marks from the tower.",
        vec![Bevittna(Motte(38)), Lamna(Sak::Djupglod, 1)],
        29, Sak::Malm,
    );
    add(
        &mut v, 45, "Hale Millstone", "The Sunken Wheel",
        crate::varld::buried_mill::west_resident(0),
        "The weight of a wheel",
        "They lowered the last wheel through the mill roof. The stone came from Spindle Reach, by way of Whetstone. Have you seen the quarry and the old delivery road above us? Look at the old mill before you come back. I want to know whether the two crews still cut the same size of stone.",
        "Then we need not drag the old wheel out of the hollow. I'll send the new measure up with the next load.",
        vec![Bevittna(O(14)), Bevittna(Gard(6, 0)), Bevittna(DeepSite(3))],
        44, Sak::Frostglas,
    );
    add(
        &mut v, 46, "Bess Tallow", "The High Lodgings",
        crate::varld::buried_mill::west_resident(1),
        "A lamp for the other bank",
        "Edda keeps the old fire. Ask her about the two banks. We used to count the night shift by the lamps on the rim, but the one above our roof has gone pale. Bring a piece of deepglow from any vein. The lower road passes a Copperjaw grazing shelf; take the high road if they are restless.",
        "That will see the last load home. My father always left his lamp facing the other bank, not the door.",
        vec![Bevittna(Motte(34)), Lamna(Sak::Djupglod, 1)],
        27, Sak::Malm,
    );
    saddle::append(&mut v);
    story::append(&mut v);
    v
}

fn hamnar(v: &mut Vec<Arbete>) {
    use Mal::*;
    use Spar::*;
    let list = [
        (
            "Fenn Hook",
            "The lip of the ice",
            "The net's frozen at White Net. Has the ice reached the pier too?",
            "Then we haul now.",
            Bevittna(Gard(0, 1)),
            Sak::Frostglas,
        ),
        (
            "Rose Sedge",
            "A dry pillow",
            "Follow the moss to Mosswater. Fill your bottle. I'd like to compare the water.",
            "Smells like spring.",
            Bevittna(Vatten),
            Sak::Vass,
        ),
        (
            "Pax String",
            "A broken string",
            "Listen at Grey Fiddle. Have you heard the gate bell or spoken to Toma? If you go down the freight cage, the counterweight crews keep a light beyond the Silent Span.",
            "We'll lower the short line.",
            Antingen(Slag, Motte(3)),
            Sak::Dansten,
        ),
        (
            "Merle Rust",
            "Shade for three",
            "See where The Long Awning ends. I need a spare pole.",
            "Step aside. Here comes the shade.",
            Lamna(Sak::Tra, 1),
            Sak::Malm,
        ),
        (
            "Dove Knell",
            "A guest short",
            "Go to The Empty Inn. Will you look by the broken bridge as well?",
            "I'll set two places anyway.",
            Bevittna(Gard(4, 1)),
            Sak::Frostglas,
        ),
        (
            "Oswin Clay",
            "Blue enamel",
            "Look at the glaze at Blue Handle. Take an ember in the tongs and we'll try a different heat.",
            "Blue to the core.",
            Bevittna(Glod),
            Sak::Dansten,
        ),
        (
            "Lark Rivet",
            "The grindstone",
            "Compare the stone at Whetstone with the casting in The Bellfoundry.",
            "I'll run the wheel the other way.",
            Gjuteriet,
            Sak::Malm,
        ),
        (
            "Ada Well",
            "The last ladle",
            "Visit Orphan Spit. See if you can find a Sigh, here or farther afield.",
            "This one stays here.",
            Suck,
            Sak::Vass,
        ),
        (
            "Robin Nest",
            "Bird feed",
            "Find The Roost. Two berries should bring them back.",
            "Here comes the whole family.",
            Lamna(Sak::Bar, 2),
            Sak::Tra,
        ),
        (
            "Hal Ledger",
            "On my receipt",
            "Visit The Narrow Court and buy something in Leth. They charge for ink here.",
            "Keep the pen.",
            Bevittna(Handel),
            Sak::Dansten,
        ),
        (
            "Linn Wicks",
            "One lit window",
            "Look for wax at The Splinter and Honey Shoal. One candle has to last the night.",
            "They'll find their way home now.",
            Bevittna(Gard(10, 1)),
            Sak::Frostglas,
        ),
        (
            "Robin Thaw",
            "Between ferries",
            "Visit Broken Ladle. Cook something or ask Kit on Little Kettle for a basket.",
            "We'll take the first ferry.",
            Antingen(Kok, Motte(8)),
            Sak::Vass,
        ),
    ];
    for (i, (namn, titel, fraga, svar, andra, vara)) in list.into_iter().enumerate() {
        let q = YTTRE[i];
        v.push(Arbete {
            nr: 16 + i as u8,
            namn,
            ort: q.ort,
            pos: vec3(q.mitt.x + 4., 8., q.mitt.y + 3.),
            titel,
            fraga,
            svar,
            mal: vec![Bevittna(Gard(i as u8, 0)), andra],
            lon: 32,
            vara,
            hos: None,
            efter: &[],
            rival: None,
        });
    }
}

impl Arbete {
    pub fn servernamn(&self) -> &'static str {
        [
            "@ledare_0",
            "@ledare_1",
            "@ledare_2",
            "@ledare_3",
            "@ledare_4",
            "@ledare_5",
        ]
        .get(self.hos.unwrap_or(self.nr) as usize)
        .copied()
        .unwrap_or(self.namn)
    }
    /// Whether the host would bring this up with this traveller.
    pub fn oppet(&self, j: &Journal) -> bool {
        (self.efter.is_empty() || self.efter.iter().any(|n| j.klara.contains(n)))
            && !self.rival.is_some_and(|n| j.klara.contains(&n))
    }
    pub fn redo(&self, j: &Journal, jag: &crate::proto::JagMer, time: f64, awake: &[bool; 4]) -> bool {
        self.mal.iter().all(|&m| match m {
            Mal::Nu(x) => x.holds(self.pos, time, awake),
            _ => j.uppfyllt(m, jag),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn diversions_depend_on_landing_and_observation() {
        for (island, name) in WAYSTOPS {
            let at = oplats(island);
            assert_eq!(crate::varld::o_hojd(at), Some(at.y), "{name}");
            assert_eq!(markbesok(at), Some(Spar::O(island)), "{name}");
            assert_eq!(markbesok(at + Vec3::Y * 4.), None, "{name}");
            let (x, z, y, _) = OAR[island as usize];
            if landmark(island).is_some() {
                assert_eq!(markbesok(vec3(x, y, z)), None, "{name}");
            }
        }
        let inventory = crate::proto::JagMer::default();
        for proof in [Spar::O(133), Spar::Motte(12)] {
            let mut j = Journal::default();
            let ready = |log: &Journal| arbete(30).unwrap().mal.iter().all(|&m| log.uppfyllt(m, &inventory));
            j.se(proof);
            assert!(!ready(&j));
            j.se(Spar::O(117));
            assert!(ready(&j));
            assert!(j.aktiva.is_empty());
        }
    }

    #[test]
    fn deep_excursions_require_a_visit_to_the_right_layer() {
        let sites = crate::varld::deep_sites();
        for (i, site) in sites.iter().enumerate() {
            let at = site.landmark;
            assert_eq!(markbesok(at), Some(Spar::DeepSite(i as u8)));
            assert_ne!(markbesok(at + Vec3::Y * 4.), Some(Spar::DeepSite(i as u8)));
            assert_ne!(markbesok(vec3(at.x, hojd(at.x, at.z), at.z)), Some(Spar::DeepSite(i as u8)));
            assert_eq!(markbesok(site.camp), None);
        }
        let mut j = Journal::default();
        let inventory = crate::proto::JagMer::default();
        let ready = |log: &Journal| arbete(33).unwrap().mal.iter().all(|&m| log.uppfyllt(m, &inventory));
        j.se(Spar::DeepSite(2));
        assert!(!ready(&j));
        j.se(Spar::DeepSite(0));
        assert!(ready(&j));
        assert!(!j.se(Spar::DeepSite(0)));
        assert!(j.aktiva.is_empty());
    }

    #[test]
    fn the_counterweight_job_accepts_prior_visits_to_all_three_layers() {
        let job = arbete(39).unwrap();
        let inventory = crate::proto::JagMer::default();
        let mut j = Journal::default();
        let ready = |log: &Journal| job.mal.iter().all(|&m| log.uppfyllt(m, &inventory));
        for (i, fact) in [Spar::O(14), Spar::Gard(2, 0), Spar::DeepSite(2)].into_iter().enumerate() {
            j.se(fact);
            assert_eq!(ready(&j), i == 2);
        }
        assert!(j.aktiva.is_empty());
    }

    #[test]
    fn millstone_job_accepts_prior_evidence_from_all_three_layers() {
        let job = arbete(45).unwrap();
        let inventory = crate::proto::JagMer::default();
        let mut j = Journal::default();
        let ready = |log: &Journal| job.mal.iter().all(|&m| log.uppfyllt(m, &inventory));
        for (i, fact) in [Spar::DeepSite(3), Spar::O(14), Spar::Gard(6, 0)].into_iter().enumerate() {
            j.se(fact);
            assert_eq!(ready(&j), i == 2);
        }
        assert!(j.aktiva.is_empty());
    }

    #[test]
    fn practice_before_meeting_orla_counts_by_either_route() {
        let job = arbete(7).unwrap();
        let inventory = crate::proto::JagMer::default();
        for proof in [Spar::Stig, Spar::Quenched] {
            let mut j = Journal::default();
            let ready = |log: &Journal| job.mal.iter().all(|&m| log.uppfyllt(m, &inventory));
            j.se(Spar::Glod);
            j.se(Spar::Vatten);
            assert!(!ready(&j));
            j.se(Spar::Kindled);
            assert!(!ready(&j));
            j.se(proof);
            assert!(ready(&j));
            assert!(!j.se(proof));
            assert!(j.aktiva.is_empty() && j.klara.is_empty());
        }
    }

    #[test]
    fn names_references_and_delivery_costs_are_consistent() {
        use std::collections::HashSet;
        let mut names = HashSet::new();
        for a in alla() {
            // A chapter shares its host's body and name. Everybody else has their own.
            match a.hos {
                Some(h) => assert_eq!((a.servernamn(), a.pos), (arbete(h).unwrap().servernamn(), arbete(h).unwrap().pos)),
                None => assert!(a.pos.is_finite() && names.insert(a.servernamn())),
            }
            assert!(!a.mal.is_empty() && a.lon > 0 && a.vara.giltig());
            let mut costs = HashSet::new();
            for goal in &a.mal {
                let check = |x| match x {
                    Spar::Motte(n) => assert!(n != a.nr && arbete(n).is_some()),
                    Spar::Gard(i, k) => assert!((i as usize) < YTTRE.len() && k < 2),
                    Spar::O(n) => assert!(island_name(n).is_some()),
                    Spar::DeepSite(n) => assert!((n as usize) < crate::varld::deep_sites().len()),
                    _ => {}
                };
                match *goal {
                    Mal::Bevittna(x) => check(x),
                    Mal::Antingen(x, y) => {
                        check(x);
                        check(y);
                        assert_ne!(x, y);
                    }
                    Mal::Lamna(s, n) => assert!(s.giltig() && n > 0 && costs.insert(s.0)),
                    _ => {}
                }
            }
        }
    }
}
