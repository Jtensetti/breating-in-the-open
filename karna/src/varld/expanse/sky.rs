//! The wind trains of the High Drift. Index outlines, never meshes or actors.
//! The same top triangles drive the rendered silhouette, footing and normals.
mod landing;
mod weather;
mod waters;
pub use waters::{Run, glacier, water};
use super::reach;
use crate::brus::{hash, mjuk};
use crate::varld::{HALF_WORLD, Hinder, LOCAL_HALF};
use glam::{Vec2, Vec3, vec2, vec3};
use landing::ARRIVAL;
pub use landing::{Exposure, Landing};
use std::collections::HashMap;
use std::f32::consts::TAU;
use std::sync::OnceLock;
pub use weather::{Crust, footing};

pub const SIDES: usize = 48;
pub const STEPS: usize = 20;
const SECTOR: f32 = 2048.;
pub const SIGHTS: &[&str] = &[
    "The Wick Above",
    "The Diver's Perch",
    "Ovenbird Roost",
    "The Keel in the Clouds",
    "The White Pennant",
    "The Spinnaker",
    "Coalwing",
    "The Lamplighter",
    "The Sounding Board",
    "The Tarnished Cup",
    "The Ash Crown",
    "Sky Larch",
    "The Winter Loft",
    "Saltglass",
    "A Cinder Adrift",
    "The Wick Basket",
    "The Bellows",
    "Last Light",
    "The Sickle",
    "Apple Pip",
];

#[derive(Clone, Copy, Debug)]
pub struct Isle {
    pub centre: Vec2,
    pub base: f32,
    pub radius: f32,
    pub exposure: Exposure,
    phase: f32,
    // Direction from the centre towards the incoming satellite.
    wind: Vec2,
    kind: Profile,
    bend: f32,
    shoulder: f32,
    rise: f32,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Profile {
    Needle,
    Table,
    Caldera,
    Fork,
    Scarp,
    Comb,
    Hook,
    Saddle,
}
use Profile::*;

// Pin the large silhouettes to the terrain below their anchorage.
const ANCHORS: [Profile; 20] = [
    Needle, Table, Caldera, Fork, Scarp, Hook, Comb, Saddle, Comb, Table, Caldera, Hook, Scarp,
    Saddle, Fork, Needle, Table, Hook, Needle, Saddle,
];

impl Isle {
    pub fn outline(self, j: usize) -> Vec2 {
        let a = TAU * (j % SIDES) as f32 / SIDES as f32;
        let t = a - self.phase;
        // The large, low-frequency cuts describe the island from a distance.
        // Leave the inner half intact on every bearing for the lower traverse.
        let lobe = match self.kind {
            Needle => 0.81 + 0.15 * (2. * t - 0.42).cos() + 0.065 * t.cos(),
            Table => 0.90 - 0.082 * (4. * t + 0.5).cos(),
            Caldera => 0.87 + 0.085 * (3. * t).sin() - 0.13 * mjuk(0.7, 1., t.sin()),
            Fork => 0.81 + 0.14 * (3. * t + 0.8).cos() - 0.034 * (5. * t).sin(),
            Scarp => 0.79 + 0.16 * (2. * t).cos() + 0.055 * (4. * t).sin(),
            Comb => 0.82 + 0.11 * (2. * t).cos() - 0.083 * (6. * t + 0.3).sin(),
            Hook => 0.89 + 0.083 * t.sin() - 0.34 * mjuk(0.55, 0.98, (t + 1.3).cos()),
            Saddle => 0.78 + 0.18 * (2. * t).cos() - 0.045 * (3. * t).sin(),
        };
        let scallops =
            0.04 * (5. * t + self.bend * 7.).sin() + 0.021 * (9. * t + self.shoulder * 8.).cos();
        Vec2::from_angle(a) * self.radius * (lobe + scallops).clamp(0.56, 1.)
    }

