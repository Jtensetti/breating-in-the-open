//! Items G and H: every MMO system is tried by real clients against a real server, including those who try to cheat.
use crate::bok::Bok;
use crate::robot::*;
use karna::data::*;
use karna::hjarna::Mal;
use karna::kropp::{Indata, knapp};
use karna::proto::*;
use karna::samhalle::*;
use karna::session::Fas;
use karna::strid::*;
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::rc::Rc;

struct Prov { tempo: usize, rs: Vec<Robot>, fil: String, port: u16, s: Option<Barn>, fel: usize, antal: usize, varld: Rc<Varld>, namn: Vec<String> }
fn figur(namn: &str, folk: u8, p: Vec2, bris: u32) -> Figur { Figur { namn: namn.into(), folk, pos: hojdpunkt(p) + Vec3::Y * 0.4, utr: None, fron: 0, bris, valt: true } }
impl Prov {
    fn ny(del: &str, port: u16, fig: &[Figur], extra: &str) -> Prov {
        let fil = provfil(del); forbered(&fil, fig);
        let mut p = Prov { tempo: 1, rs: vec![], fil, port, s: None, fel: 0, antal: 0, varld: Rc::new(Varld::ny()), namn: fig.iter().map(|f| f.namn.clone()).collect() };
        p.starta(extra); p
    }
    /// Start (or restart) the server on the same file and log everyone in again.
    fn starta(&mut self, extra: &str) {
        self.tempo = extra.split_once("--tempo ").and_then(|x| x.1.split(' ').next()).map_or(1, |x| x.parse().unwrap());
        self.rs.clear();
        if let Some(mut b) = self.s.take() { drop(b.0.stdin.take()); let _ = b.0.wait(); }
        self.s = Some(starta(&sv(&format!("varld --port {} --fil {} --med-foralder {extra}", self.port, self.fil))));
        let a = format!("127.0.0.1:{}", self.port);
        self.rs = self.namn.iter().map(|n| { let mut r = Robot::ny(&a, n, self.varld.clone(), 1); r.hand = Some(Indata::default()); r }).collect();
        let ok = vanta(&mut self.rs, 10.0, |r| r.iter().all(|r| r.s.fas == Fas::Inne && r.s.mer.valt)); self.krav("everybody logs in", ok); self.kor(0.5);
    }
    fn krav(&mut self, namn: &str, ok: bool) { self.antal += 1; if !ok { self.fel += 1; } println!("  {} {namn}", if ok { "ok " } else { "BAD" }); }
    fn kor(&mut self, sek: f32) { vanta(&mut self.rs, sek, |_| false); }
    fn tills(&mut self, sek: f32, f: impl FnMut(&mut [Robot]) -> bool) -> bool { vanta(&mut self.rs, sek, f) }
    /// Do something and check that the server says no for the right reason.
    fn nekas(&mut self, namn: &str, i: usize, k: Kmd, skal: &str) { self.rs[i].mottaget.clear(); self.rs[i].s.kmd(k); let ok = self.tills(3.0, |r| r[i].mottaget.iter().any(|m| matches!(m, TillKlient::Nej(n) if n == skal))); if !ok { println!("      answer: {:?}", self.rs[i].mottaget.iter().filter(|m| matches!(m, TillKlient::Nej(_) | TillKlient::Sag { .. })).collect::<Vec<_>>()); } self.krav(&format!("refused: {namn}"), ok); }
    fn gor(&mut self, i: usize, k: Kmd) { self.rs[i].s.kmd(k); self.kor(0.4); }
    fn har(&self, i: usize, s: Sak) -> i64 { self.saldo(i as i64 + 1, s) }
    fn saldo(&self, konto: i64, s: Sak) -> i64 { let db = rusqlite::Connection::open(&self.fil).unwrap(); db.query_row("SELECT antal FROM saldo WHERE konto=? AND sak=?", rusqlite::params![konto, s.0], |r| r.get(0)).unwrap_or(0) }
    fn pos(&self, i: usize) -> Vec3 { self.rs[i].s.jag.kropp.pos }
    /// Strike at another figure for this long, or until the condition holds.
    fn sla(&mut self, i: usize, mal: u64, sek: f32, mut klar: impl FnMut(&mut [Robot]) -> bool) -> bool {
        let extra = self.tempo - 1;
        let ok = vanta(&mut self.rs, sek, |r| { for _ in 0..extra { r[i].varv(); } let p = r[i].s.jag.kropp.pos; if let Some(g) = r[i].s.andra.get(&mal) { let d = g.r.pos - p; let v = vec2(d.x, d.z); r[i].hand = Some(Indata { yaw: v.x.atan2(v.y), dir: if v.length() > 1.5 + g.ser.sort.def().r { v.normalize() } else { Vec2::ZERO }, knappar: knapp::SLAG, ..Default::default() }); } klar(r) });
        self.rs[i].hand = Some(Indata::default()); ok
    }
    fn slut(mut self) -> bool {
        self.rs.clear(); if let Some(mut b) = self.s.take() { drop(b.0.stdin.take()); let _ = b.0.wait(); }
        let r = Bok::revision(&rusqlite::Connection::open(&self.fil).unwrap()); self.krav(&format!("the ledger balances ({r:?})"), r.is_ok());
        println!("{} {} of {} checks", if self.fel == 0 { "PASSED" } else { "FAILED" }, self.antal - self.fel, self.antal); self.fel == 0
    }
}
fn kring(p: Vec2, i: usize) -> Vec2 { let a = i as f32 * 1.7; p + vec2(a.cos(), a.sin()) * 3.0 }

