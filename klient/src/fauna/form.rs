//! Shapes shared by the wildlife. Forward is +Z and the animal's left is +X,
//! as in design/veyr-kit/fauna. Every part hangs from one of the joints that
//! `fauna()` in figur.gdshader moves, so a whole herd is one draw call.
use crate::bygg::{B, GLOD};
use crate::kit::PALS;
use karna::{Vec3, vec3};

pub const X: Vec3 = Vec3::X;
pub const Y: Vec3 = Vec3::Y;
pub const Z: Vec3 = Vec3::Z;
pub const BODY: i32 = 40;
pub const HEAD: i32 = 45;
pub const TAIL: i32 = 46;
/// Sheen of ice, shell and crystal in figur.gdshader.
pub const GLASS: f32 = 14.0;
const NO_KNEE: f32 = -99.;

pub fn mix(a: u32, b: u32, t: f32) -> u32 {
    let c = |s: u32| {
        let (a, b) = ((a >> s & 255) as f32, (b >> s & 255) as f32);
        ((a + (b - a) * t.clamp(0., 1.)).round() as u32) << s
    };
    c(16) | c(8) | c(0)
}

pub fn joint(b: &mut B, bone: i32, at: Vec3) {
    b.ben(bone, at, NO_KNEE);
}

/// A triangle that always faces `out`.
pub fn face(b: &mut B, p: Vec3, q: Vec3, r: Vec3, out: Vec3) {
    if (q - p).cross(r - p).dot(out) >= 0. {
        b.tri(p, q, r)
    } else {
        b.tri(p, r, q)
    }
}

/// One folded, leaf-shaped tuft. The coats are laid from these, back to front.
pub fn tuft(b: &mut B, root: Vec3, dir: Vec3, out: Vec3, len: f32, width: f32) {
    let d = dir.normalize_or(Y);
    let side = d.cross(out).normalize_or(X) * width;
    let belly = root + d * len * 0.42;
    let ridge = belly + out * width * 0.42;
    let tip = root + d * len + out * width * 0.12;
    face(b, root, belly - side, ridge, out);
    face(b, root, ridge, belly + side, out);
    face(b, belly - side, tip, ridge, out);
    face(b, ridge, tip, belly + side, out);
}

/// Both faces of a thin fan: fins, ears, wings and the vanes of a quill.
pub fn fan(b: &mut B, hub: Vec3, rim: &[Vec3]) {
    for w in rim.windows(2) {
        b.tri(hub, w[0], w[1]);
        b.tri(hub, w[1], w[0]);
    }
}

pub struct Coat {
    pub rows: usize,
    pub around: usize,
    pub len: f32,
    pub top: u32,
    pub low: u32,
}
/// Tufts over an ellipsoid. They lie along the back and sag down the flanks.
pub fn coat(b: &mut B, c: Vec3, r: Vec3, k: Coat) {
    for i in 0..k.rows {
        let z = 0.80 - 1.62 * i as f32 / (k.rows.max(2) - 1) as f32;
        let ring = (1. - z * z).max(0.05).sqrt();
        for j in 0..k.around {
            let a = (j as f32 + 0.5 * (i % 2) as f32) / k.around as f32 * std::f32::consts::TAU;
            let unit = vec3(a.sin() * ring, a.cos() * ring, z);
            if unit.y < -0.80 {
                continue;
            }
            let out = (unit / r).normalize();
            let sag = -Y * (0.35 + 0.55 * (1. - unit.y.max(0.)));
            let along = -Z + sag;
            let dir = (along - out * along.dot(out)).normalize_or(-Z);
            let shade = 0.5 - 0.5 * unit.y + if (i + j) % 3 == 0 { 0.14 } else { -0.05 };
            b.f(mix(k.top, k.low, shade)).mask(PALS);
            let len = k.len * (0.85 + 0.3 * ((i * 5 + j * 3) % 4) as f32 / 3.);
            let root = c + unit * r * 0.97 - dir * len * 0.3;
            tuft(b, root, dir + out * 0.17, out, len, len * 0.36);
        }
    }
}

