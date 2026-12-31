//! En process som äger en del av världen: spelarnas anslutningar, överlämningar och intressestyrning.
use crate::innehall::{Bo, befolkning, kettle, ny_bo};
use crate::ipc::*;
use crate::sim::{Meal, Sim, Sp, Stat, Varelse};
use karna::data::{Lag, Sort};
use karna::kropp::{Indata, knapp};
use karna::nat::{Lank, token_ur};
use karna::proto::*;
use karna::strid::Zon;
use karna::varld::{Objekt, wards};
use karna::{HZ, Vec3, vec2, vec3};
use std::collections::{BTreeMap, HashMap, HashSet, VecDeque};
use std::net::{SocketAddr, TcpListener, TcpStream, UdpSocket};
use std::sync::Arc;
use std::sync::mpsc::{Receiver, Sender, channel};
use std::time::{Duration, Instant};

pub fn slump64() -> u64 { let mut b = [0u8; 8]; getrandom::fill(&mut b).unwrap(); u64::from_le_bytes(b) }

struct K { alias: u32, ver: u32, look: Silhouette, prio: f32, sedd: u64 }
mod coppice;
struct Klient {
    wood_centre: Vec3,
    // None until this viewer has opted in on the current worker.
    announced: Option<Silhouette>,
    offer: crate::innehall::islands::Offer,
    lank: Lank, adr: Option<SocketAddr>, id: u64, ko: VecDeque<Indata>, sist: u32, kredit: f32, kand: HashMap<u64, K>, alias: u32, bort: Option<u64>, ut: Vec<TillKlient>,
    mote: Option<karna::mote::Mote>, chatt: f32, faltplats: Vec3, rum: Option<u32>, merver: u32, vver: u32, ny: bool, sedd_input: u64,
}
pub enum H { Hjarta(Option<FranHjarta>), Mesh(u32, Option<Mesh>), Udp(SocketAddr, Vec<u8>) }
pub struct Nod {
    pub sim: Sim, id: u32, hadr: String, publik: String, udp: UdpSocket, udpadr: String, meshadr: String, ko: Receiver<H>, tx: Sender<H>, hjarta: Option<Ror>, hforsok: Instant,
    karta: Karta, inst: HashMap<u32, (u32, u8, u8, u8)>, roren: HashMap<u32, (String, Ror)>,
    klienter: HashMap<u64, Klient>, token: HashMap<u64, u64>, vidare: HashMap<u64, u32>, kasta: HashMap<u64, u32>,
    ops: BTreeMap<u64, Op>, opnr: u64, befolkad: HashMap<Cell, (Vec<Bo>, f64)>, vmer: VarldMer, vver: u32, start: Instant, tempo: f64,
    pub ms: f32, pub maxms: f32, pub efter: u32, pub byten: u32, bashp: HashMap<u64, f32>, vaken: HashSet<Cell>, pub byte_ut: u64,
}
const SYN_R: f32 = 110.0;

pub fn mesh_lyssna(tx: Sender<H>, host: &str) -> String {
    let l = TcpListener::bind((host, 0)).unwrap();
    let a = l.local_addr().unwrap().to_string();
    // Skrivhalvan sparas: släpps den stängs förbindelsen
    std::thread::spawn(move || { let mut kvar: Vec<Ror> = vec![]; for s in l.incoming().flatten() {
        let vem = std::cell::Cell::new(u32::MAX);
        kvar.retain(|r| !r.dod());
        kvar.push(koppla::<Mesh, H>(s, tx.clone(), move |m| { if let Some(Mesh::Hej(n)) = &m { vem.set(*n); } H::Mesh(vem.get(), m) }));
    } });
    a
}

impl Nod {
    pub fn ny(hjarta: &str, port: u16, publik: &str, intern: &str) -> Self {
        kettle::prepare();
        let (tx, ko) = channel();
        let udp = UdpSocket::bind(("0.0.0.0", port)).unwrap_or_else(|_| UdpSocket::bind(("0.0.0.0", 0)).unwrap());
        let p = udp.local_addr().unwrap().port();
        let las = udp.try_clone().unwrap();
        let t = tx.clone();
        std::thread::spawn(move || { let mut b = [0u8; 2048]; loop { match las.recv_from(&mut b) { Ok((n, a)) => if t.send(H::Udp(a, b[..n].to_vec())).is_err() { break }, Err(_) => std::thread::sleep(Duration::from_millis(1)) } } });
        let meshadr = mesh_lyssna(tx.clone(), intern);
        Nod { sim: Sim::ny(0), id: 0, hadr: hjarta.into(), publik: publik.into(), udp, udpadr: format!("{publik}:{p}"), meshadr, ko, tx, hjarta: None, hforsok: Instant::now() - Duration::from_secs(9), karta: Default::default(), inst: HashMap::new(), roren: HashMap::new(), klienter: HashMap::new(), token: HashMap::new(), vidare: HashMap::new(), kasta: HashMap::new(), ops: BTreeMap::new(), opnr: slump64() & !0xffff_ffff, befolkad: HashMap::new(), vmer: Default::default(), vver: 1, start: Instant::now(), tempo: 1.0, ms: 0.0, maxms: 0.0, efter: 0, byten: 0, bashp: HashMap::new(), vaken: HashSet::new(), byte_ut: 0 }
    }
    fn nu(&self) -> u64 { self.start.elapsed().as_millis() as u64 + 1 }
    fn agare(&self, c: Cell) -> Option<u32> {
        if c.rum != 0 { return self.inst.get(&c.rum).map(|i| i.0); }
        self.sim.cellagare(c)
    }
    fn till_h(&self, m: TillHjarta) -> bool { self.hjarta.as_ref().is_some_and(|h| h.skicka(&m)) }
    fn anslut_hjarta(&mut self) {
        if self.hjarta.as_ref().is_some_and(|h| !h.dod()) || self.hforsok.elapsed().as_millis() < 300 { return; }
        self.hforsok = Instant::now();
        let Ok(s) = TcpStream::connect(&self.hadr) else { return };
        self.hjarta = Some(koppla(s, self.tx.clone(), H::Hjarta));
        self.till_h(TillHjarta::Nod { udp: self.udpadr.clone(), mesh: self.meshadr.clone(), id: (self.id != 0).then_some(self.id) });
        self.replay_cuts();
        for (n, o) in &self.ops { self.till_h(TillHjarta::Op(*n, o.clone())); }
        for e in self.sim.v.iter().filter(|e| e.spelare()) { let s = e.sp.as_ref().unwrap(); self.till_h(TillHjarta::Framme { id: e.id, epok: s.epok }); }
    }
    pub fn kor(&mut self, slut: Arc<std::sync::atomic::AtomicBool>) {
        let mut nasta = Instant::now();
        // Local opt-in profiling. No player names, positions or world data.
        let mut samples = crate::arg("--stream-samples").and_then(|path| {
            std::fs::OpenOptions::new().create(true).append(true).open(path).ok()
        });
        while !slut.load(std::sync::atomic::Ordering::Relaxed) {
            let steg = Duration::from_secs_f64(1.0 / (HZ as f64 * self.tempo));
            let t = Instant::now();
            if t < nasta { std::thread::sleep(nasta - t); }
            if slut.load(std::sync::atomic::Ordering::Relaxed) { break; }
            nasta += steg;
            if Instant::now() > nasta + steg * 8 { self.efter += 1; nasta = Instant::now(); }
            let t = Instant::now();
            self.varv();
            let ms = t.elapsed().as_secs_f32() * 1000.0;
            self.ms += (ms - self.ms) * 0.03; self.maxms = self.maxms.max(ms);
            if let Some(file) = &mut samples && self.id != 0 && self.sim.tick % HZ as u64 == 0 {
                use std::io::Write;
                let _ = writeln!(file, "{} {} {} {}", self.sim.tick, self.vaken.len(),
                    self.befolkad.len(), self.sim.varld.antal_bitar());
            }
        }
        // The parent pipe can close long before a disconnected client times
        // out. Queue the last outdoor positions before closing the worker link.
        for e in self.sim.v.iter().filter(|e| e.spelare()) { self.punkt(e); }
        self.hjarta.take();
    }
    fn varv(&mut self) {
        self.anslut_hjarta();
        while let Ok(h) = self.ko.try_recv() { match h {
            H::Hjarta(Some(m)) => self.fran_hjarta(m),
            H::Hjarta(None) => {}
            H::Mesh(n, Some(m)) => self.fran_mesh(n, m),
            H::Mesh(_, None) => {}
            H::Udp(a, p) => self.udp_in(a, p),
        } }
        if self.id == 0 { return; }
        self.indata();
        self.sim.show_relayed();
        self.sim.steg();
        // Bekräfta ankomst till en ny station före eventuell
        // cellöverlämning. Vänta inte på nästa femsekundersprov.
        for id in std::mem::take(&mut self.sim.spara_nu) {
            if let Some(&i) = self.sim.ix.get(&id) { self.punkt(&self.sim.v[i]); }
        }
        if !self.sim.beror.is_empty() {
            let v = std::mem::take(&mut self.sim.beror);
            self.till_h(TillHjarta::Back(v));
        }
        for h in std::mem::take(&mut self.sim.kettle.news) { self.till_h(TillHjarta::Kettle(h)); }
        let t = self.sim.tick;
        // Give any first bite its original ledger number before the body moves.
        self.submit_meals();
        self.lamna_over();
        self.dela_spoken(t % 3 == 0);
        self.sim.ease_arrivals();
        self.till_grannar();
        self.send_cuts();
        if t % 15 == 0 { self.befolka(); }
        self.egna_op();
        self.skicka(t);
        if t % 30 == 0 { self.varje_sekund(); }
        self.sim.hande.clear(); self.sim.falt_nytt.clear(); self.sim.borta_nytt.clear();
    }

