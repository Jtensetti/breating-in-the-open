//! Local synthesis of sound effects, ambience and music. No recorded samples.
pub mod life;
mod river;
use godot::prelude::*;
use std::f32::consts::TAU;
pub const HZ: f32 = 32000.0;

struct Brus(u32);
impl Brus { fn n(&mut self) -> f32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 17; self.0 ^= self.0 << 5; self.0 as f32 / u32::MAX as f32 * 2.0 - 1.0 } }
/// State filter: gives low, band and high pass of the same signal.
#[derive(Default)]
struct Filter { l: f32, b: f32 }
impl Filter { fn steg(&mut self, x: f32, f: f32, q: f32) -> (f32, f32, f32) { let g = (2.0 * (std::f32::consts::PI * (f / HZ).min(0.16)).sin()).min(1.0); let h = x - self.l - q * self.b; self.b += g * h; self.l += g * self.b; (self.l, self.b, h) } }
fn env(t: f32, a: f32, d: f32) -> f32 { if t < a { t / a } else { (-(t - a) / d).exp() } }

/// A sound is described by layers: noise through a sliding filter, and tones that slide.
struct Lager { start: f32, a: f32, d: f32, styrka: f32, sort: Sort }
enum Sort { /** from Hz, to Hz, q */ Brus(f32, f32, f32), /** from Hz, to Hz, time to glide, overtones */ Ton(f32, f32, f32, f32), /** Chime: a ground tone and inharmonic partials */ Klang(f32), Gnister(f32) }
fn brus(start: f32, a: f32, d: f32, styrka: f32, f0: f32, f1: f32, q: f32) -> Lager { Lager { start, a, d, styrka, sort: Sort::Brus(f0, f1, q) } }
fn ton(start: f32, a: f32, d: f32, styrka: f32, f0: f32, f1: f32, g: f32, o: f32) -> Lager { Lager { start, a, d, styrka, sort: Sort::Ton(f0, f1, g, o) } }
fn klang(start: f32, d: f32, styrka: f32, f: f32) -> Lager { Lager { start, a: 0.002, d, styrka, sort: Sort::Klang(f) } }
fn gnister(start: f32, d: f32, styrka: f32, tathet: f32) -> Lager { Lager { start, a: 0.002, d, styrka, sort: Sort::Gnister(tathet) } }

