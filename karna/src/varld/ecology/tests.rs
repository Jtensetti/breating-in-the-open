use super::Kind::*;
use super::*;
use crate::{
    instans::Rum,
    kropp::Omgivning,
    varld::{
        self,
        expanse::{prospect, reach},
        woodland::Stand,
    },
};
use glam::Vec3Swizzles;
use std::collections::{BTreeMap, HashSet};

fn patch(at: Vec2, radius: i32, mut add: impl FnMut(Plant)) {
    let c = (at / BIT).floor().as_ivec2();
    for x in c.x - radius..=c.x + radius {
        for z in c.y - radius..=c.y + radius {
            let lo = vec2(x as f32, z as f32) * BIT;
            super::reach::scatter(lo, BIT, true, &mut |p| {
                let d = p.pos.xz() - lo;
                assert!(d.min_element() >= 0. && d.max_element() < BIT);
                add(p);
            });
        }
    }
}

#[test]
fn the_twenty_landfalls_share_a_bed_but_not_a_forest() {
    let mut total = BTreeMap::new();
    let mut habitats = [0; 6];
    for (i, &(name, centre)) in reach::SIGHTS.iter().enumerate() {
        let axis = prospect::bearing(i);
        let mut occupied = HashSet::new();
        let mut count = BTreeMap::new();
        patch(centre, 5, |plant| {
            let p = plant.pos.xz();
            let q = p - centre;
            assert!(occupied.insert((p.x.to_bits(), p.y.to_bits())));
            assert!((plant.pos.y - varld::surface_floor(p.x, p.y)).abs() < 0.001);
            assert!(varld::vag_avst(p) >= 6.5 && q.length() >= 22.);
            assert!(q.dot(axis) <= 0. || q.dot(axis.perp()).abs() >= 5. + q.dot(axis) * 0.095);
            assert!(
                !reach::contact(p)
                    .is_some_and(|s| s.hot || s.lava || s.glacier || s.level >= plant.pos.y)
            );
            let (y, m, _) = super::reach::root(p).unwrap();
            if let Some(g) = super::stand(p, y, m) {
                habitats[g as usize] += 1;
            }
            *count.entry(plant.kind).or_insert(0) += 1;
            *total.entry(plant.kind).or_insert(0) += 1;
        });
        eprintln!("{name} {count:?}");
        assert!(!count.is_empty(), "{name}");
        let n = |kind| count.get(&kind).copied().unwrap_or_default();
        match i % 4 {
            0 => assert_eq!(n(Palm), 0),
            1 => assert_eq!(n(Oak) + n(Fir) + n(Birch), 0),
            2 => assert_eq!(n(Oak) + n(Palm), 0),
            _ => assert!(n(Fern) + n(Rush) + n(Reed) + n(Heath) > 0),
        }
        if i == 19 {
            assert!(n(Stump) > 8 && n(Birch) > 8);
        }
    }
    eprintln!("plants={total:?}, stands={habitats:?}");
    for g in [
        Stand::Broadleaf,
        Stand::Mixed,
        Stand::Clearing,
        Stand::Conifer,
        Stand::Skerry,
        Stand::Bog,
    ] {
        assert!(habitats[g as usize] > 0, "{g:?}");
    }
    for k in [
        Alder, Oak, Birch, Pine, Fir, Fern, Heath, Litter, Needle, Moss, Stump, Snag, Log, Rush,
        Thistle,
    ] {
        assert!(total.contains_key(&k), "{k:?}");
    }
}

#[test]
fn fresh_water_draws_palms_and_reeds_to_the_dry_basin() {
    let mut palms = 0;
    let mut reeds = 0;
    for run in reach::waters::runs()
        .iter()
        .filter(|r| reach::climate(r.from).y > 0.80)
        .take(32)
    {
        patch(run.at(0.42), 1, |plant| {
            if plant.kind == Palm {
                palms += 1;
                let s = reach::contact(plant.pos.xz()).unwrap();
                assert!((3.0..12.).contains(&s.lip) && plant.pos.y > s.level && !s.hot && !s.lava);
            }
            if plant.kind == Reed {
                reeds += 1;
            }
        });
    }
    eprintln!("palms={palms} reeds={reeds}");
    assert!(palms > 0 && reeds > 0);
}

#[test]
fn fallen_timber_stops_the_body_along_its_rendered_axis() {
    let mut candidates = vec![];
    // Raw woodland samples include trees felled to clear the new lanes.
    // Query the rendered cells and check every surviving log in the patch.
    let at = (reach::SIGHTS[11].1 / BIT).floor().as_ivec2();
    for x in at.x - 4..=at.x + 4 {
        for z in at.y - 4..=at.y + 4 {
            scatter_view(false, x, z, true, |p| {
                if p.kind == Log && p.pos.y < 150. {
                    assert!(!varld::towns::reserved(p.pos, p.scale * 2.6));
                    candidates.push(p);
                }
            });
        }
    }
    let world = varld::Varld::ny();
    let env = Omgivning {
        varld: &world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    assert!(candidates.len() >= 6);
    let mut hit = vec![];
    for p in candidates {
        let axis = Vec2::from_angle(-p.yaw);
        for x in [-2.2, 0., 2.2] {
            let q = p.pos.xz() + axis * x * p.scale;
            env.hinder(Vec3::new(q.x, p.pos.y, q.y), 0.4, &mut hit);
            let log = hit
                .iter()
                .find(|h| h.x == p.pos.x && h.z == p.pos.z)
                .unwrap();
            assert!(log.avst(q.x, q.y).0 < 0.);
            let clear = q + axis.perp() * 1.1;
            assert!(log.avst(clear.x, clear.y).0 > 0.44);
        }
    }
}
