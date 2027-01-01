//! Named craftspeople, travellers and local work crews.
//! All share the rig, joints and grips of the role outfits. The trade must
//! read in the silhouette without colour. Tools are objects in the hand or
//! on the back. No flame or glow ever appears in an empty hand.
use super::{ARMBAGE, AXEL, BRONS, GREPP, PALS, VAV, callings, sida};
use crate::bygg::{B, GLOD, HAR, HUD, M4, Nat, RAK, TYG};
use karna::{Vec3, vec3};
use std::f32::consts::TAU;

mod stables;
mod underfold;
mod wards;

/// Named figures keep their keys. Put the expanded civilian range below
/// them so it cannot collide with foundry equipment at 950 and above.
pub const FORSTA: u32 = 800;
const TRAVELLERS: usize = 12;
const OUTFITS: usize = TRAVELLERS + wards::COUNT;
const SPECIES: usize = 1 + callings::COAT.len();
const BYBOR: u32 = (OUTFITS * SPECIES) as u32;
const CIVILIANS: u32 = FORSTA - BYBOR;

/// Exactly the names in karna::uppdrag, in numerical order from 6.
/// The second value is the figure's scale. The joints scale with it.
const NAMN: &[(&str, f32)] = &[
    ("Iven Pike", 1.0),      // carter
    ("Orla Wick", 0.96),     // hearth keeper
    ("Kit Alder", 0.94),     // basket carrier
    ("Fen Moss", 1.0),       // glass carrier
    ("Hester Vale", 1.05),   // ash dyer
    ("Roe Flint", 1.04),     // stone carver
    ("June Crabtree", 0.98), // fruit grower
    ("Perrin Glass", 1.03),  // lens grinder
    ("Alba Spool", 0.97),    // saddle and sail stitcher
    ("Wren Ash", 0.95),      // weaver
    ("Fenn Hook", 1.03),     // ice fisher
    ("Rose Sedge", 0.95),    // reed cutter
    ("Pax String", 1.02),    // string maker
    ("Merle Rust", 1.0),     // awning maker
    ("Dove Knell", 0.97),    // innkeeper
    ("Oswin Clay", 1.01),    // potter
    ("Lark Rivet", 0.96),    // grinder
    ("Ada Well", 0.98),      // well keeper
    ("Robin Nest", 0.94),    // bird keeper
    ("Hal Ledger", 1.06),    // scribe
    ("Linn Wicks", 0.97),    // candle maker
    ("Robin Thaw", 1.02),    // ferry hand
    ("Orris Flax", 1.03),    // roof mender
    ("Sal Veer", 0.99),      // racing glider pilot
    ("Joby Wren", 0.93),     // pie baker
    ("Sera Rime", 1.01),
    ("Merrin Fen", 0.95),
    ("Tess Cable", 1.04),
    ("Edda Soot", 0.98),
    ("Mara Chalk", 0.96),
    ("Rowan Wicker", 1.02),
    ("Etta Brill", 0.99),    // keeper of the ferry register
    ("Orin Plumb", 1.02),    // sounder
    ("Neris Plait", 1.04),   // counterweight keeper
    ("Milo Brake", 0.99),    // lamplighter
    ("Hettie Purl", 0.94),   // orchard hand
    ("Iris Spool", 0.95),    // drying rack keeper
    ("Silas Flint", 1.07),   // kiln tender
    ("Nella Gauge", 1.0),    // rim surveyor
    ("Hale Millstone", 1.05), // wheel keeper
    ("Bess Tallow", 0.97),    // night lamp keeper
    ("Pella Bridle", 1.03),
    ("Cam Sluice", 0.95),
    ("Venn Two-Coats", 1.06),
    ("Moss Tiller", 0.98),
    ("Dory Blackcap", 1.02),
    ("Tib Netmaker", 1.04),
    ("Ona Mitten", 0.94),
    ("Jory Canvas", 0.99),
    ("Ephra Vale", 1.0),     // map keeper
];

pub fn namngiven(namn: &str) -> Option<(u32, f32)> {
    let i = NAMN.iter().position(|(n, _)| *n == namn)?;
    Some((FORSTA + i as u32, NAMN[i].1))
}

/// Same profiles as appearance_key: human (-1), ram, fin, owl and jackal.
/// The low nibble numbers neighbours within a cell or road party. Rotate
/// each lineup by its site so repeated slots get different faces, independent
/// of the three trades, the person's allegiance and their current position.
pub fn species(id: u64) -> i32 {
    let site = (id >> 4).wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 56;
    ((site + (id & 15)) % SPECIES as u64) as i32 - 1
}

/// One cached mesh for each pairing of body and civilian outfit.
pub fn bybo(id: u64, people: usize, arrival: Vec3) -> (u32, f32) {
    let slot = (species(id) + 1) as usize * OUTFITS + wards::outfit(id, people, arrival);
    let nyckel = CIVILIANS + slot as u32;
    (nyckel, 0.94 + (id / 5 % 11) as f32 * 0.01)
}

pub fn nat(k: u32, fjarran: bool) -> Option<Nat> {
    let i = k.checked_sub(CIVILIANS)? as usize;
    let mut f = F {
        b: B::ny(),
        fin: !fjarran,
    };
    if k < FORSTA {
        let profile = (i / OUTFITS).checked_sub(1);
        let outfit = i % OUTFITS;
        if outfit < TRAVELLERS {
            f.bybo(outfit, profile);
        } else {
            f.local_crew(outfit - TRAVELLERS, profile);
        }
    } else if k < FORSTA + NAMN.len() as u32 {
        f.hantverkare((k - FORSTA) as usize);
    } else {
        return None;
    }
    Some(f.b.nat)
}

#[derive(Clone, Copy, PartialEq)]
enum Frisyr {
    Kal,
    Kort,
    Knut,
    Knutar,
    Flata,
    Lockar,
    Lang,
    Kam,
}
use Frisyr::*;

#[derive(Clone, Copy)]
struct Kropp {
    hud: u32,
    har: u32,
    /// Let the shader pick skin and hair per person. Villagers only.
    blandad: bool,
    team_belt: bool,
    frisyr: Frisyr,
    skagg: bool,
    rock: u32,
    arm: u32,
    byxa: u32,
    krage: u32,
    balte: u32,
    bredd: f32,
    /// Height of the hem above the ground, and its radius.
    fall: f32,
    vid: f32,
    /// Rolled-up sleeves.
    bara: bool,
}
const BAS: Kropp = Kropp {
    hud: 0xc6754b,
    har: 0x30222b,
    blandad: false,
    team_belt: false,
    frisyr: Kort,
    skagg: false,
    rock: 0x8a6a48,
    arm: 0xe2d2ae,
    byxa: 0x4a3a40,
    krage: 0xe2d2ae,
    balte: 0x683629,
    bredd: 0.195,
    fall: 0.7,
    vid: 0.22,
    bara: false,
};

const TRA: u32 = 0x8c5635;
const LJUST: u32 = 0xc79a5c;
const LADER: u32 = 0x683629;
const MASSING: u32 = 0xe3a541;
const JARN: u32 = 0x59636c;
const REP: u32 = 0xd3aa62;
const LINNE: u32 = 0xeee0bf;
const GLAS: u32 = 0xa9dfe0;

struct F {
    b: B,
    fin: bool,
}
impl F {
    fn bal(&mut self) {
        self.b.ben(20, Vec3::ZERO, -99.);
    }
    fn fall(&mut self) {
        self.b.ben(27, Vec3::ZERO, -99.);
    }
    fn huvud(&mut self) {
        self.b.ben(25, vec3(0., 1.47, 0.), -99.);
    }
    fn ror(&mut self, c: u32, yta: f32, a: Vec3, b: Vec3, r0: f32, r1: f32) {
        let n = if self.fin { 7 } else { 4 };
        self.b.f(c).mask(yta).ror(a, b, r0, r1, n);
    }
    fn klot(&mut self, c: u32, yta: f32, m: Vec3, r: Vec3) {
        let del = (self.fin && r.max_element() > 0.045) as u32;
        self.b.f(c).mask(yta).klot(m, r, del, 0.);
    }
    fn lada(&mut self, c: u32, yta: f32, m: Vec3, h: Vec3) {
        self.b.f(c).mask(yta).lada(m, h.x, h.y, h.z);
    }
    fn ring(&mut self, c: u32, yta: f32, m: Vec3, r: f32, tj: f32, djup: f32) {
        let n = if self.fin { 14 } else { 7 };
        self.b.f(c).mask(yta).hjul(m, r, tj, djup, n);
    }
    /// Turned shape. Layers run from the bottom up as (height, radius).
    fn svarv(&mut self, c: u32, yta: f32, o: Vec3, lager: &[(f32, f32)], djup: f32) {
        let n = if self.fin { 10 } else { 5 };
        self.b.f(c).mask(yta);
        let q = |(y, r): (f32, f32), i: usize| {
            let a = (i % n) as f32 * TAU / n as f32;
            o + vec3(a.sin() * r, y, a.cos() * r * djup)
        };
        let (bot, topp) = (lager[0], lager[lager.len() - 1]);
        for i in 0..n {
            for w in lager.windows(2) {
                self.b
                    .fyr(q(w[0], i), q(w[0], i + 1), q(w[1], i + 1), q(w[1], i));
            }
            self.b.tri(o + Vec3::Y * bot.0, q(bot, i + 1), q(bot, i));
            self.b.tri(o + Vec3::Y * topp.0, q(topp, i), q(topp, i + 1));
        }
    }
    /// Draw with the grip at the origin. Compensates for the arm's rest pose
    /// in figur.gdshader so that +Y is vertical and the ground is at -0.858.
    fn hand(&mut self, s: f32, rita: impl FnOnce(&mut F)) {
        self.b.ben(if s < 0. { 34 } else { 33 }, sida(AXEL, s), ARMBAGE.y);
        self.b.m = M4::flytt(sida(GREPP, s))
            .mul(&M4::rx(-0.23))
            .mul(&M4::rz(-0.1 * s));
        rita(self);
        self.b.m = M4::ETT;
    }

    fn body(&mut self, k: &Kropp) {
        let b = k.bredd;
        let hud = if k.blandad { HUD } else { RAK };
        self.bal();
        self.svarv(
            k.rock,
            VAV,
            Vec3::ZERO,
            &[
                (0.86, 0.80 * b),
                (1.0, 0.82 * b),
                (1.16, 0.96 * b),
                (1.30, b),
                (1.385, 0.72 * b),
                (1.425, 0.30 * b),
            ],
            0.68,
        );
        self.svarv(
            k.krage,
            VAV,
            Vec3::ZERO,
            &[(1.375, 0.105), (1.43, 0.082)],
            0.9,
        );
        self.svarv(
            k.balte,
            if k.team_belt { TYG } else { VAV },
            Vec3::ZERO,
            &[(0.90, 0.84 * b + 0.012), (0.965, 0.84 * b + 0.012)],
            0.74,
        );
        if self.fin {
            let z = (0.84 * b + 0.012) * 0.74;
            self.lada(
                MASSING,
                BRONS,
                vec3(0., 0.932, z),
                vec3(0.026, 0.024, 0.009),
            );
        }
        self.ror(k.hud, hud, vec3(0., 1.38, 0.), vec3(0., 1.5, 0.), 0.05, 0.05);
        self.fall();
        self.svarv(
            k.rock,
            VAV,
            Vec3::ZERO,
            &[(k.fall, k.vid), (0.905, 0.80 * b + 0.008)],
            0.75,
        );
        for (s, ben, arm) in [(1., 22, 23), (-1., 21, 24)] {
            let hoft = vec3(s * 0.089, 0.871, 0.);
            let kna = vec3(s * 0.105, 0.445, 0.);
            let fot = vec3(s * 0.108, 0.065, 0.);
            self.b.ben(ben, hoft, -99.);
            self.ror(k.byxa, VAV, hoft, kna, 0.088, 0.067);
            self.b.ben(ben + 10, hoft, kna.y);
            self.ror(LADER, RAK, kna, fot, 0.068, 0.055);
            self.lada(
                0x352325,
                RAK,
                fot + Vec3::Z * 0.04,
                vec3(0.061, 0.065, 0.11),
            );
            let (a, e, g) = (sida(AXEL, s), sida(ARMBAGE, s), sida(GREPP, s));
            self.b.ben(arm, a, -99.);
            self.ror(k.arm, VAV, a, e, 0.076, 0.062);
            self.b.ben(arm + 10, a, ARMBAGE.y);
            if k.bara {
                self.ror(k.hud, hud, e, g, 0.049, 0.036);
            } else {
                self.ror(k.arm, VAV, e, g, 0.061, 0.047);
            }
            self.klot(k.hud, hud, g, Vec3::splat(0.048));
        }
    }

