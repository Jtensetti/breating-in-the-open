//! Canopy, understory and ground cover share one survey at world scale.
//! The low-frequency fields outlive a tile and individual tree rolls.
use super::{Mark, Objekt, Vec2, brus, lerp, mjuk, vec2};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Stand {
    Broadleaf,
    Conifer,
    Mixed,
    Clearing,
    Bog,
    Skerry,
}
use Stand::*;

pub fn survey(p: Vec2, y: f32, m: Mark) -> Option<Stand> {
    if matches!(m, Mark::Torv | Mark::Lera) && (0.0..7.).contains(&y) {
        return Some(Bog);
    }
    // The woodland survey of the home islands ends at the sea.
    // On the far chart only low western peat changes the animal's gait.
    if p.abs().max_element() > super::LOCAL_HALF {
        return (m == Mark::Moss && (0.0..3.6).contains(&y)).then_some(Bog);
    }
    let d = p.length_squared();
    if d < 240. * 240.
        || y < 0.
        || !matches!(
            m,
            Mark::Gras | Mark::Jord | Mark::Ljung | Mark::Sno | Mark::Moss | Mark::Sand
        )
    {
        return None;
    }
    if d > 1450. * 1450. {
        if (1530. * 1530. ..1790. * 1790.).contains(&d) && y < 9. {
            return Some(Skerry);
        }
        if !matches!(super::bygd(p), 0 | 1 | 2 | 4 | 8 | 9 | 11) {
            return None;
        }
    } else if super::pragel(p)[0] > 0.4 || super::pragel(p)[3] > 0.4 {
        return None;
    }
    let damp = brus(p.x * 0.016 + 24., p.y * 0.013);
    if y < 3.6 && (m == Mark::Moss || damp > 0.49) {
        return Some(Bog);
    }
    if m == Mark::Sand || y > 82. {
        return None;
    }
    let opening =
        brus(p.x * 0.010 + 50., p.y * 0.012) + 0.19 * (brus(p.x * 0.038, p.y * 0.042) - 0.5);
    if opening < 0.36 || y > 66. && opening < 0.6 {
        return Some(Clearing);
    }
    let cold = brus(p.x * 0.0058 + 3., p.y * 0.0065 - 19.)
        + 0.27 * mjuk(12., 65., y)
        + if m == Mark::Sno { 0.33 } else { 0. }
        - 0.23 * damp;
    Some(if cold < 0.32 {
        Broadleaf
    } else if cold > 0.60 {
        Conifer
    } else {
        Mixed
    })
}

pub(super) fn plant(grove: Stand, p: Vec2, s: f32, t: f32) -> Option<Objekt> {
    use Objekt::*;
    if grove == Skerry {
        return (s < 0.29).then_some(Sten);
    }
    if grove == Clearing {
        return (t < 0.036).then_some(if s < 0.5 { Stubbe } else { Sten });
    }
    if grove == Bog {
        return match t {
            t if t < 0.4 => Some(Rush),
            t if t < 0.49 => Some(Alder),
            t if t < 0.60 => Some(Svamptrad),
            _ => None,
        };
    }
    let density = 0.45 + brus(p.x * 0.022 + 31., p.y * 0.024) * 0.54;
    if t > density {
        return None;
    }
    if s < 0.06 {
        return Some(Sten);
    }
    if s < 0.11 {
        return Some(Stubbe);
    }
    if s < 0.155 {
        return Some(Windfall);
    }
    if s < 0.23 && grove != Conifer {
        return Some(Litter);
    }
    let needle = grove == Conifer || grove == Mixed && s > 0.59;
    Some(match (needle, t < density * 0.4) {
        (true, true) => Fir,
        (true, false) => Gran,
        (false, true) => Alder,
        (false, false) => Lov,
    })
}

// Exposed rock ribs break the surface in the inner strait. Keep a
// navigable channel on both sides, plus open water beside each causeway.
pub(super) fn shore(p: Vec2, i: usize, h: f32, vag: f32, sund: f32) -> f32 {
    if sund < 86. && vag > 72. && matches!(i, 0 | 1 | 2 | 8 | 9 | 10 | 11) {
        let axis = super::YTTRE[i].mitt.normalize();
        let a = p.dot(axis);
        let b = p.dot(axis.perp());
        let rock = brus(a * 0.045, b * 0.017);
        let rib = 8.2 * mjuk(0.61, 0.93, rock) - 2.4 + brus(a * 0.19, b * 0.09);
        return lerp(h, h.max(rib), mjuk(86., 46., sund) * mjuk(72., 111., vag));
    }
    if matches!(i, 1 | 9) && h > -2. && h < 7. && vag > 30. && sund > 230. {
        // Pools are at sea level. The hummocks rise just above the water.
        let wet = mjuk(30., 65., vag) * mjuk(7., 3., h) * mjuk(-2., 0., h) * mjuk(230., 320., sund);
        let q = p * vec2(0.036, 0.044);
        return lerp(h, 0.3 + (brus(q.x, q.y) - 0.5) * 3.2, wet);
    }
    h
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{Varld, YTTRE, vag_avst};
    #[test]
    fn survey_sees_stands_glades_peat_rock_and_real_deadwood() {
        let w = Varld::ny();
        let mut counts = [0usize; 6];
        let mut roles = [0usize; 6];
        let models = [
            Objekt::Alder,
            Objekt::Fir,
            Objekt::Stubbe,
            Objekt::Windfall,
            Objekt::Rush,
            Objekt::Litter,
        ];
        for site in [1, 2, 8, 9, 11] {
            let axis = YTTRE[site].mitt.normalize();
            for r in (1600..3190).step_by(53) {
                for offset in (-380..380).step_by(53) {
                    let p = axis * r as f32 + axis.perp() * offset as f32;
                    let y = w.hojd(p.x, p.y, false);
                    if let Some(stand) = survey(p, y, w.mark(p.x, p.y, false)) {
                        counts[stand as usize] += 1;
                    }
                    for o in &w
                        .bit(
                            false,
                            (p.x / 32.).floor() as i32,
                            (p.y / 32.).floor() as i32,
                        )
                        .obj
                    {
                        if let Some(i) = models.iter().position(|m| *m == o.sort) {
                            roles[i] += 1;
                            if i < 4 {
                                assert!(o.hinder().is_some());
                                assert!(vag_avst(vec2(o.pos.x, o.pos.z)) > 4.0);
                            }
                        }
                    }
                }
            }
        }
        eprintln!("Ground {counts:?}, models {roles:?}");
        assert!(counts.into_iter().all(|n| n > 0) && roles.into_iter().all(|n| n > 0));
    }
}
