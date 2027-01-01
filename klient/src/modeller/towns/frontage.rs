//! Openings are measured from the simulation. No panel crosses a door
//! or fills a window by day. Blinds come down at dusk where a lamp is lit.
use super::*;

pub(super) fn opening(b: &mut B, h: &Building, p: &Pigment, part: Part, lod: u8) {
    let (x, y, z) = (part.half.x, part.half.y, part.half.z);
    let door = part.tag == Tag::Door;
    let entry = door && (part.centre.z.abs() + z - h.hz).abs() < 0.1;
    let quiet = part.centre.z < 0. || part.centre.y > STOREY;
    if lod != 0 {
        if door && !entry {
            return;
        }
        if !door {
            glaze(b, h, part, lod, 0x382d33);
            return;
        }
        let at = Z * (z + 0.07);
        let shade = if h.style == Style::Vault {
            0x393347
        } else {
            0x382d33
        };
        b.f(shade).fyr(
            at - X * x - Y * y,
            at + X * x - Y * y,
            at + X * x + Y * y,
            at - X * x + Y * y,
        );
        if entry && !quiet {
            b.vid(at + Y * y, |b| lintel(b, h, p, x, false));
        }
        return;
    }
    let frame = if matches!(h.kind, Use::Ruin | Use::Tower | Use::Castle | Use::Dungeon) {
        p.stone
    } else {
        p.beam
    };
    // Returns: intrinsic wall thickness, seen from either side. The
    // window sill and head are visible at different eye heights.
    for s in [-1., 1.] {
        let q = X * x * s;
        let t = Z * z * s;
        let u = Y * y;
        b.f(frame).fyr(q - t - u, q + t - u, q + t + u, q - t + u);
        if !door || s > 0. {
            let t = Z * z;
            b.fyr(u * s - q - t, u * s + q - t, u * s + q + t, u * s - q + t);
        }
    }
    if entry {
        b.vid(Z * z, |b| gate(b, h, p, x, y, quiet));
    } else if !door {
        glaze(b, h, part, lod, 0);
        b.vid(Z * z, |b| light(b, h, p, part));
        // The rebate inside is visible even in a late afternoon silhouette.
        let sill = -Z * (z + 0.045);
        for s in [-1., 1.] {
            let at = sill + X * (x + 0.052) * s;
            line(b.f(p.beam), at + Y * y, at - Y * y, -0.064);
            let edge = sill + Y * (y + 0.061) * s;
            line(
                b.f(p.board),
                edge - X * (x + 0.136),
                edge + X * (x + 0.136),
                -0.073,
            );
        }
    }
}

