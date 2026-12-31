//! The Bellows Widow tends the first drying kiln under Tern Orchard.
//! Her fire shield uses the Emberborn rules. A flask opens the same
//! eleven-second window here as frost or a sufficiently heavy blow.
use super::{Bo, Cell, Sim, Sort, Varelse, Vec3, cell_west_firebox, islands::Round, vec2, vec3};
use std::sync::Arc;

// One natural home in its own ID range. Never insert into the old cell list.
pub(crate) const WIDOW: u64 = (1 << 63) | (1 << 53) | 1;
pub(crate) const COOLDOWN: f64 = 30. * 60.;
const NAME: &str = "The Bellows Widow";

/// The Widow and the great creatures of the outer reaches keep one beat,
/// one yard and one long absence after a defeat.
pub(crate) fn lone(id: u64) -> bool {
    id == WIDOW || super::reach::named(id).is_some()
}

pub(super) fn populate(c: Cell, homes: &mut Vec<Bo>) {
    let pos = cell_west_firebox();
    if c == Cell::vid(0, pos) {
        homes.push(Bo { id: WIDOW, sort: Sort::Glodfodd, pos, folk: None, nr: 0 });
    }
}

fn beat(e: &Varelse) -> Round {
    let turn = Vec3::Z * 5.;
    Round { sort: e.sort, start: e.hem - turn, end: e.hem + turn }
}

pub(super) fn resume(s: &Sim, e: &mut Varelse) {
    let stat = Arc::make_mut(&mut e.stat);
    stat.namn = super::reach::named(e.id).map_or(NAME, |g| g.name).into();
    stat.ver = 1;
    e.sparr = Some(crate::sim::bossparr(e.sort));
    let p = beat(e).at(s.tid, e.id);
    e.k.pos = vec3(p.x, s.varld.hojd(p.x, p.y, karna::varld::ar_under(e.hem.y)), p.y);
}

// Keep the pursuit on the furnace floor even when a hit extends sight.
// Outside the apron the old rescue markers still show a safe way past.
pub(crate) fn in_range(e: &Varelse, p: Vec3) -> bool {
    p.distance_squared(e.hem) < 40. * 40.
}

