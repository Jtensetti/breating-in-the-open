//! A spring issues from the north shoulder, runs below a short timber
//! bridge, then slows in a stone basin. Coordinates are island-local XZ.
use super::{OAR, fot};
use crate::brus::mjuk;
use crate::varld::Hinder;
use crate::{Vec2, Vec3, vec2};

#[derive(Clone, Copy, Debug)]
pub struct Spring {
    pub center: Vec2,
    pub length: f32,
    pub pool: f32,
    pub bend: f32,
    pub rise: f32,
}

pub fn island_spring(i: usize) -> Option<Spring> {
    if i == super::loom::LOOM { return Some(super::loom::WASH); }
    if i == super::downs::DOWNS {
        return Some(super::downs::BROOK);
    }
    let r = OAR.get(i)?.3;
    let harbour = matches!(
        i,
        58 | 67 | 78 | 90 | 101 | 111 | 123 | 132 | 143 | 155 | 165 | 175
    );
    if !harbour
        && !matches!(
            i,
            19 | 21 | 23 | 24 | 27 | 34 | 37 | 48 | 51 | 68 | 84 | 116 | 117 | 133
        )
        && !(r >= 42. && i % 3 == 0)
    {
        return None;
    }
    let long = i == 23;
    let pool = (r * if long { 0.091 } else { 0.079 }).clamp(2.4, 4.8);
    Some(Spring {
        center: vec2(0.34, -0.30) * r,
        length: r * if long { 0.54 } else { 0.485 },
        pool,
        bend: (if i % 2 == 0 { -1. } else { 1. }) * pool * 0.35,
        rise: if long { 2.45 } else { (r * 0.052).min(3.2) },
    })
}

