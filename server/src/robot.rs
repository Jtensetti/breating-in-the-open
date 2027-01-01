//! Robot players. They go through exactly the same client code and network as people. No shortcuts into the server.
mod g07;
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
/// Start a process of the server and wait until it is ready.
pub fn starta(a: &[String]) -> Barn {
    let mut c = Command::new(std::env::current_exe().unwrap()).args(a).stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
    if a[0] != "nod" { use std::io::BufRead; let mut r = std::io::BufReader::new(c.stdout.take().unwrap()); let mut s = String::new(); while !s.contains("READY") { s.clear(); if r.read_line(&mut s).unwrap_or(0) == 0 { panic!("server exited at startup: {a:?}"); } } }
    Barn(c)
}
pub fn sv(a: &str) -> Vec<String> { a.split_whitespace().map(String::from).collect() }
pub fn provfil(n: &str) -> String { let f = std::env::temp_dir().join(format!("bio-prov-{}-{n}.varld", std::process::id())); for e in ["", "-wal", "-shm"] { let _ = std::fs::remove_file(format!("{}{e}", f.display())); } f.display().to_string() }

pub struct Robot { trial: Option<g07::Trial>, pub s: Session, pub h: Hjarna, pub steg: u64, pub ind: karna::kropp::Indata, pub mottaget: Vec<TillKlient>, /** Steered by hand instead of by the brain. */ pub hand: Option<karna::kropp::Indata> }
impl Robot {
    pub fn ny(adr: &str, namn: &str, varld: Rc<Varld>, roll: u8) -> Self { let mut s = Session::ny(adr, namn, &format!("hemlig-{namn}"), varld).unwrap(); s.skicka_var = 2; Robot { trial: None, s, h: Hjarna::ny(roll, namn.bytes().fold(7, |a, b| a * 31 + b as u64)), steg: 0, ind: Default::default(), mottaget: vec![], hand: None } }
    /// One step of 1/30 second. Thinks ten times a second.
    pub fn varv(&mut self) {
        self.steg += 1;
        self.s.las();
        if let Some(trial) = &mut self.trial { trial.observe(&self.s); }
        for m in self.s.ut.drain(..) { if self.mottaget.len() < 4000 { self.mottaget.push(m); } }
        if self.s.fas == Fas::Inne && self.steg % 3 == 0 {
            self.ind = self.s.tank(&mut self.h, 0.1);
            if let Some(trial) = &mut self.trial { trial.decide(&self.s, &mut self.ind); }
        }
        if let Some(h) = self.hand { self.ind = h; if self.steg % 4 < 2 { self.ind.knappar &= !karna::kropp::knapp::SLAG; } }
        let i = self.ind; self.s.steg(i);
    }
    pub fn sag(&self, nyckel: &str) -> bool { self.mottaget.iter().any(|m| matches!(m, TillKlient::Sag { nyckel: n, .. } if n == nyckel)) }
}
/// Prepare characters directly in a world file of your own, before the server starts. Whoever owns the file owns the world.
/// So no command in the protocol moves anyone or gives things away.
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

