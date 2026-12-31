//! Wild contact and the first ride. The journey benchmark uses the same
//! grounded movement, body widths, obstacles and stamina as a live server.
use super::*;

impl Varelse {
    /// Also used by neighbouring cells. Measure the actual approach before
    /// the hand arrives, so tapping walk at full speed cannot silence a run.
    pub(super) fn quiet_approach(&self) -> bool {
        if self.attack.is_some() || self.st.brand > 0. || self.st.last()
            || self.ind.har(knapp::SPRING | knapp::SLAG | knapp::BRUKA)
            || self.sp.as_ref().is_some_and(|s| {
                s.slagvila > 0. || s.nere > 0. || s.fast != 0 || s.rider.is_some()
            })
        {
            return false;
        }
        let speed2 = vec2(self.k.vel.x, self.k.vel.z).length_squared();
        match self.k.lage {
            // A gentle analogue input and standing still both work.
            Lage::Mark => speed2 < 1.6 * 1.6
                && (self.ind.har(knapp::WALK) || self.ind.dir.length_squared() <= 0.36),
            Lage::Sim => speed2 < 1.6 * 1.6 && self.ind.dir.length_squared() <= 0.16,
            Lage::Glid => self.ind.har(knapp::HOPP) && self.ind.har(knapp::WALK)
                && self.k.luft >= 0.65 && self.k.ork > 0. && self.k.trott <= 0.
                && (-4.5..=-0.25).contains(&self.k.vel.y)
                && speed2 <= (kropp::TRIM + 3.).powi(2),
            _ => false,
        }
    }

    pub(super) fn take_saddle(&mut self, f: &Effekt, time: f64) {
        let (Some(s), Some(r)) = (self.sp.as_mut(), f.sort.def().rid) else { return };
        if r.tam && self.k.lage == Lage::Glid {
            // The rider's physics body now represents the animal. Land it
            // where the animal stood, without turning a dive into a charge.
            self.k.pos = f.knuff;
            self.k.vel = Vec3::ZERO;
            self.k.luft = 0.;
            self.k.lage = Lage::Mark;
            self.k.hoppade = true;
            if self.rum == 0 { s.utepos = self.k.pos; }
        }
        s.rider = Some((f.sort, f.skada));
        s.ridork = r.ork;
        s.tamjer = if r.tam && s.mer.tam != Some(f.sort) { 1. } else { 0. };
        self.nystat(time);
    }
}

fn facing(yaw: f32) -> Vec2 {
    vec2(yaw.sin(), yaw.cos())
}