fn recept(namn: &str) -> Vec<Lager> {
    match namn {
        "puff_luft" => vec![brus(0.0, 0.03, 0.16, 0.9, 500.0, 1500.0, 0.7), brus(0.0, 0.01, 0.3, 0.35, 180.0, 90.0, 0.6)],
        "puff_eld" => vec![brus(0.0, 0.02, 0.26, 1.0, 900.0, 260.0, 0.5), brus(0.0, 0.01, 0.4, 0.8, 130.0, 60.0, 0.5), gnister(0.05, 0.3, 0.5, 90.0)],
        "puff_vatten" => vec![brus(0.0, 0.02, 0.22, 0.8, 1400.0, 600.0, 0.5), ton(0.02, 0.01, 0.06, 0.4, 420.0, 900.0, 0.06, 0.0), ton(0.1, 0.01, 0.05, 0.35, 520.0, 1200.0, 0.06, 0.0), ton(0.17, 0.01, 0.05, 0.3, 380.0, 800.0, 0.06, 0.0)],
        "puff_kold" => vec![brus(0.0, 0.03, 0.28, 0.7, 3200.0, 5200.0, 0.4), klang(0.02, 0.35, 0.2, 1900.0), klang(0.08, 0.3, 0.16, 2540.0)],
        "puff_blixt" => vec![gnister(0.0, 0.18, 1.0, 900.0), brus(0.0, 0.002, 0.08, 0.9, 4000.0, 900.0, 0.4), ton(0.0, 0.002, 0.14, 0.4, 1600.0, 90.0, 0.08, 0.8)],
        "skott" => vec![brus(0.0, 0.01, 0.12, 0.7, 2200.0, 700.0, 0.5), ton(0.0, 0.004, 0.09, 0.4, 520.0, 240.0, 0.08, 0.3)],
        "strale" => vec![ton(0.0, 0.01, 0.35, 0.6, 1300.0, 160.0, 0.3, 0.9), brus(0.0, 0.01, 0.4, 0.7, 700.0, 200.0, 0.5)],
        "kross" => vec![brus(0.0, 0.002, 0.1, 0.9, 5200.0, 2200.0, 0.4), klang(0.0, 0.5, 0.42, 2100.0), klang(0.03, 0.42, 0.34, 2900.0), klang(0.07, 0.36, 0.3, 3700.0), klang(0.12, 0.3, 0.22, 4600.0), ton(0.0, 0.002, 0.16, 0.9, 150.0, 50.0, 0.1, 0.2)],
        "frys" => vec![klang(0.0, 0.5, 0.3, 1500.0), klang(0.05, 0.45, 0.28, 2000.0), klang(0.1, 0.4, 0.26, 2660.0), brus(0.0, 0.05, 0.25, 0.5, 6000.0, 3000.0, 0.5)],
        "blixt" => vec![brus(0.0, 0.001, 0.05, 1.0, 6000.0, 1500.0, 0.3), gnister(0.0, 0.25, 0.9, 700.0), brus(0.02, 0.01, 0.7, 0.8, 240.0, 60.0, 0.4)],
        "anga" => vec![brus(0.0, 0.08, 0.6, 0.6, 4200.0, 1800.0, 0.7), ton(0.0, 0.1, 0.5, 0.12, 660.0, 880.0, 0.4, 0.0)],
        "knuff" => vec![brus(0.0, 0.01, 0.14, 0.8, 420.0, 160.0, 0.5), ton(0.0, 0.003, 0.12, 0.7, 120.0, 52.0, 0.1, 0.1)],
        "dov" => vec![brus(0.0, 0.002, 0.05, 0.5, 500.0, 260.0, 0.6), klang(0.0, 0.12, 0.2, 520.0)],
        "traff" => vec![brus(0.0, 0.002, 0.05, 0.9, 2400.0, 700.0, 0.4), ton(0.0, 0.002, 0.09, 0.8, 210.0, 80.0, 0.06, 0.2)],
        "tung" => vec![brus(0.0, 0.002, 0.09, 1.0, 1800.0, 400.0, 0.4), ton(0.0, 0.002, 0.24, 1.0, 160.0, 42.0, 0.12, 0.3), klang(0.0, 0.3, 0.2, 760.0)],
        "bruten" => vec![klang(0.0, 1.4, 0.4, 523.0), klang(0.09, 1.3, 0.36, 659.0), klang(0.18, 1.3, 0.34, 784.0), klang(0.27, 1.6, 0.36, 1046.0), brus(0.0, 0.05, 0.7, 0.4, 900.0, 4000.0, 0.5)],
        "fall" => vec![brus(0.0, 0.005, 0.5, 1.0, 700.0, 90.0, 0.5), ton(0.0, 0.003, 0.4, 0.9, 90.0, 34.0, 0.2, 0.2), gnister(0.1, 0.4, 0.4, 60.0)],
        "sprucken" => vec![
            brus(0.,0.001,0.11,0.37,1800.,260.,0.35),
            ton(0.,0.003,0.32,0.34,130.,114.,0.,0.),
            klang(0.,0.66,0.31,283.), klang(0.,0.54,0.25,297.),
            brus(0.081,0.001,0.18,0.25,3900.,1500.,0.18),
        ],
        "gjuten" => vec![
            brus(0.,0.001,0.075,0.28,3000.,590.,0.12),
            klang(0.,4.7,0.36,103.), klang(0.,4.1,0.30,206.),
            klang(0.,3.6,0.24,207.3), klang(0.,2.8,0.14,248.),
            klang(0.,1.47,0.13,429.), klang(0.,0.82,0.14,689.),
        ],
        "klang" => {
            // Inharmonic partials, with the bright edge first and a slower decay in the metal.
            let mut v = vec![brus(0.0, 0.001, 0.055, 0.22, 4000., 900., 0.16)];
            for (f,l,a) in [(165.,3.8,0.26),(329.,3.0,0.33),(332.,2.6,0.16),(391.,2.1,0.10),(659.,1.8,0.11),(882.,0.9,0.07),(1398.,0.6,0.05)] {
                v.push(ton(0.,0.003,l,a,f,f,0.,0.));
            }
            v
        }
        // A chain takes the weight, then the yoke groans.
        "lead_iron" => vec![klang(0., 0.5, 0.34, 146.), klang(0.11, 0.45, 0.3, 131.), klang(0.21, 0.6, 0.32, 110.), ton(0.1, 0.35, 0.4, 0.5, 62., 48., 0.6, 0.9), brus(0.1, 0.3, 0.35, 0.4, 340., 150., 0.4)],
        // A charge climbs the crown a step at a time.
        "lead_spark" => vec![gnister(0., 0.7, 0.7, 260.), ton(0., 0.2, 0.18, 0.28, 220., 330., 0.2, 0.8), ton(0.22, 0.12, 0.16, 0.28, 330., 494., 0.2, 0.8), ton(0.42, 0.1, 0.24, 0.3, 494., 880., 0.2, 0.8)],
        // Lake ice under load.
        "lead_ice" => vec![ton(0., 0.004, 0.5, 0.6, 760., 92., 0.16, 0.1), ton(0.16, 0.004, 0.6, 0.45, 980., 120., 0.14, 0.1), klang(0.05, 0.9, 0.2, 1240.), brus(0., 0.25, 0.4, 0.35, 5200., 2400., 0.4)],
        // Coals shift and the draught takes hold.
        "lead_ember" => vec![brus(0., 0.4, 0.3, 0.9, 160., 620., 0.45), gnister(0.05, 0.6, 0.6, 85.), ton(0.05, 0.3, 0.3, 0.34, 98., 147., 0.4, 0.6)],
        // Bedrock moves far below.
        "lead_stone" => vec![ton(0., 0.5, 0.7, 0.9, 41., 33., 1., 0.5), ton(0.1, 0.45, 0.7, 0.4, 61.5, 49., 1., 0.4), brus(0., 0.4, 0.8, 0.7, 210., 90., 0.5), gnister(0.35, 0.6, 0.3, 40.)],
        "ring" => vec![ton(0.0, 0.003, 0.5, 1.0, 95.0, 30.0, 0.25, 0.3), brus(0.0, 0.01, 0.6, 0.8, 900.0, 120.0, 0.5)],
        "jag_faller" => vec![ton(0.0, 0.03, 0.8, 0.6, 330.0, 110.0, 0.9, 0.2), ton(0.0, 0.03, 0.9, 0.5, 392.0, 130.0, 0.9, 0.2), brus(0.0, 0.1, 0.7, 0.4, 900.0, 200.0, 0.6)],
        "dog" => vec![brus(0.0, 0.05, 0.45, 0.7, 300.0, 2600.0, 0.6), klang(0.18, 0.7, 0.16, 880.0), klang(0.26, 0.7, 0.13, 1318.0)],
        // Spring and catch in the tool belt.
        "fyll" => vec![brus(0.,0.002,0.07,0.4,870.,380.,0.64),klang(0.06,0.078,0.23,936.),klang(0.083,0.057,0.17,1575.)],
        "bruka" => vec![brus(0.,0.001,0.029,0.37,2100.,780.,0.4),klang(0.005,0.046,0.28,755.),klang(0.022,0.035,0.18,1940.)],
        "svep" => vec![brus(0.0, 0.07, 0.06, 0.55, 700.0, 2600.0, 0.35)],
        "landar" => vec![brus(0.0, 0.003, 0.09, 0.8, 500.0, 160.0, 0.5), ton(0.0, 0.003, 0.09, 0.5, 100.0, 48.0, 0.08, 0.0)],
        "vinge" => vec![brus(0.0, 0.02, 0.08, 0.8, 1300.0, 500.0, 0.5), brus(0.09, 0.02, 0.14, 0.6, 900.0, 400.0, 0.5)],
        // Front shoe strike and lower scrape as the hind foot loads.
        "hoof_set" => vec![brus(0., 0.001, 0.014, 0.13, 1650., 420., 0.52),
            ton(0.002, 0.001, 0.025, 0.14, 460., 115., 0.018, 0.21)],
        "hoof_push" => vec![brus(0., 0.002, 0.031, 0.12, 750., 200., 0.55),
            ton(0., 0.003, 0.034, 0.19, 210., 72., 0.026, 0.12)],
        // Match the heel strike and the release of the tread. The
        // small delayed taps on gravel and the suction in mud are local.
        "step_stone" => vec![brus(0.,0.001,0.015,0.37,3170.,620.,0.70), ton(0.,0.002,0.022,0.19,355.,143.,0.028,0.23)],
        "step_ore" => vec![brus(0.,0.001,0.019,0.29,2810.,840.,0.58), klang(0.004,0.052,0.13,1367.)],
        "step_gravel" => vec![brus(0.,0.002,0.031,0.32,1380.,570.,0.78), gnister(0.009,0.038,0.38,640.), brus(0.038,0.001,0.012,0.22,2960.,920.,0.6)],
        "step_grass" => vec![brus(0.,0.005,0.029,0.57,650.,220.,0.82), brus(0.008,0.018,0.038,0.16,1200.,3610.,0.91)],
        "step_sand" => vec![brus(0.,0.013,0.048,0.39,1730.,410.,0.79), brus(0.018,0.01,0.048,0.13,3120.,930.,0.88)],
        "step_mud" => vec![brus(0.,0.007,0.044,0.66,540.,170.,0.42), brus(0.052,0.005,0.026,0.34,370.,1210.,0.18), ton(0.067,0.002,0.018,0.12,157.,358.,0.032,0.1)],
        "step_peat" => vec![brus(0.,0.011,0.044,0.72,325.,140.,0.53), brus(0.034,0.008,0.03,0.27,940.,350.,0.47)],
        "step_plank" => vec![ton(0.,0.002,0.045,0.21,165.,123.,0.03,0.42), brus(0.,0.001,0.024,0.44,1230.,460.,0.31)],
        // What the traveller wears, heard on top of the ground at every step.
        "worn_ore" => vec![klang(0.004,0.07,0.30,2240.), klang(0.021,0.05,0.22,3170.), brus(0.,0.002,0.03,0.20,2600.,1300.,0.5)],
        "worn_reed" => vec![brus(0.,0.016,0.05,0.34,3900.,2100.,0.6), gnister(0.01,0.04,0.16,900.)],
        "worn_glass" => vec![klang(0.006,0.09,0.13,4650.), klang(0.028,0.06,0.09,6100.), brus(0.,0.01,0.04,0.20,1900.,900.,0.7)],
        "worn_hide" => vec![brus(0.,0.02,0.055,0.40,700.,420.,0.35), ton(0.012,0.01,0.03,0.07,310.,240.,0.03,0.3)],
        "step_snow" => vec![brus(0.,0.013,0.051,0.31,2510.,660.,0.45), gnister(0.016,0.045,0.15,1280.)],
        "step_wade" => vec![brus(0.,0.007,0.041,0.51,640.,305.,0.43), brus(0.028,0.008,0.054,0.21,1240.,2940.,0.53), gnister(0.025,0.05,0.12,360.)],
        "step_ice" => vec![brus(0.,0.001,0.029,0.29,3600.,1720.,0.37), ton(0.,0.003,0.024,0.1,820.,720.,0.027,0.18)],
        "ore_arc" => vec![gnister(0.,0.055,0.57,1650.), brus(0.,0.001,0.031,0.32,4800.,530.,0.43)],
        "steg" => vec![brus(0.0, 0.004, 0.035, 0.5, 900.0, 380.0, 0.5)],
        "nej" => vec![ton(0.0, 0.005, 0.09, 0.3, 233.0, 220.0, 0.05, 0.3), ton(0.09, 0.005, 0.12, 0.3, 196.0, 185.0, 0.05, 0.3)],
        "klick" => vec![klang(0.0, 0.05, 0.25, 1240.0), brus(0.0, 0.001, 0.012, 0.25, 3000.0, 1500.0, 0.5)],
        "stort" => vec![klang(0.0, 2.2, 0.32, 261.6), klang(0.0, 2.2, 0.26, 392.0), klang(0.16, 2.0, 0.26, 523.2), klang(0.32, 2.2, 0.26, 784.0), brus(0.0, 0.5, 0.8, 0.2, 600.0, 2400.0, 0.6)],
        "fynd" => vec![klang(0.0, 0.3, 0.3, 880.0), klang(0.08, 0.5, 0.3, 1174.6)],
        "suck" => vec![brus(0.0, 0.5, 0.6, 0.4, 500.0, 1800.0, 0.5), klang(0.25, 1.4, 0.24, 587.0), klang(0.4, 1.4, 0.22, 740.0), klang(0.55, 1.6, 0.22, 880.0)],
        "bjuden" => vec![klang(0.0, 0.5, 0.3, 659.0), klang(0.14, 0.7, 0.3, 988.0)],
        "tal" => vec![ton(0.0, 0.01, 0.05, 0.25, 260.0, 320.0, 0.05, 0.4), ton(0.09, 0.01, 0.05, 0.22, 330.0, 270.0, 0.05, 0.4), ton(0.18, 0.01, 0.07, 0.2, 290.0, 230.0, 0.06, 0.4)],
        _ => life::recipe(namn),
    }
}
/// The five raid leaders, heard as they gather for a blow. Iron, sparks, ice, embers and stone.
pub const LEADERS: [&str; 5] = ["lead_iron", "lead_spark", "lead_ice", "lead_ember", "lead_stone"];
pub const NAMN: [&str; 59] = ["lead_iron", "lead_spark", "lead_ice", "lead_ember", "lead_stone", "sprucken", "gjuten", "klang", "puff_luft", "puff_eld", "puff_vatten", "puff_kold", "puff_blixt", "skott", "strale", "kross", "frys", "blixt", "anga", "knuff", "dov", "traff", "tung", "bruten", "fall", "ring", "jag_faller", "dog", "fyll", "bruka", "svep", "landar", "vinge", "steg", "nej", "klick", "stort", "fynd", "suck", "bjuden", "tal", "hoof_set", "hoof_push",
    "step_stone", "step_ore", "step_gravel", "step_grass", "step_sand", "step_mud", "step_peat", "step_plank", "step_snow", "step_wade", "step_ice", "ore_arc", "worn_ore", "worn_reed", "worn_glass", "worn_hide"];