    // ---- Från hjärtat ----
    fn fran_hjarta(&mut self, m: FranHjarta) {
        match m {
            FranHjarta::Coppice(changes) => self.receive_cuts(changes),
            FranHjarta::Back(b) => self.sim.back = Some(b),
            FranHjarta::Du { nod } => { if self.id != nod { self.id = nod; self.sim.nod = nod; } }
            FranHjarta::Klocka { tid, tempo } => { self.tempo = tempo; if (self.sim.tid - tid).abs() > 0.25 * tempo { self.sim.tid = tid; } }
            FranHjarta::Karta(k) => {
                self.sim.agare = k.celler.iter().map(|(c, n)| ((c.x, c.z), *n)).collect();
                self.inst = k.instanser.iter().map(|i| (i.0, (i.1, i.2, i.3, i.4))).collect();
                for (n, mesh, _) in &k.noder { if *n != self.id && self.roren.get(n).is_none_or(|r| r.0 != *mesh || r.1.dod()) && let Ok(s) = TcpStream::connect(mesh) { let r = koppla::<Mesh, H>(s, self.tx.clone(), |_| H::Mesh(u32::MAX, None)); r.skicka(&Mesh::Hej(self.id));
                    // A worker joining during an opening needs the remaining time.
                    let open: Vec<_> = self.sim.borta.iter().filter_map(|(&id, &end)| {
                        (end > self.sim.tid && wards::door(id).is_some())
                            .then_some((id, (end - self.sim.tid) as f32))
                    }).collect();
                    if !open.is_empty() { r.skicka(&Mesh::Fallda(open)); }
                    self.roren.insert(*n, (mesh.clone(), r)); } }
                self.roren.retain(|n, _| k.noder.iter().any(|x| x.0 == *n));
                for (rum, nod, mall, n, fyll) in &k.instanser { if *nod == self.id && !self.sim.rum.contains_key(rum) { self.sim.oppna_rum(*rum, *mall as usize, *n, *fyll, 0, 0); } }
                self.karta = k;
            }
            FranHjarta::Skapa { id, epok, token, mer, rum, pos, refuge } => {
                self.kasta.insert(id, epok); self.vidare.remove(&id);
                let mut e = Varelse::ny(id, Sort::Spelare, rum, pos);
                if rum == 0 && (pos == karna::varld::START ||
                    (pos.y.abs() < 30. && (1..=4).any(|i| karna::uppdrag::start(i) == Some(pos)))) {
                    e.k.yaw = std::f32::consts::PI;
                    e.yaw = e.k.yaw;
                }
                let ver = 0;
                let mut sp = Sp::ny(*mer, ver, epok, token);
                if rum == 0 { sp.utepos = pos; }
                sp.refuge = refuge.filter(|p| p.is_finite() && karna::varld::passages::refuge(*p)==Some(*p));
                e.sp = Some(Box::new(sp)); e.nystat(self.sim.tid); e.hp = e.maxhp;
                self.ny_spelare(e);
            }
            FranHjarta::Kasta { id, epok } => { self.kasta.insert(id, epok); if self.sim.ix.get(&id).is_some_and(|&i| self.sim.v[i].sp.as_ref().is_some_and(|s| s.epok < epok)) { self.sim.ta_bort(id); if let Some(t) = self.token.remove(&id) { self.klienter.remove(&t); } } }
            FranHjarta::Mer { id, ver, mer } => {
                if let Some(&i) = self.sim.ix.get(&id) { let tid = self.sim.tid; let e = &mut self.sim.v[i]; let s = e.sp.as_mut().unwrap(); if ver > s.merver { s.merver = ver; s.mer = *mer; e.nystat(tid); } }
                else { self.skicka_vidare(id, FranHjarta::Mer { id, ver, mer }); }
            }
            FranHjarta::Till { id, m } => {
                if let Some(k) = self.token.get(&id).and_then(|t| self.klienter.get_mut(t)) {
                    for message in &m { k.offer.hear(message); }
                    k.ut.extend(m);
                } else { self.skicka_vidare(id, FranHjarta::Till { id, m }); }
            }
            FranHjarta::Klar { op, ok } => {
                if let Some(Op::At { id, .. }) = self.ops.remove(&op)
                    && let Some(&i) = self.sim.ix.get(&id) {
                    self.sim.v[i].meal_receipt(op, ok);
                }
            }
            FranHjarta::Samhalle(s, v) => {
                self.sim.varld.gap_oppet.set(v.gap);
                self.sim.par = s.strids_par(self.sim.tid); self.sim.saml = *s; if self.vmer != *v { self.vmer = *v; self.vver += 1; }
            }
            FranHjarta::Flytta { id, rum, pos } => {
                if let Some(&i) = self.sim.ix.get(&id) { let e = &mut self.sim.v[i]; e.rum = rum; e.k.pos = pos; e.k.vel = Vec3::ZERO; e.k.lage = karna::kropp::Lage::Luft; let s = e.sp.as_mut().unwrap(); s.fast = 0; s.rider = None; if s.nere > 0.0 { s.nere = 0.0; e.hp = e.maxhp * 0.5; } let t = self.sim.tid; e.nystat(t); }
                else { self.skicka_vidare(id, FranHjarta::Flytta { id, rum, pos }); }
            }
            FranHjarta::Kettle(v) => for h in v { self.sim.kettle.learn(h); },
            FranHjarta::Baser(b) => { self.sim.baser = b; self.satt_ut_baser(); }
            FranHjarta::Vagn { id, agare, folk, fran, till, grupp, pos } => {
                let _ = fran;
                let mut e = Varelse::ny(id, Sort::Vagn, 0, pos); e.agare = agare; e.till = till;
                e.stat = Arc::new(Stat { look: Silhouette::Traveller, namn: String::new(), drakt: 0, vapen: 0, rider: None, klan: String::new(), klanid: 0, part: Some(karna::strid::Part { folk, grupp, klan: 0, styrka: 6.0, markt: false, duell: 0, id }), lag: Lag::Folk(folk), ver: 1, bo: None });
                self.sim.lagg_till(e);
            }
        }
    }
    fn skicka_vidare(&mut self, id: u64, m: FranHjarta) { if let Some(n) = self.vidare.get(&id) && let Some(r) = self.roren.get(n) { r.1.skicka(&Mesh::Vidare(id, Box::new(m))); } }
    fn ny_spelare(&mut self, e: Varelse) {
        let (id, s) = (e.id, e.sp.as_ref().unwrap());
        if self.kasta.get(&id).is_some_and(|k| *k > s.epok) { return; }
        let nu = self.nu();
        if let Some(t) = self.token.remove(&id) { self.klienter.remove(&t); }
        let mut k = Klient { wood_centre: Vec3::splat(1e9), announced: None, offer: Default::default(), lank: Lank::ny(s.token, nu), adr: None, id, ko: VecDeque::new(), sist: s.ack, kredit: 6.0, kand: HashMap::new(), alias: 0, bort: None, ut: vec![], mote: None, chatt: 5.0, faltplats: Vec3::splat(1e9), rum: None, merver: u32::MAX, vver: 0, ny: true, sedd_input: nu };
        k.ut.push(TillKlient::Har { id, tid: self.sim.tid });
        self.token.insert(id, s.token); self.klienter.insert(s.token, k); self.vidare.remove(&id);
        self.till_h(TillHjarta::Framme { id, epok: s.epok });
        // The original worker may have received the receipt after handoff.
        // Ask for the same operation again, never a new debit. Registration
        // precedes the request so the inventory refresh reaches this worker.
        if let Meal::Awaiting(op) | Meal::Finished(op) = s.meal {
            self.send_op(op, Op::At { id, sak: karna::data::Sak(s.atersak) });
        }
        self.sim.lagg_till(e);
    }

