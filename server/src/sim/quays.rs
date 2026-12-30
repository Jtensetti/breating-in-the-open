//! A freight quay has one set of steps by the lever. Reserve standing
//! positions in the simulation's actual processing order, across all groups.
use super::*;
use kropp::MANNISKA;
use std::sync::OnceLock;

pub(super) fn sheltered(room: u32, at: Vec3) -> bool {
    room == 0 && (freight_quay(at) || tryckficka(at))
}

// Staggered rows in binary fractions remain distinct even at 350 km.
// Keep a lane on the +Z side for travellers walking back to the lever.
fn positions() -> &'static [Vec3] {
    static POSITIONS: OnceLock<Vec<Vec3>> = OnceLock::new();
    POSITIONS.get_or_init(|| {
        let mut v = Vec::new();
        for row in -16..=16 {
            for col in -14..=14 {
                let x = (col as f32 + 0.5 * (row & 1) as f32) * 0.875;
                let z = row as f32 * 0.75;
                if z > 0. && x.abs() < 1.25 {
                    continue;
                }
                let delta = vec3(x, 0., z);
                if delta.length() < FICKA_R - MANNISKA.r - 0.05 {
                    v.push(delta);
                }
            }
        }
        v.sort_by(|a, b| a.length_squared().total_cmp(&b.length_squared()));
        v
    })
}

// The sight snapshot is immutable throughout a tick. The cursor also
// accounts for travellers who just arrived in this tick. Drop after use.
#[derive(Default)]
pub(super) struct Unloading {
    next: usize,
    reserved: HashMap<u64, Vec3>,
    occupied: Vec<(Vec3, f32)>,
    checked: Vec<Vec3>,
}

impl Unloading {
    fn place(&mut self, o: &Omgivning, lever: Vec3, id: u64) -> Vec3 {
        let mut obstacles = vec![];
        while let Some(&offset) = positions().get(self.next) {
            self.next += 1;
            let mut p = lever + offset;
            p.y = o.mark(p);
            if (p.y - lever.y).abs() > 2.
                || !freight_quay(p)
                || o.normal(p).y < 0.87
                || o.vatten(p) > p.y
                || o.marktyp(p) == Mark::Lava
                || matches!(
                    o.falt_vid(p.x, p.z),
                    Some(Falt::Eld | Falt::Kvav | Falt::Is)
                )
            {
                continue;
            }
            o.hinder(p, MANNISKA.r + 0.05, &mut obstacles);
            if obstacles
                .iter()
                .any(|h| h.y1 > p.y && h.y0 < p.y + MANNISKA.h)
            {
                continue;
            }
            self.checked.push(p);
            if self
                .occupied
                .iter()
                .all(|&(other, separation2)| (p - other).with_y(0.).length_squared() >= separation2)
            {
                return p;
            }
        }
        // Never spill an oversized crowd out of shelter or trap the last
        // party below. Only after exhausting the floor may bodies overlap.
        if self.checked.is_empty() {
            return lever;
        }
        self.checked[id as usize % self.checked.len()]
    }
}

impl Sim {
    pub(super) fn unload_at(&mut self, id: u64, lever: Vec3) -> Vec3 {
        if !freight_quay(lever) {
            return lever;
        }
        let key = lever.to_array().map(f32::to_bits);
        let mut group = self.unloading.remove(&key).unwrap_or_else(|| {
            let mut group = Unloading::default();
            self.nara(0, lever, FICKA_R + 4., |x| {
                let who = &x.s;
                if who.id == id || (who.pos.y - lever.y).abs() > 4. {
                    return;
                }
                let radius = who.stat.rider.unwrap_or(who.sort).def().r;
                group
                    .occupied
                    .push((who.pos, (MANNISKA.r + radius).powi(2)));
            });
            group
        });
        // Replaying the same traveller's recovery in the same frame
        // must never occupy two spots or move them a second time.
        let result = match group.reserved.get(&id) {
            Some(&pos) => pos,
            None => {
                let pos = self.med(0, lever, |o| group.place(o, lever, id));
                group.reserved.insert(id, pos);
                pos
            }
        };
        self.unloading.insert(key, group);
        result
    }