fn handel(port: u16) -> bool {
    let q = LA + vec2(12.0, 0.0);
    let mut p = Prov::ny("handel", port, &[figur("Alva", 0, kring(q, 0), 100), figur("Bo", 1, kring(q, 1), 100), figur("Cia", 2, by(2) + vec2(8.0, 0.0), 100)], "");
    let (tra, bris) = (Sak::Tra, Sak::Bris);
    let fore = p.rs[0].s.vmer.par[par(0, 1)];
    p.gor(0, Kmd::BytBjud("Bo".into())); p.gor(1, Kmd::BytBjud("Alva".into()));
    p.gor(0, Kmd::BytLagg(vec![(tra, 5)])); p.gor(1, Kmd::BytLagg(vec![(bris, 10)])); p.gor(0, Kmd::BytKlar); p.gor(1, Kmd::BytKlar);
    p.krav("a trade moves exactly what was offered", (p.har(0, tra), p.har(1, tra), p.har(0, bris), p.har(1, bris)) == (55, 65, 110, 90));
    p.kor(1.5); p.krav("trade between peoples raises trust", p.rs[0].s.vmer.par[par(0, 1)] >= fore);
    // Byta ut varan i sista stund
    p.gor(0, Kmd::BytBjud("Bo".into())); p.gor(1, Kmd::BytBjud("Alva".into()));
    p.gor(0, Kmd::BytLagg(vec![(tra, 20)])); p.gor(1, Kmd::BytLagg(vec![(bris, 50)])); p.gor(1, Kmd::BytKlar); p.gor(0, Kmd::BytLagg(vec![(tra, 1)])); p.gor(0, Kmd::BytKlar);
    p.krav("cheat: swap the ware after the other has agreed", p.har(0, bris) == 110 && p.har(1, tra) == 65);
    p.nekas("offer more than one owns", 0, Kmd::BytLagg(vec![(tra, 4000)]), "har_inte");
    p.nekas("offer the same thing twice until it is too much", 0, Kmd::BytLagg(vec![(tra, 40), (tra, 40)]), "har_inte");
    p.nekas("an invented item", 0, Kmd::BytLagg(vec![(Sak(9999), 1)]), "fel_byt");
    // Promise the same thing in two places
    p.gor(0, Kmd::BytLagg(vec![(tra, 55)])); p.gor(0, Kmd::Salj { sak: tra, antal: 55, pris: 1 }); p.gor(0, Kmd::BytKlar); p.gor(1, Kmd::BytLagg(vec![(bris, 1)])); p.gor(1, Kmd::BytKlar); p.gor(0, Kmd::BytKlar);
    p.krav("cheat: the same timber in a trade and on the market", p.har(0, tra) == 0 && p.har(1, tra) == 65 && p.har(1, bris) == 90);
    p.gor(1, Kmd::SeMarknad);
    let b = p.rs[1].mottaget.iter().rev().find_map(|m| if let TillKlient::Marknad(b) = m { b.first().cloned() } else { None });
    p.krav("the bid shows on the market", b.as_ref().is_some_and(|b| b.antal == 55 && b.saljare == "Alva")); let Some(b) = b else { return p.slut() };
    p.gor(1, Kmd::Kop { id: b.id, antal: 40 }); p.krav("buy on the market, with a fee", p.har(1, tra) == 105 && p.har(1, bris) == 50 && p.har(0, bris) == 110 + 40 - 2);
    p.gor(1, Kmd::Kop { id: b.id, antal: u32::MAX }); p.krav("cheat: buying more than there is gives only what there is", p.har(1, tra) == 120);
    p.nekas("buy the same bid again", 1, Kmd::Kop { id: b.id, antal: 1 }, "finns_inte");
    p.gor(0, Kmd::Salj { sak: Sak::Sten, antal: 40, pris: 1_000_000 }); p.gor(1, Kmd::SeMarknad);
    let b = p.rs[1].mottaget.iter().rev().find_map(|m| if let TillKlient::Marknad(b) = m { b.first().cloned() } else { None }).unwrap_or_default();
    p.nekas("buy without money", 1, Kmd::Kop { id: b.id, antal: 40 }, "har_inte_rad");
    p.nekas("sell money", 0, Kmd::Salj { sak: bris, antal: 1, pris: 5 }, "fel_byt");
    p.nekas("sell what one does not own", 0, Kmd::Salj { sak: Sak::Djupglod, antal: 1, pris: 5 }, "har_inte");
    p.nekas("use the market from another place", 2, Kmd::Salj { sak: tra, antal: 1, pris: 5 }, "bara_i_la");
    p.nekas("trade with somebody far away", 2, Kmd::BytBjud("Bo".into()), "for_langt");
    p.nekas("forge without a forge and material", 0, Kmd::Tillverka(Sak::rustning(0, 0, 0)), "behover_smedja");
    p.nekas("wear what one does not own", 0, Kmd::Utrusta(Sak::rustning(0, 0, 2)), "har_inte");
    // A crash in the middle: the server is killed hard and everything is still there
    let fore: Vec<i64> = (0..2).flat_map(|i| [p.har(i, tra), p.har(i, bris)]).collect(); if let Some(b) = &mut p.s { let _ = b.0.kill(); } p.s = None; p.starta("");
    let efter: Vec<i64> = (0..2).flat_map(|i| [p.har(i, tra), p.har(i, bris)]).collect(); p.krav("everything remains after a hard crash", fore == efter);
    p.slut()
}
fn basplats(fro: usize) -> Vec2 { let mut n = 0; for i in 0..4000 { let a = i as f32 * 2.4; let r = 420.0 + (i % 60) as f32 * 9.0; let q = vec2(a.cos(), a.sin()) * r; if (0..9).all(|k| far_bygga_bas(q + vec2((k % 3) as f32 - 1.0, (k / 3) as f32 - 1.0) * 5.0, std::iter::empty())) && Varld::ny().mark(q.x, q.y, false) != karna::kemi::Mark::Lava { if n == fro { return q; } n += 1; } } unreachable!() }
fn klan(port: u16) -> bool {
    let q = basplats(3);
    let mut p = Prov::ny("klan", port, &[figur("Alva", 0, q, 900), figur("Bo", 0, q + vec2(3.0, 0.0), 900), Figur { utr: Some((0, 2)), fron: 60, ..figur("Cia", 1, q + vec2(0.0, 4.0), 900) }, figur("Dan", 2, q + vec2(-4.0, 0.0), 900)], "--starttid 1000000");
    p.gor(0, Kmd::KlanGrunda("Glöden".into())); p.krav("a clan is founded and costs", p.rs[0].s.mer.klannamn == "Glöden" && p.har(0, Sak::Bris) == 900 - crate::hjarta::KLANPRIS as i64);
    p.nekas("the same clan name again", 2, Kmd::KlanGrunda("GLÖDEN".into()), "fel_namn"); p.nekas("two clans", 0, Kmd::KlanGrunda("Andra".into()), "redan_klan");
    p.nekas("invite somebody of another people", 0, Kmd::KlanBjud("Cia".into()), "annat_folk"); p.nekas("invite without leading", 1, Kmd::KlanBjud("Dan".into()), "inte_ledare");
    p.gor(1, Kmd::KlanJa); p.krav("cheat: join without an invitation", p.rs[1].s.mer.klan == 0);
    p.gor(0, Kmd::KlanBjud("Bo".into())); p.gor(1, Kmd::KlanJa); p.krav("join after an invitation", p.rs[1].s.mer.klannamn == "Glöden");
    p.gor(2, Kmd::KlanGrunda("Vågen".into())); p.gor(3, Kmd::KlanGrunda("Rimmen".into()));
    p.nekas("an ordinary member founds a base", 1, Kmd::BasGrunda, "inte_ledare");
    println!("      place {:?} goal {q:?} hp {} down {}", p.pos(0), p.rs[0].s.jag.hp, p.rs[0].s.jag.nere);
    p.gor(0, Kmd::BasGrunda); p.kor(1.0); p.krav("the base stands on the map", p.rs[2].s.vmer.baser.iter().any(|b| b.1 == "Glöden"));
    p.nekas("two bases", 0, Kmd::BasGrunda, "har_bas"); p.nekas("a base right beside another", 2, Kmd::BasGrunda, "fel_plats");
    let m = p.pos(0); let w = vec2(m.x + 6.0, m.z);
    p.gor(0, Kmd::Bygg { sort: Sort::Byggmur, x: w.x, z: w.y, rot: 0.0 }); p.kor(0.8);
    let mur = |r: &Robot| r.s.andra.values().find(|g| g.ser.sort == Sort::Byggmur).map(|g| (g.ser.id, g.r.hp));
    p.krav("everybody sees the wall", mur(&p.rs[2]).is_some());
    p.nekas("build out of reach", 0, Kmd::Bygg { sort: Sort::Byggmur, x: w.x + 30.0, z: w.y, rot: 0.0 }, "fel_plats"); p.nekas("build inside a wall", 0, Kmd::Bygg { sort: Sort::Byggmur, x: w.x + 0.3, z: w.y, rot: 0.0 }, "fel_plats");
    p.nekas("build a boss", 0, Kmd::Bygg { sort: Sort::Slaggfadern, x: w.x, z: w.y + 5.0, rot: 0.0 }, "finns_inte"); p.nekas("build at a place that is not a number", 0, Kmd::Bygg { sort: Sort::Byggmur, x: f32::NAN, z: w.y, rot: 0.0 }, "finns_inte"); p.nekas("build in the base of others", 2, Kmd::Bygg { sort: Sort::Byggmur, x: w.x, z: w.y + 5.0, rot: 0.0 }, "ingen_bas");
    let kl = p.rs[0].s.mer.klan;
    p.nekas("besiege a newly built base", 2, Kmd::Belagra(kl), "bas_skyddad");
    let id = mur(&p.rs[2]).map_or(0, |m| m.0); p.sla(2, id, 5.0, |_| false); p.krav("cheat: tear down the wall without a siege", mur(&p.rs[2]).is_some_and(|m| m.1 > 0.99));
    // Eight days later
    p.gor(0, Kmd::BasTimme(20)); p.starta("--starttid 1700000");
    p.nekas("besiege one's own base", 0, Kmd::Belagra(kl), "samma_folk");
    p.gor(2, Kmd::Belagra(kl)); p.kor(1.5); let bel = p.rs[0].s.vmer.baser.iter().find(|b| b.0 == kl).and_then(|b| b.3);
    p.krav("the siege is announced ahead for the defenders' hour", bel.is_some_and(|b| b.start > 1700000.0 + 20.0 * 3600.0 && (b.start / 3600.0) % 24.0 == 20.0)); let Some(b) = bel else { return p.slut() };
    p.nekas("two sieges at once", 3, Kmd::Belagra(kl), "redan_belagrad"); p.nekas("move the hour once the siege is announced", 0, Kmd::BasTimme(3), "belagrad");
    p.starta(&format!("--tempo 4 --starttid {}", b.start - 40.0)); let id = mur(&p.rs[2]).map_or(0, |m| m.0);
    p.sla(2, id, 5.0, |_| false); p.krav("cheat: begin before the hour", mur(&p.rs[2]).is_some_and(|m| m.1 > 0.99));
    p.kor(5.0); p.nekas("build during a siege", 0, Kmd::Bygg { sort: Sort::Byggmur, x: w.x, z: w.y + 7.0, rot: 0.0 }, "belagrad");
    p.sla(3, id, 5.0, |_| false); p.krav("cheat: a third clan takes its chance", mur(&p.rs[3]).is_some_and(|m| m.1 > 0.99));
    let ok = p.sla(2, id, 60.0, |r| !r[2].s.andra.values().any(|g| g.ser.id == id && g.r.hp > 0.0)); println!("      wall {:?} Cia {:?} hp {}", mur(&p.rs[2]), p.pos(2), p.rs[2].s.jag.hp); p.krav("the attacker can tear down the wall when the hour has come", ok);
    let st = p.rs[2].s.andra.values().find(|g| g.ser.sort == Sort::Hjartsten).map_or(0, |g| g.ser.id);
    let ok = p.sla(2, st, 90.0, |r| r[0].s.vmer.baser.iter().all(|b| b.0 != kl)); p.krav("when the heartstone falls the base falls", ok);
    p.gor(0, Kmd::KlanLamna); p.krav("leadership passes on when the leader leaves", p.rs[0].s.mer.klan == 0 && p.rs[1].s.mer.klan == kl); p.gor(0, Kmd::KlanGrunda("Nya glöden".into())); p.nekas("a sham clan besieges at once", 0, Kmd::Belagra(999), "ingen_bas");
    p.slut()
}
fn strid(port: u16) -> bool {
    // The Hearthbound and The Merefolk are hostile from the start, The Hearthbound and The Skeld Watch wary
    let y = vec2(455.0, 235.0); let f = by(0) + vec2(25.0, 25.0);
    let stark = |n: &str, folk, q| Figur { utr: Some((0, 2)), fron: 20, ..figur(n, folk, q, 400) };
    let mut p = Prov::ny("strid", port, &[figur("Alva", 0, y, 400), figur("Bo", 1, y + vec2(3.0, 0.0), 400), figur("Cia", 2, y + vec2(0.0, 3.0), 400), figur("Dan", 0, y + vec2(-3.0, 0.0), 400), stark("Ek", 1, y + vec2(4.0, 5.0)), figur("Fia", 1, f, 400), figur("Gry", 0, f + vec2(2.0, 0.0), 400)], "");
    assert_eq!(zon(0, p.pos(0)), Zon::Ytan);
    let hel = |p: &Prov, i: usize| p.rs[i].s.jag.hp >= p.rs[i].s.jag.maxhp - 0.5;
    p.sla(0, 4, 3.0, |_| false); p.krav("one people cannot hurt each other", hel(&p, 3));
    p.sla(0, 3, 3.0, |_| false); p.krav("wary peoples cannot hurt each other on the surface", hel(&p, 2));
    p.sla(5, 7, 3.0, |_| false); p.krav("nobody is hurt in a protected village", hel(&p, 6) && !p.rs[5].s.andra.get(&7).is_some_and(|g| g.ser.fientlig));
    let r = p.sla(0, 2, 12.0, |r| r[1].s.jag.hp < r[1].s.jag.maxhp * 0.8); p.krav("hostile peoples can fight on the surface", r && p.rs[0].s.andra[&2].ser.fientlig);
    // Someone much stronger hunts a beginner
    let hp = p.rs[0].s.jag.hp; p.sla(4, 1, 1.4, |r| r[0].s.jag.hp < hp - 0.5); let d = hp - p.rs[0].s.jag.hp; p.krav(&format!("protection softens blows against the weaker ({d:.1} damage)"), d > 0.0 && d < 14.0);
    let ok = p.sla(4, 1, 60.0, |r| r[4].s.mer.brott.markt_till > 0.0); p.krav("whoever hunts newcomers is marked before the whole world", ok && p.rs[5].sag("markt"));
    p.kor(0.5); let x = p.rs[2].s.andra.get(&5).is_some_and(|g| g.ser.fientlig); p.krav("the marked may be fought by all, the wary too", x);
    let fore: i64 = p.saldo(5, Sak::Bris); let summa = |p: &Prov| (1..=7).map(|i| p.saldo(i, Sak::Bris)).sum::<i64>(); let s0 = summa(&p);
    let ok = vanta(&mut p.rs, 90.0, |r| { for i in [2, 3, 1] { let q = r[i].s.jag.kropp.pos; if let Some(g) = r[i].s.andra.get(&5) { let d = g.r.pos - q; let v = vec2(d.x, d.z); r[i].hand = Some(Indata { yaw: v.x.atan2(v.y), dir: if v.length() > 1.6 { v.normalize() } else { Vec2::ZERO }, knappar: knapp::SLAG, ..Default::default() }); } } r[0].sag("markt_stoppad") || r[2].sag("markt_stoppad") });
    for r in &mut p.rs { r.hand = Some(Indata::default()); } p.kor(0.8);
    p.krav("whoever stops the marked is rewarded", ok); p.krav("the reward comes from the marked one's pocket: no new money", p.saldo(5, Sak::Bris) == fore - skottpengar(fore as u32) as i64 && summa(&p) == s0);
    p.kor(0.3); p.krav("the mark is atoned for", !p.rs[4].s.mer.brott.markt(p.rs[4].s.tid()));
    // Duell i en fredad by
    p.gor(5, Kmd::Duell("Gry".into())); p.gor(6, Kmd::DuellJa); p.krav("a duel needs a yes", p.rs[5].s.mer.duell == 7);
    let ok = p.sla(5, 7, 60.0, |r| r[5].sag("duell_vann")); p.kor(0.5); p.krav("the duel is settled without anybody losing anything", ok && p.har(6, Sak::Bris) == 400 && p.rs[6].s.mer.duell == 0);
    p.slut()
}
fn krig(port: u16) -> bool {
    let q = vindpelare(1); let v = |n: &str, f, q| Figur { utr: Some((0, 2)), fron: 60, ..figur(n, f, q, 100) };
    let mut p = Prov::ny("krig", port, &[v("Alva", 0, q + vec2(4.0, 0.0)), v("Bo", 2, q + vec2(-4.0, 0.0)), figur("Cia", 3, LA + vec2(9.0, 0.0), 100)], "--tempo 4");
    p.kor(4.0); p.krav("an even fight: nobody takes the pillar", p.rs[0].s.vmer.vindpelare[1].agare.is_none());
    let fore = p.rs[0].s.vmer.par;
    p.rs[1].hand = Some(Indata { dir: vec2(-1.0, 0.0), knappar: knapp::SPRING, ..Default::default() });
    p.kor(12.0); p.rs[1].hand = Some(Indata::default()); p.rs[0].hand = None; p.rs[0].h.mal = Mal::Hall(hojdpunkt(q), 8.0); // The pillar must be defended against The Hush too
    let ok = p.tills(110.0, |r| r[0].s.vmer.vindpelare[1].agare == Some(0)); println!("      Alva {:?} hp {} Bo {:?} pillar {:?}", p.pos(0), p.rs[0].s.jag.hp, p.pos(1), p.rs[0].s.vmer.vindpelare[1]); p.krav("whoever holds the place takes the pillar", ok && p.rs[2].s.vmer.vindpelare[1].agare == Some(0));
    p.krav("everybody is told", p.rs[2].sag("vindpelare_tagen")); p.krav("the conquest raises nobody's trust", (0..6).all(|i| p.rs[0].s.vmer.par[i] <= fore[i] + 0.5));
    p.gor(0, Kmd::GruppBjud("Bo".into())); p.gor(1, Kmd::GruppJa); p.krav("groups can mix peoples", p.rs[0].s.mer.grupp.len() == 2);
    p.nekas("enter a dungeon far from its gate", 2, Kmd::GaIn { fyll: 4 }, "ingen_ingang");
    p.slut()
}
fn karavan(port: u16) -> bool {
    let q = LA + vec2(6.0, 0.0); let d = (by(1) - LA).normalize(); let led = karna::hjarna::fard(LA, by(1)); let bakhall = led.iter().copied().find(|v| v.distance(LA) > 130.0).unwrap();
    let mut p = Prov::ny("karavan", port, &[figur("Alva", 0, q, 100), figur("Bo", 0, bakhall + d.perp() * 6.0, 100), figur("Cia", 1, bakhall + d.perp() * -6.0, 100), figur("Dan", 2, q, 10), figur("Eli", 1, by(1) + vec2(5.0, 0.0), 100), Figur { utr: Some((0, 2)), fron: 60, ..figur("Fia", 0, q + vec2(0.0, 4.0), 100) }], "--tempo 4");
    p.nekas("send a caravan without a stake", 3, Kmd::Karavan(0), "har_inte_rad"); p.nekas("send a caravan to where one stands", 4, Kmd::Karavan(1), "fel_plats"); p.nekas("send a caravan from the wilds", 1, Kmd::Karavan(2), "fel_plats");
    p.gor(0, Kmd::Karavan(1)); p.krav("the stake lies in the wagon", p.har(0, Sak::Bris) == 100 - KARAVAN_INSATS as i64); p.nekas("two caravans at once", 0, Kmd::Karavan(2), "har_vagn");
    let vag = |r: &Robot| r.s.andra.values().find(|g| g.ser.sort == Sort::Vagn && g.r.hp > 0.0).map(|g| (g.ser.id, g.r.hp));
    // The cart rolls only with an escort: Alva walks beside it
    p.kor(1.0); if let Some((v, _)) = vag(&p.rs[0]) { p.rs[0].hand = None; p.rs[0].h.mal = Mal::Folj(v); }
    let ok = p.tills(90.0, |r| vag(&r[2]).is_some_and(|v| r[2].s.andra[&v.0].r.pos.distance(r[2].s.jag.kropp.pos) < 18.0)); println!("      road {led:?} village {:?}", by(1)); println!("      Alva {:?} wagon {:?} Cia {:?}", p.pos(0), p.rs[0].s.andra.values().find(|g| g.ser.sort == Sort::Vagn).map(|g| (g.r.pos, g.r.hp)), p.pos(2)); p.krav("the caravan comes along the road", ok);
    let Some((v, hp)) = vag(&p.rs[2]) else { return p.slut() };
    p.sla(1, v, 1.2, |_| false); p.krav("cheat: rob one's own people", vag(&p.rs[1]).is_none_or(|x| x.1 >= hp - 0.01));
    let ok = p.sla(2, v, 60.0, |r| r[2].sag("karavan_ranade")); p.kor(0.5);
    p.krav("a hostile robber gets part of the load", ok && p.har(2, Sak::Bris) > 100); p.krav("robbery never creates money", p.har(0, Sak::Bris) + p.har(2, Sak::Bris) < 200);
    p.gor(4, Kmd::Karavan(0)); p.krav("a caravan from the home village", p.har(4, Sak::Bris) == 60);
    p.starta("--tempo 6"); let ok = p.tills(45.0, |r| r[4].sag("karavan_ater")); p.kor(0.4); p.krav("if the wagon is lost in a crash the owner gets the stake back, no more and no less", ok && p.har(4, Sak::Bris) == 100);
    p.gor(5, Kmd::Karavan(0)); p.kor(1.0); if let Some((v, _)) = vag(&p.rs[5]) { p.rs[5].hand = None; p.rs[5].h.mal = Mal::Folj(v); }
    let ok = p.tills(150.0, |r| r[5].sag("karavan_framme")); p.kor(0.4); println!("      Fia {:?} bris {}", p.pos(5), p.har(5, Sak::Bris)); p.krav("with an escort the caravan arrives and pays", ok && p.har(5, Sak::Bris) == 100 - KARAVAN_INSATS as i64 + karavan_varde((LA + vec2(6.0, 4.0)).distance(by(0))) as i64);
    p.slut()
}
fn chatt(port: u16) -> bool {
    let q = LA;
    let mut p = Prov::ny("chatt", port, &[figur("Alva", 0, kring(q, 0), 9), figur("Bo", 0, kring(q, 1), 9), figur("Cia", 1, kring(q, 2), 9), figur("Dan", 1, by(1) + vec2(6.0, 0.0), 9)], "");
    let fick = |p: &Prov, i: usize, t: &str| p.rs[i].mottaget.iter().any(|m| matches!(m, TillKlient::Chatt { text, .. } if text == t));
    let s = |k: Kanal, till: &str, t: &str| Kmd::Chatt { kanal: k, till: till.into(), text: t.into() };
    p.gor(0, s(Kanal::Nara, "", "nära")); p.krav("near: heard only close by", fick(&p, 2, "nära") && !fick(&p, 3, "nära"));
    p.gor(0, s(Kanal::Folk, "", "folk")); p.krav("people: heard only by one's own people", fick(&p, 1, "folk") && !fick(&p, 2, "folk"));
    p.gor(0, s(Kanal::Varlden, "", "alla")); p.krav("world: heard by everybody", (0..4).all(|i| fick(&p, i, "alla")));
    p.gor(0, s(Kanal::Viska, "Dan", "tyst")); p.krav("whisper: only the receiver", fick(&p, 3, "tyst") && !fick(&p, 1, "tyst"));
    p.gor(0, s(Kanal::Grupp, "", "ingen")); p.gor(0, s(Kanal::Klan, "", "ingen")); p.krav("group and clan are not heard outside", (1..4).all(|i| !fick(&p, i, "ingen")));
    p.kor(3.0); p.nekas("whisper to somebody who does not exist", 0, s(Kanal::Viska, "Nisse", "hej"), "ingen_sadan");
    p.gor(2, Kmd::Blockera("Alva".into())); p.gor(0, s(Kanal::Varlden, "", "blockad?")); p.gor(0, s(Kanal::Viska, "Cia", "viskblock")); p.krav("whoever is blocked is not heard", fick(&p, 1, "blockad?") && !fick(&p, 2, "blockad?") && !fick(&p, 2, "viskblock"));
    p.gor(2, Kmd::Blockera("Alva".into())); p.gor(0, s(Kanal::Varlden, "", "åter")); p.krav("the block can be lifted", fick(&p, 2, "åter"));
    let l = "x".repeat(5000); p.gor(0, s(Kanal::Varlden, "", &l)); p.krav("long and empty lines are stopped", !p.rs[1].mottaget.iter().any(|m| matches!(m, TillKlient::Chatt { text, .. } if text.chars().count() > 240 || text.trim().is_empty())));
    p.rs[1].mottaget.clear(); for i in 0..60 { p.rs[0].s.kmd(s(Kanal::Varlden, "", &format!("junk {i}"))); } p.kor(1.5); let n = p.rs[1].mottaget.iter().filter(|m| matches!(m, TillKlient::Chatt { .. })).count(); p.krav(&format!("whoever floods the chat is slowed ({n} of 60 lines)"), n < 20);
    p.gor(1, Kmd::Rapportera { namn: "Alva".into(), text: "junk".into() }); let n: i64 = rusqlite::Connection::open(&p.fil).unwrap().query_row("SELECT COUNT(*) FROM kv WHERE nyckel LIKE 'rapport:%'", [], |r| r.get(0)).unwrap(); p.krav("the report is kept with whoever runs the world", n == 1);
    p.slut()
}
/// Item H: clients that lie.
fn fusk(port: u16) -> bool {
    let q = vec2(455.0, 235.0);
    let mut p = Prov::ny("fusk", port, &[figur("Alva", 0, q, 100), figur("Bo", 1, q + vec2(12.0, 0.0), 100), figur("Vittne", 2, q + vec2(6.0, 6.0), 100)], "");
    let syns = |p: &Prov, i: u64| p.rs[2].s.andra.get(&i).map_or(Vec3::ZERO, |g| g.r.pos);
    // Fart: orimlig riktning
    for (namn, d) in [("direction 1e9", vec2(0.0, -1e9)), ("direction infinite", vec2(f32::INFINITY, 0.0)), ("direction not a number", vec2(f32::NAN, f32::NAN))] {
        let a = syns(&p, 1); p.rs[0].hand = Some(Indata { dir: d, knappar: knapp::SPRING, ..Default::default() }); p.kor(1.5); p.rs[0].hand = Some(Indata::default()); p.kor(0.4); let l = syns(&p, 1).distance(a);
        p.krav(&format!("{namn}: {l:.1} m in 1.9 s"), l < 1.9 * 8.8 * 1.25 && syns(&p, 1).is_finite());
    }
    // Send ten times more steps than time allows
    let a = syns(&p, 1); let t = std::time::Instant::now(); while t.elapsed().as_secs_f32() < 3.0 { for r in p.rs.iter_mut() { r.varv(); } p.rs[0].hand = Some(Indata { dir: vec2(0.0, 1.0), knappar: knapp::SPRING, ..Default::default() }); for _ in 0..9 { p.rs[0].varv(); } std::thread::sleep(std::time::Duration::from_millis(33)); }
    p.rs[0].hand = Some(Indata::default()); p.kor(1.0); let l = syns(&p, 1).distance(a); p.krav(&format!("ten times as many steps: {l:.1} m in 4 s"), l < 4.0 * 8.8 * 1.25);
    // Lie about where you are: the client's own position does not matter
    let a = syns(&p, 1); p.rs[0].s.jag.kropp.pos = vec3(0.0, 500.0, 0.0); p.kor(0.7); p.krav("claim to be somewhere else", syns(&p, 1).distance(a) < 1.0);
    // Damage: strike from 12 metres away and faster than the sword
    let h = p.rs[1].s.jag.hp; let d = syns(&p, 2) - syns(&p, 1); p.rs[0].hand = Some(Indata { yaw: d.x.atan2(d.z), knappar: knapp::SLAG, ..Default::default() }); p.kor(2.0); p.krav("strike somebody out of reach", p.rs[1].s.jag.hp >= h - 0.01);
    let m = p.rs[1].s.jag.maxhp; p.sla(0, 2, 12.0, |r| r[1].s.jag.hp < m - 1.0); let h = p.rs[1].s.jag.hp; let t = std::time::Instant::now();
    while t.elapsed().as_secs_f32() < 2.0 { let (a, b) = (p.pos(0), p.pos(1)); let d = b - a; for k in 0..10u16 { p.rs[0].hand = None; p.rs[0].ind = Indata { yaw: d.x.atan2(d.z), knappar: if k % 2 == 0 { knapp::SLAG } else { 0 }, dir: vec2(d.x, d.z).normalize_or_zero(), pitch: 0.0 }; let i = p.rs[0].ind; p.rs[0].s.las(); p.rs[0].s.steg(i); } p.rs[1].varv(); p.rs[2].varv(); std::thread::sleep(std::time::Duration::from_millis(33)); }
    p.rs[0].hand = Some(Indata::default()); let d = h - p.rs[1].s.jag.hp; p.krav(&format!("strike twenty times as fast: {d:.0} damage in 2 s"), d < 60.0);
    // Skapa saker
    let f = p.har(0, Sak::Bris); p.nekas("make money", 0, Kmd::Tillverka(Sak::Bris), "finns_inte"); p.nekas("make something invented", 0, Kmd::Tillverka(Sak(65535)), "finns_inte"); p.gor(0, Kmd::Ata(Sak::rustning(0, 0, 0))); p.gor(0, Kmd::ValjFolk(3)); p.krav("no item and no change of people went through", p.har(0, Sak::Bris) == f && p.rs[0].s.mer.folk == 0);
    p.gor(0, Kmd::GaUt); p.gor(0, Kmd::VaknaUpp); p.gor(0, Kmd::Framme); let a = syns(&p, 1); p.kor(0.5); p.krav("waking up and walking out does not work as travel", syns(&p, 1).distance(a) < 1.0 && a.distance(hojdpunkt(q)) < 80.0);
    // Log in as someone else, with junk and with a character file you wrote yourself
    let adr = format!("127.0.0.1:{port}"); let v = p.varld.clone();
    let prova = |p: &mut Prov, namn: &str, nyckel: &str, import: Option<Vec<u8>>| { let mut s = karna::session::Session::ny(&adr, namn, nyckel, v.clone()).unwrap(); if let Some(d) = import { s.importera(d); } for _ in 0..90 { s.las(); s.steg(Indata::default()); for r in &mut p.rs { r.varv(); } std::thread::sleep(std::time::Duration::from_millis(33)); if s.fas == Fas::Nekad || (s.fas == Fas::Inne && !s.mer.namn.is_empty()) { break; } } s };
    let s = prova(&mut p, "Bo", "gissad-nyckel", None); p.krav("log in as somebody else", s.fas == Fas::Nekad && s.nekad == "fel_nyckel");
    let rik = serde_json::json!({"version": 1, "bonus": 60000, "mer": JagMer { namn: "Rik".into(), folk: 1, valt: true, fron: 60000, saker: vec![(Sak::Bris, 4_000_000)], drakt: Some(Sak::rustning(0, 0, 2)), vapen: Some(Sak::rustning(0, 1, 2)), klan: 1, suckar: (0..60000).collect(), klarat: 0xffff, ..Default::default() }}).to_string().into_bytes();
    let s = prova(&mut p, "Rik", "hemlig-Rik", Some(rik.clone())); let tak = crate::innehall::suckar().len() as u16 + 60;
    let b = s.mer.saker.iter().filter(|x| x.0 == Sak::Bris).map(|x| x.1).sum::<u32>(); p.krav(&format!("an altered character file gives no goods ({b} bris, strength {})", s.mer.fron), s.fas == Fas::Inne && b < 100 && s.mer.drakt.is_none() && s.mer.klan == 0 && s.mer.fron < 200);
    p.krav(&format!("an altered character file, import on: strength {} of at most {tak}, no clan and nothing worn", s.mer.fron), s.fas == Fas::Inne && s.mer.drakt.is_none() && s.mer.klan == 0 && s.mer.fron <= tak);
    // A genuine file from one world brings its items (AGANDE.md, promise 5). Change a single number in it and nothing comes along
    p.gor(0, Kmd::Exportera); p.kor(1.0); let fil = p.rs[0].mottaget.iter().rev().find_map(|m| if let TillKlient::Karaktar(d) = m { Some(d.clone()) } else { None }).unwrap_or_default();
    let bris = |s: &karna::session::Session| s.mer.saker.iter().filter(|x| x.0 == Sak::Bris).map(|x| x.1).sum::<u32>(); let har = p.har(0, Sak::Bris) as u32;
    let s = prova(&mut p, "Akta", "hemlig-Akta", Some(fil.clone())); p.krav(&format!("a true character file brings its goods ({} of {har} bris)", bris(&s)), s.fas == Fas::Inne && har > 0 && bris(&s) == har);
    let mut x: serde_json::Value = serde_json::from_slice(&fil).unwrap_or_default(); x["bonus"] = 1.into(); let s = prova(&mut p, "Falsk", "hemlig-Falsk", Some(x.to_string().into_bytes())); p.krav(&format!("a single altered digit in a true file: {} bris", bris(&s)), s.fas == Fas::Inne && bris(&s) == 0 && s.mer.fron == 0);
    p.starta("--publik 127.0.0.1"); let s = prova(&mut p, "Rik2", "hemlig-Rik2", Some(rik)); p.krav("an altered character file is refused in an open world", s.fas == Fas::Nekad && s.nekad == "import_av");
    let sock = std::net::UdpSocket::bind("0.0.0.0:0").unwrap(); let mut sl = karna::brus::Slump(9); for i in 0..20_000 { let n = sl.n(1300); let b: Vec<u8> = (0..n).map(|_| sl.nasta() as u8).collect(); let _ = sock.send_to(&b, ("127.0.0.1", port + (i % 2) as u16)); if i % 400 == 0 { p.kor(0.034); } }
    p.kor(1.5); p.krav("20,000 junk packets disturb nobody", p.rs.iter().all(|r| r.s.fas == Fas::Inne && r.s.tyst_ms() < 600));
    // The internal port lets nobody in without a key
    if let Ok(mut c) = std::net::TcpStream::connect(("127.0.0.1", port)) { use std::io::{Read, Write}; let _ = c.write_all(&[0xff; 4096]); let _ = c.set_read_timeout(Some(std::time::Duration::from_secs(2))); let mut b = [0u8; 64]; let _ = c.read(&mut b); }
    p.kor(1.0); p.krav("junk on the inner port disturbs nobody", p.rs.iter().all(|r| r.s.fas == Fas::Inne && r.s.tyst_ms() < 600));
    p.slut()
}
/// Item C: a hundred thousand characters in the book, and the next person still gets in. Without --tak there is no limit.
/// Three clients in one world compare what they see, and time how long a step takes to reach a neighbour.
fn delat(port: u16) -> bool {
    let mut lives: Vec<_> = { let d = towns::people::district(0); d.town.buildings.iter().take(60).flat_map(|b| d.family(b, 0)).collect() };
    let q = vec2(455.0, 235.0);
    let mut p = Prov::ny("delat", port, &[Figur { utr: Some((0, 2)), fron: 40, ..figur("Alva", 0, q, 100) }, figur("Bo", 0, q + vec2(2.0, 0.0), 100), figur("Cia", 0, q + vec2(0.0, 2.0), 100)], "");
    let seen = |r: &[Robot], by: usize, i: usize| r[by].s.andra.get(&(i as u64 + 1)).map_or(Vec3::INFINITY, |g| g.r.pos);
    p.kor(1.0);
    let off = (0..9).filter(|k| k / 3 != k % 3).map(|k| seen(&p.rs, k / 3, k % 3).distance(p.pos(k % 3))).fold(0.0, f32::max);
    p.krav(&format!("all three see each other where they stand, {off:.2} m off at most"), off < 0.3);
    let t: Vec<f64> = p.rs.iter().map(|r| r.s.tid()).collect();
    let apart = lives.iter_mut().map(|l| { let a = l.at(t[0]).at.at; l.at(t[1]).at.at.distance(a).max(l.at(t[2]).at.at.distance(a)) }).fold(0.0, f32::max);
    p.krav(&format!("{} residents stand within {apart:.2} m of the same spot for all three", lives.len()), lives.len() > 100 && apart < 0.3);
    // The view ends about 110 m out and differs by where each one stands. Creatures keep moving between packets.
    let wild = |p: &Prov, i: usize, reach: f32| p.rs[i].s.andra.values().filter(|g| g.ser.id > 3 && g.r.pos.distance(p.pos(i)) < reach).map(|g| (g.ser.id, (g.ser.sort, g.r.pos, g.r.hp))).collect::<std::collections::HashMap<_, _>>();
    let (mut near, mut same) = (0, 0);
    for (i, k) in [(0, 1), (1, 2), (2, 0)] { let all = wild(&p, k, f32::MAX); for (id, x) in wild(&p, i, 100.0) { near += 1; same += all.get(&id).is_some_and(|y| x.0 == y.0 && x.1.distance(y.1) < 1.0 && x.2 == y.2) as usize; } }
    p.krav(&format!("{same} of {near} creatures are the same kind, place and health for a neighbour"), near > 9 && same == near);
    // One traveller at a time jumps. Count from the key press until each neighbour sees the feet leave the ground.
    for r in &mut p.rs { r.s.skicka_var = 1; } // As the game client sends
    for (ms, loss) in [(0, 0.0), (100, 0.02)] {
        if ms > 0 { for r in &mut p.rs { r.s.daligt_nat(ms / 2, loss); } p.kor(2.0); }
        let mut lag = vec![];
        for i in (0..3).cycle().take(36) {
            let ground: Vec<f32> = (0..3).map(|k| seen(&p.rs, k, i).y).collect(); let mut when = [0.0; 3]; let t = std::time::Instant::now();
            p.rs[i].hand = Some(Indata { knappar: knapp::HOPP, ..Default::default() });
            p.tills(0.6, |r| { let now = t.elapsed().as_secs_f32() * 1000.0; if now > 150.0 { r[i].hand = Some(Indata::default()); } for k in 0..3 { if k != i && when[k] == 0.0 && seen(r, k, i).y > ground[k] + 0.05 { when[k] = now; } } false });
            lag.extend((0..3).filter(|k| *k != i).map(|k| if when[k] > 0.0 { when[k] } else { f32::INFINITY }));
        }
        lag.sort_by(f32::total_cmp); let at = |f: usize| lag[lag.len() * f / 100];
        p.krav(&format!("a jump reaches a neighbour in {:.0} ms, 95 of 100 within {:.0} ms ({ms} ms round trip, {:.0} % loss, {} samples)", at(50), at(95), loss * 100.0, lag.len()), at(95) < ms as f32 + 250.0);
    }
    // Leave and return: the neighbour sees both, and everything carried is still there.
    p.kor(1.5); let (bag, hp) = (p.rs[2].s.mer.saker.clone(), p.rs[2].s.jag.hp); let at = p.pos(2); drop(p.rs.pop());
    let t = std::time::Instant::now(); let gone = p.tills(40.0, |r| !r[1].s.andra.contains_key(&3)); p.krav(&format!("a lost client disappears for the others after {:.0} s", t.elapsed().as_secs_f32()), gone);
    let mut r = Robot::ny(&format!("127.0.0.1:{port}"), "Cia", p.varld.clone(), 1); r.hand = Some(Indata::default()); p.rs.push(r);
    let back = p.tills(10.0, |r| r[2].s.fas == Fas::Inne && r[1].s.andra.contains_key(&3)); p.kor(0.5);
    p.krav("the traveller returns to the same place, health and bag, and is seen again", back && p.pos(2).distance(at) < 0.5 && p.rs[2].s.jag.hp >= hp - 0.1 && p.rs[2].s.mer.saker == bag);
    // Combat: one strikes, the others see the same wound.
    let target = p.rs[0].s.andra.values().filter(|g| g.ser.sort == Sort::Ragbock).min_by(|x, y| x.r.pos.distance(p.pos(0)).total_cmp(&y.r.pos.distance(p.pos(0)))).map_or(0, |g| g.ser.id);
    let hit = p.sla(0, target, 40.0, |r| r[0].s.andra.get(&target).is_some_and(|g| g.r.hp < 0.95)); p.kor(0.3);
    let hp: Vec<Option<f32>> = p.rs.iter().map(|r| r.s.andra.get(&target).map(|g| g.r.hp).filter(|h| *h > 0.0)).collect();
    p.krav(&format!("one strike leaves the same wound for all three ({hp:?})"), hit && hp.iter().all(|h| *h == hp[0]));
    p.slut()
}
fn tak(port: u16) -> bool {
    let fil = provfil("tak"); let v: Vec<Figur> = (0..100_000).map(|i| figur(&format!("Nr{i}"), (i % 4) as u8, LA, 1)).collect(); forbered(&fil, &v); drop(v);
    let mut p = Prov { tempo: 1, rs: vec![], fil, port, s: None, fel: 0, antal: 0, varld: Rc::new(Varld::ny()), namn: ["Nr0", "Nr50000", "Nr99999"].map(String::from).to_vec() };
    p.starta(""); let id = p.rs[2].s.id; p.krav(&format!("player number {id} gets in"), id == 100_000);
    let a = format!("127.0.0.1:{port}"); let v = p.varld.clone(); let mut r = Robot::ny(&a, "Allra nyast", v, 1); r.hand = Some(Indata::default()); p.rs.push(r);
    let ok = p.tills(5.0, |r| r[3].s.fas == Fas::Inne); let id = p.rs[3].s.id; p.krav(&format!("a new character gets number {id}"), ok && id == 100_001);
    p.slut()
}
/// Keeps a battle or a clan base going so that it can be photographed from the client.
pub fn scen(del: &str, port: u16, sek: f32) -> bool {
    let fil = provfil("scen"); let bas = del == "bas"; let q = basplats(3);
    let platser: Vec<(Sort, Vec2, f32)> = { let mut v = vec![]; for k in 0..20 { let a = k as f32 * std::f32::consts::TAU / 20.0; let s = if k == 4 { Sort::Byggport } else if k % 5 == 1 { Sort::Byggtorn } else { Sort::Byggmur }; v.push((s, vec2(a.cos(), a.sin()) * 11.5, std::f32::consts::FRAC_PI_2 + a)); } v.push((Sort::Byggsmedja, vec2(-5.0, 4.0), 0.6)); v };
    let mut fig: Vec<Figur> = if bas { (0..10).map(|i| Figur { utr: Some((i as u8 % 4, i as u8 % 3)), ..figur(["Alva", "Bo", "Cia", "Dan", "Ek", "Fia", "Gry", "Hav", "Ida", "Jon"][i], 0, if i == 0 { q } else { kring(q, i) }, 900) }).collect() } else { lastfigurer(130, 130) };
    fig.push(Figur { utr: Some((0, 2)), fron: 60, ..figur("Kamera", 0, if bas { q + vec2(16.0, 16.0) } else { vindpelare(0) + vec2(48.0, 0.0) }, 10) });
    forbered(&fil, &fig);
    let _s = starta(&sv(&format!("varld --port {port} --fil {fil} --med-foralder --starttid 1000000")));
    let a = format!("127.0.0.1:{port}"); let v = Rc::new(Varld::ny());
    let mut rs: Vec<Robot> = fig[..fig.len() - 1].iter().enumerate().map(|(i, f)| { let mut r = Robot::ny(&a, &f.namn, v.clone(), (i / 4 % 4) as u8); if bas { r.hand = Some(Indata::default()); } else { r.h.mal = Mal::Hall(hojdpunkt(vindpelare(0)), 14.0); } r }).collect();
    vanta(&mut rs, 10.0, |r| r.iter().all(|r| r.s.fas == Fas::Inne && r.s.mer.valt)); vanta(&mut rs, 0.5, |_| false);
    if bas {
        rs[0].s.kmd(Kmd::KlanGrunda("Glöden".into())); vanta(&mut rs, 0.5, |_| false); rs[0].s.kmd(Kmd::BasGrunda); vanta(&mut rs, 0.5, |_| false);
        for i in 1..10 { let n = fig[i].namn.clone(); rs[0].s.kmd(Kmd::KlanBjud(n)); vanta(&mut rs, 0.3, |_| false); rs[i].s.kmd(Kmd::KlanJa); vanta(&mut rs, 0.3, |_| false); }
        for (s, d, rot) in &platser { let w = q + *d; let i = (0..10).min_by_key(|&i| (vec2(rs[i].s.jag.kropp.pos.x, rs[i].s.jag.kropp.pos.z).distance(w) * 100.0) as i32).unwrap(); rs[i].s.kmd(Kmd::Bygg { sort: *s, x: w.x, z: w.y, rot: *rot }); vanta(&mut rs, 0.15, |_| false); }
        for i in 1..10 { let a = i as f32 * 0.7; rs[i].hand = Some(Indata { yaw: a, dir: vec2(a.sin(), a.cos()) * 0.5, ..Default::default() }); } vanta(&mut rs, 1.2, |_| false); for r in &mut rs { r.hand.as_mut().unwrap().dir = Vec2::ZERO; }
    }
    println!("READY place {:?} buildings {}", if bas { q } else { vindpelare(0) }, rs[0].s.andra.values().filter(|g| g.ser.sort.bygge()).count()); use std::io::Write; let _ = std::io::stdout().flush();
    vanta(&mut rs, sek, |_| false); true
}
pub fn kor(del: &str, port: u16) -> bool {
    println!("{del}:");
    match del { "tak" => tak(port), "handel" => handel(port), "klan" => klan(port), "strid" => strid(port), "krig" => krig(port), "karavan" => karavan(port), "chatt" => chatt(port), "fusk" => fusk(port), "delat" => delat(port), _ => false }
}
