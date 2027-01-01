//! What the living make themselves heard with: calls of the wild animals after
//! docs/BESTIARY.md, benches at work, a door in its frame and a street in talk.
use super::{Brus, Filter, HZ, Lager, brus, gnister, klang, ton};
use crate::fauna::Wild;
use karna::data::Sort;
use karna::varld::towns::architecture::RoomUse;

/// The kinds the server moves, from the Stifling to the Bellowram, in the order of `data::Sort`.
pub const MOBS: [&str; 12] = [
    "mob_stifling", "mob_grudgeback", "mob_bellower", "mob_warden", "mob_beamer", "mob_orrumbel", "mob_siltwhale", "mob_brindlehorn",
    "mob_copperjaw", "mob_gullump", "mob_skerrick", "mob_bellowram",
];
pub fn mob(kind: Sort) -> Option<&'static str> {
    (kind as usize).checked_sub(Sort::Kvaving as usize).and_then(|i| MOBS.get(i)).copied()
}

pub const NAMES: [&str; 46] = [
    "call_whifflet", "call_vaskyr", "call_ray", "call_mosswick", "call_ferryback", "call_drellak", "call_snowmantle", "call_duneskip",
    "call_kitewife", "call_thimblejay", "call_hailspinner", "call_potherpot", "call_snuffleback", "call_hare", "call_tatterwing", "call_beetle",
    "call_mournscale", "call_grumple", "call_elk", "call_rimehart", "call_fox", "call_ox", "call_petticoat", "call_gallopenny", "call_giltjack",
    "call_thrummaw", "call_courser", "call_cricket", "call_knellworm", "call_crab", "call_latchwing", "call_surveyor", "work_anvil",
    "work_mallet", "work_loom", "work_dough", "work_wash", "work_press", "work_page", "work_string", "work_scale", "work_sift", "work_pan",
    "door", "hoist", "sail",
];

