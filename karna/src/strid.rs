//! Vem får skada vem, hur mycket, och var luften i lungorna kommer ifrån.
use crate::data::*;
use crate::kemi::*;
use crate::kropp::Omgivning;
use crate::samhalle::{Relation, par, relation};
use crate::varld::*;
use glam::{Vec2, Vec3, vec2};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Zon { Fred, Ytan, Krig, Under, Instans }
pub const LA_FRED: f32 = 130.0;
pub fn zon(rum: u32, p: Vec3) -> Zon {
    if rum != 0 { return Zon::Instans; }
    if tryckficka(p) { return Zon::Fred; }
    if ar_under(p.y) { return Zon::Under; }
    let q = vec2(p.x, p.z);
    if p.y > 125.0 || q.distance(LA) < LA_FRED || (0..4).any(|i| q.distance(by(i)) < BY_FRED) { return Zon::Fred; }
    if q.length() < KRIG_R { Zon::Krig } else { Zon::Ytan }
}

/// En part i en strid mellan människor eller folk.
#[derive(Clone, Copy, Debug, PartialEq, serde::Serialize, serde::Deserialize)]
pub struct Part { pub folk: u8, pub grupp: u32, pub klan: u32, pub styrka: f32, pub markt: bool, pub duell: u64, pub id: u64 }

/// Får a skada b? Samma svar oavsett vapen, element eller riddjur.
pub fn far_skada(a: &Part, b: &Part, z: Zon, relationer: &[f32; 6]) -> bool {
    if a.id == b.id { return false; }
    if a.duell == b.id && b.duell == a.id { return z != Zon::Fred || a.duell != 0; }
    if z == Zon::Fred || z == Zon::Instans { return false; }
    if (a.grupp != 0 && a.grupp == b.grupp) || (a.klan != 0 && a.klan == b.klan) { return false; }
    if b.markt || a.markt { return true; }
    if a.folk == b.folk { return false; }
    let r = relation(relationer[par(a.folk, b.folk)]);
    match z { Zon::Under => r != Relation::Allierade, Zon::Krig => r != Relation::Allierade, _ => r == Relation::Fientliga }
}
/// Hur mycket svagare motståndaren får vara innan skadan skalas ner.
pub const SKYDD_GRANS: f32 = 4.0;
/// Skada mellan spelare. Nybörjare är aldrig en träff från döden.
pub fn pvp_faktor(a: &Part, b: &Part) -> f32 {
    let over = a.styrka - b.styrka - SKYDD_GRANS;
    0.55 * if over > 0.0 && !b.markt { (1.0 - over * 0.12).max(0.2) } else { 1.0 }
}
/// Är detta att jaga nybörjare?
pub fn ar_overgrepp(a: &Part, b: &Part, z: Zon) -> bool { !b.markt && z == Zon::Ytan && a.styrka - b.styrka > SKYDD_GRANS }

/// Vad lungorna får tag i där du står. Klienten visar samma svar innan du trycker.
pub fn andas_in(o: &Omgivning, p: Vec3, sikte: Vec3, brinnande_nara: bool) -> Option<(El, Option<(i32, i32)>)> {
    if brinnande_nara { return Some((El::Eld, None)); }
    let mut fast: Option<(f32, El)> = None;
    let mut prova = |q: Vec3, el: El, r: f32| { let d = q.distance(p); if d < r && fast.is_none_or(|f| d < f.0) { fast = Some((d, el)); } };
    match o.rum {
        crate::instans::Rum::Varld => o.varld.objekt_nara(p, 4.5, |b| match b.sort { Objekt::Lager => prova(b.pos, El::Eld, 4.2), Objekt::Askvaxt => prova(b.pos, El::Blixt, 3.8), Objekt::Kristall => prova(b.pos, El::Kold, 3.4), _ => {} }),
        crate::instans::Rum::Instans(i) => for (el, q) in i.kallor() { prova(q, el, 4.2) },
    }
    if let Some((_, el)) = fast { return Some((el, None)); }
    let fram = vec2(sikte.x, sikte.z).normalize_or_zero();
    for d in [0.0, 1.6, 3.0] {
        let q = vec2(p.x, p.z) + fram * d;
        let r = ((q.x / RUTA).floor() as i32, (q.y / RUTA).floor() as i32);
        if let Some(el) = (o.falt)(r.0, r.1).and_then(falt_andetag) { return Some((el, Some(r))); }
        let q3 = Vec3::new(q.x, p.y, q.y);
        if o.mark(q3) > p.y + 2.0 { break; }
        if p.y - o.mark(p).max(o.vatten(p)) < 4.0 && let Some(el) = o.marktyp(q3).andetag() { return Some((el, None)); }
    }
    None
}

