//! Quest progress is derived from the authoritative journal.
//! Each clue offers at most one optional bearing.
use karna::{
    Vec3,
    data::Sak,
    session::Session,
    uppdrag::{Spar::*, *},
    instans::MALLAR,
    varld::{REGION, YTTRE, dungeon, hissar, hojd, rescue, rivers, school, wards},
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
        Worksite(i @ 0..=3) => ([
            "Soften the crust in the copper tray",
            "Carry steam sideways through the net",
            "Lay ice between the runners",
            "Form a drop from vapour in the rain gauge",
        ][i as usize], Some(worksites()[i as usize][2])),
        Worksite(_) => {
            if let Some(pass) = saddle::bearing(s) {
                return (pass.clue.to_owned(), Some(pass.point));
            }
            let jury = waterline::records(9);
            if s == jury.deck {
                return ("Look over the Reed Exchange bridge".into(), Some(wards::all()[9].span().unwrap().0));
            }
            if s == jury.below {
                let r = rivers::all().iter().find(|r| r.index == 9).expect("Jury Pens river");
                return ("Swim under the Reed Exchange bridge".into(), Some(r.nodes[5]));
            }
            let r = waterline::pip();
            let b = waterline::records(r.index);
            if s == b.spring {
                ("Fill a bottle at The Hollow Pear. Leave room for water", Some(r.nodes[0]))
            } else if s == b.deck {
                ("Look from the middle of the Pearwood bridge", Some(wards::all()[r.index].span().unwrap().0))
            } else if s == b.below {
                ("Swim under the Pearwood bridge", Some(r.nodes[5]))
            } else if s == b.mouth {
                ("Swim among the apples at Windfall Cove", Some(waterline::mouth(r)))
            } else {
                ("Visit the work site", None)
            }
        }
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

fn rad(a: &Arbete, m: Mal, s: &Session) -> Value {
    let here = Some(a.pos);
    let (text, pos) = match m {
        Mal::Vunnit(any) if any.is_power_of_two() => {
            let i = any.trailing_zeros() as usize;
            let q = match i {
                0..=3 => dungeon(i),
                4..=7 => REGION[i - 4].mitt,
                // Old Survey, above the last way down.
                _ => karna::Vec2::ZERO,
            };
            (format!("Complete {}", MALLAR[i].namn[1]), Some(vec3(q.x, hojd(q.x, q.y), q.y)))
        }
        Mal::Vunnit(_) => ("Wake a Breath Pillar".to_string(), None),
        Mal::Nu(x) => {
            let text = match x {
                Moment::Rain => format!("Stand with {} in a shower", a.namn),
                Moment::Night => format!("Visit {} after dark", a.namn),
                Moment::Awake => "Bring news of a waking Breath Pillar".to_string(),
            };
            return json!({"text":text, "ok":x.holds(a.pos, s.tid(), &s.vmer.vackta), "pos":here});
        }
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
        let mal:Vec<_>=a.mal.iter().map(|&m|rad(a,m,s)).collect();
        let mut row = json!({"nr":a.nr, "namn":a.namn, "ort":a.ort, "pos":a.pos, "titel":a.titel, "fraga":a.fraga,
            "svar":a.svar, "lon":format!("{} × {}", a.lon,Sak::Bris.namn()[1]), "vara":format!("2 × {}",a.vara.namn()[1]),
            "aktiv":j.aktiva.contains(&a.nr), "klar":j.klara.contains(&a.nr), "kand":a.hos.is_none() && j.minnen.contains(&Motte(a.nr)), "hos":a.hos, "oppet":a.oppet(j),
            "tand":s.vmer.fyrar.contains(&a.nr),"redo":a.redo(j, &s.mer, s.tid(), &s.vmer.vackta), "mal":mal});
        if a.nr == waterline::JOB && s.vmer.fyrar.contains(&a.nr) && !j.klara.contains(&a.nr) {
            row["fraga"] = json!("The net’s up, but my brother still finds apples in his pots. I pay every witness once. Take water at The Hollow Pear, check the bridge from above or below, and swim out to the fruit at Windfall Cove.");
        }
        if let Some(line) = story::without(a.nr, j) {
            row["utan"] = json!(line);
        }
        if let Some(line) = saddle::returning(a.nr, j) {
            row["fraga"] = json!(line);
        }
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
    if let Some(entry) = rescue_note(&s.journal) {
        notes.push(("Three pulls", entry));
    }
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
            notes.push((title, detail.to_owned()));
        }
    }
    for r in rivers::all() {
        if let Some(detail) = river_note(r, &s.journal) {
            notes.push((r.name, detail));
        }
    }
    serde_json::to_string(&notes).unwrap()
}

