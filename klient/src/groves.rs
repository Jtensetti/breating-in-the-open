//! One instance buffer per species, tile and layer. Keep transforms
//! tile-local to preserve leaf placement near the edge of the chart.
use super::*;
use karna::varld::ecology::{Kind, Plant};
use std::collections::BTreeMap;

impl Varldsvy {
    pub(super) fn groves(&mut self, root: &mut Gd<Node3D>, plants: &[Plant], lod: u8) {
        let mut stands = BTreeMap::<(u32, Kind), Vec<&Plant>>::new();
        for p in plants {
            let layer = if karna::varld::ar_under(p.pos.y) {
                2
            } else if p.pos.y > 150. {
                1
            } else {
                0
            };
            stands.entry((layer, p.kind)).or_default().push(p);
        }
        for ((layer, kind), batch) in stands {
            // Reserve the high bit for vegetation, separate from legacy object meshes.
            let mesh = self
                .obj_mesh
                .entry((128 + kind as u8, lod))
                .or_insert_with(|| rita::nat(&modeller::ecology::mesh(kind, lod)));
            let mut mm = godot::classes::MultiMesh::new_gd();
            mm.set_transform_format(godot::classes::multi_mesh::TransformFormat::TRANSFORM_3D);
            mm.set_use_colors(true);
            mm.set_use_custom_data(true);
            mm.set_mesh(&*mesh);
            mm.set_instance_count(batch.len() as i32);
            let origin = batch[0].pos;
            let mut data = Vec::with_capacity(batch.len() * 20);
            for p in batch {
                let sink = if p.obstacle().is_some() { 0.09 } else { 0.012 };
                plats(&mut data, p.pos - origin - Vec3::Y * sink, p.yaw, p.scale);
                let seed = hash(p.pos.x.floor() as i32, p.pos.z.floor() as i32);
                let light = 0.87 + seed * 0.24;
                data.extend([
                    light * (0.94 + 0.12 * seed),
                    light,
                    light * (1.09 - 0.18 * seed),
                    seed,
                ]);
                data.extend([0., 0., 200., 0.]);
            }
            mm.set_buffer(&PackedFloat32Array::from(data.as_slice()));
            let mut node = MultiMeshInstance3D::new_alloc();
            node.set_multimesh(&mm);
            node.set_material_override(self.figur_mat.as_ref().unwrap());
            node.set_position(v3(origin));
            node.set_layer_mask(1 | (1 << (10 + layer)));
            if lod > 0 {
                node.set_cast_shadows_setting(
                    godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF,
                );
            }
            root.add_child(&node);
        }
    }
}