pub(crate) fn watch(s: &Sim, e: &mut Varelse, intruder: bool) -> bool {
    let p = vec2(e.k.pos.x, e.k.pos.z);
    let home = vec2(e.hem.x, e.hem.z);
    if intruder {
        if p.distance_squared(home) < 12. * 12. { return false; }
        // Turn back before reaching the furnace walls or another worker's cell.
        e.ind.dir = (home - p).normalize_or_zero();
        return true;
    }
    e.mal = 0;
    e.attack = None;
    e.vakt = 0.;
    let delta = beat(e).at(s.tid, e.id) - p;
    e.ind.knappar = 0;
    e.ind.dir = if delta.length_squared() > 0.25 * 0.25 {
        delta.normalize() * 0.5
    } else {
        karna::Vec2::ZERO
    };
    if e.strid <= 0. {
        e.hp = (e.hp + e.maxhp * 0.01).min(e.maxhp);
        if e.hp == e.maxhp { e.bidrag.clear(); }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;
    use super::super::{befolkning, ny_bo, original_population};
    use crate::{ipc::Op, sim::{Effekt, Sp}};
    use karna::{
        HZ, data::{Lag, Sak}, kemi::El, kropp::Lage, strid::{Zon, zon}, varld::deep_yard,
    };

    fn home() -> Bo {
        befolkning(Cell::vid(0, cell_west_firebox()))
            .into_iter().find(|b| b.id == WIDOW).unwrap()
    }

    fn visitor(sim: &Sim, mut p: Vec3) -> Varelse {
        p.y = sim.varld.hojd(p.x, p.z, true);
        let mut v = Varelse::ny(7, Sort::Spelare, 0, p);
        // Only a pledged player has a combat identity for contribution credit.
        let mer = karna::proto::JagMer { valt: true, ..Default::default() };
        v.sp = Some(Box::new(Sp::ny(mer, 1, 1, 7)));
        v.nystat(sim.tid);
        v
    }

    #[test]
    fn one_firebox_guard_preserves_existing_homes_and_resumes_the_beat() {
        let c = Cell::vid(0, cell_west_firebox());
        let keys = |v: Vec<Bo>| v.into_iter().filter(|b| b.id != WIDOW)
            .map(|b| (b.id, b.sort, b.pos, b.nr)).collect::<Vec<_>>();
        let mut count = 0;
        for x in c.x - 1..=c.x + 1 {
            for z in c.z - 1..=c.z + 1 {
                let tile = Cell { x, z, ..c };
                let homes = befolkning(tile);
                count += homes.iter().filter(|b| b.id == WIDOW).count();
                assert_eq!(keys(homes), keys(original_population(tile)));
            }
        }
        assert_eq!(count, 1);
        for tile in [Cell { under: false, ..c }, Cell { rum: 1, ..c }] {
            assert!(befolkning(tile).iter().all(|b| b.id != WIDOW));
        }
        let mut s = Sim::ny(1);
        let b = home();
        let e = ny_bo(&s, &b);
        assert!(e.sort.boss());
        assert_eq!(e.stat.namn, NAME);
        assert_eq!(e.stat.lag, Lag::Kvav);
        s.lagg_till(e);
        let mut low = f32::INFINITY;
        let mut high = f32::NEG_INFINITY;
        for _ in 0..36 * HZ {
            s.steg();
            let e = &s.v[0];
            let p = e.k.pos;
            low = low.min(p.z);
            high = high.max(p.z);
            assert_eq!(e.cell(), c);
            assert_eq!(e.k.lage, Lage::Mark);
            assert_eq!(zon(0, p), Zon::Under);
            assert_eq!(deep_yard(vec2(p.x, p.z)).unwrap().name, "The Long Cell");
            assert!(p.distance(e.hem) < 7.);
        }
        assert!(high - low > 8.);
        let last = s.ta_bort(WIDOW).unwrap();
        let resumed = ny_bo(&s, &home());
        assert!(last.k.pos.distance(resumed.k.pos) < 2.);
    }

    #[test]
    fn emberborn_attacks_in_the_yard_and_drops_pursuit_on_retreat() {
        let mut s = Sim::ny(1);
        let at = cell_west_firebox();
        s.lagg_till(ny_bo(&s, &home()));
        s.lagg_till(visitor(&s, at + Vec3::X * 11.));
        for _ in 0..2 * HZ {
            s.steg();
            if s.v[0].attack.is_some() { break; }
        }
        assert_eq!(s.v[0].mal, 7);
        assert!(s.v[0].attack.is_some());
        // A retreat cancels a wind-up even if a recent hit extended sight.
        s.v[0].vakt = 10.;
        s.lagg_till(visitor(&s, at - Vec3::X * 52.));
        for _ in 0..4 * HZ { s.steg(); }
        assert_eq!(s.v[0].mal, 0);
        assert!(s.v[0].attack.is_none());
        assert!(s.v[0].k.pos.distance(at) < 7.);
    }

    #[test]
    fn quenching_the_widow_opens_one_loot_window_and_cell_sleep_cannot_reset_it() {
        let mut s = Sim::ny(1);
        let b = home();
        let e = ny_bo(&s, &b);
        let v = visitor(&s, e.hem + Vec3::X * 7.);
        let mut hit = Effekt {
            mal: WIDOW, av: v.id, part: v.part(), sort: v.sort,
            skada: 100., tyngd: 1., el: None, knuff: Vec3::ZERO,
            kraft: 1., knut: false, hopp: 0, lyft: false,
        };
        s.lagg_till(e);
        s.lagg_till(v);
        assert!(!s.can_spawn(WIDOW));
        s.eff.push(hit.clone());
        s.steg();
        assert_eq!(s.v[0].sparr, Some(1));
        assert!(s.v[0].hp > s.v[0].maxhp - 10.);
        hit.skada = 0.;
        hit.el = Some(El::Vatten);
        s.eff.push(hit.clone());
        s.steg();
        assert_eq!(s.v[0].sparr, None);
        assert!(s.v[0].oppen > 10.);
        hit.el = None;
        hit.skada = 2_000.;
        s.eff.extend([hit.clone(), hit]);
        s.steg();
        assert!(!s.ix.contains_key(&WIDOW));
        let rewards = s.op.iter().filter(|op| matches!(op, Op::Fynd { till: 7, saker, .. }
            if saker.iter().any(|(k, n)| *k == Sak::Djupglod && *n > 0))).count();
        assert_eq!(rewards, 1);
        s.ta_bort(7);
        let fresh = home();
        let until = s.dod_till[&fresh.id];
        assert!((until - s.tid - 1800.).abs() < 0.01);
        s.tid = until;
        assert!(!s.can_spawn(fresh.id));
        s.tid += 0.1;
        assert!(s.can_spawn(fresh.id));
        // A neighbour still owns the body during live handover.
        s.lagg_till(ny_bo(&s, &fresh));
        s.bygg_syn();
        s.ta_bort(fresh.id);
        let remote = s.syn.iter().find(|x| x.s.id == fresh.id).unwrap().s.clone();
        assert_eq!(remote.stat.namn, NAME);
        s.spoken.insert(fresh.id, (remote, 2, s.tid));
        assert!(!s.can_spawn(fresh.id));
    }
}
