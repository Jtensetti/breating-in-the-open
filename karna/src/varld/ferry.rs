//! Scheduled rafts between the twelve coastal ports. A small wind sail turns a
//! drum that hauls each raft along a chain on the sea bed. Their place is a
//! function of the world clock, so everyone sees the same raft and nobody has
//! to be online for it to leave.
use super::{Hinder, Mark, Vec2, Vec3, YTTRE, surface_floor, vec2, vec3};
use std::sync::OnceLock;

/// Half the deck's side, and its height over the water.
pub const HALF: f32 = 3.2;
pub const DECK: f32 = 0.72;
/// Half the width of a landing stage.
pub const STAGE: f32 = 1.6;
const SPEED: f64 = 6.;
/// Seconds to reach full speed, and to take on passengers.
const EASE: f64 = 8.;
const WAIT: f64 = 45.;

/// Bends of the chain from each port to the next, clear of shoals.
const WAY: [&[(f32, f32)]; 12] = [
    &[(55., -2789.), (380., -3680.), (500., -3720.), (1220., -3520.), (1360., -3320.), (1420., -2920.), (1347., -2443.)], // Hullfast to Pillowbank, 2953 m
    &[(1357., -2443.), (1440., -2840.), (1760., -3180.), (2180., -3020.), (2860., -2460.), (3020., -2080.), (2388., -1442.)], // Pillowbank to Easting, 3513 m
    &[(2396., -1437.), (2680., -1600.), (3280., -1520.), (3580., -1220.), (3700., -340.), (3500., -260.), (2789., -55.)], // Easting to Salt Hoof, 3200 m
    &[(2794., -46.), (3680., -40.), (3700., 420.), (3520., 1420.), (3260., 1920.), (3140., 1960.), (2520., 1600.), (2396., 1437.)], // Salt Hoof to Vesper Gate, 3975 m
    &[(2388., 1442.), (3020., 2260.), (2780., 2580.), (1860., 3280.), (1700., 3280.), (1420., 2660.), (1357., 2443.)], // Vesper Gate to Kilnsea, 3656 m
    &[(1347., 2443.), (1560., 3360.), (1240., 3560.), (360., 3740.), (-20., 3660.), (-80., 3520.), (-120., 3000.), (-46., 2794.)], // Kilnsea to Greasewater, 3498 m
    &[(-55., 2789.), (-300., 3640.), (-460., 3720.), (-760., 3700.), (-1600., 3300.), (-1580., 3160.), (-1347., 2443.)], // Greasewater to Ladles, 3190 m
    &[(-1357., 2443.), (-1560., 3120.), (-1900., 3200.), (-2840., 2440.), (-3060., 2120.), (-2388., 1442.)], // Ladles to White Pippin, 3608 m
    &[(-2396., 1437.), (-2640., 1640.), (-3140., 1920.), (-3240., 1780.), (-3440., 1400.), (-3760., 300.), (-3660., -100.), (-3000., -120.), (-2794., -46.)], // White Pippin to Fenmarket, 3929 m
    &[(-2789., -55.), (-3640., -320.), (-3460., -940.), (-3080., -1260.), (-2500., -1340.), (-2443., -1347.)], // Fenmarket to Needle Port, 2676 m
    &[(-2443., -1357.), (-2900., -1580.), (-3080., -1760.), (-3140., -2040.), (-2520., -2820.), (-2200., -3020.), (-1442., -2388.)], // Needle Port to Winter Ferry, 3410 m
    &[(-1437., -2396.), (-1900., -2820.), (-1880., -3160.), (-1440., -3500.), (-380., -3720.), (60., -3680.), (80., -2880.), (46., -2794.)], // Winter Ferry to Hullfast, 3942 m
];

