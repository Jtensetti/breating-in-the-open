//! Fixed field equipment. Only the hand and the four containers have state.
//! The server decides source and use. Nothing refills by waiting.
use crate::kemi::El;
use glam::Vec3;
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Faltkit {
    /// 0: free hand, then bellows, ember tongs, bottle, ice scoop, capacitor.
    pub valt: u8,
    /// Index as in El. The bellows have no magazine.
    pub mangd: [u8; 5],
    pub kapacitet: u8,
    pub vila: f32,
}

impl Default for Faltkit {
    fn default() -> Self {
        Self {
            valt: 0,
            mangd: [0; 5],
            kapacitet: 3,
            vila: 0.,
        }
    }
}

impl Faltkit {
    pub fn byt(&mut self) {
        self.valt = (self.valt + 1) % 6;
    }

    pub fn i_hand(&self) -> Option<El> {
        El::ALLA.get(self.valt.checked_sub(1)? as usize).copied()
    }

    pub fn har(&self, el: El) -> bool {
        el == El::Luft || self.mangd[el as usize] > 0
    }

    /// A splash from a ground tile can never fill several bottles.
    /// A full container can be chosen without spoiling the source.
    pub fn fyll(&mut self, el: El, liten: bool) -> bool {
        if el == El::Luft {
            return false;
        }
        self.valt = el as u8 + 1;
        let n = &mut self.mangd[el as usize];
        if *n >= self.kapacitet {
            return false;
        }
        *n = if liten { *n + 1 } else { self.kapacitet };
        true
    }

    /// Bellows need a whole stroke. The other tools are emptied one by one.
    pub fn bruka(&mut self, handlag: f32) -> Option<El> {
        let el = self.i_hand()?;
        if self.vila > 0. || !self.har(el) {
            return None;
        }
        if el != El::Luft {
            self.mangd[el as usize] -= 1;
        }
        self.vila = match el {
            El::Luft => 0.68,
            El::Vatten => 0.45,
            El::Eld => 0.54,
            El::Kold => 0.57,
            El::Blixt => 0.8,
        } / handlag;
        Some(el)
    }
}

/// The reach of the tools follows the rider's saddle height.
pub fn kroppsbas(p: Vec3, rider: Option<crate::data::Sort>) -> Vec3 {
    match rider.and_then(|s| s.def().rid) {
        Some(r) => p + Vec3::Y * (r.sits - 0.82),
        None => p,
    }
}

/// The tool's tip with the hand held out. The same measure as the figure's grip.
pub fn grepp(p: Vec3, sikte: Vec3) -> Vec3 {
    let fram = Vec3::new(sikte.x, 0., sikte.z).normalize_or_zero();
    p + Vec3::Y * 1.14 + fram * 0.68 + fram.cross(Vec3::Y) * 0.328
}

/// Starting speed (m/s) and longest time allowed. The short discharge of the
/// contact pin and the air from the bellows have no ballistic projectiles.
pub fn bana(el: El, rackvidd: f32) -> (f32, f32) {
    match el {
        El::Luft => (15., 0.34),
        El::Blixt => (18., 0.06),
        El::Vatten => (14. * rackvidd.sqrt(), 1.3),
        El::Eld => (18. * rackvidd.sqrt(), 2.2),
        El::Kold => (20. * rackvidd.sqrt(), 2.4),
    }
}

pub fn steg(pos: &mut Vec3, vel: &mut Vec3, el: El, dt: f32) {
    let g = match el {
        El::Luft | El::Blixt => 0.,
        _ => crate::kropp::G,
    };
    *pos += *vel * dt - Vec3::Y * (0.5 * g * dt * dt);
    vel.y -= g * dt;
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn tomt_ar_tomt_och_balg_kraver_ett_nytt_slag() {
        let mut k = Faltkit::default();
        assert_eq!(k.bruka(1.), None);
        assert!(!k.fyll(El::Luft, false));
        assert_eq!(k.valt, 0);
        k.byt();
        assert_eq!(k.bruka(1.), Some(El::Luft));
        assert_eq!(k.bruka(1.), None);
        for e in [El::Eld, El::Vatten, El::Kold, El::Blixt] {
            k.byt();
            k.vila = 0.;
            assert_eq!(k.i_hand(), Some(e));
            assert_eq!(k.bruka(1.), None);
            assert!(k.fyll(e, true));
            assert_eq!(k.bruka(1.), Some(e));
            k.vila = 0.;
            assert_eq!(k.bruka(1.), None);
        }
        k.byt();
        assert_eq!(k.valt, 0);
    }
    #[test]
    fn flaskan_och_tangen_delar_inte_innehall() {
        let mut k = Faltkit::default();
        k.fyll(El::Vatten, false);
        k.fyll(El::Eld, true);
        assert_eq!(k.bruka(1.), Some(El::Eld));
        assert!(!k.fyll(El::Vatten, true));
        assert_eq!(k.mangd, [0, 0, 3, 0, 0]);
        assert_eq!(k.bruka(1.), None);
    }
    #[test]
    fn fall_ar_oberoende_av_bildfrekvens() {
        for el in El::ALLA {
            let mut p = Vec3::ZERO;
            let mut v = Vec3::X * bana(el, 1.).0;
            let (mut q, mut w) = (p, v);
            for _ in 0..30 {
                steg(&mut p, &mut v, el, 1. / 30.);
            }
            for _ in 0..144 {
                steg(&mut q, &mut w, el, 1. / 144.);
            }
            assert!(p.distance(q) < 0.0001 && v.distance(w) < 0.0001);
            let fall = if matches!(el, El::Luft | El::Blixt) {
                0.
            } else {
                0.5 * crate::kropp::G
            };
            assert!((p.y + fall).abs() < 0.0001);
        }
    }
}
