//! The people of the outer districts, drawn from karna's register. Everyone
//! here has a bed, a family and a day of their own (`towns::people`). This
//! file only decides who is near enough to be worked out and shown.
use crate::ljud::life;
use crate::residents::{CRAFT, IDLE, Stance, WALK};
use karna::varld::Varld;
use karna::kropp::ground::rain;
use karna::varld::towns::people::{self, District, Doing, Life, SHOWER};
use karna::varld::towns::{self, Building, Layer};
use godot::prelude::*;
use karna::{Vec2, Vec3, vec2};
use std::collections::HashMap;
use std::sync::mpsc::{Receiver, Sender, channel};

const SIT: f32 = 3.;
const TALK: f32 = 4.;
const EAT: f32 = 6.;
const CARRY: f32 = 7.;
const LIE: f32 = -1.;
/// An exchange has four lines of this many seconds. `text.gd` holds the topics.
const LINE: f64 = 5.5;
const TOPICS: u64 = 7;
/// Seconds of answer to a greeting.
const ANSWER: f64 = 4.6;
/// The farthest view, with room for a step before the register answers.
/// A home counts from there plus however far its people stray.
const NEAR: f32 = 150.;
/// Kept a little longer, so that nobody comes and goes at the edge.
const FAR: f32 = NEAR + 60.;
/// Walls hide whoever is indoors farther away than this.
const INSIDE: f32 = 32.;
/// Clear of the serials of the crowd in the older towns.
const SERIAL: u32 = 0x80_0000;

