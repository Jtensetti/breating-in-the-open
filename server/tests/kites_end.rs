//! Two ordinary network clients. The same start, input, saving and restart as
//! when playing on your own computer. No test commands or set player positions.
use karna::back::Grepp;
use karna::kropp::{Indata, knapp};
use karna::session::Session;
use karna::varld::Varld;
use karna::{DT, Vec2, vec2};
use std::net::{TcpListener, UdpSocket};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::sync::atomic::{AtomicU32, Ordering};
use std::time::{Duration, Instant};

/// One start at a time. macOS marks a new pipe private in a second step, and a
/// server started in between would keep a neighbour's input open past its end.
static STARTING: std::sync::Mutex<()> = std::sync::Mutex::new(());

struct Varv {
    server: Child,
    par: [Session; 2],
}

impl Drop for Varv {
    fn drop(&mut self) {
        drop(self.server.stdin.take());
        let start = Instant::now();
        while start.elapsed() < Duration::from_secs(3) {
            if self.server.try_wait().unwrap().is_some() { return; }
            std::thread::sleep(Duration::from_millis(10));
        }
        let _ = self.server.kill();
        let _ = self.server.wait();
        panic!("Local server did not stop within three seconds");
    }
}

fn test_dir(scenario: &str) -> PathBuf {
    for id in 0..100 {
        let dir = std::env::temp_dir().join(format!("veyr-{scenario}-{}-{id}", std::process::id()));
        match std::fs::create_dir(&dir) {
            Ok(()) => return dir,
            Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(e) => panic!("Could not create fixture directory: {e}"),
        }
    }
    panic!("Could not allocate a new directory for {scenario}")
}

fn reserve_ports() -> (u16, UdpSocket) {
    // macOS may assign consecutive ephemeral TCP ports, but each world
    // needs its neighbour for the worker. Reserve a third port through
    // login so other suites can see the claim before the child binds.
    static NEXT: AtomicU32 = AtomicU32::new(0);
    for _ in 0..64 {
        let slot = std::process::id()
            .wrapping_mul(97)
            .wrapping_add(NEXT.fetch_add(1, Ordering::Relaxed))
            % 2048;
        let p = 10_000 + 3 * slot as u16;
        if let Ok(lease) = UdpSocket::bind(("0.0.0.0", p + 2))
            && TcpListener::bind(("127.0.0.1", p)).is_ok()
            && (p..=p + 1).all(|n| UdpSocket::bind(("0.0.0.0", n)).is_ok())
        {
            return (p, lease);
        }
    }
    panic!("Could not find available ports for the test world")
}

impl Varv {
    fn ny(fil: &Path) -> Self {
        let (p, lease) = reserve_ports();
        let adress = format!("127.0.0.1:{p}");
        let one = STARTING.lock().unwrap_or_else(|e| e.into_inner());
        let server = Command::new(env!("CARGO_BIN_EXE_server"))
            .args(["varld", "--med-foralder", "--port", &p.to_string(), "--fil"])
            .arg(fil).stdin(Stdio::piped()).spawn().unwrap();
        drop(one);
        let par = ["Aster", "Briar"].map(|namn| Session::ny(
            &adress, namn, "provvarld", Rc::new(Varld::ny())).unwrap());
        let mut v = Self { server, par };
        v.tills(8., |p| p.iter().all(|s| s.har && s.back.is_some()));
        drop(lease);
        assert_ne!(v.par[0].id, v.par[1].id);
        v
    }

    fn steg(&mut self, dir: Vec2, knappar: u16) {
        self.steg_par([Indata { dir, knappar, yaw: std::f32::consts::PI, ..Default::default() }, Indata::default()]);
    }

    fn steg_par(&mut self, indata: [Indata; 2]) {
        for (s, i) in self.par.iter_mut().zip(indata) {
            // A bystander can catch a flask and move away before the timeout.
            if i.knappar & knapp::BRUKA != 0 {
                let nearby = s.andra.values()
                    .filter(|g| g.r.pos.distance(s.jag.kropp.pos) < 5.)
                    .map(|g| (&g.ser.namn, g.ser.sort, g.r.pos))
                    .collect::<Vec<_>>();
                eprintln!("{} used a tool at tick {} near {nearby:?}", s.namn, s.tick);
            }
            s.steg(i);
        }
        std::thread::sleep(Duration::from_secs_f32(DT));
        for s in &mut self.par {
            s.las();
            assert!(s.nekad.is_empty(), "{}", s.nekad);
        }
    }

