//! Run with cargo test --frozen -p klient sightlines -- --nocapture.
//! A surface-area survey at native terrain resolution. The viewport module
//! also measures framing. Both omit vegetation, other props and atmosphere.
use crate::{
    bygg::{B, Nat},
    modeller, rita,
};
use karna::{
    Vec3,
    varld::{BIT, Obj, Objekt, RAST, Varld, by, dungeon, foundry},
    vec2, vec3,
};

mod viewport;

const SAMPLES: usize = 8192;
const STEP: f32 = BIT / RAST as f32;

// Edges of the two triangles in each native terrain cell are exactly the
// grid lines in x, z and x+z. Between consecutive crossings, height above
// terrain is linear. Check every crossing, including negative coordinates.
fn clear(a: Vec3, b: Vec3, height: &impl Fn(f32, f32) -> f32) -> bool {
    let above = |p: Vec3| p.y > height(p.x, p.z);
    if !above(a) || !above(b) {
        return false;
    }
    for (from, to) in [(a.x, b.x), (a.z, b.z), (a.x + a.z, b.x + b.z)] {
        let start = (from.min(to) / STEP).floor() as i32 + 1;
        let end = (from.max(to) / STEP).ceil() as i32;
        for i in start..end {
            let t = (i as f32 * STEP - from) / (to - from);
            if !above(a.lerp(b, t)) {
                return false;
            }
        }
    }
    true
}

struct Face {
    a: Vec3,
    b: Vec3,
    c: Vec3,
    normal: Vec3,
    eye_depth: f32,
    area: f64,
}

impl Face {
    // Trace backwards from the sample so a distant eye does not cost us
    // precision near the gate. Only front faces can occlude in figur.gdshader.
    fn blocks(&self, eye: Vec3, p: Vec3) -> bool {
        let gap = self.normal.dot(self.a - p);
        if gap <= 1e-5 {
            return false;
        }
        let q = p.lerp(eye, gap / (gap + self.eye_depth));
        let inside = |a: Vec3, b: Vec3| (b - a).cross(q - a).dot(self.normal) >= 0.;
        inside(self.a, self.c) && inside(self.c, self.b) && inside(self.b, self.a)
    }

    fn sample(&self, i: usize) -> Vec3 {
        // Halton bases 2 and 3. The square root gives uniform area even on
        // narrow triangles, with no privileged vertex, edge or central ray.
        let mut n = (i + 1) as u32;
        let r = ((n.reverse_bits() as f32) / 4294967296.).sqrt();
        let mut f = 1.;
        let mut s = 0.;
        while n > 0 {
            f /= 3.;
            s += f * (n % 3) as f32;
            n /= 3;
        }
        self.a.lerp(self.b.lerp(self.c, s), r)
    }
}

#[derive(Clone, Copy, Default, Debug, PartialEq)]
pub(crate) struct Count {
    pub facing: usize,
    pub exposed: usize, // front-facing and not hidden behind the mesh itself
    pub visible: usize,
}

impl Count {
    // Compare the same view with and without terrain. Surface samples have
    // equal area, so self-occluded ornament never counts against the ridge.
    fn fraction(self) -> f64 {
        assert!(self.exposed > 0, "no exposed mesh for this view");
        self.visible as f64 / self.exposed as f64
    }
}

#[derive(Default, Debug, PartialEq)]
pub(crate) struct Survey {
    pub upper: Count,
    pub base: Count,
    pub all: Count,
    pub area_per_sample: f64,
}

