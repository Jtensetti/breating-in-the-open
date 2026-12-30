//! The 2.3 shoreline retest. Deliberately sample between cell centres so
//! a change to the bed or current cannot silently move the contact line.
use karna::{
    Vec2,
    kemi::Mark,
    varld::{Varld, inkwell, rivers},
    vec2,
};

#[test]
fn the_water_tag_meets_the_collision_surface_at_both_sides_of_the_bank() {
    let world = Varld::ny();
    let mut counts = [0usize; 3];
    let mut check = |area: usize, p: Vec2, level: f32| {
        let below = area == 1;
        let floor = world.hojd(p.x, p.y, below);
        let tag = world.mark(p.x, p.y, below);
        assert_eq!(
            tag == Mark::Vatten,
            floor < level,
            "{tag:?} at {p:?}, bed {floor}, water {level}"
        );
        counts[area] += 1;
    };

    for river in rivers::all() {
        for pair in river.nodes.windows(2) {
            let d = pair[1] - pair[0];
            let across = vec2(d.x, d.z).normalize().perp();
            for j in 0..15 {
                let q = pair[0] + d * (j as f32 / 15.);
                for i in -10..=10 {
                    let p = vec2(q.x, q.z) + across * 2. * i as f32;
                    if let Some(s) = rivers::sample(p) {
                        check(0, p, s.level);
                    }
                }
            }
        }
    }

    for i in -110..110 {
        for j in -110..110 {
            let offset = vec2(i as f32, j as f32) * 0.5;
            let mine = inkwell::position(51. + offset.x, offset.y);
            if let Some(level) = inkwell::plane(mine) {
                check(1, mine, level);
            }
            check(2, vec2(-354999., 22501.) + offset, 0.);
        }
    }
    println!("river, mine and coastal probes {counts:?}");
    assert!(counts[0] >= 49002 && counts[1] >= 21108 && counts[2] == 48400);
}