    // ---- Från andra processer ----
    fn fran_mesh(&mut self, n: u32, m: Mesh) {
        match m {
            Mesh::Hej(_) => {}
            Mesh::Overlamna(e) => { if e.spelare() { self.ny_spelare(*e); } else {
                // The old worker hands a body over before it relays that tick,
                // so the last step it took is ours to show.
                if let Some(r) = kettle::slot(e.id) { self.sim.relayed(r, e.spoke(), n); }
                self.sim.lagg_till(*e);
            } }
            Mesh::Spoken(v) => { let tid = self.sim.tid; for s in v {
                // Clocks can differ by a tick at a cell border. If both sides
                // raised the same resident, the lower worker keeps the body.
                if let Some(r) = kettle::slot(s.id) {
                    if n < self.id && self.sim.ta_bort(s.id).is_some() {
                        self.sim.spoken.insert(s.id, (s, n, tid)); // Never a moment without a body.
                    } else {
                        self.sim.relayed(r, s, n);
                    }
                    continue;
                }
                if !self.sim.ix.contains_key(&s.id) { self.sim.spoken.insert(s.id, (s, n, tid)); } } }
            Mesh::Effekter(v) => self.sim.eff.extend(v),
            Mesh::Falt(v) => for (l, x, z, f, av) in v { match f { Some((f, t)) => { self.sim.falt.insert((l.0, l.1, x, z), crate::sim::F { f, till: self.sim.tid + t as f64, av }); } None => { self.sim.falt.remove(&(l.0, l.1, x, z)); } } self.falt_ut(l, x, z, f.map(|f| f.0 as u8)); },
            Mesh::Fallda(v) => for (id, t) in v {
                let until = self.sim.tid + f64::from(t);
                if wards::door(id).is_some() && self.sim.borta.get(&id).is_some_and(|end| *end >= until) {
                    continue;
                }
                self.sim.borta.insert(id, until);
                for k in self.klienter.values_mut() { k.ut.push(TillKlient::Fallda(vec![(id, true)])); }
            },
            Mesh::Vidare(_, m) => self.fran_hjarta(*m),
            Mesh::Prat { rum, pos, fran, text } => self.prat(rum, pos, &fran, &text),
        }
    }
    fn falt_ut(&mut self, l: crate::sim::Faltlager, x: i32, z: i32, f: Option<u8>) {
        let p = vec2(x as f32 * 2.0, z as f32 * 2.0);
        for k in self.klienter.values_mut() { if let Some(&i) = self.sim.ix.get(&k.id) { let e = &self.sim.v[i]; if crate::sim::faltlager(e.rum, e.k.pos) == l && vec2(e.k.pos.x, e.k.pos.z).distance(p) < 100.0 { if let Some(TillKlient::Falt(v)) = k.ut.last_mut() { v.push((x, z, f)); } else { k.ut.push(TillKlient::Falt(vec![(x, z, f)])); } } } }
    }
    /// Alla som jag har något att göra med måste ha en ägare. Är det inte jag längre: lämna över.
    fn lamna_over(&mut self) {
        let mut flytt = vec![];
        let nu = self.nu();
        for e in &self.sim.v {
            // Klienten måste ha hunnit hit innan vi skickar den vidare, annars tappar den tråden
            if e.spelare() && self.token.get(&e.id).and_then(|t| self.klienter.get(t)).is_some_and(|k| k.adr.is_none() && nu < k.sedd_input + 3000) { continue; }
            if let Some(n) = self.agare(e.cell()) && n != self.id && self.roren.get(&n).is_some_and(|r| !r.1.dod()) { flytt.push((e.id, n)); } }
        for (id, n) in flytt {
            let mut e = self.sim.ta_bort(id).unwrap();
            let syn = self.sim.syn.iter().find(|s| s.s.id == id).map(|s| s.s.clone());
            if e.spelare() {
                let t = slump64() | 1;
                let nu = self.nu();
                let gammal = self.token.remove(&id);
                let s = e.sp.as_mut().unwrap(); s.token = t;
                let adr = self.karta.noder.iter().find(|x| x.0 == n).map(|x| x.2.clone()).unwrap_or_default();
                if let Some(k) = gammal.and_then(|g| self.klienter.get_mut(&g)) { s.ack = k.sist; k.ut.push(TillKlient::Flytta { adress: adr, token: t }); k.bort = Some(nu + 2500); }
                self.vidare.insert(id, n); self.byten += 1;
            }
            self.roren[&n].1.skicka(&Mesh::Overlamna(Box::new(e)));
            if let Some(s) = syn { self.sim.spoken.insert(id, (s, n, self.sim.tid)); }
        }
    }
    /// Two workers sample at their own pace. Sent only every third tick, a steady
    /// walk across the border would reach a viewer as a pause and a double step.
    fn dela_spoken(&mut self, all: bool) {
        if self.roren.is_empty() { return; }
        let mut till: HashMap<u32, Vec<crate::sim::Spoke>> = HashMap::new();
        // A body handed over a moment ago is no longer ours to describe.
        for s in self.sim.syn.iter().filter(|s| s.egen && s.s.rum == 0 && (all || kettle::slot(s.s.id).is_some()) && self.sim.ix.contains_key(&s.s.id)) {
            for n in self.grannar(s.s.pos) { till.entry(n).or_default().push(s.s.clone()); }
        }
        for (n, v) in till { if let Some(r) = self.roren.get(&n) { r.1.skicka(&Mesh::Spoken(v)); } }
    }
    fn grannar(&self, p: Vec3) -> Vec<u32> {
        let c = Cell::vid(0, p);
        let mut v = vec![];
        for i in -2..=2 { for j in -2..=2 { if let Some(n) = self.agare(Cell { x: c.x + i, z: c.z + j, ..c }) && n != self.id && !v.contains(&n) { v.push(n); } } }
        v
    }
    fn till_grannar(&mut self) {
        let mut eff: HashMap<u32, Vec<_>> = HashMap::new();
        for (n, e) in self.sim.eff_ut.drain(..) { eff.entry(n).or_default().push(e); }
        for (n, v) in eff { if let Some(r) = self.roren.get(&n) { r.1.skicka(&Mesh::Effekter(v)); } }
        let nytt = self.sim.falt_nytt.clone();
        if !self.roren.is_empty() {
            let mut t: HashMap<u32, Vec<_>> = HashMap::new();
            for f in &nytt { if f.0.0 == 0 { let p = vec3(f.1 as f32 * 2.0, if f.0.1 == 1 { karna::varld::UNDER } else { 5.0 }, f.2 as f32 * 2.0); for n in self.grannar(p) { t.entry(n).or_default().push(*f); } } }
            for (n, v) in t { if let Some(r) = self.roren.get(&n) { r.1.skicka(&Mesh::Falt(v)); } }
            let opened: Vec<_> = self.sim.borta_nytt.iter().copied().filter(|&(_, t)| t > 0.).collect();
            if !opened.is_empty() {
                let message = Mesh::Fallda(opened);
                for r in self.roren.values() { r.1.skicka(&message); }
            }
        }
        for (l, x, z, f, _) in nytt { self.falt_ut(l, x, z, f.map(|f| f.0 as u8)); }
        if !self.sim.borta_nytt.is_empty() { let v: Vec<_> = self.sim.borta_nytt.iter().map(|&(id, t)| (id, t > 0.)).collect(); for k in self.klienter.values_mut() { k.ut.push(TillKlient::Fallda(v.clone())); } }
    }

