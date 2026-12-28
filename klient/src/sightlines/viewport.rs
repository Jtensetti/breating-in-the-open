//! Replay saved follow-camera transforms without a GPU. Each object gets
//! its own depth buffer. Count each covered sample only once, then cast
//! from the camera to its nearest surface across the native terrain.
//! Opaque reference meshes only. This excludes every *other* object.
use super::{
    B, BOARD, Nat, Obj, Objekt, Varld, Vec3, clear, foundry, modeller, panel, rita, vec2, vec3,
};
use serde_json::Value;

struct Camera {
    eye: Vec3,
    basis: [Vec3; 3],
    near: f32,
    far: f32,
    focal: f32,
    size: [usize; 2],
}

impl Camera {
    fn recorded(row: &Value) -> Self {
        let v = |a: &Value| Vec3::from_array(serde_json::from_value(a.clone()).unwrap());
        let dim = if row["rendered"] == true {
            "pixels"
        } else {
            "viewport"
        };
        let size = [0, 1].map(|i: usize| row[dim][i].as_f64().unwrap() as usize);
        let half_angle = row["fov_deg"].as_f64().unwrap().to_radians() * 0.5;
        let extent = size[row["keep_aspect"].as_u64().unwrap() as usize];
        assert_eq!(row["projection"], 0);
        Self {
            eye: v(&row["camera_m"]),
            basis: [0, 1, 2].map(|i: usize| v(&row["basis_columns"][i])),
            near: row["near_m"].as_f64().unwrap() as f32,
            far: row["far_m"].as_f64().unwrap() as f32,
            focal: (extent as f64 * 0.5 / half_angle.tan()) as f32,
            size,
        }
    }

    fn measure(&self, mesh: &Nat, object: Obj, height: impl Fn(f32, f32) -> f32) -> (usize, usize) {
        let [w, h] = self.size;
        let [right, up, back] = self.basis;
        let mid = vec2(w as f32, h as f32) * 0.5;
        let mut matrix = Vec::new();
        rita::plats(&mut matrix, object.pos - self.eye, -object.rot, object.s);
        let transform = |p: Vec3| {
            let at = |i| vec3(matrix[i], matrix[i + 1], matrix[i + 2]).dot(p) + matrix[i + 3];
            let q = vec3(at(0), at(4), at(8));
            // Positive Z is depth here, and screen Y increases downwards.
            vec3(q.dot(right), -q.dot(up), -q.dot(back))
        };
        let mut depth = vec![0.0f32; w * h];
        for tri in mesh.p.chunks_exact(3) {
            let [a, b, c] = [tri[0], tri[1], tri[2]].map(transform);
            // Clip before dividing by Z, including when standing inside a gate.
            let mut poly = [Vec3::ZERO; 4];
            let mut n = 0;
            for (p, q) in [(a, b), (b, c), (c, a)] {
                if p.z >= self.near {
                    poly[n] = p;
                    n += 1;
                }
                if (p.z >= self.near) != (q.z >= self.near) {
                    poly[n] = p.lerp(q, (self.near - p.z) / (q.z - p.z));
                    n += 1;
                }
            }
            for i in 2..n {
                let verts = [poly[0], poly[i - 1], poly[i]];
                let [a, b, c] = verts.map(|p| mid + p.truncate() * (self.focal / p.z));
                let area = (b - a).perp_dot(c - a);
                if area <= 1e-8 {
                    continue;
                } // Godot front faces are clockwise.
                let lo = a.min(b).min(c).floor();
                let hi = a.max(b).max(c).ceil();
                for y in lo.y as usize..(hi.y as usize).min(h) {
                    for x in lo.x as usize..(hi.x as usize).min(w) {
                        let p = vec2(x as f32 + 0.5, y as f32 + 0.5);
                        let weights = vec3(
                            (b - p).perp_dot(c - p),
                            (c - p).perp_dot(a - p),
                            (a - p).perp_dot(b - p),
                        );
                        if weights.min_element() < 0.0 {
                            continue;
                        }
                        // Reciprocal depth is affine in screen space.
                        // Relative interpolation preserves a constant depth
                        // exactly even at the last row touching the ground.
                        let [a, b, c] = verts.map(|p| 1.0 / p.z);
                        let inv = a + (weights.y * (b - a) + weights.z * (c - a)) / area;
                        depth[y * w + x] = depth[y * w + x].max(inv);
                    }
                }
            }
        }
        let (mut exposed, mut visible) = (0, 0);
        for (i, inv) in depth.into_iter().enumerate() {
            if inv < 1.0 / self.far {
                continue;
            }
            let p = (vec2((i % w) as f32 + 0.5, (i / w) as f32 + 0.5) - mid) / self.focal;
            let target = self.eye + (right * p.x - up * p.y - back) / inv;
            exposed += 1;
            visible += usize::from(clear(self.eye, target, &height));
        }
        (visible, exposed)
    }
}

