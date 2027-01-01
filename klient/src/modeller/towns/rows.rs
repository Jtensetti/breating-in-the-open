//! Joined plots share a party wall, a compact flight and the actual
//! openings. Above the lintel the two ports use different construction.
use super::*;

pub(super) fn plate(b: &mut B, at: Vec3, x: f32, y: f32) {
    let (w, h) = (X * x, Y * y);
    b.fyr(at - w - h, at + w - h, at + w + h, at - w + h);
}

pub(super) fn draw(b: &mut B, h: &Building, lod: u8) {
    let electric = h.front() == Front::Neon;
    let seed = h.seed.wrapping_mul(0x9e37_79b9).rotate_left(11);
    let p = if electric {
        neon::paint(seed)
    } else {
        terrace::paint(h, seed)
    };
    let top = h.floors as f32 * STOREY;
    let ton = b.ton;
    b.ton = 0.024;
    if lod != 0 {
        let half = (top + h.foundation) * 0.5;
        b.f(p.lime).lada(Y * (top - half), h.hx, half, h.hz);
    }
    if lod == 0 && !electric {
        relief::gable_end(b, h, &p);
    }
    parts(h, |part| {
        use Tag::*;
        let d = part.half;
        let c = part.centre;
        if part.tag == Roof {
            return;
        }
        if part.tag == Wall && c.y > top {
            if electric || lod < 2 {
                slab(b.f(if electric { p.stone } else { p.lime }), c, d);
                if !electric {
                    let x = (d.x + 0.038).min(h.hx - c.x.abs());
                    b.f(p.trim).lada(c + Y * d.y, x, 0.091, d.z + 0.06);
                    if lod == 0 {
                        plate(
                            b.f(p.beam),
                            c + Y * (d.y - 0.125) + Z * (d.z + 0.022),
                            d.x,
                            0.035,
                        );
                    }
                }
            }
            return;
        }
        let entrance = part.tag == Door && c.z > h.hz - 0.25;
        if lod == 2 || (lod == 1 && !(entrance || part.tag == Window)) {
            return;
        }
        b.med(M4::flytt(c).mul(&M4::ry(part.yaw)), |b| {
            match part.tag {
                Door | Window => {
                    let (x, y, z) = (d.x, d.y, d.z);
                    let street = c.z > h.hz - 0.25;
                    let door = part.tag == Door;
                    if !door {
                        glaze(b, h, part, lod, 0x221f2b);
                    }
                    if lod == 0 {
                        // Four jambs and reveals bridge the thickness of the two plaster faces.
                        for s in [-1., 1.] {
                            let (q, t, u) = (X * x * s, Z * z * s, Y * y);
                            b.f(p.beam).fyr(q - t - u, q + t - u, q + t + u, q - t + u);
                            if !door || s > 0. {
                                let t = Z * z;
                                b.f(p.board).fyr(
                                    u * s - q - t,
                                    u * s + q - t,
                                    u * s + q + t,
                                    u * s - q + t,
                                );
                            }
                        }
                    } else {
                        if door {
                            plate(b.f(0x221f2b), Z * (z + 0.043), x, y);
                        }
                    }
                    if !street {
                        if !door && lod == 0 {
                            plate(
                                b.f(p.trim),
                                Y * (-y - 0.063) + Z * (z + 0.037),
                                x + 0.11,
                                0.079,
                            );
                        }
                        return;
                    }
                    if entrance && c.y >= STOREY {
                        return;
                    }
                    b.vid(Z * z, |b| {
                        if entrance {
                            if lod == 0 {
                                for s in [-1., 1.] {
                                    let edge = X * s * (x + 0.123);
                                    b.f(p.beam).lada(edge, 0.12, y, 0.12);
                                    plate(b.f(p.trim), edge + Z * 0.136, 0.043, y);
                                    // The leaves stack into the side pockets by day.
                                    // At the light shops the shutters roll above the head.
                                    if electric {
                                        plate(
                                            b.f(if seed & 2 == 0 { p.trim } else { p.dye })
                                                .mask(neon::NEON),
                                            edge + Z * 0.163,
                                            0.021,
                                            y * 0.66,
                                        );
                                    } else {
                                        let leaf = edge + Z * 0.203;
                                        b.f(p.dye).lada(leaf, 0.103, y - 0.055, 0.073);
                                        for k in [-1., 1.] {
                                            plate(
                                                b.f(BRASS),
                                                leaf + Y * y * 0.67 * k + Z * 0.081,
                                                0.097,
                                                0.038,
                                            );
                                        }
                                    }
                                }
                            }
                            if electric {
                                neon::entry(b, h, &p, d, seed, lod);
                            } else {
                                terrace::entry(b, h, &p, d, seed, lod);
                            }
                        } else if electric {
                            neon::light(b, &p, part, seed, lod);
                        } else {
                            terrace::light(b, h, &p, part, seed, lod);
                        }
                    });
                }
                Wall | Beam
                    if d.z < 0.15
                        && (c.x.abs() + d.z > h.hx - 0.045 || c.z.abs() + d.z > h.hz - 0.045) =>
                {
                    let wall = if c.y < STOREY && c.z > 0. {
                        p.stone
                    } else {
                        p.lime
                    };
                    plate(b.f(wall), Z * d.z, d.x, d.y);
                    plate(b.f(mix(p.lime, 0xe0b28c, 119)), -Z * d.z, d.x, -d.y);
                    if c.z.abs() + d.z > h.hz - 0.045 {
                        for s in [-1., 1.] {
                            let edge = X * s * d.x;
                            if (c.x + part.yaw.cos() * edge.x).abs() > h.hx - 0.03 {
                                let v = Z * s * d.z;
                                let u = Y * d.y;
                                b.f(wall).fyr(
                                    edge + v - u,
                                    edge - v - u,
                                    edge - v + u,
                                    edge + v + u,
                                );
                            }
                        }
                    }
                }
                Wall | Beam => slab(
                    b.f(if part.tag == Wall { p.lime } else { p.beam }),
                    Vec3::ZERO,
                    d,
                ),
                Base | Floor => {
                    slab(
                        b.f(if part.tag == Base { p.stone } else { p.board }),
                        Vec3::ZERO,
                        d,
                    );
                    if part.tag == Base {
                        let at = Y * (d.y + 0.018) + Z * (h.hz * 0.49);
                        let v = Z * (h.hz * 0.42);
                        let a = X * 0.78;
                        b.f(p.dye)
                            .mask(VAV)
                            .fyr(at - a + v, at + a + v, at + a - v, at - a - v);
                        for s in [-1., 1.] {
                            let u = at + a * s * 0.88 + Y * 0.012;
                            b.f(p.trim).fyr(
                                u - X * 0.034 + v,
                                u + X * 0.034 + v,
                                u + X * 0.034 - v,
                                u - X * 0.034 - v,
                            );
                        }
                    }
                }
                Post | Rail | Step if c.z < h.hz => flight(b, h, &p, part),
                Step => slab(b.f(p.stone), Vec3::ZERO, d),
                _ => rooms(b, h, &p, part, seed),
            }
        });
    });
    roofs(h, |r| {
        b.under_sky(|b| {
            if electric {
                neon::street(b, h, &p, r, seed, lod);
            } else {
                terrace::street(b, h, &p, r, seed, lod);
            }
        });
    });
    b.ton = ton;
}

