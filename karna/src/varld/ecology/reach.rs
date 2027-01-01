//! Canopies break on exposed spurs and return in the lee. The field also
//! colours the forest floor between individual stems and across chunk edges.
use super::{Kind, Plant};
use crate::{
    brus::{brus, hash, mjuk},
    kemi::Mark,
    varld::{
        self, Bit,
        expanse::{landings, prospect, reach},
        woodland::Stand,
    },
};
use Kind::*;
use Stand::*;
use glam::{Vec2, vec2, vec3};

pub(super) fn field(p: Vec2, period: f32) -> f32 {
    let a = p.rotate(vec2(0.8, 0.6)) / period;
    brus(a.x + 123.1, a.y - 53.8)
}

pub(crate) fn stand(p: Vec2, y: f32, m: Mark) -> Option<Stand> {
    if y < 0. || y > 115. {
        return None;
    }
    if matches!(m, Mark::Torv | Mark::Lera) || m == Mark::Moss && y < 3.6 {
        return Some(Bog);
    }
    if matches!(m, Mark::Sand | Mark::Sten | Mark::Grus) {
        return (y < 4.2).then_some(Skerry);
    }
    if !matches!(
        m,
        Mark::Gras | Mark::Moss | Mark::Ljung | Mark::Sno | Mark::Jord
    ) {
        return None;
    }
    let cover = field(p, 131.) + 0.34 * (field(p, 39.) - 0.5);
    let snowy = m == Mark::Sno;
    if cover < 0.31 + if snowy { 0.14 } else { 0. } + 0.38 * mjuk(53., 99., y) {
        return Some(Clearing);
    }
    let needles = field(p + vec2(612., 47.), 217.) + 0.32 * mjuk(27., 78., y);
    // Ash from the south and rain from the west meet in one belt. Rich, wet
    // ground there carries tall figs over palms.
    let air = reach::climate(p);
    if !snowy && y < 70. && air.w > 0.34 && air.z > 0.16 {
        return Some(Jungle);
    }
    Some(if snowy || needles > 0.67 {
        Conifer
    } else if needles < 0.39 {
        Broadleaf
    } else {
        Mixed
    })
}

// A clear fork and a view to the first crest. Keep the two paths around
// the obstacle readable even before detailed terrain has streamed in.
pub(super) fn open(p: Vec2) -> bool {
    if varld::vag_avst(p) < 6.5 || varld::passages::near_freight(p) {
        return true;
    }
    for (i, &(_, a)) in reach::SIGHTS.iter().enumerate() {
        let q = p - a;
        if q.length_squared() > 425. * 425. {
            continue;
        }
        let axis = prospect::bearing(i);
        let d = q.dot(axis);
        return q.length_squared() < 22. * 22.
            || d > 0. && q.dot(axis.perp()).abs() < 5. + d * 0.095
            || i < 4
                && landings::fixtures()
                    .iter()
                    .any(|f| f.solid.avst(p.x, p.y).0 < 5.);
    }
    false
}

pub(super) fn root(p: Vec2) -> Option<(f32, Mark, f32)> {
    let lo = (p * 0.5).floor() * 2.;
    let corners = [
        lo,
        lo + Vec2::X * 2.,
        lo + Vec2::Y * 2.,
        lo + Vec2::splat(2.),
    ]
    .map(reach::height);
    let ny = Bit::normal_y(corners);
    let f = (p - lo) * 0.5;
    let y = Bit::triangle(corners, f.x, f.y);
    if !(0.35..115.).contains(&y) || ny < 0.86 {
        return None;
    }
    let bank = reach::contact(p);
    if bank.is_some_and(|s| {
        s.hot || s.lava || s.glacier || s.cascade > 0. || y < s.level + 0.12 || s.lip < 1.2
    }) {
        return None;
    }
    let m = reach::ground(lo + Vec2::ONE, Bit::triangle(corners, 0.5, 0.5), ny).material;
    if matches!(m, Mark::Vatten | Mark::Lava | Mark::Mineral) {
        return None;
    }
    Some((y, m, bank.map_or(f32::INFINITY, |s| s.lip)))
}