impl Spring {
    /// -1 at the springhead, zero at the bridge, +1 at the soakaway.
    pub fn along(self, q: Vec2) -> f32 {
        (q.y - self.center.y) * 2. / self.length
    }
    pub fn line(self, t: f32) -> Vec2 {
        self.center + vec2(2.6 * self.bend * t * (1. - t * t), t * self.length * 0.5)
    }
    fn radius(self, t: f32) -> f32 {
        // Some springs emerge in a broad bowl. Others brighten and
        // narrow around a lip of rock above the lower pool.
        let up = mjuk(-0.2, -0.69, t);
        let down = mjuk(0.16, 0.62, t);
        let lip = match self.center.x as usize % 4 {
            0 => 0.17 * mjuk(0.27, 0., (t + 0.47).abs()),
            1 => 0.20 * mjuk(0.31, 0., (t - 0.58).abs()),
            2 => 0.22 * up,
            _ => 0.14 * down,
        };
        self.pool * (0.45 + 0.47 * up + 0.55 * down - lip)
    }
    pub fn width(self, t: f32) -> f32 {
        let edge = ((t.abs() - 0.68) / 0.32).max(0.);
        self.radius(t) * (1. - edge * edge).max(0.).sqrt()
    }
    /// Signed distance along the most restrictive axis of the reserved lot.
    pub fn clearance(self, q: Vec2) -> f32 {
        let d = (q - self.center).abs();
        (d.x - (self.pool + self.bend.abs()).max(self.span())).max(d.y - self.length * 0.5) - 1.1
    }
    // Signed lateral distance to the water. Use the same elliptical caps
    // above and below the waterline so the rock rim has no vertical step.
    pub fn bank(self, q: Vec2) -> f32 {
        let t = self.along(q);
        let x = self.line(t.clamp(-1., 1.)).x;
        let edge = ((t.abs() - 0.68) / 0.32).max(0.);
        let width = self.radius(t);
        ((q.x - x).powi(2) + (edge * width).powi(2)).sqrt() - width
    }
    pub(super) fn carve(self, q: Vec2, land: f32) -> f32 {
        let distance = self.clearance(q);
        if distance >= 2.85 {
            return land;
        }
        let t = self.along(q);
        let bank = self.bank(q);
        let water = self.level(t);
        let d = (q - self.center).abs();
        let bed = if bank < 0. {
            // Clear running shallows with progressively deeper end pools.
            water - (0.32 + 0.31 * mjuk(0.17, 0.68, t.abs())) * mjuk(0., -0.84, bank)
        } else {
            let rock = crate::brus::brus(q.x * 0.54, q.y * 0.37);
            let ledge = (0.27 + 0.34 * rock) * mjuk(0., 0.90, bank);
            let pad = mjuk(0.0, 0.72, bank)
                * mjuk(1.95, 1.10, d.y)
                * mjuk(self.span() + 1.6, self.span(), d.x);
            water + ledge + (self.deck() - 0.10 - water - ledge) * pad
        };
        // Follow the channel rather than the rectangular building
        // reservation. Keep a level approach from either end of the deck.
        let apron = (d.x - self.span()).max(d.y - 1.05);
        let blend = distance.max(bank.min(apron) - 1.12);
        bed + (land - bed) * mjuk(0., 2.85, blend)
    }
    /// Downhill drift of a planted foot. The stream slows at the edges
    /// and in the two wide, level pools. Units are metres per second.
    pub fn current(self, q: Vec2) -> Vec2 {
        let t = self.along(q);
        if t.abs() >= 0.77 {
            return Vec2::ZERO;
        }
        let tangent = vec2(2.6 * self.bend * (1. - 3. * t * t), self.length * 0.5).normalize();
        let slope = (self.rise / self.length * 2.7).min(0.4);
        tangent * slope * mjuk(0.77, 0.12, t.abs()) * mjuk(0., -1., self.bank(q))
    }
    pub fn level(self, t: f32) -> f32 {
        0.83 + self.rise * mjuk(0.77, -0.77, t)
    }
    pub fn wet(self, q: Vec2) -> bool {
        let t = self.along(q);
        t.abs() < 1. && (q.x - self.line(t).x).abs() < self.width(t)
    }
    pub fn span(self) -> f32 {
        self.pool * 0.72 + 1.12
    }
    pub fn deck(self) -> f32 {
        self.level(0.) + 0.43
    }
    pub fn crossing(self, q: Vec2) -> bool {
        let d = (q - self.center).abs();
        d.x <= self.span() && d.y <= 1.05
    }
    pub fn bridge(self, i: usize) -> Hinder {
        let (x, z, y, _) = OAR[i];
        let h = y + self.deck();
        Hinder {
            klattra: false,
            ..Hinder::lada(
                x + self.center.x,
                z + self.center.y,
                self.span(),
                1.05,
                0.,
                h - 0.18,
                h,
            )
        }
    }
}

/// Reserve the water, stone rim and both ends of the crossing.
pub fn spring_clear(i: usize, q: Vec2, radius: f32) -> bool {
    island_spring(i).is_none_or(|s| s.clearance(q) > radius)
}

