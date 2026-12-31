use super::*;

/// A Bellowram is 3.6 m high before the saddle. Only the byre needs its
/// entire ground floor at that scale. Its feed passage stays clear.
pub(super) fn height(b: &Building) -> f32 {
    match b.kind {
        Use::Stable => 4.8,
        Use::Tent => 2.45,
        _ => STOREY,
    }
}

/// Clear half span and height. These dimensions also cut the wall, so a
/// larger lintel in the survey really does let a bigger body through.
fn gate(b: &Building) -> (f32, f32) {
    if b.front() == Front::Glass {
        return (1.40, 2.90);
    }
    match b.kind {
        Use::Stable => (2.70, 4.25),
        Use::Barn => (1.90, 3.05),
        Use::Castle | Use::Palace | Use::Dungeon | Use::Hall => (1.70, 2.96),
        Use::Shop | Use::Forge | Use::Inn => (1.26, 2.67),
        Use::Tent => (0.90, 2.13),
        _ => (0.94 + (b.seed % 5) as f32 * 0.04, 2.35),
    }
}

/// A panel is measured in the wall frame, left to right as seen from outside.
struct Face {
    origin: Vec3,
    along: Vec3,
    yaw: f32,
    cap: f32,
    tag: Tag,
}
impl Face {
    fn panel(&self, p: &mut Plan, tag: Tag, a: f32, z: f32, y0: f32, y1: f32) {
        if z - a < 0.01 || y1 - y0 < 0.01 {
            return;
        }
        p.slab(
            tag,
            self.origin + self.along * ((a + z) * 0.5) + Vec3::Y * ((y0 + y1) * 0.5),
            vec3((z - a) * 0.5, (y1 - y0) * 0.5, WALL * 0.5),
            self.yaw,
        );
    }
    /// The spandrel strips run continuously above and below the glazing.
    /// This keeps the wall cost proportional to window bays, even on a tower.
    fn bays(&self, p: &mut Plan, a: f32, z: f32, level: u8, aspect: u32) {
        let b = p.b;
        if matches!(b.front(), Front::Terrace | Front::Neon) && (aspect == 1 || aspect == 3) {
            self.panel(p, Tag::Wall, a, z, 0., self.cap);
            return;
        }
        let span = z - a;
        let shop = level == 0 && aspect == 0 && b.kind == Use::Shop;
        let (sill, head, pitch, jamb) = match b.front() {
            Front::Glass => (0.62, 3.07, 4.80, 0.22),
            Front::Terrace if shop => (0.60, 2.70, 4.7, 0.26),
            Front::Terrace if italian(b) => (0.78, 2.82, 2.42, 0.57),
            Front::Terrace => (0.78, 2.82, 2.78, 0.48),
            Front::Neon if level == 0 => (0.60, 2.67, 4.80, 0.26),
            Front::Neon => (0.89, 2.60, 3.85, 0.32),
            _ => unreachable!(),
        };
        let count = (span / pitch).round().max(1.) as usize;
        let bay = span / count as f32;
        self.panel(p, Tag::Wall, a, z, 0., sill);
        self.panel(p, Tag::Wall, a, z, head, self.cap);
        let mut previous = a;
        for i in 0..count {
            let at = a + i as f32 * bay;
            self.panel(p, Tag::Wall, previous, at + jamb, sill, head);
            self.panel(p, Tag::Window, at + jamb, at + bay - jamb, sill, head);
            previous = at + bay - jamb;
        }
        self.panel(p, Tag::Wall, previous, z, sill, head);
    }
    fn lights(&self, p: &mut Plan, a: f32, z: f32, level: u8, aspect: u32) {
        if matches!(p.b.front(), Front::Glass | Front::Terrace | Front::Neon) {
            return self.bays(p, a, z, level, aspect);
        }
        let b = p.b;
        let span = z - a;
        let blind = b.kind == Use::Tent
            || (b.kind == Use::Dungeon && aspect != 0)
            || (b.kind == Use::Forge && aspect == 2)
            || (b.kind == Use::Barn && aspect == 0)
            || (b.kind == Use::Stable && aspect == 0);
        if blind || span < 1.78 {
            self.panel(p, self.tag, a, z, 0., self.cap);
            return;
        }
        let seed = b.seed.rotate_left(5 * aspect + level as u32 + 2);
        // Keep a fireback dark and solid. A display window looks low onto
        // the street, an arrow loop has a high sill and only a hand of light.
        let (sill, head, glass, pitch) = match b.kind {
            Use::Tower | Use::Castle | Use::Dungeon => (1.27, 2.58, 0.22, 5.6),
            Use::Palace => (0.74, 2.86, 0.81, 3.5),
            Use::Stable | Use::Barn => (1.62, self.cap - 0.64, 1.08, 4.8),
            Use::Shop if aspect == 0 && level == 0 => (0.79, 2.61, 1.52, 5.7),
            Use::Hall => (1.13, 2.83, 0.67, 3.85),
            _ => match b.style {
                Style::Frost | Style::Vault => (1.33, 2.28, 0.49, 4.7),
                Style::Sail | Style::Salt => (0.98, 2.44, 0.93, 4.25),
                Style::Ochre => (1.20, 2.65, 0.51, 3.4),
                _ => (1.08, 2.31, 0.59 + (seed & 3) as f32 * 0.075, 4.),
            },
        };
        let lights = ((span / pitch).round() as usize).clamp(1, 5);
        let bay = span / lights as f32;
        let half = glass.min(0.5 * bay - 0.47);
        let shift = if matches!(b.kind, Use::Palace | Use::Hall | Use::Castle) {
            0.
        } else {
            (seed % 5) as f32 * 0.055 - 0.11
        };
        let mut cursor = a;
        for i in 0..lights {
            let mut at = a + bay * (i as f32 + 0.5) + shift;
            if b.kind == Use::Palace && aspect == 0 && level < 2 {
                // Leave a solid return between each arched light and
                // the projecting piers around the audience chamber.
                at = at.signum() * at.abs().max(3.64 + half);
            }
            self.panel(p, self.tag, cursor, at - half, 0., self.cap);
            self.panel(p, self.tag, at - half, at + half, 0., sill);
            self.panel(p, Tag::Window, at - half, at + half, sill, head);
            self.panel(p, self.tag, at - half, at + half, head, self.cap);
            cursor = at + half;
        }
        self.panel(p, self.tag, cursor, z, 0., self.cap);
    }
}

