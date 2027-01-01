//! Eaves, ridges and shed cheeks are built on the host's measured roof planes.
use super::*;

pub(super) fn cover(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    use RoofKind::*;
    let (x, z, rise) = (r.half.x, r.half.y, r.rise);
    let far = lod == 2;
    let near = lod == 0;
    let tent = h.kind == Use::Tent;
    let ceremonial = matches!(h.kind, Use::Palace | Use::Hall | Use::Tower | Use::Castle);
    if lantern(h, r) {
        let w = x * 1.082;
        b.med(M4::ry(std::f32::consts::FRAC_PI_8), |b| {
            b.f(p.trim)
                .mask(BRONS)
                .kon(Vec3::ZERO, w, w * 1.012, rise * 0.058, 8);
            b.f(p.roof)
                .kon(Y * rise * 0.058, w * 1.01, w * 0.616, rise * 0.291, 8);
            b.f(mix(p.roof, p.lime, 52)).kon(
                Y * rise * 0.349,
                w * 0.616,
                w * 0.418,
                rise * 0.271,
                8,
            );
            b.f(p.trim)
                .mask(BRONS)
                .kon(Y * rise * 0.62, w * 0.426, w * 0.39, rise * 0.061, 8);
            b.f(p.roof)
                .kon(Y * rise * 0.681, w * 0.39, 0., rise * 0.319, 8);
        });
        if !far {
            b.f(BRASS)
                .mask(BRONS)
                .kon(Y * (rise - 0.31), 0.351, 0.043, 0.79, 7);
            b.f(p.trim)
                .mask(BRONS)
                .klot(Y * (rise + 0.38), Vec3::splat(0.17), 0, 0.);
        }
        return;
    }
    if r.kind == Flat {
        if rise > 0. {
            b.f(p.stone).lada(Y * (rise * 0.5), x, rise * 0.5, z);
        }
        if !far {
            b.f(p.beam).lada(-Y * 0.18, x + 0.02, 0.10, z + 0.02);
        }
        return;
    }
    let corners = [
        vec3(-x, 0., z),
        vec3(x, 0., z),
        vec3(x, 0., -z),
        vec3(-x, 0., -z),
    ];
    let crest = |q: Vec3| match r.kind {
        Gable => vec3(0., rise, q.z),
        Hip if x > z => vec3((x - 0.75 * z) * q.x.signum(), rise, 0.),
        Hip => vec3(0., rise, (z - 0.75 * x) * q.z.signum()),
        Spire | Pavilion => Y * rise,
        Shed => vec3(-x, rise, q.z),
        Flat => unreachable!(),
    };
    // An ordinary roof runs on past the wall and lifts a little at its edge. It follows
    // the host's plane until then, so feet on the tiles still meet them.
    let reach = if everyday(h) && r.centre.x == 0. && r.centre.z == 0. { 0.62 } else { 0. };
    let eave = |q: Vec3| {
        let run = match r.kind {
            Hip if x > z => 0.75 * z,
            Hip => 0.75 * x,
            Shed => 2. * x,
            _ => x.min(z),
        };
        let fall = if r.kind == Shed && q.x < 0. { 0. } else { rise / run * reach * 0.55 };
        vec3(q.x + q.x.signum() * reach, -fall, q.z + q.z.signum() * reach)
    };
    for i in 0..4 {
        let (foot, heel) = (corners[i], corners[(i + 1) % 4]);
        let out = (heel - foot).cross(Y).normalize();
        let verge = if r.kind == Gable || r.kind == Shed { Z * reach } else { Vec3::ZERO };
        let (mut a, mut c) = (eave(foot), eave(heel));
        let (mut u, mut v) = (crest(foot) + verge * foot.z.signum(), crest(heel) + verge * heel.z.signum());
        let cheek = match r.kind {
            Gable if out.z != 0. => true,
            Shed if out.x != 1. => true,
            _ => false,
        };
        if cheek {
            // The gable wall stays where the host put it.
            (a, c, u, v) = (foot, heel, crest(foot), crest(heel));
            // The dark underside and the beam across the gable sit in front
            // of lighter plaster. The windward edge stays out over the wall.
            let inset = out * 0.30;
            b.f(p.lime).fyr(a - inset, c - inset, v - inset, u - inset);
            if near && r.kind == Gable && out.z > 0. && h.kind != Use::Barn {
                let centre = Y * rise * 0.406 + Z * (u.z - 0.182);
                let radius = (rise * 0.219).clamp(0.273, 0.720);
                if matches!(h.kind, Use::Inn | Use::Castle) || h.seed & 128 == 0 {
                    b.f(p.beam)
                        .ror(centre - Z * 0.104, centre, radius, radius, 10);
                    b.f(p.trim)
                        .mask(BRONS)
                        .hjul(centre + Z * 0.016, radius, 0.083, 0.063, 10);
                    b.f(p.dye).ror(
                        centre,
                        centre + Z * 0.037,
                        radius - 0.083,
                        radius - 0.083,
                        10,
                    );
                    let at = centre + Z * 0.068;
                    line(
                        b.f(p.trim),
                        at - Y * radius * 0.81,
                        at + Y * radius * 0.81,
                        0.043,
                    );
                    line(b, at - X * radius * 0.81, at + X * radius * 0.81, 0.043);
                }
            }
            if near && r.kind == Gable {
                b.f(p.beam)
                    .ror(u - inset, Y * 0.04 + Z * u.z - inset, 0.085, 0.12, 4);
                for e in [a, c] {
                    let brace = e.lerp(u, 0.42) - inset;
                    b.ror(
                        brace,
                        brace - Y * brace.y - X * 0.24 * e.x.signum(),
                        0.065,
                        0.065,
                        4,
                    );
                }
            }
            continue;
        }
        // Split the slope itself into courses. No decals at grazing angles.
        // On wide roofs the upper border is the flash of copper in the distance.
        let courses: &[f32] = if far {
            &[0., 1.]
        } else if near && tent {
            &[0., 0.07, 0.1, 0.79, 0.86, 1.]
        } else if near {
            &[0., 0.08, 0.27, 0.49, 0.68, 0.87, 0.94, 1.]
        } else {
            &[0., 0.12, 0.9, 1.]
        };
        for (j, pair) in courses.windows(2).enumerate() {
            let (lo, hi) = (pair[0], pair[1]);
            let (tint, material) = if far {
                (p.roof, 0.)
            } else if tent {
                (
                    match j {
                        1 | 3 if near => LINEN,
                        _ if i % 2 == 0 => p.roof,
                        _ => mix(p.roof, LINEN, 64),
                    },
                    VAV,
                )
            } else if j == 0 {
                (
                    if ceremonial {
                        p.trim
                    } else {
                        mix(p.roof, p.beam, 100)
                    },
                    0.,
                )
            } else if hi == 1. && (ceremonial || matches!(h.style, Style::Sail | Style::Vault)) {
                (p.trim, BRONS)
            } else if h.style == Style::Frost && hi > 0.45 && h.seed & 2 == 0 {
                (mix(0xdce9ec, p.roof, 22 * (j % 3) as u32), 0.)
            } else {
                (mix(p.roof, p.trim, ((i * 5 + j * 11) % 23) as u32), 0.)
            };
            b.f(tint).mask(material).fyr(
                a.lerp(u, lo),
                c.lerp(v, lo),
                c.lerp(v, hi),
                a.lerp(u, hi),
            );
        }
        if !far {
            let lip = if tent { 0.07 } else if reach > 0. { 0.2 } else { 0.15 };
            b.f(if tent { p.dye } else { p.beam })
                .fyr(a - Y * lip, c - Y * lip, c, a);
            if near {
                if (r.kind == Gable || r.kind == Shed) && r.centre.x == 0. && r.centre.z == 0. {
                    let iron = mix(p.beam, p.stone, 86);
                    b.f(iron)
                        .mask(BRONS)
                        .ror(a + out * 0.038, c + out * 0.038, 0.087, 0.087, 5);
                    if (h.seed & 1 == 0) == (out.x > 0.) {
                        let corner = a.lerp(c, 0.1);
                        let wall = foot.lerp(heel, 0.056) - out * 0.247;
                        let foot = wall - r.centre * 0.962;
                        let elbow = wall - Y * 0.72;
                        b.ror(corner, elbow, 0.078, 0.072, 5)
                            .ror(elbow, foot, 0.072, 0.079, 5);
                    }
                }
                b.f(mix(p.beam, p.roof, 84)).fyr(
                    a - Y * lip,
                    a - Y * (lip - 0.05) - out * (0.42 + reach),
                    c - Y * (lip - 0.05) - out * (0.42 + reach),
                    c - Y * lip,
                );
                if tent {
                    b.f(p.roof).mask(VAV).fyr(a, u, v, c);
                }
                // The boarded underside of the verge, back to the gable wall.
                if r.kind == Gable && reach > 0. {
                    let back = (c - a).normalize() * (reach + 0.34);
                    let d = Y * 0.05;
                    b.f(mix(p.beam, p.roof, 60));
                    b.fyr(a - d, u - d, u + back - d, a + back - d);
                    b.fyr(v - back - d, v - d, c - d, c - back - d);
                }
                // Clamp the canvas or join the copper sheets at each hip.
                for (e, t) in [(a, u), (c, v)] {
                    if r.kind == Gable || r.kind == Shed || e == a {
                        let radius = if tent { 0.039 } else { 0.085 };
                        b.f(if tent { LINEN } else { p.beam })
                            .ror(e, t, radius, radius, 4);
                    }
                }
                if !tent
                    && matches!(
                        h.style,
                        Style::Sail | Style::Vault | Style::Salt | Style::Cinder
                    )
                {
                    let n = (((c - a).length() / 1.6) as i32).clamp(2, 9);
                    for k in 1..n {
                        let ratio = k as f32 / n as f32;
                        let start = a.lerp(c, ratio);
                        let end = u.lerp(v, ratio);
                        let w = (c - a).normalize() * 0.052;
                        let mid = start + Y * 0.07;
                        let tip = end + Y * 0.05;
                        b.f(mix(p.roof, p.trim, 88))
                            .mask(BRONS)
                            .fyr(start - w, mid, tip, end - w);
                        b.fyr(mid, start + w, end + w, tip);
                    }
                }
            }
        }
    }
    match r.kind {
        Spire | Pavilion => {
            let at = Y * rise;
            if !far {
                b.f(p.beam).kon(at - Y * 0.27, 0.32, 0.085, 0.45, 6);
                b.f(p.trim)
                    .mask(BRONS)
                    .kon(at + Y * 0.12, 0.077, 0., 0.57, 5);
            }
            if (h.kind == Use::Castle || tent || h.kind == Use::Tower) && !far {
                let at = at + Y * 0.62;
                let end = at + vec3(0.94, -0.175, 0.118);
                let dip = at + vec3(0.51, -0.156, -0.052);
                b.f(if tent {
                    p.dye
                } else {
                    mix(p.dye, 0xaf3225, 83)
                })
                .mask(VAV);
                b.duk(at, at - Y * 0.419, dip - Y * 0.417, dip);
                b.duk(dip, dip - Y * 0.417, end - Y * 0.26, end);
                b.f(p.trim).mask(VAV).duk(
                    end - Y * 0.054,
                    end - Y * 0.264,
                    end + X * 0.52 - Y * 0.21,
                    end,
                );
            }
            if ceremonial && near {
                b.f(p.trim)
                    .mask(BRONS)
                    .klot(at + Y * 0.26, Vec3::splat(0.15), 0, 0.);
            }
        }
        Gable | Hip | Shed if !far => {
            let verge = if r.kind == Gable { Z * reach } else { Vec3::ZERO };
            let (a, c) = (crest(corners[0]) + verge, crest(corners[2]) - verge);
            let ridge = (c - a).normalize();
            let cap = if h.style == Style::Frost || h.style == Style::Timber {
                p.beam
            } else {
                p.trim
            };
            b.f(cap)
                .ror(a - ridge * 0.15, c + ridge * 0.15, 0.11, 0.11, 4);
            if near && (ceremonial || r.kind == Gable) {
                for (at, dir) in [(a, -ridge), (c, ridge)] {
                    b.f(cap)
                        .ror(at - Y * 0.1, at + dir * 0.44 + Y * 0.32, 0.12, 0.058, 4);
                    if ceremonial {
                        b.f(p.trim)
                            .mask(BRONS)
                            .ror(at + Y * 0.09, at + Y * 0.68, 0.18, 0., 6);
                    }
                }
            }
        }
        _ => {}
    }
}

