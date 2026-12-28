//! Element kommer ur verktyg, aldrig ur kroppen. Proven går genom samma
//! knappar och steg som spelaren. Bara utgångsläget ställs in direkt.
use crate::sim::{Sim, Sp, Varelse};
use karna::data::Sort;
use karna::kemi::{El, Falt, Mark};
use karna::kropp::knapp;
use karna::proto::{Hande, JagMer};
use karna::{DT, Vec3, vec3};
use std::f32::consts::PI;

const BACK: Vec3 = vec3(115., 330., 307.);
/// Torrt gräs på samma ö, utom räckhåll för bäcken och varje annan källa.
const TORRT: Vec3 = vec3(115., 330., 317.);
const TOM: u8 = 0;
const BALG: u8 = 1;
const FLASKA: u8 = 3;
const SKOPA: u8 = 4;

fn spelare(p: Vec3) -> Varelse {
    let mut e = Varelse::ny(7, Sort::Spelare, 0, p);
    let mer = JagMer { namn: "Aster".into(), valt: true, ..Default::default() };
    e.sp = Some(Box::new(Sp::ny(mer, 1, 1, 7)));
    e.nystat(0.);
    e.hp = e.maxhp;
    e
}
fn hall(s: &mut Sim, knappar: u16, steg: usize) {
    s.v[0].ind.knappar = knappar;
    for _ in 0..steg { s.steg(); }
}
/// Ett tryck, ett släpp och en hel sekunds vila.
fn tryck(s: &mut Sim, k: u16) {
    hall(s, k, 1);
    hall(s, 0, (1. / DT).ceil() as usize);
}
fn varld(p: Vec3, valt: u8, mangd: [u8; 5]) -> Sim {
    let mut s = Sim::ny(1);
    s.lagg_till(spelare(p));
    let kit = &mut s.v[0].sp.as_mut().unwrap().kit;
    kit.valt = valt;
    kit.mangd = mangd;
    kit.vila = 0.;
    s
}
fn sikta(s: &mut Sim, yaw: f32, pitch: f32) {
    s.v[0].ind.yaw = yaw;
    s.v[0].ind.pitch = pitch;
}
fn valt(s: &Sim) -> u8 { s.v[0].sp.as_ref().unwrap().kit.valt }
fn mangd(s: &Sim) -> [u8; 5] { s.v[0].sp.as_ref().unwrap().kit.mangd }
fn vatten(s: &Sim) -> u8 { mangd(s)[El::Vatten as usize] }
fn falt(s: &Sim, p: Vec3) -> Option<Falt> { s.med(0, p, |o| o.falt_vid(p.x, p.z)) }
/// Allt som har lämnat ett verktyg, även det som redan hunnit landa.
fn kast(s: &Sim) -> Vec<El> {
    s.hande.iter().filter_map(|h| match &h.3 { Hande::Puff { el, .. } => Some(*el), _ => None }).collect()
}
fn inget_kastat(s: &Sim) {
    assert_eq!(kast(s), vec![]);
    assert!(s.puffar.is_empty());
    assert!(s.falt.is_empty());
}

#[test]
fn byt_gar_igenom_alla_verktyg_en_gang_per_tryck() {
    let mut s = varld(TORRT, TOM, [0; 5]);
    let mut sedda = vec![];
    for _ in 0..6 {
        let fore = valt(&s);
        hall(&mut s, knapp::BYT, 5);
        let efter = valt(&s);
        assert_ne!(efter, fore);
        hall(&mut s, 0, 1);
        assert_eq!(valt(&s), efter, "ett hållet tryck byter bara en gång");
        sedda.push(efter);
    }
    assert_eq!(valt(&s), TOM, "sex tryck går varvet runt");
    sedda.sort_unstable();
    assert_eq!(sedda, [0, 1, 2, 3, 4, 5], "även tomma verktyg går att välja");
}

#[test]
fn tomma_hander_kastar_ingenting_aven_med_fulla_verktyg() {
    let mut s = varld(TORRT, TOM, [3; 5]);
    for _ in 0..3 { tryck(&mut s, knapp::BRUKA); }
    inget_kastat(&s);
    assert_eq!(mangd(&s), [3; 5]);
}

