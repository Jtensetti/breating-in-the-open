//! Distant ranges use the same height function as the nearest tile. Anchor
//! the sample grid in world space so a walk never moves the ridgeline.
use crate::rita;
use godot::classes::{
    MeshInstance3D, Node3D, Shader, ShaderMaterial, geometry_instance_3d::ShadowCastingSetting,
};
use godot::prelude::*;
use karna::{
    Vec2, Vec3,
    varld::{HALF_WORLD, LOCAL_HALF, hojd},
    vec2, vec3,
};
use std::thread::JoinHandle;

const STEP: f32 = 96.;
const HALF: i32 = 136;
const WIDTH: usize = (HALF * 2 + 1) as usize;
const REFRESH: f32 = STEP * 5.;
const SHADER: &str = r#"
shader_type spatial;
render_mode fog_disabled, shadows_disabled, specular_disabled;
uniform float local_range;
varying float distance_xz;
varying float elevation;
void vertex(){
    vec3 ray=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    distance_xz=length((MODEL_MATRIX * vec4(VERTEX,1.)).xz - CAMERA_POSITION_WORLD.xz);
    // Slip the inner edge under the last ring of real streamed tiles.
    float fold=1.0-smoothstep(local_range-48.,local_range+200.,distance_xz);
    ray += mat3(VIEW_MATRIX)*vec3(0.,-fold*160.,0.);
    float d=length(ray);
    float excess=max(0.,d-2600.);
    float radius=min(d,2600.)+540.*excess/(540.+excess);
    POSITION=PROJECTION_MATRIX*vec4(ray*(radius/max(d,0.001)),1.);
    elevation=VERTEX.y;
}
void fragment(){
    if(distance_xz<local_range-64. || distance_xz>12000.) { discard; }
    float light=clamp(0.35+elevation/230.,0.22,0.85);
    float air=smoothstep(local_range,12000.,distance_xz);
    if(CAMERA_VISIBLE_LAYERS==(1u<<16u)) {
        ALBEDO=vec3(0.);
        EMISSION=vec3(mix(light,0.82,air));
    } else {
        if(elevation<0.) { discard; }
        ALBEDO=mix(vec3(0.27,0.36,0.40)*light,vec3(0.51,0.65,0.73),air);
    }
}
"#;

#[derive(Default)]
pub(super) struct Ranges {
    node: Option<Gd<MeshInstance3D>>,
    pending: Option<JoinHandle<Patch>>,
    centre: Option<Vec2>,
    radius: f32,
}

struct Patch {
    centre: Vec2,
    vertices: Vec<Vec3>,
    indices: Vec<i32>,
}

impl Patch {
    fn build(centre: Vec2) -> Self {
        let mut vertices = Vec::with_capacity(WIDTH * WIDTH);
        let mut indices = Vec::with_capacity(6 * WIDTH * WIDTH);
        for z in -HALF..=HALF {
            for x in -HALF..=HALF {
                let d = vec2(x as f32, z as f32) * STEP;
                let p = centre + d;
                let in_bounds = p.abs().max_element() <= HALF_WORLD;
                let h = if in_bounds { hojd(p.x, p.y) } else { -16. };
                let a = vertices.len() as i32;
                vertices.push(vec3(d.x, h, d.y));
                if x == HALF
                    || z == HALF
                    || !in_bounds
                    || (p + Vec2::splat(STEP)).max_element() > HALF_WORLD
                {
                    continue;
                }
                let c = a + WIDTH as i32;
                indices.extend([a, a + 1, c, c + 1, c, a + 1]);
            }
        }
        Self {
            centre,
            vertices,
            indices,
        }
    }
}

impl Drop for Ranges {
    fn drop(&mut self) {
        // A pending horizon still runs extension code after the last view.
        if let Some(job) = self.pending.take() {
            let _ = job.join();
        }
    }
}

impl Ranges {
    pub(super) fn update(&mut self, mut root: Gd<Node3D>, eye: Vec3, radius: f32, hidden: bool) {
        let pos = vec2(eye.x, eye.z);
        // Keep the original home skyline and indoor/underground scenes.
        if hidden || eye.y < -100. || pos.abs().max_element() < LOCAL_HALF {
            if let Some(node) = &mut self.node {
                node.hide();
            }
            return;
        }
        if self.pending.as_ref().is_some_and(|job| job.is_finished()) {
            let job = self.pending.take().unwrap();
            if let Ok(patch) = job.join()
                && patch.centre.distance(pos) < REFRESH * 1.5
            {
                let node = self.node.get_or_insert_with(|| {
                    let mut shader = Shader::new_gd();
                    shader.set_code(SHADER);
                    let mut material = ShaderMaterial::new_gd();
                    material.set_shader(&shader);
                    let mut node = MeshInstance3D::new_alloc();
                    node.set_cast_shadows_setting(ShadowCastingSetting::OFF);
                    node.set_layer_mask(1 | (1 << 16));
                    node.set_material_override(&material);
                    root.add_child(&node);
                    node
                });
                let p = patch.centre;
                node.set_position(rita::v3(vec3(p.x, 0., p.y)));
                node.set_mesh(&rita::yta(
                    &patch.vertices,
                    None,
                    &vec![[1.; 4]; patch.vertices.len()],
                    Some(&patch.indices),
                ));
                self.centre = Some(p);
            }
        }
        let distance = self.centre.map_or(f32::INFINITY, |p| p.distance(pos));
        if let Some(node) = &mut self.node {
            if self.radius != radius {
                let mut mat = node
                    .get_material_override()
                    .unwrap()
                    .cast::<ShaderMaterial>();
                mat.set_shader_parameter("local_range", &radius.to_variant());
                self.radius = radius;
            }
            if node.is_visible() != (distance < REFRESH * 1.5) {
                node.set_visible(distance < REFRESH * 1.5);
            }
        }
        // Keep only one CPU job in flight even when cycling survey stops.
        if self.pending.is_none() && distance > REFRESH {
            let centre = (pos / STEP).round() * STEP;
            self.pending = std::thread::Builder::new()
                .name("veyr-ranges".into())
                .spawn(move || Patch::build(centre))
                .ok();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn stable_outer_grid_with_no_cells_beyond_the_coast() {
        let origin = vec2(399_936., -399_936.);
        let patch = Patch::build(origin);
        assert!(HALF as f32 * STEP > 12000. + REFRESH * 1.5);
        assert!(!patch.indices.is_empty());
        for i in patch.indices {
            let v = patch.vertices[i as usize];
            let p = origin + vec2(v.x, v.z);
            assert!(p.abs().max_element() <= HALF_WORLD);
            assert_eq!(v.y, hojd(p.x, p.y));
        }
    }
}
