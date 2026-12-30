//! Local heat exchange. Reuse the existing field delta, lifetime and ownership
//! rules so a travelling party sees one shared crust or pool of meltwater.
use super::*;

const RESIDUAL_CRUST: (Falt, f32) = (Falt::Kol, 3.);

/// The contact material supplies the reactant. A warm pool does not generate
/// collectable steam, health or ice without an actual tool or projectile hit.
pub(super) fn impact(
    room: u32,
    point: Vec3,
    bed: Mark,
    field: Option<Falt>,
    el: El,
) -> Option<Option<(Falt, f32)>> {
    if room == 0 {
        match (bed, field, el) {
            (Mark::Sno, None, El::Eld) => return Some(Some((Falt::Blott, 12.))),
            // A cold dose seals a thin patch of basalt. Condensation cannot
            // leave a scoopable puddle on a live vent.
            (Mark::Lava, None | Some(Falt::Anga | Falt::Kol), El::Kold) => {
                return Some(Some((Falt::Kol, 9.)));
            }
            (Mark::Lava, Some(Falt::Anga), El::Luft) => return Some(Some(RESIDUAL_CRUST)),
            (Mark::Vatten, None | Some(Falt::Blott), El::Kold)
                if thermal(point) == Some(Mark::Vatten) =>
            {
                return Some(Some((Falt::Is, 3.)));
            }
            (Mark::Vatten, None, El::Eld) if thermal(point) == Some(Mark::Vatten) => {
                return Some(Some((Falt::Anga, 4.)));
            }
            _ => {}
        }
    }
    paverka_mark(bed, field, el)
}

impl Sim {
    /// Once the plume has moved or expired the cooled skin briefly remains.
    /// The dark field on ordinary burnt ground continues to be just charcoal.
    pub(super) fn after_steam(&self, layer: Faltlager, x: i32, z: i32) -> Option<(Falt, f32)> {
        if layer.0 != 0 || layer.1 == 2 {
            return None;
        }
        let y = if layer.1 == 1 { UNDER } else { 0. };
        let p = vec3((x as f32 + 0.5) * RUTA, y, (z as f32 + 0.5) * RUTA);
        kropp::ground::lava_cell(&self.varld, p).then_some(RESIDUAL_CRUST)
    }

