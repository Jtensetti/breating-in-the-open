//! Harvesting the outer woods. Only a felled root has durable state.
//! A half-finished stroke belongs to the player and expires on its own.
use super::*;
use karna::varld::ecology;

impl Sim {
    /// A legacy object and an outer plant can both be reachable at a seam.
    /// The closer surface wins, with ties left to the original object.
    pub(super) fn strike_wood(
        &mut self,
        actor: &Varelse,
        player: &mut Sp,
        hand: Vec3,
        forward: Vec2,
        mut limit2: f32,
    ) -> bool {
        let mut target = None;
        // A log can be reached from its tip, well away from its centre.
        self.varld.plants_near(hand, 6., |tree| {
            let (Some(item), Some(shape)) = (tree.yield_item(), tree.obstacle()) else {
                return;
            };
            let (gap, normal) = shape.avst(hand.x, hand.z);
            if (-normal).dot(forward) <= 0.2 || self.varld.cut_down(tree.key()) {
                return;
            }
            let point = hand.with_y(hand.y.clamp(tree.pos.y, shape.y1))
                - vec3(normal.x, 0., normal.y) * gap.max(0.);
            let d2 = hand.distance_squared(point);
            if d2 < limit2 {
                limit2 = d2;
                target = Some((*tree, item, point));
            }
        });
        let Some((tree, item, point)) = target else {
            return false;
        };
        player.skord = (0, 0);
        // Only the root's owner can pay out. Stop the hand probe just short
        // of the bark so the resource cannot block its own hit.
        let end = point + (hand - point).clamp_length_max(0.14);
        if (!self.agare.is_empty() && self.cellagare(Cell::vid(0, tree.pos)) != Some(self.nod))
            || !self.med(0, hand, |o| inom_rackhall(o, hand, end))
        {
            player.chopping = None;
            return true;
        }

        let key = tree.key();
        let previous = match player.chopping {
            Some((id, hits, until)) if id == key && until > self.tid => hits,
            _ => 0,
        };
        let hits = previous + if player.slagidag == 2. { 2 } else { 1 };
        self.handelse(
            0,
            point,
            0,
            Hande::Small {
                pos: point,
                vad: Handelse::Inget,
            },
        );
        if hits < 4 {
            player.chopping = Some((key, hits, self.tid + 2.));
            return true;
        }
        player.chopping = None;
        let delay = tree.regrowth_seconds();
        self.cut_until.insert(key, self.tid + f64::from(delay));
        self.varld.cut(key, true);
        self.cut_news.push((key, delay));
        self.op.push(Op::Fynd {
            till: actor.id,
            saker: vec![(item, 2)],
            orsak: "harvest".into(),
        });
        true
    }

