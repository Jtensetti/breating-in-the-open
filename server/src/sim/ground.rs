//! A terrain impact samples its own face. The body holding the tool can be
//! dry, sheltered, or standing on an entirely different patch of ground.
use super::*;

fn wet_at(o: &Omgivning, q: Vec3, bed: Mark) -> bool {
    bed.wet_film(None, o.rain(q.with_y(o.mark(q))))
}

/// The floor, rather than a release gesture, completes the circuit. At a
/// cliff, dry gap, ice skin or wall, a discharge ends before the far side.
fn contact(o: &Omgivning, p: Vec3, sky: bool) -> Option<Vec3> {
    if sky && o_hojd(p).is_none() {
        return None;
    }
    let surface = p.with_y(o.mark(p).max(o.vatten(p)));
    let m = o.marktyp(surface);
    let field = o.falt_vid(p.x, p.z);
    (m.conducts(field, 0.) || (field.is_none() && wet_at(o, surface, m))).then_some(surface)
}

fn connected(o: &Omgivning, source: Vec3, target: Vec3, sky: bool) -> bool {
    // Reject airborne bodies before tracing the path in a crowd.
    let level = o.mark(target).max(o.vatten(target));
    if target.y > level + 0.25 || target.y <= level - 1.8 {
        return false;
    }
    let count = (source.distance(target) / 0.18).ceil().max(1.) as usize;
    let mut last = source;
    let mut obstacles = vec![];
    for i in 1..=count {
        let q = source.lerp(target, i as f32 / count as f32);
        let Some(p) = contact(o, q, sky) else {
            return false;
        };
        if (p.y - last.y).abs() > 0.35 {
            return false;
        }
        o.hinder(p, 0.10, &mut obstacles);
        if obstacles.iter().any(|h| h.y0 < p.y + 0.12 && h.y1 > p.y) {
            return false;
        }
        last = p;
    }
    true
}

/// The field key identifies a layer and a horizontal cell. Check the
/// vertical path too. Steam rises, while the liquid film stays at the feet.
pub(super) fn reaches(o: &Omgivning, at: Vec3, floor: f32, field: Falt) -> bool {
    let top = match field {
        Falt::Blott => 0.25,
        Falt::Eld => 1.5,
        Falt::Anga => 2.5,
        _ => return false,
    };
    let height = at.y - floor;
    if height > top || height < -1.8 {
        return false;
    }
    if height <= 0.05 {
        return true;
    }
    let mut obstacles = vec![];
    o.hinder(at, 0.05, &mut obstacles);
    !obstacles
        .iter()
        .any(|h| h.y0 < at.y && h.y1 > floor + 0.01 && h.avst(at.x, at.z).0 <= 0.)
}

/// A neighbouring fuel cell still needs a route for the flame. Trace
/// just above the bed, never at the layer's nominal sampling altitude.
pub(super) fn open_path(o: &Omgivning, from: Vec3, to: Vec3) -> bool {
    let start = o.mark(from);
    let finish = o.mark(to);
    (finish - start).abs() <= RUTA
        && finish >= o.vatten(to)
        && inom_rackhall(o, from.with_y(start + 0.35), to.with_y(finish + 0.35))
}

impl Sim {
    pub(super) fn impact_surface(
        &self,
        room: u32,
        at: Vec3,
        previous: Option<Falt>,
        element: El,
    ) -> (Mark, Option<Falt>) {
        self.med(room, at, |o| {
            let bed = o.marktyp(at);
            let film =
                previous.is_none() && matches!(element, El::Eld | El::Kold) && wet_at(o, at, bed);
            (bed, previous.or(film.then_some(Falt::Blott)))
        })
    }

    pub(super) fn rain_suppresses(&self, room: u32, at: Vec3) -> bool {
        room == 0
            && !ar_under(at.y)
            && kropp::ground::rain(at, self.tid) >= 0.55
            && self.med(room, at, |o| wet_at(o, at, o.marktyp(at)))
    }

