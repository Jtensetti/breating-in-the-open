//! Cooperation in enclosed rooms. At each step the owner of the room checks
//! that every hand still belongs to a living body within reach.
use super::*;

pub(super) struct Lagereld {
    pub(super) pos: Vec3,
    avd: usize,
    besokt: bool,
}
impl Lagereld {
    pub(super) fn i_rum(i: &Instans) -> Vec<Self> {
        i.kallor()
            .filter(|(el, _)| *el == El::Eld)
            .map(|(_, pos)| Self {
                avd: i.avdelning(i.vid(pos.x, pos.z).1) as usize,
                pos,
                besokt: false,
            })
            .collect()
    }
}

impl Sim {
    /// Only a human can reach a new fire for the group. The fire is secured
    /// only when everything up to and including its section is cleared.
    pub(super) fn sakra_eld(&mut self, rum: u32, kvar: &[bool; 16]) {
        let r = self.rum.get_mut(&rum).unwrap();
        let fore = r.sista_eld;
        let mut avd = fore.map(|n| r.eldar[n].avd);
        for (n, eld) in r.eldar.iter_mut().enumerate() {
            if avd.is_some_and(|a| a >= eld.avd) {
                continue;
            }
            eld.besokt |= self.v.iter().any(|e| {
                e.rum == rum
                    && e.spelare()
                    && e.hp > 0.
                    && e.k.pos.distance_squared(eld.pos) < 4.2 * 4.2
            });
            if eld.besokt && !kvar[..=eld.avd].iter().any(|b| *b) {
                r.sista_eld = Some(n);
                avd = Some(eld.avd);
            }
        }
        if fore != r.sista_eld {
            self.meddela(rum, "saker_eld");
        }
    }

