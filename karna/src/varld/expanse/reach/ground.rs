//! W-09 / ES-15. Trace deposits back to the same ranges as the relief.
//! At a crossing the local face sheltered by the pass wins over latitude.
use super::{SIGHTS, exposure, turn, wave};
use crate::brus::{brus, mjuk};
use crate::kemi::Mark;
use glam::{Vec2, Vec4};

#[derive(Clone, Copy)]
pub struct Bed {
    pub material: Mark,
    pub tint: u32,
    pub trace: Option<(Mark, u32, f32)>,
}

/// Exposure of the four sea routes, in order of frost, dry salt, soot and damp.
pub fn climate(p: Vec2) -> Vec4 {
    // The four columns of the Reach chart follow the four sea routes.
    // The outer corners lie in rain shadows at the seams of two ranges.
    let shore = SIGHTS
        .iter()
        .enumerate()
        .find(|(_, (_, at))| p.distance_squared(*at) < 3800. * 3800.);
    let local = |i: usize| [Vec4::X, Vec4::Y, Vec4::Z, Vec4::W][i % 4];
    if let Some((i, &(_, at))) = shore
        && p.distance_squared(at) < 560. * 560.
    {
        return local(i);
    }
    let a = turn(p);
    let fold = wave(a, 6200.) + 0.41 * wave(p, 2400.);
    let teeth = wave(p, 1270.) + 0.37 * wave(a, 830.);
    let (east, south, vertical) = exposure(p, fold, teeth);
    let w = Vec4::W
        .lerp(Vec4::Y, east)
        .lerp(Vec4::X.lerp(Vec4::Z, south), vertical);
    if let Some((i, &(_, at))) = shore {
        w.lerp(local(i), mjuk(3800., 560., p.distance(at)))
    } else {
        w
    }
}

pub fn ground(p: Vec2, h: f32, ny: f32) -> Bed {
    use Mark::*;
    let bed = |material, tint| Bed {
        material,
        tint,
        trace: None,
    };
    if let Some((material,tint))=super::waters::ground(p,h,ny) {return bed(material,tint);}
    if h < 0. {
        return bed(Vatten, 0x897e66);
    }
    let w = climate(p);
    let grain = brus(p.x / 19., p.y / 31.);
    let wind = turn(p);
    let drift = brus(wind.x / 136., wind.y / 47.);
    let pocket = 0.46 * grain + 0.54 * drift;
    let rock = if w.x > 0.42 {
        0x72889a
    } else if w.y > 0.42 {
        0xb67345
    } else if w.z > 0.42 {
        0x453b41
    } else {
        0x66715c
    };
    // Exposed rock sheds snow and silt. Neither working traces nor a
    // drifting seed bank can turn a cliff or submerged bed into tinder.
    if ny < 0.72 {
        return bed(Sten, rock);
    }
    let mut group = if ny < 0.83 - 0.09 * pocket {
        bed(Sten, rock)
    } else if w.x + (h - 35.).clamp(-35., 55.) * 0.002 + 0.18 * (drift - 0.5) > 0.51 {
        // Snow at sea level by the ice. Higher up the scour shows blue slate.
        if pocket < 0.21 || (h < 1.6 && grain < 0.46) {
            bed(Sten, 0x688190)
        } else {
            bed(Sno, if drift > 0.49 { 0xe2eff3 } else { 0xabc8d9 })
        }
    } else if w.y + 0.16 * (grain - 0.5) > 0.46 {
        // Salt at the pan floor and red sand against the raised benches.
        if h > 32. && pocket < 0.32 {
            bed(Sten, 0xba8355)
        } else if h < 11. + 6. * drift {
            bed(Sand, 0xf2e5bf)
        } else {
            bed(Sand, if grain > 0.46 { 0xe5b572 } else { 0xca8a54 })
        }
    } else if w.z + 0.19 * (drift - 0.5) > 0.43 {
        if ny < 0.91 || pocket < 0.32 {
            bed(Sten, 0x463b40)
        } else {
            bed(
                Aska,
                if h < 4. {
                    0x403839
                } else if grain > 0.42 {
                    0x895746
                } else {
                    0x675056
                },
            )
        }
    } else if h < 1.4 && grain < 0.60 {
        bed(Sand, 0xc0ad80)
    } else if (h < 6. && pocket > 0.35) || (pocket > 0.69 && ny > 0.91) {
        bed(Moss, 0x48664a)
    } else if pocket < 0.31 {
        bed(Ljung, 0x9b775e)
    } else {
        bed(Gras, if grain > 0.44 { 0x819747 } else { 0x557848 })
    };
    // Follow the same range and wind bands as the relief. The shoulders
    // of the moraine and volcanic slopes shed gravel below the bare face.
    // Western pools drain from the silty edge through peat into pasture.
    group = match group.material {
        Sten | Aska if w.z > 0.53 && h > 8. && crate::varld::soil::vein(p, h) => {
            bed(Mineral, 0x658882)
        }
        Sten | Sno | Aska if (0.82..0.92).contains(&ny) && pocket < 0.53 => {
            bed(Grus, if w.x > 0.45 { 0x929ca6 } else { 0x88726a })
        }
        Sten | Sand if w.y > 0.52 && h > 18. && crate::varld::soil::vein(p, h) => {
            bed(Mineral, 0x669183)
        }
        Gras | Moss | Ljung if w.w > 0.42 => match crate::varld::soil::fen(p, h, ny) {
            Some(Lera) => bed(Lera, 0x795742),
            Some(Torv) => bed(Torv, 0x584832),
            _ if ny < 0.9 => bed(Grus, 0x93806a),
            _ if grain < 0.24 && h > 6. => bed(Jord, 0x956137),
            _ => group,
        },
        _ => group,
    };
    group.trace = super::super::landings::wear(p);
    if let Some((material, _, cover)) = group.trace
        && cover >= 0.5
    {
        group.material = material;
    }
    group
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{expanse::prospect, mark_typ, surface_floor};
    #[test]
    fn climate_reaches_all_twenty_shelters_and_respects_the_bank() {
        for (i, &(name, at)) in SIGHTS.iter().enumerate() {
            let path = prospect::work_path(i);
            let mut matching = 0;
            for step in (0..=20).map(|k| at.lerp(path[2], k as f32 / 20.)) {
                let h = surface_floor(step.x, step.y);
                let b = ground(step, h, 1.);
                assert_eq!(b.material, mark_typ(step.x, step.y, h, 1.));
                assert_eq!(ground(step, -0.01, 1.).material, Mark::Vatten);
                assert_eq!(ground(step, h, 0.65).material, Mark::Sten);
                if match i % 4 {
                    0 => b.material == Mark::Sno,
                    1 => b.material == Mark::Sand,
                    2 => b.material == Mark::Aska,
                    _ => b.material.brinner(),
                } {
                    matching += 1;
                }
            }
            assert!(matching >= 8, "{name}: {matching}");
        }
    }
}