/// World-space surface for movement, gathering, ice and extinguishing.
pub fn spring_water(p: Vec3) -> Option<f32> {
    let (i, q) = fot(p)?;
    let s = island_spring(i)?;
    s.wet(q).then(|| OAR[i].2 + s.level(s.along(q)))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::instans::Rum;
    use crate::kemi::{El, Falt, Mark};
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg};
    use crate::strid::hamta_material;
    use crate::varld::{FLYGLEDER, Varld, o_relief, strandradie};
    use crate::{DT, vec3};

    #[test]
    fn running_water_can_be_gathered_and_frozen() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        assert!(island_spring(23).is_some());
        for route in &FLYGLEDER[..12] {
            assert!(island_spring(*route.last().unwrap()).is_some());
        }
        let mut count = 0;
        for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
            let Some(s) = island_spring(i) else {
                continue;
            };
            let mut last = f32::INFINITY;
            for k in -19..=19 {
                let t = k as f32 * 0.05;
                let level = s.level(t);
                assert!(level <= last);
                last = level;
                for u in [-0.75, 0., 0.75] {
                    let q = s.line(t) + Vec2::X * s.width(t) * u;
                    let p = vec3(x + q.x, y + o_relief(i, q), z + q.y);
                    assert!(
                        p.y >= y && p.y < y + level,
                        "island {i}, {t}, {u}: {p:?}, level {}",
                        y + level
                    );
                    assert!((o.vatten(p) - y - level).abs() < 0.001);
                    assert_eq!(o.marktyp(p), Mark::Vatten, "island {i} at {q:?}");
                    assert!(q.length() < strandradie(i, q) - 1.);
                }
            }
            for t in [-0.63, 0.63] {
                let q = s.line(t);
                let p = vec3(x + q.x, y + o_relief(i, q), z + q.y);
                assert_eq!(
                    hamta_material(&o, p, -Vec3::Y),
                    Some((El::Vatten, None)),
                    "spring {i}"
                );
                let frozen = Omgivning {
                    falt: &|_, _| Some(Falt::Is),
                    ..o
                };
                assert!((frozen.mark(p) - o.vatten(p) - 0.12).abs() < 0.001);
            }
            count += 1;
        }
        println!("{count} watersheds and {count} bridges");
    }

    #[test]
    fn wading_feels_the_current_but_ice_does_not() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let frozen = Omgivning {
            falt: &|_, _| Some(Falt::Is),
            ..o
        };
        for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
            let Some(s) = island_spring(i) else {
                continue;
            };
            let q = s.line(0.31);
            let start = vec3(x + q.x, y + o_relief(i, q), z + q.y);
            let mut k = Kropp {
                pos: start,
                ork: 100.,
                ..Default::default()
            };
            let mut on_ice = Kropp {
                pos: start.with_y(frozen.mark(start)),
                ..k
            };
            for _ in 0..30 {
                steg(&mut k, &MANNISKA, &Indata::default(), &o, false, DT);
                steg(
                    &mut on_ice,
                    &MANNISKA,
                    &Indata::default(),
                    &frozen,
                    false,
                    DT,
                );
            }
            assert!(
                (0.08..0.40).contains(&(k.pos.z - start.z)),
                "current at {i}: {:?}",
                k.pos - start
            );
            assert_eq!(on_ice.pos.z, start.z);
            assert_eq!(s.current(s.line(0.85)), Vec2::ZERO);
        }
    }

    #[test]
    fn sawtooth_walkers_pass_and_turn_beside_the_first_forge_offcut() {
        let world = Varld::ny();
        let mut o = Omgivning {
            varld: &world,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let i = 23;
        let (x, z, y, _) = OAR[i];
        let spring = island_spring(i).unwrap();
        let bridge = spring.bridge(i);
        let mid = vec2(bridge.x, bridge.z);
        let xz = |p: Vec3| vec2(p.x, p.z);
        let body = |q: Vec2| Kropp {
            pos: vec3(q.x, y + o_relief(i, q - vec2(x, z)), q.y),
            ork: 100.,
            ..Default::default()
        };
        // Client quarry_walk: four stones on the first eastern leg. The
        // first cut is centred half a step in, with no lateral jitter.
        // They are paving only. All three bodies stand on the real terrain.
        let head = vec2(x, z) + vec2(15.68, -8.48);
        let trail = vec2(x, z) + vec2(17.25, -5.6);
        let cut = head.lerp(trail, 0.5 / 4.);
        let reach = bridge.hx + 0.95;
        let east = mid + vec2(reach, 0.5);
        let west = mid - vec2(reach, 0.5);
        let lanes = [mid + vec2(-reach, 0.5), mid + vec2(reach, -0.5)];
        for drop in [0., 2.] {
            o.tid = 28.;
            let mut walkers = lanes.map(body);
            let mut waiting = body(cut);
            if drop > 0. {
                for k in &mut walkers {
                    k.pos.y += drop;
                    k.lage = Lage::Luft;
                    for _ in 0..30 {
                        steg(k, &MANNISKA, &Indata::default(), &o, false, DT);
                        if k.lage == Lage::Mark { break; }
                    }
                    assert_eq!(k.lage, Lage::Mark);
                }
            }
            // Approach the waiting traveller on the outside of the bend.
            let routes: [&[Vec2]; 2] = [
                &[east, vec2(trail.x + 0.4, east.y), trail],
                &[west],
            ];
            let mut next = [0; 2];
            let mut closest = f32::INFINITY;
            let mut edge = f32::INFINITY;
            let mut by_cut = f32::INFINITY;
            let mut passed = false;
            for _ in 0..360 {
                o.tid += DT as f64;
                steg(&mut waiting, &MANNISKA, &Indata::default(), &o, false, DT);
                assert_eq!(waiting.lage, Lage::Mark);
                assert!(xz(waiting.pos).distance(cut) < 0.03);
                for (n, k) in walkers.iter_mut().enumerate() {
                    let mut walk = Indata::default();
                    if let Some(target) = routes[n].get(next[n]) {
                        let d = *target - xz(k.pos);
                        if d.length() < 0.09 {
                            next[n] += 1;
                        } else {
                            walk.knappar = crate::kropp::knapp::WALK;
                            walk.dir = d.normalize();
                        }
                    }
                    steg(k, &MANNISKA, &walk, &o, false, DT);
                    assert_eq!(k.lage, Lage::Mark, "walker {n} at {:?}", k.pos);
                    assert!(k.pos.y > o.vatten(k.pos), "wading at {:?}", k.pos);
                    let local = xz(k.pos) - mid;
                    if local.x.abs() < bridge.hx - 0.05 {
                        assert_eq!(o.marktyp(k.pos), Mark::Tra);
                        assert!((k.pos.y - bridge.y1).abs() < 0.001);
                        edge = edge.min(bridge.hz - local.y.abs() - MANNISKA.r);
                    }
                    by_cut = by_cut.min(xz(k.pos).distance(xz(waiting.pos)) - 2. * MANNISKA.r);
                }
                // Travellers are not static obstacles in hinder_av. Check
                // their actual separation without adding collision boxes.
                let [a, b] = walkers.map(|k| xz(k.pos));
                closest = closest.min(a.distance(b) - 2. * MANNISKA.r);
                passed |= a.x >= b.x && (a.x - mid.x).abs().max((b.x - mid.x).abs()) < 0.10;
                if next == [routes[0].len(), routes[1].len()] { break; }
            }
            println!("Sawtooth drop {drop} m, gaps in metres: walkers {closest:.3}, deck edge {edge:.3}, waiting traveller {by_cut:.3}");
            assert!(passed && closest > 0. && by_cut > 0. && edge > 0.);
            assert!(xz(walkers[0].pos).distance(trail) < 0.15, "{walkers:?}");
            assert!(xz(walkers[1].pos).distance(west) < 0.15, "{walkers:?}");
        }
    }

    #[test]
    fn walk_every_span_in_both_directions_without_wading() {
        let v = Varld::ny();
        let o = Omgivning {
            varld: &v,
            rum: &Rum::Varld,
            tid: 28.,
            extra: &[],
            falt: &|_, _| None,
            borta: &|_| false,
        };
        for (i, &(x, z, y, _)) in OAR.iter().enumerate() {
            let Some(s) = island_spring(i) else {
                continue;
            };
            let mid = vec3(x + s.center.x, y + s.deck(), z + s.center.y);
            for direction in [-1., 1.] {
                let start = mid - Vec3::X * direction * (s.span() + 0.58);
                let mut k = Kropp {
                    pos: start.with_y(o.mark(start)),
                    ork: 100.,
                    ..Default::default()
                };
                let walk = Indata {
                    dir: Vec2::X * direction,
                    knappar: crate::kropp::knapp::WALK,
                    ..Default::default()
                };
                let ticks = ((2. * s.span() + 1.5) / crate::kropp::WALK / DT).ceil() as usize;
                for _ in 0..ticks {
                    steg(&mut k, &MANNISKA, &walk, &o, false, DT);
                    let d = (k.pos.x - mid.x) * direction;
                    if d > s.span() + 0.42 {
                        break;
                    }
                    if d.abs() < s.span() - 0.05 {
                        assert!((k.pos.y - mid.y).abs() < 0.001, "island {i} at {d}: {k:?}");
                        assert_eq!(o.marktyp(k.pos), Mark::Tra);
                        assert_eq!(k.lage, Lage::Mark);
                    }
                }
                assert!(
                    (k.pos.x - mid.x) * direction > s.span() + 0.42,
                    "failed to walk span {i} {direction}: {k:?}"
                );
            }
        }
    }
}
