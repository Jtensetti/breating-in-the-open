//! Wild contact and the first ride. The journey benchmark uses the same
//! grounded movement, body widths, obstacles and stamina as a live server.
use super::*;

impl Sim {
    pub(super) fn ride_note(&mut self, id: u64, key: &str, arg: Vec<String>) {
        self.till.push((
            id,
            TillKlient::Sag {
                nyckel: key.into(),
                arg,
            },
        ));
    }

    /// Check both bodies against one simulation snapshot, even at a cell edge.
    fn hand(&self, a: &Spoke, id: u64) -> Option<Vec2> {
        let h = &self.syn_av(id)?.s;
        let delta = h.pos - a.pos;
        let reach = a.sort.def().r + 2.8;
        if h.rum != a.rum
            || h.hp <= 0.
            || !matches!(h.sort, Sort::Spelare | Sort::Foljare)
            || h.stat.rider.is_some()
            || h.flaggor >> bitar::LAGE & 7 != Lage::Mark as u16
            || h.flaggor & (flagga::BRAND | flagga::FRUSEN | flagga::STEL | (3 << bitar::ATTACK))
                != 0
            || delta.length_squared() > reach * reach
            || delta.y.abs() > 1.8
            || !self.med(a.rum, a.pos, |o| {
                o.fri_sikt(a.pos + Vec3::Y, h.pos + Vec3::Y)
            })
        {
            return None;
        }
        vec2(delta.x, delta.z).try_normalize()
    }

    pub(super) fn release_holds(&mut self) {
        if self.holds.is_empty() {
            return;
        }
        let mut holds = std::mem::take(&mut self.holds);
        holds.retain(|id, team| {
            let Some(a) = self.syn_av(*id).filter(|s| s.egen) else {
                return false;
            };
            if a.s.hp <= 0.
                || a.s.flaggor
                    & (flagga::BRAND | flagga::FRUSEN | flagga::STEL | (3 << bitar::ATTACK))
                    != 0
            {
                return false;
            }
            team.retain(|h| self.hand(&a.s, *h).is_some());
            !team.is_empty()
        });
        self.holds = holds;
    }

    /// E reaches for this animal only. The last person to take a hold rides.
    pub(super) fn wild_contact(&mut self, e: &Varelse, id: u64) -> bool {
        let Some(r) = e.sort.def().rid.filter(|r| r.tam) else {
            return true;
        };
        if e.st.brand > 0. || e.st.last() || e.attack.is_some() {
            self.ride_note(id, "ride_contact", vec![]);
            return false;
        }
        // A first ride on a meadow grazer or swimmer is deliberately easy.
        if matches!(e.sort, Sort::Ragbock | Sort::Flotare) {
            return true;
        }
        let a = e.spoke();
        let Some(direction) = self.hand(&a, id) else {
            self.ride_note(id, "ride_contact", vec![]);
            return false;
        };
        if e.sort == Sort::Stenbagge {
            if direction.dot(vec2(e.yaw.sin(), e.yaw.cos())) > 0.5 {
                self.ride_note(id, "ride_side", vec![]);
                return false;
            }
            return true;
        }

        // Releasing one animal to take another never leaves an extra helper.
        self.holds.retain(|_, team| {
            team.retain(|&h| h != id);
            !team.is_empty()
        });
        let mut team = self.holds.remove(&e.id).unwrap_or_default();
        let mut opposite = false;
        let mut left = false;
        let mut right = false;
        team.retain(|h| {
            let Some(side) = self.hand(&a, *h) else {
                return false;
            };
            let dot = direction.dot(side);
            opposite |= dot < -0.25;
            let side_force = direction.perp_dot(side);
            left |= side_force < -0.5;
            right |= side_force > 0.5;
            true
        });
        team.push(id);
        if team.len() < r.hjalp as usize {
            self.ride_note(
                id,
                "ride_hold",
                vec![team.len().to_string(), r.hjalp.to_string()],
            );
        } else if !opposite || (e.sort == Sort::Jattebock && !(left && right)) {
            self.ride_note(id, "ride_flanks", vec![]);
        } else {
            return true;
        }
        self.holds.insert(e.id, team);
        false
    }

