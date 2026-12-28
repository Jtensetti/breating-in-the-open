//! Robotspelare. De går genom exakt samma klientkod och nät som människor. Inget genvägar in i servern.
use crate::{arg, flagga};
use karna::brus::Slump;
use karna::data::*;
use karna::hjarna::{Hjarna, Mal};
use karna::instans::MALLAR;
use karna::proto::*;
use karna::session::{Fas, Session};
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::process::{Child, Command, Stdio};
use std::rc::Rc;
use std::time::{Duration, Instant};

fn tal<T: std::str::FromStr>(namn: &str, annars: T) -> T { arg(namn).and_then(|s| s.parse().ok()).unwrap_or(annars) }
pub struct Barn(pub Child);
impl Drop for Barn { fn drop(&mut self) { let _ = self.0.kill(); let _ = self.0.wait(); } }
/// Starta en process av servern och vänta tills den är redo.
pub fn starta(a: &[String]) -> Barn {
    let mut c = Command::new(std::env::current_exe().unwrap()).args(a).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    if a[0] != "nod" { use std::io::BufRead; let mut r = std::io::BufReader::new(c.stdout.take().unwrap()); let mut s = String::new(); while !s.contains("REDO") { s.clear(); if r.read_line(&mut s).unwrap_or(0) == 0 { panic!("servern dog vid start: {a:?}"); } } }
    Barn(c)
}
pub fn sv(a: &str) -> Vec<String> { a.split_whitespace().map(String::from).collect() }
pub fn provfil(n: &str) -> String { let f = std::env::temp_dir().join(format!("bio-prov-{}-{n}.varld", std::process::id())); for e in ["", "-wal", "-shm"] { let _ = std::fs::remove_file(format!("{}{e}", f.display())); } f.display().to_string() }

pub struct Robot { pub s: Session, pub h: Hjarna, pub steg: u64, pub ind: karna::kropp::Indata, pub valt: bool, pub mottaget: Vec<TillKlient> }
impl Robot {
    pub fn ny(adr: &str, namn: &str, varld: Rc<Varld>, roll: u8) -> Self { let mut s = Session::ny(adr, namn, &format!("hemlig-{namn}"), varld).unwrap(); s.skicka_var = 2; Robot { s, h: Hjarna::ny(roll, namn.bytes().fold(7, |a, b| a * 31 + b as u64)), steg: 0, ind: Default::default(), valt: false, mottaget: vec![] } }
    /// Ett steg om 1/30 sekund. Tänker tio gånger i sekunden.
    pub fn varv(&mut self) {
        self.steg += 1;
        self.s.las();
        for m in self.s.ut.drain(..) { if self.mottaget.len() < 4000 { self.mottaget.push(m); } }
        if self.s.fas == Fas::Inne && self.steg % 3 == 0 { self.ind = self.s.tank(&mut self.h, 0.1); }
        let i = self.ind; self.s.steg(i);
    }
    pub fn sag(&self, nyckel: &str) -> bool { self.mottaget.iter().any(|m| matches!(m, TillKlient::Sag { nyckel: n, .. } if n == nyckel)) }
}
/// Förbered karaktärer direkt i en egen världsfil, innan servern startar. Den som äger filen äger världen.
/// Det finns alltså inget kommando i protokollet som flyttar någon eller ger bort saker.
pub struct Figur { pub namn: String, pub folk: u8, pub pos: Vec3, pub utr: Option<(u8, u8)>, pub fron: u16, pub bris: u32, pub valt: bool }
pub fn forbered(fil: &str, fig: &[Figur]) {
    use crate::bok::{Bok, VARLDEN};
    let mut b = Bok::oppna(fil).unwrap();
    for (i, f) in fig.iter().enumerate() {
        let id = i as i64 + 1;
        let mut saker = vec![(Sak::Bris, f.bris), (Sak::Soppa, 50), (Sak::Tra, 60), (Sak::Sten, 40), (VARA[f.folk as usize & 3], 10)];
        let mut mer = JagMer { namn: f.namn.clone(), folk: f.folk, valt: f.valt, fron: f.fron, ..Default::default() };
        if let Some((r, n)) = f.utr { mer.drakt = Some(Sak::rustning(r, 0, n)); mer.vapen = Some(Sak::rustning(r, 1, n)); saker.push((mer.drakt.unwrap(), 1)); saker.push((mer.vapen.unwrap(), 1)); }
        b.db.execute("INSERT INTO kar VALUES(?,?,?,?)", rusqlite::params![id, f.namn, crate::hjarta::hash_nyckel(&format!("hemlig-{}", f.namn)), serde_json::json!({"mer": mer, "pos": f.pos}).to_string()]).unwrap();
        let r: Vec<_> = saker.iter().filter(|s| s.1 > 0).flat_map(|s| [(VARLDEN, s.0, -(s.1 as i64)), (id, s.0, s.1 as i64)]).collect();
        assert!(b.flytta(crate::nod::slump64(), "prov", &r));
    }
    b.klar();
}
pub fn vanta(rs: &mut [Robot], sek: f32, mut klar: impl FnMut(&mut [Robot]) -> bool) -> bool {
    let t = Instant::now(); let mut n = Instant::now();
    while t.elapsed().as_secs_f32() < sek { for r in rs.iter_mut() { r.varv(); } if klar(rs) { return true; } n += Duration::from_micros(33_333); let nu = Instant::now(); if n > nu { std::thread::sleep(n - nu); } else { n = nu; } }
    false
}
pub fn hojdpunkt(p: Vec2) -> Vec3 { vec3(p.x, hojd(p.x, p.y), p.y) }

