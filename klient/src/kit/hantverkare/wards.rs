//! A district supplies the work clothes and tools. Each resident keeps
//! their own profile and leaves weapons and player equipment at home.
use super::*;
use karna::varld::wards::{District, Screen};
use karna::{varld, vec2};

const TRADES: usize = 3;
pub(super) const COUNT: usize = TRADES * varld::REGION.len();

/// Road parties are neutral even in their home market. Their clothes follow
/// the local trade, never their political allegiance. Keep the islands
/// separate from the port below and leave the neutral market in Leth mixed.
fn community(people: usize, p: Vec3) -> Option<usize> {
    if people < varld::REGION.len() {
        return Some(people);
    }
    if varld::ar_under(p.y) || varld::o_hojd(p).is_some() {
        return None;
    }
    let q = vec2(p.x, p.z);
    if q.length_squared() > varld::HEM_R * varld::HEM_R {
        return Some(varld::wards::district(varld::bygd(q)).people as usize);
    }
    (0..varld::REGION.len()).find(|&i| q.distance_squared(varld::by(i)) < varld::BY_FRED.powi(2))
}

/// The same shelter shades the drovers at Salt Hoof and the water
/// carriers at Ladles. Their loads differ even under the same awning.
fn yard_trade(d: &District) -> usize {
    match d.screen {
        Screen::Sled => 0,                    // hauling rope
        Screen::Creel => 2,                   // fish trap
        Screen::Spool => 2,                   // bundled spars
        Screen::Canopy if d.people == 1 => 1, // cork line
        Screen::Canopy => 0,                  // crook
        Screen::Stone | Screen::Cask => 1,    // maul
        Screen::Kiln => 0,                    // bellows
        Screen::Log => 1,                     // fruit basket
    }
}

pub(super) fn outfit(id: u64, people: usize, p: Vec3) -> usize {
    // The full work round lies within 18 m of the screen. Check in
    // three dimensions so a person above the yard keeps their own kit.
    if people >= varld::REGION.len() {
        for w in varld::wards::all() {
            if w.yard().distance_squared(p) <= 18. * 18. {
                let d = varld::wards::district(w.index);
                return TRAVELLERS + d.people as usize * TRADES + yard_trade(d);
            }
        }
    }
    if let Some(i) = community(people, p) {
        TRAVELLERS + i * TRADES + (id % TRADES as u64) as usize
    } else {
        (id % TRAVELLERS as u64) as usize
    }
}

impl F {
    pub(super) fn local_crew(&mut self, slot: usize, profile: Option<usize>) {
        let i = slot / TRADES;
        let trade = slot % TRADES;
        let k = Kropp {
            rock: callings::CLOTH[i],
            arm: [LINNE, 0x84b9a2, 0x657899, 0xe9aa5d][i],
            byxa: [0x312c32, 0x253c45, 0x323143, 0x542d36][i],
            krage: [0xc95c2d, 0x75b5a0, LINNE, 0xeab252][i],
            balte: [LADER, 0x9b4838, 0x453951][trade],
            bredd: [0.219, 0.18, 0.211, 0.186][i] + trade as f32 * 0.005,
            fall: [0.55, 0.75, 0.34, 0.65][i] - trade as f32 * 0.025,
            vid: [0.249, 0.21, 0.259, 0.23][i],
            bara: i == 1,
            ..BAS
        };
        self.resident(k, profile);
        match i {
            0 => self.hearthbound(trade, &k),
            1 => self.merefolk(trade),
            2 => self.skeld(trade),
            3 => self.stormkin(trade),
            _ => unreachable!("missing crew for region {i}"),
        }
    }

