//! Quest progress is derived from the authoritative journal.
//! Each clue offers at most one optional bearing.
use karna::{
    Vec3,
    data::Sak,
    session::Session,
    uppdrag::{Spar::*, *},
    varld::{YTTRE, hissar, school},
    vec3,
};
use serde_json::{Value, json};

fn ledtrad(s: Spar) -> (String, Option<Vec3>) {
    let (rad, p) = match s {
        Vatten => ("Fill your bottle with water", Some(vec3(115., 330., 307.))),
        Glod => ("Take an ember with the tongs", Some(vec3(126., 330., 296.))),
        Kindled => ("Start a fire on dry ground", Some(vec3(126., 330., 296.))),
        Quenched => ("Douse a fire with water", Some(vec3(115., 330., 307.))),
        Slag => ("Hear the gate bell on Kite’s End", Some(karna::back::AXEL)),
        Stig => ("Gain height on an updraught", karna::varld::vindbrunn(0)),
        Smedja => ("Make something at a forge", None),
        Kok => ("Cook over a fire", None),
        Ritt => ("Ride an animal", None),
        Schakt => ("Visit the lower quay below Old Kettle", Some(hissar()[1].1)),
        Handel => ("Buy something from another traveller at the market", None),
        Klattring => ("Climb a rock face", None),
        SHOAL_SWIM => ("Swim through the orange shoal", Some(karna::varld::inkwell::shoal())),
        SHOAL_ICE => ("Stand on ice above the shoal", Some(karna::varld::inkwell::shoal())),
        Worksite(i) => ([
            "Soften the crust in the copper tray",
            "Carry steam sideways through the net",
            "Lay ice between the runners",
            "Form a drop from vapour in the rain gauge",
        ][i as usize], Some(worksites()[i as usize][2])),
        Motte(i) => {
            let a = arbete(i).expect("missing resident in quest catalogue");
            return (format!("Talk to {} · {}", a.namn, a.ort), Some(a.pos));
        }
        O(i @ (52 | 68 | 117 | 133)) => {
            let clue = match i {
                52 => "Inspect the eastern shed at The Widow’s Comb",
                68 => "Check the stable roof on Pearl Button’s west side",
                117 => "Look for the place setting on Breadboard",
                _ => "Check the roost at Briar Hook",
            };
            return (clue.into(), Some(oplats(i)));
        }
        O(i) => {
            return (
                format!(
                    "Land on {}",
                    island_name(i).expect("unknown landing")
                ),
                Some(oplats(i)),
            );
        }
        GateRail => ("Read the rail west of the Tuning Gate", Some(school::GATE)),
        SchoolSeat => ("Inspect the wide chair at the Inkwell", Some(school::hall(school::SEAT.x, school::SEAT.z))),
        BellRope => ("Stand beneath the bell rope at the Inkwell", Some(school::hall(school::EYE.x, school::EYE.z))),
        DeepSite(i) => {
            return match karna::varld::deep_sites().get(i as usize) {
                Some(site) => (format!("Visit {}", site.name), Some(site.landmark)),
                None => ("Visit the old works".into(), None),
            };
        }
        Gard(i, k) => {
            return (
                format!("Visit {}", YTTRE[i as usize].leder[k as usize]),
                Some(gard(i, k)),
            );
        }
    };
    (rad.to_string(), p)
}

fn rad(m: Mal, s: &Session) -> Value {
    let (text, pos) = match m {
        Mal::Bevittna(x) => ledtrad(x),
        Mal::Antingen(x, y) => {
            let (a, p) = ledtrad(x);
            let (b, q) = ledtrad(y);
            return json!({"text":a, "pos":p, "alt":b, "andra":q, "first":s.journal.minnen.contains(&x), "second":s.journal.minnen.contains(&y), "ok":s.journal.uppfyllt(m,&s.mer)});
        }
        Mal::Lamna(sak, n) => (
            format!(
                "Hand over {} × {}   (carrying {})",
                sak.namn()[1],
                n,
                s.mer.antal(sak)
            ),
            None,
        ),
        Mal::Suck => ("Free a Sigh".to_string(), None),
        Mal::Gjuteriet => ("Complete The Bellfoundry".to_string(), None),
    };
    json!({"text":text,"ok":s.journal.uppfyllt(m,&s.mer),"pos":pos})
}