    pub(super) fn strale(&mut self, e: &Varelse, a: &Attack, r: f32, skada: f32) {
        let p = e.k.pos;
        // A raised shield turns the beam like a mirror. The angle decides where, never the role.
        let mut fran = p + Vec3::Y * 1.4;
        let mut dir = vec3(e.yaw.sin(), 0.0, e.yaw.cos());
        let (mut kvar, mut sist) = (r, e.id);
        let mut tagna: Vec<u64> = vec![];
        for _ in 0..3 {
            let mut slut = kvar;
            // fri_sikt tests only *between* two points. Over short
            // stretches the foremost point must be tested too.
            let mut hinder = vec![];
            for i in 1..=(kvar / 0.3).ceil() as i32 {
                let t = (i as f32 * 0.3).min(kvar);
                let q = fran + dir * t;
                if self.med(e.rum, q, |o| {
                    o.hinder(q, 0., &mut hinder);
                    q.y < o.mark(q) || hinder.iter().any(|h| q.y >= h.y0 && q.y <= h.y1)
                }) {
                    slut = t;
                    break;
                }
            }
            let mut m: Vec<(f32, u64, Option<Vec3>)> = vec![];
            self.nara(e.rum, fran, kvar, |x| {
                if x.s.id == sist || x.s.hp <= 0. || tagna.contains(&x.s.id) {
                    return;
                }
                let v = x.s.pos - (fran - Vec3::Y * 1.4);
                let t = v.dot(dir);
                if t > 0.0
                    && t < slut
                    && (v - dir * t).length() < 0.6 + x.s.sort.def().r
                    && v.y.abs() < 3.0
                {
                    let n = vec3(x.s.yaw.sin(), 0.0, x.s.yaw.cos());
                    m.push((
                        t,
                        x.s.id,
                        (x.s.flaggor & bitar::PARERAR != 0 && n.dot(-dir) > 0.35).then_some(n),
                    ));
                }
            });
            m.sort_by(|a, b| a.0.total_cmp(&b.0));
            let spegel = m.iter().find_map(|x| x.2.map(|n| (x.0, x.1, n)));
            let stopp = spegel.map_or(slut, |s| s.0);
            for x in m.iter().filter(|x| x.0 <= stopp) {
                let mut f = Effekt::ny(x.1, e);
                f.skada = skada;
                f.el = a.el;
                f.knuff = dir * 5.0;
                self.eff.push(f);
                tagna.push(x.1);
            }
            let till = fran + dir * stopp;
            self.handelse(e.rum, fran, e.id, Hande::Strale { fran, till });
            if let Some(el) = a.el {
                self.mote_element(e.rum, fran, till, 0.9, el);
            }
            let Some((t, id, n)) = spegel else { break };
            fran = till;
            dir = (dir - 2.0 * dir.dot(n) * n).normalize_or(-dir);
            kvar -= t;
            sist = id;
            if kvar < 1.0 {
                break;
            }
        }
    }
    pub(super) fn mote_element(&mut self, rum: u32, a: Vec3, b: Vec3, r: f32, el: El) -> bool {
        let Some((q, vad)) = self
            .rum
            .get_mut(&rum)
            .and_then(|x| x.mote.as_mut())
            .and_then(|m| m.element(a, b, r, el))
        else {
            return false;
        };
        if !matches!(vad, Handelse::Inget | Handelse::Knuff) {
            self.handelse(rum, q, 0, Hande::Small { pos: q, vad });
        }
        true
    }
    /// Damage brings the guardian of a Breath Pillar to its knees. Only air sets it free.
    pub(super) fn knaboj(&mut self, e: &mut Varelse) -> bool {
        if !e.sort.boss() {
            return false;
        }
        // Count the crews that gave the load when the room was opened.
        // Fallen teammates do not lower the demand in the middle of an attempt.
        let Some(r) = self.rum.get_mut(&e.rum) else {
            return false;
        };
        let Some(m) = r.mote.as_mut() else {
            return false;
        };
        if !m.knaboj(r.deltagare) {
            return false;
        }
        self.meddela(e.rum, "pelare_luft");
        e.hp = 1.0;
        e.attack = None;
        e.sparr = None;
        e.sparr_st = Default::default();
        e.oppen = 0.0;
        e.st = Default::default();
        e.st.stel = 0.3;
        true
    }
    pub(super) fn motesteg(&mut self) {
        let alla: Vec<u32> = self
            .rum
            .iter()
            .filter(|r| r.1.mote.is_some_and(|m| !m.klar))
            .map(|r| *r.0)
            .collect();
        for rum in alla {
            let mut m = self.rum[&rum].mote.unwrap();
            let fore = m;
            m.behall(|id| {
                self.ix.get(&id).is_some_and(|&i| {
                    let e = &self.v[i];
                    e.rum == rum && e.hp > 0. && !e.st.last() && fore.nar(id, e.k.pos)
                })
            });
            let nytt = m.steg();
            self.rum.get_mut(&rum).unwrap().mote = Some(m);
            if nytt == Nytt::Fri {
                self.rum.get_mut(&rum).unwrap().order.clear();
            }
            if let Some((q, _)) = m.axel() {
                if matches!(nytt, Nytt::Lossnade | Nytt::Kilad | Nytt::Fri) {
                    self.handelse(
                        rum,
                        q,
                        0,
                        Hande::Small {
                            pos: q,
                            vad: if nytt == Nytt::Kilad {
                                Handelse::Kross
                            } else {
                                Handelse::Bruten
                            },
                        },
                    );
                }
                if nytt == Nytt::Het {
                    if let Some(vem) = self.foljare(rum, q).first().map(|f| f.3.clone()) {
                        self.saga(rum, &vem, "sc06_a");
                    } else {
                        self.meddela(rum, "sc06_a");
                    }
                }
            }
            if nytt == Nytt::Kilad {
                self.meddela(rum, "vagn_kilad");
            }
            if nytt == Nytt::Reste {
                self.meddela(rum, "pelare_ater");
            }
            if !matches!(m.vad, karna::mote::Vad::Degel(_)) {
                continue;
            }
            if !m.oppen() && !matches!(nytt, Nytt::Reste | Nytt::Fri) {
                continue;
            }
            let Some(i) = self.v.iter().position(|e| e.rum == rum && e.sort.boss()) else {
                continue;
            };
            if m.oppen() {
                let e = &mut self.v[i];
                e.hp = 1.0;
                e.attack = None;
                e.st.brand = 0.0;
                e.st.stel = 0.3;
            }
            if nytt == Nytt::Reste {
                let e = &mut self.v[i];
                e.hp = e.maxhp * 0.35;
                e.sparr = Some(bossparr(e.sort));
                e.sparr_st = Default::default();
            }
            if nytt == Nytt::Fri {
                let mut v = std::mem::take(&mut self.v);
                self.dog(&mut v[i], None);
                self.v = v;
            }
        }
    }
    /// Living companions, nearest first: distance, id, place, name.
    fn foljare(&self, rum: u32, p: Vec3) -> Vec<(f32, u64, Vec3, String)> {
        let mut v: Vec<_> = self
            .syn
            .iter()
            .filter(|x| x.s.rum == rum && x.s.sort == Sort::Foljare && x.s.hp > 0.0)
            .map(|x| (x.s.pos.distance(p), x.s.id, x.s.pos, x.s.stat.namn.clone()))
            .collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        v
    }
    fn meddela(&mut self, rum: u32, nyckel: &str) {
        for x in self
            .syn
            .iter()
            .filter(|x| x.s.rum == rum && x.s.sort == Sort::Spelare)
        {
            self.till.push((
                x.s.id,
                TillKlient::Sag {
                    nyckel: nyckel.into(),
                    arg: vec![],
                },
            ));
        }
    }
    fn saga(&mut self, rum: u32, vem: &str, nyckel: &str) {
        let v: Vec<u64> = self
            .syn
            .iter()
            .filter(|x| x.s.rum == rum && x.s.sort == Sort::Spelare)
            .map(|x| x.s.id)
            .collect();
        for id in v {
            self.till.push((
                id,
                TillKlient::Tal {
                    vem: vem.into(),
                    nyckel: nyckel.into(),
                },
            ));
        }
    }
    pub(super) fn ge_order(&mut self, rum: u32, p: Vec3, yaw: f32) {
        let Some(m) = self.rum.get(&rum).and_then(|r| r.mote).filter(|m| !m.klar) else {
            return;
        };
        let v = self.foljare(rum, p);
        let Some(forst) = v.first().cloned() else {
            return;
        };
        let pekar = m.utpekad(p, yaw);
        if let Some(k) = pekar
            && m.hand[k] == 0
        {
            let f = v
                .iter()
                .find(|f| !matches!(self.rum[&rum].order.get(&f.1), Some(Order::Hall(_))))
                .unwrap_or(&forst)
                .clone();
            let Rum::Instans(i) = self.rum_av(rum) else {
                return;
            };
            let stangt: Vec<(i32, i32)> = self
                .syn
                .iter()
                .filter(|x| {
                    x.s.rum == rum && matches!(x.s.sort, Sort::Dorr | Sort::Ranka) && x.s.hp > 0.0
                })
                .map(|x| i.vid(x.s.pos.x, x.s.pos.z))
                .collect();
            if i.vag(f.2, m.plats[k], self.tid, |a, b| stangt.contains(&(a, b)))
                .is_none()
            {
                self.saga(rum, &f.3, "order_nar_inte");
                return;
            }
            let r = self.rum.get_mut(&rum).unwrap();
            if let Some(m) = r.mote.as_mut() {
                m.slapp(f.1);
            }
            r.order.retain(|_, o| *o != Order::Hall(k as u8));
            r.order.insert(f.1, Order::Hall(k as u8));
            self.saga(rum, &f.3, "order_hall");
            return;
        }
        let r = self.rum.get_mut(&rum).unwrap();
        let (vem, nyckel) = if let Some(f) = pekar.and_then(|k| v.iter().find(|f| f.1 == m.hand[k]))
        {
            r.order.insert(f.1, Order::Slapp);
            if let Some(m) = r.mote.as_mut() {
                m.slapp(f.1);
            }
            (f.3.clone(), "order_slapp")
        } else if r.order.is_empty() {
            r.order.insert(forst.1, Order::Fanga);
            (forst.3, "order_fanga")
        } else {
            if let Some(m) = r.mote.as_mut() {
                for f in &v {
                    m.slapp(f.1);
                }
            }
            r.order.clear();
            (forst.3, "order_folj")
        };
        self.saga(rum, &vem, nyckel);
    }
}

