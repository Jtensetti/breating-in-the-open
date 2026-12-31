//! Permanent residents. The server sends one number per person. Hair,
//! markings, hat and cloth all come from it, so the same number draws the
//! same person for everyone, today and after every restart.
//!
//! Placeholder performers: the outfit parts of the ordinary townsfolk on the
//! shared rig, until the measured resident rigs arrive.
use super::*;
use karna::proto::Syssla;

/// Keys above every other mesh. One bit for distance, three for the tool.
const BASE: u32 = 1 << 31;
const FAR: u32 = 1 << 30;

fn part(seed: u32, shift: u32, n: usize) -> usize {
    (seed.wrapping_mul(0x9E37_79B9) >> shift) as usize % n
}
fn tool(act: Syssla) -> u32 {
    use Syssla::*;
    match act {
        Hammer => 1,
        Chop => 2,
        Cook => 3,
        Wash => 4,
        Saw => 5,
        Carve => 6,
        Feed | Store => 7,
        _ => 0,
    }
}
pub fn key(seed: u32, act: Syssla, far: bool) -> u32 {
    BASE | if far { FAR } else { 0 } | tool(act) << 27 | seed >> 5
}
/// Height, skin and hair shade, and how long the stride is for that height.
pub struct Build {
    pub height: f32,
    pub shade: f32,
    pub reach: f32,
}
pub fn build(seed: u32) -> Build {
    let s = seed >> 5;
    Build {
        height: 0.93 + 0.012 * part(s, 3, 12) as f32,
        shade: (s.wrapping_mul(0x85EB_CA6B) >> 8) as f32 / 16_777_216.,
        reach: 0.94 + 0.012 * part(s, 13, 11) as f32,
    }
}

pub fn nat(key: u32) -> Option<Nat> {
    if key & BASE == 0 {
        return None;
    }
    let s = key & 0x07ff_ffff;
    let mut f = F { b: B::ny(), fin: key & FAR == 0 };
    f.dweller(s, key >> 27 & 7);
    Some(f.b.nat)
}