/// Punkt F: en grupp robotar går in i en dungeon eller raid och klarar den, med dåligt nät.
fn rumprov() -> bool {
    let (mall, n, ms, forlust): (usize, usize, u64, f32) = (tal("--mall", 0), tal("--n", 5), tal("--ms", 0), tal("--forlust", 0.0));
    let port: u16 = tal("--port", 7900);
    let f = provfil(&format!("rum{mall}-{n}"));
    let fyll: u8 = tal("--fyll", 0);
    let namn = |i: usize| format!("Prov{}", (b'A' + i as u8) as char);
    let ingang = if mall == 8 { let m = REGION[2].mitt; let q = m - m.normalize() * 27.0; vec3(q.x, hojd_under(q.x, q.y) + 0.5, q.y) } else { let m = if mall < 4 { dungeon(mall) } else { REGION[mall - 4].mitt }; hojdpunkt(m - m.normalize() * 11.0) };
    forbered(&f, &(0..n).map(|i| Figur { namn: namn(i), folk: (i % 4) as u8, pos: ingang + vec3((i % 4) as f32 * 0.8, 0.3, (i / 4) as f32 * 0.8), utr: Some(((i % 4) as u8, if mall >= 4 { 1 } else { 0 })), fron: 6, bris: 50, valt: true }).collect::<Vec<_>>());
    let _s = starta(&sv(&format!("varld --port {port} --fil {f} --med-foralder")));
    let varld = Rc::new(Varld::ny());
    let mut rs: Vec<Robot> = (0..n).map(|i| { let mut r = Robot::ny(&format!("127.0.0.1:{port}"), &namn(i), varld.clone(), (i % 4) as u8); if ms > 0 { r.s.daligt_nat(ms / 2, forlust); } r }).collect();
    if !vanta(&mut rs, 10.0, |r| r.iter().all(|r| r.s.fas == Fas::Inne && r.s.mer.valt)) { println!("inloggning misslyckades: {:?} {}", rs.iter().map(|r| r.s.fas).collect::<Vec<_>>(), rs[0].s.nekad); return false; }
    // Samla gruppen genom inbjudan, sedan in genom porten.
    for i in 1..n { let namn = rs[i].s.namn.clone(); rs[0].s.kmd(Kmd::GruppBjud(namn)); }
    vanta(&mut rs, 1.0, |_| false);
    for r in &mut rs[1..] { r.s.kmd(Kmd::GruppJa); }
    if !vanta(&mut rs, 5.0, |r| r.iter().all(|r| r.s.mer.grupp.len() == n || n == 1)) { println!("gruppen blev inte hel"); return false; }
    rs[0].s.kmd(Kmd::GaIn { fyll });
    if !vanta(&mut rs, 8.0, |r| r.iter().all(|r| r.s.mall == Some(mall as u8))) { println!("kom inte in: {:?}", rs.iter().map(|r| (r.s.mall, r.s.jag.kropp.pos)).collect::<Vec<_>>()); return false; }
    for r in &mut rs { r.h.mal = Mal::Rensa; r.mottaget.clear(); }
    let t = Instant::now(); let mut sist = Instant::now(); let mut doda = 0; let mut nere = vec![false; n];
    let tyst = flagga("--tyst");
    let klar = vanta(&mut rs, tal("--tid", 300.0), |rs| {
        for (i, r) in rs.iter_mut().enumerate() {
            let ner = r.s.jag.nere > 0.0; if ner && !nere[i] { doda += 1; } nere[i] = ner;
            // När allt är löst: fram till kistan och öppna
            if let Some(k) = r.s.andra.values().find(|g| g.ser.sort == Sort::Kista && g.r.hp > 0.0) && k.r.pos.distance(r.s.jag.kropp.pos) < 2.6 && r.steg % 20 == 0 { r.ind.knappar |= karna::kropp::knapp::ANVAND; }
        }
        if !tyst && sist.elapsed().as_secs() >= 10 { sist = Instant::now(); let r = &rs[0]; let kvar: HashMap<Sort, usize> = r.s.andra.values().filter(|g| g.r.hp > 0.0 && (g.ser.fientlig || g.ser.sort.knut() || g.ser.sort == Sort::Dorr)).fold(HashMap::new(), |mut m, g| { *m.entry(g.ser.sort).or_default() += 1; m }); if flagga("--mer") { for g in r.s.andra.values().filter(|g| g.ser.sort.boss()) { println!("    boss {:?} hp {:.2} flaggor {:b} sparr {:?} attack {:?}", g.r.pos, g.r.hp, g.r.flaggor & 63, g.r.sparr(), g.r.attack()); } for r in rs.iter() { println!("    {} dir {:?} knappar {:b} fast {} nere {} ande {} st {:?} mal {:?} {:?}", r.s.jag.kropp.pos, r.ind.dir, r.ind.knappar, r.s.jag.fast, r.s.jag.nere, r.s.jag.ande, r.s.jag.st, r.h.mal, r.s.jag.lungor); } } let r = &rs[0]; println!("  {:>3} s kvar {kvar:?} hp {:?} pos {:?} lungor {:?}", t.elapsed().as_secs(), rs.iter().map(|r| r.s.jag.hp as i32).collect::<Vec<_>>(), rs[0].s.jag.kropp.pos, rs.iter().map(|r| r.s.jag.lungor[0]).collect::<Vec<_>>()); }
        rs[0].mottaget.iter().any(|m| matches!(m, TillKlient::Sag { nyckel, .. } if nyckel == "starkare"))
    });
    println!("{} {} av {n} spelare (+{fyll}), {} s, {doda} fall, rtt {:.0} ms, förlust {:.0} %", if klar { "KLARAD" } else { "EJ KLARAD" }, MALLAR[mall].namn[0], t.elapsed().as_secs(), rs[0].s.rtt(), forlust * 100.0);
    klar
}
pub fn huvud() { let ok = match std::env::args().nth(2).as_deref() { Some("rum") => rumprov(), _ => false }; std::process::exit(!ok as i32) }
#[allow(dead_code)] fn _x() -> Vec2 { vec2(0.0, 0.0) }