#[test]
fn fri_luft_fyller_inget_verktyg() {
    assert_eq!(s_marktyp(TORRT), Mark::Gras);
    for v in 0..=5 {
        let mut s = varld(TORRT, v, [0; 5]);
        for i in 0..4 {
            sikta(&mut s, i as f32 * PI / 2., 0.);
            hall(&mut s, knapp::FYLL, 1);
            hall(&mut s, 0, 1);
            assert_eq!(mangd(&s), [0; 5], "verktyg {v}");
            assert_eq!(valt(&s), v, "utan källa byts inget verktyg");
        }
        inget_kastat(&s);
    }
}
fn s_marktyp(p: Vec3) -> Mark { Sim::ny(1).med(0, p, |o| o.marktyp(p)) }

#[test]
fn luft_kommer_bara_ur_balgen() {
    let mut fore = [0; 5];
    fore[El::Luft as usize] = 2;
    for v in (0..=5).filter(|&v| v != BALG) {
        let mut s = varld(TORRT, v, fore);
        tryck(&mut s, knapp::BRUKA);
        inget_kastat(&s);
        assert_eq!(mangd(&s), fore, "verktyg {v} får inte låna bälgens luft");
    }
    let mut s = varld(TORRT, BALG, fore);
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(kast(&s), [El::Luft]);
}

#[test]
fn flaskan_fylls_i_backen_och_tar_slut_pa_riktigt() {
    let mut s = varld(BACK, TOM, [0; 5]);
    assert_eq!(s_marktyp(BACK), Mark::Vatten);
    tryck(&mut s, knapp::FYLL);
    let full = s.v[0].sp.as_ref().unwrap().kit.kapacitet;
    assert_eq!(full, 3);
    assert_eq!(valt(&s), FLASKA);
    assert_eq!(vatten(&s), full);
    tryck(&mut s, knapp::FYLL);
    assert_eq!(vatten(&s), full, "en full flaska rymmer inte mer");

    // Ett nytt tryck innan verktyget har vilat kostar ingenting.
    hall(&mut s, knapp::BRUKA, 1);
    assert!((0.0..1.0).contains(&s.v[0].sp.as_ref().unwrap().kit.vila));
    assert!(s.v[0].sp.as_ref().unwrap().kit.vila > 0.);
    hall(&mut s, 0, 1);
    hall(&mut s, knapp::BRUKA, 1);
    assert_eq!(vatten(&s), full - 1);
    assert_eq!(kast(&s), [El::Vatten]);
    hall(&mut s, 0, (1. / DT).ceil() as usize);

    for kvar in (0..full - 1).rev() {
        tryck(&mut s, knapp::BRUKA);
        assert_eq!(vatten(&s), kvar);
    }
    assert_eq!(kast(&s), vec![El::Vatten; full as usize]);

    // Vila återställer varken vatten eller en gratis luftpuff.
    hall(&mut s, 0, (5. / DT).ceil() as usize);
    for _ in 0..3 { tryck(&mut s, knapp::BRUKA); }
    assert_eq!(valt(&s), FLASKA);
    assert_eq!(vatten(&s), 0);
    assert_eq!(kast(&s), vec![El::Vatten; full as usize]);
}

#[test]
fn vatten_ur_backen_slacker_en_brand_pa_stranden() {
    let mut s = varld(BACK, TOM, [0; 5]);
    tryck(&mut s, knapp::FYLL);
    let strand = BACK - Vec3::Z * 2.;
    s.element_pa_mark(0, strand, El::Eld, 0, None, 1.);
    assert_eq!(falt(&s, strand), Some(Falt::Eld));
    sikta(&mut s, PI, -0.42);
    hall(&mut s, knapp::BRUKA, 1);
    hall(&mut s, 0, 14);
    assert_eq!(kast(&s), [El::Vatten]);
    assert_eq!(falt(&s, strand), Some(Falt::Anga));
    assert_eq!(vatten(&s), 2);
}

#[test]
fn isskopan_fryser_backen_sa_att_ytan_bar() {
    let mut fore = [0; 5];
    fore[El::Kold as usize] = 1;
    let mut s = varld(BACK + Vec3::Z * 3., SKOPA, fore);
    let oppet = s.med(0, BACK, |o| o.mark(BACK));
    sikta(&mut s, PI, -0.42);
    hall(&mut s, knapp::BRUKA, 1);
    hall(&mut s, 0, 14);
    assert_eq!(kast(&s), [El::Kold]);
    assert_eq!(mangd(&s), [0; 5]);
    assert_eq!(falt(&s, BACK), Some(Falt::Is));
    assert!(s.med(0, BACK, |o| o.mark(BACK)) > oppet + 0.2);
}