pub(crate) fn survey(
    mesh: &Nat,
    object: Obj,
    eye: Vec3,
    height: impl Fn(f32, f32) -> f32,
) -> Survey {
    // Use the client's actual instance transform, relative to the object
    // origin so the tiny bell fittings retain precision in world space.
    let mut matrix = Vec::new();
    rita::plats(&mut matrix, Vec3::ZERO, -object.rot, object.s);
    let place = |p: Vec3| {
        let row = |i| vec3(matrix[i], matrix[i + 1], matrix[i + 2]).dot(p);
        vec3(row(0), row(4), row(8))
    };
    let local_eye = eye - object.pos;
    let mut faces = Vec::new();
    let mut area = 0.;
    for triangle in mesh.p.chunks_exact(3) {
        let [a, b, c] = [triangle[0], triangle[1], triangle[2]].map(place);
        // B::tri writes [a,c,b] for Godot's clockwise front face.
        let cross = (c - a).cross(b - a);
        let normal = cross.normalize_or_zero();
        let eye_depth = normal.dot(local_eye - a);
        if eye_depth > 0. {
            let weight = cross.length() as f64 * 0.5;
            area += weight;
            faces.push(Face {
                a,
                b,
                c,
                normal,
                eye_depth,
                area: weight,
            });
        }
    }
    let mut result = Survey {
        area_per_sample: area / SAMPLES as f64,
        ..Default::default()
    };
    let mut i = 0;
    let mut end = 0.;
    for (index, face) in faces.iter().enumerate() {
        end += face.area;
        // A stratified draw over accumulated face area. Spending one ray per
        // face would let small engravings outweigh the main pillars.
        while i < SAMPLES && (i as f64 + 0.5) * result.area_per_sample < end {
            let p = face.sample(i);
            i += 1;
            let exposed = !faces
                .iter()
                .enumerate()
                .any(|(j, other)| j != index && other.blocks(local_eye, p));
            let visible = exposed && clear(eye, p + object.pos, &height);
            let record = |count: &mut Count| {
                count.facing += 1;
                count.exposed += usize::from(exposed);
                count.visible += usize::from(visible);
            };
            record(&mut result.all);
            if p.y > 4. * object.s {
                record(&mut result.upper);
            } else if p.y < 2. * object.s {
                record(&mut result.base);
            }
        }
    }
    result
}

#[test]
fn old_kettle_to_bellfoundry() {
    let world = Varld::ny();
    let gate = dungeon(0);
    let origin = vec3(gate.x, 0., gate.y);
    let mut placed = None;
    world.objekt_nara(origin, 1., |o| {
        if o.sort == Objekt::Port && vec2(o.pos.x, o.pos.z).distance(gate) < 0.01 {
            assert!(placed.replace(*o).is_none());
        }
    });
    let object = placed.expect("missing Bellfoundry gate");
    let mesh = modeller::objekt(Objekt::Port, 1);
    let trail = foundry::LANE.into_iter().chain([gate]);
    let length: f32 = trail
        .clone()
        .zip(trail.skip(1))
        .map(|(a, b)| a.distance(b))
        .sum();
    let height = |x, z| world.hojd(x, z, false);
    eprintln!(
        "Gate {:?}, scale {}, yaw {:.3}, {} triangles. Samples visible/exposed/front-facing, visible surface in square metres.",
        object.pos,
        object.s,
        -object.rot,
        mesh.p.len() / 3
    );
    for station in [70, 130, 170, 210, 235, 265, 300] {
        assert!(station as f32 <= length);
        let (p, _) = foundry::on_road(by(0), gate, station as f32 / length);
        let eye = vec3(p.x, height(p.x, p.y) + 1.6, p.y);
        let report = survey(&mesh, object, eye, height);
        // The large spire belongs to the workshop, above the separate doorway.
        let spire = object.pos + Vec3::Y * 20.4;
        let crown = clear(eye, spire, &height);
        eprintln!("Workshop spire at {station} m visible above terrain: {crown}");
        assert!(crown, "lost the compass above the workshop at {station} m");
        let format = |c: Count| {
            format!(
                "{}/{}/{} ({:.1}% of exposed area, {:.2} m²)",
                c.visible,
                c.exposed,
                c.facing,
                100. * c.fraction(),
                c.visible as f64 * report.area_per_sample
            )
        };
        eprintln!(
            "{station:3} m from Old Kettle, eye {eye:.2?}: upper {}, base {}, all {}",
            format(report.upper),
            format(report.base),
            format(report.all)
        );
        assert_eq!(report.all.facing, SAMPLES);
        // First the bell above the lip, then a blind bend, then the open gate.
        let [upper, base, whole] = [report.upper, report.base, report.all].map(Count::fraction);
        let expected = match station {
            70 => upper >= 0.80 && base <= 0.05 && (0.25..=0.55).contains(&whole),
            130 => whole <= 0.05,
            170 => upper >= 0.90 && base >= 0.25 && whole >= 0.60,
            _ => upper >= 0.85 && whole >= 0.50,
        };
        assert!(expected, "lost the gate reveal at {station} m: {report:?}");
    }
}