    #[track_caller]
    fn tills(&mut self, sek: f32, villkor: impl Fn(&[Session; 2]) -> bool) {
        for _ in 0..(sek / DT) as usize {
            self.steg(Vec2::ZERO, 0);
            if villkor(&self.par) { return; }
        }
        for s in &self.par {
            use karna::proto::{Hande, TillKlient};
            let events = s.ut.iter().filter(|m| matches!(m, TillKlient::Hande(
                Hande::Puff { .. } | Hande::Stopp { .. } | Hande::Traff { .. }
            ))).collect::<Vec<_>>();
            eprintln!("{} tick {} at {:?}, {:?}, kit {:?}, fields {:?}, events {:?}",
                s.namn, s.tick, s.jag.kropp.pos, s.fas, s.jag.kit, s.falt, events);
        }
        panic!("Timed out after {sek}s. Brook state {:?}", self.par[0].back);
    }

    fn ga(&mut self, mal: Vec2) {
        let start = self.par[0].forutsag().kropp.pos;
        let walk = vec2(start.x, start.z).distance(mal) / karna::kropp::JOG;
        for _ in 0..((walk + 2.0) / DT).ceil() as usize {
            let p = self.par[0].forutsag().kropp.pos;
            let d = mal - vec2(p.x, p.z);
            self.steg((d * 1.8).clamp_length_max(1.), 0);
            if d.length() < 0.22 {
                for _ in 0..5 { self.steg(Vec2::ZERO, 0); }
                return;
            }
        }
        panic!("kom inte till {mal:?} från {:?}", self.par[0].jag.kropp.pos);
    }
}

#[test]
fn tva_spelare_ser_samma_sten_och_samma_slag() {
    let dir = test_dir("kites-end");
    let fil = dir.join("prov.varld");
    let mut v = Varv::ny(&fil);
    let id = v.par[0].id;
    assert!(v.par[0].jag.kropp.yaw.cos() < -0.99);
    let t = v.par[0].tid().rem_euclid(1440.);
    assert!((45.0..55.0).contains(&t), "{t}");
    v.ga(vec2(115., 310.5));
    let s = &v.par[0];
    let g = s.back.unwrap().grepp(id, s.jag.kropp.pos);
    let Some(Grepp::Ta(n @ 0..=2)) = g else { panic!("fel grepp {g:?} vid {:?}", s.jag.kropp.pos) };
    v.steg(Vec2::ZERO, knapp::ANVAND);
    // The same grip after a break longer than the old periodic
    // reset. No second grip may let go of the stone.
    std::thread::sleep(Duration::from_millis(780));
    for _ in 0..8 { v.steg(Vec2::ZERO, knapp::ANVAND); }
    v.tills(3., |p| p.iter().all(|s| s.back.unwrap().bar_sten(id)));
    v.ga(vec2(116.3, 298.3));
    v.steg(Vec2::ZERO, knapp::ANVAND);
    v.tills(3., |p| p.iter().all(|s| s.back.unwrap().vikt == Some(n)));
    v.steg(Vec2::ZERO, knapp::ANVAND);
    v.tills(3., |p| p.iter().all(|s| s.back.unwrap().bar_sten(id)));
    v.ga(vec2(115., 302.));
    v.steg(Vec2::ZERO, knapp::ANVAND);
    v.tills(3., |p| p.iter().all(|s| !s.back.unwrap().bar_sten(id)));
    let fore = v.par[0].back.unwrap().slag;
    assert_eq!(v.par[0].jag.kit.valt, 0);
    v.steg(Vec2::ZERO, knapp::BYT);
    std::thread::sleep(Duration::from_millis(780));
    for _ in 0..8 { v.steg(Vec2::ZERO, knapp::BYT); }
    v.tills(3., |p| p[0].jag.kit.valt == 1 && p[1].andra.values().any(|g| g.ser.id == id && g.r.verktyg() == 1 && g.r.sparr().is_none()));
    // The bell hangs well overhead on its brow. Aim up at the clapper.
    let p = v.par[0].forutsag().kropp.pos;
    let aim = karna::back::AXEL - karna::Vec3::Y * (karna::back::ARM + 1.14) - p;
    v.steg_par([Indata { knappar: knapp::BRUKA, yaw: std::f32::consts::PI, pitch: aim.y.atan2(-aim.z), ..Default::default() }, Indata::default()]);
    v.tills(3., |p| p.iter().all(|s| s.back.unwrap().slag > fore));
    let slag = v.par[0].back.unwrap();
    assert_eq!(slag.tid_slag, v.par[1].back.unwrap().tid_slag);
    let t = v.par[0].tid();
    drop(v);
    let ny = Varv::ny(&fil);
    assert_eq!(ny.par[0].id, id);
    assert_eq!(ny.par[0].back.unwrap().tid_slag, slag.tid_slag);
    let dt = ny.par[0].tid() - t;
    assert!((-0.15..5.0).contains(&dt), "tidshopp {dt}");
    drop(ny);
    std::fs::remove_dir_all(dir).unwrap();
}