fn synt(l: &[Lager]) -> Vec<f32> {
    let slut = l.iter().map(|x| x.start + x.a + x.d * 5.0).fold(0.0, f32::max).min(4.0);
    let mut ut = vec![0.0; (slut * HZ) as usize];
    for (i, x) in l.iter().enumerate() {
        let mut b = Brus(77 + i as u32 * 991); let mut f = Filter::default(); let mut fas = 0.0f32; let mut kvar = 0.0f32;
        for k in (x.start * HZ) as usize..ut.len() {
            let t = k as f32 / HZ - x.start; let e = env(t, x.a, x.d) * x.styrka; if t > x.a && e < 0.0005 { break; }
            let g = |a: f32, b: f32, s: f32| b + (a - b) * (-t / s).exp();
            ut[k] += e * match x.sort {
                Sort::Brus(a, c, q) => { let r = f.steg(b.n(), g(a, c, x.a + x.d * 0.6), q); r.1 * 1.5 + r.0 * 0.25 }
                Sort::Ton(a, c, s, o) => { let hz = if s > 0.0 { g(a, c, s * 0.5) } else { c }; fas = (fas + hz / HZ).fract(); let v = fas * TAU; v.sin() + o * (0.5 * (2.0 * v).sin() + 0.33 * (3.0 * v).sin() + 0.2 * (5.0 * v).sin()) }
                Sort::Klang(h) => [(1.0, 1.0, 1.0), (2.76, 0.45, 0.6), (5.4, 0.22, 0.35), (8.9, 0.1, 0.2)].iter().map(|(m, s, d)| (t * h * m * TAU).sin() * s * (-t / (x.d * d)).exp()).sum(),
                Sort::Gnister(n) => { if (b.n() + 1.0) * 0.5 < n / HZ { kvar = 1.0; } kvar *= 0.86; kvar * b.n() * 1.6 }
            };
        }
    }
    let m = ut.iter().fold(0.0f32, |a, b| a.max(b.abs())).max(1.0);
    let n = ut.len(); for (i, v) in ut.iter_mut().enumerate() { *v = (*v / m * 0.9).tanh() * ((n - i) as f32 / 200.0).min(1.0); }
    ut
}

