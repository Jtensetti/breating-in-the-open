//! Each island belongs to the tile containing its center. Workers
//! prepare the cliffs, turf and flowers before Godot receives the meshes.
mod cliffs;
mod far;
mod highlands;
mod keel;
mod springs;
use crate::modeller::{SEGMENT, radial};
use crate::terrang::{Order, RUTA, markfarg};
use crate::{
    Varldsvy, bar_stig,
    rita::{self, plats, v3},
};
use godot::classes::{
    MeshInstance3D, MultiMesh, MultiMeshInstance3D, geometry_instance_3d::ShadowCastingSetting,
    multi_mesh,
};
use godot::prelude::*;
use karna::brus::{brus, hash, mjuk};
use karna::kemi::Mark;
use karna::varld::*;
use karna::{Vec3, vec2, vec3};
use std::collections::HashMap;
use std::sync::OnceLock;

pub struct Himmelo {
    ground: Vec<Mark>,
    mitt: Vec3,
    p: Vec<Vec3>,
    n: Vec<Vec3>,
    f: Vec<[f32; 4]>,
    ix: Vec<i32>,
    trail: Option<Vec<f32>>,
    gras: Vec<f32>,
    grass_range: f32,
    spring: Option<springs::Run>,
}

pub fn bygg(order: Order) -> Vec<Himmelo> {
    let (under, tx, tz) = order.nyckel;
    if under {
        return vec![];
    }
    if tx.abs().max(tz.abs()) as f32 * RUTA > LOCAL_HALF + RUTA {
        return far::tiles((tx,tz));
    }
    static OGRUPPER: OnceLock<HashMap<(i32, i32), Vec<usize>>> = OnceLock::new();
    let register = OGRUPPER.get_or_init(|| {
        let mut tabell = HashMap::<_, Vec<usize>>::new();
        for (i, &(x, z, _, _)) in OAR.iter().enumerate() {
            tabell
                .entry(((x / RUTA).floor() as i32, (z / RUTA).floor() as i32))
                .or_default()
                .push(i);
        }
        tabell
    });
    register
        .get(&(tx, tz))
        .into_iter()
        .flatten()
        .map(|&i| mesh(i, order.lod == 2).0)
        .collect()
}

// The first section of the index buffer is always walkable terrain.
// Everything after it belongs to cliffs, bridges and bank props.
fn mesh(i: usize, far: bool) -> (Himmelo, usize) {
    let mut island = form(i, far);
    if i == 0 { island.spring = Some(springs::pool()); }
    let mut turf = if let Some(s) = island_spring(i) {
        springs::append(&mut island, i, s, far)
    } else {
        3 * SEGMENT * (2 * base_rings(OAR[i].3, far) - 1)
    };
    keel::append(&mut island, i, far);
    // Appended walkways and bank props use their own colour.
    island.ground.resize(island.p.len(), Mark::Tra);
    if !far {
        turf = highlands::refine(&mut island, i, turf);
    }
    (island, turf)
}

// Beyond this radius, spend vertices on the local curvature and road
// boundaries in highlands::refine instead of flat concentric bands.
// The turf, spring banks and cliff seams all index this same base grid.
fn base_rings(r: f32, far: bool) -> usize {
    if far { return 5; }
    // On the large islands the road, river and hillside passes add their
    // own samples. Keep a coarser skeleton under those adaptive cuts.
    let density = if r > 150. { 0.44 } else { 0.58 };
    ((r * density).ceil() as usize).min(108)
}