    fn hearthbound(&mut self, trade: usize, k: &Kropp) {
        self.forklade([0x463334, 0x905738, 0x583a31][trade], k);
        self.bal();
        for s in [-1., 1.] {
            self.ror(
                LADER,
                RAK,
                vec3(s * 0.103, 1.395, 0.085),
                vec3(s * 0.075, 1.264, 0.169),
                0.019,
                0.019,
            );
            if self.fin {
                self.klot(
                    MASSING,
                    BRONS,
                    vec3(s * 0.075, 1.264, 0.179),
                    Vec3::splat(0.013),
                );
            }
        }
        self.hand(1., |f| match trade {
            0 => {
                // A portable bellows with paired wooden cheeks.
                let o = vec3(0.065, -0.31, 0.);
                f.ror(TRA, RAK, Vec3::Y * 0.05, o, 0.019, 0.024);
                f.klot(LADER, RAK, o, vec3(0.14, 0.184, 0.086));
                for z in [-0.066, 0.066] {
                    f.klot(LJUST, RAK, o + Vec3::Z * z, vec3(0.14, 0.187, 0.028));
                }
                f.ror(
                    JARN,
                    BRONS,
                    o - Vec3::Y * 0.1,
                    o - Vec3::Y * 0.34,
                    0.042,
                    0.014,
                );
            }
            1 => {
                f.hammare(JARN, BRONS, vec3(0.155, 0.062, 0.058));
                f.lada(
                    MASSING,
                    BRONS,
                    vec3(0., -0.34, 0.12),
                    vec3(0.032, 0.067, 0.063),
                );
            }
            _ => {
                // Hinged tongs holding a cold billet.
                let pin = vec3(0.05, -0.28, 0.);
                for s in [-1., 1.] {
                    let jaw = vec3(0.079 + s * 0.055, -0.425, 0.);
                    f.ror(JARN, BRONS, vec3(-s * 0.022, 0.09, 0.), pin, 0.014, 0.016);
                    f.ror(JARN, BRONS, pin, jaw, 0.016, 0.02);
                }
                f.lada(
                    0x443c3b,
                    RAK,
                    vec3(0.079, -0.484, 0.),
                    vec3(0.046, 0.112, 0.044),
                );
            }
        });
    }

    fn merefolk(&mut self, trade: usize) {
        // A short oilskin sits below the gill fans. Reed ribs stop
        // the raised collar from blowing back into the face.
        self.krage([0x92ad5b, 0xc07b43, 0x69a69a][trade], 1.12, 0.273);
        self.svarv(
            LJUST,
            VAV,
            Vec3::ZERO,
            &[(1.115, 0.278), (1.147, 0.276)],
            0.72,
        );
        self.hand(1., |f| match trade {
            0 => {
                f.stav(TRA, 0.85);
                f.svarv(
                    LJUST,
                    RAK,
                    Vec3::ZERO,
                    &[
                        (-0.836, 0.082),
                        (-0.765, 0.11),
                        (-0.464, 0.084),
                        (-0.36, 0.026),
                    ],
                    0.25,
                );
                f.lada(LADER, RAK, Vec3::Y * 0.837, vec3(0.059, 0.018, 0.019));
            }
            1 => {
                // A line of corks with a weighted end.
                f.ror(REP, VAV, Vec3::ZERO, Vec3::Y * -0.63, 0.01, 0.01);
                for i in 1..=4 {
                    let c = if i % 2 == 0 { LINNE } else { 0xdc632a };
                    f.klot(
                        c,
                        RAK,
                        Vec3::Y * (-0.134 * i as f32),
                        vec3(0.059, 0.05, 0.059),
                    );
                }
                f.klot(JARN, BRONS, Vec3::Y * -0.634, Vec3::splat(0.035));
            }
            _ => {
                let o = vec3(0.073, -0.39, 0.);
                for s in [-1., 1.] {
                    f.ror(
                        REP,
                        VAV,
                        Vec3::ZERO,
                        o + vec3(0., 0.14, 0.108 * s),
                        0.009,
                        0.009,
                    );
                }
                f.svarv(
                    0x86663c,
                    VAV,
                    o,
                    &[(-0.19, 0.13), (0., 0.152), (0.157, 0.117)],
                    1.,
                );
                f.svarv(LJUST, VAV, o, &[(0.123, 0.135), (0.167, 0.13)], 1.);
                f.svarv(0x47312a, RAK, o, &[(0.16, 0.074), (0.17, 0.075)], 1.);
                if f.fin {
                    for j in 0..10 {
                        let a = TAU * j as f32 / 10.;
                        let r = vec3(a.sin(), 0., a.cos());
                        f.ror(
                            REP,
                            VAV,
                            o + r * 0.136 - Vec3::Y * 0.19,
                            o + r * 0.161,
                            0.007,
                            0.007,
                        );
                    }
                }
            }
        });
    }

