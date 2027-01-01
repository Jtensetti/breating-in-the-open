//! Longer stories told by people the traveller has already met.
//! A chapter is an ordinary job with a host, something that came before it and
//! sometimes a rival: settle one and the other can no longer happen.
//! Nobody here decides what the lowest handprint means. See NB-03.
use super::{Arbete, Journal, Mal::*, Moment, Spar::*};
use crate::{
    data::{Sak, VARA},
    varld::{by, hojd},
    vec2, vec3,
};

pub const EPHRA: u8 = 55;
/// The two places the sheet can end up. Each closes the other.
pub const ARCHIVE: u8 = 58;
pub const SCHOOL: u8 = 59;
pub const TABLE: u8 = 62;
/// Errands between two homes, in the order of the peoples.
pub const ERRANDS: u8 = 70;

/// The two homes an errand runs between, for the trust it earns them.
pub fn homes(nr: u8) -> Option<(u8, u8)> {
    nr.checked_sub(ERRANDS).filter(|&h| h < 4).map(|h| (h, (h + 1) % 4))
}

/// What the person who did not get the sheet says afterwards.
pub fn without(host: u8, j: &Journal) -> Option<&'static str> {
    match host {
        EPHRA if j.klara.contains(&SCHOOL) => Some("There’s a clean patch on my table where it lay. I’ve drawn round it. Go and look at it at low water, the light’s better."),
        ETTA if j.klara.contains(&ARCHIVE) => Some("Ephra sent a copy down, in her own hand. She’s even drawn the smudge. The jackets hang either side of it."),
        _ => None,
    }
}

const ETTA: u8 = 37;
const BRAM: u8 = 4;
const RAIDS: u16 = 0b1111 << 4;