    fn kropp(&mut self, k: &Kropp) {
        self.body(k);
        let (hud, har) = if k.blandad { (HUD, HAR) } else { (RAK, RAK) };
        self.huvud();
        self.klot(
            k.hud,
            hud,
            vec3(0., 1.575, 0.01),
            vec3(0.105, 0.128, 0.108),
        );
        if self.fin {
            for s in [-1., 1.] {
                self.klot(
                    0x282133,
                    RAK,
                    vec3(s * 0.04, 1.585, 0.104),
                    vec3(0.012, 0.017, 0.01),
                );
                self.lada(
                    k.har,
                    har,
                    vec3(s * 0.041, 1.615, 0.103),
                    vec3(0.02, 0.005, 0.007),
                );
                self.klot(
                    k.hud,
                    hud,
                    vec3(s * 0.106, 1.57, 0.),
                    vec3(0.016, 0.028, 0.02),
                );
            }
            self.klot(k.hud, hud, vec3(0., 1.557, 0.12), vec3(0.016, 0.024, 0.021));
            if !k.skagg {
                self.lada(
                    0x81433c,
                    RAK,
                    vec3(0., 1.519, 0.105),
                    vec3(0.021, 0.004, 0.006),
                );
            }
        }
        if k.skagg {
            self.klot(
                k.har,
                har,
                vec3(0., 1.483, 0.064),
                vec3(0.083, 0.088, 0.062),
            );
        }
        if k.frisyr != Kal {
            self.klot(
                k.har,
                har,
                vec3(0., 1.625, -0.03),
                vec3(0.119, 0.098, 0.115),
            );
        }
        match k.frisyr {
            Kal | Kort => (),
            Knut => self.klot(k.har, har, vec3(0., 1.745, -0.065), Vec3::splat(0.065)),
            Knutar => {
                for s in [-1., 1.] {
                    self.klot(
                        k.har,
                        har,
                        vec3(s * 0.11, 1.70, -0.03),
                        Vec3::splat(0.06),
                    );
                }
            }
            Flata => {
                for i in 0..5 {
                    let t = i as f32 / 4.;
                    self.klot(
                        k.har,
                        har,
                        vec3(0.115 + 0.012 * t, 1.53 - 0.34 * t, 0.01 + 0.15 * t),
                        vec3(0.036, 0.052, 0.034) * (1. - 0.25 * t),
                    );
                }
            }
            Lockar => {
                // Fewer, larger curls keep the same bushy outline at a distance.
                let (antal, r) = if self.fin { (8, 0.062) } else { (5, 0.07) };
                for i in 0..antal {
                    let a = i as f32 * TAU / antal as f32;
                    self.b.f(k.har).mask(har).klot(
                        vec3(0.11 * a.sin(), 1.66 - 0.025 * a.cos(), -0.04 + 0.085 * a.cos()),
                        Vec3::splat(r),
                        0,
                        0.08,
                    );
                }
            }
            Lang => self.klot(
                k.har,
                har,
                vec3(0., 1.49, -0.075),
                vec3(0.122, 0.17, 0.062),
            ),
            Kam => {
                for i in 0..4 {
                    let t = i as f32 / 3.;
                    self.klot(
                        k.har,
                        har,
                        vec3(0., 1.72 - 0.05 * t * t, 0.065 - 0.17 * t),
                        vec3(0.027, 0.075, 0.044),
                    );
                }
            }
        }
    }

    // ---- Garments ----
    fn hatt(&mut self, c: u32, band: u32, bratte: f32, h: f32) {
        self.huvud();
        self.svarv(
            c,
            VAV,
            Vec3::ZERO,
            &[(1.652, bratte), (1.675, bratte * 0.92), (1.682, 0.128)],
            1.,
        );
        self.svarv(
            c,
            VAV,
            Vec3::ZERO,
            &[(1.68, 0.128), (1.68 + h, 0.1)],
            1.,
        );
        self.svarv(band, VAV, Vec3::ZERO, &[(1.68, 0.136), (1.71, 0.133)], 1.);
    }
    fn sjalett(&mut self, c: u32) {
        self.huvud();
        self.klot(c, VAV, vec3(0., 1.637, -0.025), vec3(0.129, 0.103, 0.127));
        self.klot(c, VAV, vec3(0., 1.545, -0.14), vec3(0.05, 0.043, 0.04));
        self.b.f(c).mask(VAV).duk(
            vec3(-0.04, 1.54, -0.15),
            vec3(0.04, 1.54, -0.15),
            vec3(0.075, 1.40, -0.18),
            vec3(-0.075, 1.40, -0.18),
        );
    }
    fn huva(&mut self, c: u32, kant: u32, yta: f32) {
        self.huvud();
        self.klot(c, VAV, vec3(0., 1.60, -0.045), vec3(0.142, 0.163, 0.125));
        self.ring(kant, yta, vec3(0., 1.585, 0.045), 0.155, 0.04, 0.032);
        self.bal();
        self.svarv(
            c,
            VAV,
            Vec3::ZERO,
            &[(1.33, 0.2), (1.45, 0.125)],
            0.85,
        );
    }
    fn forklade(&mut self, c: u32, k: &Kropp) {
        let z = k.bredd * 0.68 + 0.017;
        self.bal();
        self.b.f(c).mask(VAV).duk(
            vec3(-0.095, 1.29, z),
            vec3(-0.12, 0.94, z),
            vec3(0.12, 0.94, z),
            vec3(0.095, 1.29, z),
        );
        self.fall();
        let y = k.fall + 0.035;
        let z1 = k.vid * 0.75 + 0.018;
        self.b.f(c).mask(VAV).duk(
            vec3(-0.12, 0.94, z),
            vec3(-0.145, y, z1),
            vec3(0.145, y, z1),
            vec3(0.12, 0.94, z),
        );
    }
    fn rem(&mut self, c: u32) {
        self.bal();
        let m = vec3(0., 1.17, 0.16);
        self.ror(c, RAK, vec3(0.15, 1.40, 0.07), m, 0.016, 0.016);
        self.ror(c, RAK, m, vec3(-0.18, 0.93, 0.08), 0.016, 0.016);
    }
    fn axelremmar(&mut self, c: u32) {
        self.bal();
        for s in [-1., 1.] {
            self.ror(
                c,
                RAK,
                vec3(s * 0.12, 1.405, -0.09),
                vec3(s * 0.12, 1.385, 0.105),
                0.018,
                0.018,
            );
            self.ror(
                c,
                RAK,
                vec3(s * 0.12, 1.385, 0.105),
                vec3(s * 0.145, 1.06, 0.13),
                0.018,
                0.015,
            );
        }
    }
    fn halsduk(&mut self, c: u32) {
        self.bal();
        self.svarv(
            c,
            VAV,
            Vec3::ZERO,
            &[(1.385, 0.125), (1.425, 0.135), (1.46, 0.105)],
            0.95,
        );
        self.b.ben(26, vec3(0.07, 1.41, -0.09), -99.);
        self.b.f(c).mask(VAV).duk(
            vec3(0.02, 1.44, -0.11),
            vec3(0.11, 1.44, -0.09),
            vec3(0.27, 1.06, -0.24),
            vec3(0.17, 1.03, -0.25),
        );
    }
    /// Shoulder cape. Ends above the elbow and leaves the hands free.
    fn krage(&mut self, c: u32, ner: f32, vid: f32) {
        self.bal();
        self.svarv(
            c,
            VAV,
            Vec3::ZERO,
            &[(ner, vid), (1.34, 0.262), (1.415, 0.15), (1.445, 0.09)],
            0.72,
        );
    }

    // ---- Tools and loads ----
    /// A fruit pie resting on `o`. The filling is a detail for close range.
    fn paj(&mut self, o: Vec3, r: f32) {
        self.svarv(
            0xd9a052,
            RAK,
            o,
            &[(0., r * 0.8), (0.05, r), (0.065, r * 0.97)],
            1.,
        );
        if self.fin {
            let fyllning = [(0.064, r * 0.8), (0.07, r * 0.8)];
            self.svarv(0x3f4a8c, RAK, o, &fyllning, 1.);
        }
    }
    /// The top of the handle is at `o`; the basket hangs below the hand.
    fn korg(&mut self, o: Vec3, r: f32, frukt: Option<u32>) {
        let bot = o - Vec3::Y * 0.34;
        for s in [-1., 1.] {
            let kant = bot + vec3(s * r * 0.95, 0.16, 0.);
            let bage = o + vec3(s * r * 0.6, -0.04, 0.);
            self.ror(LJUST, VAV, kant, bage, 0.012, 0.012);
            self.ror(LJUST, VAV, bage, o, 0.012, 0.012);
        }
        self.svarv(LJUST, VAV, bot, &[(0., r * 0.75), (0.16, r)], 1.);
        self.svarv(
            TRA,
            VAV,
            bot,
            &[(0.145, r * 1.05), (0.175, r * 1.05)],
            1.,
        );
        if let Some(c) = frukt {
            let antal = if self.fin { 5 } else { 3 };
            for i in 0..antal {
                let a = i as f32 * TAU / antal as f32;
                self.b.f(c).mask(RAK).klot(
                    bot + vec3(a.sin() * r * 0.55, 0.19, a.cos() * r * 0.55),
                    Vec3::splat(r * 0.33),
                    0,
                    0.,
                );
            }
        }
    }
    /// A staff that reaches the ground when the figure stands still.
    fn stav(&mut self, c: u32, topp: f32) {
        self.ror(
            c,
            RAK,
            vec3(0., -0.84, 0.),
            vec3(0., topp, 0.),
            0.019,
            0.016,
        );
    }
    fn hink(&mut self, c: u32) {
        for s in [-1., 1.] {
            self.ror(
                JARN,
                BRONS,
                Vec3::ZERO,
                vec3(s * 0.12, -0.16, 0.),
                0.009,
                0.009,
            );
        }
        let o = vec3(0., -0.40, 0.);
        self.svarv(c, VAV, o, &[(0., 0.095), (0.25, 0.13)], 1.);
        self.svarv(JARN, BRONS, o, &[(0.16, 0.126), (0.19, 0.13)], 1.);
    }
    fn hammare(&mut self, huvud: u32, yta: f32, h: Vec3) {
        let v = vec3(0., -0.34, 0.12);
        self.ror(TRA, RAK, v * -0.35, v, 0.019, 0.017);
        self.lada(huvud, yta, v, h);
    }

