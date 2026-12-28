//! Joby Wren's commission through the server and the game's network session.
//! The fixture skips inter-island flights. Between clean server shutdowns it
//! changes only the test character's position, placing them at the centre of
//! each island. Walking, discoveries, conversations and payment are live.
use karna::data::{Sak, Sort};
use karna::kropp::{Indata, knapp};
use karna::proto::{Kmd, TillKlient};
use karna::session::Session;
use karna::uppdrag::{Spar, Svar, arbete, oplats};
use karna::varld::{OAR, Varld};
use karna::{DT, Vec3, vec2, vec3};
use std::io::{BufRead, BufReader};
use std::net::{TcpListener, UdpSocket};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::thread;
use std::time::{Duration, Instant};

const PLAYER: &str = "Perry";
const JOB: u8 = 30;
const TURNSPIT: u8 = 116;
const BREADBOARD: u8 = 117;
const BRIAR_HOOK: u8 = 133;

fn free_port() -> u16 {
    for _ in 0..32 {
        let tcp = TcpListener::bind("127.0.0.1:0").unwrap();
        let port = tcp.local_addr().unwrap().port();
        if port < 65533 && (port..=port + 2).all(|p| UdpSocket::bind(("0.0.0.0", p)).is_ok()) {
            return port;
        }
    }
    panic!("No free ports for the local test server");
}

struct Fixture(PathBuf);

impl Fixture {
    fn new() -> Self {
        let dir = std::env::temp_dir().join(format!("veyr-wayside-{}-{}", std::process::id(), free_port()));
        std::fs::create_dir(&dir).unwrap();
        Self(dir)
    }

    fn start(&mut self, island: Option<u8>) -> Server<'_> {
        let path = self.0.join("wayside.db");
        if let Some(i) = island {
            let (x, z, y, _) = OAR[i as usize];
            let pos = serde_json::to_string(&vec3(x, y, z)).unwrap();
            let db = rusqlite::Connection::open(&path).unwrap();
            let rows = db
                .execute(
                    "UPDATE kar SET data = json_set(data, '$.pos', json(?1)) WHERE namn = ?2",
                    [pos.as_str(), PLAYER],
                )
                .unwrap();
            assert_eq!(rows, 1);
        }
        let port = free_port();
        let child = Command::new(env!("CARGO_BIN_EXE_server"))
            .current_dir(&self.0)
            .args(["world", "--with-parent", "--port", &port.to_string(), "--file"])
            .arg(path)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let mut server = Server {
            child,
            port,
            _fixture: self,
        };
        let stdout = server.child.stdout.take().unwrap();
        let (send, receive) = std::sync::mpsc::channel();
        thread::spawn(move || {
            let _ = send.send(BufReader::new(stdout).lines().next().transpose());
        });
        let ready = receive
            .recv_timeout(Duration::from_secs(8))
            .expect("Server startup timed out");
        assert_eq!(ready.unwrap(), Some(format!("READY {port}")));
        server
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

struct Server<'a> {
    child: Child,
    port: u16,
    // Exclusively borrow the fixture so a running world's save cannot be changed.
    _fixture: &'a mut Fixture,
}

impl Drop for Server<'_> {
    fn drop(&mut self) {
        drop(self.child.stdin.take());
        let start = Instant::now();
        while start.elapsed() < Duration::from_secs(5) {
            if let Ok(Some(status)) = self.child.try_wait() {
                assert!(status.success() || thread::panicking(), "Server exited with {status}");
                return;
            }
            thread::sleep(Duration::from_millis(10));
        }
        let _ = self.child.kill();
        let _ = self.child.wait();
        assert!(thread::panicking(), "Server failed to stop cleanly");
    }
}

impl Server<'_> {
    fn login(&self, name: &str) -> Session {
        let address = format!("127.0.0.1:{}", self.port);
        let mut s = Session::ny(&address, name, "wayside-test", Rc::new(Varld::ny())).unwrap();
        wait(&mut s, "login and journal", |s| {
            s.har && s.mer.namn == name && s.ut.iter().any(|m| matches!(m, TillKlient::Journal(_)))
        });
        s
    }
}

fn tick(s: &mut Session, input: Indata) {
    s.steg(input);
    thread::sleep(Duration::from_secs_f32(DT));
    s.las();
    assert!(s.nekad.is_empty(), "Login failed: {}", s.nekad);
}

fn wait(s: &mut Session, label: &str, check: impl Fn(&Session) -> bool) {
    for _ in 0..(8. / DT) as usize {
        if check(s) {
            return;
        }
        tick(s, Indata::default());
    }
    panic!(
        "Timed out waiting for {label} at {:?}, journal {:?}, lamps {:?}, messages {:?}",
        s.jag.kropp.pos, s.journal, s.vmer.fyrar, s.ut
    );
}

fn walk(s: &mut Session, target: Vec3) {
    for _ in 0..(5. / DT) as usize {
        let d = target - s.forutsag().kropp.pos;
        if d.length() < 0.35 {
            wait(s, "arrival", |s| s.jag.kropp.pos.distance(target) < 0.65);
            return;
        }
        tick(
            s,
            Indata {
                dir: vec2(d.x, d.z).clamp_length_max(1.),
                ..Default::default()
            },
        );
    }
    panic!("Could not walk to {target:?} from {:?}", s.jag.kropp.pos);
}

fn inspect(s: &mut Session, island: u8) {
    let (x, z, y, _) = OAR[island as usize];
    for _ in 0..12 {
        tick(s, Indata::default());
    }
    assert!(s.jag.kropp.pos.distance(vec3(x, y, z)) < 0.5);
    assert!(
        !s.journal.minnen.contains(&Spar::O(island)),
        "Landing alone earned credit"
    );
    walk(s, oplats(island));
    wait(s, "landmark inspection", |s| {
        s.journal.minnen.contains(&Spar::O(island))
    });
}