fn choice(p: Vec2, y: f32, m: Mark, bank: f32, t: f32, s: f32) -> Option<Kind> {
    let wet = bank < 12.;
    let dry = m == Mark::Sand && reach::climate(p).y > 0.45;
    if let Some(strip) = super::tillage::strip(p, varld::vag_avst(p), m) {
        return if strip.hedge && bank > 4. { super::tillage::hedge(t, s) } else { None };
    }
    let grove = stand(p, y, m);
    // The vanished orchard leaves short rows of sawn crowns and new birch.
    // Gaps where the cart trail cut through it are still bare.
    let q = p - reach::SIGHTS[19].1;
    if q.length_squared() < 175. * 175.
        && matches!(grove, Some(Broadleaf | Mixed | Clearing | Conifer))
        && (q.dot(vec2(0.6, 0.8)) + 2.).rem_euclid(15.) < 4.5
    {
        return Some(if s < 0.48 {
            Stump
        } else if s < 0.74 {
            Snag
        } else {
            Birch
        });
    }
    let k = if dry {
        if wet && t < 0.51 {
            if s < 0.42 { Palm } else { Reed }
        } else if t < 0.055 && field(p, 66.) > 0.39 {
            Thistle
        } else {
            return None;
        }
    } else if m == Mark::Aska {
        if t > 0.24 || field(p, 95.) < 0.4 {
            return None;
        }
        if wet {
            Rush
        } else if s < 0.17 {
            Snag
        } else if s < 0.30 {
            Stump
        } else {
            Thistle
        }
    } else if wet && !matches!(m, Mark::Sno | Mark::Sten) {
        if t > 0.69 {
            return None;
        }
        if s < 0.18 && bank > 4. {
            Alder
        } else if s < 0.62 {
            Reed
        } else {
            Rush
        }
    } else {
        match grove? {
            Skerry => {
                if t > 0.18 {
                    return None;
                }
                if s < 0.55 { Moss } else { Heath }
            }
            Bog => {
                if t > 0.84 {
                    return None;
                }
                if s < 0.18 {
                    Alder
                } else if s < 0.28 {
                    Snag
                } else if s < 0.73 {
                    Rush
                } else {
                    Fern
                }
            }
            Clearing => {
                if t > 0.26 {
                    return None;
                }
                if s < 0.08 && m != Mark::Sno {
                    Stump
                } else if s < 0.53 || m == Mark::Sno {
                    Heath
                } else {
                    Fern
                }
            }
            Jungle => {
                if t > 0.93 {
                    return None;
                }
                if s < 0.30 {
                    Fig
                } else if s < 0.52 {
                    Palm
                } else if s < 0.60 {
                    Alder
                } else if s < 0.65 {
                    Log
                } else if s < 0.86 {
                    Fern
                } else {
                    Bracken
                }
            }
            g => {
                if t > 0.86 || m == Mark::Sno && t > 0.52 {
                    return None;
                }
                if s < 0.054 {
                    Snag
                } else if s < 0.10 {
                    Log
                } else if s < 0.14 {
                    Stump
                } else if s < 0.30 {
                    if g == Conifer { Heath } else { Fern }
                } else if g == Conifer || g == Mixed && s > 0.64 {
                    if field(p, 53.) > 0.52 { Fir } else { Pine }
                } else if s < 0.48 {
                    Birch
                } else {
                    Oak
                }
            }
        }
    };
    Some(k)
}

// Layered clumps accumulate beside fallen timber and on damp verges.
// Use a bent fan of increasing radii rather than repeating a flower ring.
fn thicket(
    p: Vec2,
    base: Vec2,
    kind: Kind,
    roll: impl Fn(i32) -> f32,
    emit: &mut impl FnMut(Plant),
) {
    let patch = field(p + vec2(-217., 96.), 28.);
    let nurse = matches!(kind, Log | Snag | Stump | Alder);
    if patch + if nurse { 0.19 } else { 0. } < 0.43 + 0.30 * roll(22) {
        return;
    }
    let phase = roll(23) * std::f32::consts::TAU;
    let width = 1.6 + roll(24) * 2.8;
    let count = 3 + (patch * 5.) as i32;
    for n in 0..count {
        let angle = phase + width * (n as f32 * 0.618_034).fract();
        // Reserve the 1.36 m ring for duff and stay in the parent seed
        // square. At the outer corners XZ coordinates round to 31.25 mm.
        let d = if n == 0 { 0.80 } else { 1.38 + 0.32 * n as f32 } + 0.22 * roll(n + 30);
        let q = p + Vec2::from_angle(angle) * d;
        let local = q - base;
        if local.min_element() < 0. || local.max_element() >= 8. || open(q) {
            continue;
        }
        let Some((y, m, bank)) = root(q) else {
            continue;
        };
        if !matches!(
            m,
            Mark::Gras | Mark::Ljung | Mark::Jord | Mark::Moss | Mark::Torv
        ) || bank < 2.8
        {
            continue;
        }
        let seed = roll(n + 40);
        let kind = if seed < 0.14 {
            Moss
        } else if m == Mark::Ljung || kind == Heath && seed < 0.8 {
            Heath
        } else {
            Fern
        };
        emit(Plant {
            pos: vec3(q.x, y, q.y),
            kind,
            yaw: -angle,
            scale: 0.60 + roll(n + 50) * 0.97,
        });
    }
}

