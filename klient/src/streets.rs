//! Draw a parcel only in the 32 m block that owns its survey mark. Assemble
//! vertices off the main thread in local metres before uploading each block.
use super::*;
mod fields;
mod lookouts;
mod paving;
pub(crate) use lookouts::tour;
mod spans;
mod squares;
pub(crate) mod village;
use bygg::{B, M4, Nat};
use towns::{Building, Layer, Use};

/// From the middle of a 32 m block: its far corner and a look through a window.
const INDOORS: f32 = 44.;

pub struct Batch {
    origin: Vec3,
    layer: Layer,
    mesh: Nat,
    transparent: bool,
    /// What hangs on the walls indoors. Hidden once the block is out of reach.
    inside: bool,
}
pub fn tile_layers((under, _, _): Nyckel) -> &'static [Layer] {
    if under {
        &[Layer::Under]
    } else {
        &[Layer::Reach, Layer::Drift]
    }
}
/// Ground that carries laid stone, up to 8 cm above the bed. Water, ice and
/// soot have to be drawn on top of it.
pub fn paved(q: Vec2) -> bool {
    karna::varld::villages::off_street(q) < 0.4
        || towns::all()
            .iter()
            .filter(|t| t.layer == Layer::Reach && t.centre.distance_squared(q) < 500. * 500.)
            .any(|t| {
                t.lanes.iter().any(|&(a, c, w)| {
                    let (a, d) = (vec2(a.x, a.z), vec2(c.x - a.x, c.z - a.z));
                    let t = ((q - a).dot(d) / d.length_squared().max(0.01)).clamp(0., 1.);
                    (a + d * t).distance_squared(q) < (w + 1.).powi(2)
                })
            })
        || squares::laid(q)
}
fn owns(x: i32, z: i32, p: Vec3) -> bool {
    (p.x / BIT).floor() as i32 == x && (p.z / BIT).floor() as i32 == z
}
pub fn district(key: Nyckel) -> bool {
    let (_, tx, tz) = key;
    tile_layers(key).iter().any(|&layer| {
        (tx * 4..tx * 4 + 4)
            .any(|x| (tz * 4..tz * 4 + 4).any(|z| towns::district(layer, x, z).is_some() || layer == Layer::Reach && village::here(x, z)))
    })
}

pub fn build(order: Order, world: &Varld) -> Vec<Batch> {
    let (_, tx, tz) = order.nyckel;
    let mut batches = vec![];
    for &layer in tile_layers(order.nyckel) {
        for x in tx * 4..tx * 4 + 4 {
            for z in tz * 4..tz * 4 + 4 {
                if layer == Layer::Reach && village::here(x, z) {
                    let origin = vec3(x as f32 * BIT, 0., z as f32 * BIT);
                    let mut b = B::ny();
                    village::draw(&mut b, world, origin, x, z, order.lod);
                    if !b.nat.tom() {
                        batches.push(Batch { origin, layer, mesh: b.nat, transparent: false, inside: false });
                    }
                }
                let Some(cell) = towns::district(layer, x, z) else {
                    continue;
                };
                let mut b = B::ny();
                let origin = vec3(x as f32 * BIT, 0., z as f32 * BIT);
                let mut panes = Nat::default();
                let mut indoors = B::ny();
                for house in cell.houses().filter(|h| owns(x, z, h.pos)) {
                    let frame = M4::flytt(house.pos - origin).mul(&M4::ry(house.yaw));
                    let start = b.nat.p.len();
                    b.med(frame, |b| {
                        modeller::towns::draw(b, house, order.lod);
                        spans::draw(b, house, order.lod);
                    });
                    if order.lod == 0 {
                        indoors.med(frame, |b| modeller::towns::dress(b, house));
                    }
                    if house.front() == towns::Front::Glass && order.lod == 0 {
                        separate_panes(&mut b.nat, start, &mut panes);
                    }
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
                if !panes.tom() {
                    batches.push(Batch {
                        origin,
                        layer,
                        mesh: panes,
                        transparent: true,
                        inside: false,
                    });
                }
                if !b.nat.tom() {
                    batches.push(Batch {
                        origin,
                        layer,
                        mesh: b.nat,
                        transparent: false,
                        inside: false,
                    });
                }
                if !indoors.nat.tom() {
                    batches.push(Batch {
                        origin,
                        layer,
                        mesh: indoors.nat,
                        transparent: false,
                        inside: true,
                    });
                }
            }
        }
    }
    batches
}

// All three vertices of a pane carry the same tag. Compact in place to
// avoid a second copy of the floors, staircase and other houses on the block.
fn separate_panes(body: &mut Nat, start: usize, out: &mut Nat) {
    let mut dst = start;
    for i in start..body.p.len() {
        if body.uv[i][1] == 12. {
            out.p.push(body.p[i]);
            out.n.push(body.n[i]);
            out.f.push(body.f[i]);
            out.uv.push(body.uv[i]);
            out.led.push(body.led[i]);
        } else {
            if dst != i {
                body.p[dst] = body.p[i];
                body.n[dst] = body.n[i];
                body.f[dst] = body.f[i];
                body.uv[dst] = body.uv[i];
                body.led[dst] = body.led[i];
            }
            dst += 1;
        }
    }
    body.p.truncate(dst);
    body.n.truncate(dst);
    body.f.truncate(dst);
    body.uv.truncate(dst);
    body.led.truncate(dst);
}

// The stone curb breaks around thin footpaths. Only the Drift carries a
// full-width plank run, since its volcanic turf has much larger triangles.
fn pavers(b: &mut B, world: &Varld, origin: Vec3, layer: Layer, a: Vec3, c: Vec3, w: f32) {
    let parts = (a.distance(c) / 3.2).ceil() as usize;
    if parts > 1 {
        for i in 0..parts {
            let at = |n: usize| a.lerp(c, n as f32 / parts as f32);
            pavers(b, world, origin, layer, at(i), at(i + 1), w);
        }
        return;
    }
    if layer == Layer::Reach && paving::draw(b, world, origin, a, c, w) {
        return;
    }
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
        let mat = if batch.transparent {
            view.court_glass.as_ref().unwrap_or(view.standing(false, lod))
        } else {
            view.standing(false, lod)
        };
        node.set_material_override(mat);
        node.set_position(v3(batch.origin));
        node.set_layer_mask(1 | 1 << (7 + batch.layer.id()));
        if batch.inside {
            node.set_visibility_range_end(INDOORS);
        }
        if lod > 0 || batch.transparent || batch.inside {
            node.set_cast_shadows_setting(
                godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF,
            );
        }
        root.add_child(&node);
    }
}