/// Kroppens gränser just nu, med eller utan riddjur. Samma svar i klient och server.
pub fn fysik(j: &crate::proto::JagLage) -> crate::kropp::Fysik {
    use crate::kropp::*;
    let bas = Fysik { maxork: j.maxork, i_strid: j.strid, orkfaktor: j.orkfaktor, ..MANNISKA };
    match j.rider.and_then(|s| s.def().rid.map(|r| (s.def(), r))) {
        Some((d, r)) => Fysik { r: d.r.max(0.6).min(2.4), h: d.h, ga: r.ga, spring: r.spring, hopp: r.hopp, simmar: r.simmar, glider: r.glider, klattrar: false, rider: true, ..bas },
        None => bas,
    }
}
/// Det av varelserna som är i vägen: portar, rankor och byggen.
pub fn hinder_av(s: Sort, p: Vec3, yaw: f32) -> Option<Hinder> {
    let d = s.def();
    let l = |hx: f32, hz: f32, k: bool| Some(Hinder { klattra: k, ..Hinder::lada(p.x, p.z, hx, hz, yaw, p.y - 2.0, p.y + d.h) });
    match s { Sort::Dorr => l(1.5, 1.5, false), Sort::Ranka => l(1.5, 0.8, false), Sort::Byggmur | Sort::Byggport => l(2.0, 0.5, true), Sort::Byggtorn | Sort::Byggsmedja => l(d.r * 0.8, d.r * 0.8, true), Sort::Hjartsten => l(0.9, 0.9, false), _ => None }
}
/// Hur väl lungorna räcker till: mörker eller tryck.
pub fn ljus(o: &Omgivning, p: Vec3, bar_eld: bool) -> bool {
    if bar_eld { return true; }
    let (cx, cz) = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
    if (-3..=3).any(|i| (-3..=3).any(|j| (o.falt)(cx + i, cz + j) == Some(Falt::Eld))) { return true; }
    match o.rum {
        crate::instans::Rum::Instans(i) => i.kallor().any(|k| k.1.distance(p) < 11.0),
        crate::instans::Rum::Varld => { let mut l = false; o.varld.objekt_nara(p, 13.0, |b| if matches!(b.sort, Objekt::Lager | Objekt::Glodlok | Objekt::Kristall) && b.pos.distance(p) < 13.0 { l = true; }); l }
    }
}

// Andningens kostnader. En gemensam mätare, Anden.
pub const PUFF: f32 = 20.0;
pub const PUST: f32 = 11.0;
pub const ANDLADD: f32 = 17.0;
pub const PUFFAR: u8 = 3;
pub const PUFF_FART: f32 = 24.0;
pub const PUFF_TID: f32 = 0.75;
pub const SLAGTID: [f32; 3] = [0.4, 0.4, 0.75];
pub const SLAGSKADA: [f32; 3] = [11.0, 11.0, 22.0];
pub const MATTID: f32 = 3.0;
pub const MATT: f32 = 30.0;

pub fn i_form(f: Form, fran: Vec3, yaw: f32, mal: Vec3, r: f32) -> bool {
    let d = vec2(mal.x - fran.x, mal.z - fran.z);
    let l = d.length() - r;
    let hoger = (mal.y - fran.y).abs();
    match f {
        Form::Kon { r: rr, halv } => l < rr && hoger < 3.5 && (l < 0.3 || d.normalize_or_zero().dot(Vec2::new(yaw.sin(), yaw.cos())) > halv.cos()),
        Form::Cirkel { r: rr } => l < rr && hoger < 4.0,
        Form::Ring { r: rr } => l < rr && hoger < 0.7,
        Form::Skott { .. } | Form::Strale { .. } => false,
    }
}

