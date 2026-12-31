//! Old Kettle's twelve residents through the real server program, its save
//! file and the game's own network session. World time runs faster in the
//! full-day test. A tick still covers 1/30 of a world second, so nobody walks
//! any faster inside the world.
use karna::kropp::{Indata, WALK, knapp};
use karna::proto::{Syssla, TillKlient};
use karna::session::{Fas, Session};
use karna::varld::{Varld, by};
use karna::{Vec2, Vec3, vec2};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::{BufRead, BufReader};
use std::net::{TcpListener, UdpSocket};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::sync::atomic::{AtomicU32, Ordering};
use std::time::{Duration, Instant};

const RESIDENTS: usize = 12;
const DAY: f64 = 1440.;
/// 00:00 on the village clock.
const MIDNIGHT: f64 = 1_798_675_200. - 518.4;
const OLD_KETTLE: u8 = 1;

struct World {
    dir: PathBuf,
    child: Option<Child>,
    port: u16,
}
impl World {
    fn new(name: &str) -> Self {
        let dir = std::env::temp_dir().join(format!("veyr-kettle-{name}-{}", std::process::id()));
        std::fs::create_dir(&dir).unwrap();
        World { dir, child: None, port: 0 }
    }
    fn start(&mut self, args: &[&str]) {
        // A child started by another test holds a copy of this probe's sockets
        // until it has loaded, so only one world opens at a time.
        static OPENING: std::sync::Mutex<()> = std::sync::Mutex::new(());
        let _one = OPENING.lock().unwrap_or_else(|e| e.into_inner());
        static NEXT: AtomicU32 = AtomicU32::new(0);
        let port = (0..64)
            .map(|_| {
                let slot = std::process::id().wrapping_mul(89).wrapping_add(NEXT.fetch_add(1, Ordering::Relaxed));
                10_000 + 3 * (slot % 2048) as u16
            })
            .find(|&p| {
                TcpListener::bind(("127.0.0.1", p)).is_ok()
                    && (p..=p + 1).all(|p| UdpSocket::bind(("0.0.0.0", p)).is_ok())
            })
            .expect("no free port");
        let mut child = Command::new(env!("CARGO_BIN_EXE_server"))
            .current_dir(&self.dir)
            .args(["world", "--with-parent", "--port", &port.to_string(), "--file", "kettle.db"])
            .args(args)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let mut line = String::new();
        BufReader::new(child.stdout.take().unwrap()).read_line(&mut line).unwrap();
        assert_eq!(line.trim(), format!("READY {port}"));
        self.child = Some(child);
        self.port = port;
    }
    /// Close the game normally.
    fn stop(&mut self) {
        let Some(mut child) = self.child.take() else { return };
        drop(child.stdin.take());
        let since = Instant::now();
        while since.elapsed() < Duration::from_secs(5) {
            if let Ok(Some(status)) = child.try_wait() {
                assert!(status.success() || std::thread::panicking());
                return;
            }
            std::thread::sleep(Duration::from_millis(10));
        }
        let _ = child.kill();
        let _ = child.wait();
        assert!(std::thread::panicking(), "server did not stop");
    }
    /// Pull the plug.
    fn crash(&mut self) {
        let mut child = self.child.take().unwrap();
        child.kill().unwrap();
        child.wait().unwrap();
    }
    fn login(&self, name: &str) -> Session {
        let adress = format!("127.0.0.1:{}", self.port);
        Session::with_origin(&adress, name, "kettle-test", Rc::new(Varld::ny()), OLD_KETTLE).unwrap()
    }
}
impl Drop for World {
    fn drop(&mut self) {
        self.stop();
        let _ = std::fs::remove_dir_all(&self.dir);
    }
}

#[derive(Clone, Debug, PartialEq)]
struct Seen {
    pos: Vec3,
    name: String,
    seed: u32,
    act: Syssla,
}
fn slot(id: u64) -> Option<usize> {
    let s = id ^ (1 << 63 | 1 << 55);
    (s < RESIDENTS as u64).then_some(s as usize)
}
/// Residents in the newest snapshot only. A fresh description can arrive beside
/// a snapshot that left the body out, so go by the tick of the position.
fn seen(s: &Session) -> BTreeMap<usize, Seen> {
    s.andra
        .iter()
        .filter(|(_, g)| g.tick == s.tick)
        .filter_map(|(&id, g)| {
            let bo = g.ser.bo?;
            assert!(g.r.hp > 0.99);
            Some((slot(id)?, Seen { pos: g.r.pos, name: g.ser.namn.clone(), seed: bo.seed, act: bo.syssla }))
        })
        .collect()
}
fn everyone(s: &Session) -> bool {
    s.fas == Fas::Inne && s.andra.keys().filter(|&&id| slot(id).is_some()).count() == RESIDENTS
}
fn until(clients: &mut [Session], what: &str, mut ready: impl FnMut(&mut [Session]) -> Option<Indata>) {
    let since = Instant::now();
    while since.elapsed() < Duration::from_secs(60) {
        for s in clients.iter_mut() {
            s.las();
        }
        let Some(input) = ready(clients) else { return };
        for (i, s) in clients.iter_mut().enumerate() {
            s.steg(if i == 0 { input } else { Indata::default() });
        }
        std::thread::sleep(Duration::from_millis(33));
    }
    panic!("never happened: {what}");
}