fn form(i: usize, fjarr: bool) -> Himmelo {
    let (x, z, y, r) = OAR[i];
    let ringar = base_rings(r, fjarr);
    let n = 1 + ringar * SEGMENT;
    let mut o = Himmelo {
        mitt: vec3(x, y, z),
        ground: Vec::with_capacity(n),
        p: Vec::with_capacity(n),
        n: Vec::with_capacity(n),
        f: Vec::with_capacity(n),
        ix: Vec::with_capacity(3 * SEGMENT * (2 * ringar - 1)),
        trail: None,
        gras: vec![],
        // The entire meadow shares one visibility bound. Keep it present
        // when standing on either end of a long island.
        grass_range: if r > 150. { r + 150. } else { 150. },
        spring: None,
    };
    // The center vertex is shared. The outer ring always shares angle,
    // radius and height with the cliff edge across detail levels.
    let punkt = |k: usize, j: usize| {
        if k == 0 {
            0
        } else {
            (1 + (k - 1) * SEGMENT + j % SEGMENT) as i32
        }
    };
    for k in 0..=ringar {
        for j in 0..if k == 0 { 1 } else { SEGMENT } {
            let v = radial(j);
            let dir = vec2(v.x, v.z);
            let q = dir * strandradie(i, dir) * (k as f32 / ringar as f32);
            o.p.push(vec3(q.x, 0.03 + o_relief(i, q), q.y));
            o.n.push(o_normal(i, q));
            let material = o_marktyp(i, q);
            o.ground.push(material);
            o.f.push(markfarg(material, x + q.x, z + q.y));
            if k > 0 {
                let (a, b, c, d) = (
                    punkt(k - 1, j),
                    punkt(k, j),
                    punkt(k, j + 1),
                    punkt(k - 1, j + 1),
                );
                o.ix.extend([c, b, a]);
                if k > 1 {
                    o.ix.extend([d, c, a]);
                }
            }
        }
    }
    cliffs::append(&mut o, i, fjarr);
    o.ground.resize(o.p.len(), Mark::Sten);
    if !fjarr {
        o.gras = ang(i);
    }
    o
}

fn ang(i: usize) -> Vec<f32> {
    let (x, z, _, r) = OAR[i];
    let n = (r * r * if i == 0 { 10. } else { 4.2 }).min(12500.) as usize;
    let mut b = Vec::with_capacity(n * 10);
    let galler = [vindbrunn(i), bryggbrunn(i)];
    for k in 0..n {
        let s = |q: i32| hash(k as i32 * 7 + q * 1009, i as i32 * 31 + q);
        let a = s(1) * std::f32::consts::TAU;
        let dir = vec2(a.cos(), a.sin());
        let q = dir * (s(2).sqrt() * (strandradie(i, dir) - 0.25));
        let p = vec2(x, z) + q;
        if i == 0 && bar_stig(q)
            || galler
                .iter()
                .flatten()
                .any(|g| vec2(g.x, g.z).distance_squared(p) < 3.3 * 3.3)
        {
            continue;
        }
        let tat = brus(q.x * 0.31 + x, q.y * 0.31 + z);
        if s(3) > tat * 1.24 + 0.07 || q.length_squared() < 3.3 * 3.3 {
            continue;
        }
        let mark = o_marktyp(i, q);
        if !matches!(mark, Mark::Gras | Mark::Ljung | Mark::Moss) {
            continue;
        }
        // The garden is kept short, so its walks and flowers show.
        let hojd = (0.34 + 0.73 * s(4)) * (0.76 + 0.56 * tat) * if i == 0 { 0.6 } else { 1. };
        plats(&mut b, vec3(q.x, o_relief(i, q) + 0.03, q.y), a * 9., hojd);
        let l = 0.96 + s(5) * 0.23;
        let f = markfarg(mark, p.x, p.y);
        // Let flower colonies favour one hue per island and leave the
        // worn approaches open. Use the existing grass instances.
        let colony = brus(p.x * 0.24, p.y * 0.24);
        let blomma = if s(6) < 0.08 + 0.61 * mjuk(0.54, 0.8, colony) {
            let variety = if s(7) < 0.68 { i % 3 } else { (s(8) * 3.) as usize % 3 };
            0.25 * (1 + variety) as f32
        } else {
            0.
        };
        b.extend([f[0] * l, f[1] * l, f[2] * l, blomma]);
    }
    b
}

