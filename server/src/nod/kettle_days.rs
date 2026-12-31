//! Whole days in Old Kettle on real workers: 1,440 world seconds, 43,200
//! ticks, with and without anyone watching. The workers run their ordinary
//! loop. Only the wall clock is missing.
use super::*;
use crate::innehall::kettle::{DAY, Hold, PEOPLE, RESIDENTS, clock, id, slot};
use karna::kropp::WALK;
use karna::varld::by;
use karna::varld::kettle::{Place, spot};

const DT: f64 = karna::DT as f64;
/// One game day at 30 ticks a second.
const TICKS: u64 = DAY as u64 * 30;
/// Midnight in Veyr on an ordinary day of the public calendar.
fn midnight() -> f64 {
    let t = 1_798_675_200.;
    t - clock(t)
}
fn worker(n: u32, tid: f64) -> Nod {
    let mut nod = Nod::ny("127.0.0.1:0", 0, "", "127.0.0.1");
    nod.fran_hjarta(FranHjarta::Du { nod: n });
    nod.hforsok = Instant::now() + Duration::from_secs(9999);
    nod.sim.tid = tid;
    nod
}
fn own(nod: &mut Nod, mut who: impl FnMut(Cell) -> u32) {
    for x in -12i16..=12 {
        for z in -4i16..=20 {
            let c = Cell { rum: 0, under: false, x, z };
            nod.sim.agare.insert(agarfack(c), who(c));
        }
    }
}
fn square() -> Vec3 {
    vec3(by(0).x + 2., 10., by(0).y + 9.)
}
/// Twice the view distance away from the village.
fn away() -> Vec3 {
    let p = vec2(-420., 570.);
    vec3(p.x, karna::varld::hojd(p.x, p.y), p.y)
}
fn watcher(nod: &mut Nod, who: u64, pos: Vec3) {
    let mut e = Varelse::ny(who, Sort::Spelare, 0, pos);
    e.sp = Some(Box::new(Sp::ny(JagMer::default(), 1, 1, who + 100)));
    e.hp = e.maxhp;
    nod.sim.lagg_till(e);
}
fn put(nod: &mut Nod, who: u64, pos: Vec3) {
    let i = nod.sim.ix[&who];
    let e = &mut nod.sim.v[i];
    e.k = karna::kropp::Kropp { pos, ork: 100., ..Default::default() };
    e.hp = e.maxhp;
}
fn tick(nod: &mut Nod) {
    nod.varv();
}

#[derive(Clone, Copy, Debug, PartialEq)]
struct Seen {
    pos: Vec3,
    act: Syssla,
    seed: u32,
}
fn seen(nod: &Nod) -> HashMap<usize, Seen> {
    let mut v = HashMap::new();
    for e in &nod.sim.v {
        if let Some(s) = slot(e.id) {
            let bo = e.stat.bo.unwrap();
            assert_eq!(e.stat.namn, PEOPLE[s].name);
            assert_eq!(e.sort, PEOPLE[s].sort);
            let old = v.insert(s, Seen { pos: e.k.pos, act: bo.syssla, seed: bo.seed });
            assert!(old.is_none(), "two bodies for {}", PEOPLE[s].name);
        }
    }
    v
}

