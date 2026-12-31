//! Additions built between different owners. The underside is the part a
//! traveller sees first. Small fittings stay outside the walking corridor.
use super::*;
use crate::bygg::GLOD;
use towns::spans::{
    Crossing::{self, *},
    Member, Span, span,
};

fn colours(kind: Crossing) -> [u32; 4] {
    // Foundation, infill, recent repairs and weathering on the cap.
    match kind {
        Rescue => [0x46363a, 0x984932, 0xefb750, 0x677c8a],
        Storm => [0x40303a, 0x6a8380, 0xbd674b, 0x475161],
        Saddler => [0x633933, 0xd49945, 0x9b3736, 0xc97449],
        Seeds => [0x804632, 0xf6d889, 0x2d8075, 0xd49235],
        Kiln => [0x2e2731, 0x753935, 0xf3955c, 0x42353f],
        Conduit => [0x393348, 0x4c6468, 0xe7a060, 0xa26248],
        Keel => [0x372f36, 0x38666b, 0xc68a54, 0x773635],
        Tide => [0x524442, 0xba6c46, 0xefe3b5, 0x748275],
        Relays => [0x312c43, 0x53476e, 0x6ad3da, 0x336a78],
        Scales => [0x413640, 0x977257, 0xffc15e, 0x367b76],
        Brine => [0x725244, 0xc68b79, 0xffeee0, 0x977155],
    }
}

pub(super) fn draw(b: &mut B, house: &Building, lod: u8) {
    let Some(s) = span(house) else { return };
    let [base, infill, trim, cap] = colours(s.kind);
    b.vid(s.at, |b| {
        s.members(|part, at, d| {
            use Member::*;
            if lod >= 2 && matches!(part, Cap | Joist | Post) {
                return;
            }
            let col = match part {
                Deck | Joist | Post => base,
                Roof => cap,
                Cheek => infill,
                Cap => trim,
            };
            b.f(col).lada(at, d.x, d.y, d.z);
        });
        if lod >= 2 {
            return;
        }
        if lod == 0 {
            soffit(b, s, base, trim, infill);
        }
        for side in [-1., 1.] {
            // Local +Z looks down the street. The two sides can be read
            // independently, e.g. the kiln has only one smoke wall.
            let turn = M4::ry(side * std::f32::consts::FRAC_PI_2);
            let origin = M4::flytt(Vec3::X * s.half_width * side);
            b.med(origin.mul(&turn), |b| face(b, s, side, lod));
        }
    });
}

// Floor boards seen from below. A replacement board or copper strap
// carries the colour of the repair above it. Keep the centre open to light
// between the old dry ribs of the ferry.
fn soffit(b: &mut B, s: Span, base: u32, trim: u32, infill: u32) {
    if s.kind == Keel {
        return;
    }
    let edge = s.half_width - 0.35;
    let run = s.half_run - 0.07;
    let bands = match s.kind {
        Storm | Rescue | Seeds | Saddler | Tide => 12,
        Brine | Kiln => 6,
        _ => 4,
    };
    let half = run / bands as f32;
    for i in 0..bands {
        let z = -run + (2 * i + 1) as f32 * half;
        let colour = if i == 2 && matches!(s.kind, Storm | Rescue | Conduit) {
            trim
        } else if i % 3 == 0 {
            infill
        } else {
            base
        };
        b.f(colour)
            .lada(vec3(0., -0.283, z), edge, 0.029, half - 0.012);
    }
    // A diagonal double strap under the heavier metal decks.
    if matches!(s.kind, Scales | Relays | Conduit) {
        for dir in [-1., 1.] {
            let at = |side| vec3(side * edge, -0.36, side * dir * run);
            b.f(trim).ror(at(1.), at(-1.), 0.061, 0.061, 5);
        }
    }
}

