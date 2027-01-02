//! Weathered boulders. Frost splits a block along a few planes and rain wears
//! the edges between them, so the faces stay broad and no corner stays sharp.
use crate::bygg::{B, ROCK, rgb};
use karna::brus::{brus, hash, lerp, mjuk};
use karna::{Vec3, vec3};

/// `del` halves the triangles that many times, from 20 faces.
pub(super) fn boulder(b: &mut B, centre: Vec3, half: Vec3, seed: i32, del: u32, moss: bool) {
    let planes: [(Vec3, f32); 15] = std::array::from_fn(|i| {
        let y = 1. - 2. * (i as f32 + 0.5) / 15.;
        let a = i as f32 * 2.399963 + hash(seed, i as i32) * 1.4;
        let out = vec3(a.cos(), 0., a.sin()) * (1. - y * y).sqrt() + Vec3::Y * y;
        (out, 0.74 + 0.34 * hash(i as i32, seed + 7))
    });
    let worn = |p: Vec3| {
        // A high power keeps each plane flat. Lower it and the stone becomes a ball.
        let reach: f32 = planes.iter().map(|&(n, d)| (p.dot(n).max(0.) / d).powi(6)).sum();
        let dent = 0.05 * (p.x * 5.1 + p.y * 3.7 + seed as f32).sin() * (p.z * 4.3 - p.y * 2.9).cos();
        centre + p * half * (reach.powf(-1. / 6.) + dent)
    };
    let from = b.nat.p.len();
    b.mask(ROCK).sphere(del, &worn);
    if !moss { return; }
    let green = rgb(0x6f8a4c);
    for i in from..b.nat.p.len() {
        let (p, n) = (b.nat.p[i], b.nat.n[i]);
        let cover = mjuk(0.50, 0.86, n.y + 0.42 * (brus(p.x * 3.1 + 9., p.z * 3.1 + seed as f32) - 0.5)) * 0.75;
        for c in 0..3 { b.nat.f[i][c] = lerp(b.nat.f[i][c], green[c], cover); }
    }
}

#[test]
fn a_boulder_is_closed_worn_and_as_large_as_its_obstacle() {
    let near = super::objekt(karna::varld::Objekt::Sten, 1).round();
    let wide = near.p.iter().map(|p| p.x.hypot(p.z)).fold(0., f32::max);
    let high = near.p.iter().map(|p| p.y).fold(0., f32::max);
    assert!((0.9..1.5).contains(&wide) && (0.95..1.5).contains(&high), "{wide} {high}");
    // No two faces that share a corner may meet in a hard line on the large block.
    let mut corner = std::collections::HashMap::<[i32; 3], Vec3>::new();
    for t in near.p.chunks(3).zip(near.n.chunks(3)).take(1280) {
        for (p, n) in t.0.iter().zip(t.1) {
            let key = (*p * 500.).round().as_ivec3().to_array();
            assert!(corner.entry(key).or_insert(*n).dot(*n) > 0.99, "facet at {p}");
        }
    }
}