/// The inside cheek of each tread meets a continuous wall. No need to
/// submit the four faces buried in stone, or hidden under the next tread.
pub(super) fn flight(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    let d = part.half;
    let sign = karna::varld::towns::stair(h).0.z.signum();
    let up = Y * d.y;
    if part.tag == Tag::Post {
        let a = X * d.x;
        let v = Z * d.z;
        b.f(p.beam);
        for (u, w) in [(a, v), (v, -a), (-a, -v), (-v, a)] {
            b.fyr(w - u - up, w + u - up, w + u + up, w - u + up);
        }
        return;
    }
    if part.tag == Tag::Rail {
        if d.z > 1. {
            slab(b.f(p.beam), Vec3::ZERO, d);
        } else {
            // Rake instead of six disconnected horizontal chunks.
            let slope = Y * (STOREY * sign * d.z / 6.);
            let a = X * d.x;
            let v = Z * d.z - slope;
            b.f(p.board)
                .fyr(up - a + v, up + a + v, up + a - v, up - a - v);
            b.f(p.beam)
                .fyr(-up + a + v, -up - a + v, -up - a - v, -up + a - v);
            for s in [-1., 1.] {
                let w = v * s;
                let edge = a * s;
                b.fyr(edge + w - up, edge - w - up, edge - w + up, edge + w + up);
            }
            if part.centre.z.abs() > 2.4 {
                let s = part.centre.z.signum();
                let w = a * s;
                let edge = v * s;
                b.fyr(edge - w - up, edge + w - up, edge + w + up, edge - w + up);
            }
        }
        return;
    }
    let a = X * d.x;
    let v = Z * d.z;
    b.f(mix(p.board, LINEN, 32))
        .fyr(up - a + v, up + a + v, up + a - v, up - a - v);
    let lip = v * sign;
    let w = a * sign;
    b.f(p.beam)
        .fyr(lip - w - up, lip + w - up, lip + w + up, lip - w + up);
    let inner = -part.centre.x.signum();
    let side = a * inner;
    let gap = v * inner;
    b.f(p.board).fyr(
        side + gap - up,
        side - gap - up,
        side - gap + up,
        side + gap + up,
    );
    if part.centre.y > d.y + 0.02 || 2. * d.y >= STOREY - 0.01 {
        b.f(p.beam)
            .fyr(-up + a + v, -up - a + v, -up - a - v, -up + a - v);
        b.fyr(-lip + w - up, -lip - w - up, -lip - w + up, -lip + w + up);
    }
}

