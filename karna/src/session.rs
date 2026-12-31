//! Klientens sida av nätet. Godot-klienten, robotarna och testerna använder exakt denna kod.
use crate::brus::Slump;
use crate::hjarna::{Sedd, Sinnen};
use crate::instans::{Instans, Rum};
use crate::kemi::Falt;
use crate::kropp::{self, Indata, Omgivning};
use crate::nat::{Dalignat, Lank};
use crate::proto::*;
use crate::strid::{fysik, hinder_av};
use crate::varld::{Hinder, Varld};
use glam::Vec3;
use std::collections::{HashMap, HashSet, VecDeque};
use std::net::{SocketAddr, ToSocketAddrs, UdpSocket};
use std::rc::Rc;
use std::time::Instant;

struct Vag { adr: SocketAddr, lank: Lank, alias: HashMap<u32, u64>, slut: Option<u64> }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fas { Loggar, Kopplar, Inne, Nekad }
pub struct Granne { pub ser: Ser, pub look: Silhouette, pub r: Rorelse, pub sedd_ms: u64, pub fart: Vec3,
    /// The server tick `r` was sampled on. A new description refreshes `sedd_ms`, never this.
    pub tick: u32 }

// Visibility is sampled before combat. A killed attacker may have no further
// movement record before Borta, but its final position still anchors the sound
// and particles. Keep the alias so future snapshots can update the body.
fn fallen_attacker(route: &Vag, nearby: &mut HashMap<u64, Granne>, alias: u32) {
    let Some(g) = route.alias.get(&alias).and_then(|id| nearby.get_mut(id)) else { return };
    if g.ser.alias != alias || g.ser.sort.def().attacker.is_empty() { return; }
    g.r.hp = 0.;
    g.r.flaggor &= !(3 << bitar::ATTACK);
    g.r.fas &= bitar::VERKTYG;
}

pub struct Session {
    origin: u8,
    look: Option<Silhouette>,
    pub journal: crate::uppdrag::Journal,
    sock: UdpSocket, hjarta: SocketAddr, pub namn: String, nyckel: String, start: Instant, slump: Slump,
    vag: Vec<Vag>, pub fas: Fas, senast_lage: u64, forsok: u64,
    pub back: Option<crate::back::Back>, pub mote: Option<crate::mote::Mote>, pub id: u64, pub jag: JagLage, pub har: bool, pub mer: JagMer, pub vmer: VarldMer,
    pub andra: HashMap<u64, Granne>, pub falt: HashMap<(i32, i32), Falt>, pub borta: HashSet<u32>,
    pub varld: Rc<Varld>, pub rum: Rum, pub mall: Option<u8>, tid0: f64, tidms: u64, pub tempo: f64,
    seq: u32, ack: u32, pub tick: u32, historik: VecDeque<Indata>, pub ut: Vec<TillKlient>, pub nekad: String,
    pub dalig_in: Option<Dalignat>, pub dalig_ut: Option<Dalignat>, pub byten: u32, pub omlogg: u32, pub bytes_in: u64, pub max_tyst: u64,
    pub skicka_var: u32, osant: u32,
}
fn slumpfro() -> u64 { use std::hash::{BuildHasher, Hasher}; std::collections::hash_map::RandomState::new().build_hasher().finish() }

