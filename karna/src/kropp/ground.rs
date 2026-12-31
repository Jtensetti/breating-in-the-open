//! Contact between a foot, hoof or runner and the topmost supporting surface.
//! All positions are in world metres. Client prediction uses this same module.
use super::{Falt, Hinder, Mark, Omgivning, Rum, Vec2, Vec3, ar_under, expanse, vec2};
use crate::brus::{lerp, mjuk};
use crate::varld::{HEM_R, LOCAL_HALF, jordbygd, o_yta, pragel, wards};

/// The bands cross the chart from the western sea. Use f64 until the local
/// phase has been reduced, even on a world that has been running for years.
/// The wet coast receives longer showers than the salt and cinder rain shadows.
/// This is liquid deposition only. Cold fronts do not lay water on snow.
pub fn rain(p: Vec3, time: f64) -> f32 {
    if ar_under(p.y) {
        return 0.;
    }
    let q = vec2(p.x, p.z);
    let wave = |period: f64, dx: f64, dz: f64| {
        let turns = time / period - p.x as f64 / dx - p.z as f64 / dz;
        (turns.rem_euclid(1.) * std::f64::consts::TAU).cos() as f32
    };
    let front = 0.5 - 0.37 * wave(600., 15800., 35400.) - 0.13 * wave(231., 5400., -3960.);
    if front <= 0.48 {
        return 0.;
    }
    let (threshold, liquid) = if q.abs().max_element() > LOCAL_HALF {
        let w = expanse::reach::climate(q);
        (0.66 + 0.20 * w.y + 0.14 * w.z - 0.18 * w.w, 1. - w.x)
    } else if q.length_squared() > HEM_R * HEM_R {
        match jordbygd(q) {
            0 | 11 => (0.65, 0.),
            1 | 9 => (0.48, 1.),
            2 | 10 | 8 => (0.56, 1.),
            3 | 7 => (0.86, 1.),
            6 => (0.8, 1.),
            _ => (0.66, 1.),
        }
    } else {
        let [ash, fen, frost, thunder] = pragel(q);
        (0.66 + 0.14 * ash - 0.18 * fen - 0.05 * thunder, 1. - frost)
    };
    liquid * mjuk(threshold, (threshold + 0.24).min(1.), front)
}

/// Check point cover using the same nearby colliders as the locomotion pass.
pub fn exposed(p: Vec3, obstacles: &[Hinder]) -> bool {
    !obstacles
        .iter()
        .any(|h| h.y0 > p.y + 0.08 && h.avst(p.x, p.z).0 <= 0.)
        && !o_yta(p.x, p.z).is_some_and(|deck| deck > p.y + 0.8)
        && wards::inside(p).is_none()
}

impl Omgivning<'_> {
    /// Sample near the impact, even when the carrier is several metres away.
    pub fn rain(&self, p: Vec3) -> f32 {
        if !matches!(self.rum, Rum::Varld) {
            return 0.;
        }
        let rate = rain(p, self.tid);
        if rate <= 0. {
            return 0.;
        }
        let mut obstacles = vec![];
        self.hinder(p, 0.05, &mut obstacles);
        if exposed(p, &obstacles) { rate } else { 0. }
    }
}

/// Surface film. A poured field takes precedence over passing drizzle.
/// The material controls how much water it takes to glaze the contact.
pub fn wetness(m: Mark, field: Option<Falt>, rainfall: f32) -> f32 {
    use Mark::*;
    match field {
        Some(Falt::Blott) => 1.,
        Some(Falt::Is | Falt::Eld | Falt::Kol) => 0.,
        _ => match m {
            Vatten => 1.,
            Sno | Lava => 0.,
            Lera | Torv | Jord => mjuk(0., 0.67, rainfall),
            Sand | Grus => mjuk(0.20, 1., rainfall),
            _ => mjuk(0.08, 0.92, rainfall),
        },
    }
}

/// Reach rock is capped at 135 m. Above the gap keep the Drift's fields
/// even between islands so a missed pour cannot ignite the ground below.
pub fn sky_field(p: Vec3) -> bool {
    p.y > 150.
}