    fn relief(self, q: Vec2, t: f32) -> f32 {
        if t >= 1. {
            return 0.;
        }
        let x = q.dot(self.wind) / self.radius;
        let y = q.dot(self.wind.perp()) / self.radius;
        // A windward shoulder splits the climb from the lower, longer way
        // round. Its far lip screens the basin but leaves the skyline readable.
        let spine = match self.kind {
            Needle => 0.055 * (7. * y).sin(),
            Table => -0.75 * y.abs(),
            Caldera => -2.7 * y * y,
            Fork => 0.03 * (18. * y).sin(),
            Scarp => 0.62 * y,
            Comb => 0.021 * (28. * y).sin(),
            Hook => 1.65 * y * y + 0.62 * y,
            Saddle => 0.3 * y - 0.036 * (12. * y).sin(),
        };
        let crest = x - self.shoulder - self.bend * y - spine;
        let lip = if crest > 0. {
            0.067 + 0.026 * self.bend.abs()
        } else {
            0.21
        };
        let knuckle =
            mjuk(lip, 0.016, crest.abs()) * mjuk(-0.243, -0.055, y) * mjuk(0.135, 0.002, y);
        let u = x + 0.30 + 0.09 * self.bend;
        let v = y - 0.235;
        let cap = |a: f32, b: f32| mjuk(1., 0., a.hypot(b));
        let shelf = |d: f32, w: f32| mjuk(w, 0.4 * w, d.abs());
        // Break the far rim into different skylines, gaps and secondary folds.
        let back = match self.kind {
            Needle => {
                0.24 * cap(u / 0.24, v / 0.23) + 0.085 * cap((u + 0.16) / 0.15, (v - 0.21) / 0.17)
            }
            Table => 0.15 * shelf(u + 0.25 * v, 0.24) * shelf(v - 0.06, 0.33),
            Caldera => 0.14 * shelf(u.hypot(v) - 0.25, 0.136) * mjuk(-0.2, 0.04, v + 0.34 * u),
            Fork => {
                0.175 * cap((u + 0.11) / 0.215, (v + 0.04) / 0.165)
                    + 0.22 * cap((u - 0.13) / 0.21, (v - 0.16) / 0.19)
            }
            Scarp => 0.19 * mjuk(0.21, -0.01, u + 0.41 * v) * mjuk(-0.24, 0.04, v),
            Comb => {
                0.204
                    * shelf(v + 0.20 * u, 0.25)
                    * mjuk(0.44, 0.07, u.abs())
                    * (0.66 + 0.34 * (u * 27. + 3. * v).cos())
            }
            Hook => 0.175 * shelf(u - 1.6 * v * v, 0.19) * mjuk(0.42, 0.06, (v - 0.11).abs()),
            Saddle => {
                0.13 * cap((u + 0.04) / 0.29, (v + 0.02) / 0.23)
                    + 0.165 * cap((u - 0.35) / 0.27, (v - 0.22) / 0.18)
            }
        };
        let folds = 0.005 * (27. * x + 7. * y + self.bend * 9.).sin() * (19. * y - 5. * x).cos()
            + 0.003 * (11. * x - 26. * y + self.phase).cos();
        let foot = 0.018 + 0.012 * mjuk(0.72, 0., t);
        let edge = 1. - mjuk(0.68, 1., t);
        let high = self.radius * edge * (foot + folds + back) + edge * self.rise * knuckle;
        if y < 0.068 || t > 0.978 { return high; }
        self.run().map_or(high, |run| run.carve(q, high))
    }

    /// Ring zero is a shared vertex. The last ring is welded to the cliff.
    pub fn top(self, j: usize, k: usize) -> Vec3 {
        self.vertex(self.outline(j), k)
    }

    fn vertex(self, rim: Vec2, k: usize) -> Vec3 {
        let t = k as f32 / STEPS as f32;
        let p = rim * t;
        vec3(p.x, self.relief(p, t), p.y)
    }

    /// Crown and perimeter datums, then three narrowing cliff bands. The
    /// interior heights live in top(). Keep the original keel and rim levels.
    pub fn rings(self) -> [(f32, f32); 7] {
        let [rim, face, foot, keel] = self.cliff();
        [
            (0., self.relief(Vec2::ZERO, 0.)),
            (0.35, self.top(0, 7).y),
            (0.65, self.top(0, 13).y),
            rim,
            face,
            foot,
            keel,
        ]
    }

    pub fn cliff(self) -> [(f32, f32); 4] {
        let drop = self.radius * 0.48;
        [
            (1., 0.),
            (0.88, -0.36 * drop),
            (0.49, -0.65 * drop),
            (0., -drop),
        ]
    }

    fn sector(q: Vec2) -> usize {
        ((q.y.atan2(q.x) / TAU).rem_euclid(1.) * SIDES as f32) as usize
    }

    fn edge(self, q: Vec2) -> (Vec2, f32) {
        let j = Self::sector(q);
        let a = self.outline(j);
        let normal = (a - self.outline(j + 1)).perp().normalize();
        (normal, normal.dot(a))
    }