pub(super) fn scatter(lo: Vec2, size: f32, ground_cover: bool, emit: &mut impl FnMut(Plant)) {
    let dim = (size / 8.) as i32;
    for z in 0..dim {
        for x in 0..dim {
            let base = lo + vec2(x as f32, z as f32) * 8.;
            let id = (base / 8.).as_ivec2();
            let roll = |n: i32| hash(id.x + n * 1543, id.y - n * 4639);
            let p = base + Vec2::splat(1.6) + vec2(roll(1), roll(2)) * 4.8;
            let Some((y, m, bank)) = root(p) else {
                continue;
            };
            let Some(mut kind) = choice(p, y, m, bank, roll(3), roll(4)) else {
                continue;
            };
            if open(p) {
                continue;
            }
            let mut scale = 0.76 + 0.57 * roll(5);
            let yaw = roll(6) * std::f32::consts::TAU;
            if bank < 3. && matches!(kind, Alder | Palm | Log | Snag) {
                kind = Rush;
            }
            if kind == Log {
                // Windfall must rest on both ends. On broken ground leave a snag.
                scale = scale.min(1.);
                let d = Vec2::from_angle(-yaw) * (2.45 * scale);
                if [p + d, p - d]
                    .into_iter()
                    .any(|q| open(q) || !root(q).is_some_and(|(h, _, _)| (h - y).abs() < 0.22))
                {
                    kind = Snag;
                }
            }
            // At a break in the canopy the seed bed survives as low growth.
            let span = match kind {
                Snag => 1.35,
                Fir | Birch => 3.,
                Oak | Pine | Alder | Palm => 4.8,
                Fig => 6.4,
                _ => 0.,
            };
            if span > 0. && prospect::crosses_view(p, span * scale) {
                kind = match kind {
                    Alder => Rush,
                    Palm => Reed,
                    Fir | Pine => Heath,
                    Snag if m == Mark::Aska => Thistle,
                    _ if m == Mark::Sno => Heath,
                    _ => Fern,
                };
            }
            emit(Plant {
                pos: vec3(p.x, y, p.y),
                kind,
                yaw,
                scale,
            });
            if !ground_cover {
                continue;
            }
            if matches!(
                m,
                Mark::Gras | Mark::Jord | Mark::Moss | Mark::Ljung | Mark::Torv
            ) {
                thicket(p, base, kind, roll, emit);
            }
            let cover = match kind {
                Oak | Birch | Alder | Fig => {
                    if roll(7) < 0.64 {
                        Litter
                    } else {
                        Fern
                    }
                }
                Pine | Fir if m != Mark::Sno => {
                    if roll(7) < 0.75 {
                        Needle
                    } else {
                        Moss
                    }
                }
                Snag | Log | Stump if matches!(m, Mark::Moss | Mark::Gras) => Moss,
                _ => continue,
            };
            // Offset inside the same eight metre square, even at negative addresses.
            let q = p + Vec2::from_angle(yaw) * 1.36;
            if let Some((h, n, _)) = root(q)
                && (h - y).abs() < 0.35
                && n != Mark::Sno
                && !open(q)
            {
                emit(Plant {
                    pos: vec3(q.x, h, q.y),
                    kind: cover,
                    yaw: -yaw,
                    scale,
                });
            }
        }
    }
}