    pub(super) fn discharge(&mut self, u: &Puff) {
        let layer = faltlager(u.rum, u.pos);
        let sky = layer.1 == 2;
        let mut hits = vec![];
        let Some(origin) = self.med(u.rum, u.pos, |o| {
            let from = contact(o, u.pos, sky)?;
            self.nara(u.rum, from, KEDJA, |x| {
                let b = &x.s;
                let d = from.distance_squared(b.pos);
                if b.hp > 0.
                    && d < KEDJA * KEDJA
                    && faltlager(b.rum, b.pos) == layer
                    && (b.flaggor & flagga::BLOT != 0 || b.sort.def().material.leder)
                {
                    hits.push((d, b.id, b.pos));
                }
            });
            Some(from)
        }) else {
            return;
        };
        self.handelse(
            u.rum,
            origin,
            u.av,
            Hande::Small {
                pos: origin + Vec3::Y * 0.1,
                vad: Handelse::Kedja,
            },
        );
        hits.sort_unstable_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
        // A ground arc spends its last hop at the feet. Its recipient still
        // checks allegiance, shelters and duplicate hits on its own worker.
        let recipients = self.med(u.rum, origin, |o| {
            hits.into_iter()
                .filter(|&(_, _, to)| connected(o, origin, to, sky))
                .take(8)
                .map(|(_, id, _)| id)
                .collect::<Vec<_>>()
        });
        for id in recipients {
            self.eff.push(Effekt {
                mal: id,
                av: u.av,
                part: u.part,
                sort: u.sort,
                skada: 0.,
                tyngd: 1.,
                el: Some(El::Blixt),
                knuff: Vec3::ZERO,
                kraft: u.kraft * 0.8,
                knut: false,
                hopp: 3,
                lyft: false,
            });
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn current_stops_at_a_dry_gap_ice_wall_or_jump() {
        let v = Varld::ny();
        let a = vec3(115., 330., 317.);
        let b = a + Vec3::X * 4.;
        let room = Rum::Varld;
        let wall = [Hinder::lada(117., 317., 0.04, 1., 0., 329., 334.)];
        for (middle, blocked, jump, passes) in [
            (Some(Falt::Blott), false, false, true),
            (None, false, false, false),
            (Some(Falt::Is), false, false, false),
            (Some(Falt::Blott), true, false, false),
            (Some(Falt::Blott), false, true, false),
        ] {
            let wet = |x: i32, _: i32| if x == 58 { middle } else { Some(Falt::Blott) };
            let o = Omgivning {
                varld: &v,
                rum: &room,
                tid: 0.,
                extra: if blocked { &wall } else { &[] },
                falt: &wet,
                borta: &|_| false,
            };
            let from = contact(&o, a, true).unwrap();
            let end = b.with_y(o.mark(b) + if jump { 1. } else { 0. });
            assert_eq!(
                connected(&o, from, end, true),
                passes,
                "{middle:?} {blocked} {jump}"
            );
        }
    }

    #[test]
    fn river_water_extinguishes_creatures_above_sea_level() {
        let mut sim = Sim::ny(1);
        for river in rivers::all() {
            let at = river.nodes[0];
            assert!(at.y > 1.);
            for (height, wet) in [(-0.9, true), (0.25, false)] {
                let mut creature = Varelse::ny(3, Sort::Buse, 0, at + Vec3::Y * height);
                creature.st.brand = 1.;
                sim.falt_mot_mob(&mut creature);
                assert_eq!(creature.st.blot > 0., wet, "{}", river.name);
                assert_eq!(creature.st.brand == 0., wet, "{}", river.name);
            }
        }
    }

    #[test]
    fn a_puddle_requires_foot_contact_and_steam_reaches_only_the_plume() {
        let mut sim = Sim::ny(1);
        let at = vec3(115., 330., 317.);
        for (height, wet, healed) in [(0., true, true), (1., false, true), (6., false, false)] {
            let p = at + Vec3::Y * height;
            let mut traveller = Varelse::ny(7, Sort::Spelare, 0, p);
            let mut player = Sp::ny(JagMer::default(), 1, 1, 7);
            let mut creature = Varelse::ny(8, Sort::Buse, 0, p);
            traveller.hp = 1.;
            creature.hp = 1.;
            for field in [Falt::Blott, Falt::Anga] {
                sim.satt_falt((0, 2), 57, 158, Some((field, 5.)), None);
                sim.faltverkan(&mut traveller, &mut player, DT);
                sim.falt_mot_mob(&mut creature);
                assert_eq!(traveller.st.blot > 0., wet, "walker at {height}");
                assert_eq!(
                    !sim.eff.is_empty(),
                    wet && field == Falt::Blott,
                    "creature at {height}"
                );
                sim.eff.clear();
            }
            assert_eq!(traveller.hp > 1., healed, "walker at {height}");
            assert_eq!(creature.hp > 1., healed, "creature at {height}");
        }
    }

    #[test]
    fn a_walled_patch_cannot_ignite_grass_on_the_far_side() {
        let at = vec3(115., 330., 317.);
        for walled in [false, true] {
            let mut sim = Sim::ny(1);
            if walled {
                let mut walls = vec![];
                for sign in [-1., 1.] {
                    walls.push(Hinder::lada(at.x + sign, at.z, 0.04, 1., 0., 329., 334.));
                    walls.push(Hinder::lada(at.x, at.z + sign, 1., 0.04, 0., 329., 334.));
                }
                sim.hgrid.insert(gk(lager(0, at), at), walls);
            }
            sim.element_pa_mark(0, at, El::Eld, 0, None, 1.);
            assert_eq!(sim.falt.len(), 1);
            for t in 0..12 {
                sim.tick = t * 15;
                sim.tid = t as f64 * 0.5;
                sim.falt_tick();
            }
            assert_eq!(sim.falt.len() > 1, !walled);
        }
    }

    #[test]
    fn ground_discharge_spends_its_budget_only_on_connected_feet() {
        let mut sim = Sim::ny(1);
        let at = vec3(115., 330., 317.);
        for x in 57..=60 {
            sim.satt_falt((0, 2), x, 158, Some((Falt::Blott, 5.)), None);
        }
        // The nearest eight are directly above the film but airborne.
        for i in 0..9 {
            let pos = if i == 8 {
                at + Vec3::X * 5.
            } else {
                at + vec3(0.5 * i as f32, 1., 0.)
            };
            let mut creature = Varelse::ny(i + 10, Sort::Buse, 0, pos);
            creature.st.blot = 4.;
            sim.lagg_till(creature);
        }
        sim.bygg_syn();
        sim.discharge(&Puff {
            nr: 1,
            rum: 0,
            pos: at,
            vel: -Vec3::Y,
            kvar: 0.,
            el: Some(El::Blixt),
            av: 7,
            part: None,
            sort: Sort::Spelare,
            skada: 0.,
            kraft: 1.,
            lakning: 1.,
            fien: false,
        });
        assert_eq!(sim.eff.iter().map(|e| e.mal).collect::<Vec<_>>(), [18]);
    }

    #[test]
    fn a_body_arc_cannot_bypass_the_wall_that_stops_a_ground_arc() {
        let mut sim = Sim::ny(1);
        let at = vec3(115., 330., 317.);
        let bearer = Varelse::ny(7, Sort::Spelare, 0, at);
        for id in [8, 9] {
            let pos = at + Vec3::X * if id == 8 { 1. } else { 4. };
            let mut creature = Varelse::ny(id, Sort::Buse, 0, pos);
            creature.st.blot = 4.;
            sim.lagg_till(creature);
        }
        sim.bygg_syn();
        sim.hgrid.insert(
            gk(lager(0, at), at),
            vec![Hinder::lada(117., 317., 0.04, 1., 0., 329., 334.)],
        );
        let mut effect = Effekt::ny(10, &bearer);
        effect.el = Some(El::Blixt);
        sim.kedja(10, 0, at, &effect);
        assert_eq!(sim.eff.iter().map(|e| e.mal).collect::<Vec<_>>(), [8]);
    }

    #[test]
    fn neighbouring_fire_stops_at_the_first_solid_face() {
        let at = vec3(115., 330., 317.);
        for walled in [false, true] {
            let mut sim = Sim::ny(1);
            let mut vine = Varelse::ny(10, Sort::Ranka, 0, at + Vec3::Z * 2.);
            sim.lagg_till(vine.clone());
            sim.bygg_syn();
            if walled {
                sim.hgrid
                    .entry(gk(lager(0, at), at))
                    .or_default()
                    .push(Hinder::lada(115., 318., 1., 0.04, 0., 329., 334.));
            }
            sim.satt_falt((0, 2), 57, 158, Some((Falt::Eld, 5.)), None);
            sim.mark_mot_ting(&mut vine);
            assert_eq!(sim.eff.len(), usize::from(!walled));
        }
    }
}