    /// World height and normal at a local XZ offset. Keep small samples in
    /// island space to avoid losing centimetres at the edge of the chart.
    pub fn deck(self, q: Vec2) -> Option<(f32, Vec3)> {
        let j = Self::sector(q);
        let a = self.outline(j);
        let b = self.outline(j + 1);
        // Express q in the basis of its two rim vectors. Their coefficients
        // sum to the radial coordinate. The second selects the triangle on
        // the diagonal shared with the renderer.
        let scale = STEPS as f32 / a.perp_dot(b);
        let beta = a.perp_dot(q) * scale;
        let s = q.perp_dot(b) * scale + beta;
        if s > STEPS as f32 + 0.0001 {
            return None;
        }
        let k = (s as usize).min(STEPS - 1);
        let one = self.vertex(a, k);
        let opposite = self.vertex(b, k + 1);
        let n = if k == 0 || beta <= (k + 1) as f32 * (s - k as f32) {
            (opposite - one).cross(self.vertex(a, k + 1) - one)
        } else {
            (self.vertex(b, k) - one).cross(opposite - one)
        }
        .normalize();
        let y = one.y + ((one.x - q.x) * n.x + (one.z - q.y) * n.z) / n.y;
        Some((self.base + y, n))
    }
}

fn build() -> Vec<Isle> {
    let mut out = Vec::new();
    let train = |out: &mut Vec<Isle>, p: Vec2, seed: i32, anchor: usize| {
        // Each current carries the climate of its landfall, including the satellites.
        let exposure = landing::exposure(anchor);
        let rand = |n| hash(seed, n);
        let phase = TAU * rand(5);
        let wind = Vec2::from_angle(phase);
        let base = 245. + rand(8) * 204.;
        let radius = 78. + rand(9) * 91.;
        out.push(Isle {
            exposure,
            centre: p,
            base,
            radius,
            phase,
            wind,
            kind: ANCHORS
                .get(seed as usize)
                .copied()
                .unwrap_or_else(|| ANCHORS[(rand(75) * 20.) as usize]),
            bend: 0.84 * (rand(44) - 0.5),
            shoulder: 0.14 + 0.075 * rand(47),
            rise: radius * (0.078 + 0.034 * rand(6)),
        });
        let mut centre = p;
        for n in 0..(1 + (rand(10) * 3.) as i32) {
            let size = 23. + 44. * rand(14 + n);
            centre +=
                wind * (if n == 0 {
                    radius + size + 65.
                } else {
                    165. + rand(23 + n) * 60.
                }) + wind.perp() * (rand(31 + n) - 0.5) * 150.;
            out.push(Isle {
                exposure,
                centre,
                base: base + 90. * (rand(61 + n) - 0.5),
                radius: size,
                phase: TAU * rand(41 + n),
                wind: (p - centre).normalize(),
                kind: ANCHORS[(rand(51 + n) * 20.) as usize],
                bend: 0.95 * (rand(55 + n) - 0.5),
                shoulder: 0.16 + 0.057 * rand(37 + n),
                rise: size * (0.092 + 0.026 * rand(64 + n)),
            });
        }
    };
    for (i, &(_, p)) in reach::SIGHTS.iter().enumerate() {
        train(&mut out, p, i as i32, i);
    }
    // Follow the four crossings and their landward spurs. Leave broad gaps
    // between currents, and a clear separation around every named train.
    for i in 0..4 {
        let mut a = Vec2::ZERO;
        for &idx in &[i, 8 + i, 12 + i, 16 + i] {
            let b = reach::SIGHTS[idx].1;
            let steps = ((b - a).length() / 6200.).floor() as i32;
            for k in 1..steps {
                let id = (idx as i32 + 1) * 1000 + k;
                let axis = (b - a).normalize();
                let p = a.lerp(b, k as f32 / steps as f32)
                    + axis.perp() * (hash(id, 71) - 0.5) * 8200.
                    + axis * (hash(id, 73) - 0.5) * 3000.;
                if p.length() > 7300.
                    && p.abs().max_element() < HALF_WORLD - 1000.
                    && !out
                        .iter()
                        .any(|o| o.centre.distance_squared(p) < 1400. * 1400.)
                {
                    train(&mut out, p, id, idx);
                }
            }
            a = b;
        }
    }
    out
}

pub fn all() -> &'static [Isle] {
    static ALL: OnceLock<Vec<Isle>> = OnceLock::new();
    ALL.get_or_init(build)
}