    fn hantverkare(&mut self, i: usize) {
        match i {
            0 => {
                // Iven: spare wheel on the back, straw hat and berry basket.
                let k = Kropp {
                    rock: 0xb97a2b,
                    byxa: 0x57513f,
                    har: 0x9a5a2c,
                    skagg: true,
                    bredd: 0.21,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.hatt(0xe2bd69, 0x8d3b2a, 0.25, 0.1);
                self.axelremmar(LADER);
                let o = vec3(0., 1.12, -0.235);
                self.ring(TRA, VAV, o, 0.33, 0.05, 0.026);
                for j in 0..3 {
                    let a = j as f32 * TAU / 6.;
                    let v = vec3(a.cos(), a.sin(), 0.) * 0.29;
                    self.ror(LJUST, RAK, o - v, o + v, 0.016, 0.016);
                }
                self.ror(
                    JARN,
                    BRONS,
                    o - Vec3::Z * 0.055,
                    o + Vec3::Z * 0.055,
                    0.055,
                    0.055,
                );
                self.hand(1., |f| f.korg(Vec3::ZERO, 0.12, Some(0x7b2948)));
                self.hand(-1., |f| {
                    f.ror(
                        TRA,
                        RAK,
                        vec3(0., -0.12, -0.04),
                        vec3(0., 0.62, 0.22),
                        0.015,
                        0.006,
                    )
                });
            }
            1 => {
                // Orla: firewood on the back, empty tongs and a sooty apron.
                let k = Kropp {
                    hud: 0x9b5b40,
                    har: 0x211c28,
                    frisyr: Lang,
                    rock: 0x8f3529,
                    arm: 0xd99a55,
                    fall: 0.42,
                    vid: 0.25,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.sjalett(0xd94e2b);
                self.forklade(0x3a3438, &k);
                self.axelremmar(REP);
                for (x, y) in [(-0.02, 0.98), (0.03, 1.1), (-0.03, 1.22), (0.02, 1.34)] {
                    for z in [-0.2, -0.31] {
                        self.ror(
                            if z < -0.25 { 0x6c4430 } else { TRA },
                            RAK,
                            vec3(x - 0.3, y, z),
                            vec3(x + 0.3, y, z),
                            0.06,
                            0.052,
                        );
                    }
                }
                self.hand(-1., |f| {
                    for s in [-1., 1.] {
                        let led = vec3(0., -0.08, 0.09);
                        let kake = vec3(s * 0.052, -0.3, 0.3);
                        f.ror(JARN, BRONS, vec3(s * 0.035, 0.08, -0.03), led, 0.012, 0.012);
                        f.ror(JARN, BRONS, led, kake, 0.012, 0.012);
                        f.ror(
                            JARN,
                            BRONS,
                            kake,
                            vec3(s * 0.014, -0.4, 0.37),
                            0.015,
                            0.01,
                        );
                    }
                });
            }
            2 => {
                // Kit: a yoke across the shoulders with a basket on each side.
                let k = Kropp {
                    hud: 0xe0a377,
                    har: 0xc2521f,
                    frisyr: Knut,
                    rock: 0x4f8a55,
                    arm: 0xf0dfb4,
                    byxa: 0x7a5a3a,
                    bredd: 0.18,
                    ..BAS
                };
                self.kropp(&k);
                self.halsduk(0xefc04f);
                self.bal();
                let ok = |s: f32| vec3(s * 0.62, 1.40, -0.115);
                let mitt = vec3(0., 1.445, -0.115);
                for s in [-1., 1.] {
                    self.ror(TRA, RAK, mitt, ok(s), 0.032, 0.022);
                    self.ror(
                        REP,
                        VAV,
                        ok(s),
                        ok(s) - Vec3::Y * 0.4,
                        0.009,
                        0.009,
                    );
                    self.korg(ok(s) - Vec3::Y * 0.38, 0.16, None);
                }
            }
            3 => {
                // Fen: carrying frame with clear panes and a lattice hook.
                let k = Kropp {
                    hud: 0x7a4a35,
                    rock: 0x5c7040,
                    arm: 0x758650,
                    byxa: 0x3e4638,
                    fall: 0.55,
                    vid: 0.25,
                    ..BAS
                };
                self.kropp(&k);
                self.huva(0x53663a, 0xa8b56a, VAV);
                self.axelremmar(LADER);
                for s in [-1., 1.] {
                    self.ror(
                        TRA,
                        RAK,
                        vec3(s * 0.25, 0.76, -0.2),
                        vec3(s * 0.25, 1.86, -0.2),
                        0.022,
                        0.022,
                    );
                }
                for y in [0.8, 1.82] {
                    self.lada(TRA, RAK, vec3(0., y, -0.26), vec3(0.27, 0.025, 0.1));
                }
                for j in 0..3 {
                    self.lada(
                        [GLAS, 0x79c4c8, 0xcdeee4][j],
                        BRONS,
                        vec3(0., 1.31, -0.2 - 0.06 * j as f32),
                        vec3(0.205, 0.46, 0.008),
                    );
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 0.55);
                    f.ror(
                        JARN,
                        BRONS,
                        vec3(0., 0.54, 0.),
                        vec3(0., 0.68, 0.1),
                        0.018,
                        0.014,
                    );
                    f.ror(
                        JARN,
                        BRONS,
                        vec3(0., 0.68, 0.1),
                        vec3(0., 0.56, 0.17),
                        0.014,
                        0.005,
                    );
                });
            }
            4 => {
                // Hester: long ash-blue dress, white braid, sieve and ash rake.
                let k = Kropp {
                    hud: 0xd39a78,
                    har: 0xe5e2dc,
                    frisyr: Flata,
                    rock: 0x657d98,
                    arm: 0x8298ab,
                    krage: 0xd8dde0,
                    bredd: 0.18,
                    fall: 0.16,
                    vid: 0.28,
                    ..BAS
                };
                self.kropp(&k);
                self.krage(0x3f5169, 1.2, 0.29);
                for (j, c) in [0x2d72a8, 0xd9772b, 0xe8e3d4].into_iter().enumerate() {
                    let o = vec3(-0.1 + 0.1 * j as f32, 0.9, 0.17);
                    self.b.ben(29, o, -99.);
                    self.klot(c, VAV, o - Vec3::Y * 0.065, vec3(0.044, 0.06, 0.036));
                }
                self.hand(1., |f| {
                    // The sieve hangs by its rim with the mesh facing out.
                    let o = vec3(0.045, -0.2, 0.);
                    f.b.m = f.b.m.mul(&M4::flytt(o)).mul(&M4::ry(TAU / 4.));
                    f.ring(LJUST, VAV, Vec3::ZERO, 0.21, 0.025, 0.045);
                    for d in [-0.1, 0., 0.1] {
                        let r = 0.18;
                        f.ror(
                            0xc8c5b8,
                            VAV,
                            vec3(d, -r, 0.),
                            vec3(d, r, 0.),
                            0.004,
                            0.004,
                        );
                        f.ror(
                            0xc8c5b8,
                            VAV,
                            vec3(-r, d, 0.),
                            vec3(r, d, 0.),
                            0.004,
                            0.004,
                        );
                    }
                });
                self.hand(-1., |f| {
                    f.stav(TRA, 0.95);
                    f.lada(
                        JARN,
                        BRONS,
                        vec3(0., 0.95, 0.03),
                        vec3(0.16, 0.045, 0.014),
                    );
                });
            }
            5 => {
                // Roe: bald, broad and bearded. Mallet and three chime stones.
                let k = Kropp {
                    hud: 0xb6724f,
                    har: 0x77777c,
                    frisyr: Kal,
                    skagg: true,
                    rock: 0x777166,
                    arm: 0xb9ad94,
                    byxa: 0x3d3a42,
                    bredd: 0.24,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(0x7c4a2d, &k);
                self.hand(-1., |f| f.hammare(0xb59a75, RAK, vec3(0.065, 0.08, 0.11)));
                self.hand(1., |f| {
                    f.ror(
                        TRA,
                        RAK,
                        vec3(0., 0., -0.17),
                        vec3(0., 0., 0.25),
                        0.017,
                        0.017,
                    );
                    for (j, l) in [0.2, 0.3, 0.14].into_iter().enumerate() {
                        let p = vec3(0., 0., -0.13 + 0.17 * j as f32);
                        f.ror(REP, VAV, p, p - Vec3::Y * l, 0.006, 0.006);
                        f.lada(
                            [0x9c8375, 0x65737e, 0xd8c6a2][j],
                            RAK,
                            p - Vec3::Y * (l + 0.09),
                            vec3(0.028, 0.1, 0.048),
                        );
                    }
                });
            }
            6 => {
                // June: picking ladder, apple basket and red scarf.
                let k = Kropp {
                    hud: 0x8d533b,
                    har: 0x30222b,
                    frisyr: Lockar,
                    rock: 0x7b9445,
                    byxa: 0x355260,
                    fall: 0.62,
                    vid: 0.235,
                    ..BAS
                };
                self.kropp(&k);
                self.halsduk(0xd13b2a);
                self.rem(LADER);
                for s in [-1., 1.] {
                    self.ror(
                        LJUST,
                        RAK,
                        vec3(s * 0.17, 0.5, -0.2),
                        vec3(s * 0.11, 2.05, -0.27),
                        0.022,
                        0.019,
                    );
                }
                for j in 0..6 {
                    let t = 0.1 + j as f32 * 0.16;
                    let p = vec3(0.17 - 0.06 * t, 0.5 + 1.55 * t, -0.2 - 0.07 * t);
                    self.ror(TRA, RAK, sida(p, -1.), p, 0.015, 0.015);
                }
                self.hand(1., |f| f.korg(Vec3::ZERO, 0.15, Some(0xd34129)));
            }
            7 => {
                // Perrin: a large lens on a stand and glasses on the forehead.
                let k = Kropp {
                    hud: 0xe0ae88,
                    har: 0x4b3324,
                    rock: 0x65478b,
                    arm: 0x65478b,
                    krage: 0xefd9a0,
                    bredd: 0.18,
                    fall: 0.36,
                    vid: 0.25,
                    ..BAS
                };
                self.kropp(&k);
                self.huvud();
                for s in [-1., 1.] {
                    let p = vec3(s * 0.052, 1.67, 0.09);
                    self.ror(MASSING, BRONS, p, p + Vec3::Z * 0.04, 0.045, 0.045);
                    self.ror(
                        GLAS,
                        BRONS,
                        p + Vec3::Z * 0.035,
                        p + Vec3::Z * 0.045,
                        0.034,
                        0.034,
                    );
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 0.58);
                    let o = vec3(0., 0.8, 0.);
                    f.ring(MASSING, BRONS, o, 0.24, 0.032, 0.026);
                    f.b.f(GLAS)
                        .mask(BRONS)
                        .klot(o, vec3(0.21, 0.21, 0.02), 1, 0.);
                });
                self.hand(1., |f| {
                    f.svarv(
                        0xd0bf98,
                        VAV,
                        vec3(0., -0.07, 0.),
                        &[(0., 0.055), (0.09, 0.055)],
                        0.4,
                    )
                });
            }
            8 => {
                // Alba: giant thread spool on the back, sail needle and eyelet.
                let k = Kropp {
                    hud: 0xa7623f,
                    har: 0x241b22,
                    frisyr: Flata,
                    rock: 0x237f7d,
                    arm: 0xefe2c0,
                    krage: 0xed9f3d,
                    byxa: 0x6a4734,
                    ..BAS
                };
                self.kropp(&k);
                self.axelremmar(LADER);
                let o = vec3(0., 1.17, -0.31);
                self.ror(
                    0xeb8a2c,
                    VAV,
                    o - Vec3::X * 0.2,
                    o + Vec3::X * 0.2,
                    0.125,
                    0.125,
                );
                for s in [-1., 1.] {
                    let p = o + Vec3::X * s * 0.2;
                    self.ror(LJUST, RAK, p, p + Vec3::X * s * 0.035, 0.19, 0.19);
                }
                self.hand(-1., |f| {
                    f.ror(
                        0xd1d7d9,
                        BRONS,
                        vec3(0., 0.12, -0.05),
                        vec3(0., -0.32, 0.24),
                        0.017,
                        0.,
                    );
                    f.ring(0xd1d7d9, BRONS, vec3(0., 0.15, -0.05), 0.043, 0.016, 0.01);
                });
                self.hand(1., |f| {
                    f.ror(LADER, RAK, Vec3::ZERO, vec3(0., -0.2, 0.), 0.022, 0.022);
                    f.ring(MASSING, BRONS, vec3(0., -0.28, 0.), 0.09, 0.02, 0.014);
                });
            }
            9 => {
                // Wren: striped poncho, two hair buns, loom comb and a weight.
                let k = Kropp {
                    hud: 0xcd8a5f,
                    har: 0x1f1c27,
                    frisyr: Knutar,
                    rock: 0x4d344f,
                    arm: 0x4d344f,
                    byxa: 0x373044,
                    bredd: 0.18,
                    ..BAS
                };
                self.kropp(&k);
                self.bal();
                for (c, a, b) in [
                    (0x9e3551, (1.0, 0.345), (1.1, 0.325)),
                    (0xf0d8a2, (1.1, 0.325), (1.16, 0.312)),
                    (0x367889, (1.16, 0.312), (1.28, 0.278)),
                    (0xe5a13c, (1.28, 0.278), (1.34, 0.255)),
                    (0x9e3551, (1.34, 0.255), (1.44, 0.095)),
                ] {
                    self.svarv(c, VAV, Vec3::ZERO, &[a, b], 0.72);
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 0.72);
                    f.lada(LJUST, RAK, vec3(0., 0.74, 0.), vec3(0.17, 0.035, 0.022));
                    for j in 0..6 {
                        let p = vec3(-0.15 + 0.06 * j as f32, 0.77, 0.);
                        f.ror(LJUST, RAK, p, p + Vec3::Y * 0.17, 0.011, 0.007);
                    }
                });
                self.hand(1., |f| {
                    f.ror(LINNE, VAV, Vec3::ZERO, vec3(0., -0.25, 0.), 0.007, 0.007);
                    f.svarv(
                        MASSING,
                        BRONS,
                        vec3(0., -0.46, 0.),
                        &[(0., 0.005), (0.13, 0.068), (0.21, 0.03)],
                        1.,
                    );
                });
            }
            10 => {
                // Fenn: fur hood, long boathook and a net on the back.
                let k = Kropp {
                    hud: 0xe2b28f,
                    har: 0xb69055,
                    skagg: true,
                    rock: 0x315a78,
                    arm: 0x315a78,
                    byxa: 0x2c3949,
                    bredd: 0.23,
                    fall: 0.55,
                    vid: 0.27,
                    ..BAS
                };
                self.kropp(&k);
                self.huva(0x3d6c88, 0xe8e2d2, PALS);
                self.fall();
                self.svarv(
                    0xe8e2d2,
                    PALS,
                    Vec3::ZERO,
                    &[(0.52, 0.275), (0.6, 0.27)],
                    0.78,
                );
                self.bal();
                let p = |x: f32, y: f32| {
                    vec3(x * (0.24 + 0.05 * y), 1.36 - 0.6 * y, -0.18 - 0.08 * y)
                };
                for j in 0..5 {
                    let x = -1. + 0.5 * j as f32;
                    self.ror(REP, VAV, p(x, 0.), p(x, 1.), 0.01, 0.01);
                    let y = 0.25 * j as f32;
                    self.ror(REP, VAV, p(-1., y), p(1., y), 0.01, 0.01);
                    self.klot(0xdf6b31, RAK, p(x, 1.), Vec3::splat(0.044));
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 1.02);
                    let q = [
                        vec3(0., 1., 0.),
                        vec3(0., 1.16, 0.04),
                        vec3(0., 1.15, 0.17),
                        vec3(0., 1.02, 0.18),
                    ];
                    for j in 0..3 {
                        let r = 0.02 - 0.004 * j as f32;
                        f.ror(
                            JARN,
                            BRONS,
                            q[j],
                            q[j + 1],
                            r,
                            if j == 2 { 0. } else { r - 0.004 },
                        );
                    }
                });
            }
            11 => {
                // Rose: conical reed hat, a fan of reeds and a moss cushion.
                let k = Kropp {
                    hud: 0xb97750,
                    har: 0x5b3827,
                    frisyr: Lang,
                    rock: 0x92a681,
                    arm: 0xd9ddb8,
                    byxa: 0x576453,
                    fall: 0.4,
                    vid: 0.26,
                    ..BAS
                };
                self.kropp(&k);
                self.huvud();
                self.svarv(
                    0xc9ad68,
                    VAV,
                    Vec3::ZERO,
                    &[(1.625, 0.3), (1.645, 0.295), (1.83, 0.015)],
                    1.,
                );
                self.axelremmar(REP);
                let antal = if self.fin { 9 } else { 5 };
                for j in 0..antal {
                    let x = -1. + 2. * j as f32 / (antal - 1) as f32;
                    let a = vec3(x * 0.1, 0.68, -0.21);
                    let b = vec3(x * 0.37, 1.95 - 0.16 * x.abs(), -0.31);
                    self.ror(0x93a24c, VAV, a, b, 0.017, 0.011);
                    self.ror(0x68402c, VAV, b, b + Vec3::Y * 0.13, 0.026, 0.021);
                }
                self.lada(
                    REP,
                    VAV,
                    vec3(0., 1.0, -0.235),
                    vec3(0.17, 0.025, 0.045),
                );
                self.hand(1., |f| {
                    f.klot(
                        0x5e8b4b,
                        PALS,
                        vec3(0.02, -0.14, 0.06),
                        vec3(0.075, 0.15, 0.21),
                    )
                });
            }
            12 => {
                // Pax: long-necked string instrument on the back and a bow.
                let k = Kropp {
                    hud: 0x70432f,
                    har: 0x272027,
                    frisyr: Lockar,
                    rock: 0xa83e69,
                    arm: 0xf0d9ac,
                    krage: 0x38264a,
                    byxa: 0x38264a,
                    ..BAS
                };
                self.kropp(&k);
                self.rem(MASSING);
                self.b.m = M4::flytt(vec3(0.03, 1.02, -0.225)).mul(&M4::rz(-0.32));
                self.klot(0xa44d28, BRONS, Vec3::ZERO, vec3(0.21, 0.23, 0.065));
                self.klot(
                    0xb95d30,
                    BRONS,
                    vec3(0., 0.23, 0.),
                    vec3(0.15, 0.17, 0.06),
                );
                self.ror(
                    0x3e2829,
                    RAK,
                    vec3(0., 0.3, -0.02),
                    vec3(0., 1.0, -0.02),
                    0.027,
                    0.021,
                );
                self.lada(
                    0x3e2829,
                    RAK,
                    vec3(0., 1.03, -0.02),
                    vec3(0.045, 0.075, 0.022),
                );
                if self.fin {
                    self.ror(
                        0x3e2829,
                        RAK,
                        vec3(0., 0.05, -0.055),
                        vec3(0., 0.05, -0.075),
                        0.052,
                        0.052,
                    );
                    for x in [-0.014, 0., 0.014] {
                        self.ror(
                            LINNE,
                            RAK,
                            vec3(x, -0.13, -0.085),
                            vec3(x, 1.0, -0.053),
                            0.003,
                            0.003,
                        );
                    }
                    for s in [-1., 1.] {
                        for y in [0.99, 1.06] {
                            self.ror(
                                MASSING,
                                BRONS,
                                vec3(s * 0.04, y, -0.02),
                                vec3(s * 0.085, y, -0.02),
                                0.012,
                                0.012,
                            );
                        }
                    }
                }
                self.b.m = M4::ETT;
                self.hand(-1., |f| {
                    let (a, b) = (vec3(0., 0.1, -0.1), vec3(0., -0.36, 0.42));
                    let mitt = (a + b) * 0.5 + vec3(0., 0.055, 0.06);
                    f.ror(TRA, RAK, a, mitt, 0.013, 0.012);
                    f.ror(TRA, RAK, mitt, b, 0.012, 0.008);
                    f.ror(LINNE, VAV, a, b, 0.005, 0.005);
                });
            }
            13 => {
                // Merle: a whole sunshade overhead and a roll on the back.
                let k = Kropp {
                    hud: 0x845039,
                    har: 0x8d5936,
                    rock: 0xe5cf9e,
                    arm: 0xe5cf9e,
                    krage: 0xb84b2c,
                    byxa: 0x99603d,
                    fall: 0.5,
                    vid: 0.25,
                    ..BAS
                };
                self.kropp(&k);
                self.sjalett(0xb84b2c);
                self.axelremmar(LADER);
                let o = vec3(0., 1.08, -0.25);
                for (c, a, b) in [
                    (0xc65932, -0.4, -0.14),
                    (LINNE, -0.14, 0.14),
                    (0xc65932, 0.14, 0.4),
                ] {
                    self.ror(
                        c,
                        VAV,
                        o + Vec3::X * a,
                        o + Vec3::X * b,
                        0.095,
                        0.095,
                    );
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 1.4);
                    let m = Vec3::ZERO;
                    f.svarv(0xc65932, VAV, m, &[(1.09, 0.64), (1.2, 0.44)], 1.);
                    f.svarv(LINNE, VAV, m, &[(1.2, 0.44), (1.29, 0.24)], 1.);
                    f.svarv(0xc65932, VAV, m, &[(1.29, 0.24), (1.36, 0.02)], 1.);
                });
            }
            14 => {
                // Dove: a tray for two and a handbell.
                let k = Kropp {
                    hud: 0xd9a17c,
                    har: 0x99949b,
                    frisyr: Knut,
                    rock: 0x6c3353,
                    arm: 0x6c3353,
                    krage: 0xf2ead5,
                    bredd: 0.215,
                    fall: 0.2,
                    vid: 0.3,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(0xf2ead5, &k);
                self.hand(1., |f| {
                    let o = vec3(0.02, 0.045, 0.1);
                    f.svarv(MASSING, BRONS, o, &[(0., 0.2), (0.022, 0.215)], 1.);
                    for s in [-1., 1.] {
                        f.svarv(
                            0xe9e1cd,
                            RAK,
                            o + vec3(s * 0.085, 0.022, 0.06),
                            &[(0., 0.033), (0.075, 0.045)],
                            1.,
                        );
                    }
                    let kanna = o + vec3(0., 0.022, -0.08);
                    f.svarv(
                        0x467a87,
                        RAK,
                        kanna,
                        &[(0., 0.06), (0.09, 0.078), (0.16, 0.035), (0.2, 0.043)],
                        1.,
                    );
                });
                self.hand(-1., |f| {
                    f.ror(TRA, RAK, vec3(0., 0.07, 0.), vec3(0., -0.07, 0.), 0.021, 0.018);
                    f.svarv(
                        MASSING,
                        BRONS,
                        vec3(0., -0.22, 0.),
                        &[(0., 0.088), (0.04, 0.066), (0.15, 0.035)],
                        1.,
                    );
                });
            }
            15 => {
                // Oswin: a blue-glazed pot on the back and a jug in the hand.
                let k = Kropp {
                    hud: 0xb87855,
                    har: 0x6f4935,
                    frisyr: Kort,
                    skagg: true,
                    rock: 0xc7a58c,
                    arm: 0xc7a58c,
                    byxa: 0x685044,
                    bredd: 0.215,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(0xa75c41, &k);
                self.huvud();
                self.svarv(
                    0x2561a0,
                    VAV,
                    vec3(0., 0., -0.012),
                    &[(1.635, 0.127), (1.672, 0.127)],
                    1.,
                );
                self.axelremmar(LADER);
                let o = vec3(0., 0.86, -0.36);
                self.svarv(
                    0x2561a0,
                    BRONS,
                    o,
                    &[(0., 0.11), (0.2, 0.215), (0.4, 0.19), (0.52, 0.09)],
                    1.,
                );
                self.svarv(0xc77d5a, RAK, o, &[(0.52, 0.1), (0.6, 0.13)], 1.);
                self.hand(1., |f| {
                    let o = vec3(0.115, -0.21, 0.);
                    f.svarv(
                        0x3f8fc6,
                        BRONS,
                        o,
                        &[(0., 0.055), (0.11, 0.09), (0.21, 0.045), (0.27, 0.06)],
                        1.,
                    );
                    f.ror(
                        0x2561a0,
                        BRONS,
                        o + vec3(-0.04, 0.24, 0.),
                        vec3(0., 0.02, 0.),
                        0.014,
                        0.014,
                    );
                    f.ror(
                        0x2561a0,
                        BRONS,
                        vec3(0., 0.02, 0.),
                        o + vec3(-0.075, 0.09, 0.),
                        0.014,
                        0.014,
                    );
                });
            }
            16 => {
                // Lark: solid grindstone on the back, riveted shoulder, crest.
                let k = Kropp {
                    hud: 0xd69a70,
                    har: 0xe07a28,
                    frisyr: Kam,
                    rock: 0x4f4a50,
                    arm: 0xc0573a,
                    byxa: 0x343b46,
                    krage: 0xc0573a,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(0x7b4930, &k);
                self.axelremmar(LADER);
                let o = vec3(0., 1.13, -0.25);
                self.b.f(0xa5a49e).mask(RAK).ror(
                    o - Vec3::Z * 0.055,
                    o + Vec3::Z * 0.055,
                    0.27,
                    0.27,
                    if self.fin { 14 } else { 7 },
                );
                self.ror(
                    JARN,
                    BRONS,
                    o - Vec3::Z * 0.12,
                    o + Vec3::Z * 0.06,
                    0.03,
                    0.03,
                );
                self.ror(
                    JARN,
                    BRONS,
                    o - Vec3::Z * 0.11,
                    o + vec3(0.17, 0.1, -0.11),
                    0.017,
                    0.017,
                );
                self.b.ben(23, AXEL, -99.);
                self.klot(
                    JARN,
                    BRONS,
                    AXEL + vec3(0.025, 0.005, 0.),
                    vec3(0.115, 0.085, 0.115),
                );
                if self.fin {
                    for z in [-0.06, 0., 0.06] {
                        self.klot(
                            MASSING,
                            BRONS,
                            AXEL + vec3(0.1, 0.055, z),
                            Vec3::splat(0.017),
                        );
                    }
                }
                self.hand(-1., |f| f.hammare(JARN, BRONS, vec3(0.032, 0.035, 0.085)));
            }
            17 => {
                // Ada: a ladle as tall as a person, turban and well bucket.
                let k = Kropp {
                    hud: 0x5f3829,
                    har: 0x211c28,
                    rock: 0xe0b04e,
                    arm: 0xe0b04e,
                    krage: 0x167d84,
                    fall: 0.3,
                    vid: 0.27,
                    ..BAS
                };
                self.kropp(&k);
                self.huvud();
                self.klot(
                    0x167d84,
                    VAV,
                    vec3(0., 1.67, -0.025),
                    vec3(0.142, 0.08, 0.135),
                );
                self.klot(
                    0x2399a0,
                    VAV,
                    vec3(0.012, 1.745, -0.035),
                    vec3(0.105, 0.075, 0.1),
                );
                self.hand(-1., |f| {
                    f.stav(0xb36a3c, 1.02);
                    f.svarv(
                        0xb36a3c,
                        BRONS,
                        vec3(0., 0.96, 0.15),
                        &[(0., 0.05), (0.06, 0.135), (0.14, 0.17)],
                        1.,
                    );
                    // Dark inside; no invented water in the ladle.
                    f.svarv(
                        0x4c2d28,
                        RAK,
                        vec3(0., 0.96, 0.15),
                        &[(0.139, 0.145), (0.143, 0.145)],
                        1.,
                    );
                });
                self.hand(1., |f| f.hink(TRA));
            }
            18 => {
                // Robin Nest: nest on the hat, feather cape, birdhouse on a pole.
                let k = Kropp {
                    hud: 0xe5b48e,
                    har: 0x6c3e24,
                    frisyr: Lang,
                    rock: 0x8c6748,
                    arm: 0xcfa976,
                    byxa: 0x51604b,
                    bredd: 0.18,
                    ..BAS
                };
                self.kropp(&k);
                self.hatt(0x68784a, 0xe2aa43, 0.19, 0.06);
                self.svarv(
                    0x795333,
                    PALS,
                    Vec3::ZERO,
                    &[(1.73, 0.09), (1.79, 0.13), (1.8, 0.1)],
                    1.,
                );
                self.klot(
                    0xd95535,
                    PALS,
                    vec3(0., 1.835, 0.),
                    vec3(0.042, 0.046, 0.065),
                );
                self.klot(0x39475b, PALS, vec3(0., 1.89, 0.045), Vec3::splat(0.035));
                self.ror(
                    MASSING,
                    RAK,
                    vec3(0., 1.89, 0.075),
                    vec3(0., 1.885, 0.115),
                    0.012,
                    0.,
                );
                self.krage(0x9e7046, 1.27, 0.28);
                for lag in 0..2 {
                    for j in 0..9 {
                        let a = (j as f32 + 0.5 * lag as f32) * TAU / 9.;
                        let v = vec3(a.sin(), 0., a.cos() * 0.75);
                        let t = vec3(a.cos(), 0., -a.sin() * 0.75) * 0.075;
                        let y = 1.36 - 0.08 * lag as f32;
                        let r = 0.25 + 0.03 * lag as f32;
                        self.b
                            .f([0xc79257, 0x6d4d3b, 0xe5c58c][(j + lag) % 3])
                            .mask(PALS)
                            .duk(
                                v * r + Vec3::Y * y - t,
                                v * r + Vec3::Y * y + t,
                                v * (r + 0.055) + Vec3::Y * (y - 0.15) + t * 0.5,
                                v * (r + 0.055) + Vec3::Y * (y - 0.15) - t * 0.5,
                            );
                    }
                }
                self.hand(-1., |f| {
                    f.stav(TRA, 0.7);
                    f.lada(LJUST, RAK, vec3(0., 0.82, 0.), vec3(0.09, 0.12, 0.085));
                    f.b.f(0xb84b2c).mask(VAV).tapp(
                        vec3(0., 0.94, 0.),
                        (0.14, 0.13),
                        (0.01, 0.13),
                        0.12,
                    );
                    f.ror(
                        0x33272a,
                        RAK,
                        vec3(0., 0.84, 0.08),
                        vec3(0., 0.84, 0.092),
                        0.035,
                        0.035,
                    );
                });
            }
            19 => {
                // Hal: square cap, open ledger and a long receipt.
                let k = Kropp {
                    hud: 0xc58c69,
                    har: 0x36313a,
                    rock: 0x243f3b,
                    arm: 0x243f3b,
                    krage: 0xf2ead5,
                    byxa: 0x252a31,
                    bredd: 0.17,
                    fall: 0.24,
                    vid: 0.225,
                    ..BAS
                };
                self.kropp(&k);
                self.huvud();
                self.svarv(
                    0x243f3b,
                    VAV,
                    Vec3::ZERO,
                    &[(1.66, 0.13), (1.75, 0.12)],
                    1.,
                );
                self.b.m = M4::flytt(vec3(0., 1.76, 0.)).mul(&M4::ry(TAU / 8.));
                self.lada(0x243f3b, VAV, Vec3::ZERO, vec3(0.16, 0.014, 0.16));
                self.b.m = M4::ETT;
                self.ror(
                    0xc53f32,
                    VAV,
                    vec3(0.1, 1.77, 0.),
                    vec3(0.21, 1.63, 0.),
                    0.01,
                    0.022,
                );
                self.fall();
                self.b.f(0xf2e4bf).mask(RAK).duk(
                    vec3(-0.15, 0.95, 0.15),
                    vec3(-0.15, 0.34, 0.205),
                    vec3(-0.03, 0.34, 0.215),
                    vec3(-0.03, 0.95, 0.16),
                );
                self.hand(1., |f| {
                    f.b.m = f.b.m.mul(&M4::rx(0.55));
                    for s in [-1., 1.] {
                        let x = s * 0.09 - 0.05;
                        f.lada(
                            0x8b3834,
                            VAV,
                            vec3(x, 0.05, 0.1),
                            vec3(0.092, 0.012, 0.13),
                        );
                        f.lada(
                            0xf2e4bf,
                            RAK,
                            vec3(x, 0.07, 0.1),
                            vec3(0.08, 0.012, 0.118),
                        );
                    }
                });
                self.hand(-1., |f| {
                    f.ror(
                        0x33272a,
                        RAK,
                        vec3(0., -0.09, 0.07),
                        vec3(0., 0.08, -0.03),
                        0.004,
                        0.007,
                    );
                    f.b.f(0xf4efe1).mask(PALS).duk(
                        vec3(0., 0.03, 0.),
                        vec3(0., 0.13, 0.02),
                        vec3(0., 0.34, -0.15),
                        vec3(0., 0.15, -0.12),
                    );
                });
            }
            20 => {
                // Linn: a row of fresh candles on a rod and a lit lantern.
                let k = Kropp {
                    hud: 0xe8bd98,
                    har: 0xd5a751,
                    frisyr: Flata,
                    rock: 0x38446d,
                    arm: 0x38446d,
                    krage: 0xf3d58b,
                    fall: 0.34,
                    vid: 0.26,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(0xf3e3b4, &k);
                self.hatt(0x38446d, 0xf3d58b, 0.17, 0.22);
                self.hand(-1., |f| {
                    f.ror(
                        TRA,
                        RAK,
                        vec3(0., 0., -0.2),
                        vec3(0., 0., 0.5),
                        0.014,
                        0.014,
                    );
                    for j in 0..6 {
                        let p = vec3(0., 0., -0.17 + 0.128 * j as f32);
                        if f.fin {
                            f.ror(LINNE, RAK, p, p - Vec3::Y * 0.09, 0.004, 0.004);
                        }
                        f.ror(
                            [0xf5e5b9, 0xe7b45b][j % 2],
                            RAK,
                            p - Vec3::Y * 0.08,
                            p - Vec3::Y * 0.34,
                            0.018,
                            0.025,
                        );
                    }
                });
                self.hand(1., |f| {
                    // The hand mostly hides the handle at a distance.
                    if f.fin {
                        f.ring(JARN, BRONS, vec3(0., -0.04, 0.), 0.055, 0.012, 0.008);
                    }
                    let o = vec3(0., -0.36, 0.);
                    f.svarv(JARN, BRONS, o, &[(0., 0.085), (0.03, 0.085)], 1.);
                    f.svarv(JARN, BRONS, o, &[(0.21, 0.095), (0.28, 0.02)], 1.);
                    for j in 0..4 {
                        let a = j as f32 * TAU / 4.;
                        let p = o + vec3(a.sin(), 0., a.cos()) * 0.075;
                        f.ror(
                            JARN,
                            BRONS,
                            p + Vec3::Y * 0.02,
                            p + Vec3::Y * 0.22,
                            0.009,
                            0.009,
                        );
                    }
                    f.ror(
                        0xf5e5b9,
                        RAK,
                        o + Vec3::Y * 0.03,
                        o + Vec3::Y * 0.11,
                        0.027,
                        0.025,
                    );
                    f.klot(
                        0xffbd4a,
                        GLOD,
                        o + Vec3::Y * 0.145,
                        vec3(0.02, 0.036, 0.02),
                    );
                });
            }
            21 => {
                // Robin Thaw: oar, oilskin coat, ear flaps and a coil of rope.
                let k = Kropp {
                    hud: 0x935b40,
                    har: 0x30222b,
                    rock: 0xe0a928,
                    arm: 0xe0a928,
                    krage: 0x405d70,
                    byxa: 0x405d70,
                    bredd: 0.22,
                    fall: 0.48,
                    vid: 0.28,
                    ..BAS
                };
                self.kropp(&k);
                self.huvud();
                self.klot(
                    0x405d70,
                    VAV,
                    vec3(0., 1.65, -0.02),
                    vec3(0.137, 0.105, 0.132),
                );
                self.lada(
                    0xdbc9aa,
                    PALS,
                    vec3(0., 1.665, 0.105),
                    vec3(0.095, 0.035, 0.02),
                );
                for s in [-1., 1.] {
                    self.klot(
                        0xdbc9aa,
                        PALS,
                        vec3(s * 0.128, 1.55, -0.005),
                        vec3(0.028, 0.085, 0.052),
                    );
                }
                self.rem(REP);
                for j in 0..3 {
                    self.ring(
                        REP,
                        VAV,
                        vec3(0., 1.12, -0.19 - 0.045 * j as f32),
                        0.235 - 0.012 * j as f32,
                        0.05,
                        0.02,
                    );
                }
                self.hand(-1., |f| {
                    f.stav(LJUST, 0.85);
                    f.b.f(LJUST).mask(RAK).tapp(
                        vec3(0., 0.76, 0.),
                        (0.025, 0.018),
                        (0.085, 0.012),
                        0.16,
                    );
                    f.lada(LJUST, RAK, vec3(0., 1.06, 0.), vec3(0.085, 0.14, 0.012));
                    f.lada(
                        0xc54227,
                        RAK,
                        vec3(0., 1.23, 0.),
                        vec3(0.085, 0.035, 0.013),
                    );
                });
            }
            22 => {
                // Orris: a coat sewn from two halves and shingled like a roof,
                // a gabled hat, a roll of felt, a roofing beater and pegs.
                const OCKRA: u32 = 0xc8893f;
                const SKIFFER: u32 = 0x6f8296;
                let k = Kropp {
                    hud: 0xd8a07c,
                    har: 0xb9b4ac,
                    skagg: true,
                    rock: SKIFFER,
                    arm: 0x55606e,
                    byxa: 0x453c3e,
                    bredd: 0.215,
                    fall: 0.46,
                    vid: 0.275,
                    ..BAS
                };
                self.kropp(&k);
                // The ochre half lies over the right side of the coat skirt.
                self.fall();
                let topp = 0.8 * k.bredd + 0.008;
                let q = |j: usize, y: f32, r: f32| {
                    let a = j as f32 * TAU / 10.;
                    vec3(a.sin() * (r + 0.012), y, a.cos() * (r + 0.012) * 0.75)
                };
                for j in 0..5 {
                    self.b.f(OCKRA).mask(VAV).duk(
                        q(j, k.fall, k.vid),
                        q(j + 1, k.fall, k.vid),
                        q(j + 1, 0.905, topp),
                        q(j, 0.905, topp),
                    );
                }
                if self.fin {
                    // Coarse stitches hold the two halves together.
                    for j in 0..5 {
                        let t = 0.1 + 0.17 * j as f32;
                        let r = k.vid + (topp - k.vid) * t;
                        let y = k.fall + (0.905 - k.fall) * t;
                        self.lada(
                            LINNE,
                            VAV,
                            vec3(0., y, r * 0.75 + 0.012),
                            vec3(0.024, 0.006, 0.007),
                        );
                    }
                }
                self.krage(0x4d5865, 1.2, 0.29);
                let antal = if self.fin { 10 } else { 7 };
                for (lag, (y, r)) in [(1.37, 0.25), (1.30, 0.285), (1.22, 0.305)]
                    .into_iter()
                    .enumerate()
                {
                    for j in 0..antal {
                        let a = (j as f32 + 0.5 * (lag % 2) as f32 + 0.25) * TAU / antal as f32;
                        let v = vec3(a.sin(), 0., a.cos() * 0.72);
                        let t = vec3(a.cos(), 0., -a.sin() * 0.72) * (2.9 * r / antal as f32);
                        let (o, u) = (v * r + Vec3::Y * y, v * (r + 0.05) + Vec3::Y * (y - 0.13));
                        let ton = if a.sin() >= 0. {
                            [OCKRA, 0xb67636, 0xd79b50][lag]
                        } else {
                            [SKIFFER, 0x5f7187, 0x8293a3][lag]
                        };
                        self.b
                            .f(ton)
                            .mask(VAV)
                            .duk(o - t, o + t, u + t * 1.1, u - t * 1.1);
                    }
                }
                self.halsduk(0xb5473a);
                self.huvud();
                self.b.f(0x5a4a48).mask(VAV).tapp(
                    vec3(0., 1.655, -0.01),
                    (0.2, 0.215),
                    (0.2, 0.012),
                    0.2,
                );
                self.ror(
                    OCKRA,
                    VAV,
                    vec3(-0.225, 1.855, -0.01),
                    vec3(0.225, 1.855, -0.01),
                    0.026,
                    0.026,
                );
                // The roll of felt rests across the back on a rope.
                self.bal();
                let (a, b) = (vec3(-0.27, 0.74, -0.37), vec3(0.3, 1.9, -0.37));
                let d = (b - a).normalize();
                self.ror(0xded3bd, VAV, a, b, 0.095, 0.095);
                self.ror(0x9c8f7c, VAV, b, b + d * 0.02, 0.055, 0.055);
                for t in [0.25, 0.7] {
                    let p = a + (b - a) * t;
                    self.ror(REP, VAV, p, p + d * 0.035, 0.105, 0.105);
                }
                let brost = vec3(-0.05, 1.2, 0.275);
                self.ror(REP, VAV, vec3(0.16, 1.43, 0.1), brost, 0.014, 0.014);
                self.ror(REP, VAV, brost, vec3(-0.35, 1.05, 0.08), 0.014, 0.014);
                self.hand(-1., |f| {
                    let v = vec3(0., -0.27, 0.2);
                    f.ror(TRA, RAK, v * -0.4, v, 0.018, 0.018);
                    f.b.m = f
                        .b
                        .m
                        .mul(&M4::flytt(vec3(0., -0.32, 0.24)))
                        .mul(&M4::rx(-0.64));
                    f.lada(LJUST, RAK, Vec3::ZERO, vec3(0.115, 0.13, 0.02));
                    if f.fin {
                        for j in 0..4 {
                            f.lada(
                                TRA,
                                RAK,
                                vec3(0., -0.09 + 0.06 * j as f32, 0.026),
                                vec3(0.1, 0.012, 0.01),
                            );
                        }
                    }
                });
                self.hand(1., |f| {
                    f.ror(REP, VAV, Vec3::ZERO, vec3(0., -0.14, 0.), 0.01, 0.01);
                    for j in 0..5 {
                        let a = j as f32 * TAU / 5.;
                        let v = vec3(a.sin(), 0., a.cos());
                        f.ror(
                            [LJUST, TRA][j % 2],
                            RAK,
                            v * 0.025 - Vec3::Y * 0.11,
                            v * 0.05 - Vec3::Y * 0.36,
                            0.02,
                            0.,
                        );
                    }
                });
            }
            23 => {
                // Sal: folded racing wings, leather cap and goggles. Holds the
                // two straws of the bet and the pan that supper depends on.
                const KORALL: u32 = 0xe4573d;
                const TURKOS: u32 = 0x1f8f9a;
                let k = Kropp {
                    hud: 0xa8663f,
                    har: 0x2a1d1c,
                    rock: 0xe9d3a0,
                    arm: TURKOS,
                    byxa: 0x7b4a34,
                    krage: KORALL,
                    bredd: 0.19,
                    fall: 0.74,
                    vid: 0.215,
                    ..BAS
                };
                self.kropp(&k);
                if self.fin {
                    // Woven checks along the hem of the flying jacket.
                    self.fall();
                    let q = |j: usize, y: f32, r: f32| {
                        let a = j as f32 * TAU / 10.;
                        vec3(a.sin() * r, y, a.cos() * r * 0.75)
                    };
                    for j in 0..10 {
                        self.b.f([KORALL, TURKOS][j % 2]).mask(VAV).duk(
                            q(j, 0.745, 0.224),
                            q(j + 1, 0.745, 0.224),
                            q(j + 1, 0.8, 0.207),
                            q(j, 0.8, 0.207),
                        );
                    }
                }
                self.huvud();
                self.klot(
                    LADER,
                    RAK,
                    vec3(0., 1.65, -0.02),
                    vec3(0.133, 0.1, 0.128),
                );
                for s in [-1., 1.] {
                    self.klot(
                        LADER,
                        RAK,
                        vec3(s * 0.118, 1.55, -0.01),
                        vec3(0.024, 0.08, 0.045),
                    );
                    let p = vec3(s * 0.05, 1.665, 0.09);
                    self.ror(MASSING, BRONS, p, p + Vec3::Z * 0.035, 0.043, 0.043);
                    self.ror(
                        GLAS,
                        BRONS,
                        p + Vec3::Z * 0.03,
                        p + Vec3::Z * 0.042,
                        0.032,
                        0.032,
                    );
                }
                self.axelremmar(LADER);
                self.svarv(
                    KORALL,
                    VAV,
                    Vec3::ZERO,
                    &[(1.385, 0.125), (1.425, 0.135), (1.46, 0.105)],
                    0.95,
                );
                self.b.f(KORALL).mask(VAV).duk(
                    vec3(-0.035, 1.43, 0.135),
                    vec3(-0.06, 1.08, 0.17),
                    vec3(0.03, 1.08, 0.17),
                    vec3(0.035, 1.43, 0.135),
                );
                self.b.f(LINNE).mask(VAV).duk(
                    vec3(-0.06, 1.08, 0.17),
                    vec3(-0.07, 1.0, 0.172),
                    vec3(0.03, 1.02, 0.172),
                    vec3(0.03, 1.08, 0.17),
                );
                for s in [-1., 1.] {
                    let a = vec3(s * 0.07, 0.62, -0.23);
                    let b = vec3(s * 0.4, 2.12, -0.35);
                    self.ror(TRA, RAK, a, b, 0.019, 0.013);
                    let rygg = |j: usize| a + (b - a) * (j as f32 / 3.);
                    let kant = |j: usize| {
                        let w = [0.05, 0.2, 0.25, 0.05][j];
                        rygg(j) + vec3(s * w, -0.3 * w, -0.1 * w)
                    };
                    for (j, c) in [TURKOS, LINNE, KORALL].into_iter().enumerate() {
                        self.b.f(c).mask(VAV).duk(
                            rygg(j),
                            kant(j),
                            kant(j + 1),
                            rygg(j + 1),
                        );
                        if self.fin && j > 0 {
                            self.ror(LJUST, RAK, rygg(j), kant(j), 0.009, 0.006);
                        }
                    }
                }
                self.ror(
                    TRA,
                    RAK,
                    vec3(-0.18, 1.12, -0.27),
                    vec3(0.18, 1.12, -0.27),
                    0.016,
                    0.016,
                );
                self.hand(-1., |f| {
                    f.ror(
                        JARN,
                        BRONS,
                        vec3(0., 0.05, 0.),
                        vec3(0., -0.22, 0.),
                        0.014,
                        0.016,
                    );
                    f.b.m =
                        f.b.m
                            .mul(&M4::flytt(vec3(0., -0.34, -0.02)))
                            .mul(&M4::rx(TAU / 4.));
                    f.svarv(
                        JARN,
                        BRONS,
                        Vec3::ZERO,
                        &[(0., 0.115), (0.045, 0.14)],
                        1.,
                    );
                    f.svarv(
                        0x2b2a30,
                        RAK,
                        Vec3::ZERO,
                        &[(0.044, 0.122), (0.049, 0.122)],
                        1.,
                    );
                });
                self.hand(1., |f| {
                    for (x, topp) in [(-0.012, 0.3), (0.014, 0.13)] {
                        f.ror(
                            0xe8c45c,
                            RAK,
                            vec3(x, -0.06, 0.),
                            vec3(x * 3., topp, 0.05),
                            0.008,
                            0.007,
                        );
                    }
                });
            }
            24 => {
                // Joby: a hat crimped like a pie, a white feather, a pie safe
                // on the back, one pie on a baker's peel and a dish of crumbs.
                const BLA: u32 = 0x4b62a8;
                let k = Kropp {
                    hud: 0xe3ab84,
                    har: 0xa8482a,
                    frisyr: Lockar,
                    rock: 0x9a6f86,
                    arm: 0xf0e2c4,
                    byxa: 0x5a4650,
                    bredd: 0.235,
                    fall: 0.5,
                    vid: 0.31,
                    bara: true,
                    ..BAS
                };
                self.kropp(&k);
                self.forklade(LINNE, &k);
                // Woven bands follow the slope of the apron skirt.
                let (z0, z1) = (k.bredd * 0.68 + 0.017, k.vid * 0.75 + 0.018);
                let q = |t: f32, s: f32| {
                    vec3(
                        s * (0.12 + 0.025 * t),
                        0.94 + (k.fall + 0.035 - 0.94) * t,
                        z0 + (z1 - z0) * t + 0.005,
                    )
                };
                for t in [0.25, 0.5, 0.75, 0.93] {
                    self.b.f(BLA).mask(VAV).duk(
                        q(t, -1.),
                        q(t + 0.06, -1.),
                        q(t + 0.06, 1.),
                        q(t, 1.),
                    );
                }
                self.huvud();
                self.svarv(
                    0xd9a052,
                    VAV,
                    Vec3::ZERO,
                    &[(1.665, 0.14), (1.705, 0.235), (1.76, 0.21), (1.82, 0.05)],
                    1.,
                );
                if self.fin {
                    for j in 0..10 {
                        let a = j as f32 * TAU / 10.;
                        self.klot(
                            0xedc27a,
                            VAV,
                            vec3(a.sin() * 0.228, 1.715, a.cos() * 0.228),
                            vec3(0.043, 0.028, 0.043),
                        );
                    }
                }
                self.b.f(0xf8f5ea).mask(PALS).duk(
                    vec3(0.13, 1.76, -0.03),
                    vec3(0.21, 1.9, -0.07),
                    vec3(0.2, 2.1, -0.14),
                    vec3(0.12, 1.94, -0.09),
                );
                self.axelremmar(LADER);
                for j in 0..4 {
                    let o = vec3(0., 0.78 + 0.21 * j as f32, -0.335);
                    self.lada(LJUST, RAK, o, vec3(0.25, 0.014, 0.125));
                    if j < 3 {
                        self.paj(o + Vec3::Y * 0.014, 0.112);
                    }
                }
                for s in [-1., 1.] {
                    self.lada(
                        TRA,
                        RAK,
                        vec3(s * 0.255, 1.095, -0.335),
                        vec3(0.016, 0.36, 0.13),
                    );
                }
                self.hand(1., |f| {
                    f.ror(
                        TRA,
                        RAK,
                        vec3(0., 0., -0.4),
                        vec3(0., 0., 0.38),
                        0.016,
                        0.018,
                    );
                    let o = vec3(0., 0., 0.49);
                    f.lada(LJUST, RAK, o, vec3(0.125, 0.01, 0.13));
                    f.paj(o + Vec3::Y * 0.01, 0.108);
                    if f.fin {
                        // A lattice top marks the pie meant for the bird.
                        for d in [-0.035, 0.035] {
                            let p = o + Vec3::Y * 0.084;
                            f.lada(
                                0xedc27a,
                                RAK,
                                p + Vec3::X * d,
                                vec3(0.01, 0.005, 0.085),
                            );
                            f.lada(
                                0xedc27a,
                                RAK,
                                p + Vec3::new(0., 0.004, d),
                                vec3(0.085, 0.005, 0.01),
                            );
                        }
                    }
                });
                self.hand(-1., |f| {
                    let o = vec3(-0.02, 0.045, 0.06);
                    f.svarv(0xf4efe1, RAK, o, &[(0., 0.06), (0.03, 0.1)], 1.);
                    if f.fin {
                        for (x, z) in [(-0.04, 0.01), (0.02, 0.04), (0.03, -0.035)] {
                            f.klot(BLA, RAK, o + vec3(x, 0.034, z), Vec3::splat(0.014));
                        }
                    }
                });
            }
            25..=30 => self.deep_worker(i - 25),
            31 => self.ferry_clerk(),
            32 => self.sounder(),
            33 => self.weight_keeper(),
            34 => self.lamplighter(),
            35 => self.orchard_hand(),
            36 => self.rack_keeper(),
            37 => self.kiln_tender(),
            38 => self.rim_surveyor(),
            39 => self.wheel_keeper(),
            40 => self.night_keeper(),
            41..=48 => self.drover(i - 41),
            49 => self.map_keeper(),
            _ => unreachable!("no craftsperson at index {i}"),
        }
    }

    fn map_keeper(&mut self) {
        const INK: u32 = 0x2f3c5c;
        const SIGNAL: u32 = 0xc4432f;
        self.kropp(&Kropp {
            hud: 0x8a5a3c,
            har: 0xcfc8c0,
            frisyr: Knut,
            rock: 0x56708c,
            arm: 0x3e5470,
            krage: LINNE,
            balte: 0x2e2a30,
            bredd: 0.205,
            fall: 0.34,
            vid: 0.27,
            ..BAS
        });
        self.krage(0xe6dcc8, 1.2, 0.27);
        // Old letter paper on a board, with the far side showing through.
        self.hand(-1., |f| {
            let o = vec3(0.02, 0.05, 0.13);
            f.lada(TRA, RAK, o, vec3(0.17, 0.011, 0.13));
            f.lada(LINNE, RAK, o + Vec3::Y * 0.014, vec3(0.152, 0.003, 0.114));
            f.lada(MASSING, BRONS, o + vec3(0., 0.02, -0.105), vec3(0.04, 0.008, 0.016));
            if f.fin {
                for (x, z, w) in [(-0.06, -0.05, 0.05), (0.03, -0.01, 0.08), (-0.02, 0.04, 0.10), (0.06, 0.08, 0.04)] {
                    f.lada(INK, RAK, o + vec3(x, 0.018, z), vec3(w, 0.0015, 0.0035));
                }
            }
        });
        // A pass flag, notched for the depth of the snow.
        self.hand(1., |f| {
            f.stav(TRA, 1.05);
            for j in 0..4 {
                f.lada(SIGNAL, RAK, Vec3::Y * (-0.62 + 0.24 * j as f32), vec3(0.021, 0.016, 0.021));
            }
            f.b.f(SIGNAL).mask(VAV).duk(
                vec3(0., 1.03, 0.),
                vec3(0.30, 0.94, 0.03),
                vec3(0.28, 0.80, 0.03),
                vec3(0., 0.77, 0.),
            );
        });
    }

    fn weight_keeper(&mut self) {
        let k = Kropp {
            hud: 0x965437,
            har: 0x292335,
            frisyr: Flata,
            rock: 0x346458,
            arm: 0xdfbb8b,
            bredd: 0.214,
            fall: 0.46,
            vid: 0.25,
            bara: true,
            ..BAS
        };
        self.kropp(&k);
        self.forklade(0x884434, &k);
        // Keep the jaws of the sliding gauge set to the old stone's width.
        self.hand(1., |f| {
            f.lada(LJUST, RAK, vec3(0.13, 0., 0.), vec3(0.255, 0.018, 0.022));
            for x in [-0.085, 0.275] {
                f.lada(JARN, BRONS, vec3(x, -0.10, 0.), vec3(0.018, 0.118, 0.019));
            }
            f.lada(MASSING, BRONS, vec3(0.275, 0., 0.), Vec3::splat(0.034));
            if f.fin {
                for j in 1..=8 {
                    let x = 0.05 + j as f32 * 0.022;
                    let h = if j % 4 == 0 { 0.016 } else { 0.008 };
                    f.lada(LADER, RAK, vec3(x, 0.018 - h, 0.023), vec3(0.003, h, 0.002));
                }
            }
        });
        // A small reference weight hangs from a forged eye.
        self.hand(-1., |f| {
            f.ring(JARN, BRONS, vec3(0., -0.066, 0.), 0.077, 0.02, 0.015);
            f.svarv(0x595364, RAK, Vec3::ZERO, &[(-0.31, 0.098), (-0.19, 0.098), (-0.13, 0.048)], 0.9);
            f.svarv(MASSING, BRONS, Vec3::ZERO, &[(-0.24, 0.102), (-0.21, 0.102)], 0.9);
        });
    }

    fn lamplighter(&mut self) {
        const COPPER: u32 = 0xbf6f42;
        self.kropp(&Kropp {
            hud: 0xbf7e50,
            har: 0x4d3025,
            frisyr: Kort,
            skagg: true,
            rock: 0x333756,
            arm: 0x5a6788,
            krage: 0xebbf75,
            fall: 0.66,
            vid: 0.225,
            ..BAS
        });
        self.krage(0x456479, 1.15, 0.30);
        self.huva(0x333756, 0xebbf75, VAV);
        // A long offset snuffer reaches the lamps along the terrace rim.
        self.hand(1., |f| {
            f.stav(TRA, 1.2);
            let bend = vec3(0.105, 1.28, 0.);
            let end = vec3(0.23, 1.19, 0.);
            f.ror(COPPER, BRONS, Vec3::Y * 1.18, bend, 0.025, 0.018);
            f.ror(COPPER, BRONS, bend, end, 0.018, 0.016);
            f.svarv(COPPER, BRONS, end, &[(-0.159, 0.105), (-0.03, 0.033), (0., 0.021)], 1.);
            if f.fin {
                f.svarv(MASSING, BRONS, end, &[(-0.17, 0.11), (-0.15, 0.11)], 1.);
                f.ror(LADER, VAV, -Vec3::Y * 0.1, Vec3::Y * 0.1, 0.023, 0.023);
            }
        });
        // The deepglow canister stays shut between lamps.
        self.hand(-1., |f| {
            for s in [-1., 1.] {
                f.ror(JARN, BRONS, Vec3::ZERO, vec3(0., -0.12, s * 0.081), 0.011, 0.011);
            }
            f.svarv(0x3c5960, BRONS, Vec3::ZERO, &[(-0.38, 0.085), (-0.12, 0.085)], 1.);
            f.svarv(COPPER, BRONS, Vec3::ZERO, &[(-0.14, 0.094), (-0.096, 0.094)], 1.);
        });
    }

    fn orchard_hand(&mut self) {
        self.kropp(&Kropp {
            hud: 0xd19262,
            har: 0x583028,
            frisyr: Knutar,
            rock: 0xb9573c,
            arm: 0x8eab76,
            byxa: 0x384950,
            bredd: 0.18,
            fall: 0.59,
            vid: 0.226,
            bara: true,
            ..BAS
        });
        self.halsduk(0xf1c763);
        // The fruit basket lists to one side, just like the cart at the bend.
        self.hand(-1., |f| {
            f.b.m = f.b.m.mul(&M4::rz(-0.24));
            f.korg(Vec3::ZERO, 0.137, Some(0xc6352c));
        });
        // A shallow dip net for rescuing windfalls from the stream. Its
        // tapered cords cradle one apple even at the distant level.
        self.hand(1., |f| {
            let rim = vec3(0.32, 0.64, 0.12);
            let pouch = rim + vec3(0., -0.12, -0.22);
            let handle = rim - vec3(0.077, 0.154, 0.);
            f.ror(LJUST, RAK, -handle * 0.67, handle, 0.019, 0.015);
            f.ring(TRA, RAK, rim, 0.19, 0.019, 0.014);
            if f.fin {
                f.ring(REP, VAV, rim.lerp(pouch, 0.5), 0.094, 0.008, 0.004);
            }
            let count = if f.fin { 14 } else { 7 };
            for i in 0..count {
                let a = TAU * i as f32 / count as f32;
                let cord = vec3(a.cos(), a.sin(), 0.);
                f.ror(REP, VAV, rim + cord * 0.18, pouch, 0.006, 0.006);
            }
            f.klot(0xd54327, RAK, pouch + Vec3::Z * 0.039, Vec3::splat(0.04));
        });
    }

    fn sounder(&mut self) {
        const MINT: u32 = 0x94bba2;
        const ORANGE: u32 = 0xed6232;
        self.kropp(&Kropp {
            hud: 0x945738,
            har: 0x302724,
            frisyr: Kort,
            rock: MINT,
            arm: MINT,
            krage: ORANGE,
            byxa: 0x243b40,
            fall: 0.68,
            vid: 0.24,
            ..BAS
        });
        self.krage(ORANGE, 1.16, 0.279);
        self.huva(0xcba977, MINT, PALS);
        // The two prongs lift a mooring line without snagging the cord.
        self.hand(1., |f| {
            f.stav(0x50342b, 1.01);
            for s in [-1., 1.] {
                f.ror(MASSING, BRONS, Vec3::Y * 0.99, vec3(s * 0.102, 1.165, 0.), 0.027, 0.016);
            }
            if f.fin {
                for i in -3..=4 {
                    if i == 0 { continue; }
                    let a = Vec3::Y * (i as f32 * 0.21);
                    let c = if i % 2 == 0 { LINNE } else { ORANGE };
                    f.ror(c, VAV, a, a + Vec3::Y * 0.067, 0.022, 0.022);
                }
            }
        });
        self.hand(-1., |f| {
            f.b.m = f.b.m.mul(&M4::ry(TAU / 4.));
            f.ring(0xc29660, VAV, vec3(0., -0.164, 0.), 0.19, 0.046, 0.033);
            f.lada(ORANGE, VAV, vec3(0., -0.329, 0.), vec3(0.038, 0.031, 0.039));
            if f.fin {
                f.ring(LINNE, VAV, vec3(0., -0.164, 0.032), 0.176, 0.021, 0.009);
                f.ror(LINNE, VAV, vec3(0., -0.33, 0.), vec3(0., -0.53, 0.), 0.007, 0.007);
                f.svarv(MASSING, BRONS, Vec3::ZERO, &[(-0.61, 0.005), (-0.55, 0.033), (-0.52, 0.015)], 1.);
            }
        });
    }

    fn ferry_clerk(&mut self) {
        const PATINA: u32 = 0x346965;
        const CLAY: u32 = 0xa44932;
        self.kropp(&Kropp {
            hud: 0xae7255,
            har: 0xaaa19a,
            frisyr: Knut,
            rock: 0x233d47,
            arm: PATINA,
            krage: LINNE,
            byxa: 0x343038,
            fall: 0.36,
            vid: 0.24,
            ..BAS
        });
        self.krage(PATINA, 1.21, 0.294);
        self.halsduk(CLAY);
        // Keep the salt-stained ledger shut. A ribbon marks the open entry.
        self.hand(1., |f| {
            f.b.m = f.b.m.mul(&M4::rx(0.27));
            f.lada(0xe4c896, RAK, vec3(0., -0.10, 0.078), vec3(0.022, 0.142, 0.102));
            for x in [-0.027, 0.027] {
                f.lada(CLAY, VAV, vec3(x, -0.10, 0.078), vec3(0.006, 0.148, 0.107));
            }
            f.lada(LADER, VAV, vec3(0., -0.10, -0.029), vec3(0.034, 0.149, 0.009));
            f.lada(PATINA, VAV, vec3(0., -0.278, 0.143), vec3(0.004, 0.04, 0.013));
            if f.fin {
                f.lada(0x875338, RAK, vec3(0., -0.21, 0.179), vec3(0.022, 0.031, 0.003));
                f.lada(MASSING, BRONS, vec3(0., -0.10, 0.182), vec3(0.038, 0.019, 0.01));
                for z in [0.02, 0.136] {
                    f.lada(MASSING, BRONS, vec3(0.034, -0.21, z), vec3(0.004, 0.022, 0.009));
                }
            }
        });
        // A hooded signal lamp hangs from a brass bail. Only the glass emits.
        self.hand(-1., |f| {
            for s in [-1., 1.] {
                let end = vec3(s * 0.075, -0.127, 0.);
                f.ror(MASSING, BRONS, Vec3::ZERO, end, 0.009, 0.009);
                if f.fin {
                    f.ror(PATINA, BRONS, end, end - Vec3::Y * 0.213, 0.009, 0.011);
                }
            }
            f.svarv(PATINA, BRONS, Vec3::ZERO, &[(-0.15, 0.098), (-0.08, 0.024)], 0.9);
            f.svarv(0xffc767, GLOD, Vec3::ZERO, &[(-0.322, 0.064), (-0.15, 0.071)], 0.9);
            f.svarv(MASSING, BRONS, Vec3::ZERO, &[(-0.352, 0.071), (-0.32, 0.085)], 0.9);
        });
    }

    // Distinct work clothes and carried tools for the six deep settlements.
    fn deep_worker(&mut self, i: usize) {
        let k = Kropp {
            frisyr: [Flata, Knut, Kort, Knutar, Lang, Lockar][i],
            rock: [0x52636c, 0x526b4c, 0x695a76, 0x73493e, 0x807d73, 0x706340][i],
            arm: [0xc2b4a2, 0xa2b58b, 0xb9a6bd, 0xa36c53, 0xd8d1b4, 0xb4a070][i],
            bredd: [0.19, 0.18, 0.225, 0.207, 0.185, 0.215][i],
            fall: [0.34, 0.64, 0.48, 0.39, 0.68, 0.57][i],
            vid: [0.23, 0.26, 0.22, 0.25, 0.24, 0.27][i],
            ..BAS
        };
        self.kropp(&k);
        match i {
            0 => { self.huva(0x485d69, LINNE, VAV); self.hand(1., |f| f.stav(TRA, 0.55)); }
            1 => { self.sjalett(0x80965c); self.hand(1., |f| f.hink(TRA)); }
            2 => { self.hatt(0x786783, LADER, 0.19, 0.11); self.hand(1., |f| f.hammare(JARN, RAK, vec3(0.10, 0.05, 0.06))); }
            3 => { self.forklade(LADER, &k); self.hand(-1., |f| f.hammare(JARN, RAK, vec3(0.13, 0.055, 0.055))); }
            4 => { self.halsduk(0xbcb2a9); self.hand(1., |f| f.hink(0xa6a7a5)); }
            _ => { self.hatt(0xa38e55, LADER, 0.22, 0.095); self.hand(-1., |f| f.korg(vec3(0., 0.05, 0.12), 0.11, None)); }
        }
    }

    fn resident(&mut self, mut k: Kropp, profile: Option<usize>) {
        if let Some(id) = profile {
            k.hud = callings::COAT[id];
            self.body(&k);
            // Use the middle silhouette up close to leave room for tools.
            callings::dress(&mut self.b, id, false, if self.fin { 1 } else { 2 });
        } else {
            k.blandad = true;
            self.kropp(&k);
        }
    }

    fn bybo(&mut self, i: usize, profile: Option<usize>) {
        // Five hairstyles, four garments and three loads meet in new pairs.
        // The belt takes the people's colour. Skin and hair vary per person.
        let k = Kropp {
            team_belt: true,
            frisyr: [Kort, Knut, Lang, Lockar, Flata][i % 5],
            rock: [
                0xa9573a, 0x587b72, 0xd2b06a, 0x695873, 0x7d8b50, 0x476a87, 0xc0845e, 0x7f4650,
                0xb8ab91, 0x3f6256, 0x996b38, 0x8d7690,
            ][i],
            arm: [0xe9d9b5, 0xc6b691, 0xd8c7ad][i % 3],
            byxa: [0x4a3a40, 0x5e513d, 0x394853, 0x66483b][i % 4],
            balte: 0xffffff,
            bredd: [0.18, 0.215, 0.195][i / 4],
            fall: [0.7, 0.34, 0.56, 0.72, 0.42][i % 5],
            vid: [0.22, 0.26, 0.24, 0.225, 0.26][i % 5],
            bara: i % 5 == 3,
            ..BAS
        };
        self.resident(k, profile);
        // Cut the brim and kerchief above the eyes of the taller profiles.
        if profile.is_some() && matches!(i % 4, 0 | 2) {
            self.b.m = M4::flytt(Vec3::Y * 0.065);
        }
        match i % 4 {
            0 => self.hatt(0xd9b86d, 0x765039, 0.21, 0.085),
            1 => self.halsduk([0xd9883b, 0x3f8190, 0xa94c4b][i / 4]),
            2 => self.sjalett([0x47758b, 0xc56b3d, 0xe0c77f][i / 4]),
            _ => self.krage([0x4e5c49, 0x74513f, 0x566a83][i / 4], 1.2, 0.285),
        }
        self.b.m = M4::ETT;
        match i % 3 {
            0 => {
                // Rolled blanket above a small pack.
                self.axelremmar(LADER);
                self.lada(
                    0x9a7146,
                    VAV,
                    vec3(0., 1.13, -0.22),
                    vec3(0.15, 0.16, 0.085),
                );
                self.ror(
                    0xc98a59,
                    VAV,
                    vec3(-0.22, 1.345, -0.22),
                    vec3(0.22, 1.345, -0.22),
                    0.075,
                    0.075,
                );
            }
            1 => {
                // Back basket with folded cloth.
                self.axelremmar(REP);
                let o = vec3(0., 0.93, -0.275);
                self.svarv(LJUST, VAV, o, &[(0., 0.11), (0.38, 0.165)], 0.8);
                self.svarv(TRA, VAV, o, &[(0.36, 0.175), (0.4, 0.175)], 0.8);
                self.klot(
                    LINNE,
                    VAV,
                    o + Vec3::Y * 0.4,
                    vec3(0.13, 0.055, 0.1),
                );
            }
            _ => {
                // Shoulder bag and a flask that swings at the hip.
                self.rem(LADER);
                self.lada(
                    0x8e5635,
                    VAV,
                    vec3(-0.215, 0.86, 0.),
                    vec3(0.045, 0.1, 0.105),
                );
                let o = vec3(0.19, 0.92, 0.06);
                self.b.ben(29, o, -99.);
                self.klot(
                    0xc4934d,
                    RAK,
                    o - Vec3::Y * 0.09,
                    vec3(0.048, 0.07, 0.048),
                );
                self.klot(0xc4934d, RAK, o, Vec3::splat(0.03));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;

    #[test]
    fn alla_nya_arbeten_har_en_egen_figur() {
        let nya = karna::uppdrag::alla().iter().filter(|a| a.nr >= 6 && a.hos.is_none());
        assert_eq!(TRAVELLERS, 12);
        let mut nycklar = HashSet::new();
        for a in nya {
            let (k, skala) =
                super::super::hantverkare(a.namn).unwrap_or_else(|| panic!("{} is missing", a.namn));
            assert_eq!(k, FORSTA + a.nr as u32 - 6, "{}", a.namn);
            assert!((0.9..1.1).contains(&skala));
            assert!(nycklar.insert(k));
        }
        assert_eq!(nycklar.len(), NAMN.len(), "craftsperson without a job");
        assert!(namngiven("@ledare_0").is_none());
        assert!(namngiven("Nella Voss").is_none());
        let bybor: HashSet<_> = (0..=karna::varld::REGION.len())
            .flat_map(|people| (0..BYBOR as u64).map(move |id| bybo(id, people, Vec3::ZERO).0))
            .collect();
        assert_eq!(bybor.len(), BYBOR as usize);
        assert!(nycklar.is_disjoint(&bybor));
    }

    #[test]
    fn civilian_faces_change_without_changing_their_kit() {
        for distant in [false, true] {
            for outfit in 0..OUTFITS {
                let mut heads = HashSet::new();
                let mut kit = None;
                for profile in 0..SPECIES {
                    let key = CIVILIANS + (profile * OUTFITS + outfit) as u32;
                    let mesh = nat(key, distant).unwrap();
                    assert_eq!(mesh.uv.iter().any(|u| u[1] == HUD), profile == 0);
                    assert_eq!(mesh.uv.iter().any(|u| u[1] == TYG), outfit < TRAVELLERS);
                    let mut head = Vec::new();
                    let mut body = Vec::new();
                    for (&p, &[joint, surface]) in mesh.p.iter().zip(&mesh.uv) {
                        if joint == 25. {
                            head.push(p.to_array().map(f32::to_bits));
                        } else if joint != 27. || surface != RAK {
                            // Exclude the jackal tail but keep the swinging cloth hem.
                            body.push((p, joint));
                        }
                    }
                    assert!(heads.insert(head), "duplicate profile for outfit {outfit}");
                    if let Some(reference) = &kit {
                        assert!(reference == &body, "kit changed at key {key}");
                    } else {
                        kit = Some(body);
                    }
                }
            }
        }
    }

    #[test]
    fn underfold_tools_stay_in_the_right_hands_at_both_distances() {
        for (name, bone, reach) in [
            ("Iris Spool", 33., 0.8),
            ("Silas Flint", 34., 0.96),
            ("Nella Gauge", 33., 1.24),
            ("Hale Millstone", 33., 0.60),
            ("Bess Tallow", 34., 1.02),
        ] {
            let (key, _) = namngiven(name).unwrap();
            for distant in [false, true] {
                let mesh = nat(key, distant).unwrap();
                let grip = sida(GREPP, if bone == 33. { 1. } else { -1. });
                assert!(mesh.uv.iter().all(|uv| uv[1] != GLOD));
                assert!(mesh.p.iter().zip(&mesh.uv).any(|(p, uv)| {
                    uv[0] == bone && p.distance(grip) > reach
                }), "{name} lost a tool at distant={distant}");
            }
        }
    }

    #[test]
    fn only_ettas_signal_lamp_glows_at_both_distances() {
        let (key, _) = namngiven("Etta Brill").unwrap();
        for lod in [0, 2000] {
            let n = super::super::nat(key + lod).unwrap();
            let glass: Vec<_> = n.uv.iter().filter(|uv| uv[1] == GLOD).collect();
            assert!(!glass.is_empty() && glass.iter().all(|uv| uv[0] == 34.));
            println!("Etta Brill LOD {lod}: {} triangles", n.p.len() / 3);
        }
    }

    #[test]
    fn hantverkarnas_geometri() {
        let end = FORSTA + NAMN.len() as u32;
        for (lod, budget) in [(0, 3200), (2000, 900)] {
            let mut former = HashSet::new();
            for k in CIVILIANS..end {
                let n = super::super::nat(lod + k).unwrap();
                let tri = n.p.len() / 3;
                assert!(n.p.len() % 3 == 0 && tri > 100 && tri <= budget, "{k}: {tri}");
                for l in [n.n.len(), n.f.len(), n.uv.len(), n.led.len()] {
                    assert_eq!(l, n.p.len());
                }
                assert!(n.p.iter().all(|p| p.is_finite()));
                assert!(n.n.iter().all(|v| (v.length() - 1.).abs() < 1e-3));
                assert!(n.uv.iter().all(|u| (20. ..=34.).contains(&u[0])));
                let mut min = Vec3::splat(f32::MAX);
                let mut max = Vec3::splat(f32::MIN);
                for (i, p) in n.p.iter().enumerate() {
                    let p = vila(*p, n.uv[i][0] as i32);
                    min = min.min(p);
                    max = max.max(p);
                }
                assert!(min.y > -0.02, "{k}: through the ground {min}");
                assert!(max.y > 1.65 && max.y < 2.5, "{k}: height {max}");
                assert!(min.x > -1.1 && max.x < 1.1 && min.z > -0.7 && max.z < 0.85);
                // A tool or pack can set the same bounds on several profiles.
                // Check the actual shapes, even when triangle counts also match.
                let shape: Vec<_> = n.p.iter().map(|p| p.to_array().map(f32::to_bits)).collect();
                assert!(former.insert(shape), "{k} has no shape of its own");
            }
        }
        assert!(super::super::nat(CIVILIANS - 1).is_none());
        assert!(super::super::nat(end).is_none());
    }

    /// Every figure, new or old, keeps both hands on the shared grips.
    #[test]
    fn all_figures_share_the_grips() {
        for k in CIVILIANS..FORSTA + NAMN.len() as u32 {
            for lod in [0, 2000] {
                let n = super::super::nat(lod + k).unwrap();
                for (ben, s) in [(33., 1.), (34., -1.)] {
                    let avst = (0..n.p.len())
                        .filter(|&i| n.uv[i][0] == ben)
                        .map(|i| n.p[i].distance(sida(GREPP, s)))
                        .fold(f32::MAX, f32::min);
                    assert!(avst < 0.06, "{k}: grip {avst}");
                }
            }
        }
    }

    /// The arm's rest pose from figur.gdshader: k = 0.22 - 0.45 and ut = 0.1.
    fn vila(p: Vec3, ben: i32) -> Vec3 {
        let (s, under) = match ben {
            23 => (1., false),
            24 => (-1., false),
            33 => (1., true),
            34 => (-1., true),
            _ => return p,
        };
        let (axel, led) = (sida(AXEL, s), vec3(s * AXEL.x, ARMBAGE.y, 0.02));
        let p = if under {
            led + M4::rx(0.23).v(p - led)
        } else {
            p
        };
        axel + M4::rz(0.1 * s).v(p - axel)
    }
}
