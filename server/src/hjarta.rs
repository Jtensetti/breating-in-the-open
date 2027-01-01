//! The heart: the only thing that must exist as a single copy. Knows who is where, who owns what and how the peoples fare.
//! Runs the brook's shared anchors too. Each answer is sent only once it is saved.
use crate::bok::*;
use karna::uppdrag::{Journal, Spar};
mod acquaintance;
mod arbete;
mod coppice;
mod shelves;
use crate::ipc::*;
use crate::nod::{RAND, agarfack, slump64};
use karna::data::*;
use karna::instans::{MALLAR, RAID0, URANDAN};
use karna::nat::{Lank, token_ur};
use karna::proto::*;
use karna::samhalle::*;
use karna::strid::{LA_FRED, ar_overgrepp, zon, Zon};
use karna::varld::*;
use karna::{Vec3, vec2, vec3};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::net::{SocketAddr, TcpListener, UdpSocket};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{Receiver, channel};
use std::time::{Duration, Instant};

#[derive(Clone, Default, Serialize, Deserialize)]
struct Data { #[serde(default)] refuge: Option<Vec3>, mer: JagMer, pos: Vec3, #[serde(default)] journal: Journal, #[serde(default)] met: BTreeMap<u64, acquaintance::Met> }

// The former outer shelf needs a legacy correction. In the flooded yard,
// preserve airborne and swimming saves while lifting buried travellers to
// the new floor or the same floating depth used by the movement solver.
fn las_kar(s: &str) -> serde_json::Result<Data> {
    let mut d: Data = serde_json::from_str(s)?;
    d.pos.x = d.pos.x.clamp(-HALF_WORLD, HALF_WORLD);
    d.pos.z = d.pos.z.clamp(-HALF_WORLD, HALF_WORLD);
    let p = d.pos;
    let far = p.x.abs().max(p.z.abs()) > LOCAL_HALF;
    if ar_under(p.y) && p.x.hypot(p.z) > HEM_R - 90. {
        let legacy = serde_json::from_str::<serde_json::Value>(s)?.get("journal").is_none();
        if legacy || far || p.x.hypot(p.z) < VARLD_R {
            let floor = under_floor(p.x, p.z);
            let water = deep_water(p);
            let support = water.map_or(floor, |y| floor.max(y - 0.9));
            if p.y < floor || water.is_some_and(|y| p.y < y - 1.3)
                || (legacy && p.y > support + 3.) {
                d.pos.y = support;
            }
        }
    }
    // Keep airborne saves and the open shaft. A player inside a cut
    // can stand on either side of the roof. Only resolve a real overlap.
    let q = vec2(p.x,p.z);
    if !ar_under(p.y) && p.y < 150. && (far || (312. ..=VARLD_R).contains(&q.length())) {
        let floor = surface_floor(p.x,p.z);
        // Match Omgivning::vatten on this layer. A Reach fissure is
        // solid footing for movement, never a body of swimmable water.
        let water = if far {
            match expanse::reach::contact(q) {
                Some(s) => (!s.lava).then_some(s.level),
                None => Some(0.),
            }
        } else {
            Some(rivers::sample(q).map_or(0., |s| s.level))
        };
        if p.y < floor || water.is_some_and(|level| p.y < level - 1.3) {
            d.pos.y = water.map_or(floor, |level| floor.max(level - 0.9));
        }
        let body = karna::kropp::MANNISKA;
        for cut in &vaults::CUTS {
            if q.distance_squared(cut.centre) > 32.*32. {continue;}
            for slab in cut.spans() {
                if slab.avst(p.x,p.z).0 < body.r && d.pos.y < slab.y1 && d.pos.y + body.h > slab.y0 {
                    d.pos.y = slab.y1;
                }
            }
        }
    }
    // A previous save can be under one of the new cargo stacks. Preserve
    // horizontal position and place the feet on its load-bearing top.
    if !far && (0. ..125.).contains(&d.pos.y) && p.x.hypot(p.z) > 2840. {
        let w = &wards::all()[bygd(vec2(p.x,p.z))];
        let stack = w.screen();
        if d.pos.y < stack.y1 && stack.avst(p.x,p.z).0 < karna::kropp::MANNISKA.r {
            d.pos.y = stack.y1;
        }
    }
    // o_hojd rejects positions below an island, even within its outline.
    if let Some(deck) = o_hojd(p) {
        d.pos.y = p.y.max(deck);
    }
    d.pos = if far { towns::restore(d.pos) } else { karna::varld::villages::restore(d.pos) };
    Ok(d)
}

struct Kar { d: Data, rum: u32, epok: u32, nod: Option<u32>, inne: bool, ver: u32, andrad: bool, smutsig: bool, bjud_grupp: u32, bjud_klan: u32, bjud_byt: u64, bjud_duell: u64, byt: Option<Byt>, spoke: u64, sedd: Instant }
struct Byt { med: u64, ger: Vec<(Sak, u32)>, klar: bool }
#[derive(Clone, Serialize, Deserialize)]
struct Klan { id: u32, namn: String, ledare: u64, folk: u8, medlemmar: Vec<u64>, bildad: f64 }
#[derive(Clone, Serialize, Deserialize)]
struct Bud0 { id: u64, sak: Sak, antal: u32, pris: u32, saljare: u64 }
#[derive(Clone, Serialize, Deserialize)]
struct Vagn0 { id: u64, agare: u64, folk: u8, fran: u8, till: u8, varde: u32, start: f64 }
struct NodI { ror: Ror, udp: String, mesh: String, spelare: u32, ms: f32, celler: Vec<(Cell, u32)>, narvaro: [[u32; 4]; 5], sedd: Instant }
struct Inst { nod: u32, mall: u8, n: u8, fyll: u8, grupp: u32, skapad: Instant, medlemmar: Vec<u64> }
enum H { Nod(u32, Option<TillHjarta>), NyNod(u32, Ror), Udp(SocketAddr, Vec<u8>) }

pub struct Val { pub port: u16, pub nodport: u16, pub fil: String, pub tempo: f64, pub importera: bool, pub tak: Option<u32>, pub intern: String, pub starttid: Option<f64>, pub matt: Option<String> }
pub struct Hjarta {
    cuts: coppice::Ledger,
    back: crate::strand::Backplats,
    val: Val, bok: Bok, _las: Option<std::fs::File>, kar: HashMap<u64, Kar>, namn: HashMap<String, u64>, noder: BTreeMap<u32, NodI>, agare: Vec<(Cell, u32)>, version: u32, inst: HashMap<u32, Inst>, rumnr: u32,
    saml: Samhalle, klaner: BTreeMap<u32, Klan>, baser: Vec<Bas>, bud: BTreeMap<u64, Bud0>, vagnar: HashMap<u64, (Vagn0, Instant)>, shelves: shelves::Shelves,
    ko: Receiver<H>, udp: UdpSocket, lankar: HashMap<u64, (Lank, SocketAddr, Option<u64>)>, per_address: HashMap<std::net::IpAddr, u32>, ut: Vec<(u32, FranHjarta)>, start: Instant, bas: f64, nr: u64, grupper: HashMap<u32, Vec<u64>>, andrat: HashSet<&'static str>, baser_nya: bool, karta_ny: bool, pub ops: u64,
}
pub const KLANPRIS: u32 = 60;

pub fn hash_nyckel(s: &str) -> String { use sha2::{Digest, Sha256}; Sha256::digest(s.as_bytes()).iter().map(|b| format!("{b:02x}")).collect() }
pub fn giltigt_namn(s: &str) -> bool { let n = s.chars().count(); (2..=16).contains(&n) && s.chars().all(|c| c.is_alphanumeric() || c == '-' || c == ' ') && s.trim() == s && !s.contains("  ") && s.chars().any(|c| c.is_alphabetic()) }

// Local worlds that the game itself starts resume in their own time.
// A public world still follows the clock, after a server restart too.
fn bastid(nu: f64, sparad: Option<f64>, start: Option<f64>, privat: bool) -> f64 {
    if privat && start.is_none() {
        sparad.unwrap_or_else(|| {
            // The newest morning whose first minutes stay dry on Kite's End.
            // Rain would put out the first fire a new traveller lights.
            let today = (nu / 1440.).floor() * 1440. + 45.;
            (0..30).map(|days| today - days as f64 * 1440.)
                .find(|t| (0..30).all(|k| karna::kropp::ground::rain(karna::varld::START, t + k as f64 * 10.) < 0.55))
                .unwrap_or(today)
        })
    } else {
        start.unwrap_or(nu).max(sparad.unwrap_or_default())
    }
}

/// Own offers first, then the cheapest of every ware before the second cheapest
/// of any, so a flood of one ware cannot hide the others.
fn shortlist(mut v: Vec<Bud>) -> Vec<Bud> {
    v.sort_by_key(|b| (!b.egen, b.sak, b.pris));
    let mut seen: HashMap<u16, u32> = HashMap::new();
    let mut ranked: Vec<_> = v
        .into_iter()
        .map(|b| {
            let n = seen.entry(b.sak).or_default();
            *n += 1;
            (if b.egen { 0 } else { *n }, b)
        })
        .collect();
    ranked.sort_by_key(|r| r.0);
    ranked.truncate(300);
    let mut v: Vec<Bud> = ranked.into_iter().map(|r| r.1).collect();
    v.sort_by_key(|b| (!b.egen, b.sak, b.pris));
    v
}

/// A key that was never saved starts empty. One that cannot be read stops the
/// world, before an empty record is written over it.
fn saved<T: Default + serde::de::DeserializeOwned>(bok: &Bok, key: &str) -> std::io::Result<T> {
    bok.las(key).map_or(Ok(T::default()), |s| serde_json::from_str(&s).map_err(|e| std::io::Error::other(format!("saved record {key} cannot be read: {e}"))))
}

impl Hjarta {
    pub fn ny(val: Val) -> std::io::Result<Self> {
        let l = TcpListener::bind((val.intern.as_str(), val.nodport))?;
        let udp = UdpSocket::bind((crate::player_side(), val.port))?;
        let (tx, ko) = channel();
        let (t, las) = (tx.clone(), udp.try_clone()?);
        std::thread::spawn(move || { let mut b = [0u8; 2048]; loop { match las.recv_from(&mut b) { Ok((n, a)) => if t.send(H::Udp(a, b[..n].to_vec())).is_err() { break }, Err(_) => std::thread::sleep(Duration::from_millis(1)) } } });
        std::thread::spawn(move || { let mut n = 0; for s in l.incoming().flatten() { n += 1; let k = n; koppla_anmald::<TillHjarta, H>(s, tx.clone(), move |r| Some(H::NyNod(k, r.clone())), move |m| H::Nod(k, m)); } });
        // A world can be open in one place only. Two servers on the same file would overwrite each other. The system releases the lock even after a crash.
        let las = if val.fil == ":memory:" { None } else { let f = std::fs::File::create(format!("{}.las", val.fil))?; f.try_lock().map_err(|_| std::io::Error::other("this world is already open in another window or on another server"))?; Some(f) };
        let bok = Bok::oppna(&val.fil).map_err(std::io::Error::other)?;
        let j = |k: &str| bok.las(k);
        let nu = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_secs_f64();
        let sparad = j("tid").and_then(|s| s.parse::<f64>().ok()).filter(|t| t.is_finite() && *t >= 0.);
        let privat = crate::flagga("--med-foralder") && crate::local_world();
        let bas = bastid(nu, sparad, val.starttid, privat);
        let strand = saved(&bok, "strand_v1")?;
        let mut h = Hjarta {
            cuts: coppice::restore(&bok, bas)?,
            back: crate::strand::Backplats::ny(strand, bas),
            saml: saved(&bok, "samhalle")?, klaner: saved(&bok, "klaner")?, baser: saved(&bok, "baser")?, bud: saved(&bok, "bud")?, shelves: saved(&bok, "shelves")?,
            vagnar: saved::<Vec<Vagn0>>(&bok, "vagnar")?.into_iter().map(|v| (v.id, (v, Instant::now()))).collect(),
            val, bok, _las: las, kar: HashMap::new(), namn: HashMap::new(), noder: BTreeMap::new(), agare: vec![], version: 0, inst: HashMap::new(), rumnr: (slump64() as u32 & 0x3fff_ffff) | 1, ko, udp, lankar: HashMap::new(), per_address: HashMap::new(), ut: vec![], start: Instant::now(), bas, nr: 0, grupper: HashMap::new(), andrat: HashSet::new(), baser_nya: false, karta_ny: false, ops: 0,
        };
        let mut v: Vec<(u64, String)> = vec![];
        { let mut q = h.bok.db.prepare("SELECT id, data FROM kar").map_err(std::io::Error::other)?; let r = q.query_map([], |r| Ok((r.get::<_, i64>(0)? as u64, r.get::<_, String>(1)?))).map_err(std::io::Error::other)?; for x in r { v.push(x.map_err(std::io::Error::other)?); } }
        for (id, s) in v { let mut d = las_kar(&s).map_err(|e| std::io::Error::other(format!("saved traveller {id} cannot be read: {e}")))?; d.mer.gruppid = 0; d.mer.grupp.clear(); d.mer.duell = 0; h.namn.insert(d.mer.namn.to_lowercase(), id); h.lagg_kar(id, d); }
        // Everything was readable and nothing has been written yet, so this
        // copy also undoes an upgrade. An empty world leaves the old copy alone.
        // shortcut: one generation, taken on opening. Schedule `server backup` for a world that never closes.
        if h.val.fil != ":memory:" && !h.kar.is_empty() && let Err(e) = Bok::backup(&h.bok.db, &format!("{}.bak", h.val.fil)) {
            eprintln!("No backup of this world was made: {e}");
        }
        Ok(h)
    }
    fn lagg_kar(&mut self, id: u64, d: Data) { self.kar.insert(id, Kar { d, rum: 0, epok: 0, nod: None, inne: false, ver: 1, andrad: false, smutsig: false, bjud_grupp: 0, bjud_klan: 0, bjud_byt: 0, bjud_duell: 0, byt: None, spoke: 0, sedd: Instant::now() }); }
    pub fn tid(&self) -> f64 { self.bas + self.start.elapsed().as_secs_f64() * self.val.tempo }
    fn ms(&self) -> u64 { self.start.elapsed().as_millis() as u64 + 1 }
    /// The world's own key. It lives in the world file and is made the first time it is needed
    fn varldsnyckel(&mut self) -> ed25519_dalek::SigningKey {
        let k = self.bok.las("nyckel").and_then(|s| ohex::<32>(&s)).unwrap_or_else(|| { let mut k = [0u8; 32]; getrandom::fill(&mut k).unwrap(); self.bok.spara("nyckel", &hex(&k)); k });
        ed25519_dalek::SigningKey::from_bytes(&k)
    }
    fn op(&mut self) -> u64 { self.nr += 1; slump64() }

