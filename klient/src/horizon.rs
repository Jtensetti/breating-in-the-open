//! Bearings to the next wind train, including the return to the home islands.
//! One depth-tested draw. These coarse hulls never enter simulation or streaming.
mod ranges;
use crate::{
    Varldsvy, rita,
    terrang::{Nyckel, RUTA},
};
use godot::classes::{
    MeshInstance3D, Shader, ShaderMaterial, geometry_instance_3d::ShadowCastingSetting,
};
use godot::prelude::*;
use karna::varld::{KLIPPA, OAR, expanse::sky, klippdjup, o_relief, strandradie};
use karna::{Vec2, Vec3, vec2, vec3};
use std::f32::consts::TAU;

const RANGE: f32 = 18_000.;
const SPOKES: usize = sky::SIDES / 2;
const TOP_LIGHT: [f32; 5] = [1., 0.94, 0.90, 0.87, 0.75];
const BANDS: usize = TOP_LIGHT.len();
const LIMIT: usize = 96;

// Stay behind all streamed terrain and inside the 3200 m far plane. Compress
// depth monotonically along each camera ray, keeping angular size and parallax.
// The high-altitude fog saturates within the first crossing, so use a separate
// atmospheric gradient for these ridges. Layer 17 is the isolated clay survey.
const SHADER: &str = r#"
shader_type spatial;
render_mode fog_disabled, shadows_disabled, specular_disabled;
global uniform vec4 horisont;
varying float air;
void vertex() {
    vec3 ray = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
    float d = length(ray);
    float excess = max(0.0, d - 2600.0);
    float radius = min(d, 2600.0) + 540.0 * excess / (540.0 + excess);
    POSITION = PROJECTION_MATRIX * vec4(ray * (radius / max(d, 0.001)), 1.0);
    air = smoothstep(2000.0, 18000.0, d);
}
void fragment() {
    if (CAMERA_VISIBLE_LAYERS == (1u << 17u)) {
        ALBEDO = vec3(0.0);
        EMISSION = vec3(mix(0.21 + 0.21 * COLOR.r, 0.56, air));
    } else {
        // Cool rock that gives way to the colour of the air, hour by hour.
        float haze = mix(0.60, 0.88, air);
        ALBEDO = vec3(0.34, 0.38, 0.52) * (0.55 + 0.7 * COLOR.r) * (1.0 - haze);
        EMISSION = horisont.rgb * haze;
    }
}
"#;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Island {
    Home(usize),
    Drift(usize),
}

#[derive(Default)]
pub(super) struct Skyline {
    ranges: ranges::Ranges,
    node: Option<Gd<MeshInstance3D>>,
    visible: Vec<Island>,
    next: Vec<Island>,
}

fn select(eye: Vec2, loaded: impl Fn(Nyckel) -> bool, out: &mut Vec<Island>) {
    out.clear();
    let mut add = |id, c: Vec2| {
        let d = eye.distance_squared(c);
        // Keep the landing clear even while the tile queue catches up after a jump.
        if !(400. * 400. ..=RANGE * RANGE).contains(&d) || out.len() >= LIMIT {
            return;
        }
        let tile = (c / RUTA).floor();
        if !loaded((false, tile.x as i32, tile.y as i32)) {
            out.push(id);
        }
    };
    for (i, o) in sky::all().iter().enumerate() {
        add(Island::Drift(i), o.centre);
    }
    // Only the larger home islands carry a silhouette across open sky.
    for (i, &(x, z, _, r)) in OAR.iter().enumerate() {
        if r >= 45. {
            add(Island::Home(i), vec2(x, z));
        }
    }
}

#[derive(Default)]
struct Hulls {
    points: Vec<Vec3>,
    tones: Vec<[f32; 4]>,
    triangles: Vec<i32>,
}

impl Hulls {
    fn append(&mut self, island: Island, origin: Vec3) {
        let (centre, keel, cliff) = match island {
            Island::Home(i) => {
                let (x, z, y, r) = OAR[i];
                let depth = klippdjup(r, i);
                (
                    vec3(x, y, z),
                    -depth,
                    [KLIPPA[2], KLIPPA[4]].map(|(h, r)| (r, -depth * h)),
                )
            }
            Island::Drift(i) => {
                let o = sky::all()[i];
                let rings = o.rings();
                (
                    vec3(o.centre.x, o.base, o.centre.y),
                    rings[6].1,
                    [rings[4], rings[5]],
                )
            }
        };
        let offset = centre - origin;
        let start = self.points.len() as i32;
        // Reuse real coastlines and sample existing summit triangles. Each
        // meridian runs from the summit centre to the lip, then to the keel.
        let top = |j: usize, k: usize| match island {
            Island::Drift(i) => sky::all()[i].top(j * 2, k),
            Island::Home(i) => {
                let dir = Vec2::from_angle(TAU * j as f32 / SPOKES as f32);
                let q = dir * (strandradie(i, dir) * k as f32 / sky::STEPS as f32);
                vec3(q.x, o_relief(i, q), q.y)
            }
        };
        let mut push = |p: Vec3, light: f32| {
            self.points.push(offset + p);
            self.tones.push([light, light, light, 1.]);
        };
        push(top(0, 0), 1.);
        push(Vec3::Y * keel, 0.);
        for j in 0..SPOKES {
            let mut edge = Vec3::ZERO;
            for (k, light) in TOP_LIGHT.into_iter().enumerate() {
                edge = top(j, sky::STEPS * (k + 1) / BANDS);
                push(edge, light);
            }
            for (r, h) in cliff {
                push(vec3(edge.x * r, h, edge.z * r), 0.2);
            }
            let stride = (BANDS + 2) as i32;
            let a = start + 2 + j as i32 * stride;
            let b = start + 2 + ((j + 1) % SPOKES) as i32 * stride;
            self.triangles.extend([start, a, b]);
            for k in 0..stride - 1 {
                self.triangles
                    .extend([a + k, a + k + 1, b + k + 1, a + k, b + k + 1, b + k]);
            }
            self.triangles
                .extend([a + stride - 1, start + 1, b + stride - 1]);
        }
    }
}