fn full_day(name: &str, args: &[&str], tempo: f64) {
    let mut world = World::new(name);
    let (start, speed) = (MIDNIGHT.to_string(), tempo.to_string());
    let mut all = vec!["--start-time", &start, "--tempo", &speed];
    all.extend(args);
    world.start(&all);
    let mut clients = [world.login("Watcher One"), world.login("Watcher Two")];
    for s in &mut clients {
        s.tempo = tempo;
    }
    until(&mut clients, "both clients see all twelve", |c| (!c.iter().all(everyone)).then_some(Indata::default()));

    let mut last: [HashMap<usize, (u32, Vec3)>; 2] = Default::default();
    let mut logs: [HashMap<u32, BTreeMap<usize, Seen>>; 2] = Default::default();
    let mut acts: [HashMap<usize, Vec<Syssla>>; 2] = Default::default();
    let mut ticks = [0; 2];
    let first = clients[0].tick;
    let (mut worst, mut apart, mut longest) = (0f32, HashMap::<usize, Instant>::new(), Duration::ZERO);
    let mut inputs = Instant::now();
    while f64::from(clients[0].tick - first) / 30. < DAY {
        for (i, s) in clients.iter_mut().enumerate() {
            s.las();
            assert!(matches!(s.fas, Fas::Inne | Fas::Kopplar), "client {i} dropped out");
            // 1. Nobody missing, nobody twice. An id can hold one body only.
            assert!(everyone(s), "client {i} lost a resident at tick {}", s.tick);
            if s.tick == ticks[i] {
                continue;
            }
            ticks[i] = s.tick;
            let now = seen(s);
            for (&r, x) in &now {
                if let Some((t, p)) = last[i].insert(r, (s.tick, x.pos)) {
                    // 2. World seconds between the two snapshots.
                    let elapsed = s.tick.wrapping_sub(t) as f32 / 30.;
                    let extra = p.distance(x.pos) - WALK * elapsed;
                    worst = worst.max(extra);
                    assert!(extra <= 0.1, "{} jumped {extra:.2} m", x.name);
                }
                let days = acts[i].entry(r).or_default();
                if days.last() != Some(&x.act) {
                    days.push(x.act);
                }
            }
            logs[i].insert(s.tick, now);
        }
        // 5. Descriptions travel on the reliable channel beside the
        // snapshots. The two clients may only disagree while one is in flight.
        for r in 0..RESIDENTS {
            let of = |s: &Session| s.andra[&(1 << 63 | 1 << 55 | r as u64)].ser.bo.unwrap();
            let (a, b) = (of(&clients[0]), of(&clients[1]));
            assert_eq!(a.seed, b.seed);
            if a == b {
                apart.remove(&r);
            } else {
                let since = apart.entry(r).or_insert_with(Instant::now).elapsed();
                longest = longest.max(since);
                assert!(since < Duration::from_millis(500), "clients disagree about {r}: {a:?} {b:?}");
            }
        }
        if inputs.elapsed() >= Duration::from_millis(33) {
            inputs = Instant::now();
            for s in &mut clients {
                s.steg(Indata::default());
            }
        }
        std::thread::sleep(Duration::from_millis(1));
    }

    let mut shared = 0;
    let mut identity: HashMap<usize, (String, u32)> = HashMap::new();
    for (tick, a) in &logs[0] {
        for (r, x) in a {
            let first = identity.entry(*r).or_insert((x.name.clone(), x.seed));
            assert_eq!((&first.0, first.1), (&x.name, x.seed), "appearance changed");
            // A worker serves its clients on different ticks. Compare the
            // nearest snapshot within a tenth of a world second.
            let near = (0..=3).flat_map(|d| [tick + d, tick - d]).find_map(|t| Some((t, logs[1].get(&t)?.get(r)?)));
            if let Some((t, y)) = near {
                let allowed = WALK * (t.abs_diff(*tick) as f32 / 30.) + 0.1;
                assert!(x.pos.distance(y.pos) <= allowed, "clients place {} {:.2} m apart: {} at {tick}, {} at {t}", x.name, x.pos.distance(y.pos), x.pos, y.pos);
                assert_eq!((&x.name, x.seed), (&y.name, y.seed));
                shared += 1;
            }
        }
    }
    assert!(shared > 10_000, "only {shared} shared observations");
    assert_eq!(identity.len(), RESIDENTS);
    let guards: HashSet<_> = [identity[&0].1, identity[&1].1].into();
    assert_eq!(guards.len(), 1, "the guards no longer look alike");
    assert_eq!(identity.values().map(|i| i.1).collect::<HashSet<_>>().len(), RESIDENTS - 1);
    for r in 0..RESIDENTS {
        assert_eq!(acts[0][&r], acts[1][&r], "clients saw different days for {}", identity[&r].0);
        assert!(acts[0][&r].contains(&Syssla::Sleep) && acts[0][&r].contains(&Syssla::Walk));
    }
    println!("{name}: {shared} shared observations, worst excess {worst:.4} m, longest disagreement {longest:?}");
}

