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
    // Swimming feet can be submerged. A jumper above the film is safe.
    target.y <= last.y + 0.25 && target.y > last.y - 1.8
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
        for (_, id, to) in hits.into_iter().take(8) {
            if !self.med(u.rum, origin, |o| connected(o, origin, to, sky)) {
                continue;
            }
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
}