    /// Remaining distance, normalised for the existing client progress field.
    /// Credit only displacement along the player's input. Drifting in wind,
    /// waiting, being knocked back and walking into a wall cannot train a mount.
    pub(super) fn first_ride(&mut self, e: &Varelse, s: &mut Sp, sort: Sort, before: Vec3) {
        let metres = match sort {
            Sort::Ragbock => 6.,
            Sort::Stenbagge => 16.,
            Sort::Flotare => 8.,
            Sort::Vindlopare => 8.,
            Sort::Jattebock => 24.,
            _ => return,
        };
        let ram = matches!(sort, Sort::Stenbagge | Sort::Jattebock);
        let wing = sort == Sort::Vindlopare;
        let speed = vec2(e.k.vel.x, e.k.vel.z).length();
        let r = sort.def().rid.unwrap();
        if (ram && speed > r.ga + 0.5) || (wing && e.k.duns > 6.) {
            if s.tamjer < 1. || e.k.duns > 6. {
                self.ride_note(e.id, "ride_rush", vec![]);
            }
            s.tamjer = 1.;
            return;
        }
        if e.st.last() || s.nere > 0. || e.st.brand > 0. || s.slagvila > 0. {
            return;
        }
        if !wing && e.k.lage != Lage::Mark && !(sort == Sort::Flotare && e.k.lage == Lage::Sim) {
            return;
        }
        const FINISH: f32 = 0.01;
        if s.tamjer > FINISH && (!wing || e.k.lage == Lage::Glid) {
            let d = e.k.pos - before;
            let made = vec2(d.x, d.z)
                .dot(e.ind.dir.normalize_or_zero())
                .clamp(0., r.spring * DT);
            s.tamjer = (s.tamjer - made * (1. - FINISH) / metres).max(FINISH);
        }
        if s.tamjer > FINISH
            || (ram && (speed > 0.5 || e.ind.dir != Vec2::ZERO))
            || (wing && e.k.lage != Lage::Mark)
        {
            return;
        }
        s.tamjer = 0.;
        self.op.push(Op::Tamjd { id: e.id, sort });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn old_kettle_to_greasewater_by_road() {
        let v = Varld::ny();
        let mut route = karna::varld::foundry::LANE.to_vec();
        route.extend(INLAND_TRAIL.map(|q| vec2(-q.y, q.x)));
        route.push(YTTRE[6].mitt);
        let distance = route.windows(2).map(|w| w[0].distance(w[1])).sum::<f32>();
        let travel = |rider: Option<Sort>, gait: u16| {
            let fy = fysik(&JagLage {
                rider,
                maxork: av_fron(0).2,
                orkfaktor: 1.,
                ..Default::default()
            });
            let p = route[0];
            let mut k = Kropp {
                pos: vec3(p.x, v.hojd(p.x, p.y, false), p.y),
                ork: fy.maxork,
                ..Default::default()
            };
            let mut o = Omgivning {
                varld: &v,
                rum: &Rum::Varld,
                tid: 0.,
                extra: &[],
                falt: &|_, _| None,
                borta: &|_| false,
            };
            let mut steps = 0;
            let mut length = 0.;
            for target in &route[1..] {
                for _ in 0..((target.distance(vec2(k.pos.x, k.pos.z)) + 15.) / kropp::WALK / DT)
                    .ceil() as usize
                {
                    let before = vec2(k.pos.x, k.pos.z);
                    let d = *target - before;
                    if d.length() < 0.6 {
                        break;
                    }
                    let ind = Indata {
                        dir: d.normalize(),
                        knappar: gait,
                        ..Default::default()
                    };
                    kropp::steg(&mut k, &fy, &ind, &o, false, DT);
                    steps += 1;
                    o.tid = steps as f64 * DT as f64;
                    length += before.distance(vec2(k.pos.x, k.pos.z));
                    if steps % 90 == 0 {
                        v.glom(k.pos, 260.);
                    }
                    assert!(
                        matches!(k.lage, Lage::Mark | Lage::Luft),
                        "{rider:?} {:?}",
                        k.pos
                    );
                }
                assert!(
                    target.distance(vec2(k.pos.x, k.pos.z)) < 0.6,
                    "{rider:?} stuck {:?} to {target:?}",
                    k.pos
                );
            }
            assert!((length - distance).abs() < 10.);
            let seconds = steps as f32 * DT;
            eprintln!(
                "{rider:?} gait={gait} {length:.1}m in {seconds:.1}s ({:.2} m/s)",
                length / seconds
            );
            seconds
        };
        let walk = travel(None, knapp::WALK);
        let jog = travel(None, 0);
        let run = travel(None, knapp::SPRING);
        assert!(run < jog && jog < walk);
        assert!((walk - distance / kropp::WALK).abs() < 3.);
        assert!((jog - distance / kropp::JOG).abs() < 3.);
        assert!(
            run > distance / 4.0,
            "holding sprint must still require recovery"
        );
        for sort in [
            Sort::Ragbock,
            Sort::Stenbagge,
            Sort::Flotare,
            Sort::Vindlopare,
            Sort::Jattebock,
        ] {
            let ordinary = travel(Some(sort), 0);
            let fast = travel(Some(sort), knapp::SPRING);
            assert!(fast < ordinary && fast < walk);
        }
    }

    fn player(id: u64, pos: Vec3) -> Varelse {
        let mut e = Varelse::ny(id, Sort::Spelare, 0, pos);
        e.sp = Some(Box::new(Sp::ny(
            JagMer {
                valt: true,
                ..Default::default()
            },
            1,
            2,
            3,
        )));
        e.nystat(0.);
        e
    }

    fn pos(sim: &Sim, z: f32) -> Vec3 {
        vec3(0., sim.varld.hojd(0., z, false), z)
    }

    #[test]
    fn approach_on_the_south_road() {
        for sort in [Sort::Ragbock, Sort::Stenbagge, Sort::Flotare] {
            let mut sim = Sim::ny(0);
            sim.lagg_till(player(1, pos(&sim, 1600.)));
            sim.lagg_till(Varelse::ny(2, sort, 0, pos(&sim, 1620.)));
            for t in 0..600 {
                let d = sim.v[1].k.pos - sim.v[0].k.pos;
                sim.v[0].ind = Indata {
                    dir: vec2(d.x, d.z).normalize_or_zero(),
                    knappar: (if d.length() > 7. {
                        knapp::SPRING
                    } else {
                        knapp::WALK
                    }) | if t % 2 == 0 && d.length() < 2.7 + sort.def().r {
                        knapp::ANVAND
                    } else {
                        0
                    },
                    ..Default::default()
                };
                sim.steg();
                if sim.v[0].jaglage().rider == Some(sort) {
                    break;
                }
            }
            eprintln!(
                "{sort:?} from 20 m: {:.2}s at {:?}",
                sim.tid, sim.v[0].k.pos
            );
            assert_eq!(sim.v[0].jaglage().rider, Some(sort));
        }
    }

    fn herd(sort: Sort, offsets: &[Vec3]) -> Sim {
        let mut sim = Sim::ny(0);
        let root = pos(&sim, 1600.);
        for (i, d) in offsets.iter().enumerate() {
            sim.lagg_till(player(i as u64 + 1, root + *d));
        }
        sim.lagg_till(Varelse::ny(100, sort, 0, root));
        sim
    }

    fn tap(sim: &mut Sim, i: usize) {
        let id = sim.v[i].id;
        sim.v[i].ind.knappar = knapp::ANVAND;
        sim.steg();
        sim.v[sim.ix[&id]].ind.knappar = 0;
        sim.steg();
    }

    fn bonds(sim: &Sim) -> usize {
        sim.op
            .iter()
            .filter(|o| matches!(o, Op::Tamjd { .. }))
            .count()
    }

    fn drive(sim: &mut Sim, i: usize, steps: usize, dir: Vec2, knappar: u16) {
        sim.v[i].ind = Indata {
            dir,
            knappar,
            ..Default::default()
        };
        for _ in 0..steps {
            sim.steg();
        }
    }

    #[test]
    fn idle_or_fighting_never_earns_a_mount() {
        for sort in [Sort::Ragbock, Sort::Flotare, Sort::Stenbagge] {
            let mut sim = herd(sort, &[-Vec3::Z * 2.]);
            tap(&mut sim, 0);
            assert_eq!(sim.v[0].jaglage().rider, Some(sort));
            drive(&mut sim, 0, 210, Vec2::ZERO, 0);
            assert_eq!(sim.v[0].jaglage().tamjer, 1.);
            assert_eq!(bonds(&sim), 0);
            drive(&mut sim, 0, 160, Vec2::Y, 0);
            if sort == Sort::Stenbagge {
                assert_eq!(bonds(&sim), 0);
                assert_eq!(sim.v[0].jaglage().tamjer, 0.01);
                drive(&mut sim, 0, 20, Vec2::Y, knapp::SPRING);
                assert_eq!(sim.v[0].jaglage().tamjer, 1.);
                drive(&mut sim, 0, 160, Vec2::Y, 0);
                drive(&mut sim, 0, 30, Vec2::ZERO, 0);
            }
            assert_eq!(sim.v[0].jaglage().tamjer, 0.);
            assert_eq!(bonds(&sim), 1);
        }
        let mut sim = herd(Sort::Stenbagge, &[Vec3::Z * 2.]);
        tap(&mut sim, 0);
        assert!(sim.v[0].jaglage().rider.is_none());
        assert!(
            sim.till
                .iter()
                .any(|(_, m)| matches!(m,TillKlient::Sag{nyckel,..} if nyckel=="ride_side"))
        );
        sim.v[0].k.pos -= 4. * Vec3::Z;
        sim.v[0].ind.knappar = knapp::SLAG | knapp::ANVAND;
        sim.steg();
        assert!(sim.v[0].jaglage().rider.is_none());
    }

    #[test]
    fn handlers_must_reach_from_opposite_sides_and_stay_in_contact() {
        let mut sim = herd(Sort::Vindlopare, &[-2. * Vec3::Z, -1.5 * Vec3::Z]);
        tap(&mut sim, 0);
        tap(&mut sim, 0);
        assert_eq!(sim.holds[&100].len(), 1);
        tap(&mut sim, 1);
        assert!(sim.v[1].jaglage().rider.is_none());
        assert!(
            sim.till
                .iter()
                .any(|(_, m)| matches!(m,TillKlient::Sag{nyckel,..} if nyckel=="ride_flanks"))
        );
        sim.v[0].k.pos += 20. * Vec3::X;
        sim.steg();
        assert_eq!(sim.holds[&100], vec![2]);
        sim.v[1].st.brand = 1.;
        sim.steg();
        assert!(sim.holds.is_empty());
    }

    #[test]
    fn skerrick_needs_a_steered_glide_and_a_gentle_landing() {
        let mut sim = herd(Sort::Vindlopare, &[-2. * Vec3::Z, 2. * Vec3::Z]);
        tap(&mut sim, 0);
        assert!(sim.v[0].jaglage().rider.is_none());
        tap(&mut sim, 1);
        assert_eq!(sim.v[1].jaglage().rider, Some(Sort::Vindlopare));
        drive(&mut sim, 1, 60, Vec2::Y, 0);
        assert_eq!(sim.v[1].jaglage().tamjer, 1.);
        for _ in 0..120 {
            drive(&mut sim, 1, 1, Vec2::Y, knapp::HOPP);
            if sim.v[1].jaglage().tamjer == 0.01 {
                break;
            }
        }
        assert_eq!(sim.v[1].k.lage, Lage::Glid);
        assert_eq!(bonds(&sim), 0);
        drive(&mut sim, 1, 90, Vec2::Y, knapp::HOPP);
        assert_eq!(sim.v[1].k.lage, Lage::Mark);
        assert_eq!(bonds(&sim), 1);
    }

    #[test]
    fn bellowram_requires_five_hands_then_a_run_and_stop() {
        let mut sim = herd(
            Sort::Jattebock,
            &[
                -Vec3::Z * 2.,
                Vec3::X * 2.,
                -Vec3::X * 2.,
                vec3(1., 0., -2.),
                Vec3::Z * 2.,
            ],
        );
        for i in 0..4 {
            tap(&mut sim, i);
            assert!(sim.v[i].jaglage().rider.is_none());
        }
        tap(&mut sim, 4);
        assert_eq!(sim.v[4].jaglage().rider, Some(Sort::Jattebock));
        assert!(sim.holds.is_empty());
        drive(&mut sim, 4, 195, Vec2::Y, 0);
        assert_eq!(bonds(&sim), 0);
        drive(&mut sim, 4, 15, Vec2::ZERO, 0);
        assert_eq!(bonds(&sim), 1);
        assert!(sim.op.iter().any(|o| matches!(
            o,
            Op::Tamjd {
                id: 5,
                sort: Sort::Jattebock
            }
        )));
    }

    #[test]
    fn owned_and_temporary_rides_keep_their_rules() {
        let mut sim = herd(Sort::Jattebock, &[-2. * Vec3::Z]);
        sim.v[1].agare = 1;
        sim.v[0].sp.as_mut().unwrap().mer.tam = Some(Sort::Jattebock);
        tap(&mut sim, 0);
        assert_eq!(sim.v[0].jaglage().rider, Some(Sort::Jattebock));
        assert_eq!(sim.v[0].jaglage().tamjer, 0.);
        for sort in [Sort::Buse, Sort::Stenrygg, Sort::Sandval] {
            let mut sim = herd(sort, &[-2. * Vec3::Z]);
            tap(&mut sim, 0);
            assert_eq!(sim.v[0].jaglage().rider, Some(sort));
            let steps = (sort.def().rid.unwrap().ork / DT).round() as usize;
            drive(&mut sim, 0, steps - 3, Vec2::ZERO, 0);
            assert_eq!(sim.v[0].jaglage().rider, Some(sort));
            drive(&mut sim, 0, 5, Vec2::ZERO, 0);
            assert!(sim.v[0].jaglage().rider.is_none());
            assert_eq!(bonds(&sim), 0);
        }
        let mut sim = herd(Sort::Urandan, &[-Vec3::Z * 2.]);
        sim.v[1].oppen = 2.;
        tap(&mut sim, 0);
        assert_eq!(sim.v[0].jaglage().fast, 100);
        assert!(sim.v[0].jaglage().rider.is_none());
        assert_eq!(bonds(&sim), 0);
    }

    #[test]
    fn dropping_the_wing_early_loses_progress() {
        let mut sim = herd(Sort::Vindlopare, &[-2. * Vec3::Z, 2. * Vec3::Z]);
        tap(&mut sim, 0);
        tap(&mut sim, 1);
        for _ in 0..90 {
            drive(&mut sim, 1, 1, Vec2::Y, knapp::HOPP);
            if sim.v[1].jaglage().tamjer < 0.7 {
                break;
            }
        }
        assert!(sim.v[1].jaglage().tamjer < 0.7);
        drive(&mut sim, 1, 45, Vec2::Y, 0);
        assert_eq!(sim.v[1].k.lage, Lage::Mark);
        assert_eq!(sim.v[1].jaglage().tamjer, 1.);
        assert_eq!(bonds(&sim), 0);
        assert!(
            sim.till
                .iter()
                .any(|(_, m)| matches!(m,TillKlient::Sag{nyckel,..} if nyckel=="ride_rush"))
        );
    }

    #[test]
    fn partition_blocks_a_hand_and_remote_helpers_still_count() {
        let mut sim = herd(Sort::Vindlopare, &[-2. * Vec3::Z, 2. * Vec3::Z]);
        let remote = sim.ta_bort(1).unwrap();
        sim.spoken.insert(1, (remote.spoke(), 2, 0.));
        sim.lagg_till(Varelse::ny(101, Sort::Ranka, 0, pos(&sim, 1599.)));
        let mut hold = Effekt::ny(100, &remote);
        hold.kraft = 2.;
        hold.lyft = true;
        sim.eff.push(hold.clone());
        sim.steg();
        assert!(sim.holds.is_empty());
        sim.ta_bort(101);
        sim.eff.push(hold);
        sim.steg();
        assert_eq!(sim.holds[&100], vec![1]);
        let i = sim.ix[&2];
        tap(&mut sim, i);
        assert_eq!(sim.v[sim.ix[&2]].jaglage().rider, Some(Sort::Vindlopare));
    }
}