/// Name, seconds between calls, loudness and how far off it is heard in metres.
pub struct Call(pub &'static str, pub f32, pub f32, pub f32);

/// The voice of a species. The rest live in silence: moths, fish, the snail,
/// the eel, and the Hushling, which swallows sound.
pub fn call(w: Wild) -> Option<Call> {
    use Wild::*;
    Some(match w {
        Whifflet => Call("call_whifflet", 11., 0.35, 35.),
        Vaskyr => Call("call_vaskyr", 26., 1.4, 100.),
        CradleRay => Call("call_ray", 34., 1.3, 100.),
        Mosswick => Call("call_mosswick", 17., 0.5, 30.),
        Ferryback => Call("call_ferryback", 29., 0.6, 45.),
        Drellak => Call("call_drellak", 19., 0.8, 60.),
        Snowmantle => Call("call_snowmantle", 23., 1., 70.),
        Duneskip => Call("call_duneskip", 14., 0.7, 55.),
        Kitewife => Call("call_kitewife", 13., 0.6, 50.),
        Thimblejay => Call("call_thimblejay", 9., 0.5, 50.),
        Hailspinner => Call("call_hailspinner", 21., 0.4, 25.),
        Potherpot => Call("call_potherpot", 18., 0.6, 35.),
        Snuffleback => Call("call_snuffleback", 12., 0.6, 35.),
        KilnHare => Call("call_hare", 24., 0.5, 30.),
        Tatterwing => Call("call_tatterwing", 21., 0.9, 90.),
        GallowsBeetle => Call("call_beetle", 8., 0.3, 20.),
        Mournscale => Call("call_mournscale", 31., 1.4, 100.),
        Grumple => Call("call_grumple", 15., 0.6, 35.),
        CragElk => Call("call_elk", 37., 1.2, 100.),
        Rimehart => Call("call_rimehart", 33., 1., 90.),
        Spindlefox => Call("call_fox", 22., 0.7, 70.),
        ChimeOx => Call("call_ox", 7., 0.7, 70.),
        Petticoat => Call("call_petticoat", 9., 0.5, 45.),
        Gallopenny => Call("call_gallopenny", 27., 0.9, 80.),
        Giltjack => Call("call_giltjack", 12., 0.5, 35.),
        Thrummaw => Call("call_thrummaw", 16., 1.5, 100.),
        BlacktideCourser => Call("call_courser", 25., 1.3, 100.),
        VeilCricket => Call("call_cricket", 5., 0.4, 30.),
        Knellworm => Call("call_knellworm", 20., 0.8, 60.),
        UmbrellaCrab => Call("call_crab", 10., 0.4, 25.),
        Latchwing => Call("call_latchwing", 7., 0.4, 45.),
        PaleSurveyor => Call("call_surveyor", 23., 0.7, 50.),
        Wickmoth | CressetEel | Glimmergill | Hushling | Lacefin | Sleepglass | Pilgrim => return None,
    })
}

/// The blow, rub or clink of a bench, and the seconds from one to the next.
pub fn bench(room: RoomUse) -> Option<(&'static str, f32)> {
    use RoomUse::*;
    Some(match room {
        Smithy => ("work_anvil", 1.15),
        Cooperage => ("work_mallet", 0.9),
        WoolHouse | NetLoft => ("work_loom", 1.5),
        Bakery | Kitchen | Dairy => ("work_dough", 2.1),
        Laundry => ("work_wash", 1.9),
        CiderPress => ("work_press", 3.7),
        CountingHouse | Archive => ("work_page", 4.3),
        SongHouse => ("work_string", 2.6),
        Market => ("work_scale", 5.1),
        SeedStore => ("work_sift", 1.7),
        School | WakeHouse | Watch | Home | Dormitory | Barracks => return None,
    })
}

/// True in the one frame where a beat falls on the clock every client shares.
/// Work in bursts of seven with a rest of three, as an arm does.
pub fn beat(t: f64, dt: f32, phase: f32, every: f32, rests: bool) -> bool {
    let slot = |t: f64| (t / every as f64 + phase as f64).floor() as i64;
    slot(t) != slot(t - dt as f64) && !(rests && slot(t).rem_euclid(10) > 6)
}

pub(super) fn recipe(name: &str) -> Vec<Lager> {
    match name {
        "call_whifflet" => vec![ton(0., 0.02, 0.05, 0.5, 1900., 2600., 0.08, 0.05), ton(0.14, 0.02, 0.07, 0.45, 2100., 2900., 0.09, 0.05)],
        "call_vaskyr" => vec![ton(0., 0.05, 0.5, 0.7, 980., 430., 0.7, 0.8), brus(0., 0.06, 0.4, 0.4, 2600., 1100., 0.3)],
        "call_ray" => vec![ton(0., 0.5, 0.9, 0.8, 148., 104., 1.6, 0.35), ton(0.3, 0.5, 0.8, 0.3, 222., 158., 1.5, 0.1)],
        "call_mosswick" => vec![ton(0., 0.03, 0.09, 0.7, 190., 150., 0.1, 0.5), ton(0.2, 0.03, 0.12, 0.6, 175., 132., 0.12, 0.5)],
        "call_ferryback" => vec![ton(0., 0.02, 0.12, 0.7, 130., 88., 0.15, 0.6), ton(0.26, 0.01, 0.05, 0.4, 300., 620., 0.06, 0.)],
        "call_drellak" => vec![gnister(0., 0.22, 0.8, 42.), ton(0.1, 0.12, 0.3, 0.7, 96., 68., 0.4, 0.7)],
        "call_snowmantle" => vec![brus(0., 0.08, 0.2, 0.9, 420., 170., 0.5), ton(0.02, 0.1, 0.25, 0.6, 92., 64., 0.3, 0.6)],
        "call_duneskip" => vec![ton(0., 0.02, 0.09, 0.8, 470., 290., 0.1, 0.9), ton(0.27, 0.02, 0.11, 0.8, 450., 270., 0.12, 0.9)],
        "call_kitewife" => vec![ton(0., 0.02, 0.08, 0.6, 760., 560., 0.1, 1.1), ton(0.2, 0.02, 0.11, 0.6, 820., 590., 0.12, 1.1)],
        "call_thimblejay" => vec![klang(0., 0.16, 0.5, 1480.), klang(0.3, 0.16, 0.5, 1480.), klang(0.6, 0.22, 0.5, 1480.)],
        "call_hailspinner" => vec![klang(0., 0.05, 0.4, 3300.), klang(0.09, 0.05, 0.35, 3520.), klang(0.15, 0.07, 0.35, 3910.)],
        "call_potherpot" => vec![ton(0., 0.14, 0.03, 0.4, 260., 420., 0.2, 0.3), brus(0.18, 0.01, 0.22, 0.9, 3800., 1700., 0.5)],
        "call_snuffleback" => (0..4).map(|i| brus(i as f32 * 0.17, 0.02, 0.045, 0.8, 640. - 60. * i as f32, 300., 0.3)).collect(),
        "call_hare" => vec![ton(0., 0.002, 0.05, 0.9, 150., 62., 0.05, 0.2), ton(0.19, 0.002, 0.06, 0.8, 145., 60., 0.05, 0.2)],
        "call_tatterwing" => (0..3).map(|i| ton(i as f32 * 0.42, 0.03, 0.13, 0.7, 690., 450., 0.22, 1.2)).collect(),
        "call_beetle" => (0..3).map(|i| brus(i as f32 * 0.07, 0.001, 0.012, 0.8, 2900., 1900., 0.3)).collect(),
        "call_mournscale" => vec![ton(0., 0.5, 0.5, 0.6, 165., 247., 1., 0.25), ton(0.95, 0.4, 0.9, 0.7, 262., 147., 1.5, 0.25)],
        "call_grumple" => vec![ton(0., 0.06, 0.16, 0.7, 118., 84., 0.2, 1.1), ton(0.22, 0.05, 0.2, 0.6, 104., 92., 0.2, 1.1)],
        "call_elk" => vec![ton(0., 0.35, 0.3, 0.6, 300., 640., 0.9, 0.35), ton(0.6, 0.1, 0.4, 0.6, 660., 380., 0.7, 0.35)],
        "call_rimehart" => vec![ton(0., 0.04, 0.16, 0.7, 540., 300., 0.25, 0.8), ton(0.38, 0.04, 0.2, 0.6, 500., 270., 0.3, 0.8)],
        "call_fox" => (0..3).map(|i| ton(i as f32 * 0.19, 0.01, 0.05, 0.7, 820., 1180. - 90. * i as f32, 0.05, 0.6)).collect(),
        "call_ox" => vec![klang(0., 0.5, 0.35, 523.), klang(0.24, 0.5, 0.3, 659.), klang(0.37, 0.6, 0.3, 392.)],
        "call_petticoat" => (0..6).map(|i| ton(i as f32 * 0.085, 0.008, 0.03, 0.6, if i % 2 == 0 { 1650. } else { 2200. }, 1900., 0.03, 0.05)).collect(),
        "call_gallopenny" => (0..5).map(|i| ton(i as f32 * 0.11, 0.02, 0.07, 0.7, 1120. - 130. * i as f32, 930. - 120. * i as f32, 0.06, 0.9)).collect(),
        "call_giltjack" => vec![klang(0., 0.08, 0.5, 2600.), klang(0.16, 0.1, 0.5, 2600.)],
        "call_thrummaw" => vec![ton(0., 0.3, 0.8, 1., 49., 41., 1., 0.9), gnister(0.2, 0.7, 0.4, 60.)],
        "call_courser" => vec![ton(0., 0.06, 0.5, 0.8, 420., 130., 0.7, 1.2), brus(0.1, 0.05, 0.4, 0.5, 900., 300., 0.4)],
        "call_cricket" => (0..7).map(|i| ton(i as f32 * 0.06, 0.006, 0.014, 0.5, 4200., 4300., 0.02, 0.)).collect(),
        "call_knellworm" => vec![ton(0., 0.25, 0.7, 0.4, 196., 196., 0., 0.4), ton(0.1, 0.25, 0.7, 0.4, 247., 247., 0., 0.4), ton(0.2, 0.25, 0.7, 0.4, 311., 311., 0., 0.4)],
        "call_crab" => vec![ton(0., 0.004, 0.03, 0.6, 380., 900., 0.04, 0.), ton(0.13, 0.004, 0.03, 0.5, 460., 1050., 0.04, 0.)],
        "call_latchwing" => (0..3).map(|i| ton(i as f32 * 0.07, 0.004, 0.025, 0.5, 3400., 2300., 0.03, 0.1)).collect(),
        "call_surveyor" => [392., 440., 494., 587., 494., 440.].iter().enumerate().map(|(i, &f)| ton(i as f32 * 0.2, 0.06, 0.16, 0.4, f, f, 0., 0.06)).collect(),

        "mob_stifling" => vec![brus(0., 0.1, 0.25, 0.8, 1700., 380., 0.25), ton(0., 0.08, 0.2, 0.4, 250., 160., 0.3, 1.)],
        "mob_grudgeback" => vec![ton(0., 0.1, 0.4, 0.9, 74., 52., 0.5, 1.2), klang(0.12, 0.3, 0.3, 410.)],
        "mob_bellower" => vec![ton(0., 0.1, 0.2, 0.7, 165., 300., 0.3, 1.), brus(0.18, 0.02, 0.2, 0.7, 700., 1800., 0.4)],
        "mob_warden" => vec![brus(0., 0.12, 0.14, 0.5, 3400., 5200., 0.3), ton(0.1, 0.1, 0.2, 0.35, 205., 190., 0.2, 0.9)],
        "mob_beamer" => vec![ton(0., 0.45, 0.2, 0.4, 330., 990., 0.9, 0.7), gnister(0.1, 0.5, 0.3, 300.)],
        "mob_orrumbel" => vec![ton(0., 0.35, 0.9, 1., 44., 33., 1.2, 0.8), gnister(0.1, 0.8, 0.5, 90.), brus(0., 0.3, 0.6, 0.5, 240., 90., 0.5)],
        "mob_siltwhale" => vec![ton(0., 0.5, 0.9, 0.9, 62., 87., 1.3, 0.3), brus(0.2, 0.4, 0.6, 0.4, 1900., 800., 0.6)],
        "mob_brindlehorn" => vec![ton(0., 0.05, 0.22, 0.7, 390., 265., 0.3, 0.9), klang(0.05, 0.22, 0.14, 820.)],
        "mob_copperjaw" => vec![klang(0., 0.1, 0.5, 690.), klang(0.13, 0.12, 0.5, 655.), gnister(0.05, 0.25, 0.5, 130.)],
        "mob_gullump" => vec![ton(0., 0.06, 0.16, 0.9, 118., 82., 0.16, 0.9), ton(0.3, 0.05, 0.24, 0.9, 96., 152., 0.2, 0.9)],
        "mob_skerrick" => vec![ton(0., 0.02, 0.09, 0.7, 880., 1340., 0.1, 1.1), ton(0.17, 0.02, 0.16, 0.7, 1290., 760., 0.18, 1.1)],
        "mob_bellowram" => vec![ton(0., 0.16, 0.7, 1., 108., 71., 0.8, 1.3), brus(0., 0.14, 0.5, 0.7, 520., 210., 0.3)],

        "work_anvil" => vec![klang(0., 0.35, 0.5, 1180.), brus(0., 0.001, 0.03, 0.8, 3600., 1400., 0.4), ton(0., 0.002, 0.05, 0.5, 210., 120., 0.04, 0.2)],
        "work_mallet" => vec![ton(0., 0.002, 0.06, 0.9, 330., 210., 0.05, 0.4), brus(0., 0.001, 0.025, 0.6, 1500., 700., 0.4)],
        "work_loom" => vec![brus(0., 0.02, 0.1, 0.35, 1100., 1900., 0.4), ton(0.18, 0.002, 0.04, 0.8, 250., 170., 0.03, 0.4), ton(0.31, 0.002, 0.03, 0.5, 300., 210., 0.03, 0.4)],
        "work_dough" => vec![brus(0., 0.004, 0.07, 0.9, 260., 110., 0.6), brus(0.4, 0.06, 0.1, 0.3, 1500., 900., 0.6)],
        "work_wash" => vec![brus(0., 0.05, 0.16, 0.7, 900., 2200., 0.5), ton(0.2, 0.01, 0.05, 0.3, 360., 760., 0.06, 0.)],
        "work_press" => vec![ton(0., 0.3, 0.3, 0.5, 92., 131., 0.7, 1.3), gnister(0.1, 0.4, 0.6, 30.)],
        "work_page" => vec![brus(0., 0.05, 0.07, 0.5, 2600., 4600., 0.6), brus(0.22, 0.01, 0.04, 0.35, 3100., 1800., 0.6)],
        "work_string" => vec![klang(0., 0.5, 0.35, 293.7), klang(0.26, 0.5, 0.3, 349.2), klang(0.52, 0.7, 0.3, 440.)],
        "work_scale" => vec![klang(0., 0.18, 0.4, 1750.), klang(0.11, 0.2, 0.3, 2050.)],
        "work_sift" => vec![brus(0., 0.08, 0.09, 0.6, 3000., 4800., 0.8), brus(0.28, 0.08, 0.09, 0.5, 4200., 2700., 0.8)],
        "work_pan" => vec![klang(0., 0.1, 0.3, 930.), brus(0.04, 0.1, 0.35, 0.5, 4200., 3300., 0.8)],
        "door" => vec![ton(0., 0.14, 0.1, 0.25, 310., 420., 0.25, 1.4), ton(0.3, 0.002, 0.05, 0.9, 140., 88., 0.05, 0.3), klang(0.31, 0.05, 0.2, 1300.)],
        "hoist" => vec![ton(0., 0.002, 0.025, 0.7, 420., 300., 0.02, 0.5), ton(0.06, 0.06, 0.16, 0.25, 128., 117., 0.2, 1.3)],
        "sail" => vec![brus(0., 0.16, 0.2, 0.6, 320., 780., 0.5), ton(0.1, 0.1, 0.1, 0.2, 205., 188., 0.2, 1.2)],
        _ => vec![],
    }
}

/// Nine people a few doors off. No word can be made out.
pub(super) fn crowd() -> Vec<f32> {
    let n = 7 * HZ as usize;
    let overlap = HZ as usize / 2;
    let mut out = vec![0f32; n + overlap];
    for v in 0..9u32 {
        let mut r = Brus(911 + v * 517);
        let low = 105. + 17. * v as f32;
        let (mut throat, mut mouth) = (Filter::default(), Filter::default());
        let (mut phase, mut left, mut pitch, mut vowel, mut level, mut goal) = (0f32, 0i32, low, 600f32, 0f32, 0f32);
        for x in &mut out {
            if left <= 0 {
                // One syllable, or a breath between two.
                left = ((0.14 + 0.05 * r.n()) * HZ) as i32;
                goal = f32::from(r.n() > -0.45) * (0.7 + 0.3 * r.n());
                pitch = low * (1.12 + 0.14 * r.n());
                vowel = 620. + 260. * r.n();
            }
            left -= 1;
            level += (goal - level) * 0.0012;
            phase = (phase + pitch / HZ).fract();
            let voice = (phase * 2. - 1.) * 0.5 + 0.12 * r.n();
            *x += level * (throat.steg(voice, vowel, 0.3).1 + 0.5 * mouth.steg(voice, vowel * 2.3, 0.35).1);
        }
    }
    super::river::seal(out, n)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_voice_is_known_and_no_two_species_share_one() {
        let mut heard = std::collections::HashSet::new();
        for c in Wild::ALL.iter().filter_map(|&w| call(w)) {
            assert!(NAMES.contains(&c.0) && heard.insert(c.0), "{}", c.0);
            assert!(c.1 > 4. && c.3 <= 100., "{}", c.0);
        }
        assert_eq!(heard.len(), 32);
        for room in [RoomUse::Smithy, RoomUse::Bakery, RoomUse::NetLoft, RoomUse::Market, RoomUse::Archive] {
            assert!(NAMES.contains(&bench(room).unwrap().0));
        }
        assert_eq!((mob(Sort::Kvaving), mob(Sort::Jattebock)), (Some(MOBS[0]), Some(MOBS[11])));
        assert!(mob(Sort::Folk).is_none() && mob(Sort::Slaggfadern).is_none());
        assert!(NAMES.iter().chain(&MOBS).all(|n| !recipe(n).is_empty()));
    }

    /// The same beats at any frame rate, never two for one.
    #[test]
    fn a_beat_falls_once_whatever_the_frame_rate() {
        let count = |dt: f64| (1..=(100. / dt) as i64).filter(|&i| beat(i as f64 * dt, dt as f32, 0.3, 1.25, true)).count();
        assert!((54..=58).contains(&count(1. / 64.)), "{}", count(1. / 64.));
        assert!(count(1. / 64.).abs_diff(count(1. / 16.)) <= 1);
        let v = crowd();
        let step = v.windows(2).map(|p| (p[1] - p[0]).abs()).fold(0., f32::max);
        assert!((v[0] - v[v.len() - 1]).abs() <= step && v.iter().all(|x| x.abs() < 0.83));
    }
}
