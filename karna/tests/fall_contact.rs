//! Compare the actual player contact with the two rendered water triangles.
//! A centreline can be wet all the way while both banks disagree by 75 cm.
use karna::{
    Vec2,
    instans::Rum,
    kemi::Mark,
    kropp::Omgivning,
    varld::{
        Varld,
        expanse::reach::{SIGHTS, waters},
        thermal,
    },
    vec3,
};

fn visible(q: Vec2) -> f32 {
    let a = (q * 0.5).floor() * 2.;
    let d = (q - a) * 0.5;
    let [nw, ne, sw, se] = [a, a + Vec2::X * 2., a + Vec2::Y * 2., a + Vec2::splat(2.)].map(|v| {
        waters::sample(v)
            .filter(|s| !s.lava)
            .map_or(0., |s| s.level)
    });
    if d.x + d.y < 1. {
        nw + (ne - nw) * d.x + (sw - nw) * d.y
    } else {
        se + (sw - se) * (1. - d.x) + (ne - se) * (1. - d.y)
    }
}

#[test]
fn both_sides_of_the_lip_agree_on_wading_and_bottle_contact() {
    let v = Varld::ny();
    let env = Omgivning {
        varld: &v,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut wet = 0;
    let mut dry = 0;
    for (i, &(name, _)) in SIGHTS.iter().enumerate() {
        let run = waters::runs()[i];
        let axis = (run.to - run.from).normalize().perp();
        for t in [0., 0.35, 0.538, 0.54, 0.542, 0.81, 1.] {
            let at = run.at(t);
            for j in -88..=88 {
                let p = at + axis * (j as f32 * 0.25);
                let Some(raw) = waters::sample(p) else {
                    continue;
                };
                let water = visible(p);
                let pos = vec3(p.x, water, p.y);
                let floor = v.hojd(p.x, p.y, false);
                assert_eq!(env.vatten(pos), water, "{name} at {p:?}");
                assert_eq!(
                    v.mark(p.x, p.y, false) == Mark::Vatten,
                    floor < water,
                    "{name} at {p:?}"
                );
                assert_eq!(thermal(pos) == Some(Mark::Vatten), raw.hot && floor < water);
                if floor < water { wet += 1 } else { dry += 1 }
            }
        }
        v.retain_ground(|_, _| false);
    }
    assert!(dry > 100 && wet > 100);
    eprintln!("{wet} wet, {dry} dry on the surveyed banks");
}