fn near(p: Vec3, margin: f32) -> Option<(Isle, Vec2)> {
    if p.y < 120. {
        return None;
    }
    nearby(vec2(p.x, p.z), margin)
}

fn nearby(pos: Vec2, margin: f32) -> Option<(Isle, Vec2)> {
    if pos.abs().max_element() <= LOCAL_HALF {
        return None;
    }
    static INDEX: OnceLock<HashMap<(i32, i32), Vec<usize>>> = OnceLock::new();
    let cell = |v: Vec2| ((v.x / SECTOR).floor() as i32, (v.y / SECTOR).floor() as i32);
    let links = INDEX.get_or_init(|| {
        let mut index = HashMap::<_, Vec<usize>>::new();
        for (i, o) in all().iter().enumerate() {
            let (x, z) = cell(o.centre);
            for u in x - 1..=x + 1 {
                for v in z - 1..=z + 1 {
                    index.entry((u, v)).or_default().push(i);
                }
            }
        }
        index
    });
    for &i in links.get(&cell(pos))? {
        let o = all()[i];
        let q = pos - o.centre;
        if q.length_squared() <= (o.radius + margin).powi(2) {
            return Some((o, q));
        }
    }
    None
}

/// Windward arrival facing the ridge, with the upper silhouette in view.
pub fn approach(p: Vec2) -> Vec2 {
    nearby(p, 0.).map_or(p, |(o, _)| o.centre + o.local(ARRIVAL))
}

pub fn bearing(p: Vec2) -> Vec2 {
    nearby(p, 0.).map_or(Vec2::NEG_Y, |(o, _)| {
        (-o.wind + o.wind.perp() * 0.2).normalize()
    })
}

fn deck_at(p: Vec3) -> Option<(Isle, Vec2, f32, Vec3)> {
    let (o, q) = near(p, 0.)?;
    if p.y < o.base - 0.5 {
        return None;
    }
    let (h, n) = o.deck(q)?;
    Some((o, q, h, n))
}

pub fn support(p: Vec3) -> Option<(f32, Vec3)> {
    deck_at(p).map(|(_, _, h, n)| (h, n))
}

