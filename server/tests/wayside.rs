//! Quests through the real server and the game's network session.
//! The Kite's End journeys use ordinary starting positions throughout.
//! Joby's detour skips inter-island flights by moving only the test character
//! between clean shutdowns. The Inkwell starts both travellers on the bank.
//! The Windfall pair returns with earlier field observations. Conversations and payments are live.
#[path = "wayside/quays.rs"]
mod quays;
#[path = "wayside/expanse.rs"]
mod expanse;
#[path = "wayside/appearance.rs"]
mod appearance;
#[path = "wayside/relay.rs"]
mod relay;
#[path = "wayside/saddle.rs"]
mod saddle;
#[path = "wayside/inkwell.rs"]
mod inkwell;
#[path = "wayside/strait.rs"]
mod strait;
#[path = "wayside/windfall.rs"]
mod windfall;
use karna::data::{Sak, Sort};
use karna::kropp::{Indata, knapp};
use karna::proto::{Kmd, TillKlient};
use karna::session::{Fas, Session};
use karna::uppdrag::{Spar, Svar, arbete, oplats};
use karna::varld::{OAR, Varld};
use karna::{DT, Vec3, vec2, vec3};
use std::io::{BufRead, BufReader};
use std::net::{TcpListener, UdpSocket};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::slice::from_mut;
use std::sync::atomic::{AtomicU32, Ordering};
use std::thread;
use std::time::{Duration, Instant};

const PLAYER: &str = "Perry";
const MARA: u8 = 5;
const IVEN: u8 = 6;
const JOB: u8 = 30;
const TURNSPIT: u8 = 116;
const BREADBOARD: u8 = 117;
const BRIAR_HOOK: u8 = 133;

fn reserve_port() -> (u16, UdpSocket) {
    // The world needs both TCP and UDP and its worker binds the next UDP
    // port. Reserve the third port until READY so two copies of this suite
    // cannot select the same triple between the probe and child startup.
    // Stay below the usual ephemeral ranges used by the other test clients.
    static NEXT: AtomicU32 = AtomicU32::new(0);
    for _ in 0..64 {
        let slot = std::process::id()
            .wrapping_mul(97)
            .wrapping_add(NEXT.fetch_add(1, Ordering::Relaxed))
            % 4096;
        let port = 18_000 + 3 * slot as u16;
        if let Ok(lease) = UdpSocket::bind(("0.0.0.0", port + 2))
            && TcpListener::bind(("127.0.0.1", port)).is_ok()
            && (port..=port + 1).all(|p| UdpSocket::bind(("0.0.0.0", p)).is_ok())
        {
            return (port, lease);
        }
    }
    panic!("No free ports for the local test server");
}

/// One start at a time. macOS marks a new pipe private in a second step, and a
/// server started in between would keep a neighbour's input open past its end.
static STARTING: std::sync::Mutex<()> = std::sync::Mutex::new(());

struct Fixture(PathBuf);

// An archive rehearsal can opt into the unpacked server for both play and audit.
fn server_binary() -> PathBuf {
    let Some(path) = std::env::var_os("VEYR_WAYSIDE_SERVER") else {
        return PathBuf::from(env!("CARGO_BIN_EXE_server"));
    };
    let path = PathBuf::from(path);
    assert!(path.is_absolute() && path.is_file(), "Expected an absolute server path");
    path
}

impl Fixture {
    fn new() -> Self {
        static NEXT: AtomicU32 = AtomicU32::new(0);
        loop {
            let id = NEXT.fetch_add(1, Ordering::Relaxed);
            let dir = std::env::temp_dir().join(format!("veyr-wayside-{}-{id}", std::process::id()));
            match std::fs::create_dir(&dir) {
                Ok(()) => return Self(dir),
                Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => continue,
                Err(e) => panic!("Could not create fixture directory: {e}"),
            }
        }
    }

    fn audit(&self) {
        let report = Command::new(server_binary())
            .current_dir(&self.0)
            .args(["audit", "--file", "wayside.db"])
            .output()
            .unwrap();
        assert!(report.status.success(), "Ledger audit failed: {report:?}");
        assert!(report.stdout.starts_with(b"Ledger balanced"), "{report:?}");
    }