/// Where the stage leaves the quay, its outer end and its direction.
pub fn stage(port: usize) -> (Vec2, Vec2, Vec2) {
    static ENDS: OnceLock<Vec<(Vec2, Vec2, Vec2)>> = OnceLock::new();
    ENDS.get_or_init(|| YTTRE.iter().map(|o| {
        let d = o.hav();
        // The raft draws little. Stop where its whole deck floats.
        let wet = |q: Vec2| [-1., 0., 1.].iter().all(|s| {
            let side = d.perp() * *s * (STAGE + 2. * HALF);
            surface_floor(q.x + side.x, q.y + side.y) < -1.
        });
        let n = (0..60).find(|&n| wet(o.kaj() + d * n as f32)).expect("a port by the sea");
        (o.kaj() - d * 3., o.kaj() + d * (n as f32 + 2. * HALF), d)
    }).collect())[port]
}
/// The berth of the raft bound for the next port, or for the one before.
fn berth(port: usize, next: bool) -> Vec2 {
    let (_, end, d) = stage(port);
    end - d * HALF + d.perp() * (STAGE + HALF + 0.12) * if next { 1. } else { -1. }
}
struct Line { way: Vec<Vec2>, length: f64, turn: (f32, f32) }
fn line(i: usize) -> &'static Line {
    static LINES: OnceLock<Vec<Line>> = OnceLock::new();
    &LINES.get_or_init(|| (0..YTTRE.len()).map(|i| {
        let j = (i + 1) % YTTRE.len();
        let mut way = vec![berth(i, true)];
        way.extend(WAY[i].iter().map(|&(x, z)| vec2(x, z)));
        way.push(berth(j, false));
        let length = way.windows(2).map(|w| w[0].distance(w[1]) as f64).sum();
        let angle = |p: usize| { let d = stage(p).2; d.y.atan2(d.x) };
        // Square rafts fit any quarter turn. Take the shortest.
        let quarter = std::f32::consts::FRAC_PI_2;
        let (a, b) = (angle(i), angle(j));
        let turn = (b - a + quarter * 0.5).rem_euclid(quarter) - quarter * 0.5;
        Line { way, length, turn: (a, a + turn) }
    }).collect())[i]
}