    /// A pursuit ends at the brass ring, even if a chase or wind-up was
    /// active before the group arrived. Walk back along the approach.
    pub(super) fn break_pursuit(&self, e: &mut Varelse) -> bool {
        if e.rum != 0 || e.stat.lag != Lag::Kvav {
            return false;
        }
        if !sheltered(0, e.k.pos)
            && (e.mal == 0
                || !self
                    .syn_av(e.mal)
                    .is_some_and(|x| sheltered(x.s.rum, x.s.pos)))
        {
            return false;
        }
        e.attack = None;
        e.mal = 0;
        e.vakt = 0.;
        e.sista = e.hem;
        e.ind = Indata::default();
        let delta = e.hem - e.k.pos;
        e.ind.dir = vec2(delta.x, delta.z).normalize_or_zero();
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn traveller(id: u64, p: Vec3) -> Varelse {
        let mut v = Varelse::ny(id, Sort::Spelare, 0, p);
        v.sp = Some(Box::new(Sp::ny(
            JagMer {
                valt: true,
                ..Default::default()
            },
            1,
            1,
            id,
        )));
        v.nystat(0.);
        v
    }

    #[test]
    fn idle_arrivals_lose_neither_health_nor_the_return_lever() {
        let mut s = Sim::ny(1);
        let mut arrivals = Vec::new();
        for (i, lift) in regional_lifts().iter().chain(outer_lifts()).enumerate() {
            for (end, p) in [lift.bottom, lift.top].into_iter().enumerate() {
                let id = (i * 2 + end + 1) as u64;
                let v = traveller(id, p);
                arrivals.push((id, p, v.hp));
                s.lagg_till(v);
                let mut threat = Varelse::ny(100 + id, Sort::Buse, 0, p + Vec3::X * 18.);
                threat.k.pos = p + Vec3::X;
                threat.mal = id;
                threat.vakt = 10.;
                threat.attack = Some((0, DT));
                s.lagg_till(threat);
            }
        }
        for tick in 0..60 * karna::HZ {
            s.steg();
            for &(id, p, hp) in &arrivals {
                let v = &s.v[s.ix[&id]];
                assert_eq!(v.hp, hp, "traveller {id} at {p} tick {tick}");
                assert!(
                    v.k.pos.distance(p) < 0.2 && hiss(v.k.pos).is_some(),
                    "{p} -> {}",
                    v.k.pos
                );
                let threat = &s.v[s.ix[&(100 + id)]];
                assert_eq!(threat.mal, 0, "hunter at {p} tick {tick}");
                assert!(threat.attack.is_none());
            }
        }
    }

    #[test]
    fn returning_to_the_ring_stops_late_hits_but_leaving_restores_combat() {
        let mut s = Sim::ny(1);
        let lever = regional_lifts()[4].bottom;
        let outside = lever + Vec3::X * (FICKA_R + 1.);
        let mut visitor = traveller(7, lever);
        let mob = Varelse::ny(8, Sort::Buse, 0, outside);
        let mut hit = Effekt::ny(7, &mob);
        hit.skada = 10.;
        hit.el = Some(El::Eld);
        hit.knuff = Vec3::X * 6.;
        let hp = visitor.hp;
        s.traffa(&mut visitor, &hit);
        assert_eq!(visitor.hp, hp);
        assert_eq!(visitor.st.brand, 0.);
        assert_eq!(visitor.k.vel, Vec3::ZERO);
        // An attacker cannot strike from just inside the ring.
        s.lagg_till(mob);
        s.bygg_syn();
        let mut state = visitor.sp.take().unwrap();
        let swing = Indata {
            yaw: std::f32::consts::FRAC_PI_2,
            ..Default::default()
        };
        visitor.k.pos = outside - Vec3::X * 2.;
        let gear = state.eg();
        s.slagtraff(&mut visitor, &mut state, &gear, &swing);
        assert!(s.eff.is_empty());
        visitor.k.pos = outside - Vec3::X * 0.5;
        s.slagtraff(&mut visitor, &mut state, &gear, &swing);
        assert!(s.eff.iter().any(|f| f.mal == 8));
        visitor.sp = Some(state);
        s.traffa(&mut visitor, &hit);
        assert!(visitor.hp < hp && visitor.k.vel.x > 0.);
        assert!(!sheltered(1, lever));
    }

    #[test]
    fn simultaneous_up_down_and_reverse_keep_the_return_lane_open() {
        let mut s = Sim::ny(1);
        s.saml.gap = true;
        s.saml.vackta = [true; 4];
        s.saml.released = (1 << passages::COUNT) - 1;
        let mut journey = vec![];
        for lift in regional_lifts().iter().chain(outer_lifts()) {
            for (here, there) in [(lift.top, lift.bottom), (lift.bottom, lift.top)] {
                for _ in 0..6 {
                    let id = (journey.len() + 1) as u64;
                    let p = s.unload_at(id, here);
                    assert!(p.distance(here) < 3.);
                    journey.push((id, here, there));
                    s.lagg_till(traveller(id, p));
                }
            }
        }
        // Allow one full round of the staggered refuge checks.
        for _ in 0..6 {
            s.steg();
        }
        s.spara_nu.clear();
        for returning in [false, true] {
            for person in &mut s.v {
                person.ind.knappar = knapp::ANVAND;
            }
            // Holding the lever through the transfer must never repeat it.
            for _ in 0..5 {
                s.steg();
            }
            let mut used = std::collections::HashSet::new();
            for &(id, here, there) in &journey {
                let v = &s.v[s.ix[&id]];
                let destination = if returning { here } else { there };
                let p = v.k.pos;
                assert!(
                    p.distance(destination) < 3.,
                    "missed lever at {destination} from {p}"
                );
                assert!(used.insert(p.to_array().map(f32::to_bits)), "stack at {p}");
                assert!(v.hp > 0. && v.k.lage == Lage::Mark);
            }
            assert_eq!(s.spara_nu.len(), journey.len());
            s.spara_nu.clear();
            for person in &mut s.v {
                person.ind.knappar = 0;
            }
            s.steg();
        }
    }

    #[test]
    fn neither_tool_fire_nor_a_ground_trap_can_be_used_at_a_freight_lever() {
        let mut s = Sim::ny(1);
        let lever = regional_lifts()[5].bottom;
        let mut v = traveller(7, lever);
        let kit = &mut v.sp.as_mut().unwrap().kit;
        assert!(kit.fyll(El::Eld, false));
        let inventory = kit.mangd;
        let hp = v.hp;
        v.ind.knappar = knapp::BRUKA;
        s.lagg_till(v);
        s.satt_falt(
            faltlager(0, lever),
            (lever.x / RUTA).floor() as i32,
            (lever.z / RUTA).floor() as i32,
            Some((Falt::Eld, 5.)),
            None,
        );
        for _ in 0..15 {
            s.steg();
        }
        let v = &s.v[s.ix[&7]];
        assert_eq!(v.hp, hp);
        assert_eq!(v.st.brand, 0.);
        assert_eq!(v.sp.as_ref().unwrap().kit.mangd, inventory);
        assert!(s.puffar.is_empty());
    }

    #[test]
    fn crowded_unloading_reserves_the_return_lane_and_checks_existing_bodies() {
        let mut s = Sim::ny(1);
        for lift in regional_lifts().iter().chain(outer_lifts()) {
            for lever in [lift.bottom, lift.top] {
                s.lagg_till(traveller(1, lever));
                s.bygg_syn();
                let mut arrivals = vec![lever];
                for id in 2..=65 {
                    let p = s.unload_at(id, lever);
                    assert_eq!(s.unload_at(id, lever), p);
                    let d = p - lever;
                    assert!(freight_quay(p));
                    assert!(d.z <= 0. || d.x.abs() >= 1.25);
                    assert!(
                        arrivals
                            .iter()
                            .all(|other| (p - *other).with_y(0.).length() >= 0.8),
                        "{} at {p}",
                        lift.name
                    );
                    arrivals.push(p);
                }
            }
        }
        let lever = regional_lifts()[0].bottom;
        s.steg();
        let mut seen = std::collections::HashSet::new();
        for id in 2..=501 {
            let p = s.unload_at(id, lever);
            assert!(sheltered(0, p));
            seen.insert(p.to_array().map(f32::to_bits));
        }
        assert_eq!(seen.len(), 500, "standing positions at Hullfast");
    }
}