    fn start(&mut self, island: Option<u8>) -> Server<'_> {
        self.launch(island, &server_binary())
    }

    fn launch(&mut self, island: Option<u8>, binary: &std::path::Path) -> Server<'_> {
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
        let (port, lease) = reserve_port();
        let one = STARTING.lock().unwrap_or_else(|e| e.into_inner());
        let child = Command::new(binary)
            .current_dir(&self.0)
            .args(["world", "--with-parent", "--port", &port.to_string(), "--file"])
            .arg(path)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        drop(one);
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
        drop(lease);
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
        self.login_at(name, 0)
    }

    fn login_at(&self, name: &str, origin: u8) -> Session {
        self.traveller(name, "wayside-test", origin)
    }

    fn traveller(&self, name: &str, profile: &str, origin: u8) -> Session {
        let address = format!("127.0.0.1:{}", self.port);
        let mut s = Session::with_origin(&address, name, profile, Rc::new(Varld::ny()), origin).unwrap();
        wait(&mut s, "login and journal", |s| {
            s.har && s.mer.namn == name && s.ut.iter().any(|m| matches!(m, TillKlient::Journal(_)))
        });
        s
    }
}

fn close_after_walking(dir: f32, steps: usize, distance: std::ops::Range<f32>) {
    let mut world = Fixture::new();
    let (id, stopped) = {
        let server = world.start(None);
        let mut s = server.login_at(PLAYER, 1);
        // The first player is sampled at seconds one and six. Walk entirely
        // between those samples, with no commands that could save a position.
        assert_eq!(s.id, 1);
        wait(&mut s, "first checkpoint", |s| s.tick >= 30);
        let start = s.jag.kropp.pos;
        // A sleeping test thread can miss several simulation ticks. Packetise
        // each short walk with its release so the node never has to guess
        // how long the key was held. Four inputs fit its unmerged queue.
        for first in (0..steps).step_by(3) {
            let stride = (steps - first).min(3) as u32;
            s.skicka_var = stride + 1;
            for _ in 0..stride {
                s.steg(Indata { dir: vec2(dir, 0.), ..Default::default() });
            }
            s.steg(Indata::default());
            s.skicka_var = 1;
            thread::sleep(Duration::from_secs_f32(DT * (stride + 1) as f32));
            s.las();
            assert!(s.nekad.is_empty(), "Login failed for {}: {}", s.namn, s.nekad);
        }
        // Ground friction decays continuously. Wait for the authoritative body
        // to settle so the last position and the database can match exactly.
        wait(&mut s, "coming to rest", |s| s.jag.kropp.vel.length() < 1e-7);
        let stopped = s.jag.kropp.pos;
        assert!(distance.contains(&stopped.distance(start)), "{start:?} to {stopped:?}");
        assert!(s.tick < 180, "walk crossed a second checkpoint");
        // Like returning to the menu, drop the client then close the server's stdin.
        (s.id, stopped)
    };
    let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
    let stored: String = db.query_row(
        "SELECT json_extract(data, '$.pos') FROM kar WHERE namn = ?1",
        [PLAYER], |row| row.get(0),
    ).unwrap();
    assert_eq!(serde_json::from_str::<Vec3>(&stored).unwrap(), stopped);
    drop(db);
    let server = world.start(None);
    let s = server.login(PLAYER);
    assert_eq!(s.id, id);
    assert_eq!(s.jag.kropp.pos, stopped);
}

#[test]
fn menu_close_keeps_the_last_walk_between_checkpoints() {
    close_after_walking(-1., 60, 4.0..7.0);
}

#[test]
fn menu_close_keeps_sub_metre_movement() {
    // Aim for 0.43 m. Twelve ticks at the revised jog land on the open lower boundary.
    close_after_walking(-0.2, 26, 0.2..1.0);
}

// The first client acts. All others keep running and see the same server ticks.
fn tick(clients: &mut [Session], input: Indata) {
    for (i, s) in clients.iter_mut().enumerate() {
        s.steg(if i == 0 { input } else { Indata::default() });
    }
    thread::sleep(Duration::from_secs_f32(DT));
    for s in clients {
        s.las();
        assert!(s.nekad.is_empty(), "Login failed for {}: {}", s.namn, s.nekad);
    }
}