#[test]
fn wall_covers_half_the_frame_and_repeated_faces_count_once() {
    let mut b = B::ny();
    panel(&mut b, -6., 6., 0.);
    panel(&mut b, -6., 6., 0.);
    let camera = Camera {
        eye: vec3(0., 3., 6.),
        basis: [Vec3::X, Vec3::Y, Vec3::Z],
        near: 0.1,
        far: 100.,
        size: [100, 100],
        focal: 50.,
    };
    assert_eq!(camera.measure(&b.nat, BOARD, |_, _| -1.), (5000, 5000));
    // The projected ground runs through the centres at y = 62.5.
    // The 37 rows from 25.5 to 61.5 clear it. A tangent ray does not.
    assert_eq!(camera.measure(&b.nat, BOARD, |_, _| 1.5), (3700, 5000));
    assert_eq!(camera.measure(&b.nat, BOARD, |_, _| 1.49), (3800, 5000));
    let behind = Obj {
        pos: Vec3::Z * 7.,
        ..BOARD
    };
    assert_eq!(camera.measure(&b.nat, behind, |_, _| -1.), (0, 0));
    let clipped = Obj {
        pos: Vec3::Z * 5.,
        rot: 1.2,
        ..BOARD
    };
    let (seen, total) = camera.measure(&b.nat, clipped, |_, _| -1.);
    assert!(seen > 0 && seen <= 10000 && seen == total);
}

#[test]
fn replay_measured_approaches_from_both_directions() {
    let world = Varld::ny();
    let props = foundry::SPILL.map(|point| {
        let mut candidate = None;
        world.objekt_nara(vec3(point.x, 0., point.y), 1., |obj| {
            if obj.sort == Objekt::Spill && vec2(obj.pos.x, obj.pos.z).distance(point) < 0.01 {
                assert!(candidate.replace(*obj).is_none());
            }
        });
        candidate.expect("missing roadside clue")
    });
    let mut rows = 0;
    for file in ["foundry-camera.jsonl", "reverse-camera.jsonl"] {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../docs/stage2")
            .join(file);
        for line in std::fs::read_to_string(path).unwrap().lines() {
            let row: Value = serde_json::from_str(line).unwrap();
            let camera = Camera::recorded(&row);
            let name = row["name"].as_str().unwrap();
            let station = row["trigger_m"].as_u64().unwrap();
            let target = match station {
                104 => 0,
                170 | 208 | 235 => 1,
                256 => 2,
                _ => continue,
            };
            let obj = props[target];
            let mesh = modeller::objekt(Objekt::Spill, 16 + target as u32);
            let (visible, alone) = camera.measure(&mesh, obj, |x, z| world.hojd(x, z, false));
            eprintln!(
                "POSE {name} site {target} {visible}/{alone} over terrain, {} samples in frame",
                camera.size.iter().product::<usize>()
            );
            // The headless display negotiated a square logical size. Replay
            // the same transform at 16:9 without implying a GPU capture.
            assert_eq!(row["keep_aspect"], 1);
            let wide = Camera {
                size: [1280, 720],
                focal: camera.focal * 720. / camera.size[1] as f32,
                ..camera
            };
            let (seen, projected) = wide.measure(&mesh, obj, |x, z| world.hojd(x, z, false));
            eprintln!("WIDE {name} site {target} {seen}/{projected} over terrain");
            if name.contains("foundry") && matches!(station, 104 | 208 | 256) {
                assert!(seen > 0, "wide inspection lost its subject at {name}");
                assert!(visible > 0, "inspection lost its subject at {name}");
            }
            rows += 1;
        }
    }
    assert_eq!(rows, 20);
}
