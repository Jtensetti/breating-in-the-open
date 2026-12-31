//! Keep the centreline and the approach to both landings free. In a narrow
//! house the furniture occupies the deep wall opposite the stair. Larger
//! houses gain a cross passage and rooms with their own lintels.
use super::*;

impl Plan<'_> {
    fn cross_wall(&mut self, y: f32, z: f32, left: f32, right: f32, opening: f32) {
        let cap = STOREY - SLAB;
        let head = 2.35;
        for (start, end) in [(left, -opening), (opening, right)] {
            if end > start {
                self.block(
                    Tag::Wall,
                    vec3((start + end) * 0.5, y, z),
                    (end - start) * 0.5,
                    0.105,
                    cap,
                );
            }
        }
        self.block(Tag::Beam, vec3(0., y + head, z), opening, 0.105, cap - head);
        self.block(Tag::Door, vec3(0., y, z), opening, 0.105, head);
    }

    pub(super) fn furnish(&mut self, level: u8, y: f32) {
        if households::applies(self.b) {
            households::layout(self.b, level, self.emit, &mut |_| {});
            return;
        }
        let b = self.b;
        let (x, z) = (b.hx - WALL, b.hz - WALL);
        let s = -side(b);
        let bank = |a: f32, c: f32| vec3(s * a, y, c);
        let quarters = matches!(b.kind, Use::House | Use::Inn | Use::Shop) && level > 0;
        let seed = b.seed.wrapping_mul(0x9e37_79b9).rotate_left(11);
        let favour = seed & 1 == 0;
        let depth = 0.11 * ((seed >> 3) % 5) as f32;
        let against = |edge: f32| if s < 0. { (-x, edge) } else { (-edge, x) };
        use Tag::*;

        // A work floor between the street shop and the sleeping quarters
        // belongs to the trade below. Only the top storey gets the beds.
        let workfloor =
            matches!(b.front(), Front::Terrace | Front::Neon) && level > 0 && level + 1 < b.floors;
        if workfloor || b.front() == Front::Glass {
            self.workspace(level, y);
            return;
        }
        match b.kind {
            Use::Tent => {
                self.block(Bed, bank(x - 0.64, -z + 1.27), 0.50, 1.05, 0.29);
                self.block(Crate, bank(-x + 0.53, z - 0.62), 0.42, 0.44, 0.55);
                if favour {
                    self.block(Bench, bank(-x + 0.45, -z + 0.95), 0.28, 0.80, 0.43);
                } else {
                    self.block(Table, bank(-x + 0.61, -z + 0.78), 0.47, 0.58, 0.74);
                }
            }
            Use::Stable => {
                // A five-and-a-half metre feed passage. Stock can turn
                // out on either hand without clipping a trough or partition.
                let bays = if z > 6.2 { 3 } else { 2 };
                let run = 2. * (z - 0.25) / bays as f32;
                for flank in [-1., 1.] {
                    for i in 0..bays {
                        let rear = -z + 0.25 + i as f32 * run;
                        if i > 0 {
                            self.block(
                                Stall,
                                vec3(flank * (x + 2.8) * 0.5, y, rear),
                                (x - 2.8) * 0.5,
                                0.09,
                                1.37,
                            );
                        }
                        let tag = if flank == s && i == bays - 1 && favour {
                            Crate
                        } else {
                            Trough
                        };
                        self.block(
                            tag,
                            vec3(flank * (x - 0.54), y, rear + run * 0.53),
                            0.41,
                            if tag == Crate { 0.52 } else { 0.85 },
                            0.68,
                        );
                    }
                }
            }
            Use::Barn => {
                // One bay is already unloaded. The grain still in store is
                // stacked beside the long weighing bench opposite it.
                let empty = (seed % 3) as i32;
                for i in 0..3 {
                    let at = -z + 1.5 + i as f32 * (z - 1.6);
                    if i == empty {
                        continue;
                    }
                    self.block(Crate, bank(x - 1.17, at), 0.98, 1.22, 0.85);
                    self.block(
                        Crate,
                        vec3(s * (x - 1.28), y + 0.85, at - 0.35),
                        0.87,
                        0.73,
                        0.86,
                    );
                }
                self.block(Bench, bank(-x + 0.59, -z * 0.4), 0.38, 1.93, 0.69);
                self.block(Trough, bank(-x + 0.63, z * 0.56), 0.43, 1.08, 0.79);
            }
            Use::Forge => {
                self.block(Forge, bank(x - 1.37, -z + 0.94), 1.08, 0.84, 1.40);
                self.block(Anvil, bank(x - 1.56, -z * 0.18 + depth), 0.56, 0.31, 0.91);
                self.block(Trough, bank(x - 0.68, z * 0.51), 0.46, 0.99, 0.78);
                self.slab(
                    Shelf,
                    bank(-x + 0.39, -z * 0.44) + Vec3::Y * 0.89,
                    vec3(1.38, 0.89, 0.31),
                    s * FRAC_PI_2,
                );
                self.block(Bench, bank(-x + 0.90, z * 0.44), 0.46, 1.36, 0.86);
                if !favour {
                    self.block(Crate, bank(-x + 1.51, -z + 1.02), 0.5, 0.53, 0.93);
                }
            }
            Use::Shop if !quarters => {
                // The counter turns the shop into a public and a working
                // side. Leave a route behind it to the stock and scales.
                self.block(Counter, bank(x * 0.53, 0.43 - depth), x * 0.36, 0.48, 1.02);
                self.block(Shelf, bank(x * 0.52, -z + 0.43), x * 0.39, 0.34, 2.0);
                self.block(Crate, bank(x - 0.64, -z * 0.43), 0.47, 0.53, 0.79);
                if favour {
                    self.block(Table, bank(x - 0.80, z * 0.63), 0.59, 0.84, 0.76);
                } else {
                    self.block(Bench, bank(x - 0.51, z * 0.57), 0.34, 1.21, 0.56);
                }
                if b.floors == 1 {
                    self.slab(
                        Shelf,
                        bank(-x + 0.43, z * 0.27) + Vec3::Y * 1.12,
                        vec3(1.72, 1.12, 0.36),
                        s * FRAC_PI_2,
                    );
                }
            }
            Use::Inn if !quarters => {
                self.block(Hearth, bank(x - 1.4, -z + 0.83), 0.96, 0.68, 1.28);
                self.block(Counter, bank(x * 0.53, -z * 0.43), x * 0.36, 0.42, 1.07);
                for i in 0..if z > 6.5 { 2 } else { 1 } {
                    let at = 0.50 + i as f32 * 3.1;
                    self.block(Table, bank(x * 0.56, at), 1.31, 0.52, 0.79);
                    for end in [-1., 1.] {
                        self.block(Bench, bank(x * 0.56, at + end * 0.99), 1.08, 0.21, 0.47);
                    }
                }
            }
            Use::House | Use::Shop | Use::Inn => {
                let split = z > 4.5 && (quarters || !favour);
                let sleeping = quarters || b.floors == 1;
                if split {
                    let bound = if b.floors > 1 {
                        (x - width(b) - 0.3).min(1.88)
                    } else {
                        x
                    };
                    let (l, r) = against(bound);
                    // Even a deep pair of beds needs a clear aisle across
                    // both feet. The narrowest room keeps 1.315 m.
                    self.cross_wall(y, -(z * 0.33).min(z - 3.85), l, r, 0.91);
                }
                if sleeping {
                    self.block(Bed, bank(x - 0.85, -z + 1.33), 0.64, 1.10, 0.51);
                    if b.kind == Use::Inn || (x > 4.1 && !favour) {
                        self.block(Bed, bank(x - 2.35, -z + 1.33), 0.59, 1.10, 0.48);
                    }
                } else {
                    self.block(Shelf, bank(x - 1.33, -z + 0.47), 1.10, 0.34, 1.82);
                }
                if b.kind == Use::Inn {
                    self.cross_wall(y, z * 0.20, against(1.75).0, against(1.75).1, 0.91);
                    self.block(Bed, bank(x - 0.91, z - 1.38), 0.69, 1.1, 0.47);
                    self.block(Bench, bank(x - 0.50, -z * 0.07), 0.33, 0.92, 0.49);
                } else {
                    self.block(Table, bank(x - 1.23, z * 0.20), 0.67, 0.55, 0.78);
                    self.block(Seat, bank(x - 1.23, z * 0.20 + 0.95), 0.32, 0.32, 0.51);
                    if b.floors == 1 {
                        self.block(Hearth, bank(-x + 0.96, -z + 0.85), 0.79, 0.65, 1.16);
                    } else if level == 0 {
                        self.slab(
                            Hearth,
                            bank(x - 0.82, z - 1.16) + Vec3::Y * 0.62,
                            vec3(0.82, 0.62, 0.57),
                            -s * FRAC_PI_2,
                        );
                    } else {
                        self.block(Crate, bank(x - 0.66, z - 0.69), 0.51, 0.52, 0.72);
                    }
                }
            }
            Use::Tower => match (level, b.floors - 1 == level) {
                (0, _) => {
                    self.block(Bench, bank(x - 0.47, z * 0.44), 0.30, 1.37, 0.48);
                    self.block(Crate, bank(x - 0.75, -z * 0.50), 0.61, 0.68, 0.93);
                }
                (_, true) => {
                    self.block(Table, bank(x - 1.15, -z * 0.33), 0.85, 0.55, 0.91);
                    self.block(Seat, bank(x - 1.21, -z * 0.33 + 1.02), 0.31, 0.32, 0.48);
                }
                _ => {
                    self.block(
                        Bed,
                        bank(x - 0.87, if level == 1 { -z + 1.41 } else { z - 1.41 }),
                        0.68,
                        1.08,
                        0.48,
                    );
                    self.block(Shelf, bank(x - 1.32, 0.), 1.10, 0.32, 1.81);
                }
            },
            Use::Castle | Use::Palace | Use::Hall => self.civic(level, y),
            Use::Dungeon => {
                // A shadowed vestibule, split side routes and a final
                // chamber. These are physical volumes for the later encounter.
                let first = z * 0.37;
                self.cross_wall(y, first, -x + 2.15, x - 2.15, 1.38);
                self.cross_wall(y, -first, -x, x, 1.17);
                for flank in [-1., 1.] {
                    for end in [-1., 1.] {
                        self.block(
                            Post,
                            vec3(flank * (x - 2.24), y, end * first),
                            0.32,
                            0.35,
                            STOREY - SLAB,
                        );
                    }
                    self.block(
                        Rubble,
                        vec3(flank * (x - 1.74), y, -z + 1.85),
                        0.86,
                        0.82,
                        if flank == s { 0.87 } else { 1.38 },
                    );
                }
                self.block(Plinth, vec3(0., y, -z + 1.17), 1.76, 0.82, 0.75);
            }
            Use::Ruin | Use::Monument => {}
        }
    }

    fn workspace(&mut self, level: u8, y: f32) {
        use Tag::*;
        let b = self.b;
        let (x, z) = (b.hx - WALL, b.hz - WALL);
        let s = -side(b);
        let wide = b.front() == Front::Glass;
        let public = level == 0;
        let top = level + 1 == b.floors;
        let index = b.seed.wrapping_mul(0x9e37_79b9).rotate_left(17);
        // Keep groups of workrooms near their records floor, with the
        // dining space and the reading room towards the open view.
        let schedule = if index & 1 == 0 {
            [1, 2, 0, 3, 4, 0, 2, 3, 1, 3, 4, 2]
        } else {
            [0, 1, 3, 4, 2, 1, 2, 0, 4, 3, 2, 4]
        };
        let room = schedule[(index as usize / 4 + level as usize) % schedule.len()];
        let offset = if wide {
            ((level as f32 + 0.5) / b.floors as f32 - 0.5) * 0.26
        } else {
            0.
        };
        let along = |a: f32, c: f32| vec3(s * a, y, c + offset);
        let core = x - width(b) - 0.25;
        if public {
            // The broad counter faces arrivals. Visitors can pass its
            // inside end to reach the records, then leave by the same lobby.
            self.block(Counter, along(x * 0.56, 0.50), x * 0.37, 0.54, 1.08);
            self.block(Shelf, along(x * 0.56, -z + 0.58), x * 0.34, 0.39, 1.82);
            self.block(Bench, along(x - 0.64, z * 0.63), 0.38, 1.14, 0.48);
            self.block(Table, along(x * 0.51, -z * 0.44), 1.05, 0.48, 0.78);
        } else if top {
            // A reading gallery with a clear path to the windows.
            self.block(Table, along(x * 0.54, 0.), 0.68, z * 0.35, 0.78);
            for end in [-1., 1.] {
                self.block(
                    Bench,
                    along(x * 0.54 + end * 1.14, 0.),
                    0.23,
                    z * 0.31,
                    0.48,
                );
            }
            self.block(Shelf, along(x * 0.54, -z + 0.64), x * 0.34, 0.35, 1.63);
        } else {
            // A counting room, a storeroom, an assembly bench, a pair of
            // work desks and a canteen each put a different edge to the light.
            match room {
                0 => {
                    let (l, r) = if s < 0. { (-x, core) } else { (-core, x) };
                    self.cross_wall(y, -1.35, l, r, 0.95);
                    self.block(Shelf, along(x * 0.56, -z + 0.51), x * 0.33, 0.34, 2.1);
                    self.block(Table, along(x * 0.56, 0.83), x * 0.29, 0.46, 0.82);
                    self.block(Seat, along(x * 0.56, 1.87), 0.32, 0.31, 0.52);
                }
                1 => {
                    self.block(Shelf, along(x * 0.56, z - 0.58), x * 0.32, 0.39, 1.83);
                    self.block(Crate, along(x - 0.89, -z * 0.55), 0.65, 0.58, 0.72);
                    self.block(Crate, along(x - 1.22, 0.), 0.92, 0.79, 1.12);
                }
                2 => {
                    self.block(Bench, along(x - 0.66, -z * 0.34), 0.44, z * 0.38, 0.93);
                    self.block(Counter, along(x * 0.53, z * 0.48), x * 0.32, 0.47, 1.03);
                }
                3 => {
                    for end in [-1., 1.] {
                        let at = z * 0.49 * end;
                        self.block(Table, along(x * 0.54, at), x * 0.32, 0.59, 0.79);
                        self.block(Seat, along(x * 0.62, at + 1.06), 0.36, 0.34, 0.49);
                    }
                }
                _ => {
                    self.block(Table, along(x * 0.55, 0.), x * 0.34, 0.57, 0.77);
                    for end in [-1., 1.] {
                        self.block(Bench, along(x * 0.55, 1.07 * end), x * 0.3, 0.27, 0.46);
                    }
                    self.block(Counter, along(x * 0.55, -z + 0.79), x * 0.34, 0.42, 0.95);
                }
            }
        }
        // Keep the entire depth of each landing free on the stair side.
        if wide && core > 2.60 {
            self.block(
                if public || top { Bench } else { Shelf },
                along(-core * 0.54, 0.),
                core * 0.24,
                0.41,
                if public || top { 0.47 } else { 1.65 },
            );
        }
    }

    fn civic(&mut self, level: u8, y: f32) {
        let b = self.b;
        let (x, z) = (b.hx - WALL, b.hz - WALL);
        let s = -side(b);
        let col = (x - width(b) - 0.58).min(0.49 * x);
        // Keep the side aisle alongside the stair and short of the landing.
        for sign in [-1., 1.] {
            for at in [-z * 0.65, 0., z * 0.65] {
                if sign != s && (at.abs() - 3.83).abs() < 0.94 {
                    continue;
                }
                self.block(
                    Tag::Post,
                    vec3(sign * col, y, at),
                    0.22,
                    0.22,
                    STOREY - SLAB,
                );
            }
        }
        if level == 0 {
            self.block(Tag::Plinth, vec3(0., y, -z + 0.83), col * 0.80, 0.79, 0.23);
            if b.kind == Use::Palace {
                for n in [-1., 1.] {
                    self.block(
                        Tag::Seat,
                        vec3(n * 0.74, y + 0.23, -z + 1.12),
                        0.51,
                        0.5,
                        0.64,
                    );
                }
                for at in [-2.46, 0., 2.46] {
                    self.block(Tag::Bench, vec3(s * (x - 1.41), y, at), 0.45, 0.96, 0.51);
                }
            } else {
                self.block(Tag::Table, vec3(s * (x - 1.48), y, 0.), 0.54, 2.31, 0.82);
                self.block(
                    Tag::Shelf,
                    vec3(s * (x - 1.81), y, -z + 0.55),
                    1.26,
                    0.41,
                    1.77,
                );
            }
        } else {
            let at = -2.25;
            self.cross_wall(y, at, -col, col, 1.07);
            self.block(
                Tag::Table,
                vec3(s * (x - 1.50), y, z * 0.44),
                0.61,
                1.13,
                0.81,
            );
            if level == 2 {
                self.block(
                    Tag::Bed,
                    vec3(s * (x - 1.48), y, -z + 1.49),
                    0.85,
                    1.15,
                    0.62,
                );
                self.block(
                    Tag::Seat,
                    vec3(s * (x - 2.49), y, z * 0.43),
                    0.30,
                    0.33,
                    0.45,
                );
            } else {
                for i in 0..3 {
                    self.block(
                        Tag::Shelf,
                        vec3(s * (x - 1.69), y, -z + 0.55 + i as f32 * 1.7),
                        1.26,
                        0.32,
                        1.83,
                    );
                }
            }
        }
    }
}

