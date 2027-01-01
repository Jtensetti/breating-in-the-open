//! Low communities in the outer world. Each patch has a dominant plant,
//! but its edge can cross a contour, follow a bank or meet a trodden road.
//! These are cosmetic companions, independent of the harvest and trunk rolls.
use super::{Kind, Plant, drift, roots};
use crate::{
    brus::{brus, hash},
    kemi::Mark,
    varld::{
        self, Bit, HALF_WORLD, LOCAL_HALF,
        expanse::{
            deep, reach,
            sky::{Exposure, Isle},
        },
        passages,
        woodland::Stand,
    },
};
use Kind::*;
use glam::{Vec2, Vec4, vec2, vec3};

#[derive(Clone, Copy)]
struct Patch {
    density: f32,
    mix: f32,
    chance: f32,
}

impl Patch {
    fn new(q: Vec2, chance: f32) -> Self {
        // The major bands turn with the strata. A finer interference field
        // breaks their edges, so a streak can span several streaming cells.
        let u = q.dot(vec2(0.8, 0.6));
        let v = q.dot(vec2(-0.6, 0.8));
        let mix = brus(u / 39. + 41., v / 18. - 64.);
        let density = 0.66 * brus((u + mix * 15.) / 28., v / 12.)
            + 0.34 * brus(q.x / 7. + 23., q.y / 8. - 27.);
        Self {
            density,
            mix,
            chance,
        }
    }

    fn fills(self, threshold: f32) -> bool {
        self.density > threshold + 0.29 * self.chance
    }

    fn western(self, q: Vec2, y: f32, m: Mark) -> Option<Kind> {
        if matches!(m, Mark::Sten | Mark::Grus | Mark::Sand) {
            // Salt spray leaves holes between mats on the Lantern Reef.
            return (y < 4.2 && self.fills(0.46)).then_some(Heather);
        }
        let row = q - reach::SIGHTS[19].1;
        if row.length_squared() < 175. * 175.
            && (row.dot(vec2(0.6, 0.8)) + 2.).rem_euclid(15.) < 4.5
        {
            // The sawn fruit rows still trap bird-sown bramble.
            return self.fills(0.18).then_some(Bramble);
        }
        if super::tillage::strip(q, varld::vag_avst(q), m).is_some() {
            return None;
        }
        let stand = super::stand(q, y, m)?;
        match stand {
            Stand::Jungle if self.fills(0.12) => {
                Some(if self.mix > 0.3 { Bracken } else { Willowherb })
            }
            Stand::Bog => {
                self.fills(0.16)
                    .then_some(if self.mix > 0.42 { CottonGrass } else { Sedge })
            }
            Stand::Clearing if self.fills(0.29) => {
                Some(if self.mix > 0.60 { Willowherb } else { Heather })
            }
            _ if self.fills(0.28) && varld::vag_avst(q) < 11. => {
                Some(if self.mix > 0.47 { Bramble } else { Willowherb })
            }
            Stand::Broadleaf | Stand::Mixed if self.fills(0.22) => {
                // Skidding logs opens strips of light through Larkwood.
                let skid = q.distance_squared(reach::SIGHTS[11].1) < 420. * 420.;
                let light = if skid { 0.32 } else { 0.51 };
                Some(if self.mix > light { Bluebell } else { Bracken })
            }
            Stand::Conifer if self.fills(0.34) => {
                Some(if self.mix < 0.7 { Bracken } else { Heather })
            }
            _ => None,
        }
    }

    fn pad(self, q: Vec2, y: f32, s: reach::waters::Sample, climate: Vec4) -> Option<(f32, Kind)> {
        // A pad floats only on an inland, slow-moving surface. Check
        // the four edges too so a pad never bridges a dry bar or falls.
        if s.level < 0.65
            || !(0.14..1.35).contains(&(s.level - y))
            || s.current.length_squared() > 0.012
            || climate.x > 0.42
            || climate.z > 0.42
            || !self.fills(if s.marsh { 0.28 } else { 0.38 })
        {
            return None;
        }
        for side in [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y] {
            let p = q + side * 0.68;
            let neighbor = reach::contact(p)?;
            if neighbor.hot
                || neighbor.lava
                || neighbor.glacier
                || neighbor.cascade > 0.
                || (neighbor.level - s.level).abs() > 0.015
                || varld::surface_floor(p.x, p.y) >= neighbor.level
            {
                return None;
            }
        }
        let blossom = if climate.y > 0.46 { 0.54 } else { 0.85 };
        Some((s.level, if self.chance > blossom { Lotus } else { Lily }))
    }

