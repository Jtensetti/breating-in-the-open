//! Survey-specific proportions shared with the facade renderer. A roof
//! returns metres at the eaves. The street uses the same dimensions for
//! glider landings, the material below a tool, and the camera.
use super::*;

/// Height then radius, both normalized. The first rim fits the drum.
/// The shoulder curves out past its supports before the pointed crown.
pub const ONION: &[(f32, f32)] = &[
    (0., 0.72),
    (0.035, 0.78),
    (0.10, 0.895),
    (0.19, 0.973),
    (0.285, 1.),
    (0.38, 0.984),
    (0.49, 0.914),
    (0.605, 0.783),
    (0.73, 0.566),
    (0.84, 0.321),
    (0.92, 0.149),
    (0.97, 0.069),
    (1., 0.018),
];

/// Attached frontages have a shorter entrance stair and no side overhang.
pub fn apron_depth(b: &Building) -> f32 {
    if matches!(b.front(), Front::Terrace | Front::Neon) {
        1.15
    } else {
        2.40
    }
}

pub fn italian(b: &Building) -> bool {
    b.front() == Front::Terrace
        && b.seed
            .wrapping_mul(0x9e3779b9)
            .rotate_left(11)
            .is_multiple_of(5)
}
pub fn stepped_gable(b: &Building) -> bool {
    b.front() == Front::Terrace
        && !italian(b)
        && b.seed.wrapping_mul(0x9e3779b9).rotate_left(5) % 7 < 3
}

pub(super) fn profile_roofs(b: &Building, mut emit: impl FnMut(Roof)) {
    use RoofKind::*;
    let (x, z) = (b.hx, b.hz);
    let y = b.floors as f32 * STOREY;
    if b.front() == Front::Terrace {
        let pitch = 0.76 + ((b.seed.wrapping_mul(73) >> 3) % 8) as f32 * 0.043;
        let eave = if stepped_gable(b) { 0. } else { 0.31 };
        let (rise, kind) = if italian(b) {
            (x * 0.52, Hip)
        } else {
            (x * pitch, Gable)
        };
        emit(Roof {
            centre: Vec3::Y * y,
            half: vec2(x, z + eave),
            rise,
            kind,
        });
        return;
    }
    let rise = if b.front() == Front::Neon { 0.20 } else { 0.22 };
    emit(Roof {
        centre: Vec3::Y * y,
        half: vec2(x, z),
        rise,
        kind: Flat,
    });
    if b.front() == Front::Court {
        emit(Roof {
            centre: vec3(0., y + 3.7, -0.08 * z),
            half: Vec2::splat(0.53 * x.min(z)),
            rise: 8.3,
            kind: Spire,
        });
        for sx in [-1., 1.] {
            for sz in [-1., 1.] {
                emit(Roof {
                    centre: vec3(sx * (x - 1.08), y + 9., sz * (z - 1.08)),
                    half: Vec2::splat(1.10),
                    rise: 2.30,
                    kind: Spire,
                });
            }
        }
    }
}

/// A common lift and ventilation core, a stepped machine hall, or a long
/// ribbed sun-break. These are solid, even when seen from the High Drift.
pub fn glass_crown(b: &Building, mut emit: impl FnMut(Part)) {
    if b.front() != Front::Glass {
        return;
    }
    let (x, z) = (b.hx, b.hz);
    let y = b.floors as f32 * STOREY + 0.22;
    let mut add = |tag: Tag, c: Vec3, hx: f32, hz: f32, height: f32| {
        emit(Part {
            tag,
            centre: c + Vec3::Y * (y + height * 0.5),
            half: vec3(hx, height * 0.5, hz),
            yaw: 0.,
            solid: true,
        });
    };
    // Keep an open vertical approach to the centre of every tower deck.
    // The stepped plant stands above the service aisle, the fins over
    // the rear bays and the aerial above the stair side of the building.
    let s = side(b);
    match b.seed % 3 {
        0 => {
            add(
                Tag::Wall,
                vec3(-s * x * 0.51, 0., 0.),
                x * 0.36,
                z * 0.70,
                2.4,
            );
            add(
                Tag::Wall,
                vec3(-s * x * 0.53, 2.4, -z * 0.14),
                x * 0.29,
                z * 0.53,
                2.8,
            );
            for end in [-1., 1.] {
                add(
                    Tag::Post,
                    vec3(-s * x * 0.69, 5.2, z * 0.28 * end),
                    0.11,
                    0.13,
                    if end > 0. { 3.8 } else { 2.4 },
                );
            }
        }
        1 => {
            add(Tag::Wall, vec3(0., 0., -z * 0.51), x * 0.64, z * 0.36, 2.0);
            for n in 0..5 {
                let t = n as f32 / 4.;
                add(
                    Tag::Post,
                    vec3(s * x * (t - 0.5), 2., -z * 0.51),
                    0.16,
                    z * 0.31,
                    0.7 + 3.8 * t,
                );
            }
        }
        _ => {
            let core = s * x * 0.52;
            add(Tag::Wall, vec3(core, 0., z * 0.15), x * 0.37, z * 0.50, 3.8);
            add(Tag::Wall, vec3(core, 3.8, 0.), x * 0.22, z * 0.31, 1.65);
            add(
                Tag::Post,
                vec3(core + s * x * 0.12, 5.45, 0.),
                0.17,
                0.17,
                5.42,
            );
        }
    }
}