fn until(clients: &mut [Session], label: &str, check: impl Fn(&[Session]) -> bool) {
    for _ in 0..(8. / DT) as usize {
        if check(clients) {
            return;
        }
        tick(clients, Indata::default());
    }
    for s in clients {
        eprintln!(
            "{} at {:?}, status {:?}, journal {:?}, lamps {:?}, messages {:?}",
            s.namn, s.jag.kropp.pos, s.fas, s.journal, s.vmer.fyrar, s.ut
        );
    }
    panic!("Timed out waiting for {label}");
}

fn wait(s: &mut Session, label: &str, check: impl Fn(&Session) -> bool) {
    until(from_mut(s), label, |c| check(&c[0]));
}

fn walk(clients: &mut [Session], target: Vec3) {
    let seconds = target.distance(clients[0].forutsag().kropp.pos) / karna::kropp::JOG;
    for _ in 0..((seconds + 3.) / DT).ceil() as usize {
        let d = target - clients[0].forutsag().kropp.pos;
        if d.length() < 0.35 {
            until(clients, "arrival", |c| c[0].jag.kropp.pos.distance(target) < 0.65);
            return;
        }
        tick(
            clients,
            Indata {
                dir: vec2(d.x, d.z).clamp_length_max(1.),
                ..Default::default()
            },
        );
    }
    panic!("Could not walk to {target:?} from {:?}", clients[0].jag.kropp.pos);
}

fn inspect(s: &mut Session, island: u8) {
    let (x, z, y, _) = OAR[island as usize];
    for _ in 0..12 {
        tick(from_mut(s), Indata::default());
    }
    assert!(s.jag.kropp.pos.distance(vec3(x, y, z)) < 0.5);
    assert!(
        !s.journal.minnen.contains(&Spar::O(island)),
        "Landing alone earned credit"
    );
    walk(from_mut(s), oplats(island));
    wait(s, "landmark inspection", |s| {
        s.journal.minnen.contains(&Spar::O(island))
    });
}

fn talk(clients: &mut [Session], nr: u8) {
    let job = arbete(nr).unwrap();
    walk(clients, job.pos - Vec3::Z);
    until(clients, job.namn, |c| {
        c[0].andra.values().any(|g| {
            g.ser.sort == Sort::Ledare
                && g.ser.namn == job.servernamn()
                && g.r.pos.distance(c[0].jag.kropp.pos) < 2.
        })
    });
    clients[0].ut.clear();
    tick(
        clients,
        Indata {
            knappar: knapp::ANVAND,
            ..Default::default()
        },
    );
    let key = format!("arbete_{nr}");
    until(clients, "conversation", |c| {
        c[0].journal.minnen.contains(&Spar::Motte(nr))
            && c[0]
                .ut
                .iter()
                .any(|m| matches!(m, TillKlient::Tal { vem, nyckel } if vem == job.servernamn() && nyckel == &key))
    });
}

fn rejected(clients: &mut [Session], nr: u8, reason: &str) {
    clients[0].ut.clear();
    clients[0].kmd(Kmd::Arbete { nr, svar: Svar::Lamna });
    until(clients, "refused hand-in", |c| {
        c[0].ut.iter().any(|m| matches!(m, TillKlient::Nej(r) if r == reason))
    });
}

fn accept(clients: &mut [Session], nr: u8) {
    let mut expected = clients[0].journal.aktiva.clone();
    assert!(!expected.contains(&nr));
    expected.push(nr);
    clients[0].kmd(Kmd::Arbete { nr, svar: Svar::Ta });
    until(clients, "acceptance", |c| c[0].journal.aktiva == expected);
}