impl Plan<'_> {
    pub(super) fn ruin(&mut self) {
        let b = self.b;
        let s = side(b);
        let x = b.hx - 0.31;
        let z = b.hz - 0.34;
        // The breach follows one of the two shorter walls. One half of
        // the vault has settled and the fallen stones spill into the yard.
        for sign in [-1., 1.] {
            let at = vec3(sign * 1.67, 0., z);
            self.block(Tag::Post, at, 0.27, 0.30, 3.01);
            self.block(
                Tag::Wall,
                vec3(sign * (x + 1.93) * 0.5, 0., z),
                (x - 1.93) * 0.5,
                0.23,
                if s == sign { 2.16 } else { 0.72 },
            );
        }
        self.block(Tag::Beam, vec3(0., 3.01, z), 1.96, 0.28, 0.47);
        self.block(Tag::Wall, vec3(0., 0., -z), x, 0.29, 1.08);
        self.block(Tag::Wall, vec3(s * x, 0., -0.40 * z), 0.29, 0.58 * z, 3.42);
        if b.seed % 3 == 0 {
            self.block(
                Tag::Wall,
                vec3(s * x * 0.52, 1.08, -z),
                x * 0.46,
                0.27,
                1.86,
            );
        }
        for i in 0..4 {
            let spread = (b.seed.rotate_left(6 * i) % 23) as f32 * 0.017;
            let at = vec3(-s * (x - 0.53 - spread), 0., z * (i as f32 * 0.40 - 0.71));
            self.slab(
                Tag::Rubble,
                at + Vec3::Y * (0.29 + spread),
                vec3(0.39, 0.29 + spread, 0.47),
                s * (0.26 + spread),
            );
        }
    }

    pub(super) fn monument(&mut self) {
        let b = self.b;
        let r = b.hx.min(b.hz);
        let high = 3.48 + 0.28 * ((b.seed >> 2) % 8) as f32;
        let foot = Vec3::Y * 0.64;
        self.block(Tag::Plinth, Vec3::ZERO, r * 0.92, r * 0.92, 0.37);
        self.block(Tag::Plinth, Vec3::Y * 0.37, r * 0.78, r * 0.78, 0.27);
        match b.style {
            Style::Timber | Style::Slate | Style::Frost => {
                // A fork marking the survey line. The rods are of unequal
                // length where the old line and the newer one diverged.
                self.block(Tag::Post, foot, r * 0.51, 0.45, high * 0.38);
                for s in [-1., 1.] {
                    self.block(
                        Tag::Post,
                        foot + vec3(s * r * 0.4, high * 0.38, 0.),
                        r * 0.11,
                        0.39,
                        high * (0.68 + s * 0.13),
                    );
                }
            }
            Style::Sail | Style::Salt => {
                // A plumb gate with a single suspended weight.
                for s in [-1., 1.] {
                    self.block(Tag::Post, foot + Vec3::X * (s * r * 0.54), 0.24, 0.31, high);
                }
                self.block(Tag::Beam, foot + Vec3::Y * high, r * 0.78, 0.44, 0.38);
                self.block(Tag::Beam, foot + Vec3::Y * 1.18, 0.06, 0.06, high - 1.18);
                self.slab(
                    Tag::Plinth,
                    foot + Vec3::Y,
                    vec3(0.41, 0.46, 0.41),
                    PI * 0.25,
                );
            }
            _ => {
                for (i, s) in [-1., 0., 1.].into_iter().enumerate() {
                    let h = high * [0.60, 1., 0.39][i];
                    let pos = foot + vec3(r * 0.48 * s, 0., s * 0.48);
                    self.block(Tag::Post, pos, r * 0.19, 0.44, h);
                    self.block(Tag::Plinth, pos + Vec3::Y * h, r * 0.21, 0.50, 0.24);
                }
            }
        }
    }
}