    // ---- Vad som bor i rutorna ----
    fn befolka(&mut self) {
        let mut vaken: HashSet<Cell> = HashSet::new();
        for s in self.sim.syn.iter().filter(|s| s.s.rum == 0 && matches!(s.s.sort, Sort::Spelare | Sort::Vagn)) {
            let c = Cell::vid(0, s.s.pos);
            for i in -3i16..=3 { for j in -3i16..=3 { let d = Cell { x: c.x + i, z: c.z + j, ..c }; if (i.abs() < 3 && j.abs() < 3) || self.vaken.contains(&d) { vaken.insert(d); } } }
        }
        let tid = self.sim.tid;
        let mut nya = vec![];
        for &c in &vaken {
            if self.agare(c) != Some(self.id) { continue; }
            let f = self.befolkad.entry(c).or_insert_with(|| (befolkning(c), 0.0));
            if tid < f.1 { continue; }
            f.1 = tid + 25.0;
            for b in &f.0 { if self.sim.can_spawn(b.id) { nya.push(ny_bo(&self.sim, b)); } }
        }
        for e in nya { self.sim.lagg_till(e); }
        // Permanent residents have no home cell. They belong where their day has taken them.
        if vaken.iter().any(|c| kettle::near(*c)) {
            for slot in 0..kettle::RESIDENTS {
                if !self.sim.can_spawn(kettle::id(slot)) { continue; }
                let c = Cell::vid(0, self.sim.resident_now(slot).k.pos);
                if vaken.contains(&c) && self.agare(c) == Some(self.id) {
                    let e = self.sim.resident_body(slot);
                    self.sim.lagg_till(e);
                }
            }
        }
        self.befolkad.retain(|c, _| vaken.contains(c));
        let bort: Vec<u64> = self.sim.v.iter().filter(|e| e.rum == 0 && !e.spelare() && !e.vagn() && !vaken.contains(&e.cell())).map(|e| e.id).collect();
        for id in bort { self.sim.ta_bort(id); }
        self.vaken = vaken;
        self.satt_ut_baser();
        self.sim.dod_till.retain(|_, t| *t > tid - 5.0);
        // Städa rum som är tomma
        let tomma: Vec<u32> = self.sim.rum.iter().filter(|(_, r)| r.tom > if r.har_haft { 90.0 } else { 120.0 } * self.tempo as f32).map(|r| *r.0).collect();
        for r in tomma { self.sim.stang_rum(r); self.inst.remove(&r); }
    }
    fn satt_ut_baser(&mut self) {
        let mut nya = vec![];
        let mut finns: HashSet<u64> = HashSet::new();
        for b in &self.sim.baser { for g in &b.byggen {
            finns.insert(g.id);
            let c = Cell::vid(0, g.pos);
            if self.agare(c) == Some(self.id) && self.vaken.contains(&c) && !self.sim.ix.contains_key(&g.id) {
                let mut e = Varelse::ny(g.id, g.sort, 0, g.pos); e.yaw = g.rot; e.hp = g.hp;
                e.stat = Arc::new(Stat { look: Silhouette::Traveller, namn: String::new(), drakt: 0, vapen: 0, rider: None, klan: b.namn.clone(), klanid: b.klan, part: None, lag: Lag::Ting, ver: b.klan, bo: None });
                nya.push(e);
            }
        } }
        for e in nya { self.bashp.insert(e.id, e.hp); self.sim.lagg_till(e); }
        let bort: Vec<u64> = self.sim.v.iter().filter(|e| e.sort.bygge() && !finns.contains(&e.id)).map(|e| e.id).collect();
        for id in bort { self.sim.ta_bort(id); }
    }
    fn send_op(&mut self, number: u64, op: Op) {
        self.till_h(TillHjarta::Op(number, op.clone()));
        self.ops.insert(number, op);
    }