    /// `redo`: write REDO only when a process has taken charge of the world. Before that there is nothing to log in to.
    pub fn kor(&mut self, slut: Arc<AtomicBool>, mut redo: Option<u16>) {
        let embedded_worker = redo.is_some() && crate::tal("--noder", 1) == 1;
        let (mut sek, mut lang) = (Instant::now(), Instant::now());
        while !slut.load(Ordering::Relaxed) {
            if let Ok(m) = self.ko.recv_timeout(Duration::from_millis(8)) {
                self.ta(m, &slut);
                for _ in 1..4000 {
                    let Ok(m) = self.ko.try_recv() else { break };
                    self.ta(m, &slut);
                }
            }
            if !self.agare.is_empty() && let Some(p) = redo.take() { println!("READY {p}"); }
            if sek.elapsed().as_millis() >= 1000 { let dt = sek.elapsed().as_secs_f32() * self.val.tempo as f32; sek = Instant::now(); self.sekund(dt); }
            if lang.elapsed().as_secs() >= 5 { lang = Instant::now(); self.balansera(false); let t = self.tid(); self.bok.spara("tid", &t.to_string()); self.andrat.insert("samhalle"); self.andrat.insert("strand_v1"); }
            let nu = self.tid();
            if self.back.steg(nu) { self.andrat.insert("strand_v1"); }
            if self.back.tid - self.back.utskick >= 0.095 {
                self.back.utskick = self.back.tid;
                for &nr in self.noder.keys() {
                    self.ut.push((nr, FranHjarta::Back(self.back.strand.bild)));
                }
            }
            self.spola();
            self.udp_ut();
        }
        if embedded_worker {
            // The worker shares our stop flag. Its IPC reader queues EOF after
            // the final positions and any earlier actions. Ignore new logins.
            // Leave time for SQLite before the parent watchdog fires at 800 ms.
            let deadline = Instant::now() + Duration::from_millis(500);
            while !self.noder.is_empty() && Instant::now() < deadline {
                let Ok(event) = self.ko.recv_timeout(deadline.saturating_duration_since(Instant::now())) else { break };
                self.ta(event, &slut);
            }
        }
        // A periodic position change of one metre or less updates memory
        // without scheduling a write. Include it in the final transaction.
        for k in self.kar.values_mut().filter(|k| k.inne) { k.smutsig = true; }
        self.bok.spara("tid", &self.tid().to_string());
        self.andrat.insert("samhalle");
        self.andrat.insert("strand_v1");
        self.spola();
    }
    /// First the disk, then the answers.
    fn spola(&mut self) {
        if self.andrat.contains("strand_v1") {
            let now = self.tid();
            let previous = self.cuts.len();
            self.cuts.retain(|_,until| *until > now);
            if previous != self.cuts.len() { self.andrat.insert("coppice_v1"); }
        }
        let ids: Vec<u64> = self.kar.iter().filter(|k| k.1.andrad || k.1.smutsig).map(|k| *k.0).collect();
        for id in ids {
            let k = self.kar.get_mut(&id).unwrap();
            let (andrad, smutsig) = (k.andrad, k.smutsig);
            k.andrad = false; k.smutsig = false;
            if andrad { k.ver += 1; }
            if smutsig || andrad { let mut d = k.d.clone(); d.mer.saker.clear(); let s = serde_json::to_string(&d).unwrap(); self.bok.spara_kar(id, &s); }
            if andrad && let Some(n) = k.nod { let ver = k.ver; let mer = self.mer(id); self.ut.push((n, FranHjarta::Mer { id, ver, mer: Box::new(mer) })); }
        }
        for a in std::mem::take(&mut self.andrat) { let s = match a { "coppice_v1" => serde_json::to_string(&self.cuts), "strand_v1" => serde_json::to_string(&self.back.strand), "samhalle" => serde_json::to_string(&Samhalle { nyss: HashMap::new(), ..self.saml.clone() }), "klaner" => serde_json::to_string(&self.klaner), "baser" => serde_json::to_string(&self.baser), "bud" => serde_json::to_string(&self.bud), "shelves" => serde_json::to_string(&self.shelves), _ => serde_json::to_string(&self.vagnar.values().map(|v| &v.0).collect::<Vec<_>>()) }.unwrap(); self.bok.spara(a, &s); }
        self.bok.klar();
        if self.karta_ny { self.karta_ny = false; self.version += 1; let k = self.karta(); for n in self.noder.values() { n.ror.skicka(&FranHjarta::Karta(k.clone())); } }
        if self.baser_nya { self.baser_nya = false; for n in self.noder.values() { n.ror.skicka(&FranHjarta::Baser(self.baser.clone())); } self.sag_varlden(); }
        for (n, m) in std::mem::take(&mut self.ut) { if let Some(n) = self.noder.get(&n) { n.ror.skicka(&m); } }
    }
    fn mer(&self, id: u64) -> JagMer {
        let mut m = self.kar[&id].d.mer.clone();
        m.saker = self.bok.saker(id as i64);
        if m.gruppid != 0 && let Some(g) = self.grupper.get(&m.gruppid) { m.grupp = g.iter().map(|i| (*i, self.kar[i].d.mer.namn.clone())).collect(); }
        m
    }
    fn till(&mut self, id: u64, m: TillKlient) { if let Some(k) = self.kar.get(&id) && k.inne && let Some(n) = k.nod { self.ut.push((n, FranHjarta::Till { id, m: vec![m] })); } }
    fn sag(&mut self, id: u64, nyckel: &str, arg: &[&str]) { self.till(id, TillKlient::Sag { nyckel: nyckel.into(), arg: arg.iter().map(|s| s.to_string()).collect() }); }
    fn sag_alla(&mut self, nyckel: &str, arg: &[&str]) { let v: Vec<u64> = self.kar.iter().filter(|k| k.1.inne).map(|k| *k.0).collect(); for id in v { self.sag(id, nyckel, arg); } }
    fn namn(&self, id: u64) -> String { self.kar.get(&id).map_or(String::new(), |k| k.d.mer.namn.clone()) }
    fn hitta(&self, namn: &str) -> Option<u64> { self.namn.get(&namn.trim().to_lowercase()).copied() }
    fn hitta_inne(&self, namn: &str) -> Option<u64> { self.hitta(namn).filter(|i| self.kar[i].inne) }
    fn andra(&mut self, id: u64) { if let Some(k) = self.kar.get_mut(&id) { k.andrad = true; } }

    // ---- Map and nodes ----
    fn karta(&self) -> Karta { Karta { version: self.version, noder: self.noder.iter().filter(|n| !n.1.mesh.is_empty()).map(|(i, n)| (*i, n.mesh.clone(), n.udp.clone())).collect(), celler: self.agare.clone(), instanser: self.inst.iter().map(|(r, i)| (*r, i.nod, i.mall, i.n, i.fyll)).collect() } }
    fn agare(&self, p: Vec3) -> Option<u32> { let c = Cell::vid(0, p); let (x, z) = agarfack(c); let i = ((x + RAND) as usize) * (2 * RAND as usize) + (z + RAND) as usize; self.agare.get(i).map(|a| a.1) }
    /// Divide the world so that each process has as much to do. Splits heavy places, merges empty ones.
    fn balansera(&mut self, tvinga: bool) {
        if self.noder.is_empty() { self.agare.clear(); return; }
        if !tvinga {
            if self.noder.len() < 2 { return; }
            let l: Vec<f32> = self.noder.values().map(|n| n.celler.iter().map(|c| c.1 as f32).sum::<f32>() + n.ms).collect();
            let (max, medel) = (l.iter().cloned().fold(0.0, f32::max), l.iter().sum::<f32>() / l.len() as f32);
            if max < 40.0 || max < medel * 1.35 { return; }
        }
        let mut vikt: HashMap<(i16, i16), f32> = HashMap::new();
        for n in self.noder.values() { for (c, a) in &n.celler { *vikt.entry(agarfack(*c)).or_default() += *a as f32; } }
        let mut celler: Vec<((i16, i16), f32)> = vec![];
        for x in -RAND..RAND { for z in -RAND..RAND { celler.push(((x, z), 0.02 + vikt.get(&(x, z)).copied().unwrap_or(0.0))); } }
        fn dela(mut c: Vec<((i16, i16), f32)>, n: &[u32], ut: &mut Vec<(Cell, u32)>) {
            if n.len() == 1 || c.len() < 2 { for (k, _) in c { ut.push((Cell { rum: 0, under: false, x: k.0, z: k.1 }, n[0])); } return; }
            // Divide along the direction in which people are most spread out
            let sp = |f: fn(&(i16, i16)) -> i16| { let s: f32 = c.iter().map(|x| x.1).sum(); let m = c.iter().map(|x| f(&x.0) as f32 * x.1).sum::<f32>() / s; c.iter().map(|x| (f(&x.0) as f32 - m).powi(2) * x.1).sum::<f32>() };
            if sp(|k| k.0) > sp(|k| k.1) { c.sort_by_key(|x| x.0); } else { c.sort_by_key(|x| (x.0.1, x.0.0)); }
            let h = n.len() / 2;
            let mal = c.iter().map(|x| x.1).sum::<f32>() * h as f32 / n.len() as f32;
            let mut s = 0.0; let mut i = 0;
            while i < c.len() - 1 && s + c[i].1 * 0.5 < mal { s += c[i].1; i += 1; }
            let b = c.split_off(i.max(1));
            dela(c, &n[..h], ut); dela(b, &n[h..], ut);
        }
        let mut ut = vec![];
        let n: Vec<u32> = self.noder.iter().filter(|n| !n.1.mesh.is_empty()).map(|n| *n.0).collect();
        if n.is_empty() { return; }
        dela(celler, &n, &mut ut);
        ut.sort_by_key(|c| (c.0.x, c.0.z));
        self.agare = ut; self.karta_ny = true;
    }
    fn nod_bort(&mut self, n: u32) {
        if self.noder.remove(&n).is_none() { return; }
        eprintln!("coordinator: lost worker {n}, {} remaining", self.noder.len());
        let bort: Vec<u32> = self.inst.iter().filter(|i| i.1.nod == n).map(|i| *i.0).collect();
        for r in bort { self.inst.remove(&r); }
        for k in self.kar.values_mut() { if k.nod == Some(n) { k.nod = None; } if k.rum != 0 && !self.inst.contains_key(&k.rum) { k.rum = 0; } }
        self.balansera(true);
    }