impl Varldsvy {
    pub(super) fn skyline(&mut self, eye: Vec3, hidden: bool) {
        let root = self.rot();
        let hidden = hidden || self.mark_mat.is_none();
        self.skyline.ranges.update(root, eye, self.rackvidd, hidden);
        if hidden || eye.y < 125. {
            if let Some(node) = &mut self.skyline.node {
                node.hide();
            }
            return;
        }
        let mut root = self.rot();
        let state = &mut self.skyline;
        select(
            vec2(eye.x, eye.z),
            |key| self.brickor.contains_key(&key),
            &mut state.next,
        );
        if state.next.is_empty() {
            if let Some(node) = &mut state.node {
                node.hide();
            }
            return;
        }
        let node = state.node.get_or_insert_with(|| {
            let mut shader = Shader::new_gd();
            shader.set_code(SHADER);
            let mut material = ShaderMaterial::new_gd();
            material.set_shader(&shader);
            let mut node = MeshInstance3D::new_alloc();
            node.set_material_override(&material);
            node.set_cast_shadows_setting(ShadowCastingSetting::OFF);
            node.set_layer_mask(1 | (1 << 17));
            // CPU frustum culling happens before the vertex shader.
            let span = Vec3::splat(2. * RANGE);
            node.set_custom_aabb(Aabb::new(rita::v3(-span), rita::v3(2. * span)));
            root.add_child(&node);
            node
        });
        if state.next != state.visible {
            let mut hulls = Hulls::default();
            for &id in &state.next {
                hulls.append(id, eye);
            }
            node.set_position(rita::v3(eye));
            node.set_mesh(&rita::yta(
                &hulls.points,
                None,
                &hulls.tones,
                Some(&hulls.triangles),
            ));
            std::mem::swap(&mut state.next, &mut state.visible);
        }
        if !node.is_visible() {
            node.show();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_train_is_reachable_by_following_distant_bearings() {
        let mut visible = Vec::new();
        // Exclude the near meshes and small satellites. Count only bearings to
        // other lead islands, across gaps that the normal streamer cannot span.
        let mut reached = std::collections::HashSet::new();
        let mut pending = vec![Vec2::ZERO];
        while let Some(here) = pending.pop() {
            select(
                here,
                |(_, x, z)| {
                    let centre = (vec2(x as f32, z as f32) + Vec2::splat(0.5)) * RUTA;
                    centre.distance(here) <= 2190.
                },
                &mut visible,
            );
            assert!(visible.len() < LIMIT);
            let mut onward = false;
            for &id in &visible {
                if let Island::Drift(i) = id {
                    let o = sky::all()[i];
                    if o.radius >= 78. {
                        onward = true;
                        if reached.insert(i) {
                            pending.push(o.centre);
                        }
                    }
                }
            }
            assert!(onward, "no outward bearing at {here:?}");
        }
        assert_eq!(
            reached.len(),
            sky::all().iter().filter(|o| o.radius >= 78.).count()
        );
    }

    #[test]
    fn home_is_visible_on_return_and_streaming_hands_off_both_ways() {
        let mut visible = Vec::new();
        select(Vec2::ZERO, |_| false, &mut visible);
        let remote = visible
            .iter()
            .find_map(|&id| match id {
                Island::Drift(i) => Some(i),
                _ => None,
            })
            .unwrap();
        let other = sky::all()[remote].centre;
        select(other, |_| false, &mut visible);
        assert!(visible.iter().any(|id| matches!(id, Island::Home(_))));
        assert!(!visible.contains(&Island::Drift(remote)));
        let tile = (other / RUTA).floor();
        select(
            Vec2::ZERO,
            |key| key == (false, tile.x as i32, tile.y as i32),
            &mut visible,
        );
        assert!(!visible.contains(&Island::Drift(remote)));
        select(Vec2::ZERO, |_| false, &mut visible);
        assert!(visible.contains(&Island::Drift(remote)));
        select(Vec2::ZERO, |_| true, &mut visible);
        assert!(visible.is_empty());
    }

    #[test]
    fn hulls_are_closed_and_preserve_the_real_rim_and_keel() {
        use std::collections::BTreeMap;
        let mut hulls = Hulls::default();
        for (i, &o) in sky::all().iter().enumerate().step_by(47) {
            let start = hulls.points.len();
            hulls.append(Island::Drift(i), vec3(o.centre.x, o.base, o.centre.y));
            assert_eq!(hulls.points[start + 1].y, o.rings()[6].1);
            for j in 0..SPOKES {
                let rim = start + 2 + j * (BANDS + 2) + BANDS - 1;
                assert_eq!(hulls.points[rim], o.top(j * 2, sky::STEPS));
            }
        }
        hulls.append(Island::Home(21), Vec3::ZERO);
        assert_eq!(hulls.points.len(), hulls.tones.len());
        let mut edges = BTreeMap::new();
        for triangle in hulls.triangles.chunks_exact(3) {
            let [a, b, c] = [triangle[0], triangle[1], triangle[2]];
            let [p, q, r] = [a, b, c].map(|i| hulls.points[i as usize]);
            assert!((r - p).cross(q - p).length_squared() > 0.);
            for (from, to) in [(a, b), (b, c), (c, a)] {
                assert!(edges.insert((from, to), ()).is_none());
            }
        }
        assert!(edges.keys().all(|&(a, b)| edges.contains_key(&(b, a))));
    }
}