pub(super) fn append(v: &mut Vec<Arbete>) {
    assert_eq!(v.len(), EPHRA as usize);
    let q = by(2) + vec2(-7., 4.);
    v.push(Arbete {
        nr: EPHRA,
        namn: "Ephra Vale",
        ort: "Crow's Rest",
        pos: vec3(q.x, hojd(q.x, q.y), q.y),
        titel: "As far up as the notch",
        fraga: "My sheet for White Net is a month old. Go by and see how far up the posts the snow reaches. Don’t guess. People walk by these.",
        svar: "Past the second notch? Then the flag moves today. Mind your sleeve, that ink’s the whole north coast.",
        mal: vec![Bevittna(Gard(0, 0))],
        lon: 24,
        vara: Sak::Frostglas,
        hos: None,
        efter: &[],
        rival: None,
    });
    let mut tell = |hos: u8, efter, titel, fraga, svar, mal, lon, vara| {
        let host = &v[hos as usize];
        assert!(host.hos.is_none(), "{titel}: the host has no body");
        let (namn, ort, pos) = (host.namn, host.ort, host.pos);
        let nr = v.len() as u8;
        let rival = match nr { ARCHIVE => Some(SCHOOL), SCHOOL => Some(ARCHIVE), _ => None };
        v.push(Arbete { nr, namn, ort, pos, titel, fraga, svar, mal, lon, vara, hos: Some(hos), efter, rival });
    };
    // The Still Accord, from a receipt to a table.
    tell(
        ETTA, &[ETTA],
        "The stamp on the order",
        "Somebody paid for those jackets. There’s a stamp on the order that isn’t the ferry’s and isn’t the school’s. Ask Mara if it was on her receipt too. Ephra Vale at Crow’s Rest draws her maps on old letter paper. She’s turned over more stamps than anyone.",
        "On Ephra’s paper? That sheet is from the people who shut the airways. So the same hands did both. I’d have liked them better one at a time.",
        vec![Bevittna(Motte(5)), Bevittna(Motte(EPHRA))], 40, Sak::Vass,
    );
    tell(
        EPHRA, &[56],
        "Held from below",
        "I let a child draw a house on this. Turn it over. Four delegations agreed to stop the air for a while, and there are four hands to prove it. The lowest one pushed from underneath. I’d like to know on what. Wake a Breath Pillar, any of the four, and look at its lever. Take people with you.",
        "Worn on the underside. So somebody stood below it. Holding it open, or helping it shut? I can draw you a pass in fog. I can’t draw that.",
        vec![Vunnit(RAIDS)], 70, Sak::Frostglas,
    );
    tell(
        EPHRA, &[57],
        "Under glass",
        "One sheet, and two people asking. Leave it here and I’ll put it under frostglass and read it to whoever climbs up. Etta wants it on the wall at the Inkwell. The paper won’t stand being moved twice, so this is the only time I’ll ask. Bring me a piece of glass if it stays.",
        "It’ll outlast the glue now. Come back when the air’s moving and I’ll read it properly.",
        vec![Lamna(Sak::Frostglas, 1)], 30, Sak::Frostglas,
    );
    tell(
        ETTA, &[57],
        "Level with the third desk",
        "Ephra says she’ll give up that sheet if the school wants it. I do. They could hang it where the jackets hung. It’ll only bear moving once, so if you’d sooner it stayed under her glass, say so to her and not to me. I need wood for a frame, and Orin to tell us how high the water comes.",
        "Low enough for a child to read. The fourth hand comes level with the third desk. Calder wants the boat’s name on it as well.",
        vec![Lamna(Sak::Tra, 1), Bevittna(Motte(38))], 30, Sak::Vass,
    );
    tell(
        EPHRA, &[ARCHIVE],
        "Read in the same voice",
        "Four pillars awake, and the way opens at Old Survey. Whatever they shut in is still down there, still holding its breath. If it kneels, feel along the underside of the band. Somebody did, once. I’ll have the sheet out when you’re back.",
        "Aven Bell. Edric May. Neris Hale. Kit Lorn. That’s all they signed. The rest is in somebody else’s hand.",
        vec![Vunnit(1 << 8)], 90, Sak::Frostglas,
    );
    tell(
        ETTA, &[SCHOOL],
        "The one still down there",
        "People stand in front of that sheet and forget their boats. There’s a chair in there for the man who went back. Somebody ought to go down for the one who’s been holding its breath all this time. Old Survey opens when four pillars are awake. I’ll leave the line open.",
        "We rang the bell when the air came. Somebody’s chalked four names on the wall, and a fifth line with nothing on it. I told them to leave it.",
        vec![Vunnit(1 << 8)], 90, Sak::Vass,
    );
    tell(
        BRAM, &[60, 61],
        "The door has to come off",
        "We’ve a long table and a narrow house. Someone has to take the door off. You’re allowed to sit down before you’ve done anything, but a bowl of soup would get you nearer the bread.",
        "Pass that along. No, the big one. That chair? Someone’s just been sitting there. It’s yours.",
        vec![Lamna(Sak::Soppa, 1)], 40, Sak::Soppa,
    );
    // What a neighbour lost behind a door.
    tell(
        1, &[1],
        "Five mats, one door",
        "There’s a house on the shore that won’t stay on its own doormat. My cousin went in to mend a hinge and came out in someone else’s hat. See if it can be walked from end to end. Mind the washing.",
        "It turns with the draught? There was a model of it in the chandler’s window all my life. I thought the man just couldn’t build.",
        vec![Vunnit(1 << 1)], 45, Sak::Vass,
    );
    tell(
        3, &[3],
        "The birds turn first",
        "They’re keeping animals behind a wall, and one of ours is in there. I heard her answer. The head man wears a blindfold, so he isn’t the one to worry about. Watch which way the birds turn.",
        "She came down the road on her own and pushed the gate open with her nose. Didn’t so much as look at me.",
        vec![Vunnit(1 << 2)], 45, Sak::Dansten,
    );
    tell(
        2, &[2],
        "A wick for the last mile",
        "One of our runners went in under the trees with a lantern and came out without it. He says it’s still burning. He says something was following it. Would you look? Keep the flame out of the crosswind.",
        "Still warm. He’s been sitting by the window all evening pretending he wasn’t.",
        vec![Vunnit(1 << 3)], 45, Sak::Frostglas,
    );
    // Four homes, four pillars. The same work can be done for the sheet.
    tell(
        0, &[0],
        "Bread for Thursday",
        "I’ve sold loaves I haven’t baked, and promised the growers water they haven’t got. It all goes to the smelters under Orrek. There are people on the galleries who’d open the sluice if they could get down alive. It’ll want eight of you.",
        "Hear that in the gutter? It’s brown, and it’s late, and it’s water. Thursday’s bread can be Friday’s.",
        vec![Vunnit(1 << 4)], 80, Sak::Malm,
    );
    tell(
        1, &[1],
        "A chime for every house",
        "My grandmother’s street is under the lake, and the lake won’t lie still. Something’s hung up on a chain below the old yard. It lifts, and the water goes with it. If it came free I could put a chime on each chimney. Take divers, and people who can stay dry.",
        "It’s lying flat. First time I’ve seen the roofs. Every house has its own note, did you know? The baker’s is sharp.",
        vec![Vunnit(1 << 5)], 80, Sak::Vass,
    );
    tell(
        2, &[2],
        "Nutshells on the rail",
        "I leave nuts out for a woman who went up to the hollow court and didn’t come down. The suits of armour in there do whatever they last saw. She never could stand still. Take enough people that one of you can.",
        "A wet mitten on the hook this morning. The left one. She always took the left one off to eat.",
        vec![Vunnit(1 << 6)], 80, Sak::Frostglas,
    );
    tell(
        3, &[3],
        "The dry way through",
        "The herd’s caught on the wrong side of the storm with its young. The mother circles and the lightning goes where she goes. She isn’t angry. Open them a dry way and she’ll lead it off by herself. Don’t go with fewer than eight.",
        "Last one’s through! Did you see her look back? Everyone says they don’t.",
        vec![Vunnit(1 << 7)], 80, Sak::Dansten,
    );
    // Each home needs something from the next one along.
    for (home, titel, fraga, svar) in [
        (0, "Something to carry it in", "I’ve more loaves than arms. They weave a good basket in Brindlewick, if they’ll still sell to us. Talk to Edda, and bring reed from over there. Don’t haggle. I want there to be a next time.", "Look at that edge! Tell her, no. I’ll tell her myself. Is it far?"),
        (1, "To see what’s coming", "Our lookout’s glass cracked and we can’t see who’s on the ice. Crow’s Rest grinds the clear kind. Talk to Tallis and bring me two pieces. We’ve not been good neighbours. Say that it’s from me.", "He sent the clear ones. I’d have sent the cloudy ones, if it was me. I’ll think about that."),
        (2, "A stone that answers", "The storm warning’s no use if it comes with the storm. Reedle has stones that hum beforehand. Talk to Toma and bring two. If he wants to bet on it, don’t.", "It’s humming. There’s not a cloud. All right. We’ll tell Reedle what we see from up here, if they’ll listen."),
        (3, "Shoes for the road", "The ground round the stakes is glass after every storm. We need proper iron, and the good ore’s in Old Kettle. Talk to Nella and bring two. I owe someone there an apology. It might even be her.", "It was her. She’d forgotten. I’ve been crossing the road for nine years."),
    ] {
        let next = (home + 1) % 4;
        tell(home, [&[0u8][..], &[1], &[2], &[3]][home as usize], titel, fraga, svar,
            vec![Bevittna(Motte(next)), Lamna(VARA[next as usize], 2)], 30, VARA[home as usize]);
    }
    // These wait for the world rather than for the traveller.
    tell(
        17, &[17],
        "One more bottle",
        "That bottle had been through the ground first. I want to know what it’s like when it comes straight down. Stand here with me in the next shower. Two berries, in case it’s a long one.",
        "Tastes of nothing at all. Lovely. That’s what I’ve been trying to get it to do.",
        vec![Nu(Moment::Rain), Lamna(Sak::Bar, 2)], 20, Sak::Vass,
    );
    tell(
        26, &[26],
        "Count the other windows",
        "Come by after dark. There used to be eleven lights you could see from this step. I’d like someone else to count. Bring a stick for the brazier, or I’ll count your coat buttons by mistake.",
        "Nine, with ours. That low one wasn’t there last winter, so somebody’s moved in.",
        vec![Nu(Moment::Night), Lamna(Sak::Tra, 1)], 20, Sak::Frostglas,
    );
    tell(
        20, &[20],
        "Every bed but one",
        "When a pillar wakes the draught turns in our chimney, and the next day there are people on the road. I’ve never once had the house full. If you hear of a pillar breathing, come and tell me. Bring soup. I’ll never have made enough.",
        "All of them! Well, all but one. I like to keep one.",
        vec![Nu(Moment::Awake), Lamna(Sak::Soppa, 1)], 26, Sak::Frostglas,
    );
}