    /// The same contact rules apply to travellers, mounts and other creatures.
    /// A wet patch on land is still handled by the ordinary field rules.
    pub(super) fn exposure(&self, body: &mut Varelse) -> (Option<F>, bool) {
        let p = body.k.pos;
        let room = body.rum;
        if room != 0 && !self.rum.contains_key(&room) {
            return (None, false);
        }
        let layer = faltlager(room, p);
        let x = (p.x / RUTA).floor() as i32;
        let z = (p.z / RUTA).floor() as i32;
        let field = self.falt.get(&(room, layer.1, x, z)).copied();
        self.med(room, p, |o| {
            let water = o.vatten(p);
            let floor = o.mark(p);
            let contact = field.filter(|f| ground::reaches(o, p, floor.max(water), f.f));
            if water > p.y + 0.05 && floor < water {
                body.st.brand = 0.;
                if room == 0 && thermal(p) == Some(Mark::Vatten) {
                    if body.st.frusen > 0. {
                        let person = body.spelare();
                        paverka(&body.sort.def().material, &mut body.st, El::Eld, person);
                    }
                    body.st.kyla = 0.;
                }
                body.st.blot = 6.;
            }
            // No burn through a deck, from below a cave, or on an aerial pass.
            let mut lava = (p.y - floor).abs() <= 0.08
                && floor >= water
                && !matches!(field.map(|v| v.f), Some(Falt::Anga | Falt::Is | Falt::Kol))
                && o.marktyp(p) == Mark::Lava;
            if lava {
                let mut obstacles = vec![];
                o.hinder(p, 0.05, &mut obstacles);
                lava = o.stod(p, &obstacles).2.is_none();
            }
            (contact, lava)
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn field(sim: &Sim, p: Vec3) -> Option<(Falt, f64)> {
        let layer = faltlager(0, p);
        sim.falt
            .get(&(
                0,
                layer.1,
                (p.x / RUTA).floor() as i32,
                (p.z / RUTA).floor() as i32,
            ))
            .map(|field| (field.f, field.till))
    }

    fn dose(sim: &mut Sim, at: Vec3, el: El) {
        let mut user = Varelse::ny(101, Sort::Spelare, 0, at);
        let mut sp = Sp::ny(
            JagMer {
                valt: true,
                ..Default::default()
            },
            1,
            1,
            1,
        );
        assert!(sp.kit.fyll(el, true));
        user.sp = Some(Box::new(sp));
        user.nystat(sim.tid);
        user.ind = Indata {
            pitch: -1.5,
            knappar: knapp::BRUKA,
            ..Indata::default()
        };
        sim.spelarsteg(&mut user);
        assert!(!user.sp.as_ref().unwrap().kit.har(el));
        assert_eq!(sim.puffar.len(), 1);
        for _ in 0..15 {
            sim.puffsteg();
            if sim.puffar.is_empty() {
                break;
            }
        }
        assert!(sim.puffar.is_empty(), "missed {at:?}");
    }

    fn traveller(at: Vec3) -> (Varelse, Sp) {
        let mut e = Varelse::ny(17, Sort::Spelare, 0, at);
        e.hp = 30.;
        e.maxhp = 60.;
        (e, Sp::ny(JagMer::default(), 1, 1, 1))
    }

    #[test]
    fn one_ember_melts_one_patch_of_skeld_and_the_water_can_refreeze() {
        let mut sim = Sim::ny(0);
        sim.tid = 12.;
        let p = vec3(-143., surface_floor(-143., -1149.), -1149.);
        assert_eq!(sim.varld.mark(p.x, p.z, false), Mark::Sno);
        dose(&mut sim, p, El::Eld);
        assert_eq!(sim.falt.len(), 1);
        assert_eq!(field(&sim, p), Some((Falt::Blott, 24.)));
        let found = sim.med(0, p, |o| hamta_material(o, p, -Vec3::Y));
        assert!(matches!(found, Some((El::Vatten, Some(_)))));
        assert_eq!(field(&sim, p.with_y(UNDER)), None);
        dose(&mut sim, p, El::Kold);
        assert_eq!(field(&sim, p), Some((Falt::Is, 37.)));
        assert!(sim.op.is_empty());
    }

    #[test]
    fn water_raises_steam_then_a_crust_before_heat_returns() {
        let mut sim = Sim::ny(0);
        sim.tid = 12.;
        let p = vec3(-83., surface_floor(-83., 847.), 847.);
        assert_eq!(sim.varld.mark(p.x, p.z, false), Mark::Lava);
        let (mut user, mut s) = traveller(p);
        sim.faltverkan(&mut user, &mut s, DT);
        assert!(user.hp < 30. && user.st.brand > 0.);
        dose(&mut sim, p, El::Vatten);
        let (kind, end) = field(&sim, p).unwrap();
        assert_eq!(kind, Falt::Anga);
        let (mut user, mut s) = traveller(p);
        sim.faltverkan(&mut user, &mut s, DT);
        assert!(user.hp > 30. && user.st.brand == 0.);
        sim.tid = end;
        sim.falt_tick();
        assert_eq!(field(&sim, p), Some((Falt::Kol, end + 3.)));
        let cooled = user.hp;
        sim.faltverkan(&mut user, &mut s, DT);
        assert_eq!(user.hp, cooled);
        sim.tid += 3.;
        sim.falt_tick();
        assert_eq!(field(&sim, p), None);
        sim.faltverkan(&mut user, &mut s, DT);
        assert!(user.hp < cooled);
        dose(&mut sim, p, El::Kold);
        assert_eq!(field(&sim, p), Some((Falt::Kol, sim.tid + 9.)));
        assert!(sim.op.is_empty());
    }

    #[test]
    fn moving_the_plume_leaves_a_cooling_patch_without_copying_steam() {
        let mut sim = Sim::ny(0);
        let p = vec3(-83., surface_floor(-83., 847.), 847.);
        dose(&mut sim, p, El::Vatten);
        let before = field(&sim, p).unwrap();
        assert!(sim.flytta_anga(0, p, Vec3::X, None));
        assert_eq!(field(&sim, p), Some((Falt::Kol, sim.tid + 3.)));
        assert_eq!(field(&sim, p + Vec3::X * RUTA), Some(before));
        assert_eq!(sim.falt.values().filter(|f| f.f == Falt::Anga).count(), 1);
    }

    #[test]
    fn exposed_lava_burns_creatures_but_a_low_walkway_and_a_jump_are_safe() {
        let mut sim = Sim::ny(0);
        let p = vec3(-83., surface_floor(-83., 847.), 847.);
        let mut creature = Varelse::ny(12, Sort::Buse, 0, p);
        sim.falt_mot_mob(&mut creature);
        let fire = sim.eff.pop().unwrap();
        assert_eq!(fire.av, 0);
        sim.traffa(&mut creature, &fire);
        assert!(creature.st.brand > 0.);
        creature.k.pos = p + Vec3::Y * 0.25;
        sim.falt_mot_mob(&mut creature);
        assert!(sim.eff.is_empty());
        sim.hgrid.insert(
            gk(lager(0, p), p),
            vec![Hinder::lada(p.x, p.z, 1., 1., 0., p.y - 0.1, p.y + 0.07)],
        );
        creature.k.pos = p + Vec3::Y * 0.07;
        sim.falt_mot_mob(&mut creature);
        assert!(sim.eff.is_empty());
        let (mut user, mut s) = traveller(creature.k.pos);
        sim.faltverkan(&mut user, &mut s, DT);
        assert_eq!(user.hp, 30.);
    }

    fn cell_centre(q: Vec2) -> Vec2 {
        ((q / RUTA).floor() + Vec2::splat(0.5)) * RUTA
    }

    fn bath(sim: &mut Sim, p: Vec3) {
        let water = sim.med(0, p, |o| o.vatten(p));
        assert!(water > p.y + 0.1);
        assert_eq!(thermal(p), Some(Mark::Vatten));
        assert_eq!(sim.med(0, p, |o| o.marktyp(p)), Mark::Vatten);
        for (room, height, thawed) in [(0, p.y, true), (0, water + 0.01, false), (1, p.y, false)] {
            let at = p.with_y(height);
            let (mut user, mut s) = traveller(at);
            user.rum = room;
            let mut creature = Varelse::ny(27, Sort::Buse, room, at);
            for e in [&mut user, &mut creature] {
                e.st.frusen = 0.4;
                e.st.kyla = 3.;
            }
            sim.faltverkan(&mut user, &mut s, DT);
            sim.falt_mot_mob(&mut creature);
            for e in [&user, &creature] {
                assert_eq!(e.st.blot > 0., thawed);
                assert_eq!(e.st.frusen == 0., thawed);
                assert_eq!(e.st.kyla == 0., thawed);
                assert_eq!(e.st.tinad > 0., thawed);
            }
            assert_eq!(user.hp, 30.);
            assert_eq!(s.varme, 0.);
        }
        let surface = p.with_y(water);
        dose(sim, surface, El::Kold);
        assert_eq!(field(sim, p), Some((Falt::Is, sim.tid + 3.)));
        let top = sim.med(0, p, |o| o.mark(p));
        assert!(top > water + 0.1);
        let (mut user, mut s) = traveller(p.with_y(top));
        user.st.kyla = 3.;
        sim.faltverkan(&mut user, &mut s, DT);
        assert_eq!(user.st.kyla, 3.);
        sim.tid += 3.;
        sim.falt_tick();
        assert_eq!(sim.med(0, p, |o| o.mark(p)), p.y);
        assert_eq!(field(sim, p), None);
        dose(sim, surface, El::Eld);
        assert_eq!(field(sim, p), Some((Falt::Anga, sim.tid + 4.)));
        assert!(sim.op.is_empty());
    }

    #[test]
    fn in_the_cold_kiln_only_immersion_thaws_and_the_ice_fails_early() {
        let mut sim = Sim::ny(0);
        let q = cell_centre(expanse::deep::waters::courses()[2].at(0.94));
        let p = vec3(q.x, under_floor(q.x, q.y), q.y);
        bath(&mut sim, p);
        assert_eq!(field(&sim, p.with_y(0.)), None);
        assert_eq!(field(&sim, p.with_y(320.)), None);
        let cold = inkwell::shoal();
        sim.element_pa_mark(0, cold, El::Kold, 0, None, 1.);
        assert_eq!(field(&sim, cold), Some((Falt::Is, sim.tid + 30.)));
    }

    fn crust(sim: &mut Sim, p: Vec3) {
        assert_eq!(thermal(p), Some(Mark::Lava));
        assert_eq!(sim.med(0, p, |o| o.marktyp(p)), Mark::Lava);
        let collect = |sim: &Sim| sim.med(0, p, |o| hamta_material(o, p, -Vec3::Y));
        assert_eq!(collect(sim), Some((El::Eld, None)));
        dose(sim, p, El::Kold);
        assert_eq!(collect(sim), None);
        let (mut user, mut s) = traveller(p);
        sim.faltverkan(&mut user, &mut s, DT);
        assert_eq!(user.hp, 30.);
        sim.tid += 9.;
        sim.falt_tick();
        assert_eq!(collect(sim), Some((El::Eld, None)));
        sim.faltverkan(&mut user, &mut s, DT);
        assert!(user.hp < 30. && user.st.brand > 0.);
    }

    #[test]
    fn in_the_clinker_ring_a_crust_stops_the_burn_and_cannot_supply_embers() {
        let q = cell_centre(expanse::deep::waters::courses()[6].at(0.94));
        crust(&mut Sim::ny(0), vec3(q.x, under_floor(q.x, q.y), q.y));
    }

    #[test]
    fn a_surface_spring_and_a_fissure_obey_the_same_tool_rules_as_the_underfold() {
        let runs = expanse::reach::waters::runs();
        let p = cell_centre(runs[2].from);
        let q = cell_centre(runs[20].at(0.42));
        let mut sim = Sim::ny(0);
        bath(&mut sim, vec3(p.x, surface_floor(p.x, p.y), p.y));
        assert_eq!(field(&sim, vec3(p.x, UNDER, p.y)), None);
        crust(&mut sim, vec3(q.x, surface_floor(q.x, q.y), q.y));
    }

    #[test]
    fn wet_lava_at_the_edge_of_a_cell_keeps_its_crust_after_the_plume() {
        let surface = expanse::reach::waters::runs()[20].at(0.42);
        let under = expanse::deep::waters::courses()[6].at(0.42);
        for (mid, below) in [(surface, false), (under, true)] {
            let mut sim = Sim::ny(0);
            let edge = (0..=96)
                .flat_map(|i| (0..=96).map(move |j| (i, j)))
                .find_map(|(i, j)| {
                    let v = mid + vec2(i as f32 - 48., j as f32 - 48.) * 0.25;
                    let centre = cell_centre(v);
                    let is_lava = |q: Vec2| sim.varld.mark(q.x, q.y, below) == Mark::Lava;
                    if !is_lava(v) || is_lava(centre) {
                        return None;
                    }
                    Some(vec3(v.x, sim.varld.hojd(v.x, v.y, below), v.y))
                })
                .expect("mixed lava and rock at the bank");
            sim.element_pa_mark(0, edge, El::Vatten, 0, None, 1.);
            assert_eq!(field(&sim, edge), Some((Falt::Anga, sim.tid + 8.)));
            sim.tid += 8.;
            sim.falt_tick();
            assert_eq!(
                field(&sim, edge),
                Some((Falt::Kol, sim.tid + 3.)),
                "{edge:?}"
            );
            let (mut user, mut s) = traveller(edge);
            sim.faltverkan(&mut user, &mut s, DT);
            assert_eq!(user.hp, 30.);
            sim.tid += 3.;
            sim.falt_tick();
            sim.faltverkan(&mut user, &mut s, DT);
            assert!(user.hp < 30.);
        }
    }
}