    // ---- Inkommande ----
    fn ta(&mut self, h: H, stopping: &AtomicBool) {
        match h {
            H::Nod(k, Some(m)) => self.fran_nod(k, m),
            // The pipe may close during the last normal batch. Do not start
            // new sessions or report a planned worker exit as a failure.
            H::Nod(k, None) if stopping.load(Ordering::Relaxed) => { self.noder.remove(&k); }
            _ if stopping.load(Ordering::Relaxed) => {}
            H::NyNod(k, r) => { r.skicka(&FranHjarta::Klocka { tid: self.tid(), tempo: self.val.tempo }); self.noder_vantar(k, r); }
            H::Nod(k, None) => self.nod_bort(k),
            H::Udp(a, p) => self.udp_in(a, p),
        }
    }
    fn noder_vantar(&mut self, k: u32, r: Ror) { self.noder.insert(k, NodI { ror: r, udp: String::new(), mesh: String::new(), spelare: 0, ms: 0.0, celler: vec![], narvaro: Default::default(), sedd: Instant::now() }); }
    fn fran_nod(&mut self, n: u32, m: TillHjarta) {
        match m {
            TillHjarta::Coppice(v) => self.remember_cuts(n, v),
            TillHjarta::Back(v) => for b in v {
                if let Beroring::Hand(id, ..) = b && !self.kar.get(&id).is_some_and(|k| k.inne && k.nod == Some(n) && k.rum == 0) { continue; }
                if self.back.beror(b) { self.andrat.insert("strand_v1"); }
            },
            TillHjarta::Nod { udp, mesh, .. } => {
                let tid = self.tid();
                let Some(i) = self.noder.get_mut(&n) else { return };
                i.udp = udp; i.mesh = mesh;
                i.ror.skicka(&FranHjarta::Du { nod: n }); i.ror.skicka(&FranHjarta::Klocka { tid, tempo: self.val.tempo });
                i.ror.skicka(&FranHjarta::Baser(self.baser.clone()));
                let active: Vec<_> = self.cuts.iter().filter(|(_,end)| **end>tid).map(|(&id,&end)|(id,end)).collect();
                for batch in active.chunks(512) { i.ror.skicka(&FranHjarta::Coppice(batch.to_vec())); }
                self.balansera(true); self.sag_varlden();
            }
            TillHjarta::Laddning { ms, maxms, efter, byten, varelser, celler, narvaro, vagnar, rum, spelare } => {
                let Some(i) = self.noder.get_mut(&n) else { return };
                if let Some(f) = &self.val.matt { use std::io::Write; if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(f) { let _ = writeln!(f, "{n} {ms:.2} {maxms:.2} {efter} {byten} {varelser} {spelare}"); } }
                i.ms = ms; i.celler = celler; i.narvaro = narvaro; i.spelare = spelare; i.sedd = Instant::now();
                for v in vagnar { if let Some(v) = self.vagnar.get_mut(&v) { v.1 = Instant::now(); } }
                let bort: Vec<u32> = self.inst.iter().filter(|(r, i)| i.nod == n && i.skapad.elapsed().as_secs() > 8 && !rum.iter().any(|x| x.0 == **r)).map(|i| *i.0).collect();
                if !bort.is_empty() { for r in bort { self.inst.remove(&r); } self.karta_ny = true; }
            }
            TillHjarta::Framme { id, epok } => { if let Some(k) = self.kar.get_mut(&id) {
                // A restarted coordinator has forgotten the count. The worker has not.
                if !k.inne { k.epok = k.epok.max(epok); }
                if k.epok == epok { k.nod = Some(n); k.inne = true; k.sedd = Instant::now(); let j = k.d.journal.clone(); self.till(id, TillKlient::Journal(j)); } else { let e = k.epok; self.ut.push((n, FranHjarta::Kasta { id, epok: e })); } } }
            TillHjarta::Punkt { id, epok, rum, pos, refuge } => { if let Some(k) = self.kar.get_mut(&id) && k.epok == epok { k.rum = rum; k.sedd = Instant::now(); if pos.is_finite() { if k.d.pos.distance(pos) > 1.0 || k.d.refuge != refuge { k.smutsig = true; }
                k.d.refuge = refuge;
                k.d.pos = pos; } } }
            TillHjarta::Loggade { id, epok } => { if self.kar.get(&id).is_some_and(|k| k.epok == epok) { self.ut_loggad(id); } }
            TillHjarta::Op(nr, op) => { let ok = self.gor(nr, op); self.ut.push((n, FranHjarta::Klar { op: nr, ok })); self.ops += 1; }
            TillHjarta::Kmd { id, kmd, plats } => { if let Some(k) = self.kar.get_mut(&id) && k.nod == Some(n) { if plats.pos.is_finite() { k.d.pos = plats.pos; } self.kmd(id, kmd, plats); } }
        }
    }
    fn ut_loggad(&mut self, id: u64) { self.avbryt_byt(id); self.sluta_duell(id); let k = self.kar.get_mut(&id).unwrap(); k.inne = false; k.nod = None; k.smutsig = true; let g = k.d.mer.gruppid; if g != 0 && self.grupper.get(&g).is_some_and(|v| v.iter().all(|i| !self.kar[i].inne)) { for i in self.grupper.remove(&g).unwrap() { let m = &mut self.kar.get_mut(&i).unwrap().d.mer; m.gruppid = 0; m.grupp.clear(); } } }

    // ---- Inloggning ----
    fn udp_in(&mut self, a: SocketAddr, p: Vec<u8>) {
        let Some(t) = token_ur(&p) else { return };
        let nu = self.ms();
        // On cold starts the coordinator binds before the worker has loaded
        // its islands. Leave the first reliable hello unacknowledged until
        // there is a destination. The normal retry then carries the original
        // origin (or import) exactly once. Keep the error for a missing world.
        if self.agare.is_empty() && nu < 5_000 { return; }
        if !self.lankar.contains_key(&t) && self.lankar.len() > 20_000 { return; } // protection against a flood of half-open logins
        if !self.lankar.contains_key(&t) {
            // One address cannot fill the table for everyone. A shared home or school line stays far below.
            // shortcut: forged sender addresses get past this. Answer with a cookie first once worlds are hosted publicly.
            let n = self.per_address.entry(a.ip()).or_default();
            if *n >= 256 && !a.ip().is_loopback() { return; }
            *n += 1;
        }
        let l = self.lankar.entry(t).or_insert_with(|| (Lank::ny(t, nu), a, None));
        l.1 = a;
        let Some(m) = l.0.ta_emot(nu, &p) else { return };
        for b in m.meddelanden {
            let svar = match packa_upp::<FranKlient>(&b) {
                Some(FranKlient::Logga { namn, nyckel, version }) => self.logga(&namn, &nyckel, version, None, 0),
                Some(FranKlient::StartAt { namn, nyckel, version, origin }) => self.logga(&namn, &nyckel, version, None, origin),
                Some(FranKlient::Importera { .. }) => Err("fel_version"),
                Some(FranKlient::ImportAt { namn, nyckel, data, version }) => self.logga(&namn, &nyckel, version, Some(data), 0),
                _ => continue,
            };
            let svar = svar.unwrap_or_else(|s| TillKlient::Nej(s.into()));
            if let Some(l) = self.lankar.get_mut(&t) { l.0.skicka(&pack(&vec![svar])); }
        }
    }
    fn udp_ut(&mut self) {
        let nu = self.ms(); let mut v = vec![];
        for (l, a, _) in self.lankar.values_mut() { l.paket(nu, &[], &mut v); for p in v.drain(..) { let _ = self.udp.send_to(&p, *a); } }
        self.lankar.retain(|_, l| !l.0.dod(nu));
        self.per_address.clear();
        for (_, a, _) in self.lankar.values() { *self.per_address.entry(a.ip()).or_default() += 1; }
    }
    fn logga(&mut self, namn: &str, nyckel: &str, version: u16, import: Option<Vec<u8>>, origin: u8) -> Result<TillKlient, &'static str> {
        if version != VERSION { return Err("fel_version"); }
        if !giltigt_namn(namn) || nyckel.len() < 8 || nyckel.len() > 200 { return Err("fel_namn"); }
        if self.val.tak.is_some_and(|t| self.kar.values().filter(|k| k.inne).count() >= t as usize) { return Err("full"); }
        let h = hash_nyckel(nyckel);
        let mut akta = true;
        let id = match self.hitta(namn) {
            Some(id) => { let r: String = self.bok.db.query_row("SELECT nyckel FROM kar WHERE id=?", [id as i64], |r| r.get(0)).map_err(|_| "fel")?; if r != h { return Err("fel_nyckel"); } if import.is_some() { return Err("namn_upptaget"); } id }
            None => {
                let mut d = Data { refuge: None, journal: Journal::default(), met: BTreeMap::new(), mer: JagMer { namn: namn.into(), ..Default::default() }, pos: karna::uppdrag::start(origin).ok_or("fel_plats")? };
                let mut saker = vec![(Sak::Bar, 5)];
                if let Some(b) = import {
                    if !self.val.importera { return Err("import_av"); }
                    let x: Export = serde_json::from_slice(&b).map_err(|_| "fel_fil")?;
                    // A file changed after the world signed it gives only the looks: name and people
                    akta = x.akta();
                    if !akta { d.mer = JagMer { namn: namn.into(), folk: x.mer.folk.min(3), valt: x.mer.valt, ..Default::default() }; } else {
                    d.mer = JagMer { namn: namn.into(), folk: x.mer.folk.min(3), valt: x.mer.valt, fron: x.mer.suckar.len().min(crate::innehall::suckar().len()) as u16, suckar: x.mer.suckar, tam: x.mer.tam, klarat: x.mer.klarat, ..Default::default() };
                    let sista = crate::innehall::suckar().len(); d.mer.suckar.retain(|n| (*n as usize) < sista); d.mer.suckar.sort(); d.mer.suckar.dedup(); d.mer.fron = d.mer.suckar.len() as u16 + x.bonus.min(60);
                    saker = x.mer.saker.into_iter().filter(|s| s.0.giltig()).map(|s| (s.0, s.1.min(100_000))).collect();
                    }
                    if d.mer.valt { let b = by(d.mer.folk as usize); d.pos = vec3(b.x + 5.0, hojd(b.x + 5.0, b.y + 6.0) + 0.5, b.y + 6.0); }
                }
                let id = 1 + self.kar.keys().max().copied().unwrap_or(0);
                self.bok.klar();
                self.bok.db.execute("INSERT INTO kar VALUES(?,?,?,?)", rusqlite::params![id as i64, namn, h, serde_json::to_string(&d).unwrap()]).map_err(|_| "namn_upptaget")?;
                self.namn.insert(namn.to_lowercase(), id); self.lagg_kar(id, d);
                let op = self.op(); let r: Vec<_> = saker.iter().flat_map(|s| [(VARLDEN, s.0, -(s.1 as i64)), (id as i64, s.0, s.1 as i64)]).collect(); self.bok.flytta(op, "start", &r);
                id
            }
        };
        // The same person once more: the old body is let go, the new one counts
        let k = self.kar.get_mut(&id).unwrap();
        k.epok += 1; let epok = k.epok; let (rum, pos) = (k.rum, k.d.pos);
        for n in self.noder.values() { n.ror.skicka(&FranHjarta::Kasta { id, epok }); }
        let (rum, n) = match self.inst.get(&rum) { Some(i) if rum != 0 => (rum, Some(i.nod)), _ => (0, self.agare(pos)) };
        let Some(n) = n else { return Err("ingen_varld") };
        let token = slump64() | 1;
        let adress = self.noder[&n].udp.clone();
        let mer = self.mer(id);
        let k = self.kar.get_mut(&id).unwrap(); k.nod = Some(n); k.inne = true; k.sedd = Instant::now(); k.rum = rum;
        let p = if rum != 0 { karna::instans::Instans::ny(self.inst[&rum].mall as usize).start } else { pos };
        self.ut.push((n, FranHjarta::Skapa { refuge: k.d.refuge, id, epok, token, mer: Box::new(mer), rum, pos: p }));
        self.andra(id);
        if !akta { self.sag(id, "fil_andrad", &[]); }
        Ok(TillKlient::Valkommen { id, adress, token })
    }

    // ---- Every second ----
    fn sekund(&mut self, dt: f32) {
        let nu = self.tid();
        let mut n = [[0u32; 4]; 5];
        for i in self.noder.values().filter(|i| i.sedd.elapsed().as_secs() < 4) { for p in 0..5 { for f in 0..4 { n[p][f] += i.narvaro[p][f]; } } }
        for p in 0..5 { if let Some((_, vem)) = self.saml.erovra(p, n[p], dt, nu) { self.sag_alla("vindpelare_tagen", &[&vem.to_string()]); } }
        self.saml.ticka(nu, dt);
        // A process that dies takes its carts with it. The owner then gets their stake back.
        let bort: Vec<u64> = self.vagnar.iter().filter(|v| v.1.1.elapsed().as_secs() > 25).map(|v| *v.0).collect();
        for id in bort { let v = self.vagnar.remove(&id).unwrap().0; let op = self.op(); self.bok.flytta(op, "karavan åter", &[(vagn(id), Sak::Bris, -(KARAVAN_INSATS as i64)), (v.agare as i64, Sak::Bris, KARAVAN_INSATS as i64)]); self.andra(v.agare); self.sag(v.agare, "karavan_ater", &[]); self.andrat.insert("vagnar"); }
        let borta: Vec<u64> = self.kar.iter().filter(|k| k.1.inne && k.1.sedd.elapsed().as_secs() > 30).map(|k| *k.0).collect();
        for id in borta { self.ut_loggad(id); }
        for n in self.noder.values() { n.ror.skicka(&FranHjarta::Klocka { tid: nu, tempo: self.val.tempo }); }
        self.sag_varlden();
    }
    fn sag_varlden(&mut self) {
        let nu = self.tid();
        let v = VarldMer { released: self.saml.released, fyrar: self.saml.fyrar.clone(), klapp: self.saml.klapp, par: self.saml.par.map(|p| p.floor()), vindpelare: self.saml.vindpelare, vackta: self.saml.vackta, gap: self.saml.gap, utandning: nu < self.saml.utandning_till, overmakt: self.saml.overmakt(), cykel: self.saml.cykel, baser: self.baser.iter().map(|b| (b.klan, b.namn.clone(), b.pos, b.skydd.belagring.filter(|x| nu < x.slut))).collect(), inloggade: self.kar.values().filter(|k| k.inne).count() as u32 };
        let s = Samhalle { nyss: HashMap::new(), ..self.saml.clone() };
        for n in self.noder.values() { n.ror.skicka(&FranHjarta::Samhalle(Box::new(s.clone()), Box::new(v.clone()))); }
    }