/// Wait for the wind to stop and hang one of the heavy stones of the shore on the line.
/// The only input is movement and two presses on Use. No bellows or other equipment.
#[test]
fn klockan_ringer_med_bara_sten_och_lina() {
    let dir = test_dir("rope");
    let mut v = Varv::ny(&dir.join("prov.varld"));
    let id = v.par[0].id;
    let sten = v.par[0].back.unwrap().stenar[2];
    v.ga(vec2(sten.x, sten.z));
    let grepp = |s: &Session| s.back.unwrap().grepp(id, s.jag.kropp.pos);
    assert_eq!(grepp(&v.par[0]), Some(Grepp::Ta(2)));
    v.steg(Vec2::ZERO, knapp::ANVAND);
    v.tills(3., |p| p.iter().all(|s| s.back.unwrap().bar_sten(id)));
    v.ga(vec2(116.3, 298.3));
    // Just as the bowl begins to show a new direction. No wind in the pendulum.
    v.tills(35., |p| {
        let signal = karna::varld::vindvarsel(p[0].tid()).abs();
        (0.12..0.24).contains(&signal)
    });
    let t = v.par[0].tid();
    assert_eq!(karna::varld::andning(t), 0.);
    assert_eq!(grepp(&v.par[0]), Some(Grepp::Hang(2)));
    let fore = v.par[0].back.unwrap().slag;
    v.steg(Vec2::ZERO, knapp::ANVAND);
    v.tills(2.5, |p| p.iter().all(|s| {
        let b = s.back.unwrap();
        b.vikt == Some(2) && b.slag > fore && b.styrka > 0.
    }));
    let slag = v.par[0].back.unwrap().tid_slag;
    assert!(slag >= t && slag - t < 2.5);
    assert_eq!(karna::varld::andning(slag), 0.);
    assert_eq!(v.par[1].back.unwrap().tid_slag, slag);
    drop(v);
    std::fs::remove_dir_all(dir).unwrap();
}