#[test]
fn two_clients_share_a_full_day() {
    full_day("day", &[], 20.);
}

/// The same day with the world split over two server processes.
#[test]
fn two_clients_share_a_full_day_on_two_nodes() {
    full_day("nodes", &["--nodes", "2"], 12.);
}

/// Meet the weaver on the road, ask something, close the game, open it again,
/// then pull the plug on the next walk. Nobody jumps and the chat is kept.
#[test]
fn a_restart_in_the_middle_of_a_commute_keeps_place_and_interruption() {
    let mut world = World::new("restart");
    let start = (MIDNIGHT + 5. * 60. + 52.).to_string();
    world.start(&["--start-time", &start]);
    let mut clients = [world.login("Passer By")];
    let weaver = 1u64 << 63 | 1 << 55 | 7;
    let flat = |p: Vec3| vec2(p.x, p.z);
    let mut spoken = false;
    until(&mut clients, "a word with the weaver", |c| {
        let s = &mut c[0];
        for m in std::mem::take(&mut s.ut) {
            if let TillKlient::Tal { vem, nyckel } = m {
                assert_eq!((vem.as_str(), nyckel.as_str()), ("Sib Rowe", "kettle_7_walk"));
                spoken = true;
            }
        }
        if spoken {
            return None;
        }
        let Some(g) = s.andra.get(&weaver) else { return Some(Indata::default()) };
        let me = flat(s.jag.kropp.pos);
        let near = me.distance(flat(g.r.pos)) < 1.8;
        // Stand by the road beyond the fire until the weaver comes past.
        let meet = if g.r.pos.z > by(0).y - 14. { flat(g.r.pos) } else { by(0) + vec2(6.5, 9.) };
        let dir = if near { Vec2::ZERO } else { (meet - me).clamp_length_max(1.) };
        let press = near && g.ser.bo.unwrap().syssla == Syssla::Walk && s.tick % 2 == 0;
        Some(Indata { dir, yaw: 0., knappar: if press { knapp::ANVAND } else { 0 }, ..Default::default() })
    });
    let since = Instant::now();
    until(&mut clients, "two seconds of conversation", |_| (since.elapsed() < Duration::from_secs(2)).then_some(Indata::default()));
    let snapshot = |s: &Session| -> BTreeMap<usize, Seen> {
        s.andra
            .iter()
            .filter_map(|(&id, g)| {
                let bo = g.ser.bo?;
                Some((slot(id)?, Seen { pos: g.r.pos, name: g.ser.namn.clone(), seed: bo.seed, act: bo.syssla }))
            })
            .collect()
    };
    assert_eq!(snapshot(&clients[0])[&7].act, Syssla::Talk);
    assert!(snapshot(&clients[0]).values().filter(|x| x.act == Syssla::Walk).count() >= 1);

    for crash in [false, true] {
        let (before, t0) = (snapshot(&clients[0]), clients[0].tid());
        assert_eq!(before.len(), RESIDENTS);
        drop(clients);
        if crash { world.crash() } else { world.stop() }
        world.start(&[]);
        clients = [world.login("Passer By")];
        until(&mut clients, "all twelve again", |c| (!everyone(&c[0])).then_some(Indata::default()));
        let (after, t1) = (snapshot(&clients[0]), clients[0].tid());
        println!("restart, crash {crash}: world time {t0:.1} to {t1:.1}");
        assert!((-6. ..30.).contains(&(t1 - t0)), "time moved {}", t1 - t0);
        for (r, x) in &before {
            let y = &after[r];
            assert_eq!((&x.name, x.seed), (&y.name, y.seed));
            let moved = x.pos.distance(y.pos);
            // The two readings of world time can each be a few ticks old.
            let limit = WALK * ((t1 - t0).abs() as f32 + 0.25) + 0.1;
            assert!(moved <= limit, "{} moved {moved:.2} m in {:.2} s", x.name, t1 - t0);
        }
        if !crash {
            // Eight seconds of standing still survive two seconds in and a restart.
            assert_eq!(after[&7].act, Syssla::Talk, "the interruption was forgotten");
            assert!(before[&7].pos.distance(after[&7].pos) < 0.3);
            let mut stood = after[&7].pos;
            until(&mut clients, "the weaver walks on", |c| {
                let x = &snapshot(&c[0])[&7];
                if x.act == Syssla::Talk {
                    assert!(x.pos.distance(stood) < 0.3);
                    stood = x.pos;
                }
                (x.act != Syssla::Walk).then_some(Indata::default())
            });
        }
    }
    until(&mut clients, "the weaver reaches the loom", |c| {
        (snapshot(&c[0])[&7].act != Syssla::Weave).then_some(Indata::default())
    });
    let loom = by(0) + vec2(5.5, 35.);
    assert!(flat(snapshot(&clients[0])[&7].pos).distance(loom) < 1.6);
}
