//! C-01. Only the starting supplies, time and position are fixtures.
//! Input, release, travel, first contact, reaction and cost use live ticks.
use super::*;
use karna::kemi::Handelse;
use karna::varld::{o_yta, surface_floor, under_floor};

fn point(x: f32, z: f32) -> Vec3 {
    vec3(x, surface_floor(x, z), z)
}

fn start(q: Vec3, slot: u8, portions: [u8; 5]) -> Sim {
    let mut s = varld(q, slot, portions);
    sikta(&mut s, 0., -1.42);
    hall(&mut s, 0, 6);
    s
}

fn next(s: &mut Sim, el: El) {
    for _ in 0..6 {
        if valt(s) == el as u8 + 1 {
            return;
        }
        hall(s, knapp::BYT, 1);
        hall(s, 0, 1);
    }
    panic!("cannot select {el:?}");
}

#[test]
fn one_dose_each_to_wet_freeze_and_thaw_eight_real_beds() {
    use Mark::*;
    for (m, x, z) in [
        (Gras, -71., -71.),
        (Sten, -7., -31.),
        (Sand, -641., -71.),
        (Lera, -633., -71.),
        (Jord, -593., -39.),
        (Grus, 49., -641.),
        (Mineral, 1023., -63.),
        (Torv, -2063., -71.),
    ] {
        let q = point(x, z);
        let mut s = start(q, FLASKA, [0, 1, 1, 1, 0]);
        assert_eq!(s.med(0, q, |o| o.marktyp(q)), m);
        let rates = m.chemistry();
        for (tool, expected, seconds) in [
            (El::Vatten, Falt::Blott, rates.wet),
            (El::Kold, Falt::Is, rates.frost),
            (El::Eld, Falt::Blott, rates.wet.min(12.)),
        ] {
            next(&mut s, tool);
            let now = s.tid;
            tryck(&mut s, knapp::BRUKA);
            assert_eq!(
                falt(&s, q),
                Some(expected),
                "{m:?} with {tool:?} at {q:?} from {:?} {:?}",
                s.v[0].k.pos,
                s.falt.keys()
            );
            assert_eq!(s.falt.len(), 1);
            let duration = (s.falt.values().next().unwrap().till - now) as f32;
            assert!(
                (seconds..=seconds + 0.2).contains(&duration),
                "{m:?} with {tool:?} {duration}"
            );
        }
        assert_eq!(mangd(&s), [0; 5]);
        tryck(&mut s, knapp::BRUKA);
        assert_eq!(kast(&s), [El::Vatten, El::Kold, El::Eld]);
        hall(&mut s, 0, (13. / DT) as usize);
        assert_eq!(falt(&s, q), None);
    }
}

#[test]
fn wet_and_dry_peat_with_the_same_tongs_and_scoop() {
    let p = point(-2063., -71.);
    let mut s = start(p, 2, [0, 1, 0, 0, 0]);
    assert_eq!(s.med(0, p, |o| o.marktyp(p)), Mark::Torv);
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(falt(&s, p), Some(Falt::Eld));
    let wet = (0..1800)
        .step_by(5)
        .find(|&t| {
            s.tid = t as f64;
            s.med(0, p, |o| o.rain(p)) > 0.75
        })
        .expect("exposed bank receives rain");
    for (tool, expected) in [(El::Eld, Falt::Anga), (El::Kold, Falt::Is)] {
        let mut s = start(p, tool as u8 + 1, [0, 1, 0, 1, 0]);
        s.tid = wet as f64;
        hall(&mut s, 0, 15);
        assert_eq!(falt(&s, p), None);
        tryck(&mut s, knapp::BRUKA);
        assert_eq!(falt(&s, p), Some(expected));
        assert_eq!(mangd(&s)[tool as usize], 0);
        assert_eq!(s.falt.len(), 1);
    }
}

#[test]
fn rain_can_stop_a_lit_bank_before_its_fuel_is_spent() {
    let p = point(-2063., -71.);
    let mut s = start(p, 2, [0, 1, 0, 0, 0]);
    let first = (10..1800)
        .find(|&t| {
            s.tid = t as f64;
            s.med(0, p, |o| o.rain(p)) >= 0.55
        })
        .expect("rain on the bank");
    s.tid = (first - 2) as f64;
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(falt(&s, p), Some(Falt::Eld));
    hall(&mut s, 0, (3. / DT) as usize);
    assert_eq!(falt(&s, p), Some(Falt::Kol));
    assert_eq!(mangd(&s), [0; 5]);
}

#[test]
fn a_capacitor_needs_a_charge_a_conductor_and_contact() {
    for (p, wet, charge, pitch, conducts) in [
        (TORRT, false, 1, -1.42, false),
        (TORRT, true, 1, -1.42, true),
        (point(1023., -63.), false, 1, -1.42, true),
        (point(1023., -63.), false, 0, -1.42, false),
        (point(1023., -63.), false, 1, 0., false),
    ] {
        let mut s = start(
            p,
            if wet { FLASKA } else { 5 },
            [0, 0, wet as u8, 0, charge],
        );
        if wet {
            tryck(&mut s, knapp::BRUKA);
            assert!(s.v[0].st.blot > 0.);
            next(&mut s, El::Blixt);
        }
        let hp = s.v[0].hp;
        sikta(&mut s, 0., pitch);
        tryck(&mut s, knapp::BRUKA);
        let sparks = s
            .hande
            .iter()
            .filter(|h| {
                matches!(
                    h.3,
                    Hande::Small {
                        vad: Handelse::Kedja,
                        ..
                    }
                )
            })
            .count();
        assert_eq!(
            sparks, conducts as usize,
            "{p:?} with wet={wet}, charge={charge}, pitch={pitch}"
        );
        assert_eq!(
            hp > s.v[0].hp,
            wet && conducts,
            "a wet bearer is in the circuit"
        );
        assert_eq!(mangd(&s), [0; 5]);
    }
}

#[test]
fn distant_peat_and_the_floor_below_do_not_exchange_fields_between_layers() {
    let (x, z) = (-96063., -14071.);
    let sky = vec3(x, o_yta(x, z).unwrap(), z);
    let reach = point(x, z);
    let deep = vec3(x, under_floor(x, z), z);
    let mut s = start(sky, FLASKA, [0, 0, 1, 0, 0]);
    assert_eq!(s.med(0, sky, |o| o.marktyp(sky)), Mark::Torv);
    tryck(&mut s, knapp::BRUKA);
    assert_eq!(falt(&s, sky), Some(Falt::Blott));
    assert_eq!(falt(&s, reach), None);
    assert_eq!(falt(&s, deep), None);
    s.element_pa_mark(0, deep, El::Vatten, 0, None, 1.);
    s.element_pa_mark(0, deep, El::Kold, 0, None, 1.);
    assert_eq!(falt(&s, deep), Some(Falt::Is));
    assert_eq!(falt(&s, sky), Some(Falt::Blott));
    assert_eq!(falt(&s, reach), None);
    for t in (0..1200).step_by(30) {
        s.tid = t as f64;
        assert_eq!(s.med(0, deep, |o| o.rain(deep)), 0.);
        assert_eq!(s.med(0, reach, |o| o.rain(reach)), 0.);
    }
}