    fn submit_meals(&mut self) {
        let meals: Vec<_> = self.sim.op.extract_if(.., |o| matches!(o, Op::At { .. })).collect();
        for meal in meals {
            let Op::At { id, .. } = meal else { unreachable!() };
            self.opnr += 1;
            // An interruption on the bite tick spends the food but cancels
            // the benefit. Do not attach this receipt to a later attempt.
            if let Some(&i) = self.sim.ix.get(&id)
                && let Some(s) = self.sim.v[i].sp.as_mut()
                && s.ater > 0. {
                s.meal = Meal::Awaiting(self.opnr);
            }
            self.send_op(self.opnr, meal);
        }
    }

    fn egna_op(&mut self) {
        // Skador på byggen sparas hos hjärtat
        if self.sim.tick % 15 == 0 { let mut v = vec![]; for e in self.sim.v.iter().filter(|e| e.sort.bygge()) { let g = self.bashp.entry(e.id).or_insert(e.hp); if (*g - e.hp).abs() > 0.5 { *g = e.hp; v.push(Op::ByggeHp { klan: e.stat.klanid, id: e.id, hp: e.hp.max(0.0), av: e.bidrag.last().map_or(0, |b| b.0 as u32) }); } } self.sim.op.extend(v); }
        for o in std::mem::take(&mut self.sim.op) {
            // Följeslagare äger inget
            let id = match &o { Op::Fynd { till, .. } => *till, Op::Minne { id, .. } | Op::At { id, .. } | Op::Suck { id, .. } | Op::Tamjd { id, .. } => *id, Op::Dod { offer, .. } => *offer, _ => 0 };
            if id >> 62 != 0 { continue; }
            self.opnr += 1;
            self.send_op(self.opnr, o);
        }
        for (id, m) in std::mem::take(&mut self.sim.till) { self.fran_hjarta(FranHjarta::Till { id, m: vec![m] }); }
    }

    // ---- Spelarnas paket ----
    fn udp_in(&mut self, a: SocketAddr, p: Vec<u8>) {
        let Some(t) = token_ur(&p) else { return };
        let nu = self.nu();
        let Some(k) = self.klienter.get_mut(&t) else { return };
        let Some(m) = k.lank.ta_emot(nu, &p) else { return };
        k.adr = Some(a);
        if let Some((seq, v)) = las_indata(m.lage) {
            let n = v.len() as u32;
            for (i, ind) in v.into_iter().enumerate() { let s = (seq + 1 + i as u32).wrapping_sub(n); if s > k.sist && s < k.sist + 10_000 { k.sist = s; k.ko.push_back(ind); k.sedd_input = nu; } }
            while k.ko.len() > 20 { k.ko.pop_front(); }
        }
        let id = k.id;
        for b in m.meddelanden {
            match packa_upp(&b) {
                Some(FranKlient::Kmd(c)) => self.kmd(t, id, c),
                Some(FranKlient::Appearance(look)) => {
                    if let Some(k) = self.klienter.get_mut(&t) && k.bort.is_none() {
                        k.announced = Some(look);
                    }
                }
                _ => {}
            }
        }
    }
    fn indata(&mut self) {
        let nu = self.nu();
        for k in self.klienter.values_mut() {
            if k.bort.is_some() { continue; }
            let Some(&i) = self.sim.ix.get(&k.id) else { continue };
            // Ett steg per tick, plus en liten buffert för ojämna nät. Att skicka fler steg ger ingen extra fart.
            k.kredit = (k.kredit + 1.0).min(10.0);
            let n = if k.ko.len() > 4 && k.kredit >= 2.0 { 2 } else { 1 };
            let mut ind: Option<Indata> = None;
            for j in 0..n { if k.kredit < 1.0 { break; } let Some(x) = k.ko.pop_front() else { break }; k.kredit -= 1.0; ind = Some(match (j, ind) { (1, Some(f)) => Indata { knappar: x.knappar | f.knappar, ..x }, _ => x }); }
            let e = &mut self.sim.v[i];
            // Coalesce any revisions before a tick. The public description
            // follows the body through worker handoff and equipment changes.
            if let Some(look) = k.announced && look != e.stat.look {
                Arc::make_mut(&mut e.stat).look = look;
            }
            let kvar = k.ko.len() as u32;
            match ind {
                Some(x) => e.ind = x,
                // En lucka mellan två paket är inte en knappuppgång.
                // Avbryt rörelse vid tystnad men upprepa aldrig ett
                // grepp, en hissresa eller en order på nästa hållna steg.
                None if nu.saturating_sub(k.sedd_input) > 300 => {
                    e.ind.dir = vec2(0., 0.);
                    e.ind.knappar &= knapp::ANVAND | knapp::VISSLA | knapp::BYT | knapp::FYLL | knapp::BRUKA;
                }
                None => {}
            }
            e.sp.as_mut().unwrap().ack = k.sist - kvar;
        }
    }
    fn plats(&self, id: u64) -> Option<Plats> {
        let e = &self.sim.v[*self.sim.ix.get(&id)?];
        let p = e.k.pos;
        let (mut smedja, mut lager) = (false, false);
        if e.rum == 0 { self.sim.varld.objekt_nara(p, 9.0, |o| { let d = o.pos.distance(p); if o.sort == Objekt::Smedja && d < 8.0 { smedja = true; } if o.sort == Objekt::Lager && d < 6.0 { lager = true; } }); }
        lager |= e.rum == 0 && karna::varld::kettle::stove_near(p);
        if e.rum == 0 && let Some(lot) = wards::inside(p) {
            smedja |= lot.kind == 2;
            lager |= matches!(lot.kind, 5 | 6);
        }
        self.sim.nara(e.rum, p, 9.0, |x| if x.s.sort == Sort::Byggsmedja && x.s.stat.klanid == e.stat.klanid && x.s.pos.distance(p) < 9.0 { smedja = true; });
        Some(Plats { rum: e.rum, pos: if e.rum == 0 { p } else { e.sp.as_ref()?.utepos }, smedja, lager, strid: e.strid > 0.0 })
    }
    fn kmd(&mut self, t: u64, id: u64, c: Kmd) {
        let Some(plats) = self.plats(id) else { return };
        if let Kmd::Barter(i) = &c {
            let Some(k) = self.klienter.get_mut(&t) else { return };
            let accepted = if crate::sim::WARD_TRADES.contains(i) {
                let e = &self.sim.v[self.sim.ix[&id]];
                if plats.strid {
                    k.ut.push(TillKlient::Nej("i_strid".into()));
                    return;
                }
                e.sp.as_ref().is_some_and(|s| e.on_foot(s))
                    && crate::sim::ward_terms(*i, &plats).is_some()
            } else {
                k.offer.accept(*i, &self.sim, id)
            };
            if !accepted {
                k.ut.push(TillKlient::Nej("for_langt".into()));
                return;
            }
        }
        // Ett menyval kan komma efter att man vandrat vidare. Pröva avstånd,
        // kropp och rätt person på nytt på noden som äger spelaren.
        if let Kmd::Arbete { nr, svar } = &c && *svar != karna::uppdrag::Svar::Avsta {
            let Some(a) = karna::uppdrag::arbete(*nr) else { return };
            let namn = a.servernamn();
            let e = &self.sim.v[self.sim.ix[&id]];
            let mut nara = false;
            if e.rum == 0 && e.hp > 0. && e.sp.as_ref().is_some_and(|s| s.nere <= 0.) {
                self.sim.nara(0, e.k.pos, 3.3, |x| {
                    if x.s.sort == Sort::Ledare && x.s.stat.namn == namn && x.s.hp > 0. { nara = true; }
                });
            }
            if !nara {
                if let Some(k) = self.klienter.get_mut(&t) { k.ut.push(TillKlient::Nej("for_langt".into())); }
                return;
            }
        }
        match c {
            Kmd::Framme => {}
            Kmd::VaknaUpp => { let i = self.sim.ix[&id]; if let Some(s) = self.sim.v[i].sp.as_mut() && s.nere > 0.0 { s.nere = s.nere.min(1.0); } }
            Kmd::Chatt { kanal: Kanal::Nara, text, .. } => {
                let k = self.klienter.get_mut(&t).unwrap();
                if k.chatt < 1.0 { return; }
                k.chatt -= 1.0;
                let text: String = text.chars().filter(|c| !c.is_control()).take(240).collect();
                let e = &self.sim.v[self.sim.ix[&id]];
                let (rum, pos, fran) = (e.rum, e.k.pos, e.stat.namn.clone());
                if rum == 0 { for n in self.grannar(pos) { if let Some(r) = self.roren.get(&n) { r.1.skicka(&Mesh::Prat { rum, pos, fran: fran.clone(), text: text.clone() }); } } }
                self.prat(rum, pos, &fran, &text);
            }
            c => { if let Kmd::Chatt { .. } = &c { let k = self.klienter.get_mut(&t).unwrap(); if k.chatt < 1.0 { return; } k.chatt -= 1.0; } self.till_h(TillHjarta::Kmd { id, kmd: c, plats }); }
        }
    }
    fn prat(&mut self, rum: u32, pos: Vec3, fran: &str, text: &str) {
        for k in self.klienter.values_mut() { if let Some(&i) = self.sim.ix.get(&k.id) { let e = &self.sim.v[i]; if e.rum == rum && e.k.pos.distance(pos) < 45.0 && !e.sp.as_ref().unwrap().mer.blockerade.iter().any(|b| b == fran) { k.ut.push(TillKlient::Chatt { kanal: Kanal::Nara, fran: fran.into(), text: text.into() }); } } }
    }