/// Everything a day must hold, whoever is watching.
#[derive(Default)]
struct Diary {
    last: HashMap<usize, (f64, Vec3)>,
    seeds: HashMap<usize, u32>,
    reached: HashSet<(usize, String)>,
    worst: f32,
    crossings: usize,
}
impl Diary {
    /// 2. No movement beyond allowed speed times elapsed world time plus 0.1 m.
    fn note(&mut self, tid: f64, now: &HashMap<usize, Seen>) {
        for (&s, x) in now {
            if let Some((t, p)) = self.last.insert(s, (tid, x.pos)) {
                let extra = p.distance(x.pos) - WALK * (tid - t) as f32;
                self.worst = self.worst.max(extra);
                assert!(extra <= 0.1, "{} moved {extra:.3} m too far in {:.3} s", PEOPLE[s].name, tid - t);
                self.crossings += usize::from(Cell::vid(0, p) != Cell::vid(0, x.pos));
            }
            let seed = *self.seeds.entry(s).or_insert(x.seed);
            assert_eq!((seed, x.seed), (PEOPLE[s].seed, PEOPLE[s].seed));
            for stop in crate::innehall::kettle::day(s) {
                if stop.act == x.act && spot(stop.place).0.distance(x.pos) < 0.1 {
                    self.reached.insert((s, format!("{:?}", stop.place)));
                }
            }
        }
    }
    /// 7. Every bed, stove, post and workplace was reached on foot.
    fn complete(&self) {
        for s in 0..RESIDENTS {
            for stop in crate::innehall::kettle::day(s) {
                let place = format!("{:?}", stop.place);
                assert!(self.reached.contains(&(s, place.clone())), "{} never reached {place}", PEOPLE[s].name);
            }
        }
        assert!(self.crossings > 0, "nobody crossed a cell border");
    }
}
/// 6. Someone in the flesh stands guard, on duty and at the post.
fn guarded(now: &HashMap<usize, Seen>) -> bool {
    (0..2).any(|g| {
        now.get(&g).is_some_and(|x| {
            x.act == Syssla::Guard && x.pos.distance(spot(Place::Post(g as u8)).0) < 0.35
        })
    })
}
/// 4. Two uninterrupted accounts of the same moment.
fn agree(t: f64, a: &HashMap<usize, Seen>, b: &HashMap<usize, Seen>, worst: &mut f32) {
    for s in 0..RESIDENTS {
        let (x, y) = (a[&s], b[&s]);
        let d = x.pos.distance(y.pos);
        *worst = worst.max(d);
        assert!(d < 0.5, "{} differs {d:.2} m at {:.1}", PEOPLE[s].name, clock(t));
        assert_eq!((x.act, x.seed), (y.act, y.seed), "{} at {:.1}", PEOPLE[s].name, clock(t));
    }
}
fn settle(nod: &mut Nod) {
    for _ in 0..16 {
        tick(nod);
    }
}

/// The reference: one player stands on the square from midnight to midnight.
fn observed_day() -> &'static Vec<HashMap<usize, Seen>> {
    static DAY1: std::sync::OnceLock<Vec<HashMap<usize, Seen>>> = std::sync::OnceLock::new();
    DAY1.get_or_init(|| {
        let mut nod = worker(1, midnight());
        own(&mut nod, |_| 1);
        watcher(&mut nod, 7, square());
        settle(&mut nod);
        let mut diary = Diary::default();
        let mut log = vec![];
        for n in 16..TICKS + 32 {
            let now = seen(&nod);
            assert_eq!(now.len(), RESIDENTS, "someone is missing at {}", clock(nod.sim.tid));
            assert!(guarded(&now), "empty post at {}", clock(nod.sim.tid));
            diary.note(nod.sim.tid, &now);
            // Once a second, on the whole tick.
            if n % 30 == 0 {
                log.push(now);
            }
            tick(&mut nod);
            put(&mut nod, 7, square());
        }
        diary.complete();
        println!("Observed day: {} seconds, worst excess {:.4} m, {} border crossings", log.len(), diary.worst, diary.crossings);
        log
    })
}
fn index(tid: f64) -> usize {
    // The reference stores tick 30, 60, 90 ... after midnight.
    ((tid - midnight()) / DT).round() as usize / 30 - 1
}

#[test]
fn a_full_day_observed() {
    assert!(observed_day().len() >= DAY as usize);
}

#[test]
fn a_full_day_unobserved_matches_the_observed_one() {
    let log = observed_day();
    let mut nod = worker(1, midnight());
    own(&mut nod, |_| 1);
    watcher(&mut nod, 7, away());
    let (mut looks, mut worst) = (0, 0.);
    for n in 1..=TICKS {
        tick(&mut nod);
        put(&mut nod, 7, away());
        // Nobody is near the village, so nobody has a body there.
        assert!(seen(&nod).is_empty(), "bodies without a witness");
        if n % (30 * 20) == 0 {
            // What would a traveller arriving this instant meet?
            let tid = nod.sim.tid;
            let met: HashMap<_, _> = (0..RESIDENTS)
                .map(|s| {
                    let e = nod.sim.resident_body(s);
                    let bo = e.stat.bo.unwrap();
                    (s, Seen { pos: e.k.pos, act: bo.syssla, seed: bo.seed })
                })
                .collect();
            assert!(guarded(&met));
            agree(tid, &log[index(tid)], &met, &mut worst);
            looks += 1;
        }
    }
    assert_eq!(looks, 72);
    println!("Unobserved day: {looks} comparisons, largest difference {worst:.3} m");
}

