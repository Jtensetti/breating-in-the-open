//! Personal notes and the light of a place have different owners.
//! The receipt, the changed pack and the state of the beacon go in the same transaction.
use super::*;
use karna::uppdrag::{Mal, Svar, arbete, story};

impl Hjarta {
    pub(super) fn notera(&mut self, id: u64, spar: Spar) -> bool {
        let Some(k) = self.kar.get_mut(&id) else {
            return false;
        };
        if !k.d.journal.se(spar) {
            return false;
        }
        k.smutsig = true;
        let j = k.d.journal.clone();
        self.till(id, TillKlient::Journal(j));
        true
    }

    pub(super) fn svara(
        &mut self,
        id: u64,
        nr: u8,
        svar: Svar,
        pl: &Plats,
    ) -> Result<(), &'static str> {
        let a = arbete(nr).ok_or("finns_inte")?;
        let k = self.kar.get(&id).ok_or("finns_inte")?;
        let j = &k.d.journal;
        if j.klara.contains(&nr) {
            return Err("arbete_klart");
        }
        if svar != Svar::Avsta {
            if pl.strid {
                return Err("i_strid");
            }
            if pl.rum != 0 || !pl.pos.is_finite() || pl.pos.distance(a.pos) > 6. {
                return Err("for_langt");
            }
            if a.rival.is_some_and(|n| j.klara.contains(&n)) {
                return Err("arbete_forbi");
            }
            if !j.minnen.contains(&Spar::Motte(a.hos.unwrap_or(nr))) || !a.oppet(j) {
                return Err("arbete_prata");
            }
        }
        let aktiv = j.aktiva.contains(&nr);
        match svar {
            Svar::Ta => {
                if aktiv {
                    return Ok(());
                }
                self.kar.get_mut(&id).unwrap().d.journal.aktiva.push(nr);
            }
            Svar::Avsta => {
                if !aktiv {
                    return Ok(());
                }
                self.kar
                    .get_mut(&id)
                    .unwrap()
                    .d
                    .journal
                    .aktiva
                    .retain(|n| *n != nr);
            }
            Svar::Lamna | Svar::Varor => {
                if !aktiv {
                    return Err("arbete_prata");
                }
                let jag = self.mer(id);
                if !a.redo(j, &jag, self.tid(), &self.saml.vackta) {
                    return Err("arbete_saknas");
                }
                let (sak, antal) = if svar == Svar::Lamna {
                    (Sak::Bris, a.lon as i64)
                } else {
                    (a.vara, 2)
                };
                let mut r = vec![(id as i64, sak, antal), (VARLDEN, sak, -antal)];
                for &m in &a.mal {
                    if let Mal::Lamna(s, n) = m {
                        r.extend([(id as i64, s, -(n as i64)), (VARLDEN, s, n as i64)]);
                    }
                }
                let op = self.op();
                if !self.bok.flytta(op, "ortens signalljus", &r) {
                    return Err("arbete_saknas");
                }
                let kar = self.kar.get_mut(&id).unwrap();
                kar.d.journal.aktiva.retain(|n| *n != nr && Some(*n) != a.rival);
                kar.d.journal.klara.push(nr);
                kar.andrad = true;
                if let Some((a, b)) = story::homes(nr) {
                    // As much as one fair trade between the two peoples.
                    self.saml.andra(a, b, 0.6);
                    self.andrat.insert("samhalle");
                    self.sag_varlden();
                }
                // A chapter has no lantern of its own. Its host's is already there.
                if a.hos.is_none() && !self.saml.fyrar.contains(&nr) {
                    self.saml.fyrar.push(nr);
                    self.andrat.insert("samhalle");
                    self.sag_varlden();
                }
                self.sag(id, "fick", &[&antal.to_string(), &sak.0.to_string()]);
                self.till(
                    id,
                    TillKlient::Tal {
                        vem: a.servernamn().into(),
                        nyckel: format!("tack_{nr}"),
                    },
                );
            }
        }
        let k = self.kar.get_mut(&id).unwrap();
        k.smutsig = true;
        let j = k.d.journal.clone();
        self.till(id, TillKlient::Journal(j));
        Ok(())
    }
}

