//! Game rules through the same step as the local game and the live world.
use crate::ipc::Beroring;
use crate::sim::{Puff, Sim, Sp, Varelse, faltlager};
use crate::strand::Backplats;
use karna::back::{ARM, AXEL, Grepp, LINA, Strand};
use karna::data::Sort;
use karna::kemi::{El, Falt, Mark};
use karna::kropp::{Lage, knapp};
use karna::proto::{JagMer, TillKlient};
use karna::strid::{Zon, zon};
use karna::varld::*;
use karna::{DT, Vec2, Vec3, vec3};

fn spelare(p: Vec3, valt: bool) -> Varelse {
    let mut e = Varelse::ny(7, Sort::Spelare, 0, p);
    let mer = JagMer { namn: "Aster".into(), valt, ..Default::default() };
    e.sp = Some(Box::new(Sp::ny(mer, 1, 1, 7)));
    e.nystat(0.);
    e.hp = e.maxhp;
    e
}
fn hall(s: &mut Sim, knappar: u16, steg: usize) {
    s.v[0].ind.knappar = knappar;
    for _ in 0..steg { s.steg(); }
}

#[test]
fn stationerna_stammer_med_terrangen_och_e_ar_en_handling() {
    for (by, mal, nyckel) in hissar().into_iter().chain(regional_lifts().iter().map(|lift| (lift.top, lift.bottom, "g_regional_down"))) {
        let mut s = Sim::ny(1);
        if let Some((slot,_))=passages::crossing(by) {
            for i in 0..4 {s.saml.vack(i);}
            s.saml.release(s.saml.cykel,slot);
        }
        assert!(hiss(by + Vec3::Y * 4.).is_none());
        assert_eq!(hiss(by), Some((nyckel, mal)));
        for p in [by, mal] {
            let y = s.med(0, p, |o| o.mark(p));
            assert!((y - p.y).abs() < 0.02, "{p:?} / {y}");
        }
        // A new player can always ride up, but cannot travel to the deep
        // before choosing a people of their own.
        s.lagg_till(spelare(by, false));
        hall(&mut s, knapp::ANVAND, 12);
        if ar_under(mal.y) {
            assert!(s.v[0].k.pos.distance(by) < 0.05);
            assert!(s.spara_nu.is_empty());
            assert!(matches!(s.till.last(), Some((7, TillKlient::Sag { nyckel, .. })) if nyckel == "g_valj_folk"));
            s.v[0].sp.as_mut().unwrap().mer.valt = true;
            s.v[0].nystat(s.tid);
            hall(&mut s, 0, 1);
            hall(&mut s, knapp::ANVAND, 12);
        }
        assert!(s.v[0].k.pos.distance(mal) < 0.05, "{:?} / {:?}", s.v[0].k.pos, mal);
        assert_eq!(s.v[0].sp.as_ref().unwrap().utepos, s.v[0].k.pos);
        assert_eq!(std::mem::take(&mut s.spara_nu), vec![7]);
        hall(&mut s, 0, 1);
        hall(&mut s, knapp::ANVAND, 15);
        assert!(s.v[0].k.pos.distance(by) < 0.05);
        assert_eq!(s.v[0].k.lage, Lage::Mark);
        assert_eq!(s.spara_nu, vec![7]);
    }
}

#[test]
fn tryck_laker_inte_och_dod_ger_ingen_genvag() {
    let mut s = Sim::ny(1);
    let hem = hissar()[1].1;
    let p = hem - Vec3::Z * (FICKA_R + 1.);
    assert_eq!(zon(0, hem), Zon::Fred);
    assert_eq!(zon(0, p), Zon::Under);
    assert_eq!(maxliv(0, p, 100.), 80.);
    assert_eq!(maxliv(0, p - Vec3::Y * 15., 100.), 60.);
    assert_eq!(maxliv(0, p - Vec3::Y * 55., 100.), 40.);
    assert_eq!(maxliv(1, p, 100.), 100.);
    s.lagg_till(spelare(p, true));
    let hp = s.v[0].hp;
    s.v[0].k.pos = hem;
    hall(&mut s, 0, 90);
    assert_eq!(s.v[0].hp, hp);
    assert_eq!(s.v[0].maxhp, hp + 20.);
    s.v[0].k.pos = p;
    s.v[0].hp = 0.;
    s.v[0].sp.as_mut().unwrap().nere = DT / 2.;
    hall(&mut s, 0, 5);
    assert!(s.v[0].k.pos.distance(hem) < 0.05);
    assert!(s.v[0].hp > 0.);
    let botten = vec3(0., hojd_under(0., 0.), 0.);
    s.v[0].k.pos = botten;
    hall(&mut s, knapp::ANVAND, 1);
    assert!(s.v[0].k.pos.distance(hiss(botten).unwrap().1) < 0.05);
}

#[test]
fn valvet_ar_slutet_tills_gapet_oppnar() {
    let mut s = Sim::ny(1);
    let hem = hissar()[1].1;
    s.lagg_till(spelare(hem, true));
    // Check the overlap between segments at every height.
    for i in 0..360 {
        let a = (i as f32).to_radians();
        let d = vec3(a.sin(), 0., -a.cos());
        let p = hem + d * (18. / ((i as f32 + 15.).rem_euclid(30.) - 15.).to_radians().cos());
        s.med(0, p, |o| {
            let mut h = vec![];
            o.hinder(p, 1., &mut h);
            for j in 0..=17 {
                let y = (o.mark(p) + j as f32).min(-590.);
                assert!(h.iter().any(|m| !m.klattra && m.avst(p.x, p.z).0 < 0. && y >= m.y0 && y <= m.y1), "skarv {i} vid {p:?}, {y}");
            }
        });
    }
    s.v[0].ind.dir = -Vec2::Y;
    hall(&mut s, knapp::SPRING, 155);
    assert!((16.0..18.0).contains(&(hem.z - s.v[0].k.pos.z)), "{:?}", s.v[0].k);
    assert_ne!(s.v[0].k.lage, Lage::Klattra);
    s.varld.gap_oppet.set(true);
    hall(&mut s, 0, (10. / karna::kropp::JOG / karna::DT).ceil() as usize);
    assert!(hem.z - s.v[0].k.pos.z > VALV_R + 4.);
}