#[cfg(test)]
mod test {
    use super::*;
    fn p(id: u64, folk: u8, styrka: f32) -> Part { Part { folk, grupp: 0, klan: 0, styrka, markt: false, duell: 0, id } }
    const FI: [f32; 6] = [10.0; 6];
    const VA: [f32; 6] = [45.0; 6];
    const AL: [f32; 6] = [80.0; 6];
    #[test]
    fn vem_far_skada_vem() {
        let (a, b, c) = (p(1, 0, 1.0), p(2, 1, 1.0), p(3, 0, 1.0));
        for z in [Zon::Fred, Zon::Ytan, Zon::Krig, Zon::Under, Zon::Instans] { assert!(!far_skada(&a, &c, z, &FI), "aldrig det egna folket: {z:?}"); }
        assert!(far_skada(&a, &b, Zon::Ytan, &FI) && !far_skada(&a, &b, Zon::Ytan, &VA) && !far_skada(&a, &b, Zon::Krig, &AL));
        assert!(far_skada(&a, &b, Zon::Krig, &VA) && far_skada(&a, &b, Zon::Under, &VA));
        assert!(!far_skada(&a, &b, Zon::Fred, &FI));
        let g = |x: Part| Part { grupp: 9, ..x };
        assert!(!far_skada(&g(a), &g(b), Zon::Under, &FI), "aldrig den egna gruppen");
        let (d1, d2) = (Part { duell: 3, ..a }, Part { duell: 1, ..c });
        assert!(far_skada(&d1, &d2, Zon::Ytan, &AL) && !far_skada(&d1, &c, Zon::Ytan, &AL), "duell kräver båda");
    }
    #[test]
    fn nyborjarskydd() {
        let (vet, ny, jamn) = (p(1, 0, 10.0), p(2, 1, 0.0), p(3, 1, 9.0));
        assert!(pvp_faktor(&vet, &ny) < pvp_faktor(&vet, &jamn) * 0.5);
        assert!(ar_overgrepp(&vet, &ny, Zon::Ytan) && !ar_overgrepp(&vet, &jamn, Zon::Ytan) && !ar_overgrepp(&ny, &vet, Zon::Ytan));
        assert!(!ar_overgrepp(&vet, &Part { markt: true, ..ny }, Zon::Ytan), "att stoppa en märkt är inget övergrepp");
        // Den starkaste kan inte döda en ny spelare i ett slag, inte ens med kross
        let s = egenskaper(Some(Sak::rustning(0, 0, 2)), Some(Sak::rustning(0, 1, 2))).skada;
        assert!(22.0 * s * 2.5 * 1.15 * pvp_faktor(&vet, &ny) < 50.0);
    }
    #[test]
    fn himlen_ar_trygg_och_underlandet_farligt() {
        assert_eq!(zon(0, START), Zon::Fred);
        assert_eq!(zon(0, Vec3::new(0.0, UNDER, 0.0)), Zon::Under);
        assert_eq!(zon(0, Vec3::new(200.0, 12.0, 0.0)), Zon::Krig);
        assert_eq!(zon(3, Vec3::ZERO), Zon::Instans);
        assert_eq!(zon(0, Vec3::new(by(1).x, 10.0, by(1).y)), Zon::Fred);
    }
    #[test]
    fn ringen_gar_att_hoppa_over() {
        assert!(i_form(Form::Ring { r: 10.0 }, Vec3::ZERO, 0.0, Vec3::new(5.0, 0.0, 0.0), 0.4));
        assert!(!i_form(Form::Ring { r: 10.0 }, Vec3::ZERO, 0.0, Vec3::new(5.0, 1.2, 0.0), 0.4));
    }
}