#[cfg(test)]
mod prov {
    use super::*;
    fn in_i(s: &mut Sim, id: u64, p: Vec3) {
        let mut e = Varelse::ny(id, Sort::Spelare, 7, p);
        e.sp = Some(Box::new(Sp::ny(
            JagMer {
                namn: format!("P{id}"),
                valt: true,
                ..Default::default()
            },
            1,
            2,
            3,
        )));
        e.rum = 7;
        e.nystat(0.0);
        e.hp = e.maxhp;
        s.lagg_till(e);
    }
    fn boss(s: &Sim) -> Option<u64> {
        s.v.iter().find(|e| e.sort.boss()).map(|e| e.id)
    }
    #[test]
    fn enorm_skada_befriar_aldrig_en_kvavd_pelare() {
        let mut s = Sim::ny(0);
        s.oppna_rum(7, 4, 8, 0, 0, 0);
        let m = s.rum[&7].mote.unwrap();
        let b = boss(&s).unwrap();
        for i in 0..8 {
            in_i(&mut s, 10 + i, m.plats[i as usize % 2]);
        }
        // Blows at every step, and a fire that would kill by itself
        for _ in 0..900 {
            if let Some(e) = s.v.iter_mut().find(|e| e.id == b) {
                e.st.brand = 5.0;
            }
            let fran = s.v.iter().find(|e| e.id == 10).unwrap().clone();
            let mut f = Effekt::ny(b, &fran);
            f.skada = 1e6;
            s.eff.push(f);
            s.steg();
            assert_eq!(boss(&s), Some(b));
            assert!(!s.op.iter().any(|o| matches!(o, Op::Klarat { .. })));
        }
    }
    #[test]
    fn tva_hallna_luckor_ger_luft_och_ett_slag_tappar_greppet() {
        let mut s = Sim::ny(0);
        s.oppna_rum(7, 4, 8, 0, 0, 0);
        let m = s.rum[&7].mote.unwrap();
        let b = boss(&s).unwrap();
        for i in 0..8 {
            in_i(&mut s, 10 + i, m.plats[i as usize % 2]);
        }
        s.steg();
        let fran = s.v.iter().find(|e| e.id == 10).unwrap().clone();
        let mut f = Effekt::ny(b, &fran);
        f.skada = 1e6;
        s.eff.push(f);
        s.steg();
        let tryck = |s: &mut Sim, id: u64, k: u16| {
            s.v.iter_mut().find(|e| e.id == id).unwrap().ind.knappar = k;
        };
        for id in [10, 11] {
            tryck(&mut s, id, knapp::ANVAND);
        }
        s.steg();
        assert_eq!(s.rum[&7].mote.unwrap().hallna(), 2);
        tryck(&mut s, 10, knapp::SLAG);
        s.steg();
        assert_eq!(s.rum[&7].mote.unwrap().hallna(), 1);
        tryck(&mut s, 10, 0);
        s.steg();
        tryck(&mut s, 10, knapp::ANVAND);
        for _ in 0..300 {
            s.steg();
        }
        assert_eq!(boss(&s), None);
    }
    #[test]
    fn sakrat_lager_kraver_besok_och_fri_avdelning() {
        let mut s = Sim::ny(0);
        s.oppna_rum(7, 0, 1, 0, 0, 0);
        let lagret = s.rum[&7].eldar[1].pos;
        in_i(&mut s, 10, lagret);
        s.bygg_syn();
        s.rumsteg();
        assert_eq!(s.rum[&7].sista_eld, None);
        let fran = s.rum[&7].eldar[0].pos;
        let spelare = s.ix[&10];
        s.v[spelare].k.pos = fran;
        for e in
            s.v.iter_mut()
                .filter(|e| e.avd <= 1 && (e.sort.def().lag == Lag::Kvav || e.sort.knut()))
        {
            e.hp = 0.;
        }
        s.rumsteg();
        assert_eq!(s.rum[&7].sista_eld, Some(1));
        s.v[spelare].hp = 0.;
        s.v[spelare].sp.as_mut().unwrap().nere = DT / 2.;
        s.steg();
        assert!(s.v[s.ix[&10]].k.pos.distance(lagret) < 1.5);
        assert!(s.rum[&7].mote.unwrap().bunden());
        assert!(!s.op.iter().any(|o| matches!(o, Op::Klarat { .. })));
    }
    #[test]
    fn skoldens_vinkel_styr_stralen_till_linan() {
        for (yaw, brinner) in [(-std::f32::consts::FRAC_PI_4, true), (0.0, false)] {
            let mut s = Sim::ny(0);
            s.oppna_rum(7, 0, 1, 0, 0, 0);
            let (vakt, spegel) = {
                let Rum::Instans(i) = &s.rum[&7].rum else {
                    panic!()
                };
                (i.mitt(15, 25), i.mitt(15, 23))
            };
            in_i(&mut s, 10, spegel);
            let e = s.v.iter_mut().find(|e| e.id == 10).unwrap();
            e.yaw = yaw;
            e.sp.as_mut().unwrap().parera = 0.3;
            s.bygg_syn();
            let mut v =
                s.v.iter()
                    .find(|e| e.sort == Sort::Stralare && e.k.pos == vakt)
                    .unwrap()
                    .clone();
            v.yaw = std::f32::consts::PI;
            s.anfall(&mut v, &Sort::Stralare.def().attacker[0]);
            let karna::mote::Vad::Vagn(w) = s.rum[&7].mote.unwrap().vad else {
                panic!()
            };
            assert_eq!(w.rep_st.brand > 0.0, brinner, "vinkel {yaw}");
        }
    }