/// Houses and workplaces with land around them, as opposed to civic towers, tents
/// and ruins. A terrace shares its side walls, so nothing may reach past them.
pub(super) fn everyday(h: &Building) -> bool {
    use Use::*;
    matches!(h.kind, House | Shop | Inn | Hall | Forge | Barn | Stable)
        && !matches!(h.front(), Front::Terrace | Front::Neon)
}

/// A flue rises from the survey position of the grate, biased towards
/// the high side of the roof. Only the exposed course needs a cap.
fn clearance(h: &Building) -> f32 {
    if h.kind == Use::Forge { 0.92 } else { 0.46 }
}

/// Where the smoke of a burning hearth leaves the house, in the world.
pub(crate) fn smoke(h: &Building) -> Option<Vec3> {
    if h.front() != Front::Local || matches!(h.kind, Use::Ruin | Use::Monument) {
        return None;
    }
    let mut fire = None;
    parts(h, |part| {
        if matches!(part.tag, Tag::Hearth | Tag::Forge) {
            fire = Some(part.centre);
        }
    });
    let fire = fire?;
    let mut top = None;
    roofs(h, |r| {
        if r.centre.x == 0. && r.centre.z == 0. {
            top = Some(r.centre.y + r.rise + clearance(h));
        }
    });
    Some(h.world(fire.with_y(top?)))
}

