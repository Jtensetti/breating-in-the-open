//! One instance buffer per species, tile and layer. Keep transforms
//! tile-local to preserve leaf placement near the edge of the chart.
use super::*;
use karna::varld::ecology::{Kind, Plant};
use std::collections::{BTreeMap, HashSet};

#[derive(Default)]
pub(super) struct Forest {
    revision: u64,
    active: HashSet<u64>,
    marks: HashSet<u64>,
}

// Distant tiles reproject the root onto coarser triangles. Preserve the
// horizontal address and the chart level through that height adjustment.
fn mark(id: u64) -> u64 {
    let y = ecology::location(id).y;
    let layer = if ar_under(y) { 2 } else { u64::from(y > 150.) };
    (id & ((1 << 50) - 1)) | (layer << 50)
}

fn visible_stems(plants: &[Plant], marks: &HashSet<u64>, lod: u8) -> Vec<Plant> {
    use Kind::*;
    let mut visible = Vec::with_capacity(plants.len());
    for &p in plants {
        if marks.contains(&mark(p.key())) {
            // A low saw cut is a visual trace only. Nobody should trip on
            // the old cylinder while waiting for the host to return the tree.
            if lod < 2 && !matches!(p.kind, Log | Cap) {
                visible.push(Plant {
                    kind: Stump,
                    scale: p.scale * 0.46,
                    ..p
                });
            }
            continue;
        }
        visible.push(p);
        if lod != 0 {
            continue;
        }
        let (radius, chance) = match p.kind {
            Snag => (0.25, 0.78),
            Alder => (0.25, 0.37),
            Oak => (0.34, 0.23),
            Birch => (0.18, 0.15),
            _ => continue,
        };
        let seed = hash(p.pos.z.floor() as i32, p.pos.x.floor() as i32);
        if seed < chance {
            let (s, c) = p.yaw.sin_cos();
            visible.push(Plant {
                kind: ShelfFungus,
                pos: p.pos + vec3(c * radius, 0.55 + seed, -s * radius) * p.scale,
                ..p
            });
        }
    }
    visible
}

impl Varldsvy {
    pub(super) fn refresh_timber(&mut self) {
        let revision = self.varld.cut_revision();
        if self.forest.revision == revision {
            return;
        }
        let active = self.varld.active_cuts();
        let affected: HashSet<Nyckel> = active
            .symmetric_difference(&self.forest.active)
            .map(|&id| {
                let p = ecology::location(id);
                (
                    ar_under(p.y),
                    (p.x / terrang::RUTA).floor() as i32,
                    (p.z / terrang::RUTA).floor() as i32,
                )
            })
            .collect();
        self.forest = Forest {
            revision,
            marks: active.iter().copied().map(mark).collect(),
            active,
        };
        for key in affected {
            let Some(b) = self.brickor.get(&key) else {
                continue;
            };
            let (mut rot, timber, lod) = (b.rot.clone(), b.timber.clone(), b.lod);
            if let Some(mut old) = rot.get_node_or_null("timber") {
                rot.remove_child(&old);
                old.queue_free();
            }
            self.timber(&mut rot, &timber, lod);
        }
    }

    pub(super) fn timber(&mut self, root: &mut Gd<Node3D>, plants: &[Plant], lod: u8) {
        if plants.is_empty() {
            return;
        }
        let visible = visible_stems(plants, &self.forest.marks, lod);
        let mut group = Node3D::new_alloc();
        group.set_name("timber");
        self.groves(&mut group, &visible, lod);
        root.add_child(&group);
    }