pub fn eye(b: &mut B, at: Vec3, out: Vec3, r: f32, iris: u32, fine: bool) {
    let o = out.normalize();
    b.f(0x17131c).klot(at, Vec3::splat(r), 0, 0.);
    if !fine {
        return;
    }
    let s = o.cross(Y).normalize_or(X);
    let u = s.cross(o);
    let mut disc = |colour: u32, size: f32, lift: f32, mask: f32, n: usize, shift: Vec3| {
        let c = at + o * r * lift + shift;
        b.f(colour).mask(mask);
        for i in 0..n {
            let p = |k: usize| {
                let a = k as f32 / n as f32 * std::f32::consts::TAU;
                c + (s * a.cos() + u * a.sin()) * r * size
            };
            face(b, c, p(i), p(i + 1), o);
        }
    };
    disc(iris, 0.66, 0.86, 0., 7, Vec3::ZERO);
    disc(0x120e16, 0.38, 0.95, 0., 6, Vec3::ZERO);
    disc(0xfff8e8, 0.17, 1.0, GLOD, 4, (u + s * 0.8) * r * 0.27);
}

pub struct Leg {
    pub bone: i32,
    pub hip: Vec3,
    pub knee: Vec3,
    pub foot: Vec3,
    pub thick: f32,
    pub colour: u32,
    pub hoof: u32,
    /// Half width of the paw. Zero gives a tapered hoof.
    pub paw: f32,
}
pub fn leg(b: &mut B, l: Leg, fine: bool) {
    // The spare X of the hip carries the depth of the knee for pose 11.
    let pivot = vec3(l.knee.z, l.hip.y, l.hip.z);
    let n = if fine { 6 } else { 4 };
    b.ben(l.bone, pivot, NO_KNEE);
    b.f(l.colour)
        .mask(PALS)
        .ror(l.hip, l.knee, l.thick * 1.25, l.thick * 0.72, n);
    b.ben(l.bone, pivot, l.knee.y);
    let ankle = l.foot + Y * l.thick * 0.9;
    b.f(mix(l.colour, l.hoof, 0.35))
        .mask(PALS)
        .ror(l.knee, ankle, l.thick * 0.74, l.thick * 0.52, n);
    b.f(l.hoof);
    if l.paw > 0. {
        let size = vec3(l.paw, l.thick * 0.55, l.paw * 1.35);
        b.klot(l.foot + Y * size.y * 0.8 + Z * l.paw * 0.4, size, 0, 0.);
    } else {
        b.tapp(
            l.foot,
            (l.thick * 0.78, l.thick * 0.92),
            (l.thick * 0.5, l.thick * 0.56),
            l.thick * 1.1,
        );
    }
}