#[test]
fn joby_wren_remembers_discoveries_and_lights_turnspit_once() {
    let job = arbete(JOB).unwrap();
    assert_eq!(
        (job.namn, job.ort, job.pos),
        ("Joby Wren", "Turnspit", oplats(TURNSPIT))
    );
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
        talk(from_mut(&mut s), JOB);
        assert!(s.journal.aktiva.is_empty());
        accept(from_mut(&mut s), JOB);
        rejected(from_mut(&mut s), JOB, "arbete_saknas");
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
        rejected(from_mut(&mut s), JOB, "for_langt");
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
        talk(from_mut(&mut s), JOB);
        // Giving up the commission should leave both discoveries intact.
        assert!(s.journal.minnen.contains(&Spar::O(BREADBOARD)));
        assert!(s.journal.minnen.contains(&Spar::O(BRIAR_HOOK)));
        rejected(from_mut(&mut s), JOB, "arbete_prata");
        assert!(s.journal.aktiva.is_empty());
        accept(from_mut(&mut s), JOB);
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
        rejected(from_mut(&mut s), JOB, "arbete_klart");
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

fn fill_bottle(clients: &mut [Session]) {
    walk(clients, vec3(115., 330., 307.));
    tick(
        clients,
        Indata {
            knappar: knapp::FYLL,
            ..Default::default()
        },
    );
    until(clients, "brook water", |c| {
        c[0].journal.minnen.contains(&Spar::Vatten) && c[0].jag.kit.mangd[karna::kemi::El::Vatten as usize] > 0
    });
}

fn ring_bell(clients: &mut [Session]) {
    use karna::back::AXEL;
    use karna::kemi::El;
    let before = clients[0].back.unwrap().slag;
    assert!(!clients[1].journal.minnen.contains(&Spar::Slag));
    let bellows = El::Luft as u8 + 1;
    for _ in 0..5 {
        let tool = clients[0].jag.kit.valt;
        if tool == bellows {
            break;
        }
        tick(
            clients,
            Indata {
                knappar: knapp::BYT,
                ..Default::default()
            },
        );
        // A fast reply can arrive in the same tick. Always release the button
        // between presses, including when a node batches two inputs together.
        for _ in 0..3 {
            tick(clients, Indata::default());
        }
        until(clients, "tool change", |c| c[0].jag.kit.valt == (tool + 1) % 6);
    }
    assert_eq!(clients[0].jag.kit.valt, bellows);
    // Stand upwind of the clapper. The nozzle is slightly to the right of the player.
    let south = karna::varld::vind(AXEL, clients[0].tid() + 2.).y >= 0.;
    let sign = if south { 1. } else { -1. };
    let (x, z) = (AXEL.x + sign * 0.328, AXEL.z - sign * 4.7);
    let stand = vec3(x, karna::back::floor(x, z), z);
    walk(clients, stand);
    // The bell hangs well overhead on its brow. Aim up at the clapper.
    let aim = AXEL - Vec3::Y * karna::back::ARM - stand - Vec3::Y * 1.14;
    tick(
        clients,
        Indata {
            knappar: knapp::BRUKA,
            pitch: aim.y.atan2(aim.z.abs()),
            yaw: if south { 0. } else { std::f32::consts::PI },
            ..Default::default()
        },
    );
    until(clients, "shared bell strike", |c| {
        c.iter()
            .all(|s| s.back.is_some_and(|b| b.slag > before) && s.journal.minnen.contains(&Spar::Slag))
    });
    assert_eq!(clients[0].back.unwrap().tid_slag, clients[1].back.unwrap().tid_slag);
}

#[test]
fn lost_receipt_recovers_once_and_a_late_neighbour_can_help() {
    let mut world = Fixture::new();
    let player_id;
    {
        let server = world.start(None);
        let mut c = [server.login(PLAYER), server.login("Alder")];
        player_id = c[0].id;
        assert_ne!(player_id, c[1].id);
        until(&mut c, "both travellers", |c| {
            c[0].andra.contains_key(&c[1].id) && c[1].andra.contains_key(&c[0].id)
        });
        fill_bottle(&mut c);
        assert!(c[0].journal.aktiva.is_empty());
        assert!(!c[0].journal.minnen.contains(&Spar::Motte(IVEN)));
        assert!(!c[1].journal.minnen.contains(&Spar::Vatten));
        walk(&mut c, vec3(121., 330., 307.));
        talk(&mut c, MARA);
        accept(&mut c, MARA);
        walk(&mut c, vec3(121., 330., 307.));
        talk(&mut c, IVEN);
        accept(&mut c, IVEN);
        assert_eq!(c[0].journal.aktiva, [MARA, IVEN]);
        c.swap(0, 1);
        talk(&mut c, IVEN);
        accept(&mut c, IVEN);
        rejected(&mut c, IVEN, "arbete_saknas");
        c.swap(0, 1);
        assert!(c.iter().all(|s| s.vmer.fyrar.is_empty() && s.mer.antal(Sak::Bar) == 5));

        // Lose the receipt after sending the request. The second player witnesses
        // the transaction while the sender still has a stale journal.
        c[0].ut.clear();
        c[0].daligt_nat(0, 1.);
        c[0].dalig_ut = None;
        c[0].kmd(Kmd::Arbete {
            nr: IVEN,
            svar: Svar::Lamna,
        });
        until(&mut c, "observer sees the first light", |c| c[1].vmer.fyrar == [IVEN]);
        assert!(c[0].journal.klara.is_empty());
        assert_eq!(c[0].journal.aktiva, [MARA, IVEN]);
        assert_eq!(c[0].mer.antal(Sak::Bar), 5);
        assert_eq!(c[0].mer.antal(Sak::Bris), 0);
        assert_eq!(c[1].journal.aktiva, [IVEN]);
        assert!(c[1].journal.klara.is_empty());

        c[0].daligt_nat(0, 1.);
        until(&mut c, "automatic reconnect attempt", |c| {
            c[0].omlogg > 0 && c[0].fas == Fas::Loggar
        });
        c[0].dalig_in = None;
        c[0].dalig_ut = None;
        until(&mut c, "new server journal and fresh inventory", |c| {
            c[0].fas == Fas::Inne
                && c[0].journal.aktiva == [MARA]
                && c[0].journal.klara == [IVEN]
                && c[0].mer.antal(Sak::Bar) == 4
                && c[0].mer.antal(Sak::Bris) == 6
                && c[0].vmer.fyrar == [IVEN]
        });
        assert_eq!(c[0].id, player_id);
        assert!(c[0].journal.minnen.contains(&Spar::Vatten));
        assert_eq!(c[1].omlogg, 0);
        rejected(&mut c, IVEN, "arbete_klart");
        assert_eq!(c[1].mer.antal(Sak::Bar), 5);
        assert_eq!(c[1].mer.antal(Sak::Bris), 0);
    }
    {
        let server = world.start(None);
        let mut c = [server.login("Petal"), server.login(PLAYER)];
        until(&mut c, "lamp after restart", |c| {
            c.iter().all(|s| s.vmer.fyrar == [IVEN])
        });
        assert!(c[0].journal.aktiva.is_empty() && c[0].journal.klara.is_empty());
        assert!(!c[0].journal.minnen.contains(&Spar::Vatten));
        assert_eq!(c[1].id, player_id);
        assert_eq!(c[1].journal.aktiva, [MARA]);
        assert_eq!(c[1].journal.klara, [IVEN]);
        assert_eq!(c[1].mer.antal(Sak::Bar), 4);
        assert_eq!(c[1].mer.antal(Sak::Bris), 6);

        // A lit lamp does not close Iven's request for a new traveller.
        talk(&mut c, IVEN);
        accept(&mut c, IVEN);
        rejected(&mut c, IVEN, "arbete_saknas");
        fill_bottle(&mut c);
        talk(&mut c, IVEN);
        c[0].kmd(Kmd::Arbete {
            nr: IVEN,
            svar: Svar::Varor,
        });
        until(&mut c, "independent reward in kind", |c| {
            c[0].journal.klara == [IVEN] && c[0].mer.antal(Sak::Tra) == 2 && c[0].mer.antal(Sak::Bar) == 4
        });
        rejected(&mut c, IVEN, "arbete_klart");
        assert!(c.iter().all(|s| s.vmer.fyrar == [IVEN]));

        // Petal rings the bell while Perry listens. Perry has never flown.
        walk(&mut c, vec3(115., 330., 307.));
        ring_bell(&mut c);
        c.swap(0, 1);
        assert!(!c[0].journal.minnen.contains(&Spar::Stig));
        walk(&mut c, vec3(121., 330., 307.));
        talk(&mut c, MARA);
        c[0].kmd(Kmd::Arbete {
            nr: MARA,
            svar: Svar::Lamna,
        });
        until(&mut c, "second lamp for both travellers", |c| {
            c.iter().all(|s| s.vmer.fyrar == [IVEN, MARA]) && c[0].mer.antal(Sak::Bris) == 14
        });
    }
    let server = world.start(None);
    let mut c = [server.login(PLAYER), server.login("Petal")];
    until(&mut c, "both lights after restart", |c| {
        c.iter().all(|s| s.vmer.fyrar == [IVEN, MARA])
    });
    assert_eq!(c[0].journal.klara, [IVEN, MARA]);
    assert_eq!(c[1].journal.klara, [IVEN]);
    assert!(
        c.iter()
            .all(|s| s.journal.aktiva.is_empty() && s.mer.antal(Sak::Bar) == 4)
    );
    assert_eq!(c[0].mer.antal(Sak::Bris), 14);
    assert_eq!(c[0].mer.antal(Sak::Tra), 0);
    assert_eq!(c[1].mer.antal(Sak::Bris), 0);
    assert_eq!(c[1].mer.antal(Sak::Tra), 2);
    drop(server);
    world.audit();
}

#[test]
fn a_pre_journal_character_can_keep_two_jobs_through_restart() {
    let mut world = Fixture::new();
    let (id, position, inventory) = {
        let server = world.start(None);
        let mut s = server.login(PLAYER);
        walk(from_mut(&mut s), vec3(110., 330., 314.));
        s.kmd(Kmd::ValjFolk(3));
        wait(&mut s, "character choice", |s| s.mer.valt && s.mer.folk == 3);
        (s.id, s.jag.kropp.pos, s.mer.saker)
    };
    {
        // Recreate the pre-journal schema on this disposable save. Do not set
        // progress, position, allegiance or balances in the fixture.
        let db = rusqlite::Connection::open(world.0.join("wayside.db")).unwrap();
        let rows = db
            .execute(
                "UPDATE kar SET data = json_remove(data, '$.journal')
             WHERE namn = ?1 AND json_type(data, '$.journal') = 'object'",
                [PLAYER],
            )
            .unwrap();
        assert_eq!(rows, 1);
    }
    {
        let server = world.start(None);
        let mut c = [server.login(PLAYER)];
        assert_eq!(c[0].id, id);
        assert!(c[0].mer.valt && c[0].mer.folk == 3);
        assert_eq!(c[0].mer.saker, inventory);
        assert!(c[0].jag.kropp.pos.distance(position) < 0.65);
        assert_eq!(c[0].journal, karna::uppdrag::Journal::default());
        talk(&mut c, IVEN);
        accept(&mut c, IVEN);
        fill_bottle(&mut c);
        walk(&mut c, vec3(121., 330., 307.));
        talk(&mut c, MARA);
        accept(&mut c, MARA);
    }
    {
        let server = world.start(None);
        let mut c = [server.login(PLAYER)];
        assert_eq!(c[0].id, id);
        assert_eq!(c[0].journal.aktiva, [IVEN, MARA]);
        assert!(c[0].journal.klara.is_empty());
        assert!(c[0].journal.minnen.contains(&Spar::Vatten));
        assert_eq!(c[0].mer.saker, inventory);
        c[0].kmd(Kmd::Arbete {
            nr: MARA,
            svar: Svar::Avsta,
        });
        until(&mut c, "keeping one job", |c| c[0].journal.aktiva == [IVEN]);
        walk(&mut c, vec3(121., 330., 307.));
        talk(&mut c, IVEN);
        // Two clicks in the same send cycle must debit and pay exactly once.
        for _ in 0..2 {
            c[0].kmd(Kmd::Arbete {
                nr: IVEN,
                svar: Svar::Lamna,
            });
        }
        until(&mut c, "one receipt and one refusal", |c| {
            c[0].journal.klara == [IVEN]
                && c[0].mer.antal(Sak::Bris) == 6
                && c[0]
                    .ut
                    .iter()
                    .any(|m| matches!(m, TillKlient::Nej(reason) if reason == "arbete_klart"))
        });
    }
    {
        let server = world.start(None);
        let s = server.login(PLAYER);
        assert_eq!(s.id, id);
        assert!(s.mer.valt && s.mer.folk == 3);
        assert_eq!(s.journal.klara, [IVEN]);
        assert!(s.journal.aktiva.is_empty());
        assert!(s.journal.minnen.contains(&Spar::Motte(MARA)));
        assert_eq!(s.mer.antal(Sak::Bris), 6);
        assert_eq!(s.mer.antal(Sak::Bar), 4);
    }
    world.audit();
}
