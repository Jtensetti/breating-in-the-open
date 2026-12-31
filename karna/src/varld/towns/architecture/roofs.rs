use super::shell::height;
use super::*;
use RoofKind::*;

/// A roof's silhouette is set by the work below it and the weather. The
/// region has more influence on pitch than neighbouring households do.
pub fn roofs(b: &Building, mut emit: impl FnMut(Roof)) {
    use Use::*;
    let (x, z) = (b.hx, b.hz);
    let y = b.floors as f32 * height(b);
    let batch = (b.seed >> 10) % 7;
    let climate = match b.style {
        Style::Frost => 0.79,
        Style::Slate | Style::Timber => 0.61,
        Style::Vault | Style::Ochre => 0.31,
        _ => 0.45,
    };
    let pitch = climate + (batch as f32 - 3.) * 0.035;
    let full = (x * pitch).clamp(1.05, 3.55);
    let (kind, rise) = match b.kind {
        Monument | Ruin => return,
        Castle | Dungeon => (Flat, 0.22),
        Palace => (Hip, 2.50),
        Tent => (Pavilion, (x * 0.64).min(2.35)),
        Tower if matches!(b.style, Style::Ochre | Style::Vault) => (Flat, 0.27),
        Tower => (Spire, 3.76 + batch as f32 * 0.19),
        Barn => (Gable, full.max(2.5)),
        Stable => (Hip, full.max(1.85)),
        Forge if !matches!(b.style, Style::Frost | Style::Timber) => (Shed, full.min(2.5)),
        Hall => (Hip, full.max(2.65)),
        Inn => (Gable, full.max(2.42)),
        _ => match b.style {
            Style::Frost => (if batch < 5 { Gable } else { Hip }, full),
            Style::Ochre | Style::Vault if batch < 3 => (Flat, 0.18),
            Style::Salt | Style::Sail if batch < 4 => (Hip, full),
            Style::Cinder | Style::Timber if batch == 5 => (Shed, 1.67),
            _ => (if batch < 3 { Hip } else { Gable }, full),
        },
    };
    let overhang = if kind == Flat { 0.02 } else { EAVE };
    emit(Roof {
        centre: Vec3::Y * y,
        half: vec2(x, z) + Vec2::splat(overhang),
        rise,
        kind,
    });

    // A recognisable middle distance above the eaves. The offset keep
    // leaves a defensible circuit on the wall-walk. The tall lantern sits
    // over the audience chamber, and the broken lintel faces the road.
    match b.kind {
        Castle => emit(Roof {
            centre: vec3(-0.12 * x, y + 3.8, -0.22 * z),
            half: vec2(x * 0.32, z * 0.30) + Vec2::splat(EAVE),
            rise: 3.2,
            kind: Gable,
        }),
        Palace => emit(Roof {
            centre: vec3(0., y + 4., -0.13 * z),
            half: Vec2::splat(2.45 + EAVE),
            rise: 3.85,
            kind: Spire,
        }),
        Dungeon => {
            for s in [-1., 1.] {
                emit(Roof {
                    centre: vec3(
                        3.2 * s,
                        y + if side(b) == s { 3.67 } else { 2.60 },
                        z - 1.17,
                    ),
                    half: vec2(1.05, 1.22),
                    rise: 0.31,
                    kind: Flat,
                });
            }
        }
        _ => {}
    }

    // A gatehouse carries a different pair of watch boxes on the town
    // side and the road side. The two court lanterns sit further inboard.
    if matches!(b.kind, Castle | Palace) {
        let court = b.kind == Palace;
        for sx in [-1., 1.] {
            for sz in [-1., 1.] {
                if court && sz < 0. {
                    continue;
                }
                let span = if court {
                    1.70
                } else if sz > 0. {
                    1.42
                } else {
                    1.23
                };
                let foot = vec3(sx * (x - span), y, sz * (z - span));
                let (lift, rise) = if court {
                    (2.31, 2.58)
                } else if sz > 0. {
                    (1.45, 1.9)
                } else {
                    (1.06, 1.46)
                };
                emit(Roof {
                    centre: foot + Vec3::Y * lift,
                    half: Vec2::splat(span + EAVE),
                    rise,
                    kind: if court { Pavilion } else { Spire },
                });
            }
        }
    }
}