struct Shown {
    life: Life,
    serial: u32,
    model: usize,
    /// The outfit in view. It differs from `model` beside somebody in the same one.
    worn: usize,
    /// When this person can next be in view.
    due: f64,
    stance: Stance,
    /// When the traveller last spoke with them.
    greeted: f64,
    indoors: Option<bool>,
}
#[derive(Default)]
pub struct Neighbours {
    /// Outfits by race, faction and body.
    wardrobe: HashMap<(u8, u8, u8), Vec<usize>>,
    pace: Vec<f32>,
    lives: HashMap<u64, Shown>,
    line: Option<(Sender<(Layer, Vec2, f64)>, Receiver<Vec<Life>>)>,
    asked: Option<(Layer, Vec2)>,
    /// Whoever stands within reach of a greeting.
    close: Option<u64>,
    /// They stand at their bench and can trade.
    pub counter: bool,
    /// Two people talking within earshot: who speaks, the topic and the line.
    pub chat: Option<(u64, u64, u64)>,
    /// Hearths with somebody awake beside them, for the lights.
    pub hearths: Vec<Vec3>,
    /// What their hands and doors sound like this frame.
    pub sounds: Vec<(&'static str, Vec3, f32)>,
    serial: u32,
}

fn flat(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}
/// Builds districts and homes ahead of the traveller, away from the frame.
fn register(ask: Receiver<(Layer, Vec2, f64)>, tell: Sender<Vec<Life>>) {
    const BLOCK: f32 = 128.;
    let key = |l: Layer, p: Vec2| (l.id(), (p.x / BLOCK).floor() as i32, (p.y / BLOCK).floor() as i32);
    let mut blocks: HashMap<_, Vec<(usize, &'static Building)>> = HashMap::new();
    for (i, t) in towns::outer().iter().enumerate() {
        for b in &t.buildings {
            blocks.entry(key(t.layer, flat(b.pos))).or_default().push((i, b));
        }
    }
    let mut sent: HashMap<u32, (Vec3, f32)> = HashMap::new();
    let mut layer = None;
    while let Ok(mut now) = ask.recv() {
        while let Ok(newer) = ask.try_recv() {
            now = newer;
        }
        let (l, at, clock) = now;
        if layer.replace(l) != Some(l) {
            sent.clear();
        }
        sent.retain(|_, (p, reach)| flat(*p).distance(at) < *reach + FAR);
        let (_, x, z) = key(l, at);
        let ring = ((people::STRAY + NEAR) / BLOCK).ceil() as i32;
        let mut homes: Vec<_> = (-ring..=ring)
            .flat_map(|i| (-ring..=ring).map(move |j| (l.id(), x + i, z + j)))
            .filter_map(|k| blocks.get(&k))
            .flatten()
            .filter(|(i, b)| {
                let gap = flat(b.pos).distance(at) - NEAR;
                gap < people::STRAY && !sent.contains_key(&b.seed) && gap < people::district(*i).reach(b)
            })
            .collect();
        homes.sort_by(|a, b| flat(a.1.pos).distance(at).total_cmp(&flat(b.1.pos).distance(at)));
        for street in homes.chunks(24) {
            let mut lives = vec![];
            for &&(i, b) in street {
                let d: &District = people::district(i);
                lives.extend((0..b.floors).flat_map(|floor| d.family(b, floor)));
                sent.insert(b.seed, (b.pos, d.reach(b)));
            }
            for life in &mut lives {
                life.at(clock);
            }
            if tell.send(lives).is_err() {
                return;
            }
        }
    }
}

/// `own`, or the nearest thing to it that nobody within a street's width wears:
/// first from the same region, then from the others.
fn unlike(wardrobe: &HashMap<(u8, u8, u8), Vec<usize>>, (race, region, body): (u8, u8, u8), own: usize, at: Vec3, seen: &[(usize, Vec3)]) -> usize {
    let free = |m: &usize| seen.iter().all(|(worn, p)| worn != m || p.distance(at) > 24.);
    std::iter::once(own)
        .chain((0..4).flat_map(|k| wardrobe.get(&(race, (region + k) % 4, body)).into_iter().flatten().copied()))
        .find(free)
        .unwrap_or(own)
}

impl Neighbours {
    /// Region, body, pace and race of each baked character, in index order.
    pub fn cast(&mut self, rows: impl Iterator<Item = [f32; 4]>) {
        self.wardrobe.clear();
        self.pace.clear();
        for (i, [region, body, pace, race]) in rows.enumerate() {
            self.wardrobe.entry((race as u8, region as u8, body as u8)).or_default().push(i);
            self.pace.push(pace);
        }
    }
    fn outfit(&self, p: &people::Person) -> Option<usize> {
        let fits = self.wardrobe.get(&(p.race as u8, p.faction, p.body as u8))?;
        Some(fits[p.look as usize % fits.len()])
    }

    /// Adds rows of serial, model, x, y, z, facing, clip, clip rate, `Person::own`, age and `Life::toil`.
    #[allow(clippy::too_many_arguments)]
    pub fn step(&mut self, world: &Varld, t: f64, eye: Vec3, me: Option<Vec3>, dt: f32, limit: usize, reach: f32, out: &mut Vec<f32>) {
        if self.pace.is_empty() {
            return;
        }
        let l = Layer::at(eye);
        let at = flat(eye);
        let (ask, got) = self.line.get_or_insert_with(|| {
            let (ask, asked) = channel();
            let (tell, told) = channel();
            std::thread::Builder::new().name("veyr-register".into()).spawn(|| register(asked, tell)).expect("The register needs a thread");
            (ask, told)
        });
        if self.asked.is_none_or(|(k, p)| k != l || p.distance(at) > 24.) {
            if self.asked.is_some_and(|a| a.0 != l) {
                self.lives.clear();
            }
            self.lives.retain(|_, s| flat(s.life.home().pos).distance(at) < s.life.reach + FAR);
            self.asked = Some((l, at));
            let _ = ask.send((l, at, t));
        }
        let arrived: Vec<Life> = got.try_iter().flatten().collect();
        for life in arrived {
            let Some(model) = self.outfit(&life.person) else { continue };
            if Layer::at(life.home().pos) != l {
                continue;
            }
            self.serial = (self.serial + 1) % SERIAL;
            let serial = SERIAL + self.serial;
            self.lives.entry(life.person.id()).or_insert(Shown { life, serial, model, worn: model, due: 0., stance: Stance::default(), greeted: f64::MIN, indoors: None });
        }

        self.close = None;
        self.hearths.clear();
        self.sounds.clear();
        let dark = people::dark(t);
        let mut close = 2.6;
        let mut near = vec![];
        for s in self.lives.values_mut() {
            if t < s.due && s.due - t < 60. {
                continue;
            }
            let now = s.life.at(t);
            let d = now.at.at.distance(eye);
            if d > reach || now.indoors && d > INSIDE {
                // Nobody walks faster than 1.5 m/s. Leave room for a glider.
                s.due = t + ((d - reach) / 40.).clamp(0.1, 6.) as f64;
                s.stance = Stance::default();
                s.indoors = None;
                continue;
            }
            // Lit for cooking, and for company after dark.
            let fire = s.life.hearth;
            if now.doing == Doing::Cook || dark && now.indoors && now.doing != Doing::Sleep && fire.distance(now.at.at) < 7. {
                if !self.hearths.contains(&fire) {
                    self.hearths.push(fire);
                }
            }
            near.push((d, now, s));
        }
        near.sort_by(|a, b| a.0.total_cmp(&b.0));
        let pair = me.and_then(|me| {
            let talking: Vec<_> = near.iter().take(limit).filter(|(_, now, _)| now.doing == Doing::Talk && now.at.at.distance(me) < 7.)
                .map(|(_, now, s)| (s.life.person.id(), now.at.at)).collect();
            talking.iter().enumerate().find_map(|(i, a)| talking[i + 1..].iter().find(|b| a.1.distance(b.1) < 3.2).map(|b| (a.0.min(b.0), a.0.max(b.0))))
        });
        self.chat = pair.map(|(a, b)| {
            let turn = (t / LINE) as u64;
            ([a, b][turn as usize % 2], (a ^ (b >> 8)).wrapping_add(turn / 4) % TOPICS, turn % 4)
        });
        // Whoever steps into view beside a double changes before anybody sees them.
        let mut seen: Vec<(usize, Vec3)> = near.iter().take(limit).filter(|(_, _, s)| s.stance != Stance::default()).map(|(_, now, s)| (s.worn, now.at.at)).collect();
        for (_, now, s) in near.iter_mut().take(limit).filter(|(_, _, s)| s.stance == Stance::default()) {
            let p = &s.life.person;
            s.worn = unlike(&self.wardrobe, (p.race as u8, p.faction, p.body as u8), s.model, now.at.at, &seen);
            seen.push((s.worn, now.at.at));
        }
        for (i, (d, now, s)) in near.into_iter().enumerate() {
            if i >= limit {
                s.stance = Stance::default();
                continue;
            }
            if let Some(gap) = me.map(|me| me.distance(now.at.at)).filter(|&g| g < close && now.doing != Doing::Sleep) {
                close = gap;
                self.close = Some(s.life.person.id());
                self.counter = s.life.bench(&now).is_some();
            }
            let mut goal = now.at.at;
            if !now.indoors && l != Layer::Drift {
                let ground = if d < 45. { world.hojd(goal.x, goal.z, l == Layer::Under) } else { goal.y };
                if (ground - goal.y).abs() < 1.2 {
                    goal.y = ground;
                }
            }
            if d < INSIDE {
                if s.indoors.replace(now.indoors).is_some_and(|was| was != now.indoors) && now.doing == Doing::Walk {
                    self.sounds.push(("door", goal + Vec3::Y, 0.55));
                }
                let bench = match now.doing {
                    Doing::Work => s.life.work.and_then(|w| life::bench(w.1)),
                    Doing::Cook => Some(("work_pan", 2.3)),
                    _ => None,
                };
                if let Some((name, every)) = bench
                    && life::beat(t, dt, s.serial as f32 * 0.37, every, true)
                {
                    self.sounds.push((name, now.at.at + Vec3::Y, 0.6));
                }
            }
            let id = s.life.person.id();
            let clip = match now.doing {
                Doing::Talk if pair.is_some_and(|(a, b)| id == a || id == b) => if self.chat.is_some_and(|c| c.0 == id) { TALK } else { IDLE },
                Doing::Walk => WALK,
                Doing::Sleep => LIE,
                Doing::Eat => EAT,
                Doing::Rest => SIT,
                Doing::Work | Doing::Cook => CRAFT,
                // A game has its pauses.
                Doing::Play if (t * 0.11 + s.serial as f64 * 0.37).fract() < 0.6 => CRAFT,
                // Speak a while, then listen. Some are better at one of them.
                Doing::Talk if (t * 0.11 + s.serial as f64 * 0.37).fract() < 0.35 + 0.3 * s.life.person.own() as f64 => TALK,
                _ => IDLE,
            };
            let face = now.at.facing.x.atan2(now.at.facing.y);
            let yielding = me.filter(|_| ![LIE, SIT, EAT].contains(&clip));
            let (pos, yaw, clip) = s.stance.ease(goal, face, clip, yielding, dt);
            let clip = if clip == IDLE && (0. ..ANSWER).contains(&(t - s.greeted)) { TALK } else { clip };
            // Easing knows a walk, so the basket comes after it.
            let clip = if clip == WALK && now.laden { CARRY } else { clip };
            let rate = if clip == WALK || clip == CARRY { s.life.person.speed() / self.pace[s.worn] } else { 1. };
            let p = &s.life.person;
            out.extend([s.serial as f32, s.worn as f32, pos.x, pos.y, pos.z, yaw, clip, rate, p.own(), p.age as f32, s.life.toil(), if now.indoors { -1. } else { rain(pos, t) }]);
        }
    }

    /// The person beside the traveller, unless they sleep.
    pub fn close(&self) -> Option<&Life> {
        self.close.and_then(|id| self.lives.get(&id)).map(|s| &s.life)
    }
    /// Name, topic and line of the exchange beside the traveller.
    pub fn overheard(&self) -> VarArray {
        self.chat.and_then(|(who, topic, line)| Some(varray![self.lives.get(&who)?.life.person.given, topic as i64, line as i64])).unwrap_or_default()
    }
    pub fn greet(&mut self, t: f64) -> VarDictionary {
        let Some(id) = self.close else { return VarDictionary::new() };
        if let Some(s) = self.lives.get_mut(&id) {
            s.greeted = t;
        }
        self.about(id, t)
    }
    /// One resident by their lasting id, while their home is in the register.
    pub fn about(&mut self, id: u64, t: f64) -> VarDictionary {
        let Some(s) = self.lives.get_mut(&id) else { return VarDictionary::new() };
        let now = s.life.at(t);
        let p = &s.life.person;
        let family: PackedStringArray = people::find_household(p.home).iter().filter(|q| q.home != p.home).map(|q| GString::from(q.given)).collect();
        let bench = s.life.bench(&now).map_or(VarArray::new(), |a| varray![a.seed as i64, a.floor as i64]);
        vdict! {
            "bench" => &bench,
            "id" => p.id() as i64,
            "name" => format!("{} {}", p.given, p.family).as_str(),
            "given" => p.given,
            "age" => p.age as i32,
            "doing" => format!("{:?}", now.doing).to_lowercase().as_str(),
            "plan" => format!("{:?}", now.plan).to_lowercase().as_str(),
            "trade" => s.life.work.map_or(String::new(), |w| format!("{:?}", w.1).to_lowercase()).as_str(),
            "kin" => format!("{:?}", p.kin).to_lowercase().as_str(),
            "family" => &family,
            "at" => Vector3::new(now.at.at.x, now.at.at.y, now.at.at.z),
            "indoors" => now.indoors,
            "rain" => rain(s.life.home().pos, t) > SHOWER,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use people::Body;
    use std::collections::HashSet;

    #[test]
    fn nobody_steps_into_view_beside_a_double() {
        let wardrobe = HashMap::from([((1, 2, 0), vec![10, 11]), ((1, 3, 0), vec![12])]);
        let mut seen = vec![];
        for x in 0..3 {
            let at = Vec3::X * x as f32;
            seen.push((unlike(&wardrobe, (1, 2, 0), 10, at, &seen), at));
        }
        assert_eq!(seen.iter().map(|s| s.0).collect::<Vec<_>>(), [10, 11, 12]);
        assert_eq!(unlike(&wardrobe, (1, 2, 0), 10, Vec3::X, &seen), 10, "a bare wardrobe still dresses them");
        assert_eq!(unlike(&wardrobe, (1, 2, 0), 10, Vec3::X * 90., &seen), 10);
    }

    /// Walk into a district, out of it and back. The same people are home.
    #[test]
    fn people_survive_the_traveller() {
        let world = Varld::default();
        let mut n = Neighbours::default();
        n.cast((0..96).map(|i| [(i / 3 % 4) as f32, (i % 3) as f32, 0.5, (i / 12) as f32]));
        let town = &towns::outer()[1];
        let door = town.buildings[town.buildings.len() / 2].pos + Vec3::Y * 1.7;
        let clock = 1440. * 3. + 90.;
        let look = |n: &mut Neighbours, eye: Vec3, t: f64| {
            let mut rows = vec![];
            for _ in 0..200 {
                rows.clear();
                n.step(&world, t, eye, None, 0.1, 60, 120., &mut rows);
                std::thread::sleep(std::time::Duration::from_millis(5));
            }
            rows.len() / crate::residents::ROW
        };
        assert!(look(&mut n, door, clock) > 0, "an empty street");
        let ids = |n: &Neighbours| n.lives.iter().filter(|(_, s)| s.life.home().pos.distance(door) < 200.).map(|(id, s)| (*id, s.model)).collect::<HashSet<_>>();
        let before = ids(&n);
        assert!(before.len() > 50, "{}", before.len());
        look(&mut n, door + Vec3::X * 5000., clock + 50.);
        assert!(ids(&n).is_empty());
        look(&mut n, door, clock + 100.);
        assert_eq!(before, ids(&n));
        assert!(before.iter().all(|&(id, _)| people::find(id).is_some_and(|l| (l.person.age < 15) == (l.person.body == Body::Child))));
    }

    /// Stand in the older town. Whoever walked in from far away is there too.
    #[test]
    fn visitors_from_the_far_streets_are_seen_in_the_older_town() {
        let d = people::district(4);
        let clock = 1440. * 6.;
        let (id, at, t) = d.town.buildings.iter().filter(|b| d.reach(b) > 300.).flat_map(|b| d.family(b, 0)).filter(|l| l.abroad.is_some())
            .find_map(|mut life| {
                let home = life.home().pos;
                (0..1440).step_by(20).map(|k| clock + k as f64).find_map(|t| {
                    let now = life.at(t);
                    (now.doing == Doing::Shop && now.at.at.distance(home) > 230.).then_some((life.person.id(), now.at.at, t))
                })
            })
            .expect("a visitor far from home");
        // Look back from the far side, at the edge of the view.
        let home = people::find(id).unwrap().home().pos;
        let eye = at + (at - home).with_y(0.).normalize() * 100. + Vec3::Y * 1.7;
        let world = Varld::default();
        let mut n = Neighbours::default();
        n.cast((0..96).map(|i| [(i / 3 % 4) as f32, (i % 3) as f32, 0.5, (i / 12) as f32]));
        for _ in 0..200 {
            // Nobody is left out for being the farthest of a crowd.
            n.step(&world, t, eye, None, 0.1, usize::MAX, 120., &mut vec![]);
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        assert!(home.distance(eye) > 330. && n.lives.get(&id).is_some_and(|s| s.stance != Stance::default()), "{} m, known {}, {} people", home.distance(eye), n.lives.contains_key(&id), n.lives.len());
    }

    /// A measurement, printed for docs/production/evidence. Run it alone with `--ignored --nocapture`.
    #[test]
    #[ignore]
    fn what_residents_cost() {
        let world = Varld::default();
        let sort = |mut v: Vec<f64>| { v.sort_by(f64::total_cmp); v };
        for i in 0..6 {
            let d = people::district(i);
            let town = d.town;
            let middle = town.buildings.iter().map(|b| b.pos).sum::<Vec3>() / town.buildings.len() as f32;
            let eye = town.buildings.iter().min_by(|a, b| a.pos.distance(middle).total_cmp(&b.pos.distance(middle))).unwrap().pos + Vec3::Y * 1.7;
            let clock = 1440. * 3. + 90.;
            let mut lives: Vec<Life> = town.buildings.iter().filter(|b| b.pos.distance(eye) < 120.).flat_map(|b| d.family(b, 0)).collect();
            let plans = sort(lives.iter_mut().map(|l| { let s = std::time::Instant::now(); l.at(clock); s.elapsed().as_secs_f64() * 1e6 }).collect());
            let mut n = Neighbours::default();
            n.cast((0..96).map(|i| [(i / 3 % 4) as f32, (i % 3) as f32, 0.5, (i / 12) as f32]));
            let (mut rows, mut steps) = (vec![], vec![]);
            for k in 0..500 {
                rows.clear();
                let s = std::time::Instant::now();
                n.step(&world, clock + k as f64 / 30., eye, None, 1. / 30., 60, 120., &mut rows);
                if k >= 200 { steps.push(s.elapsed().as_secs_f64() * 1e3); }
                std::thread::sleep(std::time::Duration::from_millis(4));
            }
            let steps = sort(steps);
            let at = |v: &[f64], q: f64| v.get((v.len() as f64 * q) as usize).copied().unwrap_or(0.);
            println!("RESIDENTS {} · {} known, {} drawn · a frame costs {:.2} ms, p95 {:.2} · a day planned and its way found in {:.0} µs, p95 {:.0}",
                town.name, n.lives.len(), rows.len() / crate::residents::ROW, at(&steps, 0.5), at(&steps, 0.95), at(&plans, 0.5), at(&plans, 0.95));
        }
    }
}