    fn skeld(&mut self, trade: usize) {
        self.krage(0x566482, 1.188, 0.301);
        self.svarv(
            LINNE,
            PALS,
            Vec3::ZERO,
            &[(1.157, 0.309), (1.221, 0.305)],
            0.72,
        );
        self.halsduk(0xe57934);
        match trade {
            0 => {
                // Rope coiled across a pack, loop visible in profile.
                self.axelremmar(LADER);
                self.lada(
                    0x885a43,
                    VAV,
                    vec3(0., 1.119, -0.212),
                    vec3(0.178, 0.188, 0.098),
                );
                self.ring(REP, VAV, vec3(0., 1.153, -0.33), 0.213, 0.052, 0.036);
                self.lada(
                    LADER,
                    RAK,
                    vec3(0., 1.345, -0.326),
                    vec3(0.031, 0.05, 0.056),
                );
            }
            1 => self.hand(1., |f| {
                f.ror(TRA, RAK, Vec3::Y * -0.515, Vec3::Y * 0.392, 0.021, 0.022);
                let top = Vec3::Y * 0.394;
                f.lada(JARN, BRONS, top, vec3(0.066, 0.032, 0.031));
                f.ror(
                    JARN,
                    BRONS,
                    top,
                    top + vec3(0.222, -0.068, 0.),
                    0.041,
                    0.006,
                );
            }),
            _ => {
                self.axelremmar(LADER);
                for x in [-0.154, 0.154] {
                    self.lada(TRA, RAK, vec3(x, 1.257, -0.204), vec3(0.023, 0.562, 0.031));
                    self.lada(
                        LADER,
                        RAK,
                        vec3(x, 1.149, -0.192),
                        vec3(0.031, 0.045, 0.055),
                    );
                }
                for j in 0..5 {
                    self.lada(
                        LJUST,
                        RAK,
                        vec3(0., 0.798 + j as f32 * 0.232, -0.205),
                        vec3(0.145, 0.017, 0.021),
                    );
                }
            }
        }
    }