#[test]
fn leaving_and_returning_thirty_times_in_a_day() {
    let log = observed_day();
    let mut nod = worker(1, midnight());
    own(&mut nod, |_| 1);
    watcher(&mut nod, 7, square());
    settle(&mut nod);
    let mut diary = Diary::default();
    let (mut returns, mut worst, mut near, mut compared) = (0, 0., true, 0);
    for n in 16..TICKS {
        let there = n / (30 * 24) % 2 == 0;
        if there && !near {
            returns += 1;
        }
        let since = n % (30 * 24);
        near = there;
        let now = seen(&nod);
        // The loading loop runs twice a second.
        if there && since > 16 {
            assert_eq!(now.len(), RESIDENTS);
            assert!(guarded(&now));
            if n % 30 == 0 {
                agree(nod.sim.tid, &log[index(nod.sim.tid)], &now, &mut worst);
                compared += 1;
            }
        } else if !there && since > 32 {
            assert!(now.is_empty());
        }
        diary.note(nod.sim.tid, &now);
        tick(&mut nod);
        put(&mut nod, 7, if there { square() } else { away() });
    }
    assert!(returns >= 29);
    println!("{returns} returns, {compared} comparisons, largest difference {worst:.3} m, worst excess {:.4} m", diary.worst);
}

fn pair(tid: f64, split: fn(Cell) -> u32) -> (Nod, Nod) {
    let (mut a, mut b) = (worker(1, tid), worker(2, tid));
    own(&mut a, split);
    own(&mut b, split);
    let (to_a, to_b) = (a.meshadr.clone(), b.meshadr.clone());
    for (from, n, to) in [(&mut a, 2, to_b), (&mut b, 1, to_a)] {
        let link = koppla::<Mesh, H>(TcpStream::connect(&to).unwrap(), from.tx.clone(), |_| H::Mesh(u32::MAX, None));
        link.skicka(&Mesh::Hej(from.id));
        from.roren.insert(n, (to, link));
    }
    (a, b)
}
/// Wait until what one worker sent has reached the other one's queue.
fn flush(nod: &mut Nod, wanted: impl Fn(&Mesh) -> bool) {
    let until = Instant::now() + Duration::from_secs(5);
    loop {
        match nod.ko.recv_timeout(Duration::from_millis(500)) {
            Ok(H::Mesh(n, Some(m))) => {
                let last = wanted(&m);
                nod.fran_mesh(n, m);
                if last {
                    return;
                }
            }
            Ok(_) => {}
            Err(_) => assert!(Instant::now() < until, "nothing arrived"),
        }
    }
}

/// Two workers share the village along x=0, then trade halves at noon.
#[test]
fn a_full_day_across_a_node_handoff() {
    let log = observed_day();
    let split = |c: Cell| if c.x < 0 { 1 } else { 2 };
    let swapped = |c: Cell| if c.x < 0 { 2 } else { 1 };
    let (mut a, mut b) = pair(midnight(), split);
    // One witness on each side keeps both halves awake.
    let sides = [square() - Vec3::X * 12., square() + Vec3::X * 12.];
    watcher(&mut a, 7, sides[0]);
    watcher(&mut b, 8, sides[1]);
    let mark = |n: u64, from: &Nod, to: u32| {
        // A sentinel with this tick's number follows the tick's messages.
        from.roren[&to].1.skicka(&Mesh::Effekter(vec![crate::sim::Effekt {
            mal: u64::MAX - n, av: 0, part: None, sort: Sort::Spelare, skada: 0., tyngd: 0., el: None,
            knuff: Vec3::ZERO, kraft: 0., knut: false, hopp: 0, lyft: false,
        }]));
    };
    let mut diary = Diary::default();
    let (mut handoffs, mut worst) = (0, 0.);
    let mut homes: HashMap<usize, u32> = HashMap::new();
    for n in 1..TICKS {
        tick(&mut a);
        tick(&mut b);
        mark(n, &a, 2);
        mark(n, &b, 1);
        let done = move |m: &Mesh| matches!(m, Mesh::Effekter(v) if v.iter().any(|e| e.mal == u64::MAX - n));
        flush(&mut a, done);
        flush(&mut b, done);
        for (nod, who, side) in [(&mut a, 7, usize::from(n > 21_600)), (&mut b, 8, usize::from(n <= 21_600))] {
            nod.sim.eff.clear();
            put(nod, who, sides[side]);
        }
        if n == 21_600 {
            // The witnesses have no client socket. Seat them again rather
            // than let the worker time out a silent connection.
            for nod in [&mut a, &mut b] {
                own(nod, swapped);
            }
            put(&mut a, 7, sides[1]);
            put(&mut b, 8, sides[0]);
        }
        if n < 20 {
            continue;
        }
        let (left, right) = (seen(&a), seen(&b));
        let mut all = left.clone();
        for (s, x) in right {
            assert!(all.insert(s, x).is_none(), "{} is on both workers at tick {n}", PEOPLE[s].name);
        }
        assert_eq!(all.len(), RESIDENTS, "missing {:?} at tick {n}", (0..RESIDENTS).filter(|s| !all.contains_key(s)).map(|s| PEOPLE[s].name).collect::<Vec<_>>());
        assert!(guarded(&all));
        diary.note(a.sim.tid, &all);
        for &s in all.keys() {
            let owner = if left.contains_key(&s) { 1 } else { 2 };
            handoffs += usize::from(homes.insert(s, owner).is_some_and(|old| old != owner));
        }
        if n % 30 == 0 {
            agree(a.sim.tid, &log[index(a.sim.tid)], &all, &mut worst);
        }
    }
    diary.complete();
    assert!(handoffs >= 24, "only {handoffs} handoffs");
    println!("{handoffs} handoffs, largest difference {worst:.3} m, worst excess {:.4} m", diary.worst);
}

