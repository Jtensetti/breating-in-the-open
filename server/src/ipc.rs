//! Hur processerna talar med varandra: längdprefixade meddelanden över TCP.
use crate::sim::{Effekt, Spoke, Varelse};
use karna::Vec3;
use karna::data::Sak;
use karna::proto::*;
use karna::samhalle::Samhalle;
use serde::{Deserialize, Serialize, de::DeserializeOwned};
use std::io::{Read, Write};
use std::net::TcpStream;
use std::sync::mpsc::{Receiver, Sender, channel};

/// Världen delas i rutor om 64 meter. En ruta ägs alltid av exakt en process.
pub const CELL: f32 = 64.0;
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub struct Cell { pub rum: u32, pub under: bool, pub x: i16, pub z: i16 }
impl Cell {
    pub fn vid(rum: u32, p: Vec3) -> Cell {
        if rum != 0 { return Cell { rum, under: false, x: 0, z: 0 }; }
        Cell { rum, under: karna::varld::ar_under(p.y), x: (p.x / CELL).floor() as i16, z: (p.z / CELL).floor() as i16 }
    }
}
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Karta { pub version: u32, /** (id, mesh-adress, spelaradress) */ pub noder: Vec<(u32, String, String)>, pub celler: Vec<(Cell, u32)>, /** (rum, nod, mall, antal i gruppen, fyll) */ pub instanser: Vec<(u32, u32, u8, u8, u8)> }

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Bygge { pub id: u64, pub sort: karna::data::Sort, pub pos: Vec3, pub rot: f32, pub hp: f32 }
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Bas { pub klan: u32, pub namn: String, pub folk: u8, pub pos: karna::Vec2, pub byggen: Vec<Bygge>, pub skydd: karna::samhalle::Basskydd }

/// Var spelaren står när hen ber hjärtat om något. Noden vet, klienten får inte påstå.
#[derive(Clone, Copy, Debug, Default, Serialize, Deserialize)]
pub struct Plats { pub rum: u32, pub pos: Vec3, pub smedja: bool, pub lager: bool, pub strid: bool }