fn talk(s: &mut Session) {
    let job = arbete(JOB).unwrap();
    assert_eq!(
        (job.namn, job.ort, job.pos),
        ("Joby Wren", "Turnspit", oplats(TURNSPIT))
    );
    walk(s, job.pos - Vec3::Z);
    wait(s, "Joby Wren", |s| {
        s.andra.values().any(|g| {
            g.ser.sort == Sort::Ledare && g.ser.namn == job.namn && g.r.pos.distance(s.jag.kropp.pos) < 2.
        })
    });
    tick(
        s,
        Indata {
            knappar: knapp::ANVAND,
            ..Default::default()
        },
    );
    wait(s, "conversation", |s| {
        s.journal.minnen.contains(&Spar::Motte(JOB))
            && s.ut.iter().any(|m| {
                matches!(m, TillKlient::Tal { vem, nyckel }
            if vem == job.namn && nyckel == "arbete_30")
            })
    });
}

fn rejected(s: &mut Session, reason: &str) {
    s.ut.clear();
    s.kmd(Kmd::Arbete {
        nr: JOB,
        svar: Svar::Lamna,
    });
    wait(s, "refused hand-in", |s| {
        s.ut.iter().any(|m| matches!(m, TillKlient::Nej(r) if r == reason))
    });
}

fn accept(s: &mut Session) {
    assert!(s.journal.aktiva.is_empty());
    s.kmd(Kmd::Arbete {
        nr: JOB,
        svar: Svar::Ta,
    });
    wait(s, "acceptance", |s| s.journal.aktiva == [JOB]);
}

#[test]
fn joby_wren_remembers_discoveries_and_lights_turnspit_once() {
    let mut fixture = Fixture::new();
    let (id, starting_balance) = {
        let server = fixture.start(None);
        let mut s = server.login(PLAYER);
        s.kmd(Kmd::ValjFolk(2));
        wait(&mut s, "character choice", |s| s.mer.valt && s.mer.folk == 2);
        (s.id, s.mer.antal(Sak::Bris))
    };
    {
        let server = fixture.start(Some(BREADBOARD));
        let mut s = server.login(PLAYER);
        assert_eq!(s.id, id);
        inspect(&mut s, BREADBOARD);
        assert!(s.journal.aktiva.is_empty() && s.journal.klara.is_empty());
        assert!(!s.journal.minnen.contains(&Spar::Motte(JOB)));
    }
    {
        let server = fixture.start(Some(TURNSPIT));
        let mut s = server.login(PLAYER);
        assert!(s.journal.minnen.contains(&Spar::O(BREADBOARD)));
        talk(&mut s);
        accept(&mut s);
        rejected(&mut s, "arbete_saknas");
        assert!(s.journal.klara.is_empty() && s.vmer.fyrar.is_empty());
        assert_eq!(s.mer.antal(Sak::Bris), starting_balance);
    }
    {
        let server = fixture.start(Some(BRIAR_HOOK));
        let mut s = server.login(PLAYER);
        assert_eq!(s.journal.aktiva, [JOB]);
        inspect(&mut s, BRIAR_HOOK);
        assert!(s.journal.minnen.contains(&Spar::O(BREADBOARD)));
        assert!(
            !s.journal.minnen.contains(&Spar::Motte(12)),
            "Unexpected credit from the alternate witness"
        );
        rejected(&mut s, "for_langt");
        assert!(s.journal.klara.is_empty() && s.vmer.fyrar.is_empty());
        s.kmd(Kmd::Arbete {
            nr: JOB,
            svar: Svar::Avsta,
        });
        wait(&mut s, "withdrawal", |s| s.journal.aktiva.is_empty());
    }
    let paid = starting_balance + 22;
    {
        let server = fixture.start(Some(TURNSPIT));
        let mut s = server.login(PLAYER);
        talk(&mut s);
        // Giving up the commission should leave both discoveries intact.
        assert!(s.journal.minnen.contains(&Spar::O(BREADBOARD)));
        assert!(s.journal.minnen.contains(&Spar::O(BRIAR_HOOK)));
        rejected(&mut s, "arbete_prata");
        accept(&mut s);
        assert_eq!(s.mer.antal(Sak::Bris), starting_balance);
        assert!(s.vmer.fyrar.is_empty());
        s.kmd(Kmd::Arbete {
            nr: JOB,
            svar: Svar::Lamna,
        });
        wait(&mut s, "payment and lamp", |s| {
            s.journal.klara == [JOB]
                && s.journal.aktiva.is_empty()
                && s.mer.antal(Sak::Bris) == paid
                && s.vmer.fyrar == [JOB]
        });
        rejected(&mut s, "arbete_klart");
    }
    // Final restart reads the untouched save, including the hand-in position.
    let server = fixture.start(None);
    let s = server.login(PLAYER);
    assert_eq!(s.id, id);
    assert!(s.jag.kropp.pos.distance(oplats(TURNSPIT)) < 2.);
    assert_eq!(s.journal.klara, [JOB]);
    assert!(s.journal.aktiva.is_empty());
    assert_eq!(s.mer.antal(Sak::Bris), paid);
    let mut observer = server.login("Petal");
    wait(&mut observer, "shared lamp", |s| s.vmer.fyrar == [JOB]);
    assert!(observer.journal.klara.is_empty() && observer.journal.aktiva.is_empty());
    assert_eq!(observer.mer.antal(Sak::Bris), starting_balance);
}