    // ---- Events from the world ----
    fn ge(&mut self, op: u64, till: u64, saker: &[(Sak, u32)], orsak: &str) -> bool {
        if !self.kar.contains_key(&till) { return false; }
        let r: Vec<_> = saker.iter().flat_map(|s| [(VARLDEN, s.0, -(s.1 as i64)), (till as i64, s.0, s.1 as i64)]).collect();
        let ok = self.bok.flytta(op, orsak, &r);
        if ok { self.andra(till); for s in saker { let n = s.0.0.to_string(); self.sag(till, "fick", &[&s.1.to_string(), &n]); } }
        ok
    }
    fn ta_ifran(&mut self, id: u64, saker: &[(Sak, u32)], orsak: &str) -> bool { let op = self.op(); let r: Vec<_> = saker.iter().flat_map(|s| [(id as i64, s.0, -(s.1 as i64)), (VARLDEN, s.0, s.1 as i64)]).collect(); let ok = self.bok.flytta(op, orsak, &r); if ok { self.andra(id); self.rensa_utr(id); } ok }
    /// You cannot wear what you no longer own.
    fn rensa_utr(&mut self, id: u64) { let (d, v) = { let m = &self.kar[&id].d.mer; (m.drakt, m.vapen) }; if d.is_some_and(|s| self.bok.har(id as i64, s) < 1) { self.kar.get_mut(&id).unwrap().d.mer.drakt = None; self.andra(id); } if v.is_some_and(|s| self.bok.har(id as i64, s) < 1) { self.kar.get_mut(&id).unwrap().d.mer.vapen = None; self.andra(id); } }
    fn gor(&mut self, nr: u64, op: Op) -> bool {
        let nu = self.tid();
        match op {
            Op::Unbolt { cycle, slot } => {
                if self.saml.release(cycle, slot as usize) {
                    self.andrat.insert("samhalle");
                    self.sag_varlden();
                }
                true
            }
            Op::Minne { id, spar } => self.notera(id, spar),
            Op::Fynd { till, saker, orsak } => self.ge(nr, till, &saker, &orsak),
            Op::At { id, sak } => {
                if !sak.mat() || !self.kar.contains_key(&id) { return false; }
                let paid = self.bok.meal(nr, id, sak);
                // Refresh even on replay or refusal. The new worker may still
                // have the pre-bite quantity transferred from its predecessor.
                self.andra(id);
                paid
            }
            Op::Suck { id, nr: n } => {
                if n as usize >= crate::innehall::suckar().len() { return false; }
                let Some(k) = self.kar.get_mut(&id) else { return false };
                if k.d.mer.suckar.contains(&n) { self.sag(id, "suck_redan", &[]); return false; }
                k.d.mer.suckar.push(n); k.d.mer.fron += 1; k.andrad = true; let t = k.d.mer.suckar.len().to_string(); self.sag(id, "suck_hittad", &[&t]); true
            }
            Op::Tamjd { id, sort } => { if !sort.def().rid.is_some_and(|r| r.tam) { return false; } if let Some(k) = self.kar.get_mut(&id) { k.d.mer.tam = Some(sort); k.andrad = true; self.sag(id, "tamjd", &[&(sort as u8).to_string()]); } true }
            Op::Dod { offer, av, zon } => { if self.bok.gjord(nr) || !self.bok.flytta(nr, "död", &[]) { return false; } self.dod(offer, av, zon, nu); true }
            Op::Klarat { mall, spelare, klapp } => {
                if !self.bok.flytta(nr, "klarat", &[]) { return false; }
                if mall == 0 && let Some(hel) = klapp && self.saml.aterlamna(hel) {
                    for &id in &spelare { self.sag(id, if hel { "klapp_hel" } else { "klapp_monster" }, &[]); }
                }
                self.klarat(mall as usize, spelare, nu);
                true
            }
            Op::VagnSlut { vagn: v, av } => self.vagn_slut(nr, v, av, nu),
            Op::ByggeHp { klan, id, hp, av } => {
                let Some(b) = self.baser.iter_mut().find(|b| b.klan == klan) else { return false };
                let Some(g) = b.byggen.iter_mut().find(|g| g.id == id) else { return false };
                g.hp = hp; let sort = g.sort;
                self.baser_nya = true;
                self.andrat.insert("baser");
                if hp <= 0.0 { let namn = b.namn.clone(); if sort == Sort::Hjartsten { self.baser.retain(|b| b.klan != klan); let a = self.kar.get(&(av as u64)).map_or(String::new(), |k| k.d.mer.klannamn.clone()); self.sag_alla("bas_fallen", &[&namn, &a]); } else { b.byggen.retain(|g| g.id != id); } }
                true
            }
        }
    }
    fn dod(&mut self, offer: u64, av: Option<u64>, z: u8, nu: f64) {
        let Some(a) = av.filter(|a| *a != offer && self.kar.contains_key(a)) else { self.sluta_duell(offer); return };
        if !self.kar.contains_key(&offer) { return; }
        if self.kar[&offer].d.mer.duell == a { let (x, y) = (self.namn(a), self.namn(offer)); self.sag(a, "duell_vann", &[&y]); self.sag(offer, "duell_forlorade", &[&x]); self.sluta_duell(offer); return; }
        let (mut ma, mut mo) = (self.mer(a), self.mer(offer));
        ma.gruppid = 0; mo.gruppid = 0;
        let (Some(pa), Some(po)) = (ma.part(a, nu), mo.part(offer, nu)) else { return };
        if po.markt {
            // The bounty is taken from the marked player's own pocket, and the mark is served
            let p = skottpengar(self.bok.har(offer as i64, Sak::Bris).clamp(0, 1 << 30) as u32);
            if p > 0 { let op = self.op(); self.bok.flytta(op, "skottpengar", &[(offer as i64, Sak::Bris, -(p as i64)), (a as i64, Sak::Bris, p as i64)]); }
            self.kar.get_mut(&offer).unwrap().d.mer.brott.markt_till = 0.0; self.andra(a); self.andra(offer);
            let (x, y) = (self.namn(a), self.namn(offer)); self.sag_alla("markt_stoppad", &[&x, &y, &p.to_string()]);
        } else {
            let zz = if z == Zon::Ytan as u8 { Zon::Ytan } else { Zon::Krig };
            if ar_overgrepp(&pa, &po, zz) { self.kar.get_mut(&a).unwrap().d.mer.brott.begatt(nu); let x = self.namn(a); self.sag_alla("markt", &[&x]); self.andra(a); } // the call goes before the mark
            if pa.folk != po.folk { self.saml.svek(pa.folk, po.folk, Svek::Drap); self.andrat.insert("samhalle"); }
        }
    }
    fn klarat(&mut self, mall: usize, spelare: Vec<u64>, nu: f64) {
        if mall >= MALLAR.len() { return; }
        let raid = mall >= RAID0;
        let cykel = self.saml.cykel;
        for &id in &spelare {
            let Some(k) = self.kar.get_mut(&id) else { continue };
            k.d.mer.klarat |= 1 << mall; k.andrad = true;
            let folk = k.d.mer.folk as usize & 3;
            let op = self.op();
            let mut saker = vec![(Sak::Bris, if raid { 60 } else { 25 }), (VARA[if raid { mall % 4 } else { mall }], 6)];
            if raid { saker.push((Sak::Djupglod, 4)); } else { saker.push((VARA[(folk + 1) % 4], 3)); }
            self.ge(op, id, &saker, "kista");
            // The first victory of each cycle strengthens you, not only your pocket
            use std::hash::{Hash, Hasher}; let mut h = std::collections::hash_map::DefaultHasher::new(); ("första", mall, cykel, id).hash(&mut h);
            if self.bok.flytta(h.finish(), "första segern", &[]) { let k = self.kar.get_mut(&id).unwrap(); k.d.mer.fron += if raid { 3 } else { 2 }; self.sag(id, "starkare", &[]); }
        }
        for (i, &a) in spelare.iter().enumerate().take(16) { for &b in spelare.iter().skip(i + 1).take(16) { if let (Some(x), Some(y)) = (self.kar.get(&a), self.kar.get(&b)) { let (x, y) = ((a, x.d.mer.folk), (b, y.d.mer.folk)); self.saml.samarbete(x, y, if raid { Gemensamt::Raid } else { Gemensamt::Dungeon }, nu); } } }
        if (RAID0..RAID0 + 4).contains(&mall) && self.saml.vack(mall - RAID0) { self.sag_alla("pelare_vackt", &[&(mall - RAID0).to_string()]); if self.saml.gap { self.sag_alla("gapet_oppnas", &[]); } }
        if mall == URANDAN { self.saml.befria(nu); self.sag_alla("befriad", &[]); }
        self.andrat.insert("samhalle"); self.sag_varlden();
    }
    fn vagn_slut(&mut self, nr: u64, id: u64, av: Option<u64>, nu: f64) -> bool {
        let Some((v, _)) = self.vagnar.remove(&id) else { return false };
        self.andrat.insert("vagnar");
        let insats = KARAVAN_INSATS as i64;
        match av {
            None => {
                let ok = self.bok.flytta(nr, "karavan framme", &[(vagn(id), Sak::Bris, -insats), (VARLDEN, Sak::Bris, insats - v.varde as i64), (v.agare as i64, Sak::Bris, v.varde as i64)]);
                if v.folk != v.till { self.saml.samarbete((v.agare, v.folk), (1 << 60 | v.till as u64, v.till), Gemensamt::Handel, nu); }
                self.andra(v.agare); self.sag(v.agare, "karavan_framme", &[&v.varde.to_string()]); ok
            }
            Some(r) => {
                let byte = if self.kar.contains_key(&r) && r != v.agare { ran_byte(v.varde) as i64 } else { 0 };
                let ok = self.bok.flytta(nr, "karavan rånad", &[(vagn(id), Sak::Bris, -insats), (VARLDEN, Sak::Bris, insats - byte), (if byte > 0 { r as i64 } else { VARLDEN }, Sak::Bris, byte)]);
                if byte > 0 { let f = self.kar[&r].d.mer.folk; if f != v.folk { self.saml.svek(f, v.folk, Svek::Ran); } self.andra(r); self.sag(r, "karavan_ranade", &[&byte.to_string()]); }
                self.sag(v.agare, "karavan_forlorad", &[]); ok
            }
        }
    }