// ---- Musik ----
/// One piece: scale, chords, pulse and which voices are heard. The music should breathe: long arcs, plenty of air.
struct Stycke { grund: f32, skala: [i32; 7], ackord: &'static [i32], slag: f32, plock: f32, flojt: f32, matta: f32, trumma: u8, bas: f32, fro: u32, takter: usize }
const DORISK: [i32; 7] = [0, 2, 3, 5, 7, 9, 10]; const LYDISK: [i32; 7] = [0, 2, 4, 6, 7, 9, 11]; const JONISK: [i32; 7] = [0, 2, 4, 5, 7, 9, 11]; const EOLISK: [i32; 7] = [0, 2, 3, 5, 7, 8, 10]; const FRYGISK: [i32; 7] = [0, 1, 3, 5, 7, 8, 10];
fn stycke(n: i32) -> Stycke {
    let s = |grund, skala, ackord, slag, plock, flojt, matta, trumma, bas, fro| Stycke { grund, skala, ackord, slag, plock, flojt, matta, trumma, bas, fro, takter: 16 };
    match n {
        0 => s(146.8, DORISK, &[0, 0, 3, 0, 6, 3, 4, 0], 0.62, 0.75, 0.35, 0.5, 1, 0.7, 11),     // Askheden: varm, tung
        1 => s(174.6, JONISK, &[0, 4, 5, 3, 0, 2, 3, 4], 0.54, 0.95, 0.5, 0.55, 0, 0.4, 23),      // Merrowen: waves of plucking
        2 => s(164.8, EOLISK, &[0, 5, 2, 6, 0, 3, 5, 4], 0.78, 0.4, 0.75, 0.8, 0, 0.35, 31),      // Skeld: white and alone
        3 => s(155.6, LYDISK, &[0, 1, 0, 4, 5, 1, 4, 0], 0.46, 0.85, 0.45, 0.45, 2, 0.6, 43),     // Tavara: restless
        4 => s(196.0, JONISK, &[0, 3, 0, 4, 5, 3, 1, 4], 0.6, 0.7, 0.6, 0.55, 0, 0.45, 57),       // The Common and Leth
        5 => s(220.0, LYDISK, &[0, 1, 0, 1, 5, 1, 4, 0], 0.8, 0.45, 0.7, 0.85, 0, 0.2, 61),       // Himlen
        6 => s(110.0, FRYGISK, &[0, 0, 1, 0, 0, 5, 1, 0], 0.95, 0.25, 0.4, 1.0, 0, 0.8, 73),      // Underlandet
        7 => s(146.8, EOLISK, &[0, 0, 5, 6, 0, 3, 5, 4], 0.36, 0.7, 0.0, 0.4, 3, 1.0, 83),        // Strid
        8 => s(123.5, FRYGISK, &[0, 1, 0, 5, 0, 1, 6, 4], 0.33, 0.6, 0.35, 0.6, 4, 1.0, 97),      // Kolosser
        9 => s(138.6, DORISK, &[0, 0, 3, 3, 5, 4, 0, 0], 0.7, 0.5, 0.25, 0.6, 1, 0.5, 101),       // Dungeons
        _ => s(174.6, JONISK, &[0, 4, 5, 3, 0, 4, 3, 0], 0.72, 0.8, 0.8, 0.8, 0, 0.5, 113),       // The menu and the exhalation
    }
}
#[cfg(test)] const MUSIK: i32 = 11;
pub fn musik(nr: i32) -> Vec<[f32; 2]> {
    let s = stycke(nr); let takt = s.slag * 4.0; let langd = (takt * s.takter as f32 * HZ) as usize;
    let mut ut = vec![[0.0f32; 2]; langd]; let mut b = Brus(s.fro * 7919);
    let hz = |steg: i32| { let o = steg.div_euclid(7); s.grund * 2f32.powf((s.skala[steg.rem_euclid(7) as usize] + o * 12) as f32 / 12.0) };
    // Everything that rings past the end goes on at the beginning: the loop has no seam.
    let mut lagg = |t0: f32, dur: f32, pan: f32, f: &mut dyn FnMut(f32) -> f32| { let i0 = (t0 * HZ) as usize; for k in 0..(dur * HZ) as usize { let v = f(k as f32 / HZ); let u = &mut ut[(i0 + k) % langd]; u[0] += v * (1.0 - pan).min(1.0); u[1] += v * (1.0 + pan).min(1.0); } };
    for t in 0..s.takter {
        let ack = s.ackord[t % s.ackord.len()]; let t0 = t as f32 * takt;
        // The bed: slow, slightly detuned voices that breathe in and out
        if s.matta > 0.0 { for (j, st) in [0, 2, 4, 7].iter().enumerate() { let f = hz(ack + st) * if j == 3 { 1.0 } else { 0.5 }; let d = takt * 1.6; for (dt, pan) in [(0.997, -0.5), (1.003, 0.5)] { let mut lp = 0.0; lagg(t0, d, pan, &mut |t| { let e = (t / d * std::f32::consts::PI).sin().powi(2); let v = (t * f * dt) .fract() * 2.0 - 1.0; lp += (v - lp) * (0.03 + 0.05 * e); lp * e * 0.11 * s.matta }); } } }
        if s.bas > 0.0 { let f = hz(ack) * 0.25 * if s.grund > 160.0 { 1.0 } else { 2.0 }; let n = if s.trumma >= 3 { 8 } else { 2 }; for k in 0..n { let d = takt / n as f32; lagg(t0 + k as f32 * d, d * 1.1, 0.0, &mut |t| (t * f * TAU).sin() * (1.0 + 0.3 * (t * f * 2.0 * TAU).sin()) * env(t, 0.01, d * 0.5) * 0.2 * s.bas); } }
        // Plucked string (Karplus–Strong)
        let mon = [0, 4, 7, 9, 11, 9, 7, 4];
        for k in 0..8 { let r = (b.n() + 1.0) * 0.5; if r > s.plock { continue; } let f = hz(ack + mon[(k + t % 3) % 8] - if k == 0 { 7 } else { 0 }); let n = (HZ / f) as usize; let mut buf: Vec<f32> = (0..n).map(|_| b.n()).collect(); for i in 1..n { buf[i] = buf[i] * 0.45 + buf[i - 1] * 0.55; } let mut i = 0; let styrka = 0.17 * if k % 4 == 0 { 1.15 } else { 0.8 + 0.2 * r }; lagg(t0 + k as f32 * takt / 8.0 + r * 0.012, 2.4, (k as f32 / 7.0 - 0.5) * 0.9, &mut |t| { let j = (i + 1) % n; let v = buf[i]; buf[i] = (buf[i] + buf[j]) * 0.4985; i = j; v * styrka * (1.0 - t / 2.4) }); }
        // The flute answers only sometimes, and never two bars in a row without a breath
        if s.flojt > 0.0 && t % 4 != 3 && (b.n() + 1.0) * 0.5 < s.flojt { let mut t1 = t0 + if t % 2 == 0 { 0.0 } else { s.slag }; let mut st = ack + 7 + [0, 2, 4][((b.n() + 1.0) * 1.49) as usize % 3]; for k in 0..3 + (t % 2) { let d = s.slag * [1.5, 0.5, 1.0, 1.0][(k + t) % 4]; let f = hz(st); let mut h = Filter::default(); let mut q = Brus(s.fro + t as u32 * 31 + k as u32); lagg(t1, d * 1.15, 0.15, &mut |t| { let e = (t / 0.07).min(1.0) * ((d * 1.15 - t) / 0.12).clamp(0.0, 1.0); let vib = (t * 5.2 * TAU).sin() * 0.05 * (t / 0.3).min(1.0); let v = t * f * TAU + vib * 6.0 * 0.5; (v.sin() + 0.22 * (2.0 * v).sin() + 0.06 * (3.0 * v).sin() + h.steg(q.n(), f * 2.0, 0.3).1 * 0.12) * e * 0.13 }); t1 += d; st += [1, -1, 2, -2, -1][((b.n() + 1.0) * 2.49) as usize % 5]; } }
        // Drums: skin and wood
        let slagverk: &[(f32, u8)] = match s.trumma { 1 => &[(0.0, 0), (2.5, 1)], 2 => &[(0.0, 0), (1.5, 1), (2.0, 0), (3.0, 1), (3.5, 1)], 3 => &[(0.0, 0), (0.5, 1), (1.0, 1), (1.5, 0), (2.0, 0), (2.5, 1), (3.0, 0), (3.25, 1), (3.5, 1)], 4 => &[(0.0, 2), (0.75, 0), (1.5, 0), (2.0, 2), (2.5, 1), (3.0, 0), (3.5, 0), (3.75, 1)], _ => &[] };
        for &(sl, v) in slagverk { let (f0, f1, d, st) = [(120.0, 52.0, 0.16, 0.42), (330.0, 210.0, 0.05, 0.16), (80.0, 34.0, 0.4, 0.62)][v as usize]; let mut fas = 0.0; let mut h = Filter::default(); let mut q = Brus(sl.to_bits() + 3); lagg(t0 + sl * s.slag, d * 4.0, if v == 1 { 0.3 } else { 0.0 }, &mut |t| { fas += (f1 + (f0 - f1) * (-t / 0.03).exp()) / HZ; ((fas * TAU).sin() + h.steg(q.n(), 900.0, 0.8).1 * 0.35 * (-t / 0.02).exp()) * env(t, 0.002, d) * st }); }
    }
    // Room: a few echoes that cross between the sides
    for (d, g) in [(0.093, 0.26), (0.171, 0.2), (0.297, 0.15), (0.443, 0.1)] { let n = (d * HZ) as usize; let k = ut.clone(); for i in 0..langd { let v = k[(i + langd - n) % langd]; ut[i][0] += v[1] * g; ut[i][1] += v[0] * g; } }
    let m = ut.iter().map(|v| v[0].abs().max(v[1].abs())).fold(0.0f32, f32::max).max(0.01);
    for v in &mut ut { for x in v { *x = *x / m * 0.8; } }
    ut
}
/// The wind: a loop without a seam, filtered in gusts.
fn vind() -> Vec<f32> {
    let n = (8.0 * HZ) as usize; let o = HZ as usize; let mut b = Brus(5); let (mut f, mut g) = (Filter::default(), Filter::default());
    let v: Vec<f32> = (0..n + o).map(|i| { let t = i as f32 / HZ; let c = 420.0 + 240.0 * (t * TAU / 8.0).sin() + 120.0 * (t * TAU / 8.0 * 3.0).sin(); let x = b.n(); f.steg(x, c, 0.35).1 * 0.5 + g.steg(x, 150.0, 0.6).0 * 0.5 }).collect();
    (0..n).map(|i| if i < o { let k = i as f32 / o as f32; v[i] * k.sqrt() + v[n + i] * (1.0 - k).sqrt() } else { v[i] }).map(|x| (x * 0.8).tanh()).collect()
}
fn pcm(v: impl Iterator<Item = f32>) -> PackedByteArray { let b: Vec<u8> = v.flat_map(|x| ((x.clamp(-1.0, 1.0) * 32000.0) as i16).to_le_bytes()).collect(); PackedByteArray::from(b.as_slice()) }

#[derive(GodotClass)]
#[class(init, base = RefCounted)]
pub struct Ljudverk { gors: std::collections::HashMap<i32, Option<std::thread::JoinHandle<Vec<[f32; 2]>>>> }
// Short visits to the survey may end while the first audio task is running.
// Finish it before the native extension is unloaded.
impl Drop for Ljudverk {
    fn drop(&mut self) {
        for worker in self.gors.values_mut().filter_map(Option::take) {
            let _ = worker.join();
        }
    }
}

#[godot_api]
impl Ljudverk {
    #[func] fn namn() -> VarArray { NAMN.iter().chain(&life::NAMES).chain(&life::MOBS).map(|n| n.to_variant()).collect() }
    /// Mono, 16 bitar, 32 kHz.
    #[func] fn ljud(namn: GString) -> PackedByteArray { pcm(synt(&recept(&namn.to_string())).into_iter()) }
    #[func] fn vind() -> PackedByteArray { pcm(vind().into_iter()) }
    #[func] fn crowd() -> PackedByteArray { pcm(life::crowd().into_iter()) }
    #[func] fn river(kind: i32) -> PackedByteArray { pcm(river::ambience(kind).into_iter()) }
    /// Stereo, 16 bits, 32 kHz, seamless loop.
    /// Done in its own thread. Answers empty until the piece is ready.
    #[func] fn musik(&mut self, nr: i32) -> PackedByteArray {
        let t = self.gors.entry(nr).or_insert_with(|| Some(std::thread::spawn(move || musik(nr))));
        if t.as_ref().is_some_and(|t| t.is_finished()) { t.take().unwrap().join().map_or(PackedByteArray::new(), |v| pcm(v.into_iter().flatten())) } else { PackedByteArray::new() }
    }
}
#[cfg(test)]
mod test {
    use super::*;
    /// Each raid leader gathers and strikes in a way of its own, and has a voice.
    #[test]
    fn every_leader_attack_has_its_own_motion_and_voice() {
        use karna::data::Sort as Kind;
        let shader = include_str!("../../spel/skuggor/figur.gdshader");
        let rows = |table: &str| -> Vec<String> {
            let body = shader.split(&format!("const vec4 {table}[15] = {{")).nth(1).unwrap().split("};").next().unwrap();
            body.split("vec4(").skip(1).map(|r| r.split(')').next().unwrap().to_string()).collect()
        };
        let tables = ["GATHER_ARMS", "GATHER_BODY", "STRIKE_ARMS", "STRIKE_BODY"].map(rows);
        assert!(tables.iter().all(|t| t.len() == 15));
        let mut seen = std::collections::HashSet::new();
        for (b, kind) in [Kind::Slaggfadern, Kind::Gnistmodern, Kind::Isfadern, Kind::Glodfodd, Kind::Urandan].into_iter().enumerate() {
            assert!(kind.boss() && kind as usize - Kind::Slaggfadern as usize == b);
            let attacks = kind.def().attacker.len();
            assert!(attacks <= 3, "{kind:?} needs more rows in the shader");
            for a in 0..attacks {
                assert_ne!(tables[0][b * 3 + a], "0.0", "{kind:?} {a} stands still");
                assert!(seen.insert((tables[0][b * 3 + a].clone(), tables[2][b * 3 + a].clone())), "{kind:?} {a} borrows a motion");
            }
            assert!(NAMN.contains(&LEADERS[b]) && !recept(LEADERS[b]).is_empty());
        }
    }
    #[test]
    fn alla_ljud_hors_och_skaver_inte() {
        for n in NAMN.into_iter().chain(life::NAMES).chain(life::MOBS) { let v = synt(&recept(n)); assert!(v.iter().all(|x| x.is_finite()), "{n} has invalid values"); let m = v.iter().fold(0.0f32, |a, b| a.max(b.abs())); assert!(m > 0.1 && m <= 1.0, "{n}: {m}"); assert!(v.last().unwrap().abs() < 0.02, "{n} is clipped"); }
        for i in 0..MUSIK { let v = musik(i); let m = v.iter().map(|x| x[0].abs()).fold(0.0f32, f32::max); assert!(m > 0.2 && m <= 1.0 && v.iter().all(|x| x[0].is_finite()), "musik {i}: {m}"); let hopp = (v[0][0] - v[v.len() - 1][0]).abs(); assert!(hopp < 0.25, "skarv i musik {i}: {hopp}"); }
    }
}
