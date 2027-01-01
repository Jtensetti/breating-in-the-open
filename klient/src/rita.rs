//! Helps to hand triangles and instances over to Godot.
use crate::bygg::Nat;
use godot::classes::mesh::{ArrayType, PrimitiveType};
use godot::classes::multi_mesh::TransformFormat;
use godot::classes::{ArrayMesh, Material, MultiMesh, MultiMeshInstance3D, Node3D};
use godot::prelude::*;
use karna::{Vec2, Vec3};

pub fn v3(p: Vec3) -> Vector3 { Vector3::new(p.x, p.y, p.z) }
pub fn g3(p: Vector3) -> Vec3 { Vec3::new(p.x, p.y, p.z) }
fn pv(p: &[Vec3]) -> PackedVector3Array { p.iter().map(|&p| v3(p)).collect() }
fn pf(f: &[[f32; 4]]) -> PackedColorArray { f.iter().map(|c| Color::from_rgba(c[0], c[1], c[2], c[3])).collect() }
fn tom() -> VarArray { let mut a = VarArray::new(); a.resize(ArrayType::MAX.ord() as usize, &Variant::nil()); a }

pub fn nat(n: &Nat) -> Gd<ArrayMesh> { nat_far(n, None) }
/// `far` is drawn instead of `n` beyond some forty metres. Loose leaves need it,
/// since thinning them leaves a bare tree.
pub fn nat_far(n: &Nat, far: Option<&Nat>) -> Gd<ArrayMesh> {
    let (near, mut both) = (n.p.len(), n.clone());
    if let Some(f) = far {
        both.p.extend(&f.p); both.n.extend(&f.n); both.f.extend(&f.f); both.uv.extend(&f.uv); both.led.extend(&f.led);
    }
    let n = &both;
    // Corners that agree on everything are drawn once.
    let mut seen = std::collections::HashMap::with_capacity(n.p.len());
    let mut keep = Vec::with_capacity(n.p.len());
    let ix: Vec<i32> = (0..n.p.len()).map(|i| {
        let all = [&n.p[i].to_array()[..], &n.n[i].to_array(), &n.f[i], &n.uv[i], &n.led[i]];
        let key: Vec<u32> = all.into_iter().flatten().map(|v| v.to_bits()).collect();
        *seen.entry(key).or_insert_with(|| { keep.push(i); keep.len() as i32 - 1 })
    }).collect();
    let pick = |v: &[Vec3]| keep.iter().map(|&i| v3(v[i])).collect::<PackedVector3Array>();
    let mut a = tom();
    a.set(ArrayType::VERTEX.ord() as usize, &pick(&n.p).to_variant());
    a.set(ArrayType::NORMAL.ord() as usize, &pick(&n.n).to_variant());
    a.set(ArrayType::INDEX.ord() as usize, &PackedInt32Array::from(&ix[..near]).to_variant());
    // The colour lies in CUSTOM1, because COLOR is multiplied by each figure's own colour before the shader sees it
    a.set(ArrayType::CUSTOM1.ord() as usize, &keep.iter().flat_map(|&i| n.f[i]).map(|c| (c * 255.0) as u8).collect::<PackedByteArray>().to_variant());
    a.set(ArrayType::TEX_UV.ord() as usize, &keep.iter().map(|&i| Vector2::new(n.uv[i][0], n.uv[i][1])).collect::<PackedVector2Array>().to_variant());
    a.set(ArrayType::CUSTOM0.ord() as usize, &keep.iter().flat_map(|&i| n.led[i]).collect::<PackedFloat32Array>().to_variant());
    // The engine thins the mesh by what a pixel can show at its distance, and
    // by more when huvud.gd raises the viewport's threshold on a slow machine.
    // CUSTOM0 as four floats: format 7 at position 13
    let mut m = godot::classes::ImporterMesh::new_gd();
    if ix.len() > near && ix.len() - near < near {
        let lods = vdict! { 0.06 => &PackedInt32Array::from(&ix[near..]) };
        m.add_surface_ex(PrimitiveType::TRIANGLES, &a).lods(&lods).flags(7 << 13).done();
    } else {
        m.add_surface_ex(PrimitiveType::TRIANGLES, &a).flags(7 << 13).done();
        m.generate_lods(25.0, 60.0, &VarArray::new());
    }
    m.get_mesh().unwrap()
}
pub fn yta(p: &[Vec3], n: Option<&[Vec3]>, f: &[[f32; 4]], ix: Option<&[i32]>) -> Gd<ArrayMesh> {
    yta_med_stig(p, n, f, ix, None)
}
pub fn yta_med_stig(p: &[Vec3], n: Option<&[Vec3]>, f: &[[f32; 4]], ix: Option<&[i32]>, trail: Option<&[f32]>) -> Gd<ArrayMesh> {
    terrain(p, n, f, ix, trail, None, None)
}