/// Item F: a group of robots enters a dungeon or raid and clears it, on a bad network.
fn rumprov() -> bool {
    let (mall, n, ms, forlust): (usize, usize, u64, f32) = (tal("--mall", 0), tal("--n", 5), tal("--ms", 0), tal("--forlust", 0.0));
    let port: u16 = tal("--port", 7900);
    let f = provfil(&format!("rum{mall}-{n}"));
    let fyll: u8 = tal("--fyll", 0);
    let trial = match g07::options(mall, n, fyll) {
        Ok(trial) => trial,
        Err(message) => { eprintln!("G-07: {message}"); return false; }
    };
    let namn = |i: usize| format!("Prov{}", (b'A' + i as u8) as char);
    let ingang = if mall == 8 { let m = REGION[2].mitt; let q = m - m.normalize() * 27.0; vec3(q.x, hojd_under(q.x, q.y) + 0.5, q.y) } else { let m = if mall < 4 { dungeon(mall) } else { REGION[mall - 4].mitt }; hojdpunkt(m - m.normalize() * 11.0) };
    forbered(&f, &(0..n).map(|i| Figur { namn: namn(i), folk: (i % 4) as u8, pos: ingang + vec3((i % 4) as f32 * 0.8, 0.3, (i / 4) as f32 * 0.8), utr: Some(((i % 4) as u8, if mall >= 4 { 1 } else { 0 })), fron: 6, bris: 50, valt: true }).collect::<Vec<_>>());
    let _s = starta(&sv(&format!("varld --port {port} --fil {f} --med-foralder")));
    let varld = Rc::new(Varld::ny());
    let mut rs: Vec<Robot> = (0..n).map(|i| { let mut r = Robot::ny(&format!("127.0.0.1:{port}"), &namn(i), Rc::new(varld.traveller_view()), (i % 4) as u8); if ms > 0 { r.s.daligt_nat(ms / 2, forlust); } r }).collect();
    if !vanta(&mut rs, 10.0, |r| r.iter().all(|r| r.s.fas == Fas::Inne && r.s.mer.valt)) { println!("login failed: {:?} {}", rs.iter().map(|r| r.s.fas).collect::<Vec<_>>(), rs[0].s.nekad); return false; }
    // Samla gruppen genom inbjudan, sedan in genom porten.
    for i in 1..n { let namn = rs[i].s.namn.clone(); rs[0].s.kmd(Kmd::GruppBjud(namn)); }
    vanta(&mut rs, 1.0, |_| false);
    for r in &mut rs[1..] { r.s.kmd(Kmd::GruppJa); }
    if !vanta(&mut rs, 5.0, |r| r.iter().all(|r| r.s.mer.grupp.len() == n || n == 1)) { println!("the group was never complete"); return false; }
    rs[0].s.kmd(Kmd::GaIn { fyll });
    if !vanta(&mut rs, 8.0, |r| r.iter().all(|r| r.s.mall == Some(mall as u8))) { println!("could not enter: {:?}", rs.iter().map(|r| (r.s.mall, r.s.jag.kropp.pos)).collect::<Vec<_>>()); return false; }
    for r in &mut rs { r.h.mal = Mal::Rensa; r.mottaget.clear(); r.trial = trial.map(g07::Trial::new); }
    let t = Instant::now(); let mut sist = Instant::now(); let mut doda = 0; let mut nere = vec![false; n];
    let tyst = flagga("--tyst");
    let visa_arbete = flagga("--arbete");
    let mut arbete = None;
    let klar = vanta(&mut rs, tal("--tid", 300.0), |rs| {
        if visa_arbete && let Some(m) = rs[0].s.mote {
            let foljare = m.hand.iter().filter(|id| **id >> 62 == 1).count();
            let kilad = matches!(m.vad, karna::mote::Vad::Vagn(v) if v.kilad);
            let ny = (m.hallna(), foljare, m.behov(), m.bunden(), kilad, m.klar);
            if arbete != Some(ny) {
                println!("  {} s, {} grips ({} by companions), need {}, bound {}, wedged {}, free {}", t.elapsed().as_secs(), ny.0, ny.1, ny.2, ny.3, ny.4, ny.5);
                arbete = Some(ny);
            }
        }
        for (i, r) in rs.iter_mut().enumerate() {
            let ner = r.s.jag.nere > 0.0; if ner && !nere[i] { doda += 1; } nere[i] = ner;
            // When everything is solved: up to the chest and open it
            if let Some(k) = r.s.andra.values().find(|g| g.ser.sort == Sort::Kista && g.r.hp > 0.0) && k.r.pos.distance(r.s.jag.kropp.pos) < 2.6 && r.steg % 20 == 0 { r.ind.knappar |= karna::kropp::knapp::ANVAND; }
        }
        if !tyst && sist.elapsed().as_secs() >= 10 { sist = Instant::now(); let r = &rs[0]; let kvar: HashMap<Sort, usize> = r.s.andra.values().filter(|g| g.r.hp > 0.0 && (g.ser.fientlig || g.ser.sort.knut() || g.ser.sort == Sort::Dorr)).fold(HashMap::new(), |mut m, g| { *m.entry(g.ser.sort).or_default() += 1; m }); if flagga("--mer") { for g in r.s.andra.values().filter(|g| g.ser.sort.boss()) { println!("    boss {:?} hp {:.2} flaggor {:b} sparr {:?} attack {:?}", g.r.pos, g.r.hp, g.r.flaggor & 63, g.r.sparr(), g.r.attack()); } for r in rs.iter() { println!("    {} dir {:?} knappar {:b} fast {} nere {} verktyg {} st {:?} mal {:?} {:?}", r.s.jag.kropp.pos, r.ind.dir, r.ind.knappar, r.s.jag.fast, r.s.jag.nere, r.s.jag.kit.valt, r.s.jag.st, r.h.mal, r.s.jag.kit.mangd); } } println!("  {:>3} s left {kvar:?} hp {:?} pos {:?} material {:?}", t.elapsed().as_secs(), rs.iter().map(|r| r.s.jag.hp as i32).collect::<Vec<_>>(), rs[0].s.jag.kropp.pos, rs.iter().map(|r| r.s.jag.kit.mangd).collect::<Vec<_>>()); }
        rs[0].mottaget.iter().any(|m| matches!(m, TillKlient::Sag { nyckel, .. } if nyckel == "starkare"))
    });
    if let Some(mode) = trial {
        println!("G-07 {} players={n} companions={fyll} seconds={} falls={doda} rtt_ms={:.0} loss_pct={:.0}",
            MALLAR[mall].namn[0], t.elapsed().as_secs(), rs[0].s.rtt(), forlust * 100.);
        return g07::report(mode, &rs, klar);
    }
    println!("{} {} by {n} players (+{fyll}), {} s, {doda} falls, rtt {:.0} ms, loss {:.0} %", if klar { "PASSED" } else { "FAILED" }, MALLAR[mall].namn[0], t.elapsed().as_secs(), rs[0].s.rtt(), forlust * 100.0);
    klar
}
/// Walk between two places in the living world. Writes down where it is slow.
fn resa() -> bool {
    let port: u16 = tal("--port", 7890); let f = provfil(&format!("resa{port}"));
    let (a, b) = (vec2(tal("--x0", 0.0), tal("--z0", 0.0)), vec2(tal("--x1", 0.0), tal("--z1", 0.0))); let tempo: f32 = tal("--tempo", 4.0);
    forbered(&f, &[Figur { namn: "Vandrare".into(), folk: tal("--folk", 0), pos: hojdpunkt(a) + Vec3::Y, utr: None, fron: 5, bris: 25, valt: true }]);
    let _s = starta(&sv(&format!("varld --port {port} --fil {f} --med-foralder --tempo {tempo}")));
    let mut rs = vec![Robot::ny(&format!("127.0.0.1:{port}"), "Vandrare", Rc::new(Varld::ny()), 1)];
    if !vanta(&mut rs, 10.0, |r| r[0].s.fas == Fas::Inne && r[0].s.mer.valt) { return false; }
    rs[0].h.mal = Mal::Ga(hojdpunkt(b)); let t = Instant::now(); let mut n = 0; let mut forra = Vec3::ZERO; let mut trogt = 0;
    let ok = vanta(&mut rs, tal("--tid", 120.0), |rs| { n += 1; for _ in 1..tempo as usize { rs[0].varv(); } let r = &rs[0]; let p = r.s.jag.kropp.pos;
        if n % 90 == 0 { if p.distance(forra) < 12.0 * tempo { trogt += 1; let mut v: Vec<_> = r.s.andra.values().map(|g| (g.r.pos.distance(p) as i32, g.ser.sort, g.ser.fientlig, g.r.hp)).collect(); v.sort_by_key(|x| x.0); v.truncate(5); println!("slow at {p} hp {} {:?} {v:?}", r.s.jag.hp, r.s.jag.kropp.lage); } forra = p; }
        vec2(p.x, p.z).distance(b) < 4.5 });
    println!("{} {a} -> {b} in {:.0} s ({:.0} s game time), slow {trogt}", if ok { "PASSED" } else { "FAILED" }, t.elapsed().as_secs_f32(), t.elapsed().as_secs_f32() * tempo); ok
}
// ---- Items D and E: many robots in the same world ----
const STRIDSPLATS: usize = 0;
/// What robot number i is doing: 0 combat, 1 trade, 2 travel and combat against the world.
fn syssla(i: usize, strid: usize) -> u8 { if i < strid { 0 } else if i % 5 == 0 { 1 } else { 2 } }
pub fn lastfigurer(n: usize, strid: usize) -> Vec<Figur> {
    let mut s = Slump(11);
    let v = road_links();
    (0..n).map(|i| {
        let p = match syssla(i, strid) {
            0 => { let a = i as f32 * 2.4; vindpelare(STRIDSPLATS) + vec2(a.cos(), a.sin()) * (6.0 + (i % 40) as f32) }
            1 => { let a = i as f32 * 2.4; LA + vec2(a.cos(), a.sin()) * (6.0 + (i % 28) as f32) }
            _ => { let (a, b) = v[s.n(v.len())]; foundry::on_road(a,b,s.f()).0 + vec2(s.mellan(-3.0, 3.0), s.mellan(-3.0, 3.0)) }
        };
        Figur { namn: format!("Robot {i}"), folk: (i % 4) as u8, pos: hojdpunkt(p) + Vec3::Y, utr: Some(((i / 4 % 4) as u8, (i % 3) as u8)), fron: 6, bris: 2000, valt: true }
    }).collect()
}
/// One process with many robots. Writes a row of statistics each second and a final row.
/// Processor time in seconds that a process has used. Exists only on Linux, otherwise 0.
fn cpu(pid: u32) -> f64 { std::fs::read_to_string(format!("/proc/{pid}/stat")).ok().and_then(|s| { let v: Vec<f64> = s.rsplit(") ").next()?.split(' ').skip(11).take(2).filter_map(|x| x.parse().ok()).collect(); Some(v.iter().sum::<f64>() / 100.0) }).unwrap_or(0.0) }
fn skara() -> bool {
    let (fran, till, strid, port, sek): (usize, usize, usize, u16, f32) = (tal("--fran", 0), tal("--till", 100), tal("--strid", 200), tal("--port", 7777), tal("--tid", 30.0));
    let varld = Rc::new(Varld::ny());
    let mut rs: Vec<Robot> = (fran..till).map(|i| Robot::ny(&format!("127.0.0.1:{port}"), &format!("Robot {i}"), Rc::new(varld.traveller_view()), (i / 4 % 4) as u8)).collect();
    let v = road_links(); let mut s = Slump(fran as u64 + 5);
    let sp = vindpelare(STRIDSPLATS);
    let start = Instant::now(); let mut nasta = Instant::now(); let mut sagd = 0;
    let (mut traffar, mut byten, mut kop, mut gang, mut i_strid, mut slask) = (0u64, 0u64, 0u64, 0f64, 0u64, 0u32);
    let mut pos: Vec<Vec3> = vec![Vec3::ZERO; rs.len()]; let mut varv = 0u64;
    let mut egen: Vec<(Duration, u32)> = vec![(Duration::ZERO, 0); 1];
    while start.elapsed().as_secs_f32() < sek {
        varv += 1; let t0 = Instant::now();
        for (k, r) in rs.iter_mut().enumerate() {
            let i = fran + k;
            // Thoughts are spread over three steps so that the process has an even load
            r.s.las();
            let sysl = syssla(i, strid);
            if r.s.fas == Fas::Inne && (varv + i as u64) % 3 == 0 {
                r.ind = r.s.tank(&mut r.h, 0.1);
                let p = r.s.jag.kropp.pos;
                if pos[k] != Vec3::ZERO && pos[k].distance(p) < 20.0 { gang += pos[k].distance(p) as f64; } pos[k] = p;
                match sysl {
                    0 => r.h.mal = Mal::Hall(hojdpunkt(sp), 14.0),
                    1 => { let klar = matches!(r.h.mal, Mal::Ga(m) if m.distance(p) < 3.0) || r.h.mal == Mal::Vila; if klar || s.f() < 0.01 { let a = s.f() * 6.28; r.h.mal = Mal::Ga(hojdpunkt(LA + vec2(a.cos(), a.sin()) * s.mellan(4.0, 32.0))); } }
                    _ => { let klar = matches!(r.h.mal, Mal::Ga(m) if m.distance(p) < 12.0) || r.h.mal == Mal::Vila; if klar { let (a, b) = v[s.n(v.len())]; r.h.mal = Mal::Ga(hojdpunkt(foundry::on_road(a,b,s.f()).0)); } }
                }
            }
            // The traders swap directly with their neighbour and on the market
            if sysl == 1 && r.s.fas == Fas::Inne {
                let steg = (varv + i as u64 * 7) % 240;
                let par = if i / 5 % 2 == 0 { i + 5 } else { i - 5 };
                match steg {
                    0 => r.s.kmd(Kmd::BytBjud(format!("Robot {par}"))),
                    90 => { let n = 1 + s.n(3) as u32; r.s.kmd(Kmd::BytLagg(vec![(if i / 5 % 2 == 0 { Sak::Bris } else { Sak::Soppa }, n)])) }
                    150 => r.s.kmd(Kmd::BytKlar),
                    232 => r.s.kmd(Kmd::BytAvbryt),
                    200 if s.f() < 0.4 => r.s.kmd(Kmd::Salj { sak: Sak::Sten, antal: 1, pris: 1 + s.n(4) as u32 }),
                    215 => r.s.kmd(Kmd::SeMarknad),
                    _ => {}
                }
            }
            let mut kopa = None;
            for m in r.s.ut.drain(..) { match m { TillKlient::Hande(Hande::Traff { skada, .. }) if skada > 0 => traffar += 1, TillKlient::Sag { nyckel, .. } if nyckel == "byte_klart" => byten += 1, TillKlient::Marknad(b) => { kop += 1; kopa = b.iter().find(|b| !b.egen).map(|b| b.id); } TillKlient::Nej(_) => slask += 1, _ => {} } }
            if let Some(id) = kopa { r.s.kmd(Kmd::Kop { id, antal: 1 }); }
            let ind = r.ind; r.s.steg(ind);
        }
        let e = &mut egen[0]; e.0 += t0.elapsed(); e.1 += 1;
        let sekn = start.elapsed().as_secs();
        if sekn > sagd { sagd = sekn; let nara = rs.iter().filter(|r| r.s.fas == Fas::Inne && r.s.jag.nere <= 0.0 && vec2(r.s.jag.kropp.pos.x, r.s.jag.kropp.pos.z).distance(sp) < 60.0).count(); let inne = rs.iter().filter(|r| r.s.fas == Fas::Inne).count(); i_strid += nara as u64; println!("S {sekn} {inne} {nara}"); }
        nasta += Duration::from_micros(33_333); let nu = Instant::now(); if nasta > nu { std::thread::sleep(nasta - nu); } else { nasta = nu; }
    }
    let _ = i_strid;
    let hz = varv as f64 / start.elapsed().as_secs_f64();
    let tyst = rs.iter().map(|r| r.s.max_tyst).max().unwrap_or(0);
    // Let go of everything for five seconds (finishing a meal takes three) and then say what each robot thinks it owns. It must agree with the book.
    let slut = Instant::now(); while slut.elapsed().as_secs_f32() < 3.0 { for r in rs.iter_mut() { r.s.las(); r.s.steg(Default::default()); } std::thread::sleep(Duration::from_millis(33)); }
    for r in rs.iter().filter(|r| r.s.fas == Fas::Inne) { let mut v: Vec<String> = r.s.mer.saker.iter().filter(|x| x.1 > 0).map(|x| format!("{}:{}", x.0.0, x.1)).collect(); v.sort(); println!("I {} {}", r.s.id, v.join(",")); }
    println!("C {}", cpu(std::process::id()));
    println!("R {} {} {} {} {} {:.0} {} {} {:.1} {} {:.2} {} {}", rs.len(), rs.iter().filter(|r| r.s.fas == Fas::Inne).count(), traffar, byten, kop, gang, rs.iter().map(|r| r.s.byten).sum::<u32>(), rs.iter().map(|r| r.s.omlogg).sum::<u32>(), hz, tyst, egen[0].0.as_secs_f64() * 1000.0 / egen[0].1 as f64, rs.iter().map(|r| r.s.bytes_in).sum::<u64>(), rs.iter().map(|r| r.s.bytes_out).sum::<u64>());
    if slask > 0 { eprintln!("refusals: {slask}"); }
    // Say goodbye: the heart must have time to finish booking before the test audits
    true
}
fn lastprov() -> bool {
    let (n, strid, noder, sek, port): (usize, usize, usize, f32, u16) = (tal("--antal", 1000), tal("--strid", 260), tal("--noder", 2), tal("--tid", 30.0), tal("--port", 8100));
    let doda: usize = tal("--doda", 0);
    let f = provfil(&format!("last{noder}")); let matt = format!("{f}.matt"); let _ = std::fs::remove_file(&matt);
    forbered(&f, &lastfigurer(n, strid));
    let fore = { let db = rusqlite::Connection::open(&f).unwrap(); crate::bok::Bok::revision(&db).unwrap() };
    let mut h = starta(&sv(&format!("hjarta --port {port} --fil {f} --med-foralder --matt {matt}")));
    let nod = |i: usize| starta(&sv(&format!("nod --med-foralder --hjarta 127.0.0.1:{port} --port {}", port + 1 + i as u16)));
    let mut nn: Vec<Barn> = (0..noder).map(nod).collect();
    std::thread::sleep(Duration::from_millis(700));
    let per: usize = tal("--perprocess", 250);
    let mut barn = vec![];
    for a in (0..n).step_by(per) { let c = Command::new(std::env::current_exe().unwrap()).args(sv(&format!("robot skara --fran {a} --till {} --strid {strid} --port {port} --tid {sek}", (a + per).min(n)))).stdout(Stdio::piped()).spawn().unwrap(); barn.push(c); }
    // Item E: kill processes in the middle of it all
    for d in 0..doda { std::thread::sleep(Duration::from_secs_f32(sek / (doda as f32 + 1.0))); let i = d % noder; let _ = nn[i].0.kill(); let _ = nn[i].0.wait(); std::thread::sleep(Duration::from_millis(400)); nn[i] = nod(i); println!("  process {i} killed and replaced"); }
    let ut: Vec<String> = barn.into_iter().map(|b| String::from_utf8_lossy(&b.wait_with_output().unwrap().stdout).into_owned()).collect();
    let mut sekunder: HashMap<u64, (usize, usize)> = HashMap::new(); let mut r = [0f64; 13];
    for u in &ut { for l in u.lines() { let v: Vec<&str> = l.split(' ').collect(); if v[0] == "S" { let e = sekunder.entry(v[1].parse().unwrap()).or_default(); e.0 += v[2].parse::<usize>().unwrap(); e.1 += v[3].parse::<usize>().unwrap(); } else if v[0] == "R" { for i in 0..13 { let x: f64 = v[i + 1].parse().unwrap(); if i == 9 || i == 10 { r[i] = r[i].max(x); } else { r[i] += x; } } } } }
    let varm = 8;
    // The battle is measured once both sides have had time to arrive
    let mut storst: Vec<usize> = sekunder.iter().filter(|s| *s.0 as f32 > sek * 0.4).map(|s| s.1.1).collect(); storst.sort();
    let inne_min = sekunder.iter().filter(|s| *s.0 > varm && *s.0 < sek as u64 - 1).map(|s| s.1.0).min().unwrap_or(0);
    let (servercpu, hjartcpu) = (nn.iter().map(|x| cpu(x.0.id())).sum::<f64>(), cpu(h.0.id())); let robotcpu: f64 = ut.iter().flat_map(|u| u.lines()).filter_map(|l| l.strip_prefix("C ")?.parse::<f64>().ok()).sum();
    std::thread::sleep(Duration::from_millis(600));
    for x in &mut nn { let _ = x.0.kill(); }
    std::thread::sleep(Duration::from_millis(500)); let _ = h.0.kill(); let _ = h.0.wait();
    // The server's own measurement, after the warm-up
    let m = std::fs::read_to_string(&matt).unwrap_or_default();
    let mut per: HashMap<&str, Vec<Vec<f32>>> = HashMap::new();
    for l in m.lines() { let (k, v) = l.split_once(' ').unwrap(); per.entry(k).or_default().push(v.split(' ').map(|x| x.parse().unwrap()).collect()); }
    let mut varsta: f32 = 0.0; let mut efter = 0.0;
    let mut nycklar: Vec<_> = per.keys().copied().collect(); nycklar.sort();
    for k in nycklar { let v = &per[k]; let w = &v[v.len().min(varm as usize)..]; if w.is_empty() { continue; } let ms = w.iter().map(|x| x[0]).sum::<f32>() / w.len() as f32; let mx = w.iter().map(|x| x[1]).fold(0.0, f32::max); let e = w.last().unwrap()[2] - w[0][2]; varsta = varsta.max(ms); efter += e; println!("  process {k}: {ms:.1} ms per step (at most {mx:.0}), dropped steps {e}, {} players, {} creatures", w.last().unwrap()[5], w.last().unwrap()[4]); }
    let db = rusqlite::Connection::open(&f).unwrap();
    let rev = crate::bok::Bok::revision(&db);
    println!("  robots online {inne_min} of {n}; in one battle {} (median), {} (fewest)", storst.get(storst.len() / 2).unwrap_or(&0), storst.first().unwrap_or(&0));
    println!("  {:.0} hits seen by the robots, {:.0} direct trades, {:.0} market visits, {:.1} km walked, {:.0} handovers between processes, {:.0} new logins, longest silence {:.0} ms", r[2], r[3], r[4], r[5] / 1000.0, r[6], r[7], r[9]);
    println!("  the robots' own time {:.1} ms per step, {:.0} kbit/s in and {:.0} out per robot", r[10], r[11] * 8.0 / 1000.0 / n as f64 / sek as f64, r[12] * 8.0 / 1000.0 / n as f64 / sek as f64);
    let (mut lika, mut olika) = (0, 0);
    for u in &ut { for l in u.lines().filter(|l| l.starts_with("I ")) {
        let mut d = l.split(' ').skip(1); let id: i64 = d.next().unwrap().parse().unwrap(); let tror = d.next().unwrap_or("");
        let mut q = db.prepare_cached("SELECT sak, antal FROM saldo WHERE konto=? AND antal>0").unwrap();
        let mut v: Vec<String> = q.query_map([id], |r| Ok(format!("{}:{}", r.get::<_, i64>(0)?, r.get::<_, i64>(1)?))).unwrap().map(|x| x.unwrap()).collect(); v.sort();
        if v.join(",") == tror { lika += 1; } else { olika += 1; if olika < 4 { println!("  difference for {id}: the player sees {tror}, the ledger says {}", v.join(",")); } }
    } }
    println!("  bags: {lika} players see exactly what the ledger says, {olika} see something else");
    println!("  audit: {rev:?} (before: {fore:?})");
    let karnor = std::thread::available_parallelism().map_or(1, |x| x.get());
    println!("  processor cores on average: world processes {:.2}, heart {:.2}, robots {:.2}, of {karnor} in the machine", servercpu / sek as f64, hjartcpu / sek as f64, robotcpu / sek as f64);
    // Only the rate: used to find where the limit lies on this machine
    if flagga("--kapacitet") { let ok = inne_min >= n * 99 / 100 && varsta < 25.0 && efter <= 2.0; println!("CAPACITY processes {noder} robots {n} {} ms {varsta:.1} dropped {efter} server {:.2} robots {:.2} heart {:.2} cores {karnor}", if ok { "KEEPS_UP" } else { "FALLS_BEHIND" }, servercpu / sek as f64, robotcpu / sek as f64, hjartcpu / sek as f64); return ok; }
    let ok_bok = rev.as_ref().is_ok_and(|x| x.0 > fore.0 + 50) && olika == 0 && lika >= n * 97 / 100;
    let ok = if doda > 0 { ok_bok && r[1] as usize >= n * 98 / 100 && r[6] > 0.0 && r[3] > 0.0 && r[2] > 0.0 } else { ok_bok && inne_min >= n * 99 / 100 && storst.get(storst.len() / 2).copied().unwrap_or(0) >= 200.min(strid) && varsta < 25.0 && efter <= 2.0 && r[2] > 0.0 && r[3] > 0.0 };
    println!("{} load: {n} robots, {noder} processes, {strid} fighting, {doda} processes killed", if ok { "PASSED" } else { "FAILED" });
    ok
}
pub fn huvud() { let ok = match std::env::args().nth(2).as_deref() { Some("rum") => rumprov(), Some("resa") => resa(), Some("scen") => crate::prov::scen(&arg("--vad").unwrap_or_default(), tal("--port", 8100), tal("--tid", 60.0)), Some("prov") => crate::prov::kor(&arg("--del").unwrap_or_default(), tal("--port", 8100)), Some("skara") => skara(), Some("last") => lastprov(), _ => false }; std::process::exit(!ok as i32) }
#[allow(dead_code)] fn _x() -> Vec2 { vec2(0.0, 0.0) }