/// If both sides of a border raise the same person, one body goes.
#[test]
fn clocks_apart_at_a_border_leave_one_body() {
    let (mut a, mut b) = pair(midnight(), |c| if c.x < 0 { 1 } else { 2 });
    for n in [&mut a, &mut b] {
        let e = n.sim.resident_body(7);
        n.sim.lagg_till(e);
        n.sim.bygg_syn();
    }
    let mine: Vec<_> = a.sim.syn.iter().map(|s| s.s.clone()).collect();
    let yours: Vec<_> = b.sim.syn.iter().map(|s| s.s.clone()).collect();
    a.fran_mesh(2, Mesh::Spoken(yours));
    b.fran_mesh(1, Mesh::Spoken(mine));
    assert!(a.sim.ix.contains_key(&id(7)) && !b.sim.ix.contains_key(&id(7)));
    assert!(b.sim.spoken.contains_key(&id(7)));
}

/// A chat on the road: the walk stops, the coordinator hears of it, the
/// resident turns to the speaker and still gets to work.
#[test]
fn a_player_can_stop_a_resident_on_the_road_for_a_few_words() {
    let mut nod = worker(1, midnight() + 5. * 60. + 54.);
    own(&mut nod, |_| 1);
    watcher(&mut nod, 7, square());
    for _ in 0..30 * 14 {
        tick(&mut nod);
        put(&mut nod, 7, square());
    }
    let weaver = id(7);
    let at = |nod: &Nod| nod.sim.v[nod.sim.ix[&weaver]].clone();
    let p = at(&nod).k.pos;
    assert_eq!(at(&nod).stat.bo.unwrap().syssla, Syssla::Walk);
    let ask = |nod: &mut Nod, p: Vec3| {
        put(nod, 7, p + vec3(1.2, 0., 0.));
        let i = nod.sim.ix[&7];
        nod.sim.v[i].ind.knappar = knapp::ANVAND;
        tick(nod);
        nod.sim.v[nod.sim.ix[&7]].ind = Indata::default();
    };
    // Look for the reply before the node hands it to the client.
    ask(&mut nod, p);
    for _ in 0..60 {
        tick(&mut nod);
    }
    let e = at(&nod);
    assert_eq!(e.stat.bo.unwrap().syssla, Syssla::Talk);
    assert!(e.k.pos.distance(p) < 0.5);
    let eyes = vec2(e.yaw.sin(), e.yaw.cos());
    let d = nod.sim.v[nod.sim.ix[&7]].k.pos - e.k.pos;
    assert!(eyes.dot(vec2(d.x, d.z).normalize()) > 0.95, "not facing the speaker");
    let h: Hold = nod.sim.kettle.holds[0];
    assert!(h.slot == 7 && h.to - h.from <= 8.01);
    put(&mut nod, 7, square());
    for _ in 0..30 * 70 {
        tick(&mut nod);
        put(&mut nod, 7, square());
    }
    assert_eq!(at(&nod).stat.bo.unwrap().syssla, Syssla::Weave);
}

/// Blows, fire and wind do not move or hurt the pilot residents.
#[test]
fn a_blow_cannot_move_or_kill_a_resident() {
    let mut nod = worker(1, midnight() + 600.);
    own(&mut nod, |_| 1);
    watcher(&mut nod, 7, square());
    settle(&mut nod);
    let before = nod.sim.v[nod.sim.ix[&id(5)]].clone();
    nod.sim.eff.push(crate::sim::Effekt {
        mal: id(5), av: 7, part: None, sort: Sort::Spelare, skada: 9999., tyngd: 9.,
        el: Some(karna::kemi::El::Eld), knuff: Vec3::X * 30., kraft: 9., knut: false, hopp: 0, lyft: false,
    });
    for _ in 0..90 {
        tick(&mut nod);
    }
    let e = &nod.sim.v[nod.sim.ix[&id(5)]];
    assert!(e.hp == before.hp && e.k.pos.distance(before.k.pos) < 0.05);
}