    pub(super) fn groves(&mut self, root: &mut Gd<Node3D>, plants: &[Plant], lod: u8) {
        // Near tiles are cut into quarters. The camera and the short shadow
        // distance can then leave most of a wood out.
        let mut stands = BTreeMap::<(u32, Kind, i32, bool), Vec<&Plant>>::new();
        for p in plants {
            let layer = if karna::varld::ar_under(p.pos.y) {
                2
            } else if p.pos.y > 150. {
                1
            } else {
                0
            };
            let half = |v: f32| (v / (terrang::RUTA * 0.5)).floor() as i32 & 1;
            let quarter = if lod == 0 { half(p.pos.x) + 2 * half(p.pos.z) } else { 0 };
            // Two herbs in five stay to the edge of the near tiles.
            let kept = hash((p.pos.x * 8.) as i32, (p.pos.z * 8.) as i32);
            stands.entry((layer, p.kind, quarter, lod == 0 && kept >= 0.4)).or_default().push(p);
        }
        for ((layer, kind, _, fill), mut batch) in stands {
            use Kind::*;
            let rounded = matches!(kind, Oak | Pine | Fir | Birch | Alder | Fig | Snag);
            // Reserve the high bit for vegetation, separate from legacy object meshes.
            let mesh = self
                .obj_mesh
                .entry((128 + kind as u8, lod))
                .or_insert_with(|| {
                    let n = modeller::ecology::mesh(kind, lod).round();
                    rita::nat(&if rounded { n.soften() } else { n })
                });
            // Herbs and flowers below the knee are a few pixels tall past the
            // near tiles. Keep enough for the colour of the ground.
            let low = mesh.get_aabb().size.y < 0.9;
            if low && lod > 0 {
                let keep = if lod == 1 { 0.4 } else { 0.12 };
                batch.retain(|p| hash((p.pos.x * 8.) as i32, (p.pos.z * 8.) as i32) < keep);
                if batch.is_empty() {
                    continue;
                }
            }
            let mut mm = godot::classes::MultiMesh::new_gd();
            mm.set_transform_format(godot::classes::multi_mesh::TransformFormat::TRANSFORM_3D);
            mm.set_use_colors(true);
            mm.set_use_custom_data(true);
            mm.set_mesh(&*mesh);
            mm.set_instance_count(batch.len() as i32);
            let origin = batch[0].pos;
            let mut data = Vec::with_capacity(batch.len() * 20);
            for p in batch {
                let sink = match p.kind {
                    Kind::Lily | Kind::Lotus | Kind::ShelfFungus => 0.,
                    _ if p.obstacle().is_some() => 0.09,
                    _ => 0.012,
                };
                plats(&mut data, p.pos - origin - Vec3::Y * sink, p.yaw, p.scale);
                let seed = hash(p.pos.x.floor() as i32, p.pos.z.floor() as i32);
                let light = 0.87 + seed * 0.24;
                data.extend([
                    light * (0.94 + 0.12 * seed),
                    light,
                    light * (1.09 - 0.18 * seed),
                    seed,
                ]);
                let snow = rounded && layer == 0 && self.varld.mark(p.pos.x, p.pos.z, false) == Mark::Sno;
                data.extend([34., snow as u8 as f32, 200., 0.]);
            }
            mm.set_buffer(&PackedFloat32Array::from(data.as_slice()));
            let mut node = MultiMeshInstance3D::new_alloc();
            node.set_multimesh(&mm);
            node.set_material_override(self.standing(!modeller::ecology::solid(kind), lod));
            node.set_position(v3(origin));
            node.set_layer_mask(1 | (1 << (10 + layer)));
            if lod > 0 || low {
                node.set_cast_shadows_setting(
                    godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF,
                );
            }
            if low && fill {
                node.set_visibility_range_end(92.);
            }
            root.add_child(&node);
        }
    }
}

#[test]
fn distant_roots_share_the_cut_but_the_island_above_does_not() {
    use Kind::*;
    let p = Plant {
        kind: Alder,
        pos: vec3(-382911.25, 32., 22.),
        yaw: 1.,
        scale: 1.,
    };
    let other = Plant {
        pos: p.pos + Vec3::Y * 300.,
        ..p
    };
    let moved = Plant {
        pos: p.pos - Vec3::Y * 1.25,
        ..p
    };
    let marks = HashSet::from([mark(p.key())]);
    let near = visible_stems(&[p], &marks, 0);
    assert_eq!(near.len(), 1);
    assert_eq!(near[0].kind, Stump);
    assert_eq!(visible_stems(&[moved], &marks, 1)[0].kind, Stump);
    assert_eq!(visible_stems(&[moved, other], &marks, 2), vec![other]);
    assert!(visible_stems(&[Plant { kind: Log, ..p }], &marks, 0).is_empty());
    assert_eq!(visible_stems(&[p], &HashSet::new(), 0)[0], p);
}