pub(super) fn posture(s: &Spoke) -> Lage {
    Lage::fran((s.flaggor >> bitar::LAGE & 7) as u8)
}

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

    /// Wild animals remember an alarm after the runner has come to rest.
    /// Surveyed grazers keep their safe path, even when evading a runner.
    pub(super) fn read_approach(&mut self, e: &mut Varelse, routed: bool) -> bool {
        if e.agare != 0 || e.strid > 0. || e.st.brand > 0. || e.attack.is_some() {
            return false;
        }
        let (earshot, recovery) = match e.sort {
            Sort::Stenbagge => (4.8, 1.25),
            Sort::Vindlopare => (7., 1.5),
            Sort::Jattebock => (6., 2.5),
            _ => return false,
        };
        let mut nearest = earshot * earshot;
        let mut noise = None;
        let mut stalking = false;
        self.nara(e.rum, e.k.pos, earshot, |x| {
            let h = &x.s;
            if !matches!(h.sort, Sort::Spelare | Sort::Foljare) || h.hp <= 0. {
                return;
            }
            let d = h.pos - e.k.pos;
            if d.length_squared() >= nearest { return; }
            let side = vec2(d.x, d.z).normalize_or_zero();
            if h.quiet && (e.sort != Sort::Vindlopare || stalking || side.dot(facing(e.yaw)) >= -0.35) {
                return;
            }
            if !self.med(e.rum, e.k.pos, |o| {
                o.fri_sikt(e.k.pos + Vec3::Y, h.pos + Vec3::Y)
            }) {
                return;
            }
            if h.quiet {
                stalking = true;
            } else {
                nearest = d.length_squared();
                noise = Some((h.id, side));
            }
        });
        if let Some((id, toward)) = noise {
            if e.vakt <= 0. { self.ride_note(id, "ride_spooked", vec![]); }
            e.vakt = recovery;
            if let Some(team) = self.holds.remove(&e.id) {
                for h in team { self.ride_note(h, "ride_lost", vec![]); }
            }
            if e.sort == Sort::Vindlopare {
                // A startled bird breaks away from the party.
                if !routed {
                    e.ind.dir = -toward;
                    e.ind.knappar = 0;
                }
            } else {
                // The shell and horns turn to face the disturbance.
                e.ind = Indata::default();
                e.yaw = toward.x.atan2(toward.y);
            }
            return true;
        }
        if e.vakt > 0. {
            e.ind = Indata::default();
            return true;
        }
        // Ease the pace of a skittish grazer in a quiet tail approach.
        // Even a slow walking party needs to be able to close the gap.
        if stalking && e.sort == Sort::Vindlopare {
            e.ind.dir = e.ind.dir.clamp_length_max(0.1);
            return true;
        }
        false
    }

    /// Check both bodies against one simulation snapshot, even at a cell edge.
    fn hand(&self, a: &Spoke, id: u64) -> Option<Vec2> {
        let h = &self.syn_av(id)?.s;
        let delta = h.pos - a.pos;
        let reach = a.sort.def().r + 2.8;
        if h.rum != a.rum
            || h.hp <= 0.
            || !h.quiet
            || !matches!(h.sort, Sort::Spelare | Sort::Foljare)
            || h.stat.rider.is_some()
            || h.flaggor & (flagga::BRAND | flagga::FRUSEN | flagga::STEL | (3 << bitar::ATTACK))
                != 0
        {
            return None;
        }
        let side = vec2(delta.x, delta.z);
        match posture(h) {
            Lage::Glid => {
                let seat = a.sort.def().rid?.sits;
                if !(seat - 0.4..=seat + 1.1).contains(&delta.y)
                    || side.length_squared() > (a.sort.def().r + 0.9).powi(2)
                    || !self.med(a.rum, a.pos, |o| {
                        o.fri_sikt(a.pos + Vec3::Y * seat, h.pos + Vec3::Y * 0.5)
                    })
                {
                    return None;
                }
                // A glider's line of arrival defines the side it covers.
                return Some(-facing(h.yaw));
            }
            Lage::Mark => {}
            Lage::Sim if a.sort == Sort::Flotare => {}
            _ => return None,
        }
        if delta.length_squared() > reach * reach || delta.y.abs() > 1.8
            || !self.med(a.rum, a.pos, |o| o.fri_sikt(a.pos + Vec3::Y, h.pos + Vec3::Y))
        {
            return None;
        }
        if matches!(a.sort, Sort::Ragbock | Sort::Flotare) {
            Some(side.normalize_or_zero())
        } else {
            side.try_normalize()
        }
    }

    pub(super) fn release_holds(&mut self) {
        if self.holds.is_empty() {
            return;
        }
        let mut holds = std::mem::take(&mut self.holds);
        let mut released = Vec::new();
        holds.retain(|id, team| {
            let Some(a) = self.syn_av(*id).filter(|s| s.egen) else {
                return false;
            };
            if a.s.hp <= 0.
                || a.s.flaggor
                    & (flagga::BRAND | flagga::FRUSEN | flagga::STEL | (3 << bitar::ATTACK))
                    != 0
            {
                released.extend(team.iter().copied());
                return false;
            }
            team.retain(|h| {
                let keep = self.syn_av(*h).is_some_and(|x| posture(&x.s) == Lage::Mark)
                    && self.hand(&a.s, *h).is_some();
                if !keep { released.push(*h); }
                keep
            });
            !team.is_empty()
        });
        self.holds = holds;
        for id in released { self.ride_note(id, "ride_lost", vec![]); }
    }

    /// E reaches for this animal only. The last person to take a hold rides.
    pub(super) fn wild_contact(&mut self, e: &Varelse, id: u64) -> bool {
        let Some(r) = e.sort.def().rid.filter(|r| r.tam) else {
            return true;
        };
        if e.st.brand > 0. || e.st.last() || e.attack.is_some() || e.strid > 0. {
            self.ride_note(id, "ride_contact", vec![]);
            return false;
        }
        let Some(h) = self.syn_av(id) else { return false };
        let flying = posture(&h.s) == Lage::Glid;
        if !h.s.quiet || e.vakt > 0. {
            let key = if flying && !h.s.quiet { "ride_glide" } else { "ride_spooked" };
            self.ride_note(id, key, vec![]);
            return false;
        }
        let a = e.spoke();
        let Some(direction) = self.hand(&a, id) else {
            self.ride_note(id, if flying { "ride_glide" } else { "ride_contact" }, vec![]);
            return false;
        };
        // A first ride on a meadow grazer or swimmer is deliberately easy.
        if matches!(e.sort, Sort::Ragbock | Sort::Flotare) {
            return true;
        }
        let forward = direction.dot(facing(e.yaw));
        if e.sort == Sort::Stenbagge {
            if !flying && forward > 0.5 {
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
        if flying && team.len() + 1 < r.hjalp as usize {
            self.ride_note(id, "ride_anchor", vec![]);
        } else if team.is_empty() && forward > -0.35 {
            self.ride_note(id, "ride_rear", vec![]);
        } else if team.len() + 1 < r.hjalp as usize {
            let count = (team.len() + 1).to_string();
            for h in team.iter().copied().chain([id]) {
                self.ride_note(h, "ride_hold", vec![count.clone(), r.hjalp.to_string()]);
            }
        } else if !opposite || (e.sort == Sort::Jattebock && !(left && right)) {
            self.ride_note(id, "ride_flanks", vec![]);
        } else {
            return true;
        }
        // A failed pass cannot become a persistent airborne helper.
        if !flying && (!team.is_empty() || forward <= -0.35) {
            team.push(id);
        }
        if !team.is_empty() { self.holds.insert(e.id, team); }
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
        if (ram && speed > r.first_trot() + 0.5) || (wing && e.k.duns > 6.) {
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
            assert!(ordinary < run && fast < ordinary, "{sort:?} should save time even at a trot");
            assert!(fast < 0.70 * run, "{sort:?} saves less than 30% on a long road");
            if sort == Sort::Ragbock {
                assert!(fast < 0.45 * run && fast < 0.88 * ordinary);
            }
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

    fn heard(sim: &Sim, player: u64, key: &str) -> bool {
        sim.till.iter().any(|(id, msg)| {
            *id == player && matches!(msg, TillKlient::Sag { nyckel, .. } if nyckel == key)
        })
    }

    #[test]
    fn a_rushed_copperjaw_turns_and_needs_time_to_settle() {
        let mut sim = herd(Sort::Stenbagge, &[-Vec3::Z * 2.]);
        drive(&mut sim, 0, 3, Vec2::Y, knapp::SPRING);
        assert!(heard(&sim, 1, "ride_spooked"));
        assert!(facing(sim.v[1].yaw).dot(-Vec2::Y) > 0.9);
        drive(&mut sim, 0, 12, Vec2::ZERO, 0);
        tap(&mut sim, 0);
        assert!(sim.v[0].jaglage().rider.is_none());
        // Walk round to the side during the pause. A second attempt can
        // earn the saddle but still has to complete the ordinary first ride.
        drive(&mut sim, 0, 34, vec2(0.6, 0.8), knapp::WALK);
        drive(&mut sim, 0, 1, vec2(0.6, 0.8), knapp::WALK | knapp::ANVAND);
        assert_eq!(sim.v[0].jaglage().rider, Some(Sort::Stenbagge));
        assert_eq!(sim.v[0].jaglage().tamjer, 1.);
        assert_eq!(bonds(&sim), 0);
    }

    #[test]
    fn rare_herds_need_a_rear_hand_and_react_to_another_runner() {
        for sort in [Sort::Vindlopare, Sort::Jattebock] {
            let mut sim = herd(sort, &[2. * Vec3::Z, -2. * Vec3::Z]);
            tap(&mut sim, 0);
            assert!(heard(&sim, 1, "ride_rear"));
            assert!(sim.holds.is_empty());
            tap(&mut sim, 1);
            assert_eq!(sim.holds[&100], vec![2]);
            drive(&mut sim, 0, 5, -Vec2::Y, knapp::SPRING);
            assert!(sim.holds.is_empty());
            assert!(heard(&sim, 2, "ride_lost"));
            assert!(heard(&sim, 1, "ride_spooked"));
            let animal = &sim.v[sim.ix[&100]];
            if sort == Sort::Vindlopare {
                assert!(animal.k.vel.z < -0.5);
            } else {
                assert_eq!(animal.ind.dir, Vec2::ZERO);
            }
            assert_eq!(bonds(&sim), 0);
        }
    }

    fn fly_in(sim: &mut Sim, i: usize) {
        // Start in free air, then open a wing and steer to the actual back.
        let root = sim.v[sim.ix[&100]].k.pos;
        let k = &mut sim.v[i].k;
        k.lage = Lage::Luft;
        k.luft = 0.8;
        k.vel = vec3(0., -1.9, -8.);
        k.pos = root + vec3(0., 3.8, 6.8);
        let wing = knapp::HOPP | knapp::WALK;
        for _ in 0..30 {
            drive(sim, i, 1, -Vec2::Y, wing);
            let d = sim.v[i].k.pos - sim.v[sim.ix[&100]].k.pos;
            if d.z < 1. {
                assert_eq!(sim.v[i].k.lage, Lage::Glid);
                drive(sim, i, 1, -Vec2::Y, wing | knapp::ANVAND);
                return;
            }
        }
        panic!("missed the approach");
    }

    #[test]
    fn a_trimmed_descent_can_clear_the_horns_but_never_skips_helpers_or_training() {
        let mut sim = herd(Sort::Stenbagge, &[Vec3::Z * 2.]);
        let root = sim.v[1].k.pos;
        fly_in(&mut sim, 0);
        let rider = sim.v[0].jaglage();
        assert_eq!(rider.rider, Some(Sort::Stenbagge));
        assert!(rider.kropp.pos.distance(root) < 0.5);
        assert_eq!(rider.kropp.vel, Vec3::ZERO);
        assert_eq!(rider.tamjer, 1.);
        assert_eq!(bonds(&sim), 0);

        let mut solo = herd(Sort::Vindlopare, &[Vec3::Z * 2.]);
        fly_in(&mut solo, 0);
        assert!(heard(&solo, 1, "ride_anchor"));
        assert!(solo.holds.is_empty());
        assert!(solo.v[0].jaglage().rider.is_none());

        let mut team = herd(Sort::Vindlopare, &[-Vec3::Z * 2., Vec3::Z * 2.]);
        tap(&mut team, 0);
        fly_in(&mut team, 1);
        assert_eq!(team.v[1].jaglage().rider, Some(Sort::Vindlopare));
        assert!(team.holds.is_empty());
        assert_eq!(bonds(&team), 0);
    }

    #[test]
    fn a_dive_a_missed_pass_and_a_hop_are_not_a_glide_catch() {
        for (height, offset, speed, air) in [
            (2., 0., -9., 1.),
            (2., 2.5, -1.9, 1.),
            (1.4, 0., -1.9, 0.3),
            (2., 0., 1., 1.),
        ] {
            let mut sim = herd(Sort::Ragbock, &[vec3(offset, height, 0.)]);
            let k = &mut sim.v[0].k;
            k.lage = Lage::Glid;
            k.vel.y = speed;
            k.luft = air;
            drive(&mut sim, 0, 1, Vec2::Y, knapp::WALK | knapp::HOPP | knapp::ANVAND);
            assert!(sim.v[0].jaglage().rider.is_none());
            assert!(heard(&sim, 1, "ride_glide"));
        }
    }

    #[test]
    fn an_owner_never_has_more_than_one_mount_in_the_world() {
        let mut sim = herd(Sort::Ragbock, &[-Vec3::Z * 2.]);
        sim.v[0].sp.as_mut().unwrap().mer.tam = Some(Sort::Ragbock);
        let owned = |sim: &Sim| sim.v.iter().filter(|e| e.agare == 1).count();
        for _ in 0..4 {
            drive(&mut sim, 0, 2, Vec2::ZERO, knapp::VISSLA);
            drive(&mut sim, 0, 2, Vec2::ZERO, 0);
            assert_eq!(owned(&sim), 1);
        }
        assert!(sim.ix.contains_key(&100), "the wild one stays");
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
    fn a_partition_hides_runners_but_not_a_second_runner_in_the_open() {
        for sort in [Sort::Ragbock, Sort::Flotare, Sort::Vindlopare] {
            let mut sim = herd(sort, &[-2. * Vec3::Z]);
            let mut animal = sim.ta_bort(100).unwrap();
            sim.v[0].ind.knappar = knapp::SPRING;
            sim.lagg_till(Varelse::ny(101, Sort::Ranka, 0, pos(&sim, 1599.)));
            sim.bygg_syn();
            sim.tank_mob(&mut animal);
            // Ordinary wandering is allowed, fleeing is not.
            assert!(animal.ind.dir.length() < 0.4, "{sort:?}");
            assert!(!heard(&sim, 1, "ride_spooked"));

            let mut runner = player(2, pos(&sim, 1603.));
            runner.ind.knappar = knapp::SPRING;
            sim.lagg_till(runner);
            sim.bygg_syn();
            sim.tank_mob(&mut animal);
            assert!(animal.ind.dir.y < -0.9, "{sort:?}");
        }
    }

    #[test]
    fn stalking_through_a_partition_cannot_slow_a_skerrick() {
        let mut sim = herd(Sort::Vindlopare, &[-2. * Vec3::Z]);
        let mut bird = sim.ta_bort(100).unwrap();
        bird.ind.dir = Vec2::Y * 0.46;
        sim.v[0].ind.dir = Vec2::Y;
        sim.v[0].ind.knappar = knapp::WALK;
        sim.lagg_till(Varelse::ny(101, Sort::Ranka, 0, pos(&sim, 1599.)));
        sim.bygg_syn();
        assert!(!sim.read_approach(&mut bird, true));
        assert_eq!(bird.ind.dir, Vec2::Y * 0.46);
        sim.ta_bort(101);
        sim.bygg_syn();
        assert!(sim.read_approach(&mut bird, true));
        assert!((bird.ind.dir.y - 0.1).abs() < 0.001);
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