/// A fissure can cross just one corner of a two-metre field. The cooling
/// skin covers the same cell as the steam and uses the same layer as the
/// impact, including where the centre of the field is dry rock.
pub fn lava_cell(world: &crate::varld::Varld, p: Vec3) -> bool {
    use crate::kemi::RUTA;
    if sky_field(p) {
        return false;
    }
    let below = ar_under(p.y);
    let centre = ((vec2(p.x, p.z) / RUTA).floor() + Vec2::splat(0.5)) * RUTA;
    let lava = |q: Vec2| world.mark(q.x, q.y, below) == Mark::Lava;
    if lava(centre) {
        return true;
    }
    // The home chart stores one lava material per cell. Far channels and
    // faults clip the two collision triangles against a moving waterline.
    if centre.abs().max_element() <= LOCAL_HALF {
        return false;
    }
    let half = RUTA * 0.5;
    [-half, half].into_iter().any(|x| {
        [-half, half].into_iter().any(|z| lava(centre + vec2(x, z)))
    })
}

fn ground_ice(p:Vec3)->bool {
    if sky_field(p) {return expanse::sky::glacier(p)}
    !ar_under(p.y) && expanse::reach::waters::sample(vec2(p.x,p.z)).is_some_and(|s|s.glacier)
}

/// Rate of convergence on a new velocity (1/s), drag on a shield (1/s),
/// fraction of free pace, and extra effort of one second of running.
#[derive(Clone, Copy, Debug)]
pub(super) struct Contact {
    pub grip: f32,
    pub drag: f32,
    pub pace: f32,
    pub effort: f32,
    pub ice: bool,
}

impl Contact {
    pub fn resistance(self, depth: f32) -> f32 {
        if self.ice {
            0.
        } else if depth > 0.4 {
            self.effort.max(1.)
        } else {
            self.effort
        }
    }

    fn new(m: Mark, field: Option<Falt>, wet: f32, packed: bool, mounted: bool) -> Self {
        use Mark::*;
        if field == Some(Falt::Is) {
            return Self {
                grip: 1.2,
                drag: 0.02,
                pace: 1.,
                effort: 0.,
                ice: true,
            };
        }
        // Coarse sand holds together under a damp foot, clay shears and
        // polished ore loses purchase. A hard-packed bed resists sinking.
        let (grip, drag, sink, effort) = match m {
            Sten => (lerp(14., 6., wet), lerp(0.6, 0.24, wet), 0., 0.),
            Sand => (
                lerp(9., 12., wet),
                lerp(0.58, 0.37, wet),
                lerp(0.14, 0.04, wet),
                1. - 0.72 * wet,
            ),
            Lera => (
                lerp(9.8, 3.9, wet),
                lerp(0.54, 0.20, wet),
                0.16 + 0.16 * wet,
                0.88 + 0.6 * wet,
            ),
            Jord => (
                lerp(13., 7., wet),
                lerp(0.46, 0.31, wet),
                0.12 * wet,
                0.65 * wet,
            ),
            Grus => (lerp(8.7, 7.8, wet), 0.69, 0.045, 0.3),
            Torv => (
                lerp(10.2, 6.4, wet),
                0.73,
                0.22 + 0.11 * wet,
                1.1 + wet * 0.65,
            ),
            Gras | Ljung => (
                lerp(13., 8.3, wet),
                lerp(0.22, 0.13, wet),
                0.045 * wet,
                0.3 * wet,
            ),
            Mineral => (lerp(11., 3., wet), lerp(0.36, 0.09, wet), 0., 0.),
            Tra => (lerp(13., 6.8, wet), lerp(0.46, 0.19, wet), 0., 0.),
            Moss => (lerp(11., 5., wet), 0.22, 0.07 * wet, 0.),
            Sno => (10., 0.05, 0., 1.),
            // The loose ash crust carries boots. A galloping hoof breaks through.
            Aska => (11., 0.35, 0., if mounted { 1. } else { 0. }),
            Vatten | Lava => (13., 0.6, 0., 0.),
        };
        let load = if mounted { 1.48 } else { 1. };
        Self {
            grip: if packed {
                grip.max(12. - 5. * wet)
            } else {
                grip
            },
            drag,
            pace: if packed { 1. } else { 1. - sink * load },
            effort: if packed { 0. } else { effort },
            ice: false,
        }
    }

    /// Ice over water follows the water plane, even over a steep stream bed.
    pub fn normal(self, o: &Omgivning, p: Vec3, raised: bool, height: f32, water: f32) -> Vec3 {
        if raised || (self.ice && (height - water - 0.12).abs() < 0.001) {
            Vec3::Y
        } else {
            o.normal(p)
        }
    }