impl Plan<'_> {
    pub(super) fn crown(&mut self) {
        let b = self.b;
        let y = height(b) * b.floors as f32;
        if b.kind != Use::Tent {
            self.block(
                Tag::Floor,
                vec3(0., y - SLAB, 0.),
                b.hx - WALL * 0.7,
                b.hz - WALL * 0.7,
                SLAB,
            );
        }
        roofs(b, |r| {
            if r.centre.y > y {
                let overhang = if r.kind == Flat { 0.02 } else { EAVE };
                self.block(
                    Tag::Post,
                    r.centre.with_y(y),
                    r.half.x - overhang,
                    r.half.y - overhang,
                    r.centre.y - y,
                );
            }
            hull(self, r);
            if r.kind == Flat && r.centre.y == y {
                let fortified = matches!(b.kind, Use::Tower | Use::Castle | Use::Dungeon);
                // The wall-walk has a low continuous breastwork. Omit
                // merlons at corners served by a projecting watch box.
                let recess = if b.kind == Use::Castle { 2.85 } else { 0.26 };
                for s in [-1., 1.] {
                    for face in [false, true] {
                        let (run, across) = if face { (b.hx, b.hz) } else { (b.hz, b.hx) };
                        let len = run - recess;
                        let at = |u, h| vec3(u, y + r.rise + h, s * (across - 0.18));
                        let yaw = if face { 0. } else { FRAC_PI_2 };
                        let orient = |v: Vec3| if face { v } else { vec3(v.z, v.y, v.x) };
                        self.slab(Tag::Wall, orient(at(0., 0.19)), vec3(len, 0.19, 0.18), yaw);
                        if fortified {
                            let n = (len / 0.93).ceil() as usize;
                            for i in 0..n {
                                let u = len * ((2 * i + 1) as f32 / n as f32 - 1.);
                                self.slab(
                                    Tag::Post,
                                    orient(at(u, 0.75)),
                                    vec3(0.42, 0.37, 0.18),
                                    yaw,
                                );
                            }
                        }
                    }
                }
            }
        });
    }
}

/// A step approximation of the *same* pitch used by the renderer. The host
/// accepts oriented boxes. A single flat box would let a glider disappear
/// through the ridge or hover a storey above the eaves.
fn hull(p: &mut Plan, r: Roof) {
    let count = (r.rise / 0.28).ceil().max(1.) as usize;
    let dy = r.rise / count as f32;
    let (x, z) = (r.half.x, r.half.y);
    for i in 0..count {
        let u = (i as f32 + 0.5) / count as f32;
        let (shift, hx, hz) = match r.kind {
            Gable => (0., x * (1. - u), z - 0.30),
            Hip if x > z => (0., x - 0.75 * z * u, z * (1. - u)),
            Hip => (0., x * (1. - u), z - 0.75 * x * u),
            Spire | Pavilion => (0., x * (1. - u), z * (1. - u)),
            Shed => (-(x - 0.15) * u + 0.15, (x - 0.15) * (1. - u), z - 0.30),
            Flat => (0., x, z),
        };
        let foot = r.centre + vec3(shift, dy * i as f32, 0.);
        if p.b.kind == Use::Tent && i + 1 < count {
            // Keep the space inside the canopy hollow.
            let wx = (x / count as f32 * 0.56).min(hx);
            let wz = (z / count as f32 * 0.56).min(hz);
            for s in [-1., 1.] {
                p.block(Tag::Roof, foot + Vec3::X * (s * hx), wx, hz + wz, dy);
                p.block(Tag::Roof, foot + Vec3::Z * (s * hz), hx + wx, wz, dy);
            }
        } else {
            p.block(Tag::Roof, foot, hx, hz, dy);
        }
    }
}