    // ---- What the player asks for ----
    fn kmd(&mut self, id: u64, k: Kmd, pl: Plats) {
        let nu = self.tid();
        let p2 = vec2(pl.pos.x, pl.pos.z);
        let i_la = pl.rum == 0 && p2.distance(LA) < LA_FRED && !ar_under(pl.pos.y);
        macro_rules! nej { ($s:expr) => {{ self.till(id, TillKlient::Nej($s.into())); return; }} }
        match k {
            Kmd::Barter(code) => {
                let (reason, (cost, count, local)) = if crate::sim::WARD_TRADES.contains(&code) {
                    let Some(terms) = crate::sim::ward_terms(code, &pl) else { nej!("for_langt") };
                    ("ward barter", terms)
                } else {
                    let i = usize::from(code);
                    let Some(terms) = barter_terms(i) else { nej!("fel_plats") };
                    if pl.rum != 0 || !crate::innehall::islands::near_worker_path(i, pl.pos) { nej!("for_langt") }
                    ("island barter", terms)
                };
                if pl.strid { nej!("i_strid") }
                let n = i64::from(count);
                let op = self.op();
                if !self.bok.flytta(op, reason, &[
                    (id as i64, cost, -n), (VARLDEN, cost, n),
                    (VARLDEN, local, -1), (id as i64, local, 1),
                ]) { nej!("har_inte") }
                self.andra(id);
                self.sag(id, "byte_klart", &[]);
            }
            Kmd::Counter { seed, floor } => if let Err(no) = self.counter(id, seed, floor, &pl) { nej!(no) },
            Kmd::Greet(who) => if let Err(no) = self.greet(id, who, &pl) { nej!(no) },
            Kmd::Deal { seed, floor, good, sell, price } => if let Err(no) = self.deal(id, seed, floor, good, sell, price, &pl) { nej!(no) },
            Kmd::Arbete { nr, svar } => {
                if let Err(fel) = self.svara(id, nr, svar, &pl) { nej!(fel) }
            }
            Kmd::ValjFolk(f) => { let k = self.kar.get_mut(&id).unwrap(); if k.d.mer.valt || f > 3 { nej!("redan_valt") } k.d.mer.valt = true; k.d.mer.folk = f; k.andrad = true; self.sag(id, "valde_folk", &[&f.to_string()]); }
            Kmd::Tillverka(s) => {
                let Some((_, kostar)) = recept().into_iter().find(|r| r.0 == s) else { nej!("finns_inte") };
                if s.mat() && !pl.lager { nej!("behover_lager") } if !s.mat() && !pl.smedja { nej!("behover_smedja") }
                let op = self.op(); let mut r: Vec<_> = kostar.iter().flat_map(|c| [(id as i64, c.0, -(c.1 as i64)), (VARLDEN, c.0, c.1 as i64)]).collect(); r.push((VARLDEN, s, -1)); r.push((id as i64, s, 1));
                if !self.bok.flytta(op, "tillverkat", &r) { nej!("saknar_material") }
                self.notera(id, if s.mat() { Spar::Kok } else { Spar::Smedja });
                self.andra(id); self.rensa_utr(id); self.sag(id, "fick", &["1", &s.0.to_string()]);
            }
            Kmd::Ata(_) => {}
            Kmd::Utrusta(s) => { let Some((_, plats, _)) = s.utr() else { return }; if self.bok.har(id as i64, s) < 1 { nej!("har_inte") } if pl.strid { nej!("i_strid") } let m = &mut self.kar.get_mut(&id).unwrap().d.mer; if plats == 0 { m.drakt = Some(s); } else { m.vapen = Some(s); } self.andra(id); }
            Kmd::TaAv(p) => { let m = &mut self.kar.get_mut(&id).unwrap().d.mer; if p == 0 { m.drakt = None; } else { m.vapen = None; } self.andra(id); }
            Kmd::Chatt { kanal, till, text } => self.chatt(id, kanal, &till, &text),
            Kmd::Blockera(n) => { let m = &mut self.kar.get_mut(&id).unwrap().d.mer; if let Some(i) = m.blockerade.iter().position(|b| *b == n) { m.blockerade.remove(i); } else if m.blockerade.len() < 500 && giltigt_namn(&n) { m.blockerade.push(n); } self.andra(id); }
            Kmd::Rapportera { namn, text } => { let r = serde_json::json!({"tid": nu, "av": id, "mot": namn, "text": text.chars().take(500).collect::<String>()}); let n = format!("rapport:{nu}:{id}"); self.bok.spara(&n, &r.to_string()); self.sag(id, "rapport_tack", &[]); }
            Kmd::GruppBjud(n) => {
                let Some(b) = self.hitta_inne(&n).filter(|b| *b != id) else { nej!("ingen_sadan") };
                if self.kar[&b].d.mer.blockerade.contains(&self.namn(id)) || self.kar[&b].d.mer.gruppid != 0 { nej!("upptagen") }
                let mut g = self.kar[&id].d.mer.gruppid;
                if g == 0 { g = (slump64() as u32) | 1; self.grupper.insert(g, vec![id]); self.kar.get_mut(&id).unwrap().d.mer.gruppid = g; self.andra(id); }
                if self.grupper[&g].len() >= 16 { nej!("grupp_full") }
                self.kar.get_mut(&b).unwrap().bjud_grupp = g; let x = self.namn(id); self.sag(b, "bjuden_grupp", &[&x]);
            }
            Kmd::GruppJa => { let k = self.kar.get_mut(&id).unwrap(); let g = std::mem::take(&mut k.bjud_grupp); if g == 0 || k.d.mer.gruppid != 0 { return; } if self.grupper.get(&g).is_none_or(|v| v.len() >= 16) { nej!("grupp_full") } self.kar.get_mut(&id).unwrap().d.mer.gruppid = g; self.grupper.get_mut(&g).unwrap().push(id); for i in self.grupper[&g].clone() { self.andra(i); } }
            Kmd::GruppLamna => { let g = std::mem::take(&mut self.kar.get_mut(&id).unwrap().d.mer.gruppid); self.kar.get_mut(&id).unwrap().d.mer.grupp.clear(); self.andra(id); if let Some(v) = self.grupper.get_mut(&g) { v.retain(|i| *i != id); let v = v.clone(); if v.len() < 2 { self.grupper.remove(&g); for i in &v { let m = &mut self.kar.get_mut(i).unwrap().d.mer; m.gruppid = 0; m.grupp.clear(); } } for i in v { self.andra(i); } } }
            Kmd::GaIn { fyll } => self.ga_in(id, fyll, pl),
            Kmd::GaUt => { if self.kar[&id].rum == 0 && pl.rum == 0 { return; } let k = self.kar.get_mut(&id).unwrap(); k.rum = 0; let pos = k.d.pos + vec3(0.0, 0.5, 0.0); if let Some(n) = k.nod { self.ut.push((n, FranHjarta::Flytta { id, rum: 0, pos })); } }
            Kmd::Kalla(_) | Kmd::SkickaHem | Kmd::VaknaUpp | Kmd::Framme => {}
            Kmd::KlanGrunda(n) => {
                if !giltigt_namn(&n) || self.klaner.values().any(|k| k.namn.to_lowercase() == n.to_lowercase()) { nej!("fel_namn") }
                if self.kar[&id].d.mer.klan != 0 || !self.kar[&id].d.mer.valt { nej!("redan_klan") }
                if !self.ta_ifran(id, &[(Sak::Bris, KLANPRIS)], "klan") { nej!("har_inte_rad") }
                let kid = self.klaner.keys().max().copied().unwrap_or(0) + 1;
                let folk = self.kar[&id].d.mer.folk;
                self.klaner.insert(kid, Klan { id: kid, namn: n.clone(), ledare: id, folk, medlemmar: vec![id], bildad: nu }); self.andrat.insert("klaner");
                let m = &mut self.kar.get_mut(&id).unwrap().d.mer; m.klan = kid; m.klannamn = n; self.andra(id);
            }
            Kmd::KlanBjud(n) => { let kl = self.kar[&id].d.mer.klan; if self.klaner.get(&kl).is_none_or(|k| k.ledare != id) { nej!("inte_ledare") } let Some(b) = self.hitta_inne(&n).filter(|b| self.kar[b].d.mer.klan == 0) else { nej!("ingen_sadan") }; if self.kar[&b].d.mer.folk != self.klaner[&kl].folk { nej!("annat_folk") } self.kar.get_mut(&b).unwrap().bjud_klan = kl; let x = self.klaner[&kl].namn.clone(); self.sag(b, "bjuden_klan", &[&x]); }
            Kmd::KlanJa => { let k = self.kar.get_mut(&id).unwrap(); let kl = std::mem::take(&mut k.bjud_klan); if kl == 0 || k.d.mer.klan != 0 { return; } let Some(c) = self.klaner.get_mut(&kl) else { return }; c.medlemmar.push(id); let n = c.namn.clone(); let m = &mut self.kar.get_mut(&id).unwrap().d.mer; m.klan = kl; m.klannamn = n; self.andra(id); self.andrat.insert("klaner"); }
            Kmd::KlanLamna => {
                let m = &mut self.kar.get_mut(&id).unwrap().d.mer; let kl = std::mem::take(&mut m.klan); m.klannamn.clear(); self.andra(id);
                if let Some(c) = self.klaner.get_mut(&kl) { c.medlemmar.retain(|i| *i != id); if c.medlemmar.is_empty() { self.klaner.remove(&kl); self.baser.retain(|b| b.klan != kl); self.baser_nya = true; self.andrat.insert("baser"); } else if c.ledare == id { c.ledare = c.medlemmar[0]; } self.andrat.insert("klaner"); }
            }
            Kmd::BasGrunda => {
                let kl = self.kar[&id].d.mer.klan; if self.klaner.get(&kl).is_none_or(|k| k.ledare != id) { nej!("inte_ledare") }
                if self.baser.iter().any(|b| b.klan == kl) { nej!("har_bas") }
                if pl.rum != 0 || ar_under(pl.pos.y) || pl.pos.y > 125.0 || !far_bygga_bas(p2, self.baser.iter().map(|b| b.pos)) { nej!("fel_plats") }
                if !self.ta_ifran(id, &[(Sak::Tra, 12), (Sak::Sten, 6)], "bas") { nej!("saknar_material") }
                let k = &self.klaner[&kl];
                let sten = Bygge { id: slump64() >> 3 | 1 << 60, sort: Sort::Hjartsten, pos: vec3(p2.x, hojd(p2.x, p2.y), p2.y), rot: 0.0, hp: Sort::Hjartsten.def().hp };
                self.baser.push(Bas { klan: kl, namn: k.namn.clone(), folk: k.folk, pos: p2, byggen: vec![sten], skydd: Basskydd { belagring: None, fri_till: nu + 7.0 * DYGN, timme: 19 } }); self.baser_nya = true; self.andrat.insert("baser");
            }
            Kmd::Bygg { sort, x, z, rot } => {
                let kl = self.kar[&id].d.mer.klan;
                if !sort.bygge() || sort == Sort::Hjartsten || !x.is_finite() || !z.is_finite() || !rot.is_finite() { nej!("finns_inte") }
                let Some(b) = self.baser.iter().position(|b| b.klan == kl && kl != 0) else { nej!("ingen_bas") };
                let q = vec2(x, z);
                if self.baser[b].skydd.belagring.is_some_and(|s| nu > s.start && nu < s.slut) { nej!("belagrad") }
                if self.baser[b].pos.distance(q) > 40.0 || p2.distance(q) > 14.0 || pl.rum != 0 || self.baser[b].byggen.iter().any(|g| vec2(g.pos.x, g.pos.z).distance(q) < 1.9) { nej!("fel_plats") }
                let kostar: &[(Sak, u32)] = match sort { Sort::Byggmur => &[(Sak::Tra, 2), (Sak::Sten, 1)], Sort::Byggport => &[(Sak::Tra, 4)], Sort::Byggtorn => &[(Sak::Tra, 8), (Sak::Sten, 4)], _ => &[(Sak::Tra, 6), (Sak::Sten, 6), (Sak::Malm, 2)] };
                if !self.ta_ifran(id, kostar, "bygge") { nej!("saknar_material") }
                let g = Bygge { id: slump64() >> 3 | 1 << 60, sort, pos: vec3(x, hojd(x, z), z), rot: rot.rem_euclid(6.2832), hp: sort.def().hp };
                self.baser[b].byggen.push(g); self.baser_nya = true; self.andrat.insert("baser");
            }
            Kmd::BasTimme(t) => { let kl = self.kar[&id].d.mer.klan; if t > 23 || self.klaner.get(&kl).is_none_or(|k| k.ledare != id) { nej!("inte_ledare") } if let Some(b) = self.baser.iter_mut().find(|b| b.klan == kl) { if b.skydd.belagring.is_some_and(|s| nu < s.slut) { nej!("belagrad") } b.skydd.timme = t; self.andrat.insert("baser"); } }
            Kmd::Belagra(mal) => {
                let kl = self.kar[&id].d.mer.klan; let Some(k) = self.klaner.get(&kl).filter(|k| k.ledare == id) else { nej!("inte_ledare") };
                let (bildad, namn, folk) = (k.bildad, k.namn.clone(), k.folk);
                let Some(b) = self.baser.iter_mut().find(|b| b.klan == mal) else { nej!("ingen_bas") };
                if b.folk == folk { nej!("samma_folk") }
                match b.skydd.forklara(kl, mal, bildad, nu) {
                    Ok(g) => { let bn = b.namn.clone(); self.andrat.insert("baser"); self.baser_nya = true; let h = ((g.start / TIMME) % 24.0) as u32; for i in self.klaner[&kl].medlemmar.iter().chain(self.klaner.get(&mal).map_or([].iter(), |k| k.medlemmar.iter())).copied().collect::<Vec<_>>() { self.sag(i, "belagring", &[&namn, &bn, &h.to_string()]); } }
                    Err(Nej::ForNybildad) => nej!("klan_for_ny"), Err(Nej::Skyddad) => nej!("bas_skyddad"), Err(_) => nej!("redan_belagrad"),
                }
            }
            Kmd::BytBjud(n) => {
                let Some(b) = self.hitta_inne(&n).filter(|b| *b != id) else { nej!("ingen_sadan") };
                if self.kar[&b].byt.is_some() || self.kar[&id].byt.is_some() || self.kar[&b].d.mer.blockerade.contains(&self.namn(id)) { nej!("upptagen") }
                if !self.nara(id, b, 60.0) { nej!("for_langt") }
                if self.kar[&id].bjud_byt == b { let t = |m| Some(Byt { med: m, ger: vec![], klar: false }); self.kar.get_mut(&id).unwrap().byt = t(b); self.kar.get_mut(&b).unwrap().byt = t(id); self.kar.get_mut(&id).unwrap().bjud_byt = 0; self.visa_byt(id); }
                else { self.kar.get_mut(&b).unwrap().bjud_byt = id; let x = self.namn(id); self.sag(b, "bjuden_byt", &[&x]); }
            }
            Kmd::BytLagg(v) => {
                let Some(med) = self.kar[&id].byt.as_ref().map(|b| b.med) else { return };
                if v.len() > 12 || v.iter().any(|s| !s.0.giltig() || s.1 == 0) { nej!("fel_byt") }
                let mut s: BTreeMap<Sak, u32> = BTreeMap::new(); for x in v { let e = s.entry(x.0).or_default(); *e = e.saturating_add(x.1); }
                if s.iter().any(|(k, n)| self.bok.har(id as i64, *k) < *n as i64) { nej!("har_inte") }
                // Each change tears up both sides' yes. Otherwise the goods could be swapped at the last moment.
                let b = self.kar.get_mut(&id).unwrap().byt.as_mut().unwrap(); b.ger = s.into_iter().collect(); b.klar = false;
                if let Some(b) = self.kar.get_mut(&med).and_then(|k| k.byt.as_mut()) { b.klar = false; }
                self.visa_byt(id);
            }
            Kmd::BytKlar => {
                let Some(b) = self.kar.get_mut(&id).unwrap().byt.as_mut() else { return }; b.klar = true; let med = b.med;
                if !self.nara(id, med, 60.0) { self.avbryt_byt(id); return; }
                if !self.kar[&med].byt.as_ref().is_some_and(|b| b.klar) { self.visa_byt(id); return; }
                let (a, b) = (self.kar.get_mut(&id).unwrap().byt.take().unwrap(), self.kar.get_mut(&med).unwrap().byt.take().unwrap());
                let mut r = vec![]; for (fr, ti, g) in [(id, med, &a.ger), (med, id, &b.ger)] { for (s, n) in g { r.push((fr as i64, *s, -(*n as i64))); r.push((ti as i64, *s, *n as i64)); } }
                let op = self.op(); let ok = !r.is_empty() && self.bok.flytta(op, "byte", &r);
                for i in [id, med] { self.till(i, TillKlient::Byte(None)); self.sag(i, if ok { "byte_klart" } else { "byte_avbrutet" }, &[]); self.andra(i); self.rensa_utr(i); }
                if ok && !a.ger.is_empty() && !b.ger.is_empty() { let (x, y) = ((id, self.kar[&id].d.mer.folk), (med, self.kar[&med].d.mer.folk)); self.saml.samarbete(x, y, Gemensamt::Handel, nu); }
            }
            Kmd::BytAvbryt => self.avbryt_byt(id),
            Kmd::Salj { sak, antal, pris } => {
                if !i_la { nej!("bara_i_la") } if antal == 0 || antal > 100_000 || pris == 0 || pris > 1_000_000 || sak == Sak::Bris || !sak.giltig() { nej!("fel_byt") }
                let b = slump64() >> 16; let op = self.op();
                if !self.bok.flytta(op, "till torget", &[(id as i64, sak, -(antal as i64)), (marknad(b), sak, antal as i64)]) { nej!("har_inte") }
                self.bud.insert(b, Bud0 { id: b, sak, antal, pris, saljare: id }); self.andrat.insert("bud"); self.andra(id); self.rensa_utr(id); self.marknad(id);
            }
            Kmd::Kop { id: b, antal } => {
                if !i_la { nej!("bara_i_la") } let Some(o) = self.bud.get(&b).cloned() else { nej!("finns_inte") };
                let n = antal.min(o.antal) as i64; if n == 0 { return; }
                let op = self.op(); let pris = n * o.pris as i64; let skatt = pris / MARKNADSSKATT as i64;
                let r = if o.saljare == id { vec![(marknad(b), o.sak, -n), (id as i64, o.sak, n)] } else { vec![(marknad(b), o.sak, -n), (id as i64, o.sak, n), (id as i64, Sak::Bris, -pris), (o.saljare as i64, Sak::Bris, pris - skatt), (VARLDEN, Sak::Bris, skatt)] };
                if !self.bok.flytta(op, "torget", &r) { nej!("har_inte_rad") }
                let kvar = o.antal - n as u32; if kvar == 0 { self.bud.remove(&b); } else { self.bud.get_mut(&b).unwrap().antal = kvar; }
                self.andrat.insert("bud"); self.andra(id); self.andra(o.saljare);
                if o.saljare != id { self.notera(id, Spar::Handel); self.sag(o.saljare, "salt", &[&n.to_string(), &o.sak.0.to_string(), &(pris - skatt).to_string()]); let (x, y) = ((id, self.kar[&id].d.mer.folk), (o.saljare, self.kar[&o.saljare].d.mer.folk)); if pris >= 5 { self.saml.samarbete(x, y, Gemensamt::Handel, nu); } }
                self.marknad(id);
            }
            Kmd::SeMarknad => self.marknad(id),
            Kmd::Karavan(till) => {
                let k = &self.kar[&id].d.mer; let (folk, grupp) = (k.folk, k.gruppid);
                if till > 3 || !k.valt { return; }
                let fran = (0..4u8).find(|i| p2.distance(by(*i as usize)) < BY_FRED);
                if (fran.is_none() && !i_la) || fran == Some(till) || pl.rum != 0 { nej!("fel_plats") }
                if self.vagnar.values().any(|v| v.0.agare == id) { nej!("har_vagn") }
                let v = 1u64 << 62 | (slump64() >> 17);
                let op = self.op(); if !self.bok.flytta(op, "karavan", &[(id as i64, Sak::Bris, -(KARAVAN_INSATS as i64)), (vagn(v), Sak::Bris, KARAVAN_INSATS as i64)]) { nej!("har_inte_rad") }
                let varde = karavan_varde(p2.distance(by(till as usize)));
                let start = fran.map_or(LA, |f| by(f as usize)); let ut = (by(till as usize) - start).normalize() * 30.0 + start; let pos = vec3(ut.x, hojd(ut.x, ut.y) + 0.5, ut.y);
                self.vagnar.insert(v, (Vagn0 { id: v, agare: id, folk, fran: fran.unwrap_or(4), till, varde, start: nu }, Instant::now())); self.andrat.insert("vagnar"); self.andra(id);
                if let Some(n) = self.agare(pos) { self.ut.push((n, FranHjarta::Vagn { id: v, agare: id, folk, fran: fran.unwrap_or(4), till, grupp, pos })); } self.sag(id, "karavan_start", &[&till.to_string(), &varde.to_string()]);
            }
            Kmd::Duell(n) => { let Some(b) = self.hitta_inne(&n).filter(|b| *b != id && self.nara(id, *b, 40.0)) else { nej!("ingen_sadan") }; self.kar.get_mut(&b).unwrap().bjud_duell = id; let x = self.namn(id); self.sag(b, "bjuden_duell", &[&x]); }
            Kmd::DuellJa => { let a = std::mem::take(&mut self.kar.get_mut(&id).unwrap().bjud_duell); if a == 0 || !self.kar[&a].inne || self.kar[&a].d.mer.duell != 0 || self.kar[&id].d.mer.duell != 0 || !self.nara(id, a, 40.0) { return; } self.kar.get_mut(&a).unwrap().d.mer.duell = id; self.kar.get_mut(&id).unwrap().d.mer.duell = a; self.andra(a); self.andra(id); for i in [a, id] { self.sag(i, "duell_start", &[]); } }
            Kmd::Exportera => { let k = self.varldsnyckel(); let mut x = Export { version: 2, bonus: self.kar[&id].d.mer.fron.saturating_sub(self.kar[&id].d.mer.suckar.len() as u16), mer: self.mer(id), varld: String::new(), intyg: String::new() }; x.skriv_under(&k); self.till(id, TillKlient::Karaktar(serde_json::to_vec_pretty(&x).unwrap())); }
        }
    }
    fn nara(&self, a: u64, b: u64, r: f32) -> bool { self.kar[&a].d.pos.distance(self.kar[&b].d.pos) < r && self.kar[&a].rum == self.kar[&b].rum }
    fn sluta_duell(&mut self, id: u64) { let d = std::mem::take(&mut self.kar.get_mut(&id).unwrap().d.mer.duell); if d != 0 { self.andra(id); if let Some(k) = self.kar.get_mut(&d) { k.d.mer.duell = 0; k.andrad = true; } } }
    fn avbryt_byt(&mut self, id: u64) { if let Some(b) = self.kar.get_mut(&id).and_then(|k| k.byt.take()) { if let Some(k) = self.kar.get_mut(&b.med) { k.byt = None; } for i in [id, b.med] { self.till(i, TillKlient::Byte(None)); self.sag(i, "byte_avbrutet", &[]); } } }
    fn visa_byt(&mut self, id: u64) { let Some(med) = self.kar[&id].byt.as_ref().map(|b| b.med) else { return }; for (a, b) in [(id, med), (med, id)] { let (Some(x), Some(y)) = (self.kar[&a].byt.as_ref(), self.kar[&b].byt.as_ref()) else { return }; let l = BytLage { med: self.namn(b), mitt: x.ger.clone(), ditt: y.ger.clone(), jag_klar: x.klar, du_klar: y.klar }; self.till(a, TillKlient::Byte(Some(l))); } }
    fn marknad(&mut self, id: u64) { let mut v: Vec<Bud> = self.bud.values().map(|b| Bud { id: b.id, sak: b.sak.0, antal: b.antal, pris: b.pris, saljare: self.namn(b.saljare), egen: b.saljare == id }).collect(); v = shortlist(v); self.till(id, TillKlient::Marknad(v)); }
    fn chatt(&mut self, id: u64, kanal: Kanal, till: &str, text: &str) {
        let text: String = text.chars().filter(|c| !c.is_control()).take(240).collect(); if text.trim().is_empty() { return; }
        let fran = self.namn(id); let m = &self.kar[&id].d.mer; let (folk, grupp, klan, valt) = (m.folk, m.gruppid, m.klan, m.valt);
        let v: Vec<u64> = match kanal {
            Kanal::Viska => { let Some(b) = self.hitta_inne(till) else { self.till(id, TillKlient::Nej("ingen_sadan".into())); return }; vec![id, b] }
            _ => self.kar.iter().filter(|(_, k)| k.inne && match kanal { Kanal::Folk => valt && k.d.mer.valt && k.d.mer.folk == folk, Kanal::Grupp => grupp != 0 && k.d.mer.gruppid == grupp, Kanal::Klan => klan != 0 && k.d.mer.klan == klan, _ => true }).map(|k| *k.0).collect(),
        };
        for i in v { if !self.kar[&i].d.mer.blockerade.contains(&fran) { self.till(i, TillKlient::Chatt { kanal, fran: fran.clone(), text: text.clone() }); } }
    }
    fn ga_in(&mut self, id: u64, fyll: u8, pl: Plats) {
        if pl.rum != 0 { return; }
        let p = vec2(pl.pos.x, pl.pos.z);
        let under = ar_under(pl.pos.y);
        let mall = if under { let m = REGION[2].mitt; (p.distance(m - m.normalize() * 30.0) < 20.0).then_some(URANDAN) } else { (0..4).find(|&i| p.distance(dungeon(i)) < 16.0).or_else(|| (0..4).find(|&i| p.distance(REGION[i].mitt) < 18.0).map(|i| i + RAID0)) };
        let Some(mall) = mall else { self.till(id, TillKlient::Nej("ingen_ingang".into())); return };
        let g = self.kar[&id].d.mer.gruppid;
        match entrance(&self.inst, mall, self.saml.gap, id, g) {
            Ok(Some(room)) => { self.slapp_in(vec![id], room, mall); return; }
            Err(reason) => { self.till(id, TillKlient::Nej(reason.into())); return; }
            Ok(None) => {}
        }
        let max = MALLAR[mall].grupp.1 as usize;
        let mut v = vec![id];
        if g != 0 { for &i in &self.grupper[&g] { if i != id && self.kar[&i].inne && self.kar[&i].rum == 0 && self.kar[&i].d.pos.distance(pl.pos) < 70.0 && v.len() < max { v.push(i); } } }
        let fyll = (fyll as usize).min(max - v.len()) as u8;
        let Some(n) = self.noder.iter().filter(|n| !n.1.mesh.is_empty()).min_by_key(|n| n.1.spelare as usize + self.inst.values().filter(|i| i.nod == *n.0).count() * 5).map(|n| *n.0) else { return };
        self.rumnr += 1; let rum = self.rumnr;
        self.inst.insert(rum, Inst { nod: n, mall: mall as u8, n: v.len() as u8, fyll, grupp: g, skapad: Instant::now(), medlemmar: v.clone() });
        // The map must reach every process before the players
        self.version += 1; let k = self.karta(); for n in self.noder.values() { n.ror.skicka(&FranHjarta::Karta(k.clone())); }
        self.slapp_in(v, rum, mall);
    }
    fn slapp_in(&mut self, v: Vec<u64>, rum: u32, mall: usize) {
        let start = karna::instans::Instans::ny(mall).start;
        for (i, id) in v.into_iter().enumerate() { let k = self.kar.get_mut(&id).unwrap(); k.rum = rum; if let Some(n) = k.nod { self.ut.push((n, FranHjarta::Flytta { id, rum, pos: start + vec3((i % 5) as f32 * 0.7 - 1.4, 0.2, -(i as f32 / 5.0).floor() * 0.6) })); } if let Some(x) = self.inst.get_mut(&rum) && !x.medlemmar.contains(&id) { x.medlemmar.push(id); } }
        let _ = zon;
    }
}
// A returning party can rejoin its own encounter during a change of cycle.
// Someone newly arriving via freight must still wait for all four pillars.
fn entrance(rooms: &HashMap<u32, Inst>, template: usize, open: bool, id: u64, group: u32)
    -> Result<Option<u32>, &'static str>
{
    let closed = template == URANDAN && !open;
    for (&room, instance) in rooms {
        if instance.mall as usize == template && (instance.medlemmar.contains(&id)
            || (!closed && group != 0 && instance.grupp == group)) {
            return Ok(Some(room));
        }
    }
    if closed { Err("deep_gate_closed") } else { Ok(None) }
}