impl Session {
    pub fn ny(adress: &str, namn: &str, nyckel: &str, varld: Rc<Varld>) -> std::io::Result<Self> {
        Self::with_origin(adress, namn, nyckel, varld, 0)
    }
    pub fn with_origin(adress: &str, namn: &str, nyckel: &str, varld: Rc<Varld>, origin: u8) -> std::io::Result<Self> {
        let hjarta = adress.to_socket_addrs()?.find(|a| a.is_ipv4()).ok_or(std::io::Error::other("ingen adress"))?;
        let sock = UdpSocket::bind("0.0.0.0:0")?;
        sock.set_nonblocking(true)?;
        let mut s = Session {
            origin, look: None, sock, hjarta, namn: namn.into(), nyckel: nyckel.into(), start: Instant::now(), slump: Slump(slumpfro()), vag: vec![], fas: Fas::Loggar, senast_lage: 0, forsok: 0,
            journal: Default::default(), back: None, mote: None, id: 0, jag: Default::default(), har: false, mer: Default::default(), vmer: Default::default(), andra: HashMap::new(), falt: HashMap::new(), borta: HashSet::new(), varld, rum: Rum::Varld, mall: None,
            tid0: 0.0, tidms: 0, tempo: 1.0, seq: 0, ack: 0, tick: 0, historik: VecDeque::new(), ut: vec![], nekad: String::new(), dalig_in: None, dalig_ut: None, byten: 0, omlogg: 0, bytes_in: 0, max_tyst: 0, skicka_var: 1, osant: 0,
        };
        s.logga_in();
        Ok(s)
    }
    pub fn daligt_nat(&mut self, ms: u64, forlust: f32) { let f = slumpfro(); self.dalig_in = Some(Dalignat::ny(ms, forlust, f)); self.dalig_ut = Some(Dalignat::ny(ms, forlust, f ^ 77)); }
    fn ms(&self) -> u64 { self.start.elapsed().as_millis() as u64 + 1 }
    fn logga_in(&mut self) {
        let nu = self.ms();
        let mut l = Lank::ny(self.slump.nasta() | 1, nu);
        let (namn, nyckel) = (self.namn.clone(), self.nyckel.clone());
        let hello = if self.origin == 0 { FranKlient::Logga { namn, nyckel, version: VERSION } }
            else { FranKlient::StartAt { namn, nyckel, version: VERSION, origin: self.origin } };
        l.skicka(&pack(&hello));
        self.vag = vec![Vag { adr: self.hjarta, lank: l, alias: HashMap::new(), slut: None }];
        self.fas = Fas::Loggar; self.forsok = nu;
    }
    fn anslut(&mut self, adress: &str, token: u64) {
        let nu = self.ms();
        // ":port" betyder samma maskin som inloggningen
        let adr = if let Some(p) = adress.strip_prefix(':') { SocketAddr::new(self.hjarta.ip(), p.parse().unwrap_or(0)) } else { match adress.to_socket_addrs().ok().and_then(|mut a| a.next()) { Some(a) => a, None => return } };
        for v in &mut self.vag { v.slut.get_or_insert(nu + 1500); }
        let mut l = Lank::ny(token, nu);
        l.skicka(&pack(&FranKlient::Kmd(Kmd::Framme)));
        if let Some(look) = self.look { l.skicka(&pack(&FranKlient::Appearance(look))); }
        self.vag.push(Vag { adr, lank: l, alias: HashMap::new(), slut: None });
        self.forsok = nu;
    }
    /// Reannounce on every worker connection, including a reconnect to the
    /// same world. A headless observer can omit the extension entirely.
    pub fn show_calling(&mut self, calling: i32) {
        let look = Silhouette::from_calling(calling);
        if self.look == Some(look) { return; }
        self.look = Some(look);
        if matches!(self.fas, Fas::Kopplar | Fas::Inne) && let Some(v) = self.vag.last_mut() {
            v.lank.skicka(&pack(&FranKlient::Appearance(look)));
        }
    }
    pub fn kmd(&mut self, k: Kmd) { let b = pack(&FranKlient::Kmd(k)); if let Some(v) = self.vag.last_mut() { v.lank.skicka(&b); } }
    pub fn importera(&mut self, data: Vec<u8>) { let b = pack(&FranKlient::ImportAt { version: VERSION, namn: self.namn.clone(), nyckel: self.nyckel.clone(), data }); if let Some(v) = self.vag.first_mut() { v.lank = Lank::ny(self.slump.nasta() | 1, 1); v.lank.skicka(&b); } }
    /// Världens klocka, som driver andning, vandrande berg och väggar.
    pub fn tid(&self) -> f64 { self.tid0 + (self.ms() - self.tidms) as f64 / 1000.0 * self.tempo }
    pub fn rtt(&self) -> f32 { self.vag.last().map_or(0.0, |v| v.lank.rtt) }
    pub fn tyst_ms(&self) -> u64 { self.ms() - self.senast_lage }