// Eight unit vectors distinguish the beds. At a shared edge, interpolation
// fades both textures and cannot introduce an unrelated third one. UV2
// still belongs to the survey's road wear, and colour alpha to molten rock.
fn substrate(m: karna::kemi::Mark) -> Vector2 {
    use karna::kemi::Mark::*;
    const D: f32 = std::f32::consts::FRAC_1_SQRT_2;
    match m {
        Sten => Vector2::new(1., 0.),
        Grus => Vector2::new(D, D),
        Sand => Vector2::new(0., 1.),
        Jord => Vector2::new(-D, D),
        Lera => Vector2::new(-1., 0.),
        Torv => Vector2::new(-D, -D),
        Gras => Vector2::new(0., -1.),
        Mineral => Vector2::new(D, -D),
        _ => Vector2::ZERO,
    }
}

/// How long a loose bed stays dark after a shower, against peat. Rock and turf only take a film.
pub fn soak(m: karna::kemi::Mark) -> f32 {
    use karna::kemi::Mark::*;
    if matches!(m, Grus | Sand | Jord | Lera | Torv) { m.chemistry().wet / Torv.chemistry().wet } else { 0. }
}

/// `soaks` is the soak of each point before the beds were split by cell, so
/// that the dark of a shower fades from one bed into the next.
pub fn terrain(p: &[Vec3], n: Option<&[Vec3]>, f: &[[f32; 4]], ix: Option<&[i32]>, trail: Option<&[f32]>, ground: Option<&[karna::kemi::Mark]>, soaks: Option<&[f32]>) -> Gd<ArrayMesh> {
    let mut a = tom();
    if let Some(beds) = ground {
        debug_assert_eq!(beds.len(), p.len());
        let uv = beds.iter().copied().map(substrate).collect::<PackedVector2Array>();
        a.set(ArrayType::TEX_UV.ord() as usize, &uv.to_variant());
    }
    if trail.is_some() || ground.is_some() {
        debug_assert!(trail.is_none_or(|t| t.len() == p.len()) && soaks.is_none_or(|s| s.len() == p.len()));
        let dark = |k: usize| soaks.map(|s| s[k]).or(ground.map(|g| soak(g[k]))).unwrap_or(0.);
        let uv = (0..p.len()).map(|k| Vector2::new(trail.map_or(0., |t| t[k]), dark(k))).collect::<PackedVector2Array>();
        a.set(ArrayType::TEX_UV2.ord() as usize, &uv.to_variant());
    }
    a.set(ArrayType::VERTEX.ord() as usize, &pv(p).to_variant());
    let upp: Vec<Vec3>; let n = match n { Some(n) => n, None => { upp = vec![Vec3::Y; p.len()]; &upp } };
    a.set(ArrayType::NORMAL.ord() as usize, &pv(n).to_variant());
    a.set(ArrayType::COLOR.ord() as usize, &pf(f).to_variant());
    if let Some(ix) = ix { a.set(ArrayType::INDEX.ord() as usize, &PackedInt32Array::from(ix).to_variant()); }
    let mut m = ArrayMesh::new_gd();
    if !p.is_empty() { m.add_surface_from_arrays(PrimitiveType::TRIANGLES, &a); }
    m
}
/// The air of a hall. UV2 is how far a corner stands out from an axis that the shader turns to the eye.
pub fn air(m: &crate::halls::air::Air) -> Gd<ArrayMesh> {
    let two = |v: &[[f32; 2]]| v.iter().map(|q| Vector2::new(q[0], q[1])).collect::<PackedVector2Array>();
    let mut a = tom();
    a.set(ArrayType::VERTEX.ord() as usize, &pv(&m.p).to_variant());
    a.set(ArrayType::NORMAL.ord() as usize, &pv(&m.n).to_variant());
    a.set(ArrayType::COLOR.ord() as usize, &pf(&m.f).to_variant());
    a.set(ArrayType::TEX_UV.ord() as usize, &two(&m.uv).to_variant());
    a.set(ArrayType::TEX_UV2.ord() as usize, &two(&m.wide).to_variant());
    let mut mesh = ArrayMesh::new_gd();
    if !m.p.is_empty() { mesh.add_surface_from_arrays(PrimitiveType::TRIANGLES, &a); }
    mesh
}
/// Direction (yaw), size and place as twelve numbers.
pub fn plats(b: &mut Vec<f32>, p: Vec3, yaw: f32, s: f32) { let (si, c) = yaw.sin_cos(); b.extend([c * s, 0.0, si * s, p.x, 0.0, s, 0.0, p.y, -si * s, 0.0, c * s, p.z]); }

/// All figures of the same form are drawn in a single call.
pub struct Grupp {
    pub mm: Gd<MultiMesh>, pub nod: Gd<MultiMeshInstance3D>, pub buf: Vec<f32>, tak: usize,
    bounds: (Vec3, Vec3),
}
pub const TAL: usize = 20;