#[cfg(test)]
mod prov {
    use super::*;
    use karna::uppdrag::{SHOAL_ICE, SHOAL_SWIM};
    fn vid(nr: u8) -> Plats {
        Plats {
            rum: 0,
            pos: arbete(nr).unwrap().pos,
            strid: false,
            lager: false,
            smedja: false,
        }
    }
    #[test]
    fn the_sheet_can_only_be_settled_once_and_chapters_wait_their_turn() {
        use karna::uppdrag::story::{ARCHIVE, EPHRA, ERRANDS, SCHOOL};
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let id = 81;
        h.bok.db.execute("INSERT INTO kar(id) VALUES(?)", [id]).unwrap();
        h.lagg_kar(id, Data::default());
        for nr in [37, 38, EPHRA] { h.notera(id, Spar::Motte(nr)); }
        // Nobody brings up the sheet with a stranger, nor pays for work not done.
        for nr in [56, 57, ARCHIVE, SCHOOL] { assert_eq!(h.svara(id, nr, Svar::Ta, &vid(nr)), Err("arbete_prata")); }
        h.kar.get_mut(&id).unwrap().d.journal.klara.extend([37, 56]);
        h.svara(id, 57, Svar::Ta, &vid(57)).unwrap();
        assert_eq!(h.svara(id, 57, Svar::Lamna, &vid(57)), Err("arbete_saknas"));
        h.klarat(6, vec![id], 0.);
        h.svara(id, 57, Svar::Lamna, &vid(57)).unwrap();
        // Both people are asked. Only one of them can have it.
        for nr in [ARCHIVE, SCHOOL] { h.svara(id, nr, Svar::Ta, &vid(nr)).unwrap(); }
        assert!(h.ge(1, id, &[(Sak::Tra, 1), (Sak::Frostglas, 1)], "test"));
        let glass = h.bok.har(id as i64, Sak::Frostglas);
        h.svara(id, SCHOOL, Svar::Lamna, &vid(SCHOOL)).unwrap();
        assert!(h.kar[&id].d.journal.aktiva.is_empty());
        for svar in [Svar::Ta, Svar::Lamna, Svar::Varor] { assert_eq!(h.svara(id, ARCHIVE, svar, &vid(ARCHIVE)), Err("arbete_forbi")); }
        assert_eq!(h.bok.har(id as i64, Sak::Frostglas), glass);
        // The choice is in the saved journal and no chapter claims a lantern.
        h.spola();
        let saved: String = h.bok.db.query_row("SELECT data FROM kar WHERE id=?", [id], |r| r.get(0)).unwrap();
        h.lagg_kar(id, las_kar(&saved).unwrap());
        assert_eq!(h.svara(id, ARCHIVE, Svar::Ta, &vid(ARCHIVE)), Err("arbete_forbi"));
        h.svara(id, 61, Svar::Ta, &vid(61)).unwrap();
        assert!(h.saml.fyrar.is_empty());
        // An errand between two homes counts once towards their trust.
        h.kar.get_mut(&id).unwrap().d.journal.klara.push(0);
        let before = h.saml.par;
        for nr in [0, 1] { h.notera(id, Spar::Motte(nr)); }
        h.svara(id, ERRANDS, Svar::Ta, &vid(ERRANDS)).unwrap();
        assert!(h.ge(2, id, &[(Sak::Vass, 2)], "test"));
        h.svara(id, ERRANDS, Svar::Lamna, &vid(ERRANDS)).unwrap();
        assert!(h.svara(id, ERRANDS, Svar::Lamna, &vid(ERRANDS)).is_err());
        assert!((h.saml.par[0] - before[0] - 0.6).abs() < 1e-4);
        assert_eq!(h.saml.par[1..], before[1..]);
    }

    #[test]
    fn saddle_pay_survives_abandonment_reload_and_a_second_rider() {
        use karna::uppdrag::saddle::FIRST;
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let nr = FIRST + 2;
        let here = vid(nr);
        for (id, choice, coins, soup) in [(71, Svar::Lamna, 22, 0), (72, Svar::Varor, 0, 2)] {
            h.bok.db.execute("INSERT INTO kar(id) VALUES(?)", [id]).unwrap();
            h.lagg_kar(id, Data::default());
            for event in [Spar::Ritt, Spar::Worksite(133), Spar::Motte(nr)] {
                h.notera(id, event);
            }
            h.svara(id, nr, Svar::Ta, &here).unwrap();
            assert!(h.ge(id, id, &[(Sak::Tra, 1)], "runner"));
            assert_eq!(h.svara(id, nr, choice, &here), Err("arbete_saknas"));
            assert_eq!(h.bok.har(id as i64, Sak::Tra), 1);
            h.svara(id, nr, Svar::Avsta, &here).unwrap();
            h.notera(id, Spar::Worksite(132));
            h.spola();
            let saved: String = h.bok.db.query_row("SELECT data FROM kar WHERE id=?", [id], |r| r.get(0)).unwrap();
            h.lagg_kar(id, las_kar(&saved).unwrap());
            assert!(h.kar[&id].d.journal.aktiva.is_empty());
            h.svara(id, nr, Svar::Ta, &here).unwrap();
            assert_eq!(h.svara(id, nr, choice, &vid(FIRST)), Err("for_langt"));
            h.svara(id, nr, choice, &here).unwrap();
            h.spola();
            for again in [Svar::Lamna, Svar::Varor] {
                assert_eq!(h.svara(id, nr, again, &here), Err("arbete_klart"));
            }
            assert_eq!(h.bok.har(id as i64, Sak::Tra), 0);
            assert_eq!(h.bok.har(id as i64, Sak::Bris), coins);
            assert_eq!(h.bok.har(id as i64, Sak::Varmsoppa), soup);
        }
        let world: Samhalle = serde_json::from_str(&h.bok.las("samhalle").unwrap()).unwrap();
        assert_eq!(world.fyrar, [nr]);
    }