impl Plan<'_> {
    pub(super) fn build(&mut self) {
        let b = self.b;
        let depth = b.foundation.max(0.16);
        self.block(Tag::Base, -Vec3::Y * depth, b.hx, b.hz, depth);
        if b.kind == Use::Monument {
            self.monument();
            return;
        }
        self.apron();
        if b.kind == Use::Palace {
            // The portico is also the balcony of the audience chamber.
            for x in [-3.07, 3.07] {
                self.block(
                    Tag::Post,
                    vec3(x, 0., b.hz + 0.34),
                    0.28,
                    0.31,
                    STOREY * b.floors as f32 * 0.96,
                );
            }
            for x in [-b.hx * 0.63, -3., 3., b.hx * 0.63] {
                let at = vec3(x, 0., b.hz + 1.35);
                self.block(Tag::Plinth, at - Vec3::Y * depth, 0.31, 0.31, depth);
                self.block(Tag::Post, at, 0.22, 0.22, 3.23);
            }
            self.block(
                Tag::Floor,
                vec3(0., 3.23, b.hz + 0.93),
                b.hx * 0.63 + 0.45,
                0.93,
                0.17,
            );
        }
        if b.kind == Use::Ruin {
            self.ruin();
            return;
        }
        for level in 0..b.floors {
            let y = level as f32 * height(b);
            self.walls(level, y);
            if level + 1 < b.floors {
                self.flight(y);
            }
            self.furnish(level, y);
        }
        self.crown();
    }

    fn apron(&mut self) {
        let b = self.b;
        let n = (b.rise / 0.165).ceil().max(1.) as usize;
        let tread = apron_depth(b) / n as f32;
        let bottom = -b.foundation.max(b.rise + 0.20);
        for i in 0..n {
            let t = i as f32 / n as f32;
            // Keep the outside edges aligned on broad gates. The steps
            // widen at the street on domestic and merchant thresholds.
            let spread = if matches!(b.kind, Use::House | Use::Shop | Use::Inn) {
                t * 0.36
            } else {
                0.
            };
            self.block(
                Tag::Step,
                vec3(0., bottom, b.hz + tread * (i as f32 + 0.5)),
                gate(b).0 + 0.20 + spread,
                tread * 0.5 + 0.02,
                -bottom - b.rise * t - 0.015,
            );
        }
    }

    fn walls(&mut self, level: u8, y: f32) {
        let b = self.b;
        let (gate_x, gate_y) = gate(b);
        for (i, (along, out, yaw, span, offset)) in [
            (Vec3::X, Vec3::Z, 0., b.hx, b.hz),
            (-Vec3::Z, Vec3::X, FRAC_PI_2, b.hz - WALL, b.hx),
            (-Vec3::X, -Vec3::Z, PI, b.hx, b.hz),
            (Vec3::Z, -Vec3::X, -FRAC_PI_2, b.hz - WALL, b.hx),
        ]
        .into_iter()
        .enumerate()
        {
            let face = Face {
                origin: out * (offset - WALL * 0.5) + Vec3::Y * y,
                along,
                yaw,
                cap: height(b),
                tag: if b.kind == Use::Tent {
                    Tag::Cloth
                } else {
                    Tag::Wall
                },
            };
            if (level == 0 && (i == 0 || (i == 2 && through_stable(b))))
                || (level == 1 && i == 0 && b.kind == Use::Palace)
                || (i == 0 && crate::varld::towns::spans::door(b, level))
            {
                face.lights(self, -span, -gate_x, level, 0);
                face.lights(self, gate_x, span, level, 0);
                face.panel(self, Tag::Door, -gate_x, gate_x, 0., gate_y);
                face.panel(self, Tag::Beam, -gate_x, gate_x, gate_y, face.cap);
            } else {
                face.lights(self, -span, span, level, i as u32);
            }
        }
        // Exposed corner timbers and the standing poles of a sail pavilion.
        if b.kind == Use::Tent
            || b.front() == Front::Local
                && matches!(b.style, Style::Timber | Style::Sail | Style::Salt)
        {
            for x in [-1., 1.] {
                for z in [-1., 1.] {
                    self.block(
                        Tag::Post,
                        vec3(x * (b.hx - 0.08), y, z * (b.hz - 0.08)),
                        0.16,
                        0.16,
                        height(b),
                    );
                }
            }
        }
    }

    fn flight(&mut self, y: f32) {
        let b = self.b;
        let (s, d) = (side(b), direction(b));
        let w = width(b);
        let x = stair(b).0.x;
        let edge = x - s * w * 0.5;
        let soffit = y + STOREY - SLAB;
        // A three-piece gallery around a real well. Overlap the last few
        // centimetres of the landings to avoid a lost support at a 400 km seam.
        let main_half = (b.hx + s * edge + 0.025) * 0.5;
        self.block(
            Tag::Floor,
            vec3(s * (main_half - b.hx), soffit, 0.),
            main_half,
            b.hz,
            SLAB,
        );
        let landing = (b.hz - 0.5 * RUN) * 0.5;
        for end in [-1., 1.] {
            self.block(
                Tag::Floor,
                vec3(x, soffit, end * (b.hz - landing)),
                w * 0.5 + 0.025,
                landing + 0.025,
                SLAB,
            );
        }
        let rise = STOREY / TREADS as f32;
        let tread = RUN / TREADS as f32;
        // A single human stride can touch three adjacent nosings. Three
        // rises together are below the controller's half-metre step limit.
        for i in 0..TREADS {
            let z = d * (RUN * 0.5 - (i as f32 + 0.5) * tread);
            let top = y + (i + 1) as f32 * rise;
            let foot = if y == 0. { 0. } else { top - 0.23 };
            self.block(
                Tag::Step,
                vec3(x, foot, z),
                w * 0.5,
                tread * 0.5 + 0.02,
                top - foot,
            );
            if i % 4 == 0 {
                self.block(Tag::Post, vec3(edge, top - 0.03, z), 0.065, 0.07, 0.99);
            }
        }
        // A continuous balustrade on the gallery side and short raked
        // handrail sections above the treads. Both leave the landings free.
        self.block(
            Tag::Rail,
            vec3(edge, y + STOREY + 0.74, 0.),
            0.07,
            0.5 * RUN,
            0.14,
        );
        for z in [-2.9, -1.45, 0., 1.45, 2.9] {
            self.block(Tag::Post, vec3(edge, y + STOREY, z), 0.07, 0.07, 0.75);
        }
        for i in 0..6 {
            let z = d * (2.5 - i as f32);
            let h = y + 0.78 + STOREY * (i as f32 + 0.5) / 6.;
            self.block(Tag::Rail, vec3(edge, h, z), 0.065, 0.5, 0.14);
        }
    }
}