    /// Check before expiry so the renewal can reach neighbouring workers.
    /// Only resolve the original geometry for sites close to a living body.
    pub(super) fn regrow(&mut self) {
        let now = self.tid;
        self.cut_until.retain(|&key, until| {
            if *until > now + 1. {
                return true;
            }
            let at = ecology::location(key);
            let x = (at.x / RUTA).floor() as i32;
            let z = (at.z / RUTA).floor() as i32;
            let burning = self
                .falt
                .get(&(0, faltlager(0, at).1, x, z))
                .is_some_and(|field| field.f == Falt::Eld && field.till > now);
            let mut original = None;
            let mut blocks = |p: Vec3, sort: Sort, rider: Option<Sort>| {
                if p.distance_squared(at) > 16. * 16. {
                    return false;
                }
                let shape = original.get_or_insert_with(|| {
                    let mut found = None;
                    self.varld.plants_near(at, 0.1, |tree| {
                        if tree.key() == key {
                            found = tree.obstacle();
                        }
                    });
                    found
                });
                let Some(shape) = shape else { return false };
                let (r, h) = if sort == Sort::Spelare {
                    let body = fysik(&JagLage {
                        rider,
                        ..Default::default()
                    });
                    (body.r, body.h)
                } else {
                    let body = sort.def();
                    (body.r, body.h)
                };
                p.y < shape.y1 && p.y + h > shape.y0 && shape.avst(p.x, p.z).0 < r + 0.1
            };
            if burning
                || self.v.iter().any(|e| {
                    e.rum == 0
                        && e.hp > 0.
                        && blocks(
                            e.k.pos,
                            e.sort,
                            e.sp.as_ref().and_then(|sp| sp.rider.map(|r| r.0)),
                        )
                })
                || self.spoken.values().any(|(s, _, seen)| {
                    now - seen < 1.5
                        && s.rum == 0
                        && s.hp > 0.
                        && blocks(s.pos, s.sort, s.stat.rider)
                })
            {
                *until = now + 2.;
                self.cut_news.push((key, 2.));
            } else if *until <= now {
                self.varld.cut(key, false);
                self.cut_news.push((key, 0.));
                return false;
            }
            true
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use ecology::{Kind, Plant};

    fn person(p: Vec3) -> Varelse {
        let mut e = Varelse::ny(7, Sort::Spelare, 0, p);
        e.sp = Some(Box::new(Sp::ny(
            JagMer {
                namn: "Syl".into(),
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

    fn forest(sim: &Sim, kind: Kind) -> Plant {
        let q = expanse::reach::SIGHTS[11].1;
        let y = if kind == Kind::Cap { UNDER } else { 30. };
        let mut tree = None;
        sim.varld.plants_near(vec3(q.x, y, q.y), 128., |p| {
            if tree.is_none() && p.kind == kind {
                tree = Some(*p);
            }
        });
        tree.unwrap_or_else(|| panic!("no {kind:?} in Larkwood"))
    }

    fn solid(sim: &Sim, tree: Plant) -> bool {
        sim.med(0, tree.pos, |o| {
            let mut out = vec![];
            o.hinder(tree.pos, 0.1, &mut out);
            out.iter().any(|h| h.x == tree.pos.x && h.z == tree.pos.z)
        })
    }

    fn hit(sim: &mut Sim, e: &mut Varelse, yaw: f32, index: u8) {
        let mut sp = e.sp.take().unwrap();
        let eg = sp.eg();
        sp.slagidag = index as f32;
        sim.slagtraff(
            e,
            &mut sp,
            &eg,
            &Indata {
                yaw,
                ..Default::default()
            },
        );
        e.sp = Some(sp);
    }

    #[test]
    fn actual_swing_combo_pays_once_then_waits_for_the_rider_to_clear() {
        let mut sim = Sim::ny(0);
        let tree = forest(&sim, Kind::Birch);
        let key = tree.key();
        let r = tree.obstacle().unwrap().r;
        let p = tree.pos - Vec3::Z * (r + 0.95);
        assert!(solid(&sim, tree));
        sim.lagg_till(person(p.with_y(surface_floor(p.x, p.z))));
        for tick in 0..36 {
            sim.v[0].ind.knappar = if matches!(tick, 0 | 14 | 28) {
                knapp::SLAG
            } else {
                0
            };
            sim.steg();
        }
        assert_eq!(sim.cut_news, [(key, tree.regrowth_seconds())]);
        assert!(!solid(&sim, tree));
        assert_eq!(
            sim.hande
                .iter()
                .filter(|e| matches!(e.3, Hande::Small { .. }))
                .count(),
            3
        );
        // Clear the attack cone so the next swings actually query the wood.
        sim.v[0].k.pos += Vec3::X * 5.;
        sim.bygg_syn();
        let mut second = person(p);
        second.id = 8;
        for i in 0..3 {
            hit(&mut sim, &mut second, 0., i);
        }
        assert!(
            matches!(sim.op.as_slice(), [Op::Fynd { till: 7, saker, .. }]
            if saker == &[(Sak::Tra, 2)])
        );
        // The player alone would fit beside the trunk. The mount would not.
        let e = &mut sim.v[0];
        let mount = Sort::Stenbagge;
        e.sp.as_mut().unwrap().rider = Some((mount, 1.));
        e.k.pos = tree.pos + Vec3::X * (r + 0.55);
        e.nystat(sim.tid);
        sim.tid = sim.cut_until[&key];
        sim.regrow();
        assert_eq!(sim.cut_news.last(), Some(&(key, 2.)));
        assert!(!solid(&sim, tree));
        sim.v[0].k.pos += Vec3::X * 5.;
        sim.tid += 2.;
        sim.regrow();
        assert!(solid(&sim, tree));
        assert!(sim.cut_until.is_empty());
        assert_eq!(sim.cut_news.last(), Some(&(key, 0.)));
        for i in 0..3 {
            hit(&mut sim, &mut second, 0., i);
        }
        assert!(matches!(sim.op.last(), Some(Op::Fynd { till: 8, .. })));
        assert_eq!(sim.op.len(), 2);
    }

    #[test]
    fn harvest_requires_an_owned_reachable_root_and_a_recent_combo() {
        let mut sim = Sim::ny(0);
        let tree = forest(&sim, Kind::Birch);
        let shape = tree.obstacle().unwrap();
        let p = tree.pos - Vec3::Z * (shape.r + 0.95);
        let mut e = person(p);
        for at in [
            p - Vec3::Y * 300.,
            p.with_y(shape.y1 + 6.),
            p - Vec3::Z * 1.2,
        ] {
            e.k.pos = at;
            hit(&mut sim, &mut e, 0., 0);
        }
        e.k.pos = p;
        hit(&mut sim, &mut e, std::f32::consts::PI, 0);
        let cell = crate::nod::agarfack(Cell::vid(0, tree.pos));
        sim.agare.insert(cell, 1);
        hit(&mut sim, &mut e, 0., 0);
        assert!(sim.hande.is_empty());
        sim.agare.insert(cell, 0);
        let wall = Hinder::lada(p.x, p.z + 0.5, 1., 0.05, 0., p.y, p.y + 2.);
        sim.hgrid.insert(gk(lager(0, p), p), vec![wall]);
        hit(&mut sim, &mut e, 0., 0);
        assert!(sim.hande.is_empty());
        sim.hgrid.clear();
        hit(&mut sim, &mut e, 0., 0);
        sim.tid += 3.;
        hit(&mut sim, &mut e, 0., 1);
        hit(&mut sim, &mut e, 0., 2);
        assert!(sim.op.is_empty() && solid(&sim, tree));
        hit(&mut sim, &mut e, 0., 0);
        assert!(!solid(&sim, tree));
    }

    #[test]
    fn island_growth_ignores_the_fire_below() {
        let mut sim = Sim::ny(0);
        let q = expanse::reach::SIGHTS[11].1;
        let mut tree = None;
        sim.varld.plants_near(vec3(q.x, 300., q.y), 128., |p| {
            if tree.is_none() && p.yield_item().is_some() {
                tree = Some(*p);
            }
        });
        let tree = tree.expect("island timber");
        let p = tree.pos - Vec3::Z * (tree.obstacle().unwrap().r + 0.85);
        let mut actor = person(p);
        for i in 0..3 {
            hit(&mut sim, &mut actor, 0., i);
        }
        let at = ecology::location(tree.key());
        assert!(!solid(&sim, tree));
        sim.tid = sim.cut_until[&tree.key()];
        sim.satt_falt(
            (0, 0),
            (at.x / RUTA).floor() as i32,
            (at.z / RUTA).floor() as i32,
            Some((Falt::Eld, 5.)),
            None,
        );
        sim.regrow();
        assert!(solid(&sim, tree));
    }

    #[test]
    fn log_tip_and_cave_stem_can_be_cut_and_do_not_return_in_fire() {
        let mut sim = Sim::ny(0);
        for kind in [Kind::Log, Kind::Cap] {
            let tree = forest(&sim, kind);
            let shape = tree.obstacle().unwrap();
            let axis = Vec2::from_angle(shape.rot);
            let dir = axis.perp();
            let delta = axis * (0.9 * shape.hx) - dir * (shape.r + shape.hz + 0.85);
            let p = tree.pos + vec3(delta.x, 0., delta.y);
            let mut e = person(p);
            for i in 0..3 {
                hit(&mut sim, &mut e, dir.x.atan2(dir.y), i);
            }
            assert!(sim.varld.cut_down(tree.key()), "{tree:?}");
            let at = ecology::location(tree.key());
            sim.tid = sim.cut_until[&tree.key()];
            sim.satt_falt(
                faltlager(0, at),
                (at.x / RUTA).floor() as i32,
                (at.z / RUTA).floor() as i32,
                Some((Falt::Eld, 1.)),
                None,
            );
            sim.regrow();
            assert!(!solid(&sim, tree));
            sim.tid += 2.;
            e.k.pos = tree.pos;
            sim.spoken.insert(e.id, (e.spoke(), 1, sim.tid));
            sim.regrow();
            assert!(!solid(&sim, tree));
            sim.tid += 2.;
            sim.regrow();
            assert!(solid(&sim, tree));
        }
    }
}