fn light(b: &mut B, h: &Building, p: &Pigment, part: Part) {
    let (x, y) = (part.half.x, part.half.y);
    let lintel = Y * (y + 0.06) + Z * 0.055;
    let sill = Y * (-y - 0.048) + Z * 0.05;
    let dark = matches!(h.kind, Use::Castle | Use::Tower | Use::Dungeon);
    if dark {
        // Arrow slits are cut into thick dressed stone.
        b.f(p.stone)
            .tapp(sill - Y * 0.095, (x + 0.06, 0.10), (x + 0.15, 0.14), 0.14);
        b.f(p.stone).lada(lintel, x + 0.18, 0.075, 0.09);
        return;
    }
    if h.kind == Use::Palace || h.kind == Use::Hall {
        let width = x + 0.089;
        let spring = Y * (y + 0.004) + Z * 0.145;
        let rise = if h.kind == Use::Hall { 0.289 } else { 0.273 };
        super::facade::arch(b, p, spring, (width, rise), (0.124, 0.), 7);
        b.f(p.dye).tri(
            spring - X * width - Z * 0.037,
            spring + X * width - Z * 0.037,
            spring + Y * rise - Z * 0.037,
        );
        for s in [-1., 1.] {
            let at = X * s * (x + 0.109) + Z * 0.083;
            let rail = at + Z * 0.086;
            line(b.f(p.lime), rail - Y * y, rail + Y * y, 0.101);
            line(
                b.f(p.trim).mask(BRONS),
                rail + Y * (y - 0.124),
                rail + Y * y,
                0.154,
            );
        }
        b.f(p.stone).lada(sill, x + 0.313, 0.081, 0.215);
        return;
    }
    let colour = p.beam;
    let frame = Z * 0.044;
    for s in [-1., 1.] {
        let edge = frame + X * s * (x + 0.057);
        line(b.f(colour), edge - Y * y, edge + Y * y, 0.064);
    }
    line(
        b.f(colour),
        lintel - X * (x + 0.16),
        lintel + X * (x + 0.16),
        0.07,
    );
    b.f(if h.style == Style::Ochre {
        p.trim
    } else {
        p.board
    })
    .lada(sill, x + 0.146, 0.055, 0.138);
    let front = part.centre.z > h.hz - 0.3;
    let street = part.centre.y < STOREY && front;
    if front && h.kind == Use::Shop && street {
        awning(b, h, p, lintel, x + 0.17, 0.92);
    } else if matches!(h.style, Style::Ochre | Style::Vault) {
        let crown = lintel + Z * 0.025;
        for s in [-1., 1.] {
            line(
                b.f(p.trim),
                crown + X * s * (x + 0.12),
                crown + Y * 0.29,
                0.072,
            );
        }
        let stone = crown + Y * 0.123;
        b.f(p.dye).fyr(
            stone - Y * 0.107,
            stone + X * 0.104,
            stone + Y * 0.125,
            stone - X * 0.104,
        );
    } else if matches!(h.style, Style::Timber | Style::Slate) {
        // Triangular knees alongside the lintel.
        for s in [-1., 1.] {
            line(
                b.f(p.board),
                lintel + Z * 0.022 + X * s * (x + 0.23),
                lintel + Z * 0.022 + X * s * (x + 0.055) - Y * 0.31,
                0.039,
            );
        }
    } else if front || part.centre.x < 0. {
        let side = if (h.seed >> 7) & 1 == 1 { 1. } else { -1. };
        let at = Z * 0.076 + X * (x + 0.224) * side;
        b.f(p.dye).lada(at, 0.103, y * 0.96, 0.038);
        for s in [-1., 1.] {
            let at = at + Z * 0.057 + Y * y * 0.72 * s;
            line(b.f(p.trim), at - X * 0.096, at + X * 0.096, 0.035);
        }
    }
}