    #[test]
    fn vagnen_ar_skydd_och_vaggen_stoppar_stralen() {
        let mut s = Sim::ny(0);
        s.oppna_rum(7, 0, 1, 0, 0, 0);
        let karna::mote::Vad::Vagn(v) = s.rum[&7].mote.unwrap().vad else {
            panic!()
        };
        in_i(&mut s, 10, v.fran - Vec3::X * 3.);
        in_i(&mut s, 11, v.fran - Vec3::Z * 9.);
        s.bygg_syn();
        let mut stralare = Varelse::ny(99, Sort::Stralare, 7, v.post);
        stralare.yaw = -std::f32::consts::FRAC_PI_2;
        s.anfall(&mut stralare, &Sort::Stralare.def().attacker[0]);
        assert!(!s.eff.iter().any(|f| f.mal == 10));
        stralare.k.pos = v.fran - Vec3::X * 3.;
        stralare.yaw = 3_f32.atan2(-9.);
        s.anfall(&mut stralare, &Sort::Stralare.def().attacker[0]);
        assert!(!s.eff.iter().any(|f| f.mal == 11));
    }

    #[test]
    fn foljaren_gar_fram_tar_en_lucka_och_slapper() {
        let mut s = Sim::ny(0);
        s.oppna_rum(7, 4, 1, 1, 0, 0);
        let m = s.rum[&7].mote.unwrap();
        let p = m.plats[0] + Vec3::X * 5.;
        in_i(&mut s, 10, p);
        let f = s.v.iter_mut().find(|e| e.sort == Sort::Foljare).unwrap();
        f.k.pos = p;
        let id = f.id;
        // Isolate the order from enemies. The collision map is unchanged.
        for e in s.v.iter_mut().filter(|e| e.sort.def().lag == Lag::Kvav) {
            e.st.stel = 45.;
        }
        s.bygg_syn();
        let yaw = -std::f32::consts::FRAC_PI_2;
        s.ge_order(7, p, yaw);
        let mut sist = p;
        for _ in 0..90 {
            s.steg();
            let q = s.v[s.ix[&id]].k.pos;
            assert!(sist.distance(q) < 0.4);
            sist = q;
        }
        assert_eq!(s.rum[&7].mote.unwrap().haller(id), Some(0));
        s.ge_order(7, p, yaw);
        assert_eq!(s.rum[&7].mote.unwrap().haller(id), None);
    }