#[cfg(test)]
mod tests {
    use super::super::{Journal, Moment, alla, arbete};
    use super::*;
    use crate::{
        instans::Rum,
        kropp::Omgivning,
        varld::{Varld, towns::people::DAY},
    };

    #[test]
    fn every_chapter_can_be_reached_and_one_choice_closes_the_other() {
        // Either place for the sheet leads to the table, never both.
        for (kept, lost, last) in [(ARCHIVE, SCHOOL, 60), (SCHOOL, ARCHIVE, 61)] {
            let mut j = Journal::default();
            j.klara.push(ETTA);
            for nr in [56, 57, kept, last, TABLE] {
                let a = arbete(nr).unwrap();
                assert!(a.oppet(&j), "{nr}");
                j.klara.push(nr);
            }
            assert!(!arbete(lost).unwrap().oppet(&j));
            assert!(!arbete(121 - last).unwrap().oppet(&j));
            assert_eq!(without(EPHRA, &j).is_some(), kept == SCHOOL);
            assert_eq!(without(ETTA, &j).is_some(), kept == ARCHIVE);
        }
        for a in alla() {
            assert!(a.efter.iter().all(|&n| n < a.nr), "{} waits for itself", a.titel);
            assert!(a.rival.is_none_or(|n| arbete(n).unwrap().rival == Some(a.nr)));
            assert!(a.hos.is_none() || a.nr > EPHRA);
        }
        let errands: Vec<_> = (0..alla().len() as u8).filter_map(homes).collect();
        assert_eq!(errands, [(0, 1), (1, 2), (2, 3), (3, 0)]);
    }