    fn stormkin(&mut self, trade: usize) {
        // Keep the flag on the side opposite the tail.
        self.krage([0xc27538, 0xaf4741, 0xa58458][trade], 1.065, 0.321);
        self.svarv(
            LINNE,
            VAV,
            Vec3::ZERO,
            &[(1.06, 0.326), (1.093, 0.323)],
            0.72,
        );
        self.axelremmar(LADER);
        self.lada(
            LADER,
            RAK,
            vec3(0., 1.122, -0.22),
            vec3(0.154, 0.129, 0.079),
        );
        let base = vec3(0.126, 1.019, -0.255);
        let top = vec3(0.321, 1.964, -0.239);
        self.ror(TRA, RAK, base, top, 0.013, 0.009);
        self.b.f(0xe35729).mask(VAV).duk(
            top,
            top + vec3(0.29, -0.098, -0.065),
            top + vec3(0.217, -0.12, -0.056),
            top + vec3(-0.032, -0.157, 0.),
        );
        self.hand(-1., |f| match trade {
            0 => {
                f.stav(TRA, 1.);
                let bend = vec3(-0.11, 0.989, 0.);
                f.ring(LJUST, RAK, bend, 0.134, 0.031, 0.018);
            }
            1 => f.korg(vec3(-0.01, 0., 0.), 0.115, Some(0xcd963e)),
            _ => {
                for x in [-0.242, -0.146, -0.05] {
                    f.ror(
                        LJUST,
                        RAK,
                        vec3(-x * 0.3, -0.325, 0.),
                        vec3(x, 1.066, 0.),
                        0.018,
                        0.011,
                    );
                }
                for y in [-0.125, 0.115] {
                    f.lada(LADER, RAK, Vec3::Y * y, vec3(0.055, 0.018, 0.022));
                }
            }
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::{LA, OAR, REGION, YTTRE, by, wards};
    use std::collections::{HashMap, HashSet};

    #[test]
    fn each_starting_square_has_all_five_profiles() {
        // Server original_population counts residents within each 64 m cell.
        // The leader precedes eight civilians in each home square.
        // Household dialogue mentions particular horns, ears and fins.
        // Keep the speaker indices aligned with server/innehall/households.
        let neighbours = [
            [1, 2, 0, 3, 4, 0, 2, 3],
            [2, 3, 1, 2, 4, 0, 0, 1],
            [4, 0, 2, 3, 4, 0, 1, 1],
            [2, 3, 4, 0, 0, 1, 2, 1],
        ];
        for i in 0..REGION.len() {
            let mut cells = HashMap::new();
            let mut resident = |q: karna::Vec2| {
                let cell = |v: f32| (v / 64.).floor() as i16 as u16 as u64;
                let base = 1 << 63 | cell(q.x) << 24 | cell(q.y) << 8;
                let ordinal = cells.entry(base).or_insert(0_u64);
                let id = base | *ordinal;
                *ordinal += 1;
                id
            };
            resident(by(i) + vec2(4., 3.));
            let mut profiles = HashSet::new();
            for k in 0..8 {
                let a = k as f32 * 0.785 + 0.4;
                let q = by(i) + vec2(a.cos(), a.sin()) * (11. + (k % 3) as f32 * 4.);
                let id = resident(q);
                let slot = (bybo(id, i, vec3(q.x, 8.2, q.y)).0 - CIVILIANS) as usize;
                assert_eq!((slot % OUTFITS - TRAVELLERS) / TRADES, i);
                assert_eq!(slot / OUTFITS, neighbours[i][k], "neighbour {i}/{k}");
                profiles.insert(slot / OUTFITS);
            }
            assert_eq!(profiles.len(), 5, "home {i}");
        }
    }

    #[test]
    fn road_neighbours_keep_their_faces_when_their_tools_change() {
        const ROAD: u64 = 1 << 63 | 1 << 50;
        let mut drovers = HashSet::new();
        for ward in wards::all() {
            let i = ward.index as u64;
            let street = ROAD | (3760 + 2 * i) << 4;
            let yard = ROAD | (3820 + i) << 4;
            let party = [street, street + 1, street + 16];
            let faces: HashSet<_> = party.map(species).into_iter().collect();
            assert_eq!(faces.len(), 3, "{}", ward.name);
            drovers.insert(species(yard));
            for id in party.into_iter().chain([yard]) {
                let key = |p| (bybo(id, REGION.len(), p).0 - CIVILIANS) as usize;
                let work = key(ward.yard());
                let travel = key(vec3(LA.x, 8.2, LA.y));
                assert_eq!(work / OUTFITS, travel / OUTFITS);
                assert_eq!(work / OUTFITS, (species(id) + 1) as usize);
                let trade = (work % OUTFITS - TRAVELLERS) % TRADES;
                assert_eq!(trade, yard_trade(wards::district(ward.index)));
                assert!(travel % OUTFITS < TRAVELLERS);
            }
        }
        assert_eq!(drovers.len(), 5);
    }

    #[test]
    fn crews_match_their_home_and_port_at_street_level_only() {
        let street = |q: karna::Vec2| vec3(q.x, 8.2, q.y);
        let neutral = REGION.len();
        for i in 0..REGION.len() {
            assert_eq!(community(neutral, street(by(i))), Some(i));
            assert_eq!(community(i, street(LA)), Some(i));
        }
        for (i, town) in YTTRE.iter().enumerate() {
            let people = wards::district(i).people as usize;
            assert!(people < neutral);
            assert_eq!(
                community(neutral, street(town.mitt)),
                Some(people),
                "{}",
                town.ort
            );
            let ward = &wards::all()[i];
            let yard = ward.yard();
            let slot = outfit(0, neutral, yard);
            assert_eq!((slot - TRAVELLERS) / TRADES, people);
            for offset in [-16.5, 4.5] {
                let walk = yard
                    + vec3(ward.right.x, 0., ward.right.y) * offset
                    + vec3(ward.back.x, 0., ward.back.y) * 6.5;
                assert_eq!(outfit(1, neutral, walk), slot, "{}", ward.name);
            }
            assert_eq!(
                community(neutral, ward.yard()),
                Some(people),
                "{}",
                ward.name
            );
        }
        assert_eq!(community(neutral, street(LA)), None);
        for &(x, z, h, _) in &OAR {
            assert_eq!(community(neutral, vec3(x, h, z)), None);
            assert!(outfit(1, neutral, vec3(x, h, z)) < TRAVELLERS);
        }
    }
}
