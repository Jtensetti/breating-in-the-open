//! Shared local drift for predicted and authoritative movement.
use super::*;

impl Omgivning<'_> {
    /// Effective drift in m/s. Support includes decks, ice and the bed.
    pub(super) fn drift(&self, p: Vec3, water: f32, support: f32) -> Vec2 {
        if p.y >= water || support >= water || !matches!(self.rum, Rum::Varld) {
            return Vec2::ZERO;
        }
        let coupling = crate::brus::mjuk(0., SWIM_DEPTH, water - support);
        if ar_under(p.y) {
            return expanse::deep::waters::sample(vec2(p.x, p.z))
                .filter(|s| !s.lava)
                .map_or(Vec2::ZERO, |s| s.current * coupling);
        }
        if ground::sky_field(p) {
            if distant(p) {
                return expanse::sky::water(p).map_or(Vec2::ZERO, |w| w.1);
            }
            if crate::back::i_backen(p) {
                return crate::back::brook_current(p) * coupling;
            }
            // The spring profile already gives planted-foot drift in the
            // shallows and slows to zero where the end basins widen.
            return skargard::fot(p)
                .and_then(|(i, q)| island_spring(i).map(|s| s.current(q)))
                .unwrap_or(Vec2::ZERO);
        }
        if distant(p) {
            let q = vec2(p.x, p.z);
            return expanse::reach::waters::sample(q).map_or_else(
                || {
                    expanse::reach::waters::sea_current(q)
                        * crate::brus::mjuk(1., 8., water - support)
                },
                |s| s.current * coupling,
            );
        }
        rivers::sample(vec2(p.x, p.z)).map_or(Vec2::ZERO, |s| s.current * coupling)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::DT;

    fn outdoors(world: &Varld) -> Omgivning<'_> {
        Omgivning {
            varld: world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        }
    }

    fn rest(o: &Omgivning, pos: Vec3) -> Kropp {
        let mut k = Kropp {
            pos,
            ork: 100.,
            ..Default::default()
        };
        for _ in 0..15 {
            steg(&mut k, &MANNISKA, &Indata::default(), o, false, DT);
        }
        k
    }

    #[test]
    fn wading_swimming_and_crossing_the_same_reach() {
        let v = Varld::ny();
        let o = outdoors(&v);
        let frozen = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..o
        };
        for r in rivers::all() {
            // Stop on the sediment fan below each bridge.
            // A steep cut would send the wader sliding into deep water.
            let at = (r.nodes[6] + r.nodes[7]) * 0.5;
            let forward = (r.nodes[7] - r.nodes[6]).with_y(0.).normalize();
            let left = forward.cross(Vec3::Y);
            let edge = (40..=85)
                .find_map(|i| {
                    let p = at + left * (i as f32 * 0.1);
                    let floor = o.mark(p);
                    ((0.5..0.9).contains(&(o.vatten(p) - floor)) && o.normal(p).y >= BRANT + 0.05)
                        .then_some(p.with_y(floor))
                })
                .unwrap_or_else(|| panic!("{} shallow footing", r.name));
            let wader = rest(&o, edge);
            let swim = rest(&o, at - Vec3::Y * 0.9);
            assert_eq!(swim.lage, Lage::Sim, "{}", r.name);
            assert_eq!(wader.lage, Lage::Mark, "{}", r.name);
            let downstream = (wader.pos - edge).dot(forward);
            assert!(
                downstream > 0.001 && downstream < (swim.pos - at).dot(forward),
                "{} waded {downstream} m, moved {:?}",
                r.name,
                wader.pos - edge
            );
            let ice = edge.with_y(frozen.mark(edge));
            assert_eq!(rest(&frozen, ice).pos, ice, "ice on {}", r.name);
            let (bridge, _, _) = wards::all()[r.index].span().unwrap();
            assert_eq!(rest(&o, bridge).pos, bridge, "deck on {}", r.name);
        }
    }

    #[test]
    fn in_the_reach_ice_holds_and_the_stream_takes_an_idle_traveller() {
        use expanse::reach::{SIGHTS, waters};
        let world = Varld::ny();
        let outside = outdoors(&world);
        let frozen = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..outside
        };
        for (i, &(name, _)) in SIGHTS.iter().enumerate() {
            let r = waters::runs()[i];
            let at = r.at(0.35);
            let s = waters::sample(at).unwrap();
            let p = vec3(at.x, s.level, at.y);
            let bed = outside.mark(p);
            assert!(
                bed < s.level && outside.marktyp(p) == Mark::Vatten,
                "{name}"
            );
            let k = rest(&outside, p.with_y(bed.max(s.level - 0.9)));
            assert!(
                (k.pos - p).dot(vec3(s.current.x, 0., s.current.y)) > 0.,
                "{name} {:?}",
                k.pos
            );
            let ice = p.with_y(frozen.mark(p));
            assert!(
                ice.y >= s.level - 0.001 && rest(&frozen, ice).pos == ice,
                "ice at {name}"
            );
            if r.head == waters::Head::Ice {
                let up = r.from - (r.at(0.001) - r.from).normalize() * 38.;
                let cap = vec3(up.x, surface_floor(up.x, up.y), up.y);
                assert_eq!(
                    outside.footing(cap, None),
                    (Mark::Sno, Some(Falt::Is)),
                    "{name}"
                );
                assert_eq!(outside.footing(cap, Some(Mark::Tra)), (Mark::Tra, None));
            }
        }
        // Beyond the outer shelf, where a single step is smaller than the
        // float grid. Residual motion must eventually carry the swimmer.
        let p = vec3(398_000., -0.9, 65_000.);
        assert!(outside.mark(p) < -1.1);
        let current = waters::sea_current(vec2(p.x, p.z));
        let k = rest(&outside, p);
        assert!(current.length() > 0.1);
        assert!((k.pos - p).dot(vec3(current.x, 0., current.y)) > 0.);
    }

    #[test]
    fn the_brook_divides_but_does_not_drag_a_walker_off_the_island() {
        let v = Varld::ny();
        let o = outdoors(&v);
        for side in [-1., 1.] {
            let p = vec3(120. + side * 15., 330., 307.);
            let k = rest(&o, p);
            assert_eq!(k.lage, Lage::Mark);
            assert!(
                (0.001..0.03).contains(&((k.pos.x - p.x) * side)),
                "{:?}",
                k.pos
            );
        }
        let pool = inkwell::shoal() - Vec3::Y * 0.9;
        assert_eq!(o.drift(pool, o.vatten(pool), o.mark(pool)), Vec2::ZERO);
    }
}
