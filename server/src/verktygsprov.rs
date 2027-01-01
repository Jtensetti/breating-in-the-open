//! Elements come from tools, never from the body. The tests go through the same
//! keys and steps as the player. Only the starting state is set directly.
mod ground;
use crate::sim::{Sim, Sp, Varelse};
use karna::data::Sort;
use karna::kemi::{El, Falt, Mark};
use karna::kropp::knapp;
use karna::proto::{Hande, JagMer};
use karna::{DT, Vec3, vec3};
use std::f32::consts::PI;

const BACK: Vec3 = vec3(115., 330., 307.);
/// Dry grass on the same island, out of reach of the brook and every other source.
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
/// One press, one release and a full second of rest.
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
/// Everything that has left a tool, including what has already landed.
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
        assert_eq!(valt(&s), efter, "a held press changes tool only once");
        sedda.push(efter);
    }
    assert_eq!(valt(&s), TOM, "six presses go all the way round");
    sedda.sort_unstable();
    assert_eq!(sedda, [0, 1, 2, 3, 4, 5], "empty tools can be chosen too");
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
            assert_eq!(valt(&s), v, "without a source no tool is changed");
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
        assert_eq!(mangd(&s), fore, "tool {v} must not borrow the air of the bellows");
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
    assert_eq!(vatten(&s), full, "a full bottle holds no more");

    // A new press before the tool has rested costs nothing.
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

    // Rest gives back neither water nor a free puff of air.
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
    // The bottle is held out. At this angle the next tile ahead is hit.
    let pol = TORRT + Vec3::Z * 1.15;
    assert_eq!(falt(&s, pol), Some(Falt::Blott), "{:?}", s.falt.keys());
    assert_eq!(s.falt.len(), 1);
    // Scoop up everything within reach. Pouring must never make new water.
    for i in 0..9 {
        let innan = vatten(&s);
        sikta(&mut s, i as f32 * PI / 4., 0.);
        tryck(&mut s, knapp::FYLL);
        assert!(vatten(&s) <= 1, "press {i}: one splash became {}", vatten(&s));
        if vatten(&s) > innan {
            assert_ne!(falt(&s, pol), Some(Falt::Blott), "the puddle must be used up");
        }
    }
    assert_eq!(vatten(&s), 1, "the whole splash can be taken back once");
    assert!(s.falt.is_empty());
    assert_eq!(mangd(&s).iter().map(|&n| n as u32).sum::<u32>(), vatten(&s) as u32);
}

#[test]
fn grannens_kopia_av_polen_kan_inte_tommas() {
    // Each simulation sees the same tile and the same agreed owner of the cell.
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
        assert!(s.v[1].st.brand > 0., "distance {d}");
        assert_eq!(s.v[2].st.brand, 0.);
        assert_eq!(kast(&s), [El::Eld]);
    }
}