fn gate(b: &mut B, h: &Building, p: &Pigment, x: f32, y: f32, quiet: bool) {
    let head = Y * y + Z * 0.092;
    if h.kind == Use::Tent {
        for s in [-1., 1.] {
            let edge = X * s * x + Z * 0.06;
            let knot = edge + X * s * 0.11 - Y * 0.18;
            b.f(mix(p.roof, LINEN, 80)).mask(VAV).duk(
                edge - Y * y,
                edge + X * s * 0.35 - Y * y,
                knot,
                edge + Y * y,
            );
            b.f(LINEN)
                .mask(VAV)
                .duk(knot, edge + X * s * 0.5 + Y * y, edge + Y * y, knot);
            b.f(p.beam).kon(knot, 0.13, 0.12, 0.105, 5);
        }
        return;
    }
    // People's doors are cut for people. The host's opening is wider, and the
    // posts that narrow it stand where nobody's shoulder reaches.
    let slim = match h.kind {
        Use::House => 0.27,
        Use::Shop | Use::Inn => 0.2,
        _ => 0.,
    };
    if slim > 0. {
        for s in [-1., 1.] {
            b.f(p.board).lada(X * s * (x - slim * 0.5) - Z * 0.02, slim * 0.5, y, 0.09);
        }
        // A pane over the door lets the day into the passage.
        b.f(p.board).lada(Y * (y - 0.33) - Z * 0.02, x, 0.045, 0.09);
        b.f(0xffc98a).mask(LAMP_PANE).fyr(
            vec3(-x, y - 0.3, 0.), vec3(x, y - 0.3, 0.), vec3(x, y, 0.), vec3(-x, y, 0.),
        );
        for k in [-0.34, 0.34] {
            b.f(p.beam).fyr(vec3(k * x - 0.03, y - 0.3, 0.02), vec3(k * x + 0.03, y - 0.3, 0.02), vec3(k * x + 0.03, y, 0.02), vec3(k * x - 0.03, y, 0.02));
        }
    }
    for s in [-1., 1.] {
        let jamb = X * s * (x + 0.072) + Z * 0.033;
        b.f(p.beam).lada(jamb, 0.088, y, 0.102);
        if h.kind == Use::Dungeon {
            b.f(p.stone)
                .tapp(jamb - Y * y, (0.32, 0.37), (0.14, 0.17), y * 1.74);
            continue;
        }
        // Folded leaves close against the outside of the jamb. The route
        // through a gate, including at the byre, retains its full width.
        let leaf = jamb + X * 0.154 * s + Z * 0.114;
        let half = if slim > 0. { (x - slim) * 0.5 } else { (x * 0.72).clamp(0.45, 0.93) };
        let timber = if matches!(h.kind, Use::Stable | Use::Barn) {
            p.board
        } else {
            p.dye
        };
        let angle = s * (if h.seed & 128 == 0 { 1.48 } else { 1.42 });
        b.med(M4::flytt(leaf).mul(&M4::ry(-angle)), |b| {
            let mid = X * s * half;
            b.f(timber).lada(mid, half, y - 0.058, 0.05);
            let bands = if matches!(h.kind, Use::Castle | Use::Tower | Use::Forge) {
                IRON
            } else {
                p.beam
            };
            for t in [-1., 1.] {
                b.f(bands)
                    .lada(mid + Y * (y * 0.69 * t), half + 0.017, 0.07, 0.079);
            }
            if matches!(h.kind, Use::Stable | Use::Barn | Use::House) {
                b.f(p.beam).ror(
                    X * s * 0.06 - Y * 0.66 * y,
                    mid * 1.91 + Y * 0.66 * y,
                    0.072,
                    0.072,
                    4,
                );
            } else {
                b.f(BRASS).mask(BRONS).ror(
                    mid * 1.76 - Z * 0.087,
                    mid * 1.76 + Z * 0.087,
                    0.062,
                    0.059,
                    5,
                );
            }
        });
    }
    b.f(p.beam).lada(head + Y * 0.105, x + 0.32, 0.12, 0.111);
    if !quiet {
        b.vid(head + Y * 0.1 + Z * 0.149, |b| lintel(b, h, p, x, true));
    }
    if matches!(h.kind, Use::House | Use::Tower | Use::Dungeon | Use::Inn) {
        let side = if h.seed & 64 == 0 { -1. } else { 1. };
        let at = head + X * (x + 0.67) * side + Z * 0.36;
        b.f(p.beam)
            .ror(at - Z * 0.45, at + Z * 0.096, 0.038, 0.045, 4);
        b.f(IRON).kon(at - Y * 0.17, 0.147, 0.04, 0.17, 5);
        b.f(0xffc672)
            .mask(GLOD)
            .kon(at - Y * 0.394, 0.079, 0.095, 0.23, 5);
        b.f(IRON).kon(at - Y * 0.47, 0.05, 0.118, 0.082, 5);
    }
}