/// Four-legged animals. Everything that sets one species apart is added after.
pub struct Beast {
    pub body: Vec3,
    pub height: f32,
    pub legs: (f32, f32, f32),
    pub thick: f32,
    pub paw: f32,
    pub head: Vec3,
    pub skull: Vec3,
    pub muzzle: (f32, f32),
    pub neck: f32,
    pub ears: (f32, f32),
    pub tail: (f32, f32),
    pub eyes: f32,
    pub top: u32,
    pub low: u32,
    pub mask: u32,
    pub hoof: u32,
    pub iris: u32,
    pub fur: f32,
}
pub fn beast(b: &mut B, k: &Beast, fine: bool) {
    let c = Y * k.height;
    joint(b, BODY, c);
    let sub = u32::from(fine);
    b.f(mix(k.top, k.low, 0.4)).mask(PALS).klot(c, k.body, sub, 0.02);
    // The belly is lighter and keeps the underside readable from the ground.
    b.f(k.low).mask(PALS).klot(
        c - Y * k.body.y * 0.24,
        k.body * vec3(0.90, 0.80, 0.90),
        sub,
        0.01,
    );
    if k.fur > 0. {
        let (rows, around) = if fine { (6, 11) } else { (4, 6) };
        let len = if fine { k.fur } else { k.fur * 1.7 };
        coat(b, c, k.body, Coat { rows, around, len, top: k.top, low: k.low });
    }
    let (spread, fore, hind) = k.legs;
    for (bone, s, z) in [(41, 1., fore), (42, -1., fore), (43, 1., hind), (44, -1., hind)] {
        let hip = vec3(s * spread, k.height - k.body.y * 0.25, z);
        let bend = if z > 0. { 0.03 } else { -0.07 } * k.height;
        leg(
            b,
            Leg {
                bone,
                hip,
                knee: vec3(s * spread, hip.y * 0.5, z + bend),
                foot: vec3(s * spread, 0., z),
                thick: k.thick,
                colour: mix(k.top, k.low, 0.3),
                hoof: k.hoof,
                paw: k.paw,
            },
            fine,
        );
    }
    let base = c + vec3(0., k.body.y * 0.30, k.body.z * 0.66);
    joint(b, HEAD, base);
    let n = if fine { 7 } else { 5 };
    b.f(mix(k.top, k.low, 0.22))
        .mask(PALS)
        .ror(base - Z * k.neck * 0.4, k.head, k.neck, k.skull.x * 0.8, n);
    if fine && k.fur > 0. {
        // Overlapping tufts hide the seam between neck and shoulder.
        for i in 0..9 {
            let a = (i as f32 / 8. - 0.5) * 4.6;
            let out = vec3(a.sin(), a.cos(), 0.25).normalize();
            let at = base.lerp(k.head, 0.12 + 0.3 * (i % 2) as f32) + out * k.neck * 0.86;
            b.f(mix(k.top, k.low, 0.5 - 0.5 * out.y)).mask(PALS);
            tuft(b, at, -Z - Y * 0.5 + out * 0.3, out, k.fur * 1.1, k.fur * 0.42);
        }
    }
    b.f(k.top).mask(PALS).klot(k.head, k.skull, sub, 0.01);
    let (long, wide) = k.muzzle;
    let nose = k.head + vec3(0., -k.skull.y * 0.28, k.skull.z * 0.70);
    b.f(k.mask)
        .mask(PALS)
        .ror(nose, nose + vec3(0., -long * 0.22, long), wide, wide * 0.68, n);
    b.f(0x2b2029).klot(
        nose + vec3(0., -long * 0.22 + wide * 0.36, long + wide * 0.1),
        vec3(wide * 0.42, wide * 0.30, wide * 0.24),
        0,
        0.,
    );
    for s in [-1., 1.] {
        if k.eyes > 0. {
            let out = vec3(s * 0.84, 0.18, 0.52).normalize();
            let at = k.head + out * k.skull * 0.93;
            // Pale cheeks under the eye carry the expression at a distance.
            b.f(k.mask).mask(PALS);
            tuft(
                b,
                at + vec3(0., -k.eyes * 0.9, k.eyes * 0.4),
                vec3(s * 0.5, -0.3, -1.),
                out,
                k.skull.z * 0.95,
                k.eyes * 0.75,
            );
            eye(b, at, out, k.eyes, k.iris, fine);
        }
        if k.ears.0 > 0. {
            let at = k.head + vec3(s * k.skull.x * 0.62, k.skull.y * 0.70, -k.skull.z * 0.2);
            ear(b, at, vec3(s * 0.45, 1., -0.25), k.ears, k.top, k.mask);
        }
    }
    let rump = c + vec3(0., k.body.y * 0.36, -k.body.z * 0.93);
    joint(b, TAIL, rump);
    if k.tail.0 > 0. {
        b.f(mix(k.top, k.low, 0.2)).mask(PALS);
        let tip = rump + vec3(0., -k.tail.0 * 0.45, -k.tail.0 * 0.86);
        b.ror(rump, rump.lerp(tip, 0.75), k.tail.1, k.tail.1 * 0.8, 5);
        for i in 0..if fine { 5 } else { 2 } {
            let a = i as f32 * 1.257;
            let out = vec3(a.sin(), a.cos(), 0.);
            b.f(if i % 2 == 0 { k.top } else { k.low }).mask(PALS);
            tuft(
                b,
                rump.lerp(tip, 0.45) + out * k.tail.1 * 0.5,
                tip - rump,
                out,
                k.tail.0 * 0.62,
                k.tail.1 * 1.5,
            );
        }
    }
}

pub fn ear(b: &mut B, at: Vec3, dir: Vec3, (len, width): (f32, f32), outer: u32, inner: u32) {
    let d = dir.normalize();
    let side = d.cross(Z).normalize_or(X) * width;
    let mid = at + d * len * 0.42;
    let tip = at + d * len;
    b.f(outer).mask(PALS);
    let back = mid - Z * width * 0.55;
    for (p, q) in [(at, mid - side), (mid - side, tip), (tip, mid + side), (mid + side, at)] {
        face(b, p, q, back, -Z + (p + q - mid * 2.) * 0.2);
    }
    b.f(inner).mask(PALS);
    let front = mid - Z * width * 0.18;
    for (p, q) in [(at, mid - side), (mid - side, tip), (tip, mid + side), (mid + side, at)] {
        face(b, p, q, front, Z);
    }
}