    /// The chosen heading sets the uphill target. Existing momentum sets
    /// braking on a descent even when the player lets go or turns back.
    pub fn traverse(self, direction: Vec2, velocity: Vec2, n: Vec3) -> (f32, f32) {
        let grade = vec2(n.x, n.z);
        let heading = direction.normalize_or_zero();
        let rolling = velocity.try_normalize().unwrap_or(heading);
        let uphill = (-heading.dot(grade) - 0.18).max(0.);
        let descent = (rolling.dot(grade) - 0.12).max(0.);
        let loss = uphill * (0.32 + (13. - self.grip).max(0.) * 0.018);
        (self.pace * (1. - loss), self.grip / (1. + 0.86 * descent))
    }
}

fn on_road(p: Vec3) -> bool {
    if crate::varld::towns::wear(p) > 0.5 { return true; }
    let q = vec2(p.x, p.z);
    if ar_under(p.y) {
        return crate::varld::home_haul(q) || expanse::deep::packed(q);
    }
    // A road in the valley cannot support a hoof hundreds of metres above.
    !sky_field(p)
        && (crate::varld::vag_avst(q) <= 3.
            || wards::inside(p).is_some()
            || wards::door_at(p).is_some())
}

impl Omgivning<'_> {
    /// A solid raised support shields feet from a field on the lower bed.
    /// Both step effects and locomotion use the material on the top face.
    pub fn footing(&self, p: Vec3, support: Option<Mark>) -> (Mark, Option<Falt>) {
        match support {
            Some(m) => (m, None),
            None => {
                let material = self.marktyp(p);
                let field = self.falt_vid(p.x,p.z);
                let ice = material == Mark::Sno && matches!(self.rum, Rum::Varld)
                    && ground_ice(p);
                (material, field.or(ice.then_some(Falt::Is)))
            }
        }
    }

    pub(super) fn contact(
        &self,
        p: Vec3,
        obstacles: &[Hinder],
        support: Option<Mark>,
        mounted: bool,
    ) -> Contact {
        let world = matches!(self.rum, Rum::Varld);
        let (m, field) = self.footing(p, support);
        let rate = if world && matches!(field, None | Some(Falt::Anga | Falt::Kvav)) {
            rain(p, self.tid)
        } else {
            0.
        };
        let wet = wetness(
            m,
            field,
            if rate > 0. && exposed(p, obstacles) {
                rate
            } else {
                0.
            },
        );
        let soft = matches!(
            m,
            Mark::Lera | Mark::Sand | Mark::Grus | Mark::Torv | Mark::Aska | Mark::Sno
        ) || (wet > 0.
            && matches!(m, Mark::Jord | Mark::Moss | Mark::Gras | Mark::Ljung));
        let packed = world && soft && on_road(p);
        let mut contact = Contact::new(m, field, wet, packed, mounted);
        // Slick duff and tangled stems belong to the bed, never a deck or
        // a frozen field above it. Use the strongest patch, independent of order.
        if world && support.is_none() && !packed && !contact.ice
            && matches!(m, Mark::Gras | Mark::Moss | Mark::Jord | Mark::Ljung | Mark::Torv | Mark::Lera)
            && !matches!(field, Some(Falt::Eld | Falt::Kol))
            && p.x.abs().max(p.z.abs()) > LOCAL_HALF
        {
            use crate::varld::ecology::Kind;
            let mut slip = 0f32;
            let mut brush = 0f32;
            self.varld.plants_near(p, 2.5, |plant| {
                let delta = plant.pos - p;
                if delta.y.abs() > 0.45 {return;}
                let radius = vec2(delta.x, delta.z).length() / plant.scale;
                match plant.kind {
                    Kind::Litter | Kind::Needle | Kind::Moss => {
                        slip = slip.max(mjuk(1.25, 0.4, radius) * wet);
                    }
                    Kind::Reed | Kind::Rush | Kind::Fern => {
                        brush = brush.max(mjuk(0.94, 0.22, radius));
                    }
                    _ => {}
                }
            });
            contact.grip *= 1. - 0.23 * slip;
            contact.pace *= 1. - brush * if mounted {0.045} else {0.09};
            contact.effort += brush * 0.25;
        }
        contact
    }
}

#[cfg(test)]
mod tests;