impl Plan<'_> {
    pub(super) fn profile_crown(&mut self, r: Roof) {
        let b = self.b;
        let y = STOREY * b.floors as f32;
        if r.kind == RoofKind::Spire {
            // The broad drum and the minarets are circular, not a solid
            // square around each curve. Six overlapping radial boxes cover
            // a complete disk with a radius error under two percent.
            let radius = r.half.x;
            let mut disc = |bottom: f32, top: f32, size: f32| {
                // Lap adjacent courses below the visible surface. Rays at
                // the exact height of a joint still meet a solid skin.
                let bottom = bottom - 0.012;
                for n in 0..6 {
                    self.slab(
                        Tag::Roof,
                        r.centre.with_y((bottom + top) * 0.5),
                        vec3(size * 0.982, (top - bottom) * 0.5, size * 0.263),
                        n as f32 * PI / 6.,
                    );
                }
            };
            disc(y + 0.22, r.centre.y, radius * ONION[0].1);
            for pair in ONION.windows(2) {
                let [(lo, a), (hi, c)] = [pair[0], pair[1]];
                let cuts = ((hi - lo) * r.rise / 0.32).ceil() as usize;
                for i in 0..cuts {
                    let t = i as f32 / cuts as f32;
                    let step = (hi - lo) * r.rise / cuts as f32;
                    let bottom = r.centre.y + lo * r.rise + i as f32 * step;
                    disc(
                        bottom,
                        bottom + step,
                        radius * (a + (c - a) * (t + 0.5 / cuts as f32)),
                    );
                }
            }
            return;
        }
        super::roofs::hull(self, r);
        let at = y + r.rise;
        match b.front() {
            Front::Terrace if stepped_gable(b) => {
                // Seven masonry piers conceal the tiles at the street end.
                let bay = b.hx / 7.;
                for i in -3i32..=3 {
                    let h = r.rise * (1. - ((2 * i.abs() - 1).max(0) as f32 / 7.)) + 0.25;
                    self.block(
                        Tag::Wall,
                        vec3(2. * bay * i as f32, y, b.hz + 0.11),
                        bay,
                        0.125,
                        h,
                    );
                }
            }
            Front::Glass => glass_crown(b, |piece| (self.emit)(piece)),
            Front::Neon | Front::Court => {
                for end in [-1., 1.] {
                    self.block(
                        Tag::Wall,
                        vec3(0., at, (b.hz - 0.105) * end),
                        b.hx,
                        0.105,
                        0.38,
                    );
                    self.block(
                        Tag::Wall,
                        vec3((b.hx - 0.105) * end, at, 0.),
                        0.105,
                        b.hz - 0.21,
                        0.38,
                    );
                }
                if b.front() == Front::Neon {
                    let turn = side(b);
                    self.block(
                        Tag::Wall,
                        vec3(turn * b.hx * 0.41, at, -b.hz * 0.31),
                        b.hx * 0.32,
                        b.hz * 0.36,
                        1.65 + (b.seed % 4) as f32 * 0.41,
                    );
                }
            }
            _ => {}
        }
    }
}