// Retain the original bounds for local groups, including the static meshes
// with hand-set boxes. Dynamic groups can travel beyond the old coast.
const LOCAL_BOX: Vec3 = Vec3::new(4000., 2000., 4000.);
fn batch_bounds(buf: &[f32], current: (Vec3, Vec3)) -> (Vec3, Vec3) {
    let (mut lo, mut hi) = (Vec3::splat(f32::MAX), Vec3::splat(f32::MIN));
    for instance in buf.chunks_exact(TAL) {
        let origin = Vec3::new(instance[3], instance[7], instance[11]);
        lo = lo.min(origin);
        hi = hi.max(origin);
    }
    // Leave room for animated poses, mounts and particles. Additional slack
    // avoids a spatial index update every frame as the group moves.
    let margin = Vec3::splat(128.);
    if (lo - margin).cmpge(current.0).all() && (hi + margin).cmple(current.1).all() {
        current
    } else {
        (lo - 2. * margin, hi + 2. * margin)
    }
}
impl Grupp {
    pub fn ny(foralder: &mut Gd<Node3D>, mesh: &Gd<ArrayMesh>, mat: &Gd<Material>, skugga: bool) -> Self {
        let mut mm = MultiMesh::new_gd();
        mm.set_transform_format(TransformFormat::TRANSFORM_3D); mm.set_use_colors(true); mm.set_use_custom_data(true); mm.set_mesh(mesh);
        let mut nod = MultiMeshInstance3D::new_alloc();
        nod.set_multimesh(&mm); nod.set_material_override(mat);
        nod.set_custom_aabb(Aabb::new(v3(-LOCAL_BOX), v3(2. * LOCAL_BOX)));
        if !skugga { nod.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); }
        foralder.add_child(&nod);
        Grupp { mm, nod, buf: vec![], tak: 0, bounds: (-LOCAL_BOX, LOCAL_BOX) }
    }
    pub fn lagg(&mut self, p: Vec3, yaw: f32, s: f32, farg: [f32; 4], egen: [f32; 4]) { plats(&mut self.buf, p, yaw, s); self.buf.extend(farg); self.buf.extend(egen); }
    /// Set the figure last added on sloping ground. Uprights stay upright and
    /// everything level follows the slope, given as rise per metre east and south.
    pub fn on_slope(&mut self, slope: Vec2) {
        let row = self.buf.len() - TAL;
        for k in [0, 2] {
            self.buf[row + 4 + k] += slope.x * self.buf[row + k] + slope.y * self.buf[row + 8 + k];
        }
    }
    /// Independent vertical scale keeps a strike's height correct over
    /// uneven ground without moving its horizontal boundaries.
    pub fn place_upright(&mut self, p: Vec3, yaw: f32, width: f32, height: f32, colour: [f32; 4], pose: [f32; 4]) {
        let start = self.buf.len();
        self.lagg(p, yaw, width, colour, pose);
        self.buf[start + 5] = height;
    }
    pub fn skicka(&mut self) {
        let n = self.buf.len() / TAL;
        if n > self.tak { self.tak = n.next_power_of_two().max(8); self.mm.set_instance_count(self.tak as i32); }
        self.mm.set_visible_instance_count(n as i32);
        if n > 0 {
            // Exclude the zero-filled reserve capacity from the bounds.
            let (lo, hi) = batch_bounds(&self.buf, self.bounds);
            if (lo, hi) != self.bounds {
                self.nod.set_custom_aabb(Aabb::new(v3(lo), v3(hi - lo)));
                self.bounds = (lo, hi);
            }
            self.buf.resize(self.tak * TAL, 0.0);
            self.mm.set_buffer(&PackedFloat32Array::from(self.buf.as_slice()));
        }
        self.buf.clear();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn crossing_two_beds_never_paints_a_third() {
        use karna::kemi::Mark::*;
        let beds = [Sten, Lera, Jord, Sand, Grus, Gras, Torv, Mineral];
        for a in beds {
            let code = substrate(a);
            assert!((code.length_squared() - 1.).abs() < 0.0001);
            for b in beds {
                if a != b { assert!(code.dot(substrate(b)) < 0.72); }
            }
        }
        assert_eq!(substrate(Lava), Vector2::ZERO);
    }

    #[test]
    fn culling_follows_live_instances_on_remote_tiles_and_back() {
        let local = (-LOCAL_BOX, LOCAL_BOX);
        let mut buf = vec![];
        let p = Vec3::new(-399_900., 322., 399_000.);
        for origin in [p, p + Vec3::Z * 300.] {
            plats(&mut buf, origin, 0., 1.);
            buf.extend([0.; 8]);
        }
        let remote = batch_bounds(&buf, local);
        assert!(remote.0.z > 398_000. && remote.1.z > 399_300.);
        assert!(remote.0.x < p.x && remote.1.x < -399_000.);
        buf[3] += 1.;
        assert_eq!(batch_bounds(&buf, remote), remote);
        let home = batch_bounds(&[0.; TAL], remote);
        assert!(home.0.cmplt(Vec3::ZERO).all() && home.1.cmpgt(Vec3::ZERO).all());
        assert_eq!(batch_bounds(&[0.; TAL], local), local);
    }
}