// A single page, even when the last piece found was the first call for help.
fn rescue_note(journal: &Journal) -> Option<String> {
    let mask = rescue::mask(journal);
    if mask == 0 {
        return None;
    }
    if mask == 7 {
        return Some("A Copperjaw went after the salt in Tom’s mitten. Each bite tugged Mara’s wool. Three pulls brought the Crow’s Rest sled back down for Hobb.".into());
    }
    let pieces = [
        "Crow’s Rest. Three pulls call the sled back. The red mitten is stiff with salt.",
        "White Fleece. Mara spliced a mitten to the line so a numb hand could still pull.",
        "Green Lid. Copperjaw teeth went through the cuff. Hobb’s hands were pinned under the reel.",
    ];
    Some(pieces.iter().enumerate()
        .filter_map(|(i, line)| (mask & (1 << i) != 0).then_some(*line))
        .collect::<Vec<_>>().join(" "))
}

// Build a single account in geographical order, even after an upstream trip.
// An unfinished survey reveals only what the traveller has actually seen.
fn river_note(r: &rivers::River, journal: &Journal) -> Option<String> {
    let b = waterline::records(r.index);
    let saw = |event| journal.minnen.contains(&event);
    let mut lines = Vec::new();
    if saw(b.spring) {
        lines.push(format!("Drew water at {}, {:.1} m above the sea.", r.source, r.nodes[0].y));
    }
    if saw(b.deck) || saw(b.below) {
        let detail = match r.index {
            1 => "Moss hangs from the woven edges at Pennyreed.",
            2 => "The tallest ropes at The Wind Court dip almost to the rail.",
            4 => "The braces at High Trestle make a row of ten peaks.",
            5 => "Small diamonds of tile line the bridge at Cracklewick.",
            8 => "The first apples in the water are under the bridge at Pearwood.",
            9 => "The Reed Exchange flies its colours below the road.",
            10 => "The mast by Needle House carries two different colours.",
            11 => "Icicles hang under the arch at the Blue Moraine.",
            _ => "A road crosses the water here.",
        };
        lines.push(detail.to_owned());
        if saw(b.below) {
            lines.push("There’s room to swim beneath it.".to_owned());
        }
    }
    if saw(b.mouth) {
        lines.push(format!("Swam where the current slackens at {}.", r.mouth));
    }
    if saw(b.spring) && saw(b.mouth) && (saw(b.deck) || saw(b.below)) {
        let run = r.nodes[..r.nodes.len() - 3].windows(2)
            .map(|pair| pair[0].distance(pair[1])).sum::<f32>();
        lines.push(format!("From spring to mouth, {run:.0} m."));
    }
    (!lines.is_empty()).then(|| lines.join(" "))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rescue_notes_reveal_only_inspected_evidence_until_the_last_piece() {
        for order in [[0,1,2], [0,2,1], [1,0,2], [1,2,0], [2,0,1], [2,1,0]] {
            let mut j = Journal::default();
            assert!(rescue_note(&j).is_none());
            for (step, &i) in order.iter().enumerate() {
                let event = rescue::sites()[i].event;
                assert!(j.se(event));
                assert!(!j.se(event));
                let note = rescue_note(&j).unwrap();
                assert_eq!(note.contains("brought"), step == 2);
                if step < 2 {
                    for (n, place) in ["Crow’s Rest", "White Fleece", "Green Lid"].iter().enumerate() {
                        assert_eq!(note.contains(place), order[..=step].contains(&n));
                    }
                }
            }
        }
    }

    #[test]
    fn saddle_bearings_and_returning_visitors_use_their_own_records() {
        let mut j = Journal::default();
        for nr in saddle::FIRST..saddle::FIRST + 4 {
            assert!(saddle::returning(nr, &j).is_none());
            j.klara.push(nr + 4);
            assert!(saddle::returning(nr, &j).is_some());
            j.klara.push(nr);
            assert!(saddle::returning(nr, &j).is_none());
        }
        let jury = waterline::records(9);
        assert!(ledtrad(jury.deck).1.unwrap().y > ledtrad(jury.below).1.unwrap().y);
        for n in 128..144 {
            let event = Worksite(n);
            let pass = saddle::bearing(event).unwrap();
            assert_eq!(ledtrad(event), (pass.clue.to_owned(), Some(pass.point)));
        }
    }

    #[test]
    fn river_notes_grow_upstream_and_bearings_distinguish_deck_from_water() {
        let r = waterline::pip();
        let b = waterline::records(r.index);
        let mut j = Journal::default();
        assert_eq!(river_note(r, &j), None);
        j.se(b.mouth);
        let text = river_note(r, &j).unwrap();
        assert!(text.contains(r.mouth) && !text.contains(r.source));
        j.se(b.below);
        j.se(b.spring);
        let complete = river_note(r, &j).unwrap();
        assert!(complete.contains("665 m") && complete.contains("beneath"));
        assert!(complete.find(r.source).unwrap() < complete.find(r.mouth).unwrap());
        for other in rivers::all().iter().filter(|x| x.index != r.index) {
            assert_eq!(river_note(other, &j), None);
        }
        let pos = |event| ledtrad(event).1.unwrap();
        assert_eq!(pos(b.spring), r.nodes[0]);
        assert_eq!(pos(b.mouth), waterline::mouth(r));
        assert!(pos(b.deck).y > pos(b.below).y + 3.);
    }
}