    /// Each of the four halls ends with one named leader. The shield answers
    /// to its own element, comes back, and the chest waits for the leader.
    #[test]
    fn a_hall_ends_with_its_leader() {
        for (mall, l) in karna::instans::LEADERS.iter().enumerate() {
            let mut s = Sim::ny(0);
            s.oppna_rum(7, mall, 1, 0, 0, 0);
            let id = s.v.iter().find(|e| e.stat.namn == l.name).expect(l.name).id;
            let life = |s: &Sim| s.v.iter().find(|e| e.id == id).map_or(0., |e| e.hp);
            // Everybody else has already fallen.
            s.v.retain(|e| e.id == id || e.sort == Sort::Kista);
            s.ix = s.v.iter().enumerate().map(|(i, e)| (e.id, i)).collect();
            let at = s.v.iter().find(|e| e.id == id).unwrap().k.pos;
            in_i(&mut s, 10, at + Vec3::X * 6.);
            s.bygg_syn();
            let hit = |s: &mut Sim, el: Option<El>, skada: f32| {
                let from = s.v.iter().find(|e| e.id == 10).unwrap().clone();
                let mut f = Effekt::ny(id, &from);
                // An ordinary blow. A heavy one shatters ice, here as everywhere.
                (f.el, f.skada, f.tyngd) = (el, skada, 1.);
                s.eff.push(f);
                s.steg();
            };
            let shield = |s: &Sim| s.v.iter().find(|e| e.id == id).and_then(|e| e.sparr);
            let full = life(&s);
            hit(&mut s, None, 40.);
            assert!(shield(&s).is_some() && life(&s) > full - 8., "{} shrugs off a bare blow: {:?}, {} of {full}", l.name, shield(&s), life(&s));
            hit(&mut s, Some([El::Eld, El::Vatten, El::Vatten, El::Blixt][l.shield as usize]), 0.);
            if l.shield == 2 { hit(&mut s, None, 20.); }
            assert_eq!(shield(&s), None, "{} is open", l.name);
            let before = life(&s);
            hit(&mut s, None, 40.);
            assert!(life(&s) < before - 12., "{} takes the blow", l.name);
            for _ in 0..(11.5 * karna::HZ as f32) as usize { s.steg(); }
            assert_eq!(shield(&s), Some(l.shield), "{} closes again", l.name);

            let chest = s.v.iter().find(|e| e.sort == Sort::Kista).unwrap().id;
            let open = |s: &mut Sim| {
                s.bygg_syn();
                let me = s.v.iter().find(|e| e.id == 10).unwrap().clone();
                s.oppna_kista(&me, chest);
                s.rum[&7].klar
            };
            if let Some(m) = s.rum.get_mut(&7).unwrap().mote.as_mut() { m.klar = true; }
            assert!(!open(&mut s), "{} still guards the chest", l.name);
            s.v.iter_mut().find(|e| e.id == id).unwrap().hp = 0.;
            assert!(open(&mut s), "{} has fallen", l.name);
        }
    }
}