    fn skicka(&mut self, tick: u64) {
        let nu = self.nu();
        let tid = self.sim.tid;
        let mut bort = vec![];
        let mut paket = vec![];
        let baser_v = self.vver;
        for (&t, k) in self.klienter.iter_mut() {
            if k.bort.is_some_and(|b| nu > b) || k.lank.dod(nu) { bort.push(t); continue; }
            k.chatt = (k.chatt + 0.02).min(5.0);
            let mut lage = vec![];
            if k.bort.is_none() && let Some(&i) = self.sim.ix.get(&k.id) && k.adr.is_some() {
                let e = &self.sim.v[i];
                let sp = e.sp.as_ref().unwrap();
                let p = e.k.pos;
                if k.rum != Some(e.rum) { k.mote = None; k.rum = Some(e.rum); k.kand.clear(); k.ut.push(TillKlient::Instans(self.sim.rum.get(&e.rum).map(|r| r.mall as u8))); k.faltplats = Vec3::splat(1e9); }
                if k.ny || k.wood_centre.distance_squared(p) > 512. * 512. {
                    coppice::refresh(k, p, &self.sim.cut_until);
                }
                if k.ny { k.ny = false; k.ut.push(TillKlient::Fallda(self.sim.borta.keys().map(|b| (*b, true)).collect())); }
                if k.merver != sp.merver { k.merver = sp.merver; k.ut.push(TillKlient::Jag(Box::new(sp.mer.clone()))); }
                if k.vver != baser_v { k.vver = baser_v; k.ut.push(TillKlient::Varlden(Box::new(self.vmer.clone()))); }
                let l = crate::sim::faltlager(e.rum, p);
                if k.faltplats.distance(p) > 40.0 || crate::sim::faltlager(e.rum, k.faltplats) != l {
                    k.faltplats = p;
                    k.ut.push(TillKlient::RensaFalt);
                    let v: Vec<_> = self.sim.falt.iter().filter(|(f, _)| (f.0, f.1) == l && vec2(f.2 as f32 * 2.0 - p.x, f.3 as f32 * 2.0 - p.z).length() < 100.0).map(|(f, v)| (f.2, f.3, Some(v.f as u8))).collect(); if !v.is_empty() { k.ut.push(TillKlient::Falt(v)); } }
                let trang = k.lank.ko() > 60;
                if (tick + k.id) % 3 == 0 {
                    if !trang && e.rum == 0 && p.distance_squared(karna::back::AXEL) < 70. * 70.
                        && let Some(b) = self.sim.back {
                        k.ut.push(TillKlient::Back(b));
                    }
                    if !trang && let Some(m) = self.sim.rum.get(&e.rum).and_then(|r| r.mote) && k.mote != Some(m) {
                        k.mote = Some(m);
                        k.ut.push(TillKlient::Mote(Box::new(m)));
                    }
                    // Vad är värt att skicka just nu? Det nära ofta, det avlägsna mer sällan. Inget försvinner helt.
                    let mut prio: Vec<(f32, u32)> = Vec::with_capacity(128);
                    let mut nya = 0;
                    let r = if e.rum != 0 { 140.0 } else { SYN_R };
                    let show_looks = k.announced.is_some();
                    let (kand, alias, ut) = (&mut k.kand, &mut k.alias, &mut k.ut);
                    let (syn, par) = (&self.sim.syn, &self.sim.par);
                    let bas = syn.as_ptr() as usize;
                    self.sim.nara(e.rum, p, r, |x| {
                        if x.s.id == e.id { return; }
                        let d2 = x.s.pos.distance_squared(p);
                        if d2 > r * r { return; }
                        let ix = ((x as *const _ as usize - bas) / std::mem::size_of::<crate::sim::Syn>()) as u32;
                        let sort = x.s.sort;
                        let c = kand.get_mut(&x.s.id);
                        // Fiende eller inte avgörs där den andre står, precis som skadan. Byter hen zon skickas svaret om.
                        let zz = if matches!(x.s.stat.lag, Lag::Folk(_)) { karna::strid::zon(e.rum, x.s.pos) } else { Zon::Ytan };
                        let ver = x.s.stat.ver.wrapping_mul(8).wrapping_add(zz as _);
                        let look = if show_looks && sort == Sort::Spelare {
                            x.s.stat.look
                        } else {
                            Silhouette::Traveller
                        };
                        let c = match c {
                            Some(c) if c.ver == ver && c.look == look => c,
                            c => {
                                if trang || nya > 24 { return; }
                                nya += 1;
                                let a = match &c { Some(c) => c.alias, None => { *alias += 1; *alias } };
                                let fientlig = match x.s.stat.lag { Lag::Kvav => true, Lag::Vild | Lag::Ting => false, _ => crate::sim::fiender(e.stat.lag, e.stat.part.as_ref(), x.s.stat.lag, x.s.stat.part.as_ref(), zz, par) };
                                let t = &x.s.stat;
                                let description = Box::new(Ser { alias: a, id: x.s.id, sort, namn: t.namn.clone(), lag: t.lag, drakt: t.drakt, vapen: t.vapen, rider: t.rider, klan: t.klan.clone(), grupp: t.part.map_or(0, |p| p.grupp), markt: t.part.is_some_and(|p| p.markt), fientlig, pos: x.s.pos, bo: t.bo });
                                ut.push(match look {
                                    Silhouette::Traveller => TillKlient::Ser(description),
                                    _ => TillKlient::Dressed(description, look),
                                });
                                kand.insert(x.s.id, K { alias: a, ver, look, prio: 5.0, sedd: tick });
                                kand.get_mut(&x.s.id).unwrap()
                            }
                        };
                        c.sedd = tick;
                        let w = if d2 < 225.0 { 1.0 } else if d2 < 1600.0 { 0.5 } else { 0.22 };
                        c.prio += w * if sort.def().fast { 0.15 } else if x.s.fas & !bitar::VERKTYG > 0 { 2.0 } else { 1.0 };
                        prio.push((c.prio, ix));
                    });
                    let jl = e.jaglage();
                    let tak = MAX_RORELSER;
                    if prio.len() > tak { prio.select_nth_unstable_by(tak, |a, b| b.0.total_cmp(&a.0)); prio.truncate(tak); }
                    let v: Vec<Rorelse> = prio.iter().map(|&(_, i)| { let s = &syn[i as usize].s; let c = kand.get_mut(&s.id).unwrap(); c.prio = 0.0; Rorelse { alias: c.alias, pos: s.pos, yaw: s.yaw, hp: s.hp, flaggor: s.flaggor, fas: s.fas } }).collect();
                    let mut b = vec![];
                    kand.retain(|_, c| if tick - c.sedd > 20 { b.push(c.alias); false } else { true });
                    if !b.is_empty() { ut.push(TillKlient::Borta(b)); }
                    lage = skriv_lage(tick as u32, tid, sp.ack, &jl, &v);
                }
                if !trang { for (rum, q, id, h) in &self.sim.hande {
                    if *rum != e.rum || q.distance_squared(p) > 75.0 * 75.0 { continue; }
                    let a = if *id == e.id || *id == 0 { 0 } else { match k.kand.get(id) { Some(c) => c.alias, None => continue } };
                    let mut h = h.clone();
                    match &mut h { Hande::Traff { alias, .. } | Hande::Dog { alias } | Hande::Fyllde { alias, .. } | Hande::Puff { alias, .. } | Hande::Stopp { alias, .. } => *alias = a, _ => {} }
                    k.ut.push(TillKlient::Hande(h));
                } }
            }
            // Ett besked väntar inte på spelarens tur: alla ska få samma nyhet samtidigt
            let besked = k.ut.iter().any(|m| matches!(m, TillKlient::Sag { .. }));
            if !k.ut.is_empty() && k.adr.is_some() { let v = std::mem::take(&mut k.ut); for d in v.chunks(200) { k.lank.skicka(&pack(&d.to_vec())); } }
            if let Some(a) = k.adr && (!lage.is_empty() || besked || (tick + k.id) % 3 == 1) { paket.clear(); k.lank.paket(nu, &lage, &mut paket); for p in &paket { self.byte_ut += p.len() as u64; let _ = self.udp.send_to(p, a); } }
        }
        for t in bort {
            let k = self.klienter.remove(&t).unwrap();
            if k.bort.is_none() && self.token.get(&k.id) == Some(&t) { self.token.remove(&k.id); if let Some(e) = self.sim.ta_bort(k.id) { let epok = e.sp.as_ref().unwrap().epok; self.punkt(&e); self.till_h(TillHjarta::Loggade { id: k.id, epok }); } }
        }
    }
    fn punkt(&self, e: &Varelse) { let s = e.sp.as_ref().unwrap(); self.till_h(TillHjarta::Punkt { refuge: s.refuge, id: e.id, epok: s.epok, rum: e.rum, pos: s.utepos }); }
    fn varje_sekund(&mut self) {
        let sek = self.sim.tick / 30;
        for e in self.sim.v.iter().filter(|e| e.spelare() && e.id % 5 == sek % 5) { self.punkt(e); }
        // Märkning går ut med tiden
        if sek % 10 == 0 { let t = self.sim.tid; for e in self.sim.v.iter_mut().filter(|e| e.stat.part.is_some_and(|p| p.markt) && e.spelare()) { e.nystat(t); } }
        let mut celler: HashMap<Cell, u32> = HashMap::new(); let mut narvaro = [[0u32; 4]; 5]; let mut rum: HashMap<u32, u16> = self.sim.rum.keys().map(|r| (*r, 0)).collect(); let mut n = 0;
        for e in self.sim.v.iter().filter(|e| e.spelare()) {
            n += 1;
            if e.rum != 0 { *rum.entry(e.rum).or_default() += 1; continue; }
            *celler.entry(e.cell()).or_default() += 1;
            let q = vec2(e.k.pos.x, e.k.pos.z); let s = e.sp.as_ref().unwrap();
            if s.nere <= 0.0 && s.mer.valt && e.k.pos.y < 60.0 && !karna::varld::ar_under(e.k.pos.y) { for (i, n) in narvaro.iter_mut().enumerate() { if q.distance(karna::varld::vindpelare(i)) < 15.0 { n[s.mer.folk as usize & 3] += 1; } } }
        }
        let vagnar = self.sim.v.iter().filter(|e| e.vagn()).map(|e| e.id).collect();
        let maxms = std::mem::take(&mut self.maxms);
        self.till_h(TillHjarta::Laddning { ms: self.ms, maxms, efter: self.efter, byten: self.byten, varelser: self.sim.v.len() as u32, celler: celler.into_iter().collect(), narvaro, vagnar, rum: rum.into_iter().collect(), spelare: n });
        // Four 32 m terrain chunks fit in one 64 m active cell. Keep a
        // small margin between sweeps so crossing a border does not thrash.
        prune_ground(&self.sim.varld, &self.vaken);
        let _ = &self.publik;
    }
}
fn prune_ground(world: &karna::varld::Varld, active: &HashSet<Cell>) {
    if world.antal_bitar() <= active.len() * 4 + 128 { return; }
    world.retain_ground(|under, p| active.contains(&Cell {
        rum: 0, under, x: (p.x / CELL).floor() as i16, z: (p.y / CELL).floor() as i16,
    }));
}