    #[test]
    fn rain_and_night_come_to_the_people_who_wait_for_them() {
        let none = [false; 4];
        let moments: Vec<_> = alla().iter().flat_map(|a| a.mal.iter().filter_map(move |m| match m { super::super::Mal::Nu(x) => Some((a, *x)), _ => None })).collect();
        assert_eq!(moments.len(), 3);
        for (a, x) in moments {
            if x == Moment::Awake {
                assert!(!x.holds(a.pos, 0., &none) && x.holds(a.pos, 0., &[false, false, true, false]));
                continue;
            }
            let held = (0..(DAY as usize)).filter(|&t| x.holds(a.pos, t as f64, &none)).count();
            assert!((60..1300).contains(&held), "{}: {held} s a day", a.titel);
        }
    }

    #[test]
    fn ephra_stands_clear_of_walls_and_neighbours() {
        let p = arbete(EPHRA).unwrap().pos;
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 12., extra: &[], falt: &|_, _| None, borta: &|_| false };
        let mut near = vec![];
        o.hinder(p, 1.2, &mut near);
        assert!(near.iter().all(|h| h.y1 <= p.y || h.avst(p.x, p.z).0 > 0.9), "Ephra is in a wall");
        assert!(alla().iter().filter(|a| a.hos.is_none() && a.nr != EPHRA).all(|a| a.pos.distance(p) > 5.));
    }
}