#[test]
fn en_utslagen_skvatt_blir_aldrig_mer_vatten() {
    let mut fore = [0; 5];
    fore[El::Vatten as usize] = 1;
    let mut s = varld(TORRT, FLASKA, fore);
    sikta(&mut s, 0., -1.2);
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(kast(&s), [El::Vatten]);
    assert_eq!(vatten(&s), 0);
    // Flaskan är utsträckt. Vid denna vinkel träffas nästa ruta framåt.
    let pol = TORRT + Vec3::Z * 1.15;
    assert_eq!(falt(&s, pol), Some(Falt::Blott), "{:?}", s.falt.keys());
    assert_eq!(s.falt.len(), 1);
    // Ös upp allt som går att nå. Hällandet får aldrig skapa nytt vatten.
    for i in 0..9 {
        let innan = vatten(&s);
        sikta(&mut s, i as f32 * PI / 4., 0.);
        tryck(&mut s, knapp::FYLL);
        assert!(vatten(&s) <= 1, "tryck {i}: en skvätt blev {}", vatten(&s));
        if vatten(&s) > innan {
            assert_ne!(falt(&s, pol), Some(Falt::Blott), "pölen ska förbrukas");
        }
    }
    assert_eq!(vatten(&s), 1, "hela skvätten går att ta tillbaka en gång");
    assert!(s.falt.is_empty());
    assert_eq!(mangd(&s).iter().map(|&n| n as u32).sum::<u32>(), vatten(&s) as u32);
}

#[test]
fn grannens_kopia_av_polen_kan_inte_tommas() {
    // Vardera simuleringen ser samma ruta och samma överenskomna cellägare.
    let mut tagna = 0;
    for nod in [1, 2] {
        let mut s = varld(TORRT, TOM, [0; 5]);
        s.nod = nod;
        s.agare.insert((1, 4), 2);
        s.element_pa_mark(0, TORRT, El::Vatten, 0, None, 1.);
        hall(&mut s, knapp::FYLL, 1);
        assert_eq!(vatten(&s), u8::from(nod == 2));
        tagna += vatten(&s);
    }
    assert_eq!(tagna, 1);
}

#[test]
fn full_flaska_lamnar_polen_och_spelar_inte_ny_fyllning() {
    let mut s = varld(TORRT, TOM, [0,0,3,0,0]);
    s.element_pa_mark(0, TORRT, El::Vatten, 0, None, 1.);
    hall(&mut s, knapp::FYLL, 1);
    assert_eq!(valt(&s), FLASKA);
    assert_eq!(vatten(&s), 3);
    assert_eq!(falt(&s, TORRT), Some(Falt::Blott));
    assert!(!s.hande.iter().any(|h| matches!(h.3, Hande::Fyllde { .. })));
}

#[test]
fn balgen_flyttar_anga_en_ruta_och_isen_ger_kondens() {
    let mut s = varld(TORRT, BALG, [0; 5]);
    let a = TORRT + Vec3::Z * 2.;
    let b = a + Vec3::Z * 2.;
    let av = s.v[0].part();
    assert!(av.is_some());
    s.element_pa_mark(0, a, El::Eld, 0, av, 1.);
    s.element_pa_mark(0, a, El::Vatten, 0, av, 1.);
    let stopp = s.falt.values().next().unwrap().till;
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(falt(&s, a), None);
    assert_eq!(falt(&s, b), Some(Falt::Anga));
    assert_eq!(s.falt.len(), 1);
    let ny = s.falt.values().next().unwrap();
    assert_eq!(ny.av, av);
    assert!((ny.till - stopp).abs() < 0.00001);
    s.v[0].k.pos = b;
    tryck(&mut s, knapp::FYLL);
    assert_eq!(vatten(&s), 0);
    s.element_pa_mark(0, b, El::Kold, 0, None, 1.);
    assert_eq!(falt(&s, b), Some(Falt::Blott));
    tryck(&mut s, knapp::FYLL);
    assert_eq!(vatten(&s), 1);
    assert!(s.falt.is_empty());
    assert!(s.hande.iter().any(|h| matches!(h.3, Hande::Stopp { nr: 1, .. })));
}