pub fn obstacle(p: Vec3, r: f32, height: f32) -> Option<Hinder> {
    let (o, q) = near(p, r)?;
    let rings = o.cliff();
    let level = (p.y + height - o.base).min(0.);
    let (axis, width) = o.edge(q);
    let length = q.length();
    let rim = if length < 0.001 {
        width
    } else {
        width * length / axis.dot(q)
    };
    for pair in rings.windows(2) {
        let ((u, h), (v, k)) = (pair[0], pair[1]);
        if level >= k {
            let radius = rim * (u + (v - u) * (level - h) / (k - h));
            if length > radius + r {
                return None;
            }
            return Some(Hinder::cyl(
                o.centre.x,
                o.centre.y,
                radius,
                o.base + rings[3].1,
                o.base,
            ));
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::landing::BASIN;
    use super::*;
    fn terrain(o: Isle, p: Vec2) -> (f32, Vec3) {
        o.deck((o.wind * p.x + o.wind.perp() * p.y) * o.radius)
            .unwrap()
    }
    fn along(a: Vec2, b: Vec2) -> impl Iterator<Item = Vec2> {
        (0..=160).map(move |i| a.lerp(b, i as f32 / 160.))
    }
    fn clearance(o: Isle, a: Vec2, b: Vec2, target_height: f32) -> f32 {
        let start = terrain(o, a).0 + 1.6;
        let end = terrain(o, b).0 + target_height;
        along(a, b)
            .take(160)
            .enumerate()
            .map(|(i, p)| start + (end - start) * (i as f32 / 160.) - terrain(o, p).0)
            .fold(f32::INFINITY, f32::min)
    }

    fn visible_summit(o: Isle, a: Vec2) -> bool {
        (0..SIDES)
            .flat_map(|j| (1..STEPS).map(move |k| o.top(j, k)))
            .any(|v| {
                let q = vec2(v.x, v.z) / o.radius;
                let peak = vec2(q.dot(o.wind), q.dot(o.wind.perp()));
                v.y > 0.14 * o.radius
                    && peak.x < 0.1
                    && peak.y > 0.1
                    && clearance(o, a, peak, 0.) > 0.
            })
    }

    #[test]
    fn outlines_and_heights_vary_after_removing_radius_and_rotation() {
        use std::collections::HashSet;
        let mut rims = HashSet::new();
        let mut heights = HashSet::new();
        for o in all() {
            let first = (o.phase * SIDES as f32 / TAU).round() as usize;
            let index = |i| first + i * SIDES / 16;
            let rim: [i32; 16] = std::array::from_fn(|i| {
                (o.outline(index(i)).length() / o.radius * 100.).round() as i32
            });
            let surface: [i32; 16] =
                std::array::from_fn(|i| (o.top(index(i), 8).y / o.radius * 1000.).round() as i32);
            rims.insert(rim);
            heights.insert(surface);
        }
        assert!(rims.len() > all().len() * 9 / 10, "{}", rims.len());
        assert!(heights.len() > all().len() * 9 / 10, "{}", heights.len());
    }

    #[test]
    fn survey_bearings_look_across_walkable_landings() {
        assert_eq!(approach(Vec2::ZERO), Vec2::ZERO);
        assert_eq!(bearing(Vec2::ZERO), Vec2::NEG_Y);
        for &(name, centre) in reach::SIGHTS {
            let at = approach(centre);
            let dir = bearing(centre);
            assert!(
                dir.is_normalized() && dir.dot((centre - at).normalize()) > 0.95,
                "{name}"
            );
            assert_eq!(dir, bearing(at));
            let (o, _) = nearby(centre, 0.).unwrap();
            assert_eq!(o.centre, centre);
            let (_, n) = support(vec3(at.x, o.base, at.y)).unwrap();
            assert!(n.y > 0.85, "{name}");
        }
    }

    fn low_way(o: Isle) -> Vec<Vec2> {
        if let Some(landing) = o.landing() {
            return landing.points.to_vec();
        }
        [
            ARRIVAL,
            vec2(0.34, -0.25),
            vec2(0.11, -0.39),
            vec2(-0.17, -0.27),
            BASIN,
        ]
        .map(|q| o.local(q))
        .to_vec()
    }

    #[test]
    fn shoulder_hides_a_basin_then_opens_two_routes() {
        for &o in all() {
            let a = ARRIVAL;
            let b = BASIN;
            let crest = vec2(o.shoulder - 0.045, 0.);
            let trail = low_way(o);
            let mut height = 0_f32;
            let mut gentle = 1_f32;
            for step in trail.windows(2) {
                for q in along(step[0], step[1]) {
                    let (y, n) = o.deck(q).unwrap();
                    height = height.max(y);
                    gentle = gentle.min(n.y);
                }
            }
            let direct = along(a, crest)
                .map(|p| terrain(o, p).1.y)
                .fold(1_f32, f32::min);
            assert!(clearance(o, a, b, 1.6) < 0., "{o:?}");
            assert!(clearance(o, crest, b, 1.6) > 0., "{o:?}");
            let turn = trail[trail.len() - 2] / o.radius;
            let turn = vec2(turn.dot(o.wind), turn.dot(o.wind.perp()));
            assert!(clearance(o, turn, b, 1.6) > 0., "{o:?}");
            assert!(visible_summit(o, a), "{o:?}");
            assert!(gentle > 0.72, "{o:?}");
            // All named landings also have a full-height blind side and a
            // direct climb. Small satellite islands can have two easy paths.
            if let Some(i) = reach::SIGHTS.iter().position(|&(_, p)| p == o.centre) {
                assert!(clearance(o, a, b, 1.6) < -5., "{}", SIGHTS[i]);
                assert!(terrain(o, crest).0 - height > 6., "{}", SIGHTS[i]);
                assert!(gentle > 0.90 && direct < 0.64, "{}", SIGHTS[i]);
            }
        }
    }

    /// Test both approaches through ordinary movement. Some small islands
    /// admit a walk over the top as well. Report which ones need the climb.
    fn walk_island(world: &crate::varld::Varld, island: Isle) -> (bool, f32, f32) {
        use super::super::traverse::observe;
        use crate::data::Sort;
        use crate::kropp::MANNISKA;
        use crate::proto::JagLage;
        use crate::strid::fysik;
        use crate::varld::o_yta;

        let centre = island.centre;
        let walk = |steps: &[Vec2], profile: &crate::kropp::Fysik| {
            let from = steps[0];
            let mut last = vec3(from.x, o_yta(from.x, from.y).unwrap(), from.y);
            let mut metres = 0.;
            let climb = observe(
                world,
                steps,
                |p| o_yta(p.x, p.y).unwrap(),
                profile,
                |body| {
                    assert!(body.pos.y >= island.base, "Lost footing at {centre:?}");
                    metres += body.pos.distance(last);
                    last = body.pos;
                },
            )
            .unwrap_or_else(|| panic!("Blocked at {centre:?} on {steps:?}"));
            (climb, metres)
        };
        let mut trail = low_way(island);
        for p in &mut trail {
            *p += centre;
        }
        let start = approach(centre);
        let basin = centre + island.local(BASIN);
        assert_eq!(trail[0], start);
        assert_eq!(trail.last().copied(), Some(basin));
        // Carry momentum and stamina through the return, with no reset.
        for i in (0..trail.len() - 1).rev() {
            trail.push(trail[i]);
        }
        let (climbed, walked) = walk(&trail, &MANNISKA);
        assert!(!climbed, "{centre:?}");
        let mount = fysik(&JagLage {
            rider: Some(Sort::Stenbagge),
            maxork: MANNISKA.maxork,
            orkfaktor: 1.,
            ..Default::default()
        });
        assert!(mount.rider && !mount.klattrar);
        let (climbed, ridden) = walk(&trail, &mount);
        assert!(!climbed, "Copperjaw at {centre:?}");
        let crest = centre + island.local(vec2(island.shoulder - 0.045, 0.));
        (walk(&[start, crest, basin], &MANNISKA).0, walked, ridden)
    }

    #[test]
    fn low_ways_have_walking_room_and_clear_crests() {
        for &o in all() {
            let Some(way) = o.landing() else { continue };
            let crest = o.local(vec2(o.shoulder - 0.045, 0.));
            assert_eq!(way.wear(crest), 0.);
            for step in way.points.windows(2) {
                let normal = (step[1] - step[0]).normalize().perp();
                for q in along(step[0], step[1]) {
                    for side in [-0.5, 0., 0.5] {
                        let p = q + side * normal;
                        assert!(way.wear(p) >= 0.59, "{o:?} {p:?}");
                        assert!(o.deck(p).unwrap().1.y > 0.90, "{o:?} {p:?}");
                    }
                }
            }
        }
    }

    #[test]
    fn harbour_work_leaves_distinct_traces_in_the_drift() {
        let print = |index: usize, back: f32, across: f32| {
            let centre = reach::SIGHTS[index].1;
            let way = nearby(centre, 0.).unwrap().0.landing().unwrap();
            let end = way.points[7];
            let v = (end - way.points[6]).normalize();
            way.wear(end - v * back + v.perp() * across)
        };
        // A broad turning circle, a seed wedge, two wheel grooves and
        // paired fastening patches beyond the edge of the path.
        assert!(print(0, -2., 0.) > 0.5);
        assert!(print(1, 1., 2.) > 0.7 && print(1, 7., 2.) < 0.2);
        for sign in [-1., 1.] {
            assert!(print(2, 3., sign * 0.88) > print(2, 3., 0.) + 0.3);
            assert!(print(3, 0., sign * 2.) > 0.9 && print(3, 2., sign * 2.) == 0.);
        }
    }

    #[test]
    fn direct_climb_and_low_way_round_trip_with_player_physics() {
        assert_eq!(
            all().iter().filter(|o| o.landing().is_some()).count(),
            SIGHTS.len()
        );
        let world = crate::varld::Varld::ny();
        let (mut length, mut walk, mut ride) = (0., 0., 0.);
        for (i, &(_, p)) in reach::SIGHTS.iter().enumerate() {
            let island = all().iter().find(|o| o.centre == p).copied().unwrap();
            let (climbed, walked, ridden) = walk_island(&world, island);
            assert!(climbed, "{}", SIGHTS[i]);
            let points = island.landing().unwrap().points.map(|q| p + q);
            length += points.windows(2).map(|p| p[0].distance(p[1])).sum::<f32>();
            walk += walked;
            ride += ridden;
        }
        println!(
            "{length:.1} m in plan, round trips {walk:.1} m on foot and {ride:.1} m on Copperjaw"
        );
    }

    #[test]
    #[ignore = "Human climb and low-way round trips on foot and mounted on every outer island"]
    fn every_outer_island_on_foot() {
        let world = crate::varld::Varld::ny();
        let climbs = all()
            .iter()
            .filter(|&&island| walk_island(&world, island).0)
            .count();
        println!(
            "{} direct approaches, {climbs} direct climbs, {} low-way round trips on foot and {} on Copperjaw",
            all().len(),
            all().len(),
            all().len()
        );
    }
}