impl F {
    fn dweller(&mut self, s: u32, tool: u32) {
        // The Hearthbound wear fired clay, soot, brass and undyed wool.
        const COAT: [u32; 9] =
            [0xa9472f, 0x7c3b2e, 0xc98a3d, 0x5b4650, 0x8d6a45, 0xb9653a, 0x6f5a3a, 0x8f3f4a, 0x4b4d58];
        const SLEEVE: [u32; 4] = [0xe9d9b5, 0xcbb48c, 0xd9a86a, 0xb8a898];
        const LEGS: [u32; 4] = [0x3f3238, 0x5e4a35, 0x4a3b2f, 0x6b4a33];
        let hair = [Kort, Knut, Lang, Lockar, Flata, Kam, Knutar, Kal][part(s, 15, 8)];
        let k = Kropp {
            blandad: true,
            team_belt: true,
            balte: 0xffffff,
            frisyr: hair,
            skagg: part(s, 17, 4) == 0,
            rock: COAT[part(s, 11, 9)],
            arm: SLEEVE[part(s, 13, 4)],
            byxa: LEGS[part(s, 21, 4)],
            krage: SLEEVE[part(s, 23, 4)],
            bredd: 0.18 + 0.012 * part(s, 9, 4) as f32,
            fall: [0.72, 0.36, 0.56, 0.44][part(s, 20, 4)],
            vid: [0.22, 0.26, 0.24, 0.255][part(s, 20, 4)],
            bara: part(s, 19, 3) == 0,
            ..BAS
        };
        self.kropp(&k);
        self.mark(part(s, 7, 5));
        let cloth = COAT[(part(s, 11, 9) + 2 + part(s, 12, 5)) % 9];
        match part(s, 5, 6) {
            0 => self.hatt(0xd0a65c, LADER, 0.2, 0.09),
            1 => self.sjalett(cloth),
            2 => self.hatt(0x4a3436, MASSING, 0.15, 0.12),
            3 => self.huva(cloth, LINNE, VAV),
            4 => {
                // A low felt cap.
                self.huvud();
                self.svarv(cloth, VAV, Vec3::ZERO, &[(1.645, 0.128), (1.70, 0.124), (1.745, 0.07), (1.752, 0.)], 1.);
            }
            _ => (),
        }
        match part(s, 14, 4) {
            0 => self.halsduk(cloth),
            1 => self.forklade([LINNE, LADER][part(s, 16, 2)], &k),
            2 => self.krage(cloth, 1.22, 0.28),
            _ => self.rem(LADER),
        }
        match tool {
            1 => self.hand(-1., |f| f.hammare(JARN, RAK, vec3(0.10, 0.05, 0.05))),
            2 => self.hand(-1., |f| f.hammare(0x9aa3a8, BRONS, vec3(0.025, 0.06, 0.12))),
            3 => self.hand(-1., |f| {
                // A long ladle.
                f.ror(TRA, RAK, vec3(0., 0.05, 0.), vec3(0., -0.2, 0.3), 0.014, 0.012);
                f.klot(JARN, BRONS, vec3(0., -0.23, 0.33), vec3(0.05, 0.035, 0.05));
            }),
            4 => self.hand(-1., |f| f.lada(LINNE, VAV, vec3(0., -0.05, 0.1), vec3(0.11, 0.02, 0.13))),
            5 => self.hand(-1., |f| {
                f.lada(TRA, RAK, vec3(0., 0., 0.03), vec3(0.018, 0.05, 0.06));
                f.lada(0x9aa3a8, BRONS, vec3(0., -0.02, 0.34), vec3(0.005, 0.045, 0.26));
            }),
            6 => {
                self.hand(-1., |f| f.hammare(TRA, RAK, vec3(0.05, 0.05, 0.05)));
                self.hand(1., |f| f.ror(JARN, BRONS, vec3(0., 0.04, 0.), vec3(0., -0.1, 0.16), 0.014, 0.01));
            }
            7 => self.hand(1., |f| f.korg(vec3(0., 0.03, 0.12), 0.13, None)),
            _ => (),
        }
    }
    /// Kiln-paint worn on the face. Every pattern is common in the village.
    fn mark(&mut self, i: usize) {
        self.huvud();
        let ink = 0x8c2f25;
        match i {
            0 => {
                for s in [-1., 1.] {
                    self.lada(ink, RAK, vec3(s * 0.066, 1.555, 0.098), vec3(0.021, 0.006, 0.008));
                    self.lada(ink, RAK, vec3(s * 0.066, 1.537, 0.097), vec3(0.017, 0.005, 0.008));
                }
            }
            1 => self.lada(ink, RAK, vec3(0., 1.646, 0.092), vec3(0.055, 0.007, 0.012)),
            2 => self.klot(ink, RAK, vec3(0., 1.632, 0.109), vec3(0.014, 0.014, 0.008)),
            3 => self.lada(0x2d2730, RAK, vec3(0.052, 1.575, 0.106), vec3(0.006, 0.045, 0.006)),
            _ => (),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SEEDS: [u32; 11] = [
        0x51d2_07a4, 0x0b9e_63c1, 0x7a40_1f3e, 0xc613_8d59, 0x2f85_b06a, 0x94e7_325c, 0xe85a_4b17, 0x3d06_9cf2,
        0xa97b_1e80, 0x18c4_d72b, 0x6fb1_50e5,
    ];

    #[test]
    fn eleven_seeds_give_eleven_people_and_one_seed_always_the_same() {
        let look = |seed: u32| {
            let s = seed >> 5;
            (part(s, 15, 8), part(s, 7, 5), part(s, 11, 9), part(s, 5, 6), part(s, 14, 4))
        };
        for (i, &a) in SEEDS.iter().enumerate() {
            println!("{a:08x} hair, mark, coat, hat, layer {:?}", look(a));
            assert_eq!(nat(key(a, Syssla::Walk, false)).unwrap().p, nat(key(a, Syssla::Walk, false)).unwrap().p);
            for &b in &SEEDS[..i] {
                let (x, y) = (look(a), look(b));
                let same = [x.0 == y.0, x.1 == y.1, x.2 == y.2, x.3 == y.3, x.4 == y.4];
                assert!(same.iter().filter(|s| **s).count() <= 3, "{a:08x} and {b:08x} look alike");
            }
        }
        for n in 0..4 {
            let kinds: std::collections::HashSet<_> = SEEDS.iter().map(|&s| [look(s).0, look(s).1, look(s).2, look(s).3][n]).collect();
            assert!(kinds.len() >= 3, "trait {n} hardly varies");
        }
    }

    #[test]
    fn work_changes_the_tool_and_distance_the_detail_but_never_the_person() {
        for seed in SEEDS {
            let walk = key(seed, Syssla::Walk, false);
            assert_eq!(walk, key(seed, Syssla::Sleep, false));
            assert_ne!(walk, key(seed, Syssla::Hammer, false));
            let body = nat(walk).unwrap().p;
            let work = nat(key(seed, Syssla::Hammer, false)).unwrap().p;
            assert_eq!(body, work[..body.len()]);
            let far = nat(key(seed, Syssla::Walk, true)).unwrap().p;
            assert!(far.len() < body.len());
            let b = build(seed);
            assert!((0.9..1.1).contains(&b.height) && (0. ..1.).contains(&b.shade) && (0.9..1.1).contains(&b.reach));
        }
    }
}