pub(super) fn chimney(b: &mut B, h: &Building, p: &Pigment, r: Roof, at: Vec3, lod: u8) {
    let forge = h.kind == Use::Forge;
    let rise = clearance(h);
    let shaft = if forge { 0.59 } else { 0.30 };
    let top = r.centre.y + r.rise + rise;
    let foot = at.with_y(r.centre.y - 0.06);
    let at = at.with_y(top);
    b.f(mix(p.stone, p.beam, 72)).tapp(
        foot,
        (shaft * 1.14, shaft * 1.14),
        (shaft, shaft),
        top - foot.y,
    );
    b.f(p.beam)
        .lada(at - Y * 0.106, shaft + 0.12, 0.12, shaft + 0.12);
    if lod == 0 {
        b.f(p.trim)
            .mask(BRONS)
            .lada(at - Y * 0.29, shaft + 0.065, 0.046, shaft + 0.065);
        b.f(0x28232c)
            .lada(at + Y * 0.022, shaft * 0.79, 0.017, shaft * 0.79);
        if forge {
            for s in [-1., 1.] {
                b.f(IRON).kon(at + X * s * 0.3, 0.23, 0.16, 0.27, 7);
            }
        }
    }
}

fn lantern(h: &Building, r: Roof) -> bool {
    h.kind == Use::Palace && r.kind == RoofKind::Spire && r.centre.z != 0.
}