fn lintel(b: &mut B, h: &Building, p: &Pigment, x: f32, near: bool) {
    use Use::*;
    match h.kind {
        Shop => awning(b, h, p, Y * 0.125, x + 0.26, 1.34),
        Inn | Forge | Stable | Barn => {
            // A pot, an anvil, a bridle or a sheaf cut into the projecting
            // trade plate. The maker's mark reads from either approach.
            let side = if h.seed & 32 == 0 { 1. } else { -1. };
            let root = X * (x + 0.71) * side + Y * 0.183;
            b.f(p.beam).lada(root + Z * 0.46, 0.062, 0.068, 0.743);
            let at = root + Z * 0.82 - Y * 0.32;
            b.f(p.dye).lada(at, 0.06, 0.29, 0.376);
            if near {
                for s in [-1., 1.] {
                    b.med(
                        M4::flytt(at + X * 0.074 * s).mul(&M4::ry(s * FRAC_PI_2)),
                        |b| {
                            b.f(LINEN);
                            match h.kind {
                                Forge => {
                                    b.fyr(
                                        vec3(-0.2, 0.15, 0.),
                                        vec3(-0.12, 0.038, 0.),
                                        vec3(0.17, 0.038, 0.),
                                        vec3(0.28, 0.15, 0.),
                                    );
                                    line(b, -Y * 0.145, Y * 0.06, 0.049);
                                    line(b, -Y * 0.13 - X * 0.15, -Y * 0.13 + X * 0.15, 0.04);
                                }
                                Inn => {
                                    b.fyr(
                                        vec3(-0.175, 0.079, 0.),
                                        vec3(-0.099, -0.15, 0.),
                                        vec3(0.099, -0.15, 0.),
                                        vec3(0.175, 0.079, 0.),
                                    );
                                    line(b, X * 0.15, X * 0.234 + Y * 0.131, 0.026);
                                    line(b, -X * 0.17 + Y * 0.12, X * 0.17 + Y * 0.12, 0.026);
                                }
                                Stable => {
                                    for t in [-1., 1.] {
                                        line(b, -Y * 0.15, X * 0.146 * t - Y * 0.04, 0.038);
                                        line(
                                            b,
                                            X * 0.146 * t - Y * 0.04,
                                            X * 0.126 * t + Y * 0.15,
                                            0.038,
                                        );
                                    }
                                }
                                _ => {
                                    for t in [-1., 0., 1.] {
                                        line(b, -Y * 0.15, X * 0.16 * t + Y * 0.17, 0.022);
                                    }
                                    line(b, -X * 0.13, X * 0.13, 0.027);
                                }
                            }
                        },
                    );
                }
            }
        }
        Castle | Hall | Palace | Tower => {
            for s in [-1., 1.] {
                let top = X * s * (x + 0.21);
                let tip = top - Y * 1.48;
                b.f(p.dye).mask(VAV).duk(
                    top - X * 0.16,
                    tip,
                    tip + X * 0.158 + Y * 0.32,
                    top + X * 0.16,
                );
                b.f(p.trim).mask(BRONS);
                line(
                    b,
                    top - X * 0.142 + Z * 0.04,
                    top + X * 0.142 + Z * 0.04,
                    0.057,
                );
                line(
                    b,
                    top - Y * 0.37 + Z * 0.04,
                    tip + Y * 0.37 + Z * 0.04,
                    0.034,
                );
            }
        }
        Dungeon => {
            for s in [-1., 1.] {
                line(b.f(p.trim), X * s * x, Y * 0.23, 0.07);
            }
        }
        _ => {}
    }
}

fn awning(b: &mut B, h: &Building, p: &Pigment, top: Vec3, x: f32, reach: f32) {
    let n = if h.seed & 8 == 0 { 5 } else { 7 };
    let drop = reach * 0.22;
    let edge = Z * reach - Y * drop;
    for i in 0..n {
        let at = |j: i32| top + X * x * (j as f32 * 2. / n as f32 - 1.);
        let (a, c) = (at(i), at(i + 1));
        b.f(if i % 2 == 0 { p.dye } else { LINEN }).mask(VAV);
        b.duk(a, c, c + edge, a + edge);
        b.hung(|b| {
            b.duk(
                a + edge,
                c + edge,
                c + edge - Y * 0.083,
                (a + c) * 0.5 + edge - Y * 0.175,
            );
        });
    }
    for s in [-1., 1.] {
        let at = top + X * x * s;
        b.f(p.beam)
            .ror(at - Y * 0.56 - Z * 0.28, at + edge, 0.036, 0.043, 4);
    }
}