fn rooms(b: &mut B, h: &Building, p: &Pigment, part: Part, seed: u32) {
    use Tag::*;
    let d = part.half;
    let top = Y * d.y;
    let accent = if (seed ^ (part.centre.y as u32)) & 1 == 0 {
        p.dye
    } else {
        p.trim
    };
    match part.tag {
        Bed => {
            b.f(p.board).lada(-Y * 0.059, d.x, d.y - 0.059, d.z);
            b.f(LINEN).lada(top - Y * 0.052, d.x, 0.058, d.z);
            b.f(accent)
                .mask(VAV)
                .lada(top + Z * d.z * 0.33, d.x + 0.02, 0.045, d.z * 0.67);
            b.f(0xffefd3).lada(top - Z * d.z * 0.67, 0.35, 0.078, 0.19);
        }
        Table | Seat | Bench => {
            b.f(p.board).lada(top - Y * 0.061, d.x, 0.061, d.z);
            b.f(p.beam).tapp(
                -top,
                (d.x * 0.72, d.z * 0.75),
                (d.x * 0.54, d.z * 0.57),
                2. * d.y - 0.12,
            );
            if part.tag == Table {
                b.f(accent).lada(top, 0.25, 0.045, 0.17);
                b.f(LINEN)
                    .lada(top - X * 0.091 + Y * 0.06, 0.22, 0.021, 0.141);
            }
        }
        Crate => {
            slab(b.f(p.board), Vec3::ZERO, d);
            b.f(p.beam)
                .lada(Y * (d.y - 0.111), d.x + 0.014, 0.064, d.z + 0.01);
        }
        Shelf => {
            slab(b.f(p.beam), Vec3::ZERO, d);
            for i in 0..3 {
                let at = Z * (d.z + 0.02) + Y * d.y * (i as f32 - 1.) * 0.57;
                for k in -2..=2 {
                    let pos = at + X * d.x * k as f32 * 0.35;
                    let shade =
                        [p.dye, p.trim, p.board, 0x6a8c88, 0xb64949][(k + 2 + i) as usize % 5];
                    plate(b.f(shade), pos, d.x * 0.16, d.y * 0.201);
                }
                plate(b.f(p.board), at - Y * d.y * 0.239, d.x, 0.043);
            }
        }
        _ => furnishings::fixture(b, h, p, part),
    }
}
