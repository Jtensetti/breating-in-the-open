//! Who can harm whom, how much, and which sources a tool reaches.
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

/// One side in a fight between people or peoples.
#[derive(Clone, Copy, Debug, PartialEq, serde::Serialize, serde::Deserialize)]
pub struct Part { pub folk: u8, pub grupp: u32, pub klan: u32, pub styrka: f32, pub markt: bool, pub duell: u64, pub id: u64 }

/// May a harm b? The same answer whatever the weapon, element or mount.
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
/// How much weaker the opponent may be before damage is scaled down.
pub const SKYDD_GRANS: f32 = 4.0;
/// Damage between players. A beginner is never one hit from death.
pub fn pvp_faktor(a: &Part, b: &Part) -> f32 {
    let over = a.styrka - b.styrka - SKYDD_GRANS;
    0.55 * if over > 0.0 && !b.markt { (1.0 - over * 0.12).max(0.2) } else { 1.0 }
}
/// Is this hunting beginners?
pub fn ar_overgrepp(a: &Part, b: &Part, z: Zon) -> bool { !b.markt && z == Zon::Ytan && a.styrka - b.styrka > SKYDD_GRANS }

const HANDRADIE: f32 = 0.065;

/// Check in short steps so that even a thin gate stops a hand.
/// The target may lie exactly on a surface, such as a piece of ice.
pub fn inom_rackhall(o: &Omgivning, a: Vec3, b: Vec3) -> bool {
    forsta_stopp(o, a, b).is_none()
}

/// An obstacle that stops the throw may itself be flammable.
pub fn forsta_stopp(o: &Omgivning, a: Vec3, b: Vec3) -> Option<Vec3> {
    let n = (a.distance(b) / 0.12).ceil().max(1.) as i32;
    let mut hinder = vec![];
    for i in 1..=n {
        let q = a.lerp(b, i as f32 / n as f32);
        if q.y < o.mark(q) { return Some(q); }
        o.hinder(q, HANDRADIE, &mut hinder);
        if hinder.iter().any(|h| q.y > h.y0 && q.y < h.y1) { return Some(q); }
    }
    None
}

/// The player's hand and the companion's must both reach a real source.
/// A coordinate means that a small store on the ground is to be used up.
pub fn hamta_material(o: &Omgivning, p: Vec3, sikte: Vec3) -> Option<(El, Option<(i32, i32)>)> {
    let hand = p + Vec3::Y;
    let mut fast: Option<(f32, El)> = None;
    let mut prova = |q: Vec3, el: El, radie: f32| {
        let d = q.distance(p);
        if d > 1.65 + radie || fast.is_some_and(|f| d >= f.0) { return; }
        // The crystal's collision surface is upright. Measure to the surface in the ground plane
        // so that the hand touches the crystal on a slope too.
        let mot = (p - q).with_y(0.);
        let yta = if el == El::Kold { radie + HANDRADIE + 0.001 } else { radie };
        let kant = q + Vec3::Y * 0.7 + mot.normalize_or_zero() * yta.min(mot.length());
        if inom_rackhall(o, hand, kant) { fast = Some((d, el)); }
    };
    match o.rum {
        crate::instans::Rum::Varld => {
            for [water, ice, _] in *crate::uppdrag::worksites() {
                prova(water, El::Vatten, 0.7);
                prova(ice, El::Kold, 0.6);
            }
            o.varld.objekt_nara(p, 3., |b| {
            if (o.borta)(b.id) { return; }
            match b.sort {
                Objekt::Lager => prova(b.pos, El::Eld, 0.75),
                Objekt::Askvaxt => prova(b.pos, El::Blixt, 0.5),
                Objekt::Kristall => prova(b.pos, El::Kold, 0.8 * b.s),
                _ => {}
            }
        });
        }
        crate::instans::Rum::Instans(i) => for (el, q) in i.kallor() { prova(q, el, 0.75) },
    }
    // Point the hand down at a ground field to choose it over
    // a campfire or storm plant that happens to stand behind you.
    let ner = sikte.y < -0.3;
    if !ner && let Some((_, el)) = fast { return Some((el, None)); }
    let fram = Vec3::new(sikte.x, 0., sikte.z).normalize_or_zero();
    let avstand = if ner {
        let d = ((1. - sikte.y * sikte.y).max(0.).sqrt() / -sikte.y).min(1.5);
        [d, 0.75, 0.]
    } else { [0., 0.75, 1.5] };
    for d in avstand {
        let q = p + fram * d;
        let y = o.mark(q).max(o.vatten(q));
        if (p.y - y).abs() > 1.35 { continue; }
        let r = ((q.x / RUTA).floor() as i32, (q.z / RUTA).floor() as i32);
        let f = (o.falt)(r.0, r.1);
        // A quenched vent cannot supply fresh embers while the crust holds.
        if matches!(f, Some(crate::kemi::Falt::Kol | crate::kemi::Falt::Anga))
            && o.marktyp(q) == crate::kemi::Mark::Lava { continue; }
        let rest = f.and_then(falt_material);
        let Some(el) = rest.or_else(|| o.marktyp(q).material()) else { continue };
        if inom_rackhall(o, hand, q.with_y(y + 0.1)) { return Some((el, rest.map(|_| r))); }
    }
    fast.map(|(_, el)| (el, None))
}