    fn bank(self, above: f32, s: reach::waters::Sample, climate: Vec4) -> Option<Kind> {
        if above < 0.08 {
            return None;
        }
        if climate.x > 0.48 {
            self.fills(0.35)
                .then_some(if self.mix > 0.33 { Iceflower } else { Heather })
        } else if s.marsh {
            Some(if above < 0.24 || self.mix < 0.35 {
                Sedge
            } else {
                CottonGrass
            })
        } else if above < 0.65 && s.level > 0.45 {
            self.fills(0.15).then_some(Sedge)
        } else if climate.y > 0.44 {
            // Moisture reaches the shoulder of an oasis. Beyond this
            // narrow band only scattered rosettes weather a salt wind.
            self.fills(0.29).then_some(Agave)
        } else if climate.z > 0.45 {
            self.fills(0.4).then_some(Willowherb)
        } else {
            self.fills(0.29)
                .then_some(if self.mix > 0.56 { Willowherb } else { Bracken })
        }
    }

    fn surface(self, q: Vec2) -> Option<(f32, Kind)> {
        if !self.fills(0.14) {
            return None;
        }
        let water = reach::contact(q);
        if water.is_some_and(|s| s.hot || s.lava || s.glacier || s.cascade > 0.) {
            return None;
        }
        if super::reach::open(q) {
            return None;
        }
        let base = (q * 0.5).floor() * 2.;
        let corners = [
            base,
            base + Vec2::X * 2.,
            base + Vec2::Y * 2.,
            base + Vec2::splat(2.),
        ]
        .map(reach::height);
        let uv = (q - base) * 0.5;
        let y = Bit::triangle(corners, uv.x, uv.y);
        let climate = reach::climate(q);
        if let Some(s) = water
            && y < s.level
        {
            return self.pad(q, y, s, climate);
        }
        let ny = Bit::normal_y(corners);
        if !(0.32..=117.).contains(&y) || ny < 0.87 {
            return None;
        }
        let m = reach::ground(base + Vec2::ONE, Bit::triangle(corners, 0.5, 0.5), ny).material;
        if matches!(m, Mark::Mineral | Mark::Vatten | Mark::Lava) {
            return None;
        }
        let kind = if let Some(s) = water.filter(|w| w.lip < if w.marsh { 24. } else { 12. }) {
            self.bank(y - s.level, s, climate)?
        } else if m == Mark::Sno || climate.x > 0.51 {
            if !self.fills(0.47) || y > 86. {
                return None;
            }
            if self.mix > 0.44 { Iceflower } else { Heather }
        } else if climate.y > 0.45 {
            if m != Mark::Sand || y < 1.6 || !self.fills(0.65) {
                return None;
            }
            Agave
        } else if climate.z > 0.45 || m == Mark::Aska {
            // Bare clinker and steam vents stay clear. Pioneer flowers
            // first take hold in the sheltered ash below their shoulders.
            if m != Mark::Aska || !self.fills(0.45) {
                return None;
            }
            if self.mix < 0.66 {
                SulphurBloom
            } else {
                Willowherb
            }
        } else {
            self.western(q, y, m)?
        };
        Some((y, kind))
    }

    fn cave(self, q: Vec2) -> Option<(f32, Kind)> {
        let water = deep::waters::sample(q);
        if water.is_some_and(|s| s.hot || s.lava) || (water.is_none() && !self.fills(0.28)) {
            return None;
        }
        let hall = deep::SIGHTS
            .iter()
            .position(|&(_, p)| p.distance_squared(q) < 850. * 850.);
        if roots::swept(q, hall) || deep::packed(q) {
            return None;
        }
        let (y, ny, m) = roots::bed(q);
        if ny < 0.82
            || water.is_some_and(|s| y < s.level + 0.18)
            || passages::sheltered(vec3(q.x, y, q.y))
        {
            return None;
        }
        let kind = match m {
            // Hard salts and conductive seams have a different silhouette
            // from spore beds. Dry salt far from a seep remains barren.
            Mark::Mineral => CrystalFan,
            Mark::Sand | Mark::Grus if water.is_some() && self.fills(0.38) => CrystalFan,
            Mark::Torv | Mark::Moss | Mark::Lera | Mark::Jord
                if self.fills(if matches!(hall, Some(7 | 11)) {
                    0.21
                } else {
                    0.41
                }) =>
            {
                GlowFern
            }
            _ => return None,
        };
        Some((y, kind))
    }