impl Varldsvy {
    pub(super) fn himmelo(&mut self, rot: &mut Gd<Node3D>, o: Himmelo, lod: u8) {
        let p = o.mitt;
        // The turf and the cliff share one static mesh, material and bound.
        let mut m = MeshInstance3D::new_alloc();
        m.set_mesh(&rita::terrain(
            &o.p, Some(&o.n), &o.f, Some(&o.ix), o.trail.as_deref(), Some(&o.ground), None,
        ));
        m.set_material_override(if lod > 0 { &self.mark_far } else { &self.mark_mat }.as_ref().unwrap());
        m.set_layer_mask(1 | (1 << 17));
        m.set_position(v3(p));
        if lod == 2 {
            m.set_cast_shadows_setting(ShadowCastingSetting::OFF);
        }
        rot.add_child(&m);
        if let Some(run) = o.spring {
            // The garden pool is clear enough to read its real bed, like the rivers.
            let clear = self.vatten_mat.clone().filter(|_| p.y == OAR[0].2 && p.x == OAR[0].0);
            let material = clear.unwrap_or_else(|| self.spring_mat.get_or_insert_with(springs::material).clone());
            let mut water = MeshInstance3D::new_alloc();
            water.set_mesh(&rita::yta(&run.p, None, &run.f, Some(&run.ix)));
            water.set_material_override(&material);
            water.set_layer_mask(1 | (1 << 14));
            water.set_position(v3(p));
            water.set_cast_shadows_setting(ShadowCastingSetting::OFF);
            rot.add_child(&water);
        }
        if o.gras.is_empty() {
            return;
        }
        if let (Some(gm), Some(mat)) = (&self.gras_mesh, &self.gras_mat) {
            let mut mm = MultiMesh::new_gd();
            mm.set_transform_format(multi_mesh::TransformFormat::TRANSFORM_3D);
            mm.set_use_colors(true);
            mm.set_mesh(gm);
            mm.set_instance_count((o.gras.len() / 16) as i32);
            mm.set_buffer(&PackedFloat32Array::from(o.gras.as_slice()));
            let mut nod = MultiMeshInstance3D::new_alloc();
            nod.set_multimesh(&mm);
            nod.set_material_override(mat);
            nod.set_position(v3(p));
            nod.set_cast_shadows_setting(ShadowCastingSetting::OFF);
            nod.set_visibility_range_end(o.grass_range);
            rot.add_child(&nod);
        }
    }
}

#[cfg(test)]
mod prov {
    use super::*;
    use crate::modeller;
    #[test]
    fn spring_shores_carry_the_deposits_of_the_playable_banks() {
        for island in [0,19,23,48,84,111,147] {
            for far in [false,true] {
                let (o, turf) = mesh(island, far);
                assert_eq!(o.p.len(), o.ground.len());
                for &k in o.ix[..turf].iter().step_by(13) {
                    let p = o.p[k as usize];
                    assert_eq!(o.ground[k as usize], o_marktyp(island, vec2(p.x,p.z)));
                }
            }
        }
    }