/// Allt som ändrar vad någon äger eller är. Varje sådan sak har ett eget nummer och räknas en gång.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum Op {
    Unbolt { cycle: u32, slot: u8 },
    Minne { id: u64, spar: karna::uppdrag::Spar },
    Fynd { till: u64, saker: Vec<(Sak, u32)>, orsak: String },
    At { id: u64, sak: Sak },
    Dod { offer: u64, av: Option<u64>, zon: u8 },
    Klarat { mall: u8, spelare: Vec<u64>, klapp: Option<bool> },
    Suck { id: u64, nr: u16 },
    Tamjd { id: u64, sort: karna::data::Sort },
    VagnSlut { vagn: u64, av: Option<u64> },
    ByggeHp { klan: u32, id: u64, hp: f32, av: u32 },
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum Beroring {
    Hand(u64, Vec3, f32, Option<karna::back::Grepp>),
    Luft(Vec3, Vec3, f32),
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum TillHjarta {
    /// A resident of Old Kettle stopped to talk on the road.
    Kettle(crate::innehall::kettle::Hold),
    Back(Vec<Beroring>),
    Nod { udp: String, mesh: String, id: Option<u32> },
    Laddning { ms: f32, maxms: f32, efter: u32, byten: u32, varelser: u32, celler: Vec<(Cell, u32)>, narvaro: [[u32; 4]; 5], vagnar: Vec<u64>, rum: Vec<(u32, u16)>, spelare: u32 },
    Framme { id: u64, epok: u32 },
    Punkt { refuge: Option<Vec3>, id: u64, epok: u32, rum: u32, pos: Vec3 },
    Loggade { id: u64, epok: u32 },
    Op(u64, Op),
    Kmd { id: u64, kmd: Kmd, plats: Plats },
    Coppice(Vec<(u64, f64)>),
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum FranHjarta {
    Kettle(Vec<crate::innehall::kettle::Hold>),
    Back(karna::back::Back),
    Du { nod: u32 },
    Klocka { tid: f64, tempo: f64 },
    Karta(Karta),
    Skapa { refuge: Option<Vec3>, id: u64, epok: u32, token: u64, mer: Box<JagMer>, rum: u32, pos: Vec3 },
    Kasta { id: u64, epok: u32 },
    Mer { id: u64, ver: u32, mer: Box<JagMer> },
    Till { id: u64, m: Vec<TillKlient> },
    Klar { op: u64, ok: bool },
    Samhalle(Box<Samhalle>, Box<VarldMer>),
    Flytta { id: u64, rum: u32, pos: Vec3 },
    Baser(Vec<Bas>),
    Vagn { id: u64, agare: u64, folk: u8, fran: u8, till: u8, grupp: u32, pos: Vec3 },
    Coppice(Vec<(u64, f64)>),
}
#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum Mesh {
    Hej(u32),
    /// Hela varelsen byter ägare. Efter detta finns den bara hos mottagaren.
    Overlamna(Box<Varelse>),
    Spoken(Vec<Spoke>),
    Effekter(Vec<Effekt>),
    Falt(Vec<crate::sim::Faltdelta>),
    Fallda(Vec<(u32, f32)>),
    /// Hjärtat trodde att spelaren fanns hos mig, men den har gått vidare till dig.
    Vidare(u64, Box<FranHjarta>),
    Prat { rum: u32, pos: Vec3, fran: String, text: String },
}

/// Skicka-sidan har en egen tråd, så att en långsam mottagare aldrig stannar simuleringen.
#[derive(Clone)]
pub struct Ror { tx: Sender<Vec<u8>>, dod: std::sync::Arc<std::sync::atomic::AtomicBool> }
impl Ror {
    pub fn skicka<T: Serialize>(&self, t: &T) -> bool {
        let b = postcard::to_allocvec(t).unwrap();
        let mut v = (b.len() as u32).to_le_bytes().to_vec();
        v.extend(b);
        self.tx.send(v).is_ok() && !self.dod()
    }
    pub fn dod(&self) -> bool { self.dod.load(std::sync::atomic::Ordering::Relaxed) }
}
/// Starta läs- och skrivtråd. `f` gör om varje meddelande till händelser i en gemensam kö. `None` = bröts.
pub fn koppla<T: DeserializeOwned, H: Send + 'static>(s: TcpStream, ko: Sender<H>, f: impl Fn(Option<T>) -> H + Send + 'static) -> Ror {
    koppla_anmald(s, ko, |_| None, f)
}
/// Som `koppla`, men `anmal` läggs i kön innan läsningen börjar. Då är förbindelsen alltid känd när dess första meddelande kommer.
pub fn koppla_anmald<T: DeserializeOwned, H: Send + 'static>(s: TcpStream, ko: Sender<H>, anmal: impl FnOnce(&Ror) -> Option<H>, f: impl Fn(Option<T>) -> H + Send + 'static) -> Ror {
    let _ = s.set_nodelay(true);
    let (tx, rx): (Sender<Vec<u8>>, Receiver<Vec<u8>>) = channel();
    let dod = std::sync::Arc::new(std::sync::atomic::AtomicBool::new(false));
    let mut ut = s.try_clone().unwrap();
    let d = dod.clone();
    std::thread::spawn(move || {
        'a: while let Ok(b) = rx.recv() {
            let mut b = b;
            while b.len() < 1 << 18 { match rx.try_recv() { Ok(c) => b.extend(c), Err(_) => break } }
            if ut.write_all(&b).is_err() { d.store(true, std::sync::atomic::Ordering::Relaxed); break 'a; }
        }
        let _ = ut.shutdown(std::net::Shutdown::Both);
    });
    let ror = Ror { tx, dod: dod.clone() };
    if let Some(h) = anmal(&ror) { let _ = ko.send(h); }
    let d = dod;
    std::thread::spawn(move || {
        let mut r = std::io::BufReader::with_capacity(1 << 18, s);
        loop {
            let mut n = [0u8; 4];
            if r.read_exact(&mut n).is_err() { break; }
            let n = u32::from_le_bytes(n) as usize;
            if n > 1 << 26 { break; }
            let mut b = vec![0; n];
            if r.read_exact(&mut b).is_err() { break; }
            let Ok(t) = postcard::from_bytes::<T>(&b) else { break };
            if ko.send(f(Some(t))).is_err() { break; }
        }
        d.store(true, std::sync::atomic::Ordering::Relaxed);
        let _ = ko.send(f(None));
    });
    ror
}

#[cfg(test)]
mod prov {
    use super::*;
    /// Ett meddelande som redan ligger och väntar får aldrig komma före anmälan
    #[test]
    fn anmalan_kommer_alltid_forst() {
        let l = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        for _ in 0..200 {
            let c = TcpStream::connect(l.local_addr().unwrap()).unwrap();
            let (ctx, _cko) = channel::<Option<u32>>();
            let r = koppla::<u32, _>(c, ctx, |m| m); r.skicka(&7u32);
            let (s, _) = l.accept().unwrap();
            let (tx, ko) = channel::<i64>();
            let _r = koppla_anmald::<u32, _>(s, tx, |_| { std::thread::sleep(std::time::Duration::from_millis(1)); Some(-1) }, |m| m.map_or(-2, |m| m as i64));
            assert_eq!((ko.recv().unwrap(), ko.recv().unwrap()), (-1, 7));
        }
    }
}