    fn island(self, p: Vec2, o: Isle, frame: &drift::Shelter) -> Option<(f32, Kind)> {
        let q = p - o.centre;
        if q.length_squared() >= o.radius * o.radius || !self.fills(0.23) || frame.trail(q) < 1.9 {
            return None;
        }
        let (y, n) = o.deck(q)?;
        if n.y < 0.87 || o.run().is_some_and(|r| r.ice(q)) {
            return None;
        }
        let crust = o.crust(vec3(q.x, y - o.base, q.y), n, frame.landing.as_ref());
        if crust.wear > 0.02 || varld::expanse::sky::water(vec3(p.x, y, p.y)).is_some() {
            return None;
        }
        let kind = match crust.ground {
            Mark::Torv => CottonGrass,
            Mark::Lera => Sedge,
            Mark::Ljung => Heather,
            Mark::Sno if self.fills(0.32) => Iceflower,
            Mark::Sand if self.fills(0.44) => Agave,
            Mark::Aska if self.fills(0.41) => SulphurBloom,
            Mark::Gras | Mark::Moss | Mark::Jord if o.exposure == Exposure::Damp => {
                if self.mix > 0.6 { Bluebell } else { Bracken }
            }
            _ => return None,
        };
        Some((y, kind))
    }
}

// One or two roots per 4 m seed square. The same world-addressed pattern
// reassembles across negative seams regardless of worker order. Surface
// and sky have separate seeds and share a maximum of 192 roots per cell.
fn sow(
    lo: Vec2,
    size: f32,
    salt: i32,
    pairs: bool,
    site: impl Fn(Patch, Vec2) -> Option<(f32, Kind)>,
    emit: &mut impl FnMut(Plant),
) {
    let hi = lo + Vec2::splat(size);
    let first = (lo / 4.).floor().as_ivec2();
    let end = (hi / 4.).ceil().as_ivec2();
    for z in first.y..end.y {
        for x in first.x..end.x {
            let seed = |d: i32| hash((x ^ salt) + 8191 * d, z - 1327 * d);
            let centre =
                vec2(x as f32, z as f32) * 4. + Vec2::splat(1.) + vec2(seed(0), seed(1)) * 2.;
            for i in 0..=i32::from(pairs) {
                let q = if i == 0 {
                    centre
                } else {
                    centre + Vec2::from_angle(seed(2) * std::f32::consts::TAU) * 0.91
                };
                if q.cmplt(lo).any()
                    || q.cmpge(hi).any()
                    || q.abs().max_element() <= LOCAL_HALF
                    || q.abs().max_element() >= HALF_WORLD - 500.
                {
                    continue;
                }
                let patch = Patch::new(q, seed(3 + i));
                let Some((y, kind)) = site(patch, q) else {
                    continue;
                };
                let radius = match kind {
                    Agave => 0.64,
                    Lily | Lotus => 0.78,
                    _ => 1.,
                };
                if i == 1 && kind == Agave {
                    continue;
                }
                emit(Plant {
                    pos: vec3(q.x, y, q.y),
                    kind,
                    yaw: seed(5 + i) * std::f32::consts::TAU,
                    scale: radius * (0.68 + 0.49 * seed(7 + i)),
                });
            }
        }
    }
}