/// The character as a file. Readable JSON, so that it is truly yours.
#[derive(Serialize, Deserialize)]
pub struct Export { pub version: u32, pub bonus: u16, pub mer: JagMer, #[serde(default)] pub varld: String, #[serde(default)] pub intyg: String }
/// The world signs the file when it is saved. Anyone can read it, but whoever changes a number breaks the signature.
/// The public key comes along, so the file can be checked even when the world it comes from is gone.
impl Export {
    fn text(&self) -> Vec<u8> { serde_json::to_vec(&serde_json::json!([self.version, self.bonus, self.mer, self.varld])).unwrap() }
    fn skriv_under(&mut self, k: &ed25519_dalek::SigningKey) { use ed25519_dalek::Signer; self.varld = hex(k.verifying_key().as_bytes()); self.intyg = hex(&k.sign(&self.text()).to_bytes()); }
    pub fn akta(&self) -> bool {
        let Some((k, i)) = ohex::<32>(&self.varld).zip(ohex::<64>(&self.intyg)) else { return false };
        ed25519_dalek::VerifyingKey::from_bytes(&k).is_ok_and(|k| k.verify_strict(&self.text(), &ed25519_dalek::Signature::from_bytes(&i)).is_ok())
    }
}
fn hex(b: &[u8]) -> String { b.iter().map(|x| format!("{x:02x}")).collect() }
fn ohex<const N: usize>(s: &str) -> Option<[u8; N]> { if s.len() != N * 2 || !s.is_ascii() { return None; } let mut u = [0; N]; for (i, x) in u.iter_mut().enumerate() { *x = u8::from_str_radix(&s[i * 2..i * 2 + 2], 16).ok()?; } Some(u) }

#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn a_flood_of_one_ware_leaves_the_others_on_the_market() {
        let offer = |id, sak, pris, egen| Bud { id, sak, antal: 1, pris, saljare: String::new(), egen };
        let mut v: Vec<_> = (0..900).map(|i| offer(i, 3, 5 + i as u32, false)).collect();
        v.extend([offer(1000, 90, 7, false), offer(1001, 91, 8, false), offer(1002, 3, 9999, true)]);
        let v = shortlist(v);
        assert_eq!(v.len(), 300);
        assert_eq!(v[0].id, 1002);
        assert!([0, 1, 1000, 1001].iter().all(|id| v.iter().any(|b| b.id == *id)));
    }
    #[test]
    fn unreadable_records_stop_the_world_and_stay_on_disk() {
        let file = std::env::temp_dir().join(format!("veyr-unreadable-{}.varld", std::process::id()));
        let path = file.to_str().unwrap().to_string();
        let open = || Hjarta::ny(crate::val(0, path.clone()));
        for key in ["samhalle", "klaner", "baser", "bud", "vagnar", "shelves"] {
            let mut bok = Bok::oppna(&path).unwrap();
            bok.spara(key, "{broken");
            bok.klar();
            drop(bok);
            let error = open().err().map(|e| e.to_string()).unwrap_or_default();
            assert!(error.contains(key), "{key}: {error}");
            let bok = Bok::oppna(&path).unwrap();
            assert_eq!(bok.las(key).as_deref(), Some("{broken"));
            bok.db.execute("DELETE FROM kv WHERE nyckel = ?1", [key]).unwrap();
        }
        Bok::oppna(&path).unwrap().db.execute("INSERT INTO kar (id, namn, data) VALUES (7, 'perry', '{broken')", []).unwrap();
        assert!(open().err().is_some_and(|e| e.to_string().contains("traveller 7")));
        for end in ["", ".las", "-wal", "-shm"] { let _ = std::fs::remove_file(format!("{path}{end}")); }
    }
    #[test]
    fn a_ruined_world_comes_back_from_its_backup() {
        let file = std::env::temp_dir().join(format!("veyr-backup-{}.varld", std::process::id()));
        let path = file.to_str().unwrap().to_string();
        let copy = format!("{path}.bak");
        let wipe = || for end in ["", "-wal", "-shm"] { let _ = std::fs::remove_file(format!("{path}{end}")); };
        let open = || Hjarta::ny(crate::val(0, path.clone()));
        let travellers = || Bok::oppna(&path).unwrap().db.query_row("SELECT COUNT(*) FROM kar", [], |r| r.get::<_, i64>(0)).unwrap();
        wipe();
        let _ = std::fs::remove_file(&copy);
        drop(open().unwrap());
        assert!(!std::path::Path::new(&copy).exists(), "nobody has lived here yet");
        {
            let mut bok = Bok::oppna(&path).unwrap();
            let data = serde_json::to_string(&Data::default()).unwrap();
            bok.db.execute("INSERT INTO kar (id, namn, data) VALUES (7, 'perry', ?1)", [data]).unwrap();
            assert!(bok.flytta(1, "stock", &[(0, Sak::Tra, -3), (7, Sak::Tra, 3)]));
            bok.klar();
        }
        drop(open().unwrap());
        let good = std::fs::read(&copy).unwrap();
        // A ledger that no longer balances, a ruined file and a new world all leave the copy alone.
        Bok::oppna(&path).unwrap().db.execute("UPDATE saldo SET antal = 9 WHERE konto = 7", []).unwrap();
        drop(open().unwrap());
        assert_eq!(std::fs::read(&copy).unwrap(), good);
        wipe();
        std::fs::write(&path, b"not a world at all, just some bytes").unwrap();
        assert!(open().is_err());
        wipe();
        drop(open().unwrap());
        assert_eq!((travellers(), std::fs::read(&copy).unwrap()), (0, good));
        wipe();
        std::fs::copy(&copy, &path).unwrap();
        let world = open().unwrap();
        assert!(world.kar.contains_key(&7));
        assert_eq!(world.bok.har(7, Sak::Tra), 3);
        // The same copy can be taken while the world is open.
        let other = rusqlite::Connection::open(&path).unwrap();
        Bok::backup(&other, &copy).unwrap();
        drop((world, other));
        wipe();
        for end in [".las", ".bak"] { let _ = std::fs::remove_file(format!("{path}{end}")); }
    }
    #[test]
    fn a_worker_keeps_its_traveller_when_the_coordinator_restarts() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.lagg_kar(7, Data::default());
        h.fran_nod(1, TillHjarta::Framme { id: 7, epok: 4 });
        assert!(h.kar[&7].inne && h.kar[&7].epok == 4);
        // A late report from an earlier connection must not take over.
        h.fran_nod(2, TillHjarta::Framme { id: 7, epok: 3 });
        assert_eq!(h.kar[&7].nod, Some(1));
    }
    #[test]
    fn regional_travel_does_not_unlock_the_final_raid() {
        let mut world = Samhalle::default();
        let mut rooms = HashMap::new();
        let enter = |rooms: &HashMap<u32, Inst>, gap, id| entrance(rooms, URANDAN, gap, id, 11);
        for pillar in [2, 0, 3, 1] {
            assert_eq!(enter(&rooms, world.gap, 7), Err("deep_gate_closed"));
            assert_eq!(entrance(&rooms, RAID0, world.gap, 7, 11), Ok(None));
            world.vack(pillar);
        }
        assert_eq!(enter(&rooms, world.gap, 7), Ok(None));
        rooms.insert(42, Inst { nod: 1, mall: URANDAN as u8, n: 1, fyll: 0, grupp: 11,
            skapad: Instant::now(), medlemmar: vec![7] });
        assert_eq!(enter(&rooms, true, 8), Ok(Some(42)));
        assert_eq!(enter(&rooms, false, 7), Ok(Some(42)));
        assert_eq!(enter(&rooms, false, 8), Err("deep_gate_closed"));
        assert_eq!(entrance(&rooms, URANDAN, true, 8, 0), Ok(None));
    }

    #[test]
    fn meal_replay_refreshes_the_new_owner_after_one_debit() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.lagg_kar(7, Data::default());
        assert!(h.bok.flytta(1, "stock", &[(0,Sak::Soppa,-2), (7,Sak::Soppa,2)]));
        for owner in [1, 2] {
            h.fran_nod(owner, TillHjarta::Framme { id: 7, epok: 0 });
            h.fran_nod(owner, TillHjarta::Op(2, Op::At { id: 7, sak: Sak::Soppa }));
            assert!(h.ut.iter().any(|(n, m)| *n == owner
                && matches!(m, FranHjarta::Klar { op: 2, ok: true })));
            assert!(h.kar[&7].andrad);
            h.spola();
            assert_eq!(h.kar[&7].nod, Some(owner));
            assert_eq!(h.mer(7).antal(Sak::Soppa), 1);
        }
        assert_eq!(Bok::revision(&h.bok.db), Ok((2,2)));
    }

    #[test]
    fn island_barter_balances_once_and_refuses_a_stale_location() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.lagg_kar(7, Data::default());
        let (x,z,y,_) = OAR[23];
        let cell = Cell::vid(0,vec3(x,y,z));
        let worker = (-1..=1).flat_map(|u| (-1..=1).map(move |v| Cell {
            x: cell.x + u, z: cell.z + v, ..cell
        })).flat_map(crate::innehall::befolkning)
            .find(|b| b.sort == Sort::Folk && crate::innehall::islands::near_worker_path(23, b.pos))
            .expect("resident on the island");
        let (payment,n,product) = barter_terms(23).unwrap();
        let n = i64::from(n);
        let here = Plats { pos: worker.pos, ..Default::default() };
        let balances = |h: &Hjarta| (h.bok.har(7,payment),h.bok.har(7,product),h.bok.antal);
        h.kmd(7,Kmd::Barter(23),here);
        assert_eq!(balances(&h),(0,0,0));
        assert!(h.bok.flytta(1,"supplies",&[(7,payment,n), (VARLDEN,payment,-n)]));
        for stale in [
            Plats { pos: here.pos - Vec3::Y * 180., ..here },
            Plats { pos: here.pos + Vec3::Z * 16., ..here },
            Plats { rum: 1, ..here }, Plats { strid: true, ..here },
        ] {
            h.kmd(7,Kmd::Barter(23),stale);
            assert_eq!(balances(&h),(n,0,1));
        }
        h.kmd(7,Kmd::Barter(u16::MAX),here);
        assert_eq!(balances(&h),(n,0,1));
        h.kmd(7,Kmd::Barter(23),here);
        assert_eq!(balances(&h),(0,1,2));
        assert!(h.kar[&7].andrad);
        h.kmd(7,Kmd::Barter(23),here);
        assert_eq!(balances(&h),(0,1,2));
        h.bok.klar();
        assert_eq!(Bok::revision(&h.bok.db),Ok((2,2)));
    }

    #[test]
    fn early_login_retries_without_creating_a_stranded_character() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let addr = "127.0.0.1:12345".parse().unwrap();
        let mut client = Lank::ny(17, 1);
        client.skicka(&pack(&FranKlient::StartAt {
            namn: "Amber".into(), nyckel: "test-world".into(), version: VERSION, origin: 2,
        }));
        let mut packets = vec![];
        client.paket(20, &[], &mut packets);
        assert!(!packets.is_empty());
        for packet in packets.drain(..) { h.udp_in(addr, packet); }
        assert!(h.lankar.is_empty() && h.kar.is_empty());
        // If no worker ever arrives, the existing explicit error still applies.
        h.start -= Duration::from_secs(6);
        client.paket(6_050, &[], &mut packets);
        for packet in packets { h.udp_in(addr, packet); }
        assert_eq!(h.kar.len(), 1);
        assert_eq!(h.kar[&h.hitta("Amber").unwrap()].d.pos, karna::uppdrag::start(2).unwrap());
    }

    #[test]
    fn one_address_cannot_keep_the_others_from_logging_in() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.start -= Duration::from_secs(6);
        let hello = |token: u64, namn: &str| {
            let mut l = Lank::ny(token, 1);
            l.skicka(&pack(&FranKlient::Logga { namn: namn.into(), nyckel: "test-world".into(), version: VERSION }));
            let mut out = vec![];
            l.paket(20, &[], &mut out);
            out
        };
        let junk = hello(1, "?");
        for token in 1..3_000u64 {
            for p in &junk { let mut p = p.clone(); p[..8].copy_from_slice(&token.to_le_bytes()); h.udp_in("192.0.2.1:9".parse().unwrap(), p); }
        }
        assert_eq!(h.lankar.len(), 256);
        for p in hello(9_001, "Amber") { h.udp_in("192.0.2.2:9".parse().unwrap(), p); }
        assert!(h.hitta("Amber").is_some());
        h.start -= Duration::from_secs(60);
        h.udp_ut();
        assert!(h.lankar.is_empty() && h.per_address.is_empty(), "silent links are let go");
    }

    #[test]
    fn previous_cliff_and_travel_prediction_cannot_join_new_physics() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        for origin in 0..=4 {
            for v in [4, 5, 6] {
                assert_eq!(h.logga("Lark", "test-world", v, None, origin).unwrap_err(), "fel_version");
                assert_eq!(h.logga("Lark", "test-world", v, Some(vec![]), origin).unwrap_err(), "fel_version");
            }
        }
        assert!(h.kar.is_empty() && h.hitta("Lark").is_none());
    }
    #[test]
    fn birthplace_is_bounded_and_only_applied_on_first_login() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let key = "test-world";
        for origin in 5..=255 {
            assert_eq!(h.logga("Lark", key, VERSION, None, origin).unwrap_err(), "fel_plats");
        }
        assert!(h.kar.is_empty() && h.hitta("Lark").is_none());
        for origin in 0..=4 {
            let name = format!("Lark{origin}");
            // An empty server has no world node. Retrying once one starts must
            // reuse the character and the original supplies.
            assert_eq!(h.logga(&name, key, VERSION, None, origin).unwrap_err(), "ingen_varld");
            let id = h.hitta(&name).unwrap();
            let spawn = h.kar[&id].d.pos;
            assert_eq!(spawn, karna::uppdrag::start(origin).unwrap());
            assert!(!h.kar[&id].d.mer.valt);
            assert_eq!(h.logga(&name, key, VERSION, None, (origin + 1) % 5).unwrap_err(), "ingen_varld");
            assert_eq!(h.kar[&id].d.pos, spawn);
            assert_eq!(h.bok.har(id as i64, Sak::Bar), 5);
        }
    }

    #[test]
    fn canopy_and_orchard_saves_restore_buried_travellers_and_leave_flight_alone() {
        let world = Varld::ny();
        for local in [green_lid::position(vec2(132., 39.)), orchard_path()[4]] {
            let ledge = vec3(local.x, world.hojd(local.x, local.y, true), local.y);
            check_ledge(ledge);
        }
    }

    fn check_ledge(ledge: Vec3) {
        for legacy in [true, false] {
            assert_eq!(reload(ledge - Vec3::Y * 21., legacy), ledge);
            assert_eq!(reload(ledge, legacy), ledge);
            let above = ledge + Vec3::Y * 10.;
            assert_eq!(reload(above, legacy), if legacy { ledge } else { above });
        }
    }

    fn reload(p: Vec3, legacy: bool) -> Vec3 {
        let mut save = serde_json::to_value(Data { pos: p, ..Default::default() }).unwrap();
        if legacy { save.as_object_mut().unwrap().remove("journal"); }
        las_kar(&save.to_string()).unwrap().pos
    }

    #[test]
    fn old_walls_release_travellers_and_new_landings_are_stable() {
        for town in towns::all() {
            for b in &town.buildings {
                if matches!(b.kind, towns::Use::Monument | towns::Use::Ruin) { continue; }
                let gate = b.world(vec3(0.,0.,b.hz-0.75));
                assert_eq!(reload(gate,false),gate,"{b:?}");
                let wall=b.world(vec3(b.hx-0.12,0.,0.));
                let free=reload(wall,false);
                assert_ne!(free,wall,"{b:?}");
                assert_eq!(reload(free,false),free,"{b:?}");
                let flight=b.pos+Vec3::Y*45.;
                assert_eq!(reload(flight,false),flight);
                if b.floors>1 {
                    let landing=b.world(towns::stair(b).1);
                    assert_eq!(reload(landing,false),landing,"{b:?}");
                }
            }
        }
    }

    #[test]
    fn distant_saves_keep_their_layer_and_stop_at_the_square() {
        for &(_, q) in expanse::reach::SIGHTS {
            let at = |y| vec3(q.x, y, q.y);
            let ground = surface_floor(q.x,q.y);
            let bottom = under_floor(q.x,q.y);
            let island = o_yta(q.x,q.y).unwrap();
            for y in [ground,bottom,island,island+37.,ground+31.] {
                assert_eq!(reload(at(y),false),at(y));
            }
            assert_eq!(reload(at(ground-4.),false),at(ground));
            assert_eq!(reload(at(bottom-4.),false),at(bottom));
        }
        let offshore = vec3(28000., -57., -17000.);
        assert!(surface_floor(offshore.x,offshore.z) < -57.);
        assert_eq!(reload(offshore,false),vec3(offshore.x,-0.9,offshore.z));
        let edge=vec3(-HALF_WORLD,12.,HALF_WORLD);
        assert_eq!(reload(edge+vec3(-1.,0.,1.),false),edge);
    }

    #[test]
    fn reach_saves_restore_swimming_depth_without_disturbing_flight_or_shallows() {
        use expanse::reach::waters::{runs, sample};
        // Compare recovery with the swimmer's actual collision surface,
        // including the sloping triangles over the lip of a fall.
        let world = Varld::ny();
        let outside = karna::kropp::Omgivning {
            varld: &world, rum: &karna::instans::Rum::Varld, tid: 0.,
            extra: &[], falt: &|_, _| None, borta: &|_| false,
        };
        let fall = runs().iter().find(|r| r.has_fall() && r.low > 0.).unwrap();
        for q in [runs()[2].from, runs()[8].at(0.4), runs()[8].to, fall.at(0.54)] {
            let at = |y| vec3(q.x, y, q.y);
            let floor = surface_floor(q.x, q.y);
            let level = outside.vatten(at(floor));
            assert!(level > 0. && floor < level - 1.35);
            for legacy in [true, false] {
                for y in [floor - 4., floor, level - 1.35] {
                    assert_eq!(reload(at(y), legacy), at(level - 0.9));
                }
                for y in [level - 1.1, level - 0.9, level - 0.7, level + 8., 650.] {
                    assert_eq!(reload(at(y), legacy), at(y));
                }
            }
        }
        let fen = runs()[11].to;
        let vent = runs()[20].at(0.42);
        assert!(sample(fen).unwrap().marsh);
        assert!(sample(vent).unwrap().lava);
        for q in [fen, vent] {
            let support = vec3(q.x, surface_floor(q.x, q.y), q.y);
            assert!(support.y > sample(q).unwrap().level - 0.9);
            for legacy in [true, false] {
                assert_eq!(reload(support - Vec3::Y * 4., legacy), support);
                assert_eq!(reload(support, legacy), support);
            }
        }
    }

    #[test]
    fn loaded_yards_and_quarry_recover_only_obstructed_saves() {
        for legacy in [true,false] {
            for w in wards::all() {
                let ground = w.yard();
                let top = vec3(ground.x,w.screen().y1,ground.z);
                assert_eq!(reload(ground,legacy),top);
                assert_eq!(reload(top,legacy),top);
                let free = ground+Vec3::Y*4.;
                assert_eq!(reload(free,legacy),free);
            }
            let (x,z,y,_) = OAR[179];
            let cliff = vec3(x-151.,y,z-65.);
            let landed = reload(cliff,legacy);
            assert_eq!(landed.y,o_hojd(cliff).unwrap());
            assert!(landed.y > y+40.);
            for p in [cliff-Vec3::Y*25.,landed,landed+Vec3::Y*5.] {
                assert_eq!(reload(p,legacy),p);
            }
        }
    }

    #[test]
    fn relief_recovery_distinguishes_floor_roof_and_open_air() {
        for legacy in [true, false] {
            for cut in &vaults::CUTS {
                for slab in cut.spans() {
                    let p = vec3(slab.x,cut.bed,slab.z);
                    assert_eq!(reload(p,legacy),p);
                    assert_eq!(reload(p-Vec3::Y*8.,legacy),p);
                    assert_eq!(reload(p.with_y(slab.y0+0.5),legacy),p.with_y(slab.y1));
                    let air=p.with_y(slab.y1+18.);
                    assert_eq!(reload(air,legacy),air);
                }
            }
            let top = vec3(-143.,surface_floor(-143.,-1118.),-1118.);
            assert_eq!(reload(top-Vec3::Y*37.,legacy),top);
            let shaft = vec3(0.,-50.,0.);
            assert_eq!(reload(shaft,legacy),shaft);
            let (x,z,base,_) = OAR[51];
            let below=vec3(x,base-3.,z);
            assert_eq!(reload(below,legacy),below);
            let ridge=vec3(1670.,under_floor(1670.,0.),0.);
            assert_eq!(reload(ridge-Vec3::Y*40.,legacy),ridge);
        }
    }

    #[test]
    fn raised_beaches_restore_only_buried_travellers() {
        let world = Varld::ny();
        for island in strand::islands() {
            let q = island.centre;
            let dry = vec3(q.x, world.hojd(q.x, q.y, false), q.y);
            let sea = island.point(-133., 0.);
            let swim = vec3(sea.x, -0.9, sea.y);
            assert!(dry.y > 0. && world.hojd(sea.x, sea.y, false) < swim.y, "{}", island.name);
            for p in [island.point(17.37, 5.9), island.point(-19.1, 0.47)] {
                assert_eq!(surface_floor(p.x, p.y), world.hojd(p.x, p.y, false));
            }
            for legacy in [true, false] {
                assert_eq!(reload(vec3(q.x, -0.9, q.y), legacy), dry);
                for p in [dry, dry + Vec3::Y * 4., dry + Vec3::Y * 310., swim] {
                    assert_eq!(reload(p, legacy), p);
                }
            }
        }
    }

    #[test]
    fn raised_riverbeds_keep_swimmers_under_the_bridge() {
        for river in rivers::all() {
            let at = river.nodes[5];
            let wet = at - Vec3::Y * 0.9;
            let deck = wards::all()[river.index].span().unwrap().0;
            for legacy in [true, false] {
                assert_eq!(reload(wet, legacy), wet);
                assert_eq!(reload(deck, legacy), deck);
                assert!(reload(at - Vec3::Y * 25., legacy).distance(wet) < 0.001);
            }
        }
    }

    #[test]
    fn inkwell_saves_respect_swimming_and_the_raised_banks() {
        let world = Varld::ny();
        let pool = inkwell::position(51., -7.);
        let swim = vec3(pool.x, inkwell::level() - 0.9, pool.y);
        assert!(world.hojd(pool.x, pool.y, true) < swim.y - 3.);
        let bank = inkwell::position(85., 5.);
        let dry = vec3(bank.x, world.hojd(bank.x, bank.y, true), bank.y);
        assert!(dry.y > inkwell::level());
        for legacy in [true, false] {
            for dy in [-0.15, 0., 0.1] {
                let p = swim + Vec3::Y * dy;
                assert_eq!(reload(p, legacy), p);
            }
            assert_eq!(reload(swim - Vec3::Y * 3., legacy), swim);
            assert_eq!(reload(dry - Vec3::Y * 4., legacy), dry);
        }
        let high = swim + Vec3::Y * 8.;
        assert_eq!(reload(high, false), high);
        assert_eq!(reload(high, true), swim);
    }

    #[test]
    fn yttre_djupet_ger_stod_at_gamla_positioner() {
        let v = Varld::ny();
        for p in [vec3(1440.,UNDER+70.,1.),vec3(-1522.,UNDER+70.,-11.)] {
            let post = serde_json::json!({"mer": Data::default().mer, "pos": p});
            let d = las_kar(&post.to_string()).unwrap();
            assert_eq!(d.pos,vec3(p.x,v.hojd(p.x,p.z,true),p.z));
            assert!(d.pos.y < p.y-40.);
            let mut ny = d;
            ny.pos = p;
            assert_eq!(las_kar(&serde_json::to_string(&ny).unwrap()).unwrap().pos,p);
        }
        for p in [START, vec3(0.,UNDER+25.,562.), vec3(1500.,8.,0.)] {
            let post = serde_json::json!({"mer": Data::default().mer, "pos": p});
            assert_eq!(las_kar(&post.to_string()).unwrap().pos,p);
        }
    }

    #[test]
    fn yttre_agare_vid_inloggning_och_vid_spel() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let mut sim = crate::sim::Sim::ny(1);
        // Give each slot a distinct owner. A wrong axis, scale factor or
        // sort order would change ownership after login.
        for x in -RAND..RAND {
            for z in -RAND..RAND {
                let nr = 1 + h.agare.len() as u32;
                h.agare.push((Cell { rum: 0, under: false, x, z }, nr));
                sim.agare.insert((x, z), nr);
            }
        }
        let besok = |p: Vec3| {
            let gammal = serde_json::json!({"mer": Data::default().mer, "pos": p});
            let d: Data = serde_json::from_value(gammal).unwrap();
            assert_eq!(d.pos, p);
            let agare = h.agare(d.pos).unwrap();
            assert_eq!(sim.cellagare(Cell::vid(0, p)), Some(agare));
            agare
        };
        // Older saves can be just inside the former shoreline or at sea.
        for x in [570., 1310., 1550., 2688., 3370., 3840.] {
            assert_ne!(besok(vec3(x, 8., 0.)), besok(vec3(-x, UNDER, 0.)));
        }
        assert_ne!(besok(vec3(1550., 8., 0.)), besok(vec3(2688., 8., 0.)));
        let agare: std::collections::HashSet<_> = YTTRE.iter()
            .map(|ort| besok(vec3(ort.mitt.x, 8., ort.mitt.y))).collect();
        assert_eq!(agare.len(), YTTRE.len());
    }

    #[test]
    fn gjuteriets_verkan_sparas_en_gang_och_bestaar_cykeln_ut() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.lagg_kar(7, Data::default());
        let fynd = |hel| Op::Klarat { mall: 0, spelare: vec![7], klapp: Some(hel) };
        assert!(h.gor(11, fynd(false)));
        assert_eq!(h.saml.klapp, Some(false));
        let pengar = h.bok.har(7, Sak::Bris);
        assert!(pengar > 0);
        h.spola();
        // The same event can come again after a reconnection.
        assert!(!h.gor(11, fynd(true)));
        assert_eq!(h.saml.klapp, Some(false));
        assert_eq!(h.bok.har(7, Sak::Bris), pengar);
        assert!(h.gor(12, fynd(true)));
        assert!(h.gor(13, fynd(false)));
        assert_eq!(h.kar[&7].d.mer.fron, 2);
        h.spola();
        let data = h.bok.las("samhalle").unwrap();
        let mut s: Samhalle = serde_json::from_str(&data).unwrap();
        assert_eq!(s.klapp, Some(true));
        s.befria(0.);
        s.ticka(4. * DYGN, 1.);
        assert_eq!((s.cykel, s.klapp), (2, None));
        let mut gammal: serde_json::Value = serde_json::from_str(&data).unwrap();
        gammal.as_object_mut().unwrap().remove("klapp");
        let s: Samhalle = serde_json::from_value(gammal).unwrap();
        assert_eq!(s.klapp, None);
    }
    #[test]
    fn egen_tid_for_den_lokala_varlden() {
        let nu = 1_800_000_123.25;
        let opens = |day: i32| bastid(nu + day as f64 * 1440., None, None, true);
        let wet = |t: f64| (0..30).any(|k| karna::kropp::ground::rain(karna::varld::START, t + k as f64 * 10.) >= 0.55);
        let rainy = (0..60).filter(|d| wet(((nu / 1440.).floor() + *d as f64) * 1440. + 45.)).count();
        println!("{rainy} of 60 mornings open wet");
        assert!(rainy > 0 && (0..60).all(|d| !wet(opens(d))));
        let ny = bastid(nu, None, None, true);
        assert_eq!(ny.rem_euclid(1440.), 45.);
        assert_eq!(bastid(nu + 86_400., Some(ny + 3.5), None, true), ny + 3.5);
        assert_eq!(bastid(nu, Some(0.), None, true), 0.);
        assert_eq!(bastid(nu, Some(ny), None, false), nu);
        assert_eq!(bastid(nu, Some(nu + 3.), None, false), nu + 3.);
        assert_eq!(bastid(nu, None, Some(15.), true), 15.);
        assert_eq!(bastid(nu, Some(21.), Some(15.), true), 21.);
    }
    #[test]
    fn en_varld_kan_bara_oppnas_pa_ett_stalle() {
        let fil = std::env::temp_dir().join(format!("bio-las-{}.varld", std::process::id())).display().to_string();
        let val = |port| crate::val(port, fil.clone());
        let a = Hjarta::ny(val(28_801)); assert!(a.is_ok()); assert!(Hjarta::ny(val(28_803)).is_err(), "två servrar på samma värld");
        drop(a); assert!(Hjarta::ny(val(28_805)).is_ok(), "ledig igen när den första har stängt");
        for e in ["", "-wal", "-shm", ".las"] { let _ = std::fs::remove_file(format!("{fil}{e}")); }
    }
}

#[cfg(test)]
mod ward_trade;