#[test]
fn vatten_pa_on_ar_vatten_utan_lackage_till_byn() {
    let mut s = Sim::ny(1);
    let p = vec3(115., 330., 307.);
    s.lagg_till(spelare(p, false));
    assert_eq!(s.med(0, p, |o| o.marktyp(p)), Mark::Vatten);
    hall(&mut s, knapp::FYLL, 12);
    assert!(s.v[0].st.blot > 0.);
    let kit = s.v[0].sp.as_ref().unwrap().kit;
    assert_eq!(kit.i_hand(), Some(El::Vatten));
    assert_eq!(kit.mangd[El::Vatten as usize], 3);
    s.element_pa_mark(0, p, El::Kold, 0, None, 1.);
    assert_eq!(s.med(0, p, |o| o.falt_vid(p.x, p.z)), Some(Falt::Is));
    assert!(s.med(0, p, |o| o.mark(p)) > 330.2);
    for y in [hojd(p.x, p.z), hojd_under(p.x, p.z)] {
        let q = vec3(p.x, y, p.z);
        assert_ne!(faltlager(0, p), faltlager(0, q));
        assert_eq!(s.med(0, q, |o| o.falt_vid(q.x, q.z)), None);
    }
    let strand = p - Vec3::Z * 4.;
    s.element_pa_mark(0, strand, El::Eld, 0, None, 1.);
    assert!(s.med(0, strand, |o| o.uppvind(strand)) >= 6.);
    s.element_pa_mark(0, strand, El::Vatten, 0, None, 1.);
    assert_eq!(s.med(0, strand, |o| o.falt_vid(strand.x, strand.z)), Some(Falt::Anga));
    let kant = vec3(153., 330., 301.);
    s.element_pa_mark(0, kant, El::Eld, 2, None, 1.);
    assert!(s.falt.keys().all(|k| o_hojd(vec3(2. * k.2 as f32 + 1., 330., 2. * k.3 as f32 + 1.)).is_some()));
}

#[test]
fn eld_vid_stenbrottet_sprids_pa_on_men_inte_pa_marken_under() {
    let (x, z, y, _) = OAR[23];
    let p = vec3(x, y, z);
    let mut s = Sim::ny(1);
    s.tid = 10.;
    s.element_pa_mark(0, p, El::Eld, 1, None, 1.);
    let fore = s.falt.len();
    assert!(fore >= 4);
    for _ in 0..150 { s.steg(); }
    assert!(s.falt.len() > fore);
    for &(_, lager, u, v) in s.falt.keys() {
        let q = vec3((u as f32 + 0.5) * karna::kemi::RUTA, y, (v as f32 + 0.5) * karna::kemi::RUTA);
        assert_eq!(lager, 2);
        assert!(o_hojd(q).is_some());
        assert_eq!(s.med(0, q.with_y(hojd(q.x, q.z)), |o| o.falt_vid(q.x, q.z)), None);
    }
}

#[test]
fn en_luftpuff_i_simuleringen_ger_en_stot() {
    let mut s = Sim::ny(1);
    let mut b = Backplats::ny(Strand::default(), 0.);
    s.puffar.push(Puff {
        nr: 1, rum: 0, pos: AXEL - Vec3::Y * ARM - Vec3::Z * 6., vel: Vec3::Z * 15., kvar: 1.,
        el: Some(El::Luft), av: 7, part: None, sort: Sort::Spelare, skada: 0., kraft: 1., lakning: 1., fien: false,
    });
    let mut n = 0;
    for _ in 0..45 {
        s.steg();
        for m in s.beror.drain(..) { if b.beror(m) { n += 1; } }
        b.steg(s.tid);
    }
    assert_eq!(n, 1);
    assert_eq!(b.strand.bild.slag, 1);
}

#[test]
fn nodens_grepp_omprovas_och_overlever_omstart() {
    let mut s = Sim::ny(1);
    let mut b = Backplats::ny(Strand::default(), 0.);
    let p = b.strand.bild.stenar[1];
    s.back = Some(b.strand.bild);
    s.lagg_till(spelare(p, true));
    hall(&mut s, knapp::ANVAND, 2);
    for m in s.beror { b.beror(m); }
    assert!(b.strand.bild.bar_sten(7));
    assert!(!b.beror(Beroring::Hand(8, p, 0., Some(Grepp::Ta(1)))));
    assert!(b.beror(Beroring::Hand(7, LINA, 0., Some(Grepp::Hang(1)))));
    assert!(b.beror(Beroring::Hand(8, p, 0., Some(Grepp::Ta(2)))));
    let mut bok = crate::bok::Bok::oppna(":memory:").unwrap();
    bok.spara("strand_v1", &serde_json::to_string(&b.strand).unwrap());
    let sparad = serde_json::from_str(&bok.las("strand_v1").unwrap()).unwrap();
    let mut efter = Backplats::ny(sparad, 0.);
    assert_eq!(efter.strand.bild.vikt, Some(1));
    assert!(!efter.strand.bild.bar_sten(8));
    for n in 1..=4 { efter.steg(n as f64); }
    assert!(efter.strand.bild.slag > 0);
}

mod freight;
mod school;
mod waterline;

mod saddle;

mod rescue;

mod passages_test { include!("steg2/passages.rs"); }