pub(super) fn scatter(below: bool, lo: Vec2, size: f32, emit: &mut impl FnMut(Plant)) {
    if below {
        sow(lo, size, 17119, true, Patch::cave, emit);
    } else {
        sow(lo, size, 3491, true, Patch::surface, emit);
        drift::islands(lo, size, |o| {
            let shelter = drift::Shelter::new(o);
            sow(
                lo,
                size,
                9307,
                false,
                |patch, p| patch.island(p, o, &shelter),
                emit,
            );
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{BIT, expanse::sky};
    use glam::Vec3Swizzles;
    use std::collections::{BTreeMap, HashSet};

    fn survey(below: bool, at: Vec2, radius: i32, mut inspect: impl FnMut(Plant)) {
        let c = (at / BIT).floor().as_ivec2();
        let mut occupied = HashSet::new();
        for x in c.x - radius..=c.x + radius {
            for z in c.y - radius..=c.y + radius {
                let lo = vec2(x as f32, z as f32) * BIT;
                let mut n = 0;
                super::super::accents(below, x, z, |plant| {
                    n += 1;
                    let p = plant.pos.xz();
                    let y = plant.pos.y;
                    assert!(plant.pos.is_finite() && plant.yaw.is_finite() && plant.scale > 0.);
                    assert!(plant.obstacle().is_none());
                    assert!(p.cmpge(lo).all() && p.cmplt(lo + Vec2::splat(BIT)).all());
                    assert!(occupied.insert((p.x.to_bits(), p.y.to_bits(), y > 150.)));
                    if below {
                        assert!(matches!(plant.kind, CrystalFan | GlowFern));
                        assert!((y - varld::under_floor(p.x, p.y)).abs() < 0.001);
                        assert!(!deep::packed(p) && !passages::sheltered(plant.pos));
                        assert!(
                            !deep::waters::sample(p)
                                .is_some_and(|s| s.hot || s.lava || y < s.level)
                        );
                    } else if y > 150. {
                        assert!((sky::support(plant.pos).unwrap().0 - y).abs() < 0.001);
                        assert!(sky::water(plant.pos).is_none() && !sky::glacier(plant.pos));
                    } else {
                        let ground = varld::surface_floor(p.x, p.y);
                        let water = reach::contact(p);
                        assert!(
                            !water.is_some_and(|s| s.hot || s.lava || s.glacier || s.cascade > 0.)
                        );
                        assert!(!super::super::reach::open(p));
                        if matches!(plant.kind, Lily | Lotus) {
                            let s = water.unwrap();
                            assert!(
                                s.level == y
                                    && s.level > ground
                                    && s.current.length_squared() <= 0.012
                            );
                        } else {
                            assert!((ground - y).abs() < 0.001, "{plant:?} {ground}");
                            assert!(!water.is_some_and(|s| s.level > y));
                        }
                    }
                    inspect(plant);
                });
                assert!(n <= if below { 128 } else { 192 });
            }
        }
    }

    #[test]
    fn outer_landings_and_inland_water_support_different_communities() {
        let mut total = BTreeMap::new();
        let mut drift = BTreeMap::new();
        for (i, &(name, at)) in reach::SIGHTS.iter().enumerate() {
            let mut land = BTreeMap::new();
            let run = &reach::waters::runs()[i];
            for centre in [at, run.at(0.45), run.to] {
                survey(false, centre, 1, |plant| {
                    if plant.pos.y > 150. {
                        *drift.entry(plant.kind).or_insert(0) += 1;
                    } else {
                        *land.entry(plant.kind).or_insert(0) += 1;
                        *total.entry(plant.kind).or_insert(0) += 1;
                    }
                });
            }
            let has = |kind| land.contains_key(&kind);
            match i % 4 {
                0 => assert!(
                    has(Iceflower) && has(Heather) && !has(Agave),
                    "{name} {land:?}"
                ),
                1 => assert!(has(Agave) && has(Sedge) && !has(Bracken), "{name} {land:?}"),
                2 => assert!(has(SulphurBloom) && !has(Lotus), "{name} {land:?}"),
                _ => assert!(
                    has(Bluebell) && has(Bracken) && !has(Iceflower),
                    "{name} {land:?}"
                ),
            }
            if i == 9 {
                assert!(has(Lotus), "Copper Basin");
            }
            if i == 15 {
                assert!(has(CottonGrass) && has(Lily), "Wispwater Fen");
            }
            if i == 19 {
                assert!(has(Bramble), "The Last Orchard");
            }
        }
        for kind in [
            Bluebell,
            Bracken,
            Sedge,
            Agave,
            Heather,
            CottonGrass,
            Iceflower,
            SulphurBloom,
        ] {
            assert!(drift.contains_key(&kind), "sky {drift:?}");
        }
        for kind in [
            Willowherb,
            Bluebell,
            Bracken,
            Bramble,
            Sedge,
            Lily,
            Lotus,
            Agave,
            Heather,
            CottonGrass,
            Iceflower,
            SulphurBloom,
        ] {
            assert!(total.contains_key(&kind), "{kind:?}");
        }
    }

    #[test]
    fn colonies_follow_the_bed_outside_the_swept_galleries() {
        let mut total = BTreeMap::new();
        for at in deep::SIGHTS.iter().map(|&(_, at)| at).chain(
            deep::waters::courses()
                .iter()
                .step_by(9)
                .map(|r| r.at(0.85)),
        ) {
            survey(true, at, 1, |plant| {
                *total.entry(plant.kind).or_insert(0) += 1;
            });
        }
        assert!(total.contains_key(&GlowFern) && total.contains_key(&CrystalFan));
    }

    #[test]
    fn reassembling_split_patches_keeps_each_root_once() {
        for below in [false, true] {
            let mut roots = 0;
            for &(_, at) in &reach::SIGHTS[8..] {
                let lo = at - vec2(48.5, 37.25);
                let mut whole = vec![];
                scatter(below, lo, BIT, &mut |p| whole.push(p));
                roots += whole.len();
                let mut split = vec![];
                for offset in [Vec2::ONE, Vec2::Y, Vec2::X, Vec2::ZERO] {
                    scatter(below, lo + offset * BIT * 0.5, BIT * 0.5, &mut |p| {
                        split.push(p)
                    });
                }
                let key = |p: &Plant| (p.kind, p.pos.x.to_bits(), p.pos.z.to_bits());
                whole.sort_by_key(key);
                split.sort_by_key(key);
                assert_eq!(whole, split);
            }
            assert!(roots > 0);
        }
    }
}
