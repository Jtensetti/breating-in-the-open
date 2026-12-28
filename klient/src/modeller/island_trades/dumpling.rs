//! Kitto keeps the burst parcel on a low plate. The two higher parcels
//! have pinched necks left open for the climb from Old Kettle.
use super::*;

const BENCH: f32 = 0.84;
const BUNS: [Vec3; 2] = [vec3(-0.67, 1.29, -0.15), vec3(-0.24, 1.29, 0.05)];

fn vented(b: &mut B, foot: Vec3) {
    // Five pinches fold the shoulder in towards a round, hollow throat.
    // The last course turns down the inside. There is no disc over the hole.
    for i in 0..10 {
        let rib = |k: usize| {
            let pleat = (k % 2) as f32;
            let at = |r, y| around(foot + Vec3::Y * y, r, k, 10);
            [
                at(0.116, 0.),
                at(0.190, 0.108),
                at(0.174 - pleat * 0.049, 0.225 + pleat * 0.021),
                at(0.069 - pleat * 0.018, 0.350 - pleat * 0.012),
                at(0.033, 0.330),
                at(0.047, 0.245),
            ]
        };
        let (a, c) = (rib(i), rib(i + 1));
        for (k, colour) in [
            SAND,
            CREAM,
            if i % 2 == 0 { 0xfff0cf } else { SAND },
            CREAM,
            0x834326,
        ]
        .into_iter()
        .enumerate()
        {
            b.f(colour).fyr(a[k], c[k], c[k + 1], a[k + 1]);
        }
    }
}

fn burst(b: &mut B, plate: Vec3) {
    b.f(PATINA);
    lathe(
        b,
        plate,
        10,
        &[(0.26, 0.), (0.36, 0.074), (0.33, 0.082), (0.25, 0.035)],
    );
    let foot = plate + Vec3::Y * 0.035;
    pool(b, foot, 0.25, 10);

    // Tear two pleats apart on the side facing the path. The lower fold
    // stays intact and holds the red filling and its spilt berries.
    b.f(SAND);
    lathe(b, foot, 10, &[(0.169, 0.), (0.249, 0.087)]);
    for k in 1..9 {
        let rib = |i| {
            let edge = i == 1 || i == 9;
            [
                around(foot + Vec3::Y * 0.087, 0.249, i, 10),
                around(
                    foot + Vec3::Y * if edge { 0.146 } else { 0.214 },
                    if edge { 0.285 } else { 0.225 },
                    i,
                    10,
                ),
                around(
                    foot + Vec3::Y * if edge { 0.205 } else { 0.329 },
                    if edge { 0.189 } else { 0.109 },
                    i,
                    10,
                ),
            ]
        };
        let (a, c) = (rib(k), rib(k + 1));
        for i in 0..2 {
            b.f(if k % 2 == 0 { CREAM } else { 0xffe6be })
                .duk(a[i], c[i], c[i + 1], a[i + 1]);
        }
    }
    b.f(0xa32d45).klot(
        foot + vec3(0., 0.141, 0.038),
        vec3(0.196, 0.172, 0.188),
        0,
        0.,
    );
    for (x, y, z) in [(0.064, 0.131, 0.211), (-0.052, 0.099, 0.263)] {
        b.f(0xed5951)
            .klot(foot + vec3(x, y, z), vec3(0.063, 0.057, 0.063), 0, 0.03);
    }
}

