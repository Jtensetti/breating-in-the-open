//! Två vanliga nätklienter. Samma start, indata, sparning och omstart som
//! vid spel på en egen dator. Inga testkommandon eller satta spelarpositioner.
use karna::back::Grepp;
use karna::kropp::{Indata, knapp};
use karna::session::Session;
use karna::varld::Varld;
use karna::{DT, Vec2, vec2};
use std::net::{TcpListener, UdpSocket};
use std::path::Path;
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::time::{Duration, Instant};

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
        panic!("egen server avslutades inte");
    }
}

fn fri_port() -> u16 {
    for _ in 0..32 {
        let tcp = TcpListener::bind("127.0.0.1:0").unwrap();
        let p = tcp.local_addr().unwrap().port();
        if p < 65532 && (p..=p + 2).all(|n| UdpSocket::bind(("0.0.0.0", n)).is_ok()) {
            return p;
        }
    }
    panic!("hittade ingen ledig provport")
}

impl Varv {
    fn ny(fil: &Path) -> Self {
        let p = fri_port();
        let adress = format!("127.0.0.1:{p}");
        let server = Command::new(env!("CARGO_BIN_EXE_server"))
            .args(["varld", "--med-foralder", "--port", &p.to_string(), "--fil"])
            .arg(fil).stdin(Stdio::piped()).spawn().unwrap();
        let par = ["Aster", "Briar"].map(|namn| Session::ny(
            &adress, namn, "provvarld", Rc::new(Varld::ny())).unwrap());
        let mut v = Self { server, par };
        v.tills(8., |p| p.iter().all(|s| s.har && s.back.is_some()));
        assert_ne!(v.par[0].id, v.par[1].id);
        v
    }

    fn steg(&mut self, dir: Vec2, knappar: u16) {
        self.par[0].steg(Indata { dir, knappar, yaw: std::f32::consts::PI, ..Default::default() });
        self.par[1].steg(Indata::default());
        std::thread::sleep(Duration::from_secs_f32(DT));
        for s in &mut self.par {
            s.las();
            assert!(s.nekad.is_empty(), "{}", s.nekad);
        }
    }

    fn tills(&mut self, sek: f32, villkor: impl Fn(&[Session; 2]) -> bool) {
        for _ in 0..(sek / DT) as usize {
            self.steg(Vec2::ZERO, 0);
            if villkor(&self.par) { return; }
        }
        let s = &self.par[0];
        panic!("tiden gick ut. {:?}, {:?}, {:?}", s.fas, s.jag.kropp.pos, s.back);
    }

    fn ga(&mut self, mal: Vec2) {
        for _ in 0..150 {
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
    let dir = std::env::temp_dir().join(format!("veyr-kites-end-{}-{}", std::process::id(), fri_port()));
    std::fs::create_dir(&dir).unwrap();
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
    // Samma grepp efter ett avbrott längre än den gamla periodiska
    // nollställningen. Inget andra grepp får släppa stenen.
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
    v.steg(Vec2::ZERO, knapp::UT);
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