    #[test]
    fn vardagsmark_och_fjarrvy_foljer_klippan() {
        for i in 0..OAR.len() {
            for fjarr in [false, true] {
                let (o, end) = mesh(i, fjarr);
                assert_eq!(o.p.len(), o.n.len());
                assert_eq!(o.p.len(), o.f.len());
                let rings = base_rings(OAR[i].3, fjarr);
                let turf = 1 + SEGMENT * rings;
                assert!(o.n[..turf].iter().all(|n| n.is_normalized() && n.y > 0.));
                for (j, p) in o.p[..turf].iter().enumerate() {
                    let q = vec2(p.x, p.z);
                    if j >= turf - SEGMENT {
                        assert!((strandradie(i, q) - q.length()).abs() < 0.001);
                        assert!((p.y - 0.03).abs() < 0.001);
                        // One rim index serves both top and wall, including the wrap.
                        let k = (j + 1 - (turf - SEGMENT)) % SEGMENT + turf - SEGMENT;
                        let seam = &o.ix[end..];
                        assert!(
                            seam.chunks_exact(3).any(|tri| {
                                tri.contains(&(j as i32)) && tri.contains(&(k as i32))
                            })
                        );
                    } else {
                        let y = o_hojd(o.mitt + *p).unwrap();
                        assert!((y - o.mitt.y - p.y + 0.03).abs() < 0.001);
                    }
                }
                let mut worst = 0_f32;
                let mut edges = HashMap::new();
                for tri in o.ix[..end].chunks_exact(3) {
                    let [a, b, c] = [0, 1, 2].map(|j| o.p[tri[j] as usize]);
                    assert!((b - a).cross(c - a).y < 0.);
                    if !fjarr {
                        let p = (a + b + c) / 3.;
                        let h = o_relief(i, vec2(p.x, p.z));
                        worst = worst.max((p.y - h - 0.03).abs());
                    }
                    for j in 0..3 {
                        let (u, v) = (tri[j], tri[(j + 1) % 3]);
                        *edges.entry((u.min(v), u.max(v))).or_insert(0) += 1;
                    }
                }
                // Banking and curvature splits must not leave T-junctions.
                assert_eq!(edges.values().filter(|&&n| n == 1).count(), SEGMENT);
                assert!(edges.values().all(|&n| n <= 2));
                if !fjarr {
                    let large = OAR[i].3 > 150.;
                    eprintln!("worst {worst:.3} island {i}, {} triangles", end / 3);
                    assert!(worst < if large { 0.5 } else { 0.25 }, "island {i}: {worst}");
                    assert!(large || end / 3 <= 14_000, "island {i}: {} triangles", end / 3);
                }
                assert_eq!(o.gras.len() % 16, 0);
                if fjarr {
                    assert!(o.gras.is_empty());
                }
            }
        }
    }

    #[test]
    fn inga_oar_under_jord_och_varje_o_tillhor_en_enda_ruta() {
        let mut rutor = std::collections::BTreeSet::new();
        for &(x, z, _, _) in &OAR {
            rutor.insert(((x / RUTA).floor() as i32, (z / RUTA).floor() as i32));
        }
        let mut mittpunkter = Vec::new();
        for (x, z) in rutor {
            assert!(
                bygg(Order {
                    nyckel: (true, x, z),
                    lod: 0
                })
                .is_empty()
            );
            for o in bygg(Order {
                nyckel: (false, x, z),
                lod: 2,
            }) {
                mittpunkter.push(o.mitt);
            }
        }
        for &(x, z, y, _) in &OAR {
            assert_eq!(
                mittpunkter.iter().filter(|&&m| m == vec3(x, y, z)).count(),
                1
            );
        }
    }

    #[test]
    fn silhuett_och_kropp_ar_lika_hoga_pa_alla_avstand() {
        for sort in [Objekt::Hydda, Objekt::Stall, Objekt::Smedja, Objekt::Torn] {
            let kropp = Obj {
                id: 1,
                sort,
                pos: Vec3::ZERO,
                s: 1.,
                rot: 0.,
            }
            .hinder()
            .unwrap();
            let fjarr = modeller::objekt(sort, 2);
            let nara = modeller::objekt(sort, 3);
            assert!(fjarr.p.len() < nara.p.len());
            for nat in [fjarr, nara] {
                let topp = nat.p.iter().map(|p| p.y).fold(0., f32::max);
                assert!(
                    (topp - kropp.y1).abs() < 0.2,
                    "{sort:?} {topp} {}",
                    kropp.y1
                );
                assert!(nat.n.iter().all(|n| n.is_finite()));
            }
        }
    }
}