/// Corner lookouts and the central hall rise directly out of the surveyed mass.
pub(super) fn turret(b: &mut B, h: &Building, p: &Pigment, r: Roof, lod: u8) {
    let margin = if r.kind == RoofKind::Flat { 0.02 } else { 0.36 };
    let x = r.half.x - margin;
    let z = r.half.y - margin;
    let lift = r.centre.y - h.floors as f32 * STOREY;
    let foot = r.centre - Y * lift;
    if lantern(h, r) {
        b.med(
            M4::flytt(foot).mul(&M4::ry(std::f32::consts::FRAC_PI_8)),
            |b| {
                b.f(p.lime).kon(Vec3::ZERO, x * 1.082, x * 1.082, lift, 8);
                if lod < 2 {
                    b.f(p.beam)
                        .kon(Y * (lift - 0.34), x * 1.11, x * 1.18, 0.24, 8);
                    b.f(p.trim)
                        .mask(BRONS)
                        .kon(Y * (lift - 0.11), x * 1.19, x * 1.19, 0.11, 8);
                }
            },
        );
        if lod < 2 {
            for i in 0..8 {
                b.med(
                    M4::flytt(r.centre).mul(&M4::ry(i as f32 * std::f32::consts::FRAC_PI_4)),
                    |b| {
                        let at = Z * (x + 0.045) - Y * 1.11;
                        b.f(p.beam).lada(at, 0.47, 0.72, 0.09);
                        b.f(0xf5a240)
                            .mask(GLOD)
                            .lada(at + Z * 0.088, 0.37, 0.58, 0.04);
                        if lod == 0 {
                            b.f(p.trim)
                                .mask(BRONS)
                                .lada(at + Z * 0.148, 0.041, 0.63, 0.033);
                        }
                    },
                );
            }
        }
    } else {
        b.f(p.lime).lada(foot + Y * lift * 0.5, x, lift * 0.5, z);
        if lod == 2 {
            return;
        }
        b.f(p.stone)
            .tapp(r.centre - Y * 0.33, (x, z), (x + 0.19, z + 0.19), 0.31);
        for i in 0..4 {
            b.med(
                M4::flytt(r.centre).mul(&M4::ry(i as f32 * FRAC_PI_2)),
                |b| {
                    let face = if i % 2 == 0 { z } else { x };
                    let wall = if i % 2 == 0 { x } else { z };
                    let at = Z * (face + 0.038) - Y * lift * 0.51;
                    let count = if wall > 2.0 { 3 } else { 1 };
                    for k in 0..count {
                        let slit = at + X * (k - (count - 1) / 2) as f32 * wall * 0.61;
                        let cap = Y * (lift * 0.19);
                        line(b.f(0x29232c), slit - cap, slit + cap, 0.147);
                        if lod == 0 {
                            line(
                                b.f(p.trim),
                                slit + cap - X * 0.25,
                                slit + cap + X * 0.25,
                                0.049,
                            );
                        }
                    }
                },
            );
        }
    }
}