    #[test]
    fn school_evidence_survives_reload_and_both_witnesses_are_paid_once() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let n = karna::varld::school::JOB;
        for (id, trace) in [(27, Spar::BellRope), (28, Spar::SchoolSeat)] {
            let mut original = Data::default();
            original.journal.se(trace);
            let restored = serde_json::from_slice(&serde_json::to_vec(&original).unwrap()).unwrap();
            h.lagg_kar(id, restored);
            h.notera(id, Spar::Motte(n));
            h.svara(id, n, Svar::Ta, &vid(n)).unwrap();
            assert!(h.svara(id, n, Svar::Lamna, &vid(n)).is_err());
            h.svara(id, n, Svar::Avsta, &vid(n)).unwrap();
            h.notera(id, Spar::GateRail);
            h.svara(id, n, Svar::Ta, &vid(n)).unwrap();
            let balance = h.bok.har(id as i64, Sak::Bris);
            h.svara(id, n, Svar::Lamna, &vid(n)).unwrap();
            h.spola();
            assert!(h.svara(id, n, Svar::Varor, &vid(n)).is_err());
            assert_eq!(h.bok.har(id as i64, Sak::Bris), balance + 46);
            assert_eq!(h.kar[&id].d.journal.klara, [n]);
            assert_eq!(h.saml.fyrar, [n]);
        }
    }

    #[test]
    fn shoal_visitors_keep_their_evidence_and_share_one_light() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let place = vid(38);
        for (id, trace, pay, coins, glass) in [
            (41, SHOAL_SWIM, Svar::Lamna, 26, 0),
            (42, SHOAL_ICE, Svar::Varor, 0, 2),
        ] {
            h.bok.db.execute("INSERT INTO kar(id) VALUES(?)", [id]).unwrap();
            h.lagg_kar(id, Data::default());
            h.notera(id, Spar::Motte(38));
            h.svara(id, 38, Svar::Ta, &place).unwrap();
            assert_eq!(h.svara(id, 38, pay, &place), Err("arbete_saknas"));
            h.notera(id, trace);
            h.svara(id, 38, Svar::Avsta, &place).unwrap();
            h.spola();
            let saved: String = h.bok.db.query_row("SELECT data FROM kar WHERE id=?", [id], |r| r.get(0)).unwrap();
            h.lagg_kar(id, las_kar(&saved).unwrap());
            assert!(h.kar[&id].d.journal.aktiva.is_empty());
            h.svara(id, 38, Svar::Ta, &place).unwrap();
            h.svara(id, 38, pay, &place).unwrap();
            h.spola();
            for choice in [Svar::Lamna, Svar::Varor] {
                assert_eq!(h.svara(id, 38, choice, &place), Err("arbete_klart"));
            }
            assert_eq!(h.bok.har(id as i64, Sak::Bris), coins);
            assert_eq!(h.bok.har(id as i64, Sak::Frostglas), glass);
            assert_eq!(h.kar[&id].d.journal.klara, [38]);
        }
        let saved: Samhalle = serde_json::from_str(&h.bok.las("samhalle").unwrap()).unwrap();
        assert_eq!(saved.fyrar, [38]);
    }

    #[test]
    fn pearwood_shares_the_net_and_preserves_a_late_swimmers_own_pay() {
        use karna::uppdrag::waterline::{JOB, ORCHARD, records};
        let b = records(ORCHARD);
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        let here = vid(JOB);
        for (id, crossing, choice, coins, reeds) in [
            (91, b.deck, Svar::Lamna, 36, 0),
            (92, b.below, Svar::Varor, 0, 2),
        ] {
            h.bok.db.execute("INSERT INTO kar(id) VALUES(?)", [id]).unwrap();
            h.lagg_kar(id, Data::default());
            for first in [b.mouth, crossing, Spar::Vatten, records(1).spring, Spar::Motte(JOB)] {
                h.notera(id, first);
            }
            h.svara(id, JOB, Svar::Ta, &here).unwrap();
            assert_eq!(h.svara(id, JOB, choice, &here), Err("arbete_saknas"));
            h.svara(id, JOB, Svar::Avsta, &here).unwrap();
            h.notera(id, b.spring);
            h.spola();
            let saved: String = h.bok.db.query_row("SELECT data FROM kar WHERE id=?", [id], |r| r.get(0)).unwrap();
            h.lagg_kar(id, las_kar(&saved).unwrap());
            assert!(h.kar[&id].d.journal.aktiva.is_empty());
            h.svara(id, JOB, Svar::Ta, &here).unwrap();
            h.svara(id, JOB, choice, &here).unwrap();
            h.spola();
            for again in [Svar::Lamna, Svar::Varor] {
                assert_eq!(h.svara(id, JOB, again, &here), Err("arbete_klart"));
            }
            assert_eq!(h.bok.har(id as i64, Sak::Bris), coins);
            assert_eq!(h.bok.har(id as i64, Sak::Vass), reeds);
            let world: Samhalle = serde_json::from_str(&h.bok.las("samhalle").unwrap()).unwrap();
            assert_eq!(world.fyrar, [JOB]);
        }
    }

    #[test]
    fn tva_resenarer_ett_ljus_varsin_betalning() {
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        for id in [21, 33] {
            h.lagg_kar(id, Data::default());
            assert!(h.notera(id, Spar::Vatten));
            assert!(!h.notera(id, Spar::Vatten));
            let plats = vid(6);
            assert!(h.svara(id, 6, Svar::Ta, &plats).is_err());
            h.notera(id, Spar::Motte(6));
            h.svara(id, 6, Svar::Ta, &plats).unwrap();
            assert!(h.svara(id, 6, Svar::Lamna, &plats).is_err());
            assert!(h.ge(id, id, &[(Sak::Bar, 2)], "prov"));
            assert!(h.svara(id, 6, Svar::Lamna, &vid(0)).is_err());
            let mut annan = vid(6);
            annan.rum = 2;
            assert!(h.svara(id, 6, Svar::Varor, &annan).is_err());
            assert_eq!(h.bok.har(id as i64, Sak::Bar), 2);
            h.svara(
                id,
                6,
                if id == 21 { Svar::Lamna } else { Svar::Varor },
                &plats,
            )
            .unwrap();
            h.spola();
            assert_eq!(h.saml.fyrar, vec![6]);
            assert!(h.svara(id, 6, Svar::Varor, &plats).is_err());
            assert_eq!(h.bok.har(id as i64, Sak::Bar), 1);
            let d: Data =
                serde_json::from_slice(&serde_json::to_vec(&h.kar[&id].d).unwrap()).unwrap();
            assert_eq!(d.journal.klara, vec![6]);
            assert!(d.journal.aktiva.is_empty());
        }
        assert_eq!(h.bok.har(21, Sak::Bris), 6);
        assert_eq!(h.bok.har(33, Sak::Tra), 2);
        assert_eq!(h.bok.har(33, Sak::Bris), 0);
    }
    #[test]
    fn aldre_sparning_och_en_av_tva_vagar() {
        let mut v = serde_json::to_value(Data {
            pos: START,
            ..Default::default()
        })
        .unwrap();
        v.as_object_mut().unwrap().remove("journal");
        let d: Data = serde_json::from_value(v).unwrap();
        assert_eq!(d.pos, START);
        let mut h = Hjarta::ny(crate::val(0, ":memory:".into())).unwrap();
        h.lagg_kar(7, d);
        h.notera(7, Spar::Motte(5));
        h.notera(7, Spar::Motte(6));
        h.svara(7, 5, Svar::Ta, &vid(5)).unwrap();
        h.svara(7, 6, Svar::Ta, &vid(6)).unwrap();
        assert!(h.svara(7, 5, Svar::Lamna, &vid(5)).is_err());
        assert_eq!(h.kar[&7].d.journal.aktiva, vec![5, 6]);
        h.notera(7, Spar::Slag);
        h.svara(7, 5, Svar::Avsta, &vid(0)).unwrap();
        assert_eq!(h.kar[&7].d.journal.aktiva, vec![6]);
        h.svara(7, 5, Svar::Ta, &vid(5)).unwrap();
        h.svara(7, 5, Svar::Lamna, &vid(5)).unwrap();
        assert_eq!(h.bok.har(7, Sak::Bris), 8);
    }
}