#[test]
fn balgen_kan_inte_skriva_over_ett_upptaget_falt() {
    let mut s = varld(TORRT, BALG, [0; 5]);
    let a = TORRT + Vec3::Z * 2.;
    let b = a + Vec3::Z * 2.;
    for (p, el) in [(a, El::Eld), (a, El::Vatten), (b, El::Vatten)] {
        s.element_pa_mark(0, p, el, 0, None, 1.);
    }
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(falt(&s, a), Some(Falt::Anga));
    assert_eq!(falt(&s, b), Some(Falt::Blott));
}

#[test]
fn tunn_vagg_stoppar_bade_hand_och_kort_flygsteg() {
    use karna::kropp::Omgivning;
    use karna::strid::{hamta_material, inom_rackhall};
    use karna::varld::Hinder;
    let s = Sim::ny(1);
    let p = TORRT + Vec3::Z * 0.8;
    let vagg = Hinder::lada(p.x, p.z + 0.17, 1., 0.025, 0., 330., 333.);
    let a = p + Vec3::Y;
    let b = a + Vec3::Z * 0.35;
    let f = |_: i32, z: i32| (z == 159).then_some(Falt::Blott);
    for fri in [true, false] {
        let h = [vagg];
        let o = Omgivning { varld: &s.varld, rum: s.rum_av(0), tid: 0.,
            extra: if fri { &[] } else { &h }, falt: &f, borta: &|_| false };
        assert_eq!(inom_rackhall(&o, a, b), fri);
        assert_eq!(hamta_material(&o, p, Vec3::Z).is_some(), fri);
    }
}

#[test]
fn titta_ner_for_att_valja_vatten_vid_elden() {
    let p = vec3(126., 330., 297.5);
    let mut s = varld(p, TOM, [0; 5]);
    s.element_pa_mark(0, p + Vec3::Z, El::Vatten, 0, None, 1.);
    sikta(&mut s, PI, 0.);
    hall(&mut s, knapp::FYLL, 1);
    assert_eq!(valt(&s), 2);
    hall(&mut s, 0, 1);
    sikta(&mut s, 0., -0.7);
    hall(&mut s, knapp::FYLL, 1);
    assert_eq!(valt(&s), FLASKA);
    assert_eq!(mangd(&s), [0, 3, 1, 0, 0]);
}

#[test]
fn glod_tander_rankan_utan_att_traffa_bakom_den() {
    for d in [1.65, 2.9, 5.] {
        let mut s = varld(TORRT, 2, [0, 1, 0, 0, 0]);
        let p = TORRT + Vec3::Z * d;
        let mut ranka = Varelse::ny(8, Sort::Ranka, 0, p);
        ranka.yaw = std::f32::consts::FRAC_PI_2;
        s.lagg_till(ranka);
        s.lagg_till(Varelse::ny(9, Sort::Ranka, 0, p + Vec3::Z * 2.8));
        hall(&mut s, knapp::BRUKA, 11);
        assert!(s.v[1].st.brand > 0., "avstånd {d}");
        assert_eq!(s.v[2].st.brand, 0.);
        assert_eq!(kast(&s), [El::Eld]);
    }
}

#[test]
fn skopa_vid_kristallens_yta_men_inte_genom_vaggen() {
    use karna::varld::{Hinder, NEDRE, hojd_under};
    use karna::kropp::Omgivning;
    use karna::strid::hamta_material;
    // Den nordöstra kristallen i The Flour Vault utanför hissens tryckficka.
    let a = std::f32::consts::FRAC_PI_3;
    let v = karna::vec2(a.sin(), -a.cos());
    let plats = NEDRE + v * 13.35;
    let p = vec3(plats.x, hojd_under(plats.x, plats.y), plats.y);
    let fram = vec3(v.x, 0., v.y);
    let mut s = varld(p, TOM, [0; 5]);
    let q = p + fram * 0.5;
    let h = [Hinder::cyl(q.x, q.z, 0.12, p.y - 2., p.y + 2.)];
    let o = Omgivning { varld: &s.varld, rum: s.rum_av(0), tid: 0.,
        extra: &h, falt: &|_, _| None, borta: &|_| false };
    assert_ne!(hamta_material(&o, p, fram), Some((El::Kold, None)));
    sikta(&mut s, std::f32::consts::PI - a, 0.);
    hall(&mut s, knapp::FYLL, 1);
    assert_eq!(valt(&s), SKOPA);
    assert_eq!(mangd(&s)[El::Kold as usize], 3);
}