#[derive(Clone, Copy, Debug)]
pub struct Raft {
    pub pos: Vec3,
    pub rot: f32,
    /// At the stage of this port, for so many seconds more.
    pub moored: Option<(usize, f32)>,
    /// The port it lies at or heads for.
    pub bound: usize,
}
/// One raft works each line, back and forth.
pub fn raft(i: usize, t: f64) -> Raft {
    let l = line(i);
    let j = (i + 1) % YTTRE.len();
    let cross = l.length / SPEED + EASE;
    let c = (t + i as f64 * 97.).rem_euclid(2. * (cross + WAIT));
    let (c, back) = if c < cross + WAIT { (c, false) } else { (c - cross - WAIT, true) };
    let run = (c - WAIT).max(0.);
    // Gather way, run steadily and ease in at the far stage.
    let went = if run < EASE { SPEED * run * run / (2. * EASE) }
        else if run > cross - EASE { l.length - SPEED * (cross - run).powi(2) / (2. * EASE) }
        else { SPEED * (run - EASE * 0.5) };
    let along = (if back { l.length - went } else { went }) as f32;
    let (mut left, mut pos) = (along, *l.way.last().unwrap());
    for w in l.way.windows(2) {
        let d = w[0].distance(w[1]);
        if left <= d { pos = w[0].lerp(w[1], left / d.max(0.01)); break; }
        left -= d;
    }
    let share = along / l.length as f32;
    let (from, to) = if back { (j, i) } else { (i, j) };
    Raft {
        pos: vec3(pos.x, 0., pos.y),
        rot: l.turn.0 + (l.turn.1 - l.turn.0) * share,
        moored: (c < WAIT).then_some((from, (WAIT - c) as f32)),
        bound: if c < WAIT { from } else { to },
    }
}
/// Seconds until the raft on line `i` next lies at `port`.
pub fn wait(i: usize, port: usize, t: f64) -> f64 {
    let cross = line(i).length / SPEED + EASE;
    let start = if port == i { 0. } else { cross + WAIT };
    let c = (t + i as f64 * 97. - start).rem_euclid(2. * (cross + WAIT));
    if c < WAIT { 0. } else { 2. * (cross + WAIT) - c }
}
pub fn obstacles(p: Vec3, t: f64, out: &mut Vec<Hinder>) {
    let q = vec2(p.x, p.z);
    if p.y.abs() > 60. || !(1800. ..4200.).contains(&q.length()) { return; }
    for i in 0..YTTRE.len() {
        let (a, b, d) = stage(i);
        let mid = (a + b) * 0.5;
        if mid.distance(q) < 60. {
            out.push(Hinder { id: 0xF100_0000 + i as u32,
                ..Hinder::lada(mid.x, mid.y, a.distance(b) * 0.5, STAGE, d.y.atan2(d.x), -3., DECK) });
        }
        let r = raft(i, t);
        if r.pos.distance(p) < 30. {
            // One step ahead, so nobody slides across the deck in a bend.
            let fart = (raft(i, t + crate::DT as f64).pos - r.pos) / crate::DT;
            let body = |h: Hinder, n| Hinder { fart, id: 0xF100_0100 + (i as u32) * 4 + n, surface: Mark::Tra, ..h };
            out.push(body(Hinder::lada(r.pos.x, r.pos.z, HALF, HALF, r.rot, -0.6, DECK), 0));
            out.push(body(Hinder::cyl(r.pos.x, r.pos.z, 0.5, DECK, DECK + 4.6), 1));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg};
    use crate::varld::Varld;

    /// Prints `WAY`. Run it again if the coast changes.
    #[test]
    #[ignore = "a survey, not a check"]
    fn survey() {
        use std::collections::{BinaryHeap, HashMap};
        const G: f32 = 20.;
        let mut depth: HashMap<(i32, i32), bool> = HashMap::new();
        let mut sea = |c: (i32, i32)| *depth.entry(c).or_insert_with(|| {
            (0..4).all(|k| surface_floor((c.0 as f32 + (k % 2) as f32 * 0.5) * G, (c.1 as f32 + (k / 2) as f32 * 0.5) * G) < -1.2)
        });
        for i in 0..12 {
            let j = (i + 1) % 12;
            let out = |p: usize, next| berth(p, next) + stage(p).2 * 26.;
            let (a, b) = (out(i, true), out(j, false));
            let cell = |p: Vec2| ((p.x / G).round() as i32, (p.y / G).round() as i32);
            let (from, to) = (cell(a), cell(b));
            let mut best: HashMap<(i32, i32), (i32, (i32, i32))> = HashMap::from([(from, (0, from))]);
            let mut heap = BinaryHeap::from([(0, from)]);
            while let Some((_, c)) = heap.pop() {
                if c == to { break; }
                let cost = best[&c].0;
                for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)] {
                    let n = (c.0 + dx, c.1 + dz);
                    let wide = (-1..=1).all(|x| (-1..=1).all(|z| sea((n.0 + x, n.1 + z))));
                    let near = |e: (i32, i32)| (n.0 - e.0).abs().max((n.1 - e.1).abs()) < 2;
                    if (n.0.abs().max(n.1.abs())) > 220 || !(wide || near(from) || near(to)) { continue; }
                    let next = cost + if dx != 0 && dz != 0 { 14 } else { 10 };
                    if best.get(&n).is_none_or(|b| next < b.0) {
                        best.insert(n, (next, c));
                        let h = (10. * ((n.0 - to.0) as f32).hypot((n.1 - to.1) as f32)) as i32;
                        heap.push((-next - h, n));
                    }
                }
            }
            if !best.contains_key(&to) { println!("    &[], // {i} no way"); continue; }
            let mut way = vec![to];
            while *way.last().unwrap() != from { way.push(best[way.last().unwrap()].1); }
            way.reverse();
            // Pull the chain tight wherever the water allows it.
            let mut tight = vec![a];
            let mut k = 0;
            while k + 1 < way.len() {
                let p = *tight.last().unwrap();
                let m = (k + 1..way.len()).rev().find(|&m| {
                    let q = vec2(way[m].0 as f32, way[m].1 as f32) * G;
                    let n = (p.distance(q) / 8.).ceil() as i32;
                    (0..=n).all(|s| { let w = p.lerp(q, s as f32 / n.max(1) as f32); let side = (q - p).normalize_or_zero().perp() * 9.;
                        [w, w + side, w - side].iter().all(|w| surface_floor(w.x, w.y) < -1.) })
                }).unwrap_or(k + 1);
                tight.push(vec2(way[m].0 as f32, way[m].1 as f32) * G);
                k = m;
            }
            tight.pop();
            tight.push(b);
            let length: f32 = tight.windows(2).map(|w| w[0].distance(w[1])).sum();
            println!("    &[{}], // {} to {}, {length:.0} m", tight.iter().map(|p| format!("({:.0}., {:.0}.)", p.x, p.y)).collect::<Vec<_>>().join(", "), YTTRE[i].ort, YTTRE[j].ort);
        }
    }

    #[test]
    fn every_raft_keeps_to_deep_water_and_to_its_hours() {
        for i in 0..YTTRE.len() {
            let l = line(i);
            let round = 2. * (l.length / SPEED + EASE + WAIT);
            let mut ports = [false; 2];
            for s in 0..(round * 2.) as i32 {
                let t = 4e8 + s as f64 * 0.5;
                let (r, n) = (raft(i, t), raft(i, t + 0.5));
                assert!(r.pos.distance(n.pos) <= SPEED as f32 * 0.5 + 0.1, "line {i} jumps");
                for (x, z) in [(-1., -1.), (-1., 1.), (1., -1.), (1., 1.)] {
                    let c = vec2(r.rot.cos(), r.rot.sin());
                    let q = vec2(r.pos.x, r.pos.z) + (c * x + c.perp() * z) * HALF;
                    assert!(surface_floor(q.x, q.y) < -0.6, "line {i} grounds at {q}");
                }
                if let Some((p, left)) = r.moored {
                    ports[usize::from(p != i)] = true;
                    assert!((0. ..=WAIT as f32).contains(&left) && wait(i, p, t) == 0.);
                }
            }
            assert_eq!(ports, [true; 2]);
        }
    }

    /// Walk from the market, board, stand still across the sound and step off.
    #[test]
    fn a_passenger_crosses_on_every_line_without_touching_the_controls() {
        let v = Varld::ny();
        for i in 0..YTTRE.len() {
            let mut t = 4e8 + wait(i, i, 4e8) + 1.;
            let mut k = Kropp { pos: vec3(YTTRE[i].kaj().x, v.hojd(YTTRE[i].kaj().x, YTTRE[i].kaj().y, false), YTTRE[i].kaj().y), ork: 100., ..Default::default() };
            let go = |k: &mut Kropp, to: Option<Vec2>, seconds: f64, t: &mut f64| {
                let end = *t + seconds;
                while *t < end {
                    let here = vec2(k.pos.x, k.pos.z);
                    if to.is_some_and(|to| to.distance(here) < 0.4) { return true; }
                    let dir = to.map_or(Vec2::ZERO, |to| (to - here).normalize());
                    let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: *t, extra: &[], falt: &|_, _| None, borta: &|_| false };
                    steg(k, &MANNISKA, &Indata { dir, ..Default::default() }, &o, false, crate::DT);
                    *t += crate::DT as f64;
                }
                to.is_none()
            };
            let (_, end, d) = stage(i);
            assert!(go(&mut k, Some(end - d * HALF), 30., &mut t), "port {i}: the stage is cut off at {}", k.pos);
            t += wait(i, i, t + 12.);
            let deck = berth(i, true) - d.perp() * 1.4;
            assert!(go(&mut k, Some(deck), 10., &mut t), "line {i}: nobody can board from {}", k.pos);
            assert!((k.pos.y - DECK).abs() < 0.1, "line {i}: on deck at {}", k.pos.y);
            let j = (i + 1) % 12;
            let sail = wait(i, j, t) + 2.;
            go(&mut k, None, sail, &mut t);
            assert_eq!(k.lage, Lage::Mark, "line {i}: overboard");
            let (_, end, d) = stage(j);
            assert!(go(&mut k, Some(end - d * HALF), 12., &mut t), "line {i}: stuck aboard at {} by {}", k.pos, end);
            let quay = YTTRE[j].kaj();
            assert!(go(&mut k, Some(quay), 40., &mut t), "line {i}: no way ashore from {}", k.pos);
        }
    }
}