// One stop for each use, plus extra examples with different storey counts.
pub fn visits(layer: i32) -> VarArray {
    towns::atlas()
        .filter(|t| t.layer.id() as i32 == layer && !t.buildings.is_empty())
        .map(|t| {
            let mut low = t.buildings[0].pos;
            let mut high = low;
            for b in &t.buildings {
                low = low.min(b.pos);
                high = high.max(b.pos);
            }
            let stops: VarArray = choices(t).into_values().map(address).collect();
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
fn choices(
    t: &towns::Town,
) -> std::collections::BTreeMap<(u8, Use, u8, towns::Front, u32), &Building> {
    let mut choices = std::collections::BTreeMap::new();
    for b in &t.buildings {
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
        let featured = if lookouts::featured(b.seed) {
            b.seed
        } else {
            0
        };
        choices
            .entry((priority, b.kind, b.floors, b.front(), featured))
            .or_insert(b);
    }
    choices
}

fn address(b: &Building) -> Variant {
    let label = if b.seed >= 3_400_000_000 {
        match towns::room_use(b, 0) {
            _ if towns::works(b) => "Works".to_owned(),
            towns::RoomUse::Home => match b.seed / 100_000_000 {
                34 => "Courtyard house",
                35 => "Farmhouse",
                36 => "Village house",
                38 => "Croft",
                _ => "Townhouse",
            }
            .to_owned(),
            towns::RoomUse::NetLoft => "Net loft".to_owned(),
            towns::RoomUse::CountingHouse => "Counting house".to_owned(),
            towns::RoomUse::WoolHouse => "Wool house".to_owned(),
            towns::RoomUse::SeedStore => "Seed store".to_owned(),
            towns::RoomUse::CiderPress => "Cider press".to_owned(),
            towns::RoomUse::Kitchen => "Common kitchen".to_owned(),
            towns::RoomUse::Watch => "Watch house".to_owned(),
            towns::RoomUse::SongHouse => "Song house".to_owned(),
            towns::RoomUse::WakeHouse => "Wake house".to_owned(),
            other => format!("{other:?}"),
        }
    } else {
        format!("{:?}", b.kind)
    };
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

// Share the existing eight lights with fires and cave lamps. The lettering
// itself remains emissive as the player walks out of spill range.
pub const SIGN_RANGE: f32 = 6.4;
pub fn spill(p: Vec3, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
    let Some(block) = towns::parcel(p) else {
        return;
    };
    for h in block.houses().filter(|h| h.front() == towns::Front::Neon) {
        let (q, colour) = modeller::towns::shop_light(h);
        let d = p.distance(q);
        if d < 14. {
            lights.push((d, q, colour, SIGN_RANGE));
        }
    }
}

/// Chimneys with a fire under them within sight of the traveller, nearest first.
pub fn smoke(p: Vec3, reach: f32) -> Vec<(Vec3, bool)> {
    let n = (reach / BIT).ceil() as i32;
    let (x, z) = ((p.x / BIT).floor() as i32, (p.z / BIT).floor() as i32);
    let mut met = std::collections::HashSet::new();
    let mut out = vec![];
    for i in -n..=n {
        for k in -n..=n {
            let Some(cell) = towns::district(towns::Layer::at(p), x + i, z + k) else { continue };
            for h in cell.houses() {
                if met.insert(h.seed) {
                    out.extend(modeller::towns::smoke(h).map(|q| (q, h.kind == towns::Use::Forge)));
                }
            }
        }
    }
    out.retain(|(q, _)| q.distance_squared(p) < reach * reach);
    out.sort_by(|a, b| a.0.distance_squared(p).total_cmp(&b.0.distance_squared(p)));
    out.truncate(40);
    out
}

pub const LAMP_RANGE: f32 = 7.6;
/// The town house the traveller stands in or beside, and how far off it is.
pub fn room(p: Vec3) -> Option<&'static towns::Building> {
    let off = |h: &towns::Building| {
        let q = h.local(p);
        vec2(q.x.abs() - h.hx, q.z.abs() - h.hz).max(Vec2::ZERO).length()
    };
    towns::parcel(p)?
        .houses()
        .map(|h| (off(h), h))
        .filter(|(d, _)| *d < 12.)
        .min_by(|a, b| a.0.total_cmp(&b.0))
        .map(|(_, h)| h)
}

#[cfg(test)]
mod checks {
    use super::*;
    #[test]
    fn smoke_rises_from_drawn_chimneys() {
        let (mut fires, mut worst) = (0, 0.);
        for t in towns::atlas() {
            let Some(h) = t.buildings.iter().find(|h| modeller::towns::smoke(h).is_some()) else { continue };
            let q = modeller::towns::smoke(h).unwrap();
            let at = h.local(q);
            let mut b = crate::bygg::B::ny();
            modeller::towns::draw(&mut b, h, 0);
            assert!(b.nat.p.iter().any(|v| v.distance(at) < 1.1), "no flue under {at} at {h:?}");
            let clock = std::time::Instant::now();
            let near = smoke(q, 130.);
            worst = f32::max(worst, clock.elapsed().as_secs_f32() * 1000.);
            assert!(near.iter().any(|(v, _)| v.distance(q) < 0.01) || near.len() == 40);
            fires += 1;
        }
        println!("{fires} towns with fires, slowest survey {worst:.1} ms");
        assert!(fires > 50);
    }
    #[test]
    fn a_room_lamp_hangs_inside_the_house_it_lights() {
        let mut lit = 0;
        for h in towns::all().iter().flat_map(|t| &t.buildings).take(400) {
            for floor in 0..h.floors {
                let Some(q) = modeller::towns::lamplight(h, floor) else { continue };
                let v = h.local(q) - Vec3::Y * (floor as f32 * towns::STOREY);
                assert!(v.x.abs() < h.hx && v.z.abs() < h.hz && (1.9..3.0).contains(&v.y), "{v}");
                lit += 1;
            }
            let door = h.world(vec3(0., 1., 0.));
            assert_eq!(room(door).map(|r| r.seed), Some(h.seed));
        }
        assert!(lit > 200, "{lit} lamps");
    }
    #[test]
    fn only_panes_leave_the_opaque_batch() {
        let mut panes = Nat::default();
        for h in towns::all()
            .iter()
            .flat_map(|t| &t.buildings)
            .filter(|h| h.front() == towns::Front::Glass)
        {
            let mut b = B::ny();
            b.f(0xe0e0e0).lada(Vec3::ZERO, 1., 1., 1.);
            let start = b.nat.p.len();
            modeller::towns::draw(&mut b, h, 0);
            let before = b.nat.p.len() + panes.p.len();
            separate_panes(&mut b.nat, start, &mut panes);
            assert!(b.nat.p.len() > start && b.nat.uv.iter().all(|uv| uv[1] != 12.));
            assert_eq!(b.nat.p.len() + panes.p.len(), before);
            for mesh in [&b.nat, &panes] {
                let n = mesh.p.len();
                assert_eq!(
                    [mesh.n.len(), mesh.f.len(), mesh.led.len(), mesh.uv.len()],
                    [n; 4]
                );
            }
        }
        let mut n = 0;
        for h in towns::all().iter().flat_map(|t| &t.buildings) {
            if h.front() == towns::Front::Glass {
                towns::parts(h, |part| n += usize::from(part.tag == towns::Tag::Window));
            }
        }
        assert!(n > 0 && panes.p.len() == 6 * n && panes.uv.iter().all(|uv| uv[1] == 12.));
    }
}