#[cfg(test)]
mod kettle_days;
#[cfg(test)]
mod meal_tests {
    use super::*;
    use karna::data::Sak;
    use karna::strid::MATT;

    fn worker(id: u32) -> Nod {
        let mut n = Nod::ny("127.0.0.1:0", 0, "", "127.0.0.1");
        n.fran_hjarta(FranHjarta::Du { nod: id });
        n
    }

    fn before_first_bite() -> Nod {
        let mut n = worker(1);
        let mut e = Varelse::ny(7, Sort::Spelare, 0, karna::varld::START);
        let stock = JagMer { saker: vec![(Sak::Soppa, 2)], ..Default::default() };
        e.sp = Some(Box::new(Sp::ny(stock, 1, 1, 11)));
        e.hp = 10.;
        e.strid = 30.; // No passive healing during the observation.
        n.ny_spelare(e);
        n.sim.v[0].ind.knappar = knapp::ATA;
        n.sim.steg();
        n.sim.v[0].ind = Indata::default();
        for _ in 0..2 * HZ {
            let remaining = n.sim.v[0].sp.as_ref().unwrap().ater;
            if remaining > 2. && remaining - karna::DT <= 2. { return n; }
            n.sim.steg();
        }
        panic!("Meal never reached the first bite");
    }

