//! Draw a parcel only in the 32 m block that owns its survey mark. Assemble
//! vertices off the main thread in local metres before uploading each block.
use super::*;
mod fields;
mod squares;
use bygg::{B, M4, Nat};
use towns::{Building, Layer, Use};

pub struct Batch {
    origin: Vec3,
    layer: Layer,
    mesh: Nat,
}
pub fn tile_layers((under, _, _): Nyckel) -> &'static [Layer] {
    if under {
        &[Layer::Under]
    } else {
        &[Layer::Reach, Layer::Drift]
    }
}
fn owns(x: i32, z: i32, p: Vec3) -> bool {
    (p.x / BIT).floor() as i32 == x && (p.z / BIT).floor() as i32 == z
}
pub fn district(key: Nyckel) -> bool {
    let (_, tx, tz) = key;
    tile_layers(key).iter().any(|&layer| {
        (tx * 4..tx * 4 + 4)
            .any(|x| (tz * 4..tz * 4 + 4).any(|z| towns::district(layer, x, z).is_some()))
    })
}

pub fn build(order: Order, world: &Varld) -> Vec<Batch> {
    let (_, tx, tz) = order.nyckel;
    let mut batches = vec![];
    for &layer in tile_layers(order.nyckel) {
        for x in tx * 4..tx * 4 + 4 {
            for z in tz * 4..tz * 4 + 4 {
                let Some(cell) = towns::district(layer, x, z) else {
                    continue;
                };
                let mut b = B::ny();
                let origin = vec3(x as f32 * BIT, 0., z as f32 * BIT);
                for house in cell.houses().filter(|h| owns(x, z, h.pos)) {
                    let frame = M4::flytt(house.pos - origin).mul(&M4::ry(house.yaw));
                    b.med(frame, |b| modeller::towns::draw(b, house, order.lod));
                    fields::draw(&mut b, world, origin, house, order.lod);
                }
                if layer == Layer::Reach && order.lod < 2 {
                    squares::draw(&mut b, world, origin, x, z);
                }
                if order.lod == 0 || layer == Layer::Drift && order.lod == 1 {
                    for &(p, q, w) in cell.lanes() {
                        if owns(x, z, p) {
                            pavers(&mut b, world, origin, layer, p, q, w);
                        }
                    }
                }
                if !b.nat.tom() {
                    batches.push(Batch {
                        origin,
                        layer,
                        mesh: b.nat,
                    });
                }
            }
        }
    }
    batches
}

// The stone curb breaks around thin footpaths. Only the Drift carries a
// full-width plank run, since its volcanic turf has much larger triangles.
fn pavers(b: &mut B, world: &Varld, origin: Vec3, layer: Layer, a: Vec3, c: Vec3, w: f32) {
    let axis = (c - a).with_y(0.).normalize_or_zero();
    if axis == Vec3::ZERO {
        return;
    }
    let across = axis.cross(Vec3::Y);
    let at = |q: Vec3| -> Vec3 {
        let y = if layer == Layer::Drift {
            o_yta(q.x, q.z).unwrap_or(q.y)
        } else {
            world.hojd(q.x, q.z, layer == Layer::Under)
        };
        q.with_y(y + 0.036) - origin
    };
    let segment = |b: &mut B, p: Vec3, q: Vec3, u: f32, v: f32| {
        b.fyr(
            at(p + across * u),
            at(p + across * v),
            at(q + across * v),
            at(q + across * u),
        );
    };
    let stone = match layer {
        Layer::Drift => [0xb08056, 0xbe9162, 0xa67451],
        Layer::Under => [0x978784, 0xa69485, 0x897886],
        Layer::Reach => [0xb6a48a, 0xc0ad8e, 0x998e7c],
    };
    let h = |i: i32| hash((a.x * 8.).floor() as i32 + i, (a.z * 8.).floor() as i32);
    let count = if layer == Layer::Drift { 6 } else { 3 };
    for i in 0..count {
        let p = a.lerp(c, (i as f32 + 0.018) / count as f32);
        let q = a.lerp(c, (i as f32 + 0.982) / count as f32);
        b.f(stone[((h(i) * 3.) as usize).min(2)]);
        if layer == Layer::Drift {
            segment(b, p, q, -w, w);
        } else if w > 1.75 {
            for sign in [-1., 1.] {
                let mid = sign * (w - 0.18);
                segment(b, p, q, mid - 0.15, mid + 0.15);
            }
        } else if h(i + 12) > 0.42 {
            let mid = (h(i + 16) - 0.5) * w * 0.52;
            let r = 0.36 * w;
            segment(b, p, q, mid - r, mid + r);
        }
    }
}

pub fn install(view: &Varldsvy, root: &mut Gd<Node3D>, batches: Vec<Batch>, lod: u8) {
    for batch in batches {
        let mut node = MeshInstance3D::new_alloc();
        node.set_mesh(&rita::nat(&batch.mesh));
        node.set_material_override(view.figur_mat.as_ref().unwrap());
        node.set_position(v3(batch.origin));
        node.set_layer_mask(1 | 1 << (7 + batch.layer.id()));
        if lod > 0 {
            node.set_cast_shadows_setting(
                godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF,
            );
        }
        root.add_child(&node);
    }
}

// One stop for each use, plus extra examples with different storey counts.
pub fn visits(layer: i32) -> VarArray {
    towns::all()
        .iter()
        .filter(|t| t.layer.id() as i32 == layer && !t.buildings.is_empty())
        .map(|t| {
            let mut choices = std::collections::BTreeMap::new();
            let mut low = t.buildings[0].pos;
            let mut high = low;
            for b in &t.buildings {
                low = low.min(b.pos);
                high = high.max(b.pos);
                let priority = match b.kind {
                    Use::Palace => 0,
                    Use::Castle => 1,
                    Use::Dungeon => 2,
                    Use::Forge => 3,
                    Use::Inn => 4,
                    Use::Shop => 5,
                    Use::Stable => 6,
                    _ => 7,
                };
                choices.entry((priority, b.kind, b.floors)).or_insert(b);
            }
            let stops: VarArray = choices.values().map(|b| address(b)).collect();
            varray![
                t.name,
                v3((low + high) * 0.5),
                ((high - low).length() * 0.55).max(34.),
                t.buildings.len() as i32,
                &stops
            ]
            .to_variant()
        })
        .collect()
}
fn address(b: &Building) -> Variant {
    let label = format!("{:?}", b.kind);
    let door = b.world(vec3(0., 0., b.hz));
    let eye = b.world(vec3(0., -b.rise + 1.65, b.hz + 3.45));
    let inside = b.world(vec3(0., 1.65, b.hz - 1.05));
    varray![
        label.as_str(),
        v3(door),
        v3(eye),
        v3(inside),
        v3(b.pos),
        b.floors as i32,
        towns::STOREY
    ]
    .to_variant()
}