    /// Läs allt som kommit.
    pub fn las(&mut self) {
        let nu = self.ms();
        let mut buf = [0u8; 2048];
        let mut paket = vec![];
        while let Ok((n, _)) = self.sock.recv_from(&mut buf) { self.bytes_in += n as u64; paket.push(buf[..n].to_vec()); if paket.len() > 400 { break; } }
        if let Some(d) = &mut self.dalig_in { for p in paket.drain(..) { d.in_(nu, p); } paket = d.ut(nu); }
        for p in paket {
            let Some(t) = crate::nat::token_ur(&p) else { continue };
            let Some(vi) = self.vag.iter().position(|v| v.lank.token == t) else { continue };
            let Some(m) = self.vag[vi].lank.ta_emot(nu, &p) else { continue };
            if !m.lage.is_empty() && vi + 1 == self.vag.len() && let Some(l) = las_lage(m.lage) && (l.tick > self.tick || self.fas != Fas::Inne) { self.lage(nu, vi, l); }
            for b in m.meddelanden { if let Some(v) = packa_upp::<Vec<TillKlient>>(&b) { for x in v { self.meddelande(nu, t, x); } } }
        }
        // A handoff while processing this batch can start a new attempt on a later tick.
        let nu = self.ms();
        self.vag.retain(|v| v.slut.is_none_or(|s| nu < s));
        // Tyst för länge: processen vi var på kan ha dött. Logga in igen, karaktären ligger kvar hos hjärtat.
        if self.fas == Fas::Inne { self.max_tyst = self.max_tyst.max(nu - self.senast_lage); }
        if (self.fas == Fas::Inne && nu - self.senast_lage > 2500) || (matches!(self.fas, Fas::Loggar | Fas::Kopplar) && nu - self.forsok > 4000) { self.omlogg += 1; self.senast_lage = nu; self.logga_in(); }
    }
    fn lage(&mut self, nu: u64, vi: usize, l: Lagesbild) {
        self.senast_lage = nu; self.tick = l.tick; self.fas = Fas::Inne; self.har = true;
        let t = l.tid; // jämna ut klockan
        if self.tid0 == 0.0 || (self.tid() - t).abs() > 0.5 { self.tid0 = t; } else { self.tid0 = self.tid() + (t - self.tid()) * 0.1; }
        self.tidms = nu;
        self.ack = l.ack; self.jag = l.jag;
        if self.jag.kropp.pos.distance_squared(crate::back::AXEL) > 70. * 70. { self.back = None; }
        for r in l.andra {
            let Some(id) = self.vag[vi].alias.get(&r.alias) else { continue };
            if let Some(g) = self.andra.get_mut(id) { let dt = (nu - g.sedd_ms) as f32 / 1000.0; if dt > 0.02 { g.fart = (r.pos - g.r.pos) / dt; } g.r = r; g.tick = l.tick; g.sedd_ms = nu; }
        }
    }
    fn observe(&mut self, nu: u64, token: u64, ser: Ser, look: Silhouette) {
        // An old worker may still be draining its reliable queue. Its
        // earlier outfit must never replace a newer worker's description.
        let Some(v) = self.vag.last_mut().filter(|v| v.lank.token == token) else { return };
        v.alias.insert(ser.alias, ser.id);
        let look = if ser.sort == crate::data::Sort::Spelare { look } else { Silhouette::Traveller };
        if let Some(g) = self.andra.get_mut(&ser.id) {
            g.ser = ser;
            g.look = look;
            g.sedd_ms = nu;
        } else {
            let r = Rorelse { alias: ser.alias, pos: ser.pos, hp: 1.0, ..Default::default() };
            self.andra.insert(ser.id, Granne { ser, look, r, sedd_ms: nu, fart: Vec3::ZERO, tick: 0 });
        }
    }
    fn meddelande(&mut self, nu: u64, token: u64, m: TillKlient) {
        let senast = self.vag.last().is_some_and(|v| v.lank.token == token);
        match m {
            TillKlient::Journal(j) => if senast {
                self.journal = j.clone();
                self.ut.push(TillKlient::Journal(j));
            },
            TillKlient::Mote(m) => if senast { self.mote = Some(*m); },
            TillKlient::Back(b) => if senast { self.back = Some(b); },
            TillKlient::Valkommen { id, adress, token } => { self.id = id; self.vag.clear(); self.anslut(&adress, token); self.fas = Fas::Kopplar; self.tick = 0; self.andra.clear(); self.falt.clear(); }
            TillKlient::Flytta { adress, token } => if senast { self.byten += 1; self.anslut(&adress, token); }
            TillKlient::Har { id, tid } => { self.id = id; self.tid0 = tid; self.tidms = nu; self.tick = 0; self.andra.retain(|_, g| nu - g.sedd_ms < 1500); }
            TillKlient::Ser(s) => self.observe(nu, token, *s, Silhouette::Traveller),
            TillKlient::Dressed(s, look) => self.observe(nu, token, *s, look),
            TillKlient::Borta(a) => { if let Some(v) = self.vag.iter_mut().find(|v| v.lank.token == token) { for x in a { if let Some(id) = v.alias.remove(&x) && senast { self.andra.remove(&id); } } } }
            TillKlient::RensaFalt => if senast { self.falt.clear(); },
            TillKlient::Falt(f) => if senast { for (x, z, v) in f { match v { Some(n) => { self.falt.insert((x, z), Falt::fran(n)); } None => { self.falt.remove(&(x, z)); } } } }
            TillKlient::Coppice { reset, changes } => if senast {
                if reset { self.varld.reset_cuts(); }
                for (id,removed) in changes { self.varld.cut(id,removed); }
            },
            TillKlient::Fallda(f) => for (id, b) in f { if b { self.borta.insert(id); } else { self.borta.remove(&id); } }
            TillKlient::Instans(m) => if senast { self.mote = None; self.mall = m; self.rum = match m { Some(m) => Rum::Instans(Box::new(Instans::ny(m as usize))), None => Rum::Varld }; self.falt.clear(); self.andra.clear(); self.ut.push(TillKlient::Instans(m)); }
            TillKlient::Jag(j) => { self.mer = (*j).clone(); self.ut.push(TillKlient::Jag(j)); }
            TillKlient::Varlden(v) => if senast {
                self.varld.gap_oppet.set(v.gap);
                for id in crate::varld::SLUSS {
                    if v.gap { self.borta.insert(id); } else { self.borta.remove(&id); }
                }
                self.vmer = *v;
            }
            TillKlient::Nej(s) => { if self.fas == Fas::Loggar { self.fas = Fas::Nekad; self.nekad = s.clone(); } self.ut.push(TillKlient::Nej(s)); }
            TillKlient::Hande(h @ Hande::Dog { alias }) => {
                if senast && alias != 0 && let Some(route) = self.vag.last() {
                    fallen_attacker(route, &mut self.andra, alias);
                }
                self.ut.push(TillKlient::Hande(h));
            }
            x => self.ut.push(x),
        }
    }
    /// Ett steg indata. Skickas direkt, tillsammans med de senaste som kan ha tappats.
    pub fn steg(&mut self, i: Indata) {
        let i = avkvantisera(&kvantisera(&i)); // räkna på exakt det servern får
        self.seq += 1;
        self.historik.push_back(i);
        while self.historik.len() > 90 { self.historik.pop_front(); }
        self.osant += 1;
        if self.osant >= self.skicka_var { self.osant = 0; self.skriv(); }
    }
    pub fn skriv(&mut self) {
        let nu = self.ms();
        let mut ut = vec![];
        let n = self.vag.len();
        let v: Vec<Indata> = self.historik.iter().rev().take(12).rev().copied().collect();
        for (k, w) in self.vag.iter_mut().enumerate() {
            let lage = if k + 1 == n && matches!(self.fas, Fas::Inne | Fas::Kopplar) && !v.is_empty() { skriv_indata(self.seq, &v) } else { vec![] };
            let mut p = vec![];
            w.lank.paket(nu, &lage, &mut p);
            for x in p { ut.push((w.adr, x)); }
        }
        for (a, p) in ut { self.sand(nu, a, p); }
        if let Some(d) = &mut self.dalig_ut { for p in d.ut(nu) { let (a, q) = p.split_at(6); let adr = SocketAddr::from(([a[0], a[1], a[2], a[3]], u16::from_le_bytes([a[4], a[5]]))); let _ = self.sock.send_to(q, adr); } }
    }
    fn sand(&mut self, nu: u64, a: SocketAddr, p: Vec<u8>) {
        if let (Some(d), SocketAddr::V4(v)) = (&mut self.dalig_ut, a) { let mut q = v.ip().octets().to_vec(); q.extend(v.port().to_le_bytes()); q.extend(p); d.in_(nu, q); } else { let _ = self.sock.send_to(&p, a); }
    }
    pub fn omgivning<'a>(&'a self, extra: &'a [Hinder], falt: &'a dyn Fn(i32, i32) -> Option<Falt>, borta: &'a dyn Fn(u32) -> bool) -> Omgivning<'a> { Omgivning { varld: &self.varld, rum: &self.rum, tid: self.tid(), extra, falt, borta } }
    pub fn hinder(&self) -> Vec<Hinder> { self.andra.values().filter(|g| g.r.hp > 0.0).filter_map(|g| hinder_av(g.ser.sort, g.r.pos, g.r.yaw)).chain(self.mote.and_then(|m| m.hinder())).collect() }
    /// Var jag är just nu, enligt samma regler som servern men utan att vänta på svaret.
    pub fn forutsag(&self) -> JagLage {
        let mut j = self.jag;
        if j.fast != 0 || self.seq < self.ack { return j; }
        let osvarade = ((self.seq - self.ack) as usize).min(self.historik.len());
        let extra = self.hinder();
        let (f, b) = (|x: i32, z: i32| self.falt.get(&(x, z)).copied(), |id: u32| self.borta.contains(&id));
        let mut o = self.omgivning(&extra, &f, &b);
        let fy = fysik(&j);
        let t = o.tid;
        for (k, i) in self.historik.iter().skip(self.historik.len() - osvarade).enumerate() { o.tid = t - (osvarade - k) as f64 * crate::DT as f64; kropp::steg(&mut j.kropp, &fy, i, &o, j.st.last() || j.nere > 0.0, crate::DT); }
        j
    }
    pub fn fiende(&self, s: &Ser) -> bool { s.fientlig }
    /// Låt den gemensamma hjärnan tänka åt den här spelaren.
    pub fn tank(&self, h: &mut crate::hjarna::Hjarna, dt: f32) -> Indata {
        let sedda: Vec<Sedd> = self.andra.values().map(|g| Sedd { id: g.ser.id, sort: g.ser.sort, fiende: g.ser.fientlig, van: matches!(g.ser.sort, crate::data::Sort::Spelare | crate::data::Sort::Foljare) && !g.ser.fientlig, r: g.r }).collect();
        let extra = self.hinder();
        let (f, b) = (|x: i32, z: i32| self.falt.get(&(x, z)).copied(), |id: u32| self.borta.contains(&id));
        h.tank(&Sinnen { id: self.id, mote: self.mote.as_ref(), jag: &self.jag, sedda: &sedda, o: &self.omgivning(&extra, &f, &b) }, dt)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::data::Sort;

    #[test]
    fn only_the_current_worker_can_replace_the_stand_after_handoff() {
        let w = Rc::new(Varld::ny());
        let mut s = Session::ny("127.0.0.1:1234", "Oak", "forest", w.clone()).unwrap();
        let delta = |reset, changes| TillKlient::Coppice { reset, changes };
        s.anslut(":1235", 41);
        s.meddelande(10, 41, delta(true, vec![(3, true)]));
        assert!(w.cut_down(3));
        s.anslut(":1236", 42);
        s.meddelande(11, 42, delta(true, vec![(4, true)]));
        let rev = w.cut_revision();
        s.meddelande(12, 41, delta(true, vec![(3, true)]));
        s.meddelande(13, 42, delta(false, vec![(4, true)]));
        assert_eq!(rev, w.cut_revision());
        assert!(!w.cut_down(3) && w.cut_down(4));
        s.meddelande(14, 42, delta(false, vec![(4, false)]));
        assert!(w.active_cuts().is_empty());
    }

    #[test]
    fn death_ends_only_the_matching_windup_before_visibility_removal() {
        let route = Vag {
            adr: SocketAddr::from(([127, 0, 0, 1], 0)),
            lank: Lank::ny(1, 0),
            alias: HashMap::from([(5, 42), (6, 43), (7, 42)]),
            slut: None,
        };
        let body = |alias, id| {
            let sort = Sort::Isfadern;
            let pos = Vec3::new(8., 1., 3.);
            let ser = Ser {
                alias, id, sort, namn: String::new(), lag: sort.def().lag, drakt: 0, vapen: 0,
                rider: None, klan: String::new(), grupp: 0, markt: false, fientlig: true, pos, bo: None,
            };
            let r = Rorelse {
                alias, pos, hp: 1., flaggor: (2 << bitar::ATTACK) | (1 << bitar::SPARR),
                fas: 12, ..Default::default()
            };
            Granne { ser, look: Silhouette::Traveller, r, sedd_ms: 10, fart: Vec3::ZERO, tick: 0 }
        };
        let mut nearby = HashMap::from([(42, body(5, 42)), (43, body(6, 43))]);
        let alive = nearby[&42].r;
        assert!(alive.attack().is_some());
        for alias in [7, 88] { fallen_attacker(&route, &mut nearby, alias); }
        assert_eq!(nearby[&42].r, alive);
        fallen_attacker(&route, &mut nearby, 5);
        let dead = nearby[&42].r;
        assert_eq!(dead.attack(), None);
        assert_eq!(dead.hp, 0.);
        assert_eq!((dead.alias, dead.pos, dead.sparr()), (5, alive.pos, alive.sparr()));
        assert!(nearby[&43].r.attack().is_some());
        assert_eq!(route.alias[&5], 42);
    }
}