/// The body's limits right now, with or without a mount. The same answer in client and server.
pub fn fysik(j: &crate::proto::JagLage) -> crate::kropp::Fysik {
    use crate::kropp::*;
    let bas = Fysik { maxork: j.maxork, i_strid: j.strid, orkfaktor: j.orkfaktor, ..MANNISKA };
    match j.rider.and_then(|s| s.def().rid.map(|r| (s.def(), r))) {
        Some((d, r)) => {
            // The first ride starts at a steady trot. Urging an unsettled
            // animal into a gallop can still spoil the catch.
            let ga = if j.tamjer > 0. { r.first_trot() } else { r.ga };
            Fysik { r: d.r.clamp(0.6, 2.4), h: d.h, ga, spring: r.spring, hopp: r.hopp, simmar: r.simmar, glider: r.glider, klattrar: false, rider: true, ..bas }
        }
        None => bas,
    }
}
/// Those creatures that are in the way: gates, vines and buildings.
pub fn hinder_av(s: Sort, p: Vec3, yaw: f32) -> Option<Hinder> {
    let d = s.def();
    let l = |hx: f32, hz: f32, k: bool| Some(Hinder { klattra: k, ..Hinder::lada(p.x, p.z, hx, hz, yaw, p.y - 2.0, p.y + d.h) });
    match s { Sort::Dorr => l(1.5, 1.5, false), Sort::Ranka => l(1.5, 0.8, false), Sort::Byggmur | Sort::Byggport => l(2.0, 0.5, true), Sort::Byggtorn | Sort::Byggsmedja => l(d.r * 0.8, d.r * 0.8, true), Sort::Hjartsten => l(0.9, 0.9, false), _ => None }
}
/// Free embers give light when the tongs are held in the hand.
pub fn ljus(o: &Omgivning, p: Vec3, bar_eld: bool) -> bool {
    if bar_eld { return true; }
    let (cx, cz) = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
    if (-3..=3).any(|i| (-3..=3).any(|j| (o.falt)(cx + i, cz + j) == Some(Falt::Eld))) { return true; }
    match o.rum {
        crate::instans::Rum::Instans(i) => i.kallor().any(|k| k.1.distance(p) < 11.0),
        crate::instans::Rum::Varld => { let mut l = false; o.varld.objekt_nara(p, 13.0, |b| if matches!(b.sort, Objekt::Lager | Objekt::Glodlok | Objekt::Kristall) && b.pos.distance(p) < 13.0 { l = true; }); l }
    }
}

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
        // The strongest cannot kill a new player in one blow, not even with a shatter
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