pub(super) fn lista(s: &Session) -> String {
    let j = &s.journal;
    let r:Vec<_>=alla().iter().map(|a|{
        let mal:Vec<_>=a.mal.iter().map(|&m|rad(m,s)).collect();
        let mut row = json!({"nr":a.nr, "namn":a.namn, "ort":a.ort, "pos":a.pos, "titel":a.titel, "fraga":a.fraga,
            "svar":a.svar, "lon":format!("{} × {}", a.lon,Sak::Bris.namn()[1]), "vara":format!("2 × {}",a.vara.namn()[1]),
            "aktiv":j.aktiva.contains(&a.nr), "klar":j.klara.contains(&a.nr), "kand":j.minnen.contains(&Motte(a.nr)),
            "tand":s.vmer.fyrar.contains(&a.nr),"redo":a.mal.iter().all(|&m|j.uppfyllt(m,&s.mer)), "mal":mal});
        if a.nr == 5 && j.minnen.contains(&GateRail) {
            row["school"] = json!(if j.klara.contains(&school::JOB) {
                "school_return"
            } else if j.minnen.contains(&SchoolSeat) || j.minnen.contains(&BellRope) {
                "school_match"
            } else {
                "school_receipt"
            });
        }
        row
    }).collect();
    serde_json::to_string(&r).unwrap()
}

// Notes come from observed actions, even if a traveller never accepts a job.
// The next experiment explains why the skill matters without awarding XP for clicks.
pub(super) fn notes(s: &Session) -> String {
    let seen = |event| s.journal.minnen.contains(&event);
    let mut notes = Vec::new();
    for (event, title, detail) in [
        (GateRail, "Under the school rail", "When the bell rings, count the children. When it stops, count them again. A brass screw is missing from the third pair."),
        (SchoolSeat, "The ferryman’s chair", "The cast from The Drowned Bells shows twenty-eight small places. A coil of rope sits under the only chair wide enough for a man. The third pair of screws has a gap."),
        (BellRope, "Above the desks", "The pump crew copied the groove on the rim of the hole. The tiles tore upwards. Someone hauled the bell out after the school went under."),
        (SHOAL_SWIM, "Under the orange line", "The orange fish part around a swimmer. The first step off the pump road drops more than four metres into a garden of fans."),
        (SHOAL_ICE, "At the edge of the ice", "The fish part at the rim of the ice. The pump road runs along the wheel side of the pool. Ice only holds for a short time."),
        (Worksite(0), "Steam baking", "An ember on a wet surface raises steam, even on stone. The cloud can mend wounds."),
        (Worksite(1), "Steering a cloud", "A low stroke of the bellows moves a cloud a short way. A wall or another patch will stop it."),
        (Worksite(2), "Laying ice", "The ice scoop freezes a wet surface. On open water, try a short crossing before the ice gives way."),
        (Worksite(3), "Making rain", "Cold turns steam into water. Collect the drops with a bottle or freeze them where they fall."),
        (
            Vatten,
            "Water bottle",
            "Water puts out flames. Steam forms where water and fire meet.",
        ),
        (
            Glod,
            "Ember tongs",
            "Stone won’t catch. Try the dry grass beyond a fire ring.",
        ),
        (
            Kindled,
            "Rising heat",
            "A patch of burning ground makes its own lift. Open your wing in the rising air.",
        ),
        (
            Quenched,
            "Steam",
            "Water on burning ground makes steam. Try it where a wounded companion can reach the cloud.",
        ),
        (
            Stig,
            "Riding a thermal",
            "Watch your stamina. Aim beside the next vent so that you can touch down and rest.",
        ),
        (
            Slag,
            "The Tuning Gate",
            "The clapper responds to a moving weight. Try changing the load on the line.",
        ),
        (
            Klattring,
            "Climbing",
            "Rest on a ledge before tackling the next wall. Save enough stamina to glide away.",
        ),
        (
            Kok,
            "Cooking",
            "Check the recipes at the next fire. Pack a warming or cooling soup before crossing a hostile region.",
        ),
        (
            Smedja,
            "Smithing",
            "Materials from different regions pair up at the forge. Look for an unfamiliar ore on the outer islands.",
        ),
        (
            Ritt,
            "Riding",
            "Whistle for a tame mount. Some animals can carry a second rider.",
        ),
        (
            Schakt,
            "The lower quay",
            "The air pocket ends at the edge of the quay. Watch the pressure when you leave it.",
        ),
        (
            Handel,
            "Market trade",
            "An offer on the Leth market survives your departure. Check your balance on return.",
        ),
    ] {
        if seen(event) {
            notes.push((title, detail));
        }
    }
    serde_json::to_string(&notes).unwrap()
}