fn face(b: &mut B, s: Span, side: f32, lod: u8) {
    let [base, _, trim, cap] = colours(s.kind);
    let r = s.half_run - 0.13;
    let point = |x, y| vec3(x, y, 0.074);
    let mut rail = |x, y, w, h, colour| {
        b.f(colour).lada(vec3(x, y, 0.036), w, h, 0.047);
    };
    match s.kind {
        Rescue => {
            // One half still has the old line winch. Paired empty eyes
            // and an unpainted plank replace the torn cheek opposite.
            rail(0., 0.18, r, 0.059, base);
            if side > 0. {
                rail(0.35, 0.51, 0.46, 0.24, 0xd8965f);
            }
            for sign in [-1., 1.] {
                let centre = point(sign * r * 0.53, 0.52);
                let radius = if side < 0. && sign > 0. { 0.48 } else { 0.22 };
                b.f(base).hjul(centre, radius, 0.093, 0.068, 12);
                if lod == 0 {
                    b.f(trim)
                        .hjul(centre + Vec3::Z * 0.069, radius - 0.024, 0.044, 0.032, 12);
                    b.f(base)
                        .ror(centre, centre + Vec3::Z * 0.19, 0.069, 0.064, 6);
                }
            }
        }
        Storm if side < 0. => {
            for i in 0..8 {
                let ink = if i == 2 || i == 5 { trim } else { cap };
                rail(0., 0.1 + i as f32 * 0.36, r, 0.085, ink);
            }
            b.f(base)
                .ror(point(-r, 0.), point(r, 2.85), 0.104, 0.104, 5);
        }
        Storm => {
            rail(-r * 0.52, 2.51, r * 0.43, 0.11, base);
            b.f(trim).lada(point(r * 0.51, 1.85), 0.08, 0.74, 0.037);
        }
        Saddler => {
            // An empty run of hooks remains after the mobile stalls leave.
            let n = if side < 0. { 3 } else { 7 };
            for i in 0..7 {
                let x = (i as f32 - 3.) * r * 0.26;
                let top = point(x, 2.66);
                b.f(base).ror(top, top - Vec3::Y * 0.19, 0.042, 0.042, 5);
                if i < n {
                    let end = top - Vec3::Y * (0.50 + i as f32 * 0.032);
                    let edge = Vec3::X * r * 0.114;
                    b.f(if i % 2 == 0 { trim } else { 0xfbe5a1 }).duk(
                        top - edge,
                        top + edge,
                        end + edge,
                        end - edge,
                    );
                }
            }
        }
        Seeds => {
            // Wind vanes cut from a yellow sail. The cane on the west
            // bracket was snapped off, leaving the lashing at the base.
            for i in -1..=1 {
                let root = point(r * 0.58 * i as f32, 0.12);
                let torn = i == 1 && side < 0.;
                let head = root + Vec3::Y * if torn { 0.75 } else { 2.26 };
                b.f(base).ror(root, head, 0.055, 0.033, 6);
                if !torn {
                    let end = head + Vec3::X * 0.48 * side - Vec3::Y * 0.39;
                    b.f(trim)
                        .duk(head, end, end - Vec3::Y * 0.05, head - Vec3::Y * 0.75);
                }
            }
        }
        Kiln if side < 0. => {
            // A bricked-up flue. Pale replacement bricks beneath an old
            // soot fan that spreads beyond the mouth of the opening.
            rail(-0.49, 1.22, 0.62, 0.85, base);
            for i in 0..4 {
                rail(
                    -0.49,
                    2.05 + i as f32 * 0.21,
                    0.72 + i as f32 * 0.23,
                    0.099,
                    0x392c34,
                );
            }
            if lod == 0 {
                for j in 0..5 {
                    let y = 0.56 + j as f32 * 0.30;
                    for k in -1..=1 {
                        let x = -0.49 + k as f32 * 0.36 + (j % 2) as f32 * 0.08;
                        b.f(if (j + k) % 3 == 0 { trim } else { 0xb55946 }).lada(
                            vec3(x, y, 0.095),
                            0.165,
                            0.135,
                            0.037,
                        );
                    }
                }
            }
        }
        Kiln => {
            for i in 0..4 {
                rail(0., 0.18 + i as f32 * 0.20, r, 0.042, base);
            }
            rail(0., 2.83, r, 0.12, trim);
        }
        Conduit => {
            // A narrow repair bypass hugs the cracked return pipe.
            let y = if side > 0. { 0.33 } else { -0.28 };
            b.f(cap).ror(point(-r, y), point(r, y), 0.178, 0.178, 8);
            for i in [-1., 1.] {
                let x = i * r * 0.45;
                b.f(trim)
                    .ror(point(x - 0.09, y), point(x + 0.09, y), 0.215, 0.215, 8);
                b.f(trim)
                    .ror(point(x, y), point(x, y + 0.43), 0.079, 0.079, 8);
            }
            b.f(trim).ror(
                point(-r * 0.45, y + 0.43),
                point(r * 0.45, y + 0.43),
                0.079,
                0.079,
                8,
            );
        }
        Keel => {
            // The old ferry is now a dry crossing. Leave the keel and ribs
            // showing underneath, and the rowlock eyes on the gunwale.
            for k in -2..=2 {
                let x = k as f32 * r * 0.43;
                let bottom = vec3(x, -0.65, -s.half_width);
                b.f(trim)
                    .ror(point(x, 1.31), point(x, -0.19), 0.075, 0.12, 6);
                b.f(trim).ror(point(x, -0.19), bottom, 0.12, 0.092, 6);
                if k % 2 != 0 {
                    b.f(base).hjul(point(x, 1.49), 0.17, 0.051, 0.065, 8);
                }
            }
            if side > 0. {
                b.f(base)
                    .lada(vec3(0., -0.66, -s.half_width), r, 0.104, 0.132);
            }
        }
        Tide => {
            rail(0., 0.08, r, 0.14, cap);
            for i in 0..7 {
                let x = r * 0.63;
                rail(
                    x,
                    0.13 + i as f32 * 0.12,
                    if i % 3 == 0 { 0.29 } else { 0.16 },
                    0.03,
                    trim,
                );
            }
            b.f(base)
                .hjul(point(-r * 0.64, 0.55), 0.29, 0.085, 0.054, 12);
        }
        Relays => {
            for i in -1..=1 {
                let x = i as f32 * r * 0.60;
                let light = b.f(trim);
                if side > 0. || i != 0 {
                    light.mask(GLOD);
                } else {
                    light.f(base);
                }
                light.lada(point(x, 0.44), 0.24, 0.36, 0.056);
                if lod == 0 {
                    b.f(base)
                        .ror(point(x, 0.86), point(x, 2.7), 0.046, 0.046, 6);
                }
            }
        }
        Scales => {
            let beam = point(0., 0.68);
            for i in [-1., 1.] {
                let tip = point(i * r * 0.55, 0.64 + i * 0.14);
                let foot = tip - Vec3::Y * 0.93;
                b.f(trim).ror(beam, tip, 0.079, 0.064, 6);
                b.f(trim).ror(tip, foot, 0.024, 0.024, 5);
                b.f(trim).tapp(foot, (0.14, 0.07), (0.37, 0.15), 0.14);
            }
        }
        Brine => {
            for i in -4i32..=4 {
                let depth = 0.12 + ((i * i + 3 * i + 5) % 7) as f32 * 0.047;
                rail(
                    i as f32 * r * 0.21,
                    0.20 - depth * 0.5,
                    r * 0.095,
                    depth * 0.5,
                    trim,
                );
            }
            b.f(cap).ror(point(-r, 0.31), point(r, 0.31), 0.11, 0.11, 8);
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    use towns::{STOREY, all, spans::door};

    #[test]
    fn upper_doors_have_no_shop_fascia_or_wires_across_the_path() {
        let (mut spans, mut doors) = (0, 0);
        let mut totals = [0; 3];
        for h in all().iter().flat_map(|t| &t.buildings) {
            let Some(level) = (2..h.floors).find(|i| door(h, *i)) else {
                continue;
            };
            doors += 1;
            if span(h).is_some() {
                spans += 1;
                for (lod, total) in totals.iter_mut().enumerate() {
                    let mut b = B::ny();
                    draw(&mut b, h, lod as u8);
                    let mesh = &b.nat;
                    assert!(!mesh.tom());
                    assert!(mesh.n.iter().all(|n| n.is_normalized()));
                    assert!(mesh.p.iter().all(|p| p.is_finite() && p.y > 5.));
                    *total += mesh.p.len() / 3;
                }
            }
            // A strip as wide as the player in the outward facing elevation.
            // Include even thin hanging cables which a single eye ray can miss.
            let mut view = B::ny();
            modeller::towns::draw(&mut view, h, 0);
            let sill = level as f32 * STOREY;
            let lo = vec3(-0.4, sill + 0.19, h.hz - 0.35);
            let hi = vec3(0.4, sill + 1.77, h.hz + 1.1);
            for t in view.nat.p.chunks_exact(3) {
                let min = t[0].min(t[1]).min(t[2]);
                let max = t[0].max(t[1]).max(t[2]);
                assert!(
                    min.cmpgt(hi).any() || max.cmplt(lo).any(),
                    "blocked upper exit at {}: {t:?}",
                    h.seed
                );
            }
        }
        assert!(spans >= 11 && spans * 2 == doors);
        println!("{spans} crossings, {doors} upper doors, total triangles {totals:?}");
    }
}