pub(super) fn build(b: &mut B, accent: u32) {
    b.f(OAK);
    for x in [-0.81, 0.81] {
        for z in [-0.32, 0.32] {
            post(b, x, z, 0.073, BENCH - 0.09);
        }
        b.lada(vec3(x, 0.31, 0.), 0.04, 0.05, 0.34);
    }
    b.f(DARK).lada(vec3(0., 0.31, 0.), 0.82, 0.044, 0.035);
    b.f(OAK)
        .lada(vec3(0., BENCH - 0.05, 0.), 1.005, 0.05, 0.555);
    // The runner hangs over the edge with a split tail.
    let hem = |x, y| vec3(x, y, 0.555 + (BENCH - y) * 0.064);
    for (a, c) in [(0.184, 0.473), (0.483, 0.772)] {
        b.f(accent)
            .mask(CANVAS)
            .duk(hem(a, BENCH), hem(c, BENCH), hem(c, 0.46), hem(a, 0.46));
        b.f(CREAM)
            .mask(CANVAS)
            .duk(hem(a, 0.46), hem(c, 0.46), hem(c, 0.414), hem(a, 0.414));
    }

    // Three stacking splint baskets. Bind the rims with differently dyed reed.
    let base = vec3(-0.46, BENCH, -0.05);
    for (i, band) in [DARK, accent, OAK].into_iter().enumerate() {
        let p = base + Vec3::Y * (0.17 * i as f32);
        b.f(if i == 1 { OCHRE } else { PINE });
        lathe(b, p, 12, &[(0.456, 0.), (0.473, 0.136)]);
        b.f(band);
        lathe(b, p, 12, &[(0.473, 0.136), (0.456, 0.17)]);
    }
    b.f(SAND);
    lathe(b, base, 12, &[(0.456, 0.51), (0.427, 0.51), (0.421, 0.45)]);
    b.f(LEAF[0]);
    pool(b, base + Vec3::Y * 0.45, 0.421, 12);
    for foot in BUNS {
        vented(b, foot);
    }

    // A round lid stands in two slots behind the plate, handle outward.
    let centre = vec3(0.48, BENCH + 0.38, -0.337);
    for x in [0.295, 0.665] {
        for z in [-0.433, -0.268] {
            b.f(DARK)
                .lada(vec3(x, BENCH + 0.075, z), 0.032, 0.075, 0.034);
        }
    }
    b.med(M4::flytt(centre).mul(&M4::rx(PI * 0.5)), |b| {
        b.f(accent);
        lathe(
            b,
            Vec3::ZERO,
            12,
            &[(0.38, -0.064), (0.38, 0.034), (0.33, 0.045)],
        );
        b.f(PINE);
        lathe(b, Vec3::ZERO, 12, &[(0.33, 0.045), (0.093, 0.130)]);
        b.f(OAK);
        pool(b, Vec3::Y * 0.130, 0.093, 12);
        metal(b, BRASS).kon(Vec3::Y * 0.126, 0.044, 0.07, 0.086, 6);
        for k in 0..12 {
            b.f(OCHRE).tri(
                vec3(0., -0.064, 0.),
                around(vec3(0., -0.064, 0.), 0.38, k + 1, 12),
                around(vec3(0., -0.064, 0.), 0.38, k, 12),
            );
        }
    });
    burst(b, vec3(0.48, BENCH, 0.152));
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn both_crowns_leave_a_clear_vent_to_the_green_liner() {
        let mut b = B::ny();
        build(&mut b, 0xe6a440);
        let mesh = &b.nat;
        assert!(mesh.p.len() <= 900 * 3, "{} triangles", mesh.p.len() / 3);
        assert!(mesh.p.iter().all(|p| p.x.abs() <= 1.08
            && p.z.abs() <= 0.68
            && (FOOT - 0.0001..=1.6401).contains(&p.y)));
        assert!(mesh.n.iter().all(|n| n.is_normalized()));
        let high = mesh.p.iter().map(|p| p.y).fold(0., f32::max);
        assert!((high - Scene::Bake.height()).abs() < 0.0001);
        for foot in BUNS {
            // Trace vertical lines down through the actual submitted triangles.
            let top = |p: Vec3| {
                mesh.p
                    .chunks_exact(3)
                    .filter_map(|t| {
                        let (u, v) = (t[1] - t[0], t[2] - t[0]);
                        let cross = u.cross(v).y;
                        if cross.abs() < 1e-8 {
                            return None;
                        }
                        let a = (p - t[0]).cross(v).y / cross;
                        let c = u.cross(p - t[0]).y / cross;
                        (a >= -1e-5 && c >= -1e-5 && a + c <= 1.00001)
                            .then_some((t[0] + u * a + v * c).y)
                    })
                    .fold(f32::NEG_INFINITY, f32::max)
            };
            for k in 0..10 {
                assert!((top(around(foot, 0.024, k, 10)) - foot.y).abs() < 0.0001);
                assert!(top(around(foot, 0.044, k, 10)) > foot.y + 0.325);
            }
        }
    }
}
