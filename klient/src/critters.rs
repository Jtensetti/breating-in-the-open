//! Ambient wildlife. The species of `fauna` have no server body: they carry
//! nothing, block nothing and hurt nobody, so they need no network traffic.
//!
//! Each 64 metre cell of the world owns its animals. Species, number and
//! paths follow from the cell and the ground in it, and every position is a
//! function of the shared world clock. Two travellers watching one meadow see
//! the same hare in the same place, and leaving and returning cannot double a
//! herd (B-06). Only the step aside for a nearby traveller is local.
use crate::fauna::Wild;
use crate::ljud::life as voice;
use karna::kemi::Mark;
use karna::varld::towns::people::DAY;
use karna::varld::{self, LOCAL_HALF, Objekt, Varld, ar_under, expanse, o_yta, towns};
use karna::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::f32::consts::{PI, TAU};

const SIDE: f32 = 64.;

#[derive(Clone, Copy, PartialEq)]
enum Motion {
    /// Strolls between resting places. The flag marks hoofed gaits.
    Walk { hoof: bool },
    /// Walks, and takes to the air when someone comes close.
    Perch,
    Flutter { height: f32 },
    Soar { height: f32, radius: f32 },
    Swim { depth: f32, bend: bool },
    /// Tied to a branch.
    Hang,
}
struct Life {
    motion: Motion,
    herd: (u32, u32),
    /// Metres per second when calm and when moving away.
    pace: (f32, f32),
    roam: f32,
    size: (f32, f32),
    /// Metres it keeps to a traveller standing still.
    space: f32,
    /// How far off it is drawn, in metres.
    reach: f32,
}
fn life(w: Wild) -> Life {
    use Motion::*;
    use Wild::*;
    let l = |motion, herd, pace, roam, size, space, reach| Life { motion, herd, pace, roam, size, space, reach };
    let walk = Walk { hoof: false };
    let hoof = Walk { hoof: true };
    match w {
        Whifflet => l(Flutter { height: 1.7 }, (3, 7), (0.8, 3.), 7., (0.34, 0.5), 1.6, 90.),
        Vaskyr => l(Soar { height: 46., radius: 58. }, (1, 3), (9., 9.), 0., (0.9, 1.2), 0., 400.),
        CradleRay => l(Soar { height: 24., radius: 85. }, (1, 3), (5., 5.), 0., (1., 1.4), 0., 400.),
        Wickmoth => l(Flutter { height: 1.2 }, (4, 9), (0.7, 2.), 3.5, (0.22, 0.34), 0.7, 55.),
        Mosswick => l(walk, (1, 3), (0.35, 1.1), 7., (0.85, 1.1), 0.9, 90.),
        Ferryback => l(Swim { depth: 0.55, bend: false }, (1, 2), (0.5, 0.9), 12., (0.75, 1.), 0., 150.),
        Drellak => l(walk, (1, 1), (0.6, 2.2), 11., (0.7, 0.9), 3.5, 130.),
        Snowmantle => l(walk, (1, 2), (0.7, 2.6), 14., (0.95, 1.15), 4.2, 170.),
        Duneskip => l(walk, (2, 5), (0.7, 3.2), 14., (0.6, 0.85), 2.2, 130.),
        Kitewife => l(Perch, (1, 3), (0.45, 4.5), 7., (0.9, 1.15), 2.4, 90.),
        Thimblejay => l(Perch, (1, 3), (0.35, 4.), 5., (1.0, 1.25), 1.9, 55.),
        Hailspinner => l(walk, (1, 1), (0.35, 1.3), 5., (0.85, 1.1), 1.8, 90.),
        Potherpot => l(walk, (1, 3), (0.5, 1.7), 8., (0.9, 1.15), 1.7, 110.),
        Snuffleback => l(walk, (2, 4), (0.6, 2.6), 11., (0.85, 1.1), 2.1, 130.),
        KilnHare => l(walk, (1, 3), (0.8, 5.), 11., (0.95, 1.2), 3.2, 75.),
        CressetEel => l(Swim { depth: 0.6, bend: true }, (1, 2), (0.8, 1.6), 8., (0.7, 1.), 0., 90.),
        Tatterwing => l(Perch, (2, 4), (0.5, 5.5), 8., (0.9, 1.1), 3.4, 120.),
        GallowsBeetle => l(Hang, (1, 1), (0., 0.), 0., (0.9, 1.1), 0., 60.),
        Glimmergill => l(Swim { depth: 0.4, bend: true }, (6, 12), (0.6, 1.8), 4.5, (0.9, 1.3), 0., 45.),
        Mournscale => l(Swim { depth: 0.75, bend: true }, (1, 1), (1.7, 1.7), 26., (0.9, 1.1), 0., 320.),
        Grumple => l(walk, (1, 2), (0.45, 1.8), 8., (0.95, 1.15), 1.6, 100.),
        Hushling => l(walk, (1, 1), (0.6, 3.2), 11., (0.95, 1.2), 3.6, 100.),
        Lacefin => l(Swim { depth: 0.8, bend: true }, (3, 6), (0.4, 1.4), 4., (0.9, 1.2), 0., 45.),
        CragElk => l(hoof, (2, 5), (0.9, 5.), 18., (0.88, 1.08), 4.6, 220.),
        Rimehart => l(hoof, (1, 3), (0.9, 6.5), 20., (0.9, 1.08), 6., 220.),
        Spindlefox => l(walk, (1, 2), (1.1, 5.5), 15., (0.95, 1.15), 3.4, 90.),
        ChimeOx => l(hoof, (2, 5), (0.7, 2.8), 13., (0.9, 1.1), 2.6, 220.),
        Sleepglass => l(walk, (1, 3), (0.004, 0.004), 0.7, (0.8, 1.2), 0., 35.),
        Petticoat => l(Perch, (2, 6), (0.5, 3.2), 5., (0.95, 1.15), 1.5, 80.),
        Gallopenny => l(hoof, (3, 7), (0.95, 6.5), 19., (0.9, 1.08), 3.2, 220.),
        Giltjack => l(walk, (1, 3), (0.8, 4.2), 9., (0.9, 1.15), 2.4, 90.),
        Thrummaw => l(walk, (1, 1), (0.55, 1.), 13., (0.85, 1.), 0., 200.),
        Pilgrim => l(walk, (1, 1), (1.1, 1.1), 0., (1., 1.), 0., 1800.),
        BlacktideCourser => l(hoof, (1, 1), (1.4, 9.), 26., (0.95, 1.05), 11., 280.),
        VeilCricket => l(walk, (2, 6), (0.25, 1.3), 2.6, (1., 1.5), 1.1, 40.),
        Knellworm => l(Swim { depth: 0., bend: true }, (1, 1), (0.35, 0.35), 5., (0.6, 0.85), 0., 100.),
        UmbrellaCrab => l(walk, (1, 4), (0.3, 1.1), 5., (0.75, 1.1), 1.1, 90.),
        Latchwing => l(Flutter { height: 3.4 }, (5, 10), (1.8, 3.2), 7., (0.8, 1.1), 1.8, 90.),
        PaleSurveyor => l(walk, (1, 1), (0.5, 1.4), 15., (0.9, 1.05), 2.8, 120.),
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
pub enum Layer {
    Ground,
    Sky,
    Deep,
}
fn layer(p: Vec3) -> Layer {
    if ar_under(p.y) {
        Layer::Deep
    } else if p.y > 150. {
        Layer::Sky
    } else {
        Layer::Ground
    }
}

/// What an animal finds where it lives. The climate is in order of frost,
/// dry salt, soot and damp, with the mild Common as the rest.
struct Site {
    layer: Layer,
    land: [f32; 5],
    mark: Mark,
    /// Depth of still or running water over the bed.
    water: Option<f32>,
    steep: bool,
}
pub fn climate(q: Vec2) -> [f32; 5] {
    let [frost, salt, soot, damp] = if q.abs().max_element() > LOCAL_HALF {
        expanse::reach::climate(q).to_array()
    } else {
        let [kharoven, merrowen, skeld, _] = varld::pragel(q);
        [skeld, 0., kharoven, merrowen]
    };
    [frost, salt, soot, damp, (1. - frost - salt - soot - damp).max(0.)]
}

/// Who hunts whom. The hunted keep clear of these, and hunters live only
/// where their prey does, in no greater numbers.
fn prey(w: Wild) -> &'static [Wild] {
    use Wild::*;
    match w {
        Spindlefox => &[Hushling, Hailspinner, Sleepglass, Petticoat],
        CressetEel => &[Glimmergill],
        Mournscale => &[Glimmergill, Lacefin],
        _ => &[],
    }
}
/// Out after dark and asleep at noon.
fn nocturnal(w: Wild) -> bool {
    matches!(w, Wild::Hushling | Wild::Spindlefox)
}
fn liking(w: Wild, s: &Site) -> f32 {
    use Wild::*;
    let base = habitat(w, s);
    let food = match w {
        // Grazers find little on bare rock, sand and snow.
        CragElk | Rimehart | ChimeOx | Gallopenny | Grumple | Snuffleback | KilnHare
            if !matches!(s.mark, Mark::Gras | Mark::Ljung | Mark::Moss | Mark::Jord | Mark::Torv) => 0.35,
        _ if base > 0. && !prey(w).is_empty() => (prey(w).iter().map(|&p| habitat(p, s)).sum::<f32>() / base).min(1.),
        _ => 1.,
    };
    base * food
}

/// Chance weights. Zero means the animal has no business there.
fn habitat(w: Wild, s: &Site) -> f32 {
    use Mark::*;
    use Wild::*;
    let [frost, salt, soot, damp, mild] = s.land;
    let dry = s.water.is_none();
    let deep = s.water.unwrap_or(0.);
    let grown = matches!(s.mark, Gras | Ljung | Moss | Jord | Torv);
    match s.layer {
        Layer::Deep => match w {
            VeilCricket if dry => 1.2,
            UmbrellaCrab if dry => 0.7,
            Latchwing => 0.5,
            Knellworm if dry => 0.25,
            PaleSurveyor if dry && !s.steep => 0.10,
            Thrummaw if dry && !s.steep => 0.07,
            BlacktideCourser if dry && !s.steep => 0.02,
            Lacefin if deep > 1.6 => 0.7,
            Glimmergill if deep > 1. => 1.2,
            _ => 0.,
        },
        Layer::Sky => match w {
            Whifflet => 1.2,
            Kitewife => 0.7,
            Thimblejay => 0.35,
            Wickmoth => 0.6,
            Hailspinner => 0.18,
            Petticoat if grown => 0.25,
            _ => 0.,
        },
        Layer::Ground if !dry => match w {
            Glimmergill if deep > 1. => 0.5 + damp,
            Lacefin if deep > 1.6 => 0.3 + 0.5 * damp,
            Ferryback if deep > 1.7 => 0.10 + 0.5 * damp,
            CressetEel if deep > 1.5 => 0.05 + soot,
            Mournscale if deep > 7. => 0.05 + 0.08 * damp,
            _ => 0.,
        },
        Layer::Ground => match w {
            Whifflet if grown => 0.35 * mild + 0.12 * frost,
            Wickmoth if grown => 0.4 * soot + 0.3 * mild + 0.4 * damp,
            Mosswick if grown => 1.0 * damp + 0.15 * mild,
            Grumple if grown => 0.9 * damp + 0.3 * mild,
            Hushling => 0.35 * damp + 0.10 * frost,
            Potherpot => 1.0 * soot,
            Snuffleback if !s.steep => 0.9 * soot,
            KilnHare => 0.8 * soot,
            Tatterwing => 0.5 * soot + 0.30 * salt,
            Snowmantle if !s.steep => 0.35 * frost,
            CragElk => 0.9 * frost,
            Rimehart if !s.steep => 0.6 * frost,
            Spindlefox => 0.8 * frost,
            ChimeOx if !s.steep => 0.7 * frost,
            Drellak if s.steep => 0.5 * frost,
            Sleepglass if matches!(s.mark, Sno | Sten) => 0.4 * frost,
            Hailspinner => 0.12 * frost,
            Duneskip if matches!(s.mark, Sand) => 1.4 * salt,
            Giltjack => 0.7 * mild + 0.6 * salt,
            Gallopenny if !s.steep => 1.1 * mild * f32::from(grown) + 0.6 * salt,
            Petticoat => 0.9 * mild * f32::from(grown) + 0.3 * salt + 0.35 * damp,
            Thimblejay => 0.25 * mild + 0.12 * (damp + soot + salt),
            _ => 0.,
        },
    }
}

pub struct Rng(u64);
impl Rng {
    fn new(l: Layer, x: i32, z: i32, salt: u32) -> Self {
        let mut r = Rng(((x as u32 as u64) << 32 | z as u32 as u64)
            ^ (l as u64 + 1).wrapping_mul(0x9e37_79b9_7f4a_7c15)
            ^ (salt as u64).wrapping_mul(0xd6e8_feb8_6659_fd93));
        r.next();
        r
    }
    pub fn seeded(seed: u64) -> Self {
        let mut r = Rng(seed.wrapping_mul(0x9e37_79b9_7f4a_7c15));
        r.next();
        r
    }
    pub fn next(&mut self) -> f32 {
        self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        ((z ^ (z >> 31)) >> 40) as f32 / 16_777_216.
    }
    pub fn span(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.next()
    }
}

/// Bare floor, without building the chunk and its objects.
pub fn floor(l: Layer, q: Vec2) -> Option<f32> {
    match l {
        Layer::Ground => Some(varld::surface_floor(q.x, q.y)),
        Layer::Deep => Some(varld::under_floor(q.x, q.y)),
        Layer::Sky => o_yta(q.x, q.y),
    }
}
/// The surface of any water above the floor.
pub fn water(l: Layer, q: Vec2, ground: f32) -> Option<f32> {
    let level = match l {
        Layer::Deep => varld::deep_water(vec3(q.x, ground, q.y))?,
        Layer::Ground if q.abs().max_element() > LOCAL_HALF => match expanse::reach::contact(q) {
            // Nothing lives in the lava, and nobody should think it does.
            Some(s) if s.lava => return Some(f32::MAX),
            Some(s) => s.level,
            None => 0.,
        },
        Layer::Ground => varld::rivers::sample(q).map_or(0., |s| s.level),
        Layer::Sky => {
            let p = vec3(q.x, ground, q.y);
            varld::spring_water(p).or_else(|| expanse::sky::water(p).map(|w| w.0))?
        }
    };
    (ground < level - 0.05).then_some(level)
}

/// A place on a walk and the moment the animal sets off from it.
#[derive(Clone, Copy)]
struct Stop {
    at: Vec3,
    leave: f32,
}
struct Critter {
    kind: Wild,
    motion: Motion,
    home: Vec3,
    size: f32,
    tone: f32,
    phase: f32,
    pace: f32,
    path: Vec<Stop>,
    cycle: f32,
    now: Option<Now>,
}
#[derive(Clone, Copy)]
struct Now {
    pos: Vec3,
    yaw: f32,
    stride: f32,
    swing: f32,
    air: f32,
    /// Lying down, from 0 to 1.
    lie: f32,
}

impl Critter {
    /// Seconds this animal has been up and about, and whether it is now. Its
    /// walk stands still while it sleeps, so it lies down where it was.
    fn awake(&self, t: f64) -> (f64, bool) {
        const UP: f64 = 0.52;
        let rise = if nocturnal(self.kind) { 0.75 } else { 0.24 } + self.phase as f64 * 0.006;
        let days = t / DAY + 0.36 - rise;
        let hour = days.rem_euclid(1.);
        ((days.floor() * UP + hour.min(UP)) * DAY, hour < UP)
    }
    /// Where the clock puts it, and the way it faces.
    fn place(&self, t: f64) -> (Vec3, f32) {
        let turn = |period: f32| (t.rem_euclid(period as f64) as f32) / period * TAU;
        match self.motion {
            Motion::Walk { .. } | Motion::Perch => {
                if self.path.len() < 2 {
                    return (self.home, self.phase);
                }
                let c = ((t + self.phase as f64 * 37.).rem_euclid(self.cycle as f64)) as f32;
                let i = self.path.iter().rposition(|s| s.leave <= c).unwrap_or(0);
                let (a, b) = (self.path[i], self.path[(i + 1) % self.path.len()]);
                let far = b.at - a.at;
                let way = ((c - a.leave) * self.pace / far.length().max(0.1)).clamp(0., 1.);
                // Ease in and out so that no animal starts at full speed.
                let way = way * way * (3. - 2. * way);
                (a.at + far * way, far.x.atan2(far.z))
            }
            Motion::Flutter { height } => {
                let r = 1.2 + self.pace * 1.4;
                let a = turn((TAU * r / self.pace).clamp(4., 40.)) + self.phase;
                let b = turn(23. + self.phase) + self.phase * 3.;
                let q = vec3(a.sin() * r, height * (0.75 + 0.35 * b.sin()), (a * 2.).sin() * r * 0.6);
                let v = vec2(a.cos() * r, (a * 2.).cos() * r * 1.2);
                (self.home + q, v.x.atan2(v.y))
            }
            Motion::Soar { height, radius } => {
                let r = radius * (0.7 + 0.12 * self.phase);
                let a = turn(TAU * r / self.pace) + self.phase;
                let rise = 5. * (turn(41.) + self.phase).sin();
                (self.home + vec3(a.sin() * r, height + rise, a.cos() * r), a + PI * 0.5)
            }
            Motion::Swim { .. } => {
                let r = self.cycle;
                let a = turn((TAU * r / self.pace).max(3.)) + self.phase;
                (self.home + vec3(a.sin() * r, 0., a.cos() * r), a + PI * 0.5)
            }
            Motion::Hang => (self.home, self.phase),
        }
    }
}

type Cell = (Layer, i32, i32);
#[derive(Default)]
pub struct Herds {
    /// Kind and place of every animal drawn last frame, for tests and photos.
    pub seen: Vec<(Wild, Vec3)>,
    /// Voices raised this frame: name, place and loudness.
    pub calls: Vec<(&'static str, Vec3, f32)>,
    cells: HashMap<Cell, Vec<Critter>>,
    eye: Vec3,
    speed: f32,
    /// Hunters drawn last frame.
    hunters: Vec<(Wild, Vec3)>,
    /// Where creatures fell, and until when it draws the Tatterwings.
    carrion: Vec<(Vec3, f64)>,
}
/// One instance for the renderer: mesh key, place, facing, scale, tint, pose.
pub struct Shown {
    pub key: u32,
    pub pos: Vec3,
    pub yaw: f32,
    pub size: f32,
    pub tint: [f32; 4],
    pub pose: [f32; 4],
}

/// Every eligible species at a site and the sum of their weights.
fn choose(site: &Site, roll: f32) -> Option<Wild> {
    let total: f32 = Wild::ALL.iter().map(|&w| liking(w, site)).sum();
    let mut left = roll * total;
    Wild::ALL.iter().copied().find(|&w| {
        let p = liking(w, site);
        left -= p;
        p > 0. && left <= 0.
    })
}

fn survey(world: &Varld, l: Layer, q: Vec2) -> Option<(Site, f32)> {
    let ground = floor(l, q)?;
    let around = [Vec2::X, Vec2::Y].map(|d| floor(l, q + d * 2.).unwrap_or(ground) - ground);
    let steep = around[0].hypot(around[1]) > 1.1;
    let level = water(l, q, ground);
    if level == Some(f32::MAX) {
        return None;
    }
    // Only material, never objects: `mark` would build the whole chunk.
    let mark = match l {
        Layer::Ground => {
            let ny = 1. / (1. + (around[0] * 0.5).powi(2) + (around[1] * 0.5).powi(2)).sqrt();
            varld::mark_typ(q.x, q.y, ground, ny)
        }
        Layer::Deep => Mark::Sten,
        Layer::Sky => Mark::Gras,
    };
    let _ = world;
    let site = Site { layer: l, land: climate(q), mark, water: level.map(|w| w - ground), steep };
    Some((site, level.unwrap_or(ground)))
}

impl Herds {
    fn fill(world: &Varld, (l, cx, cz): Cell) -> Vec<Critter> {
        let mut out = Vec::new();
        let corner = vec2(cx as f32, cz as f32) * SIDE;
        for slot in 0..4u32 {
            let mut r = Rng::new(l, cx, cz, slot);
            let q = corner + vec2(r.next(), r.next()) * SIDE;
            if r.next() > [0.46, 0.34, 0.26, 0.15][slot as usize] {
                continue;
            }
            let Some((site, top)) = survey(world, l, q) else { continue };
            let Some(kind) = choose(&site, r.next()) else { continue };
            let life = life(kind);
            let home = vec3(q.x, top, q.y);
            let airborne = matches!(life.motion, Motion::Flutter { .. });
            if site.water.is_none() && towns::reserved(home, if airborne { 0.5 } else { 2.5 + kind.leg() }) {
                continue;
            }
            Self::herd(world, l, kind, &life, home, &mut r, &mut out);
        }
        // Large flyers cross many cells, so only every few cells own one.
        let mut r = Rng::new(l, cx, cz, 9);
        let c = corner + Vec2::splat(SIDE * 0.5);
        let soaring = match l {
            Layer::Deep => None,
            Layer::Sky => (r.next() < 0.05).then_some(if r.next() < 0.6 { Wild::CradleRay } else { Wild::Vaskyr }),
            Layer::Ground => (r.next() < 0.018).then_some(Wild::Vaskyr),
        };
        if let Some(kind) = soaring {
            let y = floor(l, c).unwrap_or_else(|| r.span(270., 350.)).max(0.);
            Self::herd(world, l, kind, &life(kind), vec3(c.x, y, c.y), &mut r, &mut out);
        }
        // Gallows beetles pick a real branch.
        if l == Layer::Ground && climate(c)[2] > 0.3 {
            world.objekt_nara(vec3(c.x, 0., c.y), SIDE * 0.49, |o| {
                if matches!(o.sort, Objekt::Dod | Objekt::Lov) && o.id % 7 == 0 && out.len() < 30 {
                    let life = life(Wild::GallowsBeetle);
                    let side = vec3(o.rot.sin(), 0., o.rot.cos()) * 0.9 * o.s;
                    out.push(Critter {
                        kind: Wild::GallowsBeetle,
                        motion: Motion::Hang,
                        home: o.pos + side + Vec3::Y * 3.1 * o.s,
                        size: life.size.0,
                        tone: 0.5,
                        phase: o.rot,
                        pace: 0.,
                        path: vec![],
                        cycle: 1.,
                        now: None,
                    });
                }
            });
        }
        out
    }

    fn herd(world: &Varld, l: Layer, kind: Wild, life: &Life, home: Vec3, r: &mut Rng, out: &mut Vec<Critter>) {
        let (lo, hi) = life.herd;
        let n = lo + (r.next() * (hi - lo + 1) as f32) as u32;
        for _ in 0..n.min(hi) {
            let mut c = Critter {
                kind,
                motion: life.motion,
                home,
                size: r.span(life.size.0, life.size.1),
                tone: r.next(),
                phase: r.next() * TAU,
                pace: life.pace.0 * r.span(0.8, 1.2),
                path: vec![],
                cycle: 1.,
                now: None,
            };
            let settled = match life.motion {
                Motion::Walk { .. } | Motion::Perch => c.wander(world, l, life.roam, r),
                Motion::Swim { depth, bend } if kind != Wild::Knellworm => c.pool(l, life.roam, depth, bend, r),
                Motion::Swim { .. } => {
                    c.cycle = 1.4 * c.size + life.roam * 0.3;
                    true
                }
                _ => {
                    c.home += vec3(r.span(-1., 1.), 0., r.span(-1., 1.)) * life.roam;
                    true
                }
            };
            if settled {
                out.push(c);
            }
        }
    }

    pub fn fell(&mut self, p: Vec3, t: f64) {
        self.carrion.push((p, t + 150.));
    }

    /// Advance and list what is in view. `calm` holds all but slow drift
    /// still for travellers who asked for less motion.
    #[allow(clippy::too_many_arguments)]
    pub fn step(&mut self, world: &Varld, t: f64, eye: Vec3, me: Option<Vec3>, dt: f32, quality: i32, calm: bool, out: &mut Vec<Shown>) {
        let l = layer(eye);
        let ring = [1, 2, 3][quality.clamp(0, 2) as usize];
        let (cx, cz) = ((eye.x / SIDE).floor() as i32, (eye.z / SIDE).floor() as i32);
        self.cells.retain(|k, _| k.0 == l && (k.1 - cx).abs() <= ring + 1 && (k.2 - cz).abs() <= ring + 1);
        // Nearest first, one cell per frame. Nothing pops in beside the path.
        let missing = (-ring..=ring)
            .flat_map(|z| (-ring..=ring).map(move |x| (l, cx + x, cz + z)))
            .filter(|k| !self.cells.contains_key(k))
            .min_by_key(|k| (k.1 - cx).pow(2) + (k.2 - cz).pow(2));
        if let Some(k) = missing {
            self.cells.insert(k, Self::fill(world, k));
        }
        let walked = eye.distance(self.eye) / dt.max(0.001);
        self.eye = eye;
        let pace = if walked < 40. { walked } else { 0. };
        self.speed += (pace - self.speed) * (1. - (-dt * 5.).exp());
        self.hunters.clear();
        self.hunters.extend(self.seen.iter().filter(|(w, _)| !prey(*w).is_empty()));
        self.carrion.retain(|(_, until)| (t..t + 600.).contains(until));
        self.seen.clear();
        self.calls.clear();
        let detail = [16., 26., 38.][quality.clamp(0, 2) as usize];
        let view = [0.55, 0.85, 1.][quality.clamp(0, 2) as usize];
        for c in self.cells.values_mut().flatten() {
            let life = life(c.kind);
            if c.home.distance(eye) > life.reach * view + life.roam + 90. {
                c.now = None;
                continue;
            }
            let ground = matches!(c.motion, Motion::Walk { .. } | Motion::Perch);
            let (up, awake) = if ground && l != Layer::Deep { c.awake(t) } else { (t, true) };
            let (mut goal, mut face) = c.place(up);
            // Ragged wings find the dead from a good way off.
            if c.kind == Wild::Tatterwing && awake {
                if let Some((p, _)) = self.carrion.iter().find(|(p, _)| p.distance(c.home) < 160.) {
                    let side = vec3(c.phase.sin(), 0., c.phase.cos());
                    let q = *p + side * (1.1 + c.tone);
                    if c.free(l, q.with_y(c.home.y)) {
                        (goal, face) = (q, (-side.x).atan2(-side.z));
                    }
                }
            }
            let d = goal.distance(eye);
            if d > life.reach * view {
                c.now = None;
                continue;
            }
            let near = d < 45.;
            // A slow, quiet approach lets anyone study any animal up close.
            let mut startled = 0.;
            let hunter = self.hunters.iter().filter(|(w, _)| prey(*w).contains(&c.kind)).map(|h| h.1)
                .min_by(|a, b| a.distance(goal).total_cmp(&b.distance(goal)));
            for me in me.into_iter().chain(hunter).filter(|_| life.space > 0. && near) {
                let away = (goal - me).with_y(0.);
                let keep = life.space * c.size.max(0.6) * 0.45 + life.space * 0.32 * self.speed.min(8.);
                let alarm = (1. - away.length() / keep.max(0.01)).clamp(0., 1.);
                startled = alarm.max(startled);
                if alarm > 0. {
                    let step = away.normalize_or(vec3(c.phase.sin(), 0., c.phase.cos())) * alarm * keep * 1.15;
                    if c.free(l, goal + step) {
                        goal += step;
                    }
                }
            }
            if ground && near && (l != Layer::Sky) {
                goal.y = world.hojd(goal.x, goal.z, l == Layer::Deep);
            }
            let mut n = c.now.unwrap_or(Now { pos: goal, yaw: face, stride: c.phase, swing: 0., air: 0., lie: f32::from(!awake) });
            if n.pos.distance(goal) > if c.motion == Motion::Perch { 200. } else { 12. } {
                n.pos = goal;
            }
            let fly = f32::from(c.motion == Motion::Perch && (startled > 0.05 || n.pos.distance(goal) > 1.2));
            n.air += (fly - n.air) * (1. - (-dt * 3.).exp());
            let before = n.pos;
            let limit = life.pace.1.max(life.pace.0) * 1.25 * dt;
            let want = (goal - n.pos) * (1. - (-dt * 7.).exp());
            n.pos += if ground { want.clamp_length_max(limit.max(0.0001)) } else { want };
            if ground {
                n.pos.y += (goal.y - n.pos.y) * (1. - (-dt * 14.).exp());
            }
            let moved = (n.pos - before).with_y(0.);
            let speed = moved.length() / dt.max(0.001);
            if ground && speed > 0.25 {
                face = moved.x.atan2(moved.z);
            } else if ground {
                face = n.yaw;
            }
            let turn = (face - n.yaw + PI).rem_euclid(TAU) - PI;
            n.yaw += turn * (1. - (-dt * 5.).exp());
            let leg = c.kind.leg() * c.size;
            n.stride = (n.stride + moved.length() * 3.4 / leg.max(0.05)).rem_euclid(TAU);
            let swing = (speed / (leg * 9.8).sqrt().max(0.2) * 1.15).min(1.6);
            n.swing += (swing - n.swing) * (1. - (-dt * 8.).exp());
            n.lie += (f32::from(!awake && startled == 0. && speed < 0.2) - n.lie) * (1. - (-dt * 1.4).exp());
            c.now = Some(n);
            // Startled and sleeping animals are quiet.
            if let Some(voice::Call(name, every, loud, far)) = voice::call(c.kind)
                && d < far && awake && startled == 0. && voice::beat(t, dt, c.phase, every * (0.8 + 0.5 * c.tone), false)
            {
                self.calls.push((name, n.pos + Vec3::Y * leg, loud));
            }
            // Legs folded under the body.
            let mut pos = n.pos - Vec3::Y * leg * 0.62 * n.lie;
            let mut pose = [n.stride, n.swing, 0., 0.];
            match c.motion {
                Motion::Walk { hoof } => {
                    if hoof {
                        pose[2] = 11.;
                    } else if matches!(c.kind, Wild::KilnHare | Wild::Spindlefox | Wild::Duneskip) {
                        pos.y += n.stride.sin().max(0.) * leg * 0.55 * n.swing.min(1.);
                    }
                }
                Motion::Perch => {
                    pos.y += n.air * (0.5 + leg) + n.air * 0.12 * (t as f32 * 3. + c.phase).sin();
                    if n.air > 0.2 {
                        pose[2] = 12.;
                    }
                }
                Motion::Flutter { .. } => pose = [c.phase, 0., 12., 0.],
                Motion::Soar { .. } => pose = [c.phase, 0., 14., 0.],
                Motion::Swim { .. } => pose = [c.phase, 0.6, 0., 0.],
                Motion::Hang => pose = [c.phase, 0., 0., 0.],
            }
            if calm {
                pose[1] = pose[1].min(0.5);
            }
            self.seen.push((c.kind, pos));
            out.push(Shown {
                key: c.kind.key(d < detail * c.size.max(1.) * if leg > 0.8 { 1.6 } else { 1. }),
                pos,
                yaw: n.yaw,
                size: c.size,
                tint: [1., 1., 1., c.tone],
                pose,
            });
        }
        if l == Layer::Ground {
            pilgrim(t, eye, out);
        }
    }
}

/// One Pilgrim walks one long route around the world, whoever is watching.
fn pilgrim(t: f64, eye: Vec3, out: &mut Vec<Shown>) {
    const ROUTE: f64 = 62_000.;
    let angle = (t * 1.1 / ROUTE).rem_euclid(std::f64::consts::TAU);
    let q = vec2((angle.sin() * ROUTE) as f32, (angle.cos() * ROUTE) as f32);
    if q.distance(vec2(eye.x, eye.z)) > life(Wild::Pilgrim).reach {
        return;
    }
    let y = varld::surface_floor(q.x, q.y).max(-6.);
    let stride = (t * 1.1 * 3.4 / Wild::Pilgrim.leg() as f64).rem_euclid(std::f64::consts::TAU) as f32;
    out.push(Shown {
        key: Wild::Pilgrim.key(true),
        pos: vec3(q.x, y, q.y),
        yaw: angle as f32 + PI * 0.5,
        size: 1.,
        tint: [1., 1., 1., 0.5],
        pose: [stride, 0.35, 0., 0.],
    });
}

impl Critter {
    /// Dry, open ground that a body this size can stand on.
    fn free(&self, l: Layer, p: Vec3) -> bool {
        let q = vec2(p.x, p.z);
        let Some(y) = floor(l, q) else { return false };
        water(l, q, y).is_none()
            && (y - p.y).abs() < 2.5 + p.distance(self.home) * 0.7
            && !towns::reserved(p.with_y(y), 0.6 + self.kind.leg() * 0.5)
    }

    /// Up to six resting places joined by walks that cross no water, wall,
    /// cliff or trunk. The whole round repeats on the shared clock.
    fn wander(&mut self, world: &Varld, l: Layer, roam: f32, r: &mut Rng) -> bool {
        let mut trunks = Vec::new();
        if l != Layer::Sky {
            world.objekt_nara(self.home, roam, |o| trunks.push((vec2(o.pos.x, o.pos.z), 0.5 + 0.35 * o.s)));
        }
        let wide = 0.25 + self.kind.leg() * self.size * 0.45;
        let clear = |q: Vec2| trunks.iter().all(|&(c, w)| c.distance(q) > w + wide);
        let mut stops: Vec<Vec3> = vec![];
        for _ in 0..14 {
            let (a, d) = (r.next() * TAU, roam * r.next().sqrt());
            let q = vec2(self.home.x + a.sin() * d, self.home.z + a.cos() * d);
            let Some(y) = floor(l, q) else { continue };
            let p = vec3(q.x, y, q.y);
            if !clear(q) || !self.free(l, p) {
                continue;
            }
            let from = *stops.last().unwrap_or(&p);
            if self.walkable(l, from, p, &clear) {
                stops.push(p);
            }
            if stops.len() == 6 {
                break;
            }
        }
        while stops.len() > 2 && !self.walkable(l, stops[stops.len() - 1], stops[0], &clear) {
            stops.pop();
        }
        let Some(&first) = stops.first() else { return false };
        self.home = first;
        let mut t = 0.;
        for i in 0..stops.len() {
            self.path.push(Stop { at: stops[i], leave: t });
            let far = stops[i].distance(stops[(i + 1) % stops.len()]);
            t += far / self.pace + r.span(3., 13.);
        }
        self.cycle = t.max(1.);
        true
    }

    fn walkable(&self, l: Layer, a: Vec3, b: Vec3, clear: &dyn Fn(Vec2) -> bool) -> bool {
        let n = (a.distance(b) / 1.6).ceil().max(1.) as usize;
        let mut last = a.y;
        (1..=n).all(|i| {
            let p = a.lerp(b, i as f32 / n as f32);
            let Some(y) = floor(l, vec2(p.x, p.z)) else { return false };
            let rise = (y - last).abs();
            last = y;
            rise < 1.25 && clear(vec2(p.x, p.z)) && self.free(l, p.with_y(y))
        })
    }

    /// Circle inside the pool, at a depth that never scrapes the bed.
    fn pool(&mut self, l: Layer, roam: f32, depth: f32, bend: bool, r: &mut Rng) -> bool {
        let q = vec2(self.home.x, self.home.z) + vec2(r.span(-1., 1.), r.span(-1., 1.)) * roam * 0.4;
        let mut radius = roam * r.span(0.45, 1.);
        let need = depth + if bend { 0.35 } else { 0.8 };
        for _ in 0..4 {
            let open = (0..9).all(|i| {
                let a = i as f32 * TAU / 8.;
                let p = if i == 8 { q } else { q + vec2(a.sin(), a.cos()) * radius };
                floor(l, p).is_some_and(|y| water(l, p, y).is_some_and(|w| w < 1e6 && w - y > need))
            });
            if open {
                let y = floor(l, q).unwrap_or(0.);
                let Some(level) = water(l, q, y) else { return false };
                self.home = vec3(q.x, level - depth * r.span(0.8, 1.15), q.y);
                self.cycle = radius;
                return true;
            }
            radius *= 0.6;
        }
        false
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cells() -> Vec<Cell> {
        // Frost, salt, soot, damp and home, each a patch of 12 by 12 cells.
        [(-20400, -92600), (125600, 20800), (17000, 111500), (-103500, -18200), (150, 350)]
            .into_iter()
            .flat_map(|(x, z)| (0..144).map(move |i| (Layer::Ground, x / 64 + i % 12, z / 64 + i / 12)))
            .collect()
    }

    #[test]
    fn the_same_cell_always_holds_the_same_animals() {
        let (a, b) = (Varld::ny(), Varld::ny());
        for k in cells().into_iter().step_by(9) {
            let (x, y) = (Herds::fill(&a, k), Herds::fill(&b, k));
            assert_eq!(x.len(), y.len());
            for (x, y) in x.iter().zip(&y) {
                assert_eq!((x.kind, x.place(9e8 + 71.5)), (y.kind, y.place(9e8 + 71.5)));
            }
        }
    }

    #[test]
    fn walkers_keep_to_dry_open_ground_all_day() {
        let world = Varld::ny();
        let mut seen = std::collections::HashSet::new();
        for k in cells() {
            for c in Herds::fill(&world, k) {
                seen.insert(c.kind);
                if !matches!(c.motion, Motion::Walk { .. } | Motion::Perch) {
                    continue;
                }
                for i in 0..12 {
                    let (p, _) = c.place(i as f64 * c.cycle as f64 / 12.);
                    let q = vec2(p.x, p.z);
                    let y = floor(k.0, q).unwrap();
                    assert!(water(k.0, q, y).is_none(), "{:?} wades at {p}", c.kind);
                    assert!(!towns::reserved(p.with_y(y), 0.), "{:?} indoors at {p}", c.kind);
                }
            }
        }
        assert!(seen.len() >= 18, "Only {seen:?}");
    }

    #[test]
    fn animals_sleep_in_place_flee_hunters_and_gather_at_the_dead() {
        let world = Varld::ny();
        let c = |kind, home| Critter { kind, motion: life(kind).motion, home, size: 1., tone: 0.5, phase: 0.,
            pace: 1., path: vec![], cycle: 1., now: None };
        let noon = DAY * (4. + 0.5 - 0.36);
        for (w, up) in [(Wild::CragElk, true), (Wild::Spindlefox, false)] {
            let a = c(w, Vec3::ZERO);
            assert_eq!((a.awake(noon).1, a.awake(noon + DAY * 0.5).1), (up, !up), "{w:?}");
            // The walk never jumps, not even over dawn.
            for i in 0..1440 {
                let step = a.awake(noon + i as f64 + 1.).0 - a.awake(noon + i as f64).0;
                assert!((-1e-6..1.001).contains(&step), "{w:?} {i} {step}");
            }
        }
        // A hunter never outnumbers what it lives on.
        for &w in Wild::ALL {
            for i in 0..5 {
                let mut land = [0.; 5];
                land[i] = 1.;
                for water in [None, Some(9.)] {
                    let s = Site { layer: Layer::Ground, land, mark: Mark::Gras, water, steep: false };
                    let food: f32 = prey(w).iter().map(|&p| habitat(p, &s)).sum();
                    assert!(prey(w).is_empty() || liking(w, &s) <= food + 1e-5, "{w:?}");
                }
            }
        }
        // Open ground near Kite's Beck. One bird, one meal, one hare-sized neighbour with a fox beside it.
        let q = (0..400).map(|i| vec2(150. + i as f32 * 7., 350.)).find(|&q| {
            (-3..=3).all(|x| (-3..=3).all(|z| c(Wild::Tatterwing, Vec3::ZERO.with_y(varld::surface_floor(q.x, q.y))).free(Layer::Ground,
                vec3(q.x + x as f32 * 4., varld::surface_floor(q.x + x as f32 * 4., q.y + z as f32 * 4.), q.y + z as f32 * 4.))))
        }).expect("open ground");
        let at = |x: f32| vec3(q.x + x, varld::surface_floor(q.x + x, q.y), q.y);
        let key = (Layer::Ground, (q.x / SIDE).floor() as i32, (q.y / SIDE).floor() as i32);
        let mut h = Herds::default();
        for x in -3..=3 { for z in -3..=3 { h.cells.insert((Layer::Ground, key.1 + x, key.2 + z), vec![]); } }
        h.cells.insert(key, vec![c(Wild::Tatterwing, at(-9.)), c(Wild::Spindlefox, at(6.)), c(Wild::Petticoat, at(6.5))]);
        let evening = DAY * (4. + 0.752 - 0.36);
        h.fell(at(0.), evening);
        for i in 0..240 { h.step(&world, evening + i as f64 / 30., at(0.) + Vec3::Z * 12., None, 1. / 30., 2, false, &mut vec![]); }
        let place = |w| h.seen.iter().find(|s| s.0 == w).unwrap().1;
        assert!(place(Wild::Tatterwing).distance(at(0.)) < 4., "{}", place(Wild::Tatterwing).distance(at(0.)));
        assert!(place(Wild::Petticoat).distance(place(Wild::Spindlefox)) > 0.55, "{}", place(Wild::Petticoat).distance(place(Wild::Spindlefox)));
    }

    #[test]
    fn every_species_has_somewhere_to_live() {
        use Mark::*;
        for &w in Wild::ALL {
            if matches!(w, Wild::Pilgrim | Wild::GallowsBeetle | Wild::Vaskyr | Wild::CradleRay) {
                continue; // placed on a route, a branch or a thermal instead
            }
            let found = [Layer::Ground, Layer::Sky, Layer::Deep].into_iter().any(|layer| {
                (0..5).any(|i| {
                    let mut land = [0.; 5];
                    land[i] = 1.;
                    [Gras, Sno, Sand, Aska, Sten].into_iter().any(|mark| {
                        [None, Some(9.)].into_iter().any(|water| {
                            [false, true].into_iter().any(|steep| liking(w, &Site { layer, land, mark, water, steep }) > 0.)
                        })
                    })
                })
            });
            assert!(found, "{w:?}");
        }
    }
}