#[test]
fn skopa_vid_kristallens_yta_men_inte_genom_vaggen() {
    use karna::varld::{Hinder, NEDRE, hojd_under};
    use karna::kropp::Omgivning;
    use karna::strid::hamta_material;
    // The north-eastern crystal in The Flour Vault outside the pressure pocket of the lift.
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

#[test]
fn fire_lesson_requires_a_real_surface_change() {
    use karna::uppdrag::Spar;
    let mut s = varld(TORRT, TOM, [0; 5]);
    let owner = s.v[0].part();
    assert_eq!(s.element_pa_mark(0, TORRT, El::Vatten, 0, owner, 1.), None);
    assert_eq!(s.element_pa_mark(0, TORRT, El::Eld, 0, owner, 1.), None);
    assert_eq!(falt(&s, TORRT), Some(Falt::Anga));
    let p = TORRT + Vec3::Z * 2.;
    assert_eq!(s.element_pa_mark(0, p, El::Eld, 0, owner, 1.), Some(Spar::Kindled));
    assert_eq!(s.element_pa_mark(0, p, El::Eld, 0, owner, 1.), None);
    assert_eq!(s.element_pa_mark(0, p, El::Vatten, 0, owner, 1.), Some(Spar::Quenched));
    assert_eq!(s.element_pa_mark(0, p, El::Vatten, 0, owner, 1.), None);
}

mod worksites {
    use super::*;
    use crate::ipc::Op;
    use karna::kemi::RUTA;
    use karna::uppdrag::{Spar, worksites};
    use karna::varld::{by, hojd};
    use karna::{Vec2, vec2};

    // Walk the village on normal input. A blocked source or firing position must fail the test.
    fn walk(s: &mut Sim, destination: Vec3) {
        for _ in 0..(5. / DT) as usize {
            let d = destination - s.v[0].k.pos;
            let dir = vec2(d.x, d.z);
            if dir.length() < 0.1 { break; }
            s.v[0].ind.dir = dir.clamp_length_max(1.);
            hall(s, 0, 1);
        }
        s.v[0].ind.dir = Vec2::ZERO;
        hall(s, 0, 8);
        let d = (destination - s.v[0].k.pos).with_y(0.);
        assert!(d.length() < 0.25, "could not reach {destination:?} from {:?}", s.v[0].k.pos);
    }

    fn stock(i: usize) -> (Sim, Vec3) {
        let [water, cold, target] = worksites()[i];
        let b = by(i);
        let fire = vec3(b.x, hojd(b.x, b.y), b.y);
        let mut s = Sim::ny(1);
        s.lagg_till(spelare(target));
        assert_eq!(mangd(&s), [0; 5]);
        for (source, el) in [(water, El::Vatten), (fire, El::Eld), (cold, El::Kold)] {
            walk(&mut s, source + Vec3::Z * 1.4);
            sikta(&mut s, PI, 0.);
            tryck(&mut s, knapp::FYLL);
            assert_eq!(valt(&s), el as u8 + 1, "village {i}, source {el:?}");
            assert_eq!(mangd(&s)[el as usize], s.v[0].sp.as_ref().unwrap().kit.kapacitet);
        }
        assert!(s.falt.is_empty());
        (s, target)
    }

    fn shoot(s: &mut Sim, el: El) {
        for _ in 0..5 {
            if valt(s) == el as u8 + 1 { break; }
            hall(s, knapp::BYT, 1);
            hall(s, 0, 1);
        }
        assert_eq!(valt(s), el as u8 + 1);
        let mut expected = mangd(s);
        if el != El::Luft { expected[el as usize] -= 1; }
        let mut shots = kast(s);
        shots.push(el);
        sikta(s, PI, if el == El::Luft { 0. } else { -0.7 });
        tryck(s, knapp::BRUKA);
        assert_eq!(kast(s), shots);
        assert_eq!(mangd(s), expected);
        assert!(s.puffar.is_empty());
    }

    fn credits(s: &Sim) -> Vec<(u64, u8)> {
        s.op.iter().filter_map(|op| match op {
            Op::Minne { id, spar: Spar::Worksite(i) } => Some((*id, *i)),
            _ => None,
        }).collect()
    }

    fn attempt(i: usize, south: usize, actions: &[(El, Falt)], solves: bool) {
        let (mut s, target) = stock(i);
        let tile = target + Vec3::Z * (south as f32 * RUTA);
        walk(&mut s, tile + Vec3::Z * RUTA);
        assert!(credits(&s).is_empty());
        for (index, &(el, field)) in actions.iter().enumerate() {
            shoot(&mut s, el);
            let result = if el == El::Luft {
                assert_eq!(falt(&s, tile), None, "the bellows must move the original plume");
                tile - Vec3::Z * RUTA
            } else { tile };
            assert_eq!(falt(&s, result), Some(field), "village {i}, shot {el:?}");
            assert_eq!(s.falt.len(), 1);
            let expected = if solves && index + 1 == actions.len() { vec![(7, i as u8)] } else { vec![] };
            assert_eq!(credits(&s), expected, "village {i}, shot {el:?}, tile {tile:?}");
        }
    }

    const WET: (El, Falt) = (El::Vatten, Falt::Blott);
    const HEAT: (El, Falt) = (El::Eld, Falt::Anga);
    const PUSH: (El, Falt) = (El::Luft, Falt::Anga);
    const FREEZE: (El, Falt) = (El::Kold, Falt::Is);
    const CONDENSE: (El, Falt) = (El::Kold, Falt::Blott);

    #[test]
    fn old_kettle_needs_steam_in_the_tray() {
        attempt(0, 0, &[WET, HEAT], true);
        attempt(0, 0, &[WET, FREEZE], false);
        attempt(0, 1, &[WET, HEAT], false);
    }

    #[test]
    fn brindlewick_needs_a_plume_pushed_into_the_net() {
        attempt(1, 1, &[WET, HEAT, PUSH], true);
        attempt(1, 0, &[WET, HEAT], false);
        attempt(1, 2, &[WET, HEAT, PUSH], false);
    }

    #[test]
    fn brindlewick_credits_the_player_who_steers_a_friends_steam() {
        let (mut s, target) = stock(1);
        let plume = target + Vec3::Z * RUTA;
        let position = plume + Vec3::Z * RUTA;
        walk(&mut s, position);
        shoot(&mut s, El::Vatten);
        shoot(&mut s, El::Eld);
        assert_eq!(falt(&s, plume), Some(Falt::Anga));
        assert!(credits(&s).is_empty());

        // The first player steps aside. Both characters remain in the simulation.
        walk(&mut s, position + Vec3::X * 3.);
        let mut friend = Varelse::ny(8, Sort::Spelare, 0, position);
        let mer = JagMer { namn: "Alder".into(), valt: true, ..Default::default() };
        friend.sp = Some(Box::new(Sp::ny(mer, 1, 1, 8)));
        friend.nystat(s.tid);
        friend.hp = friend.maxhp;
        // Keep the character operated by the input helpers in slot zero.
        let first = s.ta_bort(7).unwrap();
        s.lagg_till(friend);
        s.lagg_till(first);
        shoot(&mut s, El::Luft);
        assert_eq!(falt(&s, plume), None);
        assert_eq!(falt(&s, target), Some(Falt::Anga));
        assert_eq!(credits(&s), [(8, 1)]);
    }

    #[test]
    fn crows_rest_needs_ice_on_the_rails() {
        attempt(2, 0, &[WET, FREEZE], true);
        attempt(2, 0, &[WET, HEAT], false);
        attempt(2, 1, &[WET, FREEZE], false);
    }

    #[test]
    fn reedle_needs_condensation_in_the_gauge() {
        attempt(3, 0, &[WET, HEAT, CONDENSE], true);
        attempt(3, 0, &[WET, FREEZE], false);
        attempt(3, 1, &[WET, HEAT, CONDENSE], false);
    }
}

#[test]
fn inkwell_shallows_put_out_fire_supply_the_flask_and_hold_ice() {
    use karna::varld::{inkwell, Varld};
    let q = inkwell::position(38.,11.);
    let p = vec3(q.x, Varld::ny().hojd(q.x,q.y,true), q.y);
    let mut s = varld(p, TOM, [0;5]);
    s.v[0].st.brand = 4.;
    assert_eq!(s_marktyp(p),Mark::Vatten);
    tryck(&mut s,knapp::FYLL);
    assert_eq!(vatten(&s),3);
    assert_eq!(s.v[0].st.brand,0.);
    assert!(s.v[0].st.blot > 0.);
    // The scoop is held to the right of the body. At 38 m the hand
    // crosses a cell seam. One metre back, the ice forms underfoot.
    for (across, offset) in [(38., 1.), (37., 0.)] {
        let q = inkwell::position(across, 11.);
        let at = vec3(q.x, s.varld.hojd(q.x, q.y, true), q.y);
        let mut supply = [0; 5];
        supply[El::Kold as usize] = 1;
        let mut frost = varld(at, SKOPA, supply);
        sikta(&mut frost, PI, -1.25);
        tryck(&mut frost, knapp::BRUKA);
        assert_eq!(kast(&frost), [El::Kold]);
        let hit = at + Vec3::X * offset;
        assert_eq!(falt(&frost, hit), Some(Falt::Is));
        assert_eq!(frost.falt.len(), 1);
        assert_eq!(frost.med(0, hit, |o| o.mark(hit)), inkwell::level() + 0.12);
        assert_eq!(falt(&frost, hit.with_y(karna::varld::hojd(hit.x, hit.z))), None);
        if offset == 0. {
            assert_eq!(frost.v[0].k.lage, karna::kropp::Lage::Mark);
            assert!((frost.v[0].k.pos.y - inkwell::level() - 0.12).abs() < 0.001);
        } else {
            assert_eq!(falt(&frost, at), None);
        }
    }
}
