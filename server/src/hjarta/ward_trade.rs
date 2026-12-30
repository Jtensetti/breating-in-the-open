use super::*;

#[test]
fn ward_barter_resolves_each_counter_and_moves_goods_only_on_payment() {
    let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
    let mut codes = HashSet::new();
    for lot in wards::estates().iter().flatten().filter(|l| matches!(l.kind, 0 | 1)) {
        let (code, payment, count, product) = lot.trade().unwrap();
        assert!(codes.insert(code));
        let n = i64::from(count);
        let player = u64::from(code);
        let account = i64::from(code);
        let before = h.bok.antal;
        h.lagg_kar(player, Data::default());
        let here = Plats { pos: lot.point(0., 3.1 - lot.depth), ..Default::default() };
        let balances = |h: &Hjarta| (h.bok.har(account, payment), h.bok.har(account, product), h.bok.antal);
        h.kmd(player, Kmd::Barter(code), here);
        assert_eq!(balances(&h), (0, 0, before));
        assert!(h.bok.flytta(player, "supplies", &[(account, payment, n), (VARLDEN, payment, -n)]));
        for away in [
            Plats { pos: lot.point(0., lot.depth + 1.), ..here },
            Plats { pos: here.pos + Vec3::Y * 25., ..here },
            Plats { rum: 1, ..here },
            Plats { strid: true, ..here },
        ] {
            h.kmd(player, Kmd::Barter(code), away);
            assert_eq!(balances(&h), (n, 0, before + 1));
        }
        h.kmd(player, Kmd::Barter(code ^ 1), here);
        assert_eq!(balances(&h), (n, 0, before + 1));
        h.kmd(player, Kmd::Barter(code), here);
        assert_eq!(balances(&h), (0, 1, before + 2), "lot {}", lot.id);
        h.kmd(player, Kmd::Barter(code), here);
        assert_eq!(balances(&h), (0, 1, before + 2));
    }
    let trades = codes.len() as u64;
    // The Graft Exchange joined the previous 32 counters at Pearwood.
    let graft = &wards::estates()[8][7];
    assert_eq!(graft.name(), "The Graft Exchange");
    assert!(codes.contains(&graft.trade().unwrap().0));
    assert_eq!(trades, 33);
    h.bok.klar();
    assert_eq!(Bok::revision(&h.bok.db), Ok((2 * trades, trades + 1)));
}