pub struct Wing {
    pub root: Vec3,
    pub span: f32,
    pub chord: f32,
    pub feathers: usize,
    pub sweep: f32,
    /// How far the wing folds back along the flank on the ground, in radians.
    pub fold: f32,
    pub top: u32,
    pub tip: u32,
}
pub fn wings(b: &mut B, w: &Wing) {
    for (bone, s) in [(47, 1.), (48, -1.)] {
        let root = vec3(w.root.x * s, w.root.y, w.root.z);
        b.ben(bone, root, if w.fold > 0. { w.fold } else { NO_KNEE });
        let end = root + vec3(s * w.span, 0., -w.sweep);
        let wrist = root.lerp(end, 0.42) + Z * w.chord * 0.16;
        b.f(w.top).mask(PALS);
        // A short, thick arm carries the coverts. The flight feathers fan
        // from it and leave gaps toward the tip.
        fan(b, root + Z * w.chord * 0.16, &[
            wrist,
            root.lerp(end, 0.6) - Z * w.chord * 0.10,
            root.lerp(end, 0.36) - Z * w.chord * 0.42,
            root - Z * w.chord * 0.52,
        ]);
        for i in 0..w.feathers {
            let t = i as f32 / (w.feathers - 1).max(1) as f32;
            let at = if t < 0.55 { root.lerp(wrist, t / 0.55) } else { wrist };
            let angle = 0.12 + 1.38 * t.powf(1.5);
            let dir = vec3(s * angle.sin(), 0., -angle.cos());
            let len = w.chord * (0.85 + 0.25 * t) + w.span * 0.52 * t * t;
            let side = dir.cross(Y).normalize() * (w.chord * 0.17 + w.span * 0.035);
            let at = at - Y * 0.004 * i as f32;
            b.f(mix(w.top, w.tip, 0.15 + 0.85 * t)).mask(PALS);
            fan(b, at, &[at + dir * len * 0.62 - side, at + dir * len, at + dir * len * 0.62 + side]);
        }
    }
}

pub struct Bird {
    pub body: Vec3,
    pub height: f32,
    pub head: Vec3,
    pub skull: f32,
    pub beak: (f32, f32),
    pub tail: (f32, usize),
    pub top: u32,
    pub low: u32,
    pub bill: u32,
    pub iris: u32,
}
pub fn bird(b: &mut B, k: &Bird, fine: bool) {
    let c = Y * k.height;
    let sub = u32::from(fine);
    joint(b, BODY, c);
    b.f(mix(k.top, k.low, 0.5)).mask(PALS).klot(c, k.body, sub, 0.01);
    let (rows, around) = if fine { (5, 9) } else { (3, 6) };
    coat(b, c, k.body, Coat { rows, around, len: k.body.z * 0.52, top: k.top, low: k.low });
    for (bone, s) in [(43, 1.), (44, -1.)] {
        let hip = vec3(s * k.body.x * 0.45, k.height - k.body.y * 0.7, 0.);
        joint(b, bone, hip);
        let foot = vec3(hip.x, 0.012, 0.);
        b.f(k.bill).ror(hip, foot, k.body.x * 0.075, k.body.x * 0.06, 4);
        for a in [-0.6f32, 0., 0.6, std::f32::consts::PI] {
            let toe = vec3(a.sin(), 0., a.cos()) * k.body.z * 0.42;
            b.ror(foot, foot + toe, k.body.x * 0.06, 0., 3);
        }
    }
    joint(b, HEAD, c + vec3(0., k.body.y * 0.5, k.body.z * 0.6));
    b.f(mix(k.top, k.low, 0.3)).mask(PALS).ror(
        c + vec3(0., k.body.y * 0.3, k.body.z * 0.45),
        k.head,
        k.skull * 0.95,
        k.skull * 0.7,
        6,
    );
    b.f(k.top).mask(PALS).klot(k.head, Vec3::splat(k.skull), sub, 0.01);
    let bill = k.head + vec3(0., -k.skull * 0.12, k.skull * 0.72);
    b.f(k.bill)
        .ror(bill, bill + vec3(0., -k.beak.0 * 0.16, k.beak.0), k.beak.1, 0., 5);
    for s in [-1., 1.] {
        let out = vec3(s * 0.88, 0.16, 0.46).normalize();
        eye(b, k.head + out * k.skull * 0.88, out, k.skull * 0.30, k.iris, fine);
    }
    let rump = c + vec3(0., k.body.y * 0.1, -k.body.z * 0.8);
    joint(b, TAIL, rump);
    for i in 0..k.tail.1 {
        let a = (i as f32 / (k.tail.1.max(2) - 1) as f32 - 0.5) * 0.85;
        let dir = vec3(a.sin(), -0.10, -a.cos());
        let side = dir.cross(Y).normalize() * k.tail.0 * 0.11;
        b.f(mix(k.top, k.low, (i % 2) as f32 * 0.6)).mask(PALS);
        fan(b, rump, &[
            rump + dir * k.tail.0 * 0.7 - side,
            rump + dir * k.tail.0,
            rump + dir * k.tail.0 * 0.7 + side,
        ]);
    }
}