    #[test]
    fn first_bite_handoff_keeps_the_receipt_even_after_the_animation() {
        let mut from = before_first_bite();
        let mut to = worker(2);
        let client = UdpSocket::bind("127.0.0.1:0").unwrap();
        from.klienter.get_mut(&11).unwrap().adr = Some(client.local_addr().unwrap());
        let cell = from.sim.v[0].cell();
        from.sim.agare.insert(agarfack(cell), 2);
        let socket = TcpStream::connect(&to.meshadr).unwrap();
        let link = koppla::<Mesh, H>(socket, from.tx.clone(), |m| H::Mesh(2, m));
        link.skicka(&Mesh::Hej(1));
        from.roren.insert(2, (to.meshadr.clone(), link));
        // Run the real first-bite tick, including operation assignment and
        // transfer over the workers' normal TCP connection.
        from.varv();
        assert!(!from.sim.ix.contains_key(&7));
        let (&ticket, request) = from.ops.iter().find(|(_, o)| matches!(o, Op::At { .. })).unwrap();
        assert!(matches!(request, Op::At { id: 7, sak: Sak::Soppa }));
        let reply = FranHjarta::Klar { op: ticket, ok: true };
        from.fran_hjarta(reply.clone());
        assert!(matches!(to.ko.recv_timeout(Duration::from_secs(3)), Ok(H::Mesh(1, Some(Mesh::Hej(1))))));
        let H::Mesh(1, Some(message @ Mesh::Overlamna(_))) =
            to.ko.recv_timeout(Duration::from_secs(3)).unwrap() else { panic!("Missing handoff") };
        to.fran_mesh(1, message);
        assert!(matches!(to.ops.get(&ticket), Some(Op::At { id: 7, sak: Sak::Soppa })));
        for _ in 0..70 { to.sim.steg(); }
        let e = &to.sim.v[0];
        assert_eq!(e.sp.as_ref().unwrap().meal, Meal::Finished(ticket));
        assert_eq!(e.hp, 10.);
        to.fran_hjarta(reply.clone());
        let e = &to.sim.v[0];
        assert_eq!((e.hp, e.sp.as_ref().unwrap().matt), (80., MATT));
        to.fran_hjarta(reply);
        assert_eq!(to.sim.v[0].hp, 80., "duplicate confirmation healed twice");
    }

    #[test]
    fn early_meal_receipt_waits_for_the_animation() {
        let mut n = before_first_bite();
        n.sim.steg();
        n.submit_meals();
        n.fran_hjarta(FranHjarta::Klar { op: n.opnr, ok: true });
        assert_eq!(n.sim.v[0].sp.as_ref().unwrap().meal, Meal::Paid);
        assert_eq!(n.sim.v[0].hp, 10.);
        for _ in 0..70 { n.sim.steg(); }
        assert_eq!(n.sim.v[0].hp, 80.);
        assert!(n.sim.v[0].sp.as_ref().unwrap().matt > 29.);
    }

    #[test]
    fn interrupted_meal_cannot_pay_for_a_later_attempt() {
        let mut n = before_first_bite();
        n.sim.steg();
        n.submit_meals();
        let first = n.opnr;
        n.sim.v[0].ind.knappar = knapp::BRUKA;
        n.sim.steg();
        n.sim.v[0].ind.knappar = knapp::ATA;
        n.sim.steg();
        n.sim.v[0].ind = Indata::default();
        for _ in 0..35 { n.sim.steg(); }
        n.submit_meals();
        let second = n.opnr;
        assert_ne!(first, second);
        n.fran_hjarta(FranHjarta::Klar { op: first, ok: true });
        assert_eq!(n.sim.v[0].sp.as_ref().unwrap().meal, Meal::Awaiting(second));
        n.fran_hjarta(FranHjarta::Klar { op: second, ok: false });
        for _ in 0..65 { n.sim.steg(); }
        let s = n.sim.v[0].sp.as_ref().unwrap();
        assert_eq!((s.meal, s.matt, n.sim.v[0].hp), (Meal::Idle, 0., 10.));
    }
}

#[test]
fn travelling_keeps_live_terrain_on_both_sides_of_zero_and_below() {
    let v = karna::varld::Varld::ny();
    let live = HashSet::from([
        Cell { rum: 0, under: false, x: -1, z: 0 },
        Cell { rum: 0, under: true, x: 0, z: -1 },
    ]);
    let west = v.bit(false, -1, 0);
    let below = v.bit(true, 0, -2);
    let old = v.bit(false, 0, -2);
    for i in 0..200 { v.bit(false, i, 2); }
    prune_ground(&v, &live);
    assert_eq!(v.antal_bitar(), 2);
    assert!(std::rc::Rc::ptr_eq(&west, &v.bit(false, -1, 0)));
    assert!(std::rc::Rc::ptr_eq(&below, &v.bit(true, 0, -2)));
    let rebuilt = v.bit(false, 0, -2);
    assert!(!std::rc::Rc::ptr_eq(&old, &rebuilt));
    assert_eq!(old.hojd(6., 9.), rebuilt.hojd(6., 9.));
}

/// Ownership slots from centre to edge, independent of world size.
pub const RAND: i16 = 24;

/// Each central 64 m cell has a slot. Beyond 768 m, group four cells
/// per axis to cover 3,840 m without growing the network packet. The
/// last owner covers open sea. Use actual world cells for positions,
/// activation and resident IDs.
pub(crate) fn agarfack(c: Cell) -> (i16, i16) {
    fn axel(i: i16) -> i16 {
        const INRE: i32 = 12;
        let x = i32::from(i);
        // Cell -1 mirrors cell 0 across the origin.
        let d = if x < 0 { -1 - x } else { x };
        let f = if d < INRE { d } else { INRE + (d - INRE) / 4 };
        let f = f.min(i32::from(RAND - 1)) as i16;
        if x < 0 { -1 - f } else { f }
    }
    (axel(c.x), axel(c.z))
}

#[cfg(test)]
mod ward_services;

#[test]
fn silhouette_survives_equipment_refresh_and_worker_transfer() {
    use karna::data::Sak;
    let mut e = Varelse::ny(7, Sort::Spelare, 0, karna::varld::START);
    e.sp = Some(Box::new(Sp::ny(JagMer::default(), 1, 1, 11)));
    e.nystat(0.);
    Arc::make_mut(&mut e.stat).look = Silhouette::Owlkin;
    let m = &mut e.sp.as_mut().unwrap().mer;
    let armour = Sak::rustning(0, 0, 1);
    let weapon = Sak::rustning(2, 1, 0);
    m.drakt = Some(armour);
    m.vapen = Some(weapon);
    e.nystat(0.);
    let wire = pack(&Mesh::Overlamna(Box::new(e)));
    let Some(Mesh::Overlamna(body)) = packa_upp(&wire) else { panic!("missing traveller") };
    assert_eq!(body.stat.look, Silhouette::Owlkin);
    assert_eq!((body.stat.drakt, body.stat.vapen), (armour.0, weapon.0));
    assert!(body.stat.part.is_none());
}