/// One splash from the brook, two players on the same patch of grass. Both send
/// their request in the same client step. The server settles who reaches the water first.
#[test]
fn tva_flaskor_delar_en_skvatt() {
    use karna::kemi::{El, Falt, RUTA};
    let dir = test_dir("flask");
    let mut v = Varv::ny(&dir.join("prov.varld"));
    let vatten = |s: &Session| s.jag.kit.mangd[El::Vatten as usize];
    let blott = |s: &Session| s.falt.iter().filter_map(|(&k, &f)| (f == Falt::Blott).then_some(k)).collect::<Vec<_>>();
    v.ga(vec2(115., 307.));
    v.steg(Vec2::ZERO, knapp::FYLL);
    v.tills(3., |p| vatten(&p[0]) == 3 && vatten(&p[1]) == 0);
    v.ga(vec2(115., 317.));
    assert!(v.par.iter().all(|s| blott(s).is_empty()));
    v.steg_par([Indata { knappar: knapp::BRUKA, pitch: -1.2, ..Default::default() }, Indata::default()]);
    v.tills(3., |p| vatten(&p[0]) == 2 && blott(&p[0]).len() == 1 && blott(&p[0]) == blott(&p[1]));
    let (x, z) = blott(&v.par[0])[0];
    let mitt = vec2(x as f32 + 0.5, z as f32 + 0.5) * RUTA;
    // One side each in the same tile, far from every other source of water.
    v.ga(mitt + vec2(0.55, 0.));
    v.par.swap(0, 1);
    v.ga(mitt - vec2(0.55, 0.));
    v.par.swap(0, 1);
    v.tills(3., |p| p.iter().all(|s| {
        let q = s.jag.kropp.pos;
        blott(s) == [(x, z)] && (q.x / RUTA).floor() as i32 == x && (q.z / RUTA).floor() as i32 == z
    }));
    let ta = Indata { knappar: knapp::FYLL, ..Default::default() };
    v.steg_par([ta, ta]);
    v.tills(3., |p| p.iter().all(|s| blott(s).is_empty()) && vatten(&p[0]) + vatten(&p[1]) >= 3);
    for _ in 0..3 {
        v.steg_par([ta, ta]);
        for _ in 0..6 { v.steg(Vec2::ZERO, 0); }
        assert!(v.par.iter().all(|s| blott(s).is_empty()));
        assert!(matches!((vatten(&v.par[0]), vatten(&v.par[1])), (3, 0) | (2, 1)));
    }
    drop(v);
    std::fs::remove_dir_all(dir).unwrap();
}

/// Two different hands and three tools. Both must see the water
/// turn to steam and the plume leave the old tile when the bellows move it.
#[test]
fn vatten_och_glod_fran_olika_spelare_ger_flyttbar_anga() {
    use karna::kemi::{El, Falt};
    let dir = test_dir("steam");
    let mut v = Varv::ny(&dir.join("prov.varld"));
    let vatten = |s: &Session| s.jag.kit.mangd[El::Vatten as usize];
    let glod = |s: &Session| s.jag.kit.mangd[El::Eld as usize];
    let a = (57, 159);
    let b = (57, 160);
    v.ga(vec2(115., 307.));
    v.steg(Vec2::ZERO, knapp::FYLL);
    v.tills(3., |p| vatten(&p[0]) == 3 && p[0].jag.kit.valt == 3);
    v.ga(vec2(115., 317.45));
    v.par.swap(0, 1);
    v.ga(vec2(121., 307.));
    v.ga(vec2(126., 297.5));
    v.steg(Vec2::ZERO, knapp::FYLL);
    v.tills(3., |p| glod(&p[0]) == 3 && p[0].jag.kit.valt == 2);
    v.ga(vec2(121., 307.));
    v.ga(vec2(115., 320.55));
    v.par.swap(0, 1);
    assert!(v.par.iter().all(|s| !s.falt.contains_key(&a) && !s.falt.contains_key(&b)));
    let ned = Indata { knappar: knapp::BRUKA, pitch: -1.2, ..Default::default() };
    v.steg_par([ned, Indata::default()]);
    v.tills(3., |p| vatten(&p[0]) == 2 && p.iter().all(|s| s.falt.get(&a) == Some(&Falt::Blott)));
    for valt in [4, 5, 0, 1] {
        v.steg(Vec2::ZERO, knapp::BYT);
        v.tills(2., |p| p[0].jag.kit.valt == valt);
    }
    v.steg_par([Indata::default(), Indata { yaw: std::f32::consts::PI, ..ned }]);
    v.tills(3., |p| glod(&p[1]) == 2 && p.iter().all(|s| s.falt.get(&a) == Some(&Falt::Anga)));
    v.tills(2., |p| p[0].jag.kit.vila <= 0.);
    v.steg_par([Indata { knappar: knapp::BRUKA, ..Default::default() }, Indata::default()]);
    v.tills(3., |p| p.iter().all(|s| !s.falt.contains_key(&a) && s.falt.get(&b) == Some(&Falt::Anga)));
    assert_eq!((vatten(&v.par[0]), glod(&v.par[0])), (2, 0));
    assert_eq!((vatten(&v.par[1]), glod(&v.par[1])), (0, 2));
    drop(v);
    std::fs::remove_dir_all(dir).unwrap();
}