/// A swimming body from nose to tail. The shader bends it along its length,
/// which the spare knee value of the body joint carries.
pub struct Fish<'a> {
    pub len: f32,
    pub height: f32,
    /// Half width and half height at even steps from nose to tail root.
    pub hull: &'a [(f32, f32)],
    pub top: u32,
    pub low: u32,
    pub fin: u32,
    pub tail: (f32, f32),
    pub iris: u32,
    pub eye: f32,
}
pub fn fish(b: &mut B, k: &Fish, fine: bool) {
    b.ben(BODY, Y * k.height, k.len);
    let sides = if fine { 8 } else { 5 };
    let at = |i: usize| k.len * (0.5 - i as f32 / (k.hull.len() - 1) as f32);
    let p = |i: usize, j: usize| {
        let a = (j % sides) as f32 / sides as f32 * std::f32::consts::TAU;
        let (w, h) = k.hull[i];
        vec3(a.sin() * w, k.height + a.cos() * h, at(i))
    };
    for i in 0..k.hull.len() - 1 {
        for j in 0..sides {
            let mid = (p(i, j) + p(i + 1, j + 1)) * 0.5;
            let out = vec3(mid.x, mid.y - k.height, 0.);
            let a = (j as f32 + 0.5) / sides as f32 * std::f32::consts::TAU;
            b.f(mix(k.top, k.low, 0.5 - 0.62 * a.cos())).mask(PALS);
            face(b, p(i, j), p(i + 1, j), p(i + 1, j + 1), out);
            face(b, p(i, j), p(i + 1, j + 1), p(i, j + 1), out);
        }
    }
    let root = vec3(0., k.height, -k.len * 0.5);
    b.f(k.fin).mask(PALS);
    fan(b, root + Z * k.len * 0.05, &[
        root + vec3(0., k.tail.1, -k.tail.0),
        root + vec3(0., k.tail.1 * 0.25, -k.tail.0 * 0.62),
        root + vec3(0., -k.tail.1 * 0.25, -k.tail.0 * 0.62),
        root + vec3(0., -k.tail.1 * 0.8, -k.tail.0 * 0.94),
    ]);
    let head = k.hull[1];
    for s in [-1., 1.] {
        let out = vec3(s, 0.25, 0.15).normalize();
        let e = vec3(s * head.0 * 0.9, k.height + head.1 * 0.3, at(1));
        eye(b, e, out, k.eye, k.iris, fine);
        b.f(k.fin).mask(PALS);
        let f = vec3(s * k.hull[2].0 * 0.9, k.height - k.hull[2].1 * 0.3, at(2));
        fan(b, f, &[
            f + vec3(s * k.len * 0.11, -k.len * 0.02, -k.len * 0.05),
            f + vec3(s * k.len * 0.09, -k.len * 0.05, -k.len * 0.13),
            f + vec3(0., -k.len * 0.01, -k.len * 0.08),
        ]);
    }
}

/// A jointed leg for crawlers. `i` alternates the tripod that carries weight.
pub fn crawl(b: &mut B, left: bool, i: usize, hip: Vec3, knee: Vec3, foot: Vec3, r: f32, paint: (u32, f32)) {
    let bone = match (left, i % 2 == 0) {
        (true, true) => 41,
        (true, false) => 43,
        (false, true) => 42,
        (false, false) => 44,
    };
    joint(b, bone, hip);
    b.f(paint.0).mask(paint.1).ror(hip, knee, r, r * 0.8, 4);
    b.ben(bone, hip, knee.y);
    b.f(paint.0).mask(paint.1).ror(knee, foot, r * 0.8, r * 0.25, 4);
}