fn panel(b: &mut B, left: f32, right: f32, z: f32) {
    b.fyr(
        vec3(left, 0., z),
        vec3(right, 0., z),
        vec3(right, 6., z),
        vec3(left, 6., z),
    );
}

const BOARD: Obj = Obj {
    sort: Objekt::Port,
    pos: Vec3::ZERO,
    s: 1.,
    rot: 0.,
    id: 0,
};
const EYE: Vec3 = Vec3::new(0., 1.6, 12.);

#[test]
fn full_partial_hidden_on_native_terrain() {
    let mut b = B::ny();
    panel(&mut b, -1., 1., 0.);
    let look = |high: f32| {
        survey(&b.nat, BOARD, EYE, |_, z| {
            (high + 1.) * (1. - (z - 6.).abs() / 2.).max(0.) - 1.
        })
    };
    let full = look(-1.);
    assert_eq!(full.all.visible, SAMPLES);
    assert!((full.area_per_sample * SAMPLES as f64 - 12.).abs() < 1e-5);
    // At half distance a 2.3 m ridge cuts this 6 m panel exactly in half.
    let half = look(2.3);
    assert_eq!(half.upper.visible, half.upper.facing);
    assert_eq!(half.base.visible, 0);
    assert!(half.all.visible.abs_diff(SAMPLES / 2) < 30, "{half:?}");
    assert_eq!(look(5.).all.visible, 0);
    // A diagonal ridge in a single cell, with both endpoints clear.
    let (a, c) = (vec3(-1.9, 1., 0.1), vec3(-0.1, 1., 1.9));
    assert!(!clear(a, c, &|x, z| 1.1 - (x + z).abs()));
    assert!(!clear(c, a, &|x, z| 1.1 - (x + z).abs()));
}

#[test]
fn front_face_yaw_scale_and_translation() {
    let mut b = B::ny();
    panel(&mut b, -1., 1., 0.);
    let object = Obj {
        pos: vec3(-7., 3., 5.),
        s: 2.,
        rot: -std::f32::consts::FRAC_PI_2,
        ..BOARD
    };
    let look = |x| survey(&b.nat, object, object.pos + vec3(x, 1.6, 0.), |_, _| 0.);
    let front = look(12.);
    assert_eq!(front.all.visible, SAMPLES);
    assert!((front.area_per_sample * SAMPLES as f64 - 48.).abs() < 0.001);
    assert!(front.base.visible.abs_diff(SAMPLES / 3) < 30);
    assert_eq!(look(-12.).all.facing, 0);
}

#[test]
fn narrow_centre_opening_survives_hidden_corners() {
    let mut b = B::ny();
    panel(&mut b, -1., 1., 0.);
    // The nearer panels at half distance hide all four corners, leaving a
    // 1 m slit on the far board. Front area = 12 + 3, exposed area = 6 + 3.
    panel(&mut b, -0.5, -0.25, 6.);
    panel(&mut b, 0.25, 0.5, 6.);
    let look = || survey(&b.nat, BOARD, EYE, |_, _| -1.);
    let result = look();
    assert_eq!(result, look());
    assert_eq!(result.all.visible, result.all.exposed);
    let area = result.area_per_sample * result.all.exposed as f64;
    assert!((area - 9.).abs() < 0.06, "visible area {area}");
}

#[test]
fn fine_engraving_does_not_outweigh_a_wide_face() {
    // Ninety-six narrow strips cover only the leftmost 5% of the panel.
    // Sloping ground cuts through its centre, hiding half of its area.
    let mut b = B::ny();
    let mut left = -1.;
    for i in 1..=96 {
        let right = -1. + 0.1 * (i as f32 / 96.);
        panel(&mut b, left, right, 0.);
        left = right;
    }
    panel(&mut b, left, 1., 0.);
    let result = survey(&b.nat, BOARD, EYE, |x, z| 3. + x - 0.5 * z);
    assert_eq!(result.all.exposed, SAMPLES);
    assert!(result.all.visible.abs_diff(SAMPLES / 2) < 40, "{result:?}");
}
