//! Read only the built-in, rigidly jointed GLB studies. A single mesh per
//! outfit, tool or species goes to the same MultiMesh cache as older figures.
//! No file names or geometry come from a world or a save file.
use crate::bygg::{B, GLOD, M4, Nat, RAK, TYG};
use karna::data::Sort;
use karna::{Vec3, vec3};
use serde_json::Value;

mod callings;
mod hantverkare;
pub use callings::{appearance_key, traveller_key};
pub use hantverkare::{bybo, namngiven as hantverkare, species};

pub const PIBBLE: u32 = 410;
const TRAVELER: &[u8] = include_bytes!("../../design/veyr-kit/people/Traveler.glb");
const PEOPLE: [&[u8]; 5] = [
    TRAVELER,
    include_bytes!("../../design/veyr-kit/people/Ward.glb"),
    include_bytes!("../../design/veyr-kit/people/Weaver.glb"),
    include_bytes!("../../design/veyr-kit/people/Windshot.glb"),
    include_bytes!("../../design/veyr-kit/people/Steamer.glb"),
];

pub fn invanare(namn: &str) -> Option<u32> {
    match namn {
        "@ledare_0" => Some(400), // Nella Voss
        "@ledare_1" => Some(401), // Edda Quill
        "@ledare_2" => Some(402), // Tallis Reed
        "@ledare_4" => Some(404), // Bram Oakes
        "@ledare_5" => Some(405), // Mara Finch
        _ => None,
    }
}

const DJUR: [&[u8]; 7] = [
    include_bytes!("../../design/veyr-kit/fauna/Orrumbel.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Siltwhale.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Brindlehorn.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Copperjaw.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Gullump.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Skerrick.glb"),
    include_bytes!("../../design/veyr-kit/fauna/Bellowram.glb"),
];

/// Build one mesh per group. Distant players keep the same rig and silhouette.
pub fn nat(nyckel: u32) -> Option<Nat> {
    let niva = nyckel / 1000;
    let k = nyckel % 1000;
    match k {
        0..=14 => Some(manniska((k / 3) as usize, k % 3, niva, None, None)),
        15..=74 if niva <= 2 => Some(manniska(
            ((k % 15) / 3) as usize,
            k % 3,
            niva,
            Some((k / 15 - 1) as usize),
            Some((k / 15 - 1) as usize),
        )),
        // Only the unarmoured near rig carries a visible craft pack.
        75..=99 if niva == 0 => {
            let code = (k - 75) as usize;
            Some(manniska(0, 0, 0, (code / 5).checked_sub(1), (code % 5).checked_sub(1)))
        }
        100..=114 => Some(redskap(((k - 100) / 3) as usize, (k - 100) % 3, niva)),
        153..=164 => Some(pa_ryggen(((k - 150) / 3) as usize, (k - 150) % 3, niva)),
        310..=316 => Some(djur(DJUR[(k - 310) as usize], Sort::fran((k - 300) as u8))),
        400 => Some(granne(include_bytes!(
            "../../design/veyr-kit/people/NellaVoss.glb"
        ))),
        401 => Some(granne(include_bytes!(
            "../../design/veyr-kit/people/EddaQuill.glb"
        ))),
        402 => Some(granne(include_bytes!(
            "../../design/veyr-kit/people/TallisReed.glb"
        ))),
        404 => Some(granne(include_bytes!(
            "../../design/veyr-kit/people/BramOakes.glb"
        ))),
        405 => Some(granne(include_bytes!(
            "../../design/veyr-kit/people/MaraFinch.glb"
        ))),
        PIBBLE => Some(pibble()),
        SADEL => Some(sadel()),
        _ => hantverkare::nat(k, niva == 2),
    }
}

// The limited profile of the archive: one binary buffer, local translations,
// triangle lists with u8/u16 indices, floats for position, normal and colour.
// Reject deviating exports in the tests, never geometry that is silently distorted.
struct Modell<'a> {
    json: Value,
    bytes: &'a [u8],
    origo: Vec<Vec3>,
}
fn punkt(v: &Value) -> Vec3 {
    Vec3::from_array([0, 1, 2].map(|i| v[i].as_f64().unwrap() as f32))
}
impl<'a> Modell<'a> {
    fn ny(fil: &'a [u8]) -> Self {
        assert_eq!(&fil[0..8], b"glTF\x02\0\0\0");
        let slut = 20 + u32::from_le_bytes(fil[12..16].try_into().unwrap()) as usize;
        assert_eq!(&fil[16..20], b"JSON");
        assert_eq!(&fil[slut + 4..slut + 8], b"BIN\0");
        let json: Value = serde_json::from_slice(&fil[20..slut]).unwrap();
        let noder = json["nodes"].as_array().unwrap();
        let mut origo = vec![Vec3::ZERO; noder.len()];
        fn till_varld(noder: &[Value], plats: &mut [Vec3], i: usize, p: Vec3) {
            let nod = &noder[i];
            assert!(nod["matrix"].is_null() && nod["rotation"].is_null() && nod["scale"].is_null());
            let p = if nod["translation"].is_null() {
                p
            } else {
                p + punkt(&nod["translation"])
            };
            plats[i] = p;
            if let Some(barn) = nod["children"].as_array() {
                for b in barn {
                    till_varld(noder, plats, b.as_u64().unwrap() as usize, p);
                }
            }
        }
        let rot = json["scenes"][0]["nodes"][0].as_u64().unwrap() as usize;
        till_varld(noder, &mut origo, rot, Vec3::ZERO);
        Self {
            json,
            bytes: &fil[slut + 8..],
            origo,
        }
    }

    fn led(&self, namn: &str) -> Vec3 {
        let i = self.json["nodes"]
            .as_array()
            .unwrap()
            .iter()
            .position(|v| v["name"] == namn)
            .unwrap();
        self.origo[i]
    }

    fn data(&self, access: &Value, bredd: usize, typ: u32) -> &[u8] {
        let a = &self.json["accessors"][access.as_u64().unwrap() as usize];
        let b = &self.json["bufferViews"][a["bufferView"].as_u64().unwrap() as usize];
        assert_eq!(a["componentType"], typ);
        assert!(b["byteStride"].is_null() || b["byteStride"] == bredd);
        let i = (b["byteOffset"].as_u64().unwrap_or(0) + a["byteOffset"].as_u64().unwrap_or(0))
            as usize;
        &self.bytes[i..i + bredd * a["count"].as_u64().unwrap() as usize]
    }

    fn bygg(&self, ut: &mut Nat, mut del: impl FnMut(&str, Vec3) -> Option<Del>) {
        fn xyz(b: &[u8], i: usize) -> Vec3 {
            Vec3::from_array([0, 4, 8].map(|x| {
                let j = i * 12 + x;
                f32::from_le_bytes(b[j..j + 4].try_into().unwrap())
            }))
        }
        for (i, nod) in self.json["nodes"].as_array().unwrap().iter().enumerate() {
            let Some(m) = nod["mesh"].as_u64() else {
                continue;
            };
            let Some(d) = del(nod["name"].as_str().unwrap(), self.origo[i]) else {
                continue;
            };
            for prim in self.json["meshes"][m as usize]["primitives"]
                .as_array()
                .unwrap()
            {
                assert!(prim["mode"].is_null() || prim["mode"] == 4);
                let a = &prim["attributes"];
                let p = self.data(&a["POSITION"], 12, 5126);
                let n = self.data(&a["NORMAL"], 12, 5126);
                let f = (!a["COLOR_0"].is_null()).then(|| self.data(&a["COLOR_0"], 12, 5126));
                let index = &prim["indices"];
                let kort = self.json["accessors"][index.as_u64().unwrap() as usize]["componentType"]
                    == 5121;
                let (steg, typ) = if kort { (1, 5121) } else { (2, 5123) };
                let ix = self.data(index, steg, typ);
                let mat = &self.json["materials"][prim["material"].as_u64().unwrap() as usize];
                let bas = &mat["pbrMetallicRoughness"]["baseColorFactor"];
                let bas = if bas.is_null() { Vec3::ONE } else { punkt(bas) };
                // GLB has its front anticlockwise, Godot wants it clockwise.
                for tri in ix.chunks_exact(steg * 3) {
                    for j in [0, 2 * steg, steg] {
                        let k = if kort {
                            tri[j] as usize
                        } else {
                            u16::from_le_bytes([tri[j], tri[j + 1]]) as usize
                        };
                        let v = d.transform.p(xyz(p, k) + self.origo[i]);
                        // Inverse transpose for a lengthened forearm, for example.
                        let v0 = xyz(n, k);
                        let M4 { x, y, z, .. } = d.transform;
                        let normal = (y.cross(z) * v0.x + z.cross(x) * v0.y + x.cross(y) * v0.z)
                            .normalize_or_zero();
                        let linjar = bas * f.map_or(Vec3::ONE, |f| xyz(f, k));
                        let rgb = linjar.to_array().map(|x| {
                            if x < 0.0031308 {
                                12.92 * x
                            } else {
                                1.055 * x.powf(1.0 / 2.4) - 0.055
                            }
                        });
                        let [r, g, b] = rgb;
                        let yta = d.mask(r, g, b);
                        ut.p.push(v);
                        ut.n.push(normal);
                        ut.f.push([r, g, b, 1.0]);
                        ut.uv.push([d.ben as f32, yta]);
                        ut.led.push([d.pivot.x, d.pivot.y, d.pivot.z, d.kna]);
                    }
                }
            }
        }
    }
}

const SJAL: f32 = 6.0;
pub(crate) const BRONS: f32 = 7.0;
pub(super) const VAV: f32 = 8.0;
pub(super) const PALS: f32 = 9.0;
struct Del {
    ben: i32,
    pivot: Vec3,
    kna: f32,
    transform: M4,
    yta: f32,
}
impl Del {
    fn ny(ben: i32, pivot: Vec3, transform: M4) -> Self {
        Self {
            ben,
            pivot,
            kna: -99.0,
            transform,
            yta: RAK,
        }
    }
    fn mask(&self, r: f32, g: f32, b: f32) -> f32 {
        if self.yta != VAV {
            return self.yta;
        }
        if (r - 246. / 255.).abs() < 0.01 && (g - 165. / 255.).abs() < 0.01 && b < 0.11 {
            return SJAL;
        }
        if r > 0.85 && g > 0.57 && g < 0.9 && b < 0.43 {
            return BRONS;
        }
        VAV
    }
}
fn skala(k: f32) -> M4 {
    M4 {
        x: Vec3::X * k,
        y: Vec3::Y * k,
        z: Vec3::Z * k,
        o: Vec3::ZERO,
    }
}

// The same elbow, hand and weapon mount on all clothes. The rig tells upper
// from lower arm even when a tool crosses the height of the elbow at rest.
const AXEL: Vec3 = vec3(0.20, 1.332, 0.);
const ARMBAGE: Vec3 = vec3(0.28, 1.078, 0.02);
const GREPP: Vec3 = vec3(0.319, 0.87, 0.16);
fn sida(p: Vec3, s: f32) -> Vec3 {
    vec3(p.x * s, p.y, p.z)
}

fn ledad(m: &Modell, namn: &str, sk: f32, spelare: bool) -> Del {
    let mut d = Del::ny(20, Vec3::ZERO, skala(sk));
    d.yta = VAV;
    let suffix = if namn.ends_with('R') { "R" } else { "L" };
    let s = if suffix == "R" { -1.0 } else { 1.0 };
    match namn {
        "ArmL" | "ArmR" | "ForearmL" | "ForearmR" | "HandL" | "HandR" => {
            let a = m.led(&format!("Arm{suffix}")) * sk;
            let e = m.led(&format!("Forearm{suffix}")) * sk;
            let g = m.led(&format!("Grip{suffix}")) * sk;
            let arm = namn.starts_with("Arm");
            d.ben = if s < 0. { 24 } else { 23 };
            d.pivot = if spelare { sida(AXEL, s) } else { a };
            if !arm {
                d.ben += 10;
                d.kna = if spelare { ARMBAGE.y } else { e.y };
            }
            if spelare {
                // Shear the forearm towards a shared mount and leave
                // the hand rigid. The clothes can then be mixed freely.
                let (p0, p1, q0, q1) = if arm {
                    (a, e, sida(AXEL, s), sida(ARMBAGE, s))
                } else {
                    (e, g, sida(ARMBAGE, s), sida(GREPP, s))
                };
                if namn.starts_with("Hand") {
                    d.transform.o = q1 - p1;
                } else {
                    let v = p1 - p0;
                    let delta = q1 - q0 - v;
                    let u = v / v.length_squared();
                    d.transform.x += delta * u.x * sk;
                    d.transform.y += delta * u.y * sk;
                    d.transform.z += delta * u.z * sk;
                    d.transform.o = q0 - p0 - delta * p0.dot(u);
                }
            }
        }
        "ThighL" | "ThighR" | "ShinL" | "ShinR" | "BootL" | "BootR" => {
            d.ben = if s < 0. { 21 } else { 22 };
            d.pivot = m.led(&format!("Thigh{suffix}")) * sk;
            if !namn.starts_with("Thigh") {
                d.ben += 10;
                d.kna = m.led(&format!("Shin{suffix}")).y * sk;
            }
        }
        "Head" => {
            d.ben = 25;
            d.pivot = m.led("Head") * sk;
        }
        "ScarfTail" => {
            d.ben = 26;
            d.pivot = m.led("ScarfTail") * sk;
            d.yta = SJAL;
        }
        "Hips" => d.ben = 27,
        "SailL" | "SailR" => {
            d.ben = 28;
            d.pivot = m.led(namn) * sk;
        }
        "Flask0" | "Flask1" | "Flask2" => {
            d.ben = 29;
            d.pivot = m.led(namn) * sk;
        }
        _ => (),
    }
    d
}
const HUDTON: u32 = 0xc6754b;
const HARFARG: u32 = 0x231f23;
fn manniska(
    roll: usize, niva: u32, avstand: u32, calling: Option<usize>, craft: Option<usize>,
) -> Nat {
    let mut b = B::ny();
    if avstand == 2 {
        kontur(&mut b, roll, calling);
    } else {
        let m = Modell::ny(PEOPLE[roll]);
        let sk = 0.87472 / m.led("Hips").y;
        m.bygg(&mut b.nat, |namn, _| match namn {
            "TrailPack" if craft.is_some() && roll == 0 && avstand == 0 => None,
            "Head" | "WalkingStick" | "WardHammer" | "WayShield" | "WeaverStaff" | "Plumb"
            | "WindBow" | "SteamerLadle" => None,
            _ => Some(ledad(&m, namn, sk, true)),
        });
        // Hands match the traveller even after equipping armour.
        let hud = Vec3::from_array(crate::bygg::rgb(
            [HUDTON, 0xb86945, 0xc88557, 0xd98452, 0xa85d3e][roll],
        ));
        let mal = Vec3::from_array(crate::bygg::rgb(
            calling.map_or(HUDTON, |id| callings::COAT[id]),
        ));
        for f in &mut b.nat.f {
            let c = vec3(f[0], f[1], f[2]);
            for ton in [1., 0.95] {
                if (c - hud * ton).abs().max_element() < 0.003 {
                    f[0..3].copy_from_slice(&(mal * ton).to_array());
                }
            }
        }
    }
    if let Some(id) = calling {
        callings::dress(&mut b, id, roll == 0, avstand);
    } else if avstand == 0 {
        let t = Modell::ny(TRAVELER);
        t.bygg(&mut b.nat, |namn, _| {
            (namn == "Head").then(|| ledad(&t, namn, 1., true))
        });
        // From the game camera the curls and the folded scarf show first.
        b.ben(25, t.led("Head"), -99.);
        for i in 0..11 {
            let a = i as f32 * 0.57;
            let c = vec3(
                0.102 * a.sin(),
                1.666 + 0.021 * (a * 3.).cos(),
                -0.07 + 0.067 * a.cos(),
            );
            b.f([0x30222b, 0x211c28, 0x38252b][i % 3]).mask(VAV).klot(
                c,
                vec3(0.05, 0.062, 0.052),
                1,
                0.1,
            );
        }
    } else {
        b.ben(25, vec3(0., 1.47, 0.), -99.);
        let del = if avstand == 1 { 1 } else { 0 };
        b.f(HUDTON)
            .klot(vec3(0., 1.565, 0.01), vec3(0.115, 0.125, 0.109), del, 0.);
        b.f(HARFARG).klot(
            vec3(0., 1.648, -0.032),
            vec3(0.147, 0.113, 0.138),
            del,
            0.09,
        );
        b.f(HARFARG)
            .klot(vec3(0., 1.578, -0.095), vec3(0.105, 0.11, 0.063), del, 0.);
        if avstand == 1 {
            for s in [-1., 1.] {
                b.f(0x282133).klot(
                    vec3(s * 0.042, 1.56, 0.101),
                    vec3(0.012, 0.016, 0.011),
                    0,
                    0.,
                );
            }
        }
    }
    if roll == 0 && avstand == 0 && let Some(id) = craft {
        callings::pack(&mut b, id);
    }
    if roll != 0 || avstand == 2 {
        b.ben(20, Vec3::ZERO, -99.);
        b.f(0xf6a518)
            .mask(SJAL)
            .kon(vec3(0., 1.411, 0.), 0.121, 0.111, 0.049, 9);
    }
    // The existing colours of the peoples sit on the armband. Buckles show the grade
    // in monochrome light too.
    b.ben(23, AXEL, -99.);
    let p = AXEL + vec3(0.048, -0.127, 0.01);
    b.f(0xffffff).mask(TYG).kon(p, 0.103, 0.103, 0.059, 10);
    if avstand != 2 {
        for j in 0..=niva {
            b.f([0xce8e65, 0xc8d0de, 0xffe08a][niva as usize])
                .mask(BRONS)
                .klot(
                    p + vec3(0.103, 0.03, 0.027 * (j as f32 - niva as f32 * 0.5)),
                    Vec3::splat(0.014),
                    0,
                    0.,
                );
        }
    }
    b.nat
}
/// Retain broad colour blocks, limbs and luggage at a distance.
fn kontur(b: &mut B, roll: usize, calling: Option<usize>) {
    let tunic = calling.map_or(0x3a6564, |id| callings::CLOTH[id]);
    let rock = [tunic, 0x5a5d66, 0x244864, 0x53663a, 0x652e42][roll];
    let bredd = [0.185, 0.24, 0.184, 0.185, 0.216][roll];
    b.ben(20, Vec3::ZERO, -99.);
    b.f(rock)
        .tapp(vec3(0., 0.87, 0.), (0.164, 0.119), (bredd, 0.132), 0.546);
    b.f(0x683629).lada(vec3(0., 0.94, 0.), 0.181, 0.049, 0.14);
    b.ben(27, Vec3::ZERO, -99.);
    let hem = [0.71, 0.65, 0.39, 0.69, 0.6][roll];
    b.f(rock)
        .tapp(vec3(0., hem, 0.), (0.22, 0.15), (0.17, 0.131), 0.89 - hem);
    b.ben(20, Vec3::ZERO, -99.);
    match roll {
        0 => {
            b.f(0xac8155)
                .lada(vec3(0., 1.153, -0.22), 0.175, 0.168, 0.113);
            b.f(0xceab75)
                .lada(vec3(0., 1.308, -0.237), 0.166, 0.067, 0.106);
            b.ben(26, vec3(0.07, 1.41, -0.09), -99.);
            b.f(0xf6a518).mask(SJAL).duk(
                vec3(0., 1.44, -0.1),
                vec3(0.12, 1.44, -0.09),
                vec3(0.38, 1.08, -0.32),
                vec3(0.302, 1.056, -0.32),
            );
        }
        1 => {
            b.f(0xe7ac4d).lada(vec3(0., 1.29, 0.), 0.253, 0.022, 0.145);
        }
        2 => {
            b.f(0xe9c382).lada(vec3(0., 0.48, 0.), 0.222, 0.024, 0.15);
        }
        3 => {
            for s in [-1., 1.] {
                let p = vec3(s * 0.09, 1.34, -0.13);
                b.ben(28, p, -99.);
                b.f(0x53663a).duk(
                    p,
                    vec3(s * 0.515, 1.581, -0.112),
                    vec3(s * 0.62, 1.16, -0.18),
                    vec3(s * 0.34, 0.65, -0.19),
                );
                b.f(0xedcf8b)
                    .ror(p, vec3(s * 0.515, 1.581, -0.112), 0.025, 0.018, 4);
            }
        }
        _ => {
            b.f(0x9b5630)
                .kon(vec3(0., 0.92, -0.243), 0.15, 0.227, 0.43, 6);
            b.f(0xac542c)
                .kon(vec3(0.15, 1.32, -0.22), 0.15, 0.165, 0.35, 7);
            b.f(0xe3a541)
                .kon(vec3(0.15, 1.66, -0.22), 0.165, 0.032, 0.08, 7);
        }
    }
    for (s, ben, arm) in [(1., 22, 23), (-1., 21, 24)] {
        let hof = vec3(s * 0.089, 0.871, 0.);
        let kna = vec3(s * 0.109, 0.445, 0.);
        let fot = vec3(s * 0.11, 0.065, 0.);
        b.ben(ben, hof, -99.);
        b.f(0x42343a).ror(hof, kna, 0.104, 0.079, 5);
        b.ben(ben + 10, hof, kna.y);
        b.f(0x533024).ror(kna, fot, 0.083, 0.06, 5);
        b.f(0x352325)
            .lada(fot + Vec3::Z * 0.045, 0.075, 0.065, 0.116);
        let a = sida(AXEL, s);
        let e = sida(ARMBAGE, s);
        let g = sida(GREPP, s);
        b.ben(arm, a, -99.);
        b.f(rock).ror(a, e, 0.097, 0.079, 5);
        b.ben(arm + 10, a, ARMBAGE.y);
        b.f(0x533024).ror(e, g, 0.077, 0.053, 5);
        b.f(calling.map_or(HUDTON, |id| callings::COAT[id])).klot(g, Vec3::splat(0.065), 0, 0.);
    }
}
fn granne(bytes: &[u8]) -> Nat {
    let m = Modell::ny(bytes);
    let mut n = Nat::default();
    m.bygg(&mut n, |namn, _| {
        let del = match namn {
            "BreadPaddle" | "Doorknocker" | "CityKeys" | "CoiledLine" | "Spanner" => "HandL",
            "RedLantern" | "Slate" | "Ledger" | "Hook" | "FruitBasket" => "HandR",
            _ => namn,
        };
        Some(ledad(&m, del, 1., false))
    });
    n
}

// The strap goes over the left shoulder. When both hands are free you carry
// the weapon you have equipped on your back. No invented starting stick at rest.
fn pa_ryggen(roll: usize, niva: u32, avstand: u32) -> Nat {
    let mut m = redskap(roll, niva, avstand);
    for i in 0..m.p.len() {
        let skold = m.uv[i][0] == 33.;
        let (faste, rot, ankare) = if skold {
            (vec3(0., 1.16, -0.266), M4::ry(std::f32::consts::PI), GREPP)
        } else {
            let lut = if matches!(roll, 2 | 3) { -0.75 } else { -1.68 };
            let y = if roll == 2 { 1.185 } else { 1.04 };
            (
                vec3(-0.175, y, -0.283),
                M4::rz(0.39).mul(&M4::rx(lut)),
                sida(GREPP, -1.),
            )
        };
        m.p[i] = faste + rot.v(m.p[i] - ankare);
        m.n[i] = rot.v(m.n[i]);
        m.uv[i][0] = 20.;
        m.led[i] = [0., 0., 0., -99.];
    }
    m
}

fn redskap(roll: usize, niva: u32, avstand: u32) -> Nat {
    let mut b = B::ny();
    let axel = sida(AXEL, -1.);
    let grepp = sida(GREPP, -1.);
    b.ben(34, axel, ARMBAGE.y);
    let v = match roll {
        0 => M4::rx(-1.42).v(vec3(0.045, -1., 0.)),
        1 => M4::rx(-1.68).v(vec3(-0.2, -1., 0.)),
        2 => M4::rx(0.78).y,
        3 => vec3(0., 0.74, 0.673),
        _ => M4::rx(-1.68).v(vec3(-0.343, -1., 0.)),
    };
    if avstand == 2 && roll != 3 {
        let (bak, fram) = [
            (0.22, 0.877),
            (0.16, 0.47),
            (1.122, 0.526),
            (0., 0.),
            (0.13, 0.36),
        ][roll];
        let spets = grepp + v * fram;
        b.f(0x8c5635).ror(grepp - v * bak, spets, 0.03, 0.026, 5);
        match roll {
            1 => {
                b.f(0x9396a4).mask(BRONS).lada(spets, 0.172, 0.089, 0.105);
                b.ben(33, AXEL, ARMBAGE.y);
                b.f(0x533024)
                    .ror(GREPP, GREPP + Vec3::Z * 0.12, 0.045, 0.045, 4);
                b.f(0xdd9c45).tapp(
                    GREPP + vec3(0., -0.36, 0.13),
                    (0.035, 0.04),
                    (0.19, 0.048),
                    0.65,
                );
                b.f(0x343a49).tapp(
                    GREPP + vec3(0., -0.26, 0.179),
                    (0.034, 0.011),
                    (0.145, 0.011),
                    0.5,
                );
            }
            2 => {
                b.med(M4::flytt(spets + v * 0.17).mul(&M4::rx(0.78)), |b| {
                    b.f(0xe3a541).hjul(Vec3::ZERO, 0.18, 0.047, 0.021, 8);
                    b.f(0x55ccbc)
                        .mask(GLOD)
                        .klot(Vec3::ZERO, Vec3::splat(0.062), 0, 0.);
                });
            }
            4 => {
                b.f(0xac542c)
                    .mask(BRONS)
                    .klot(spets, Vec3::splat(0.09), 0, 0.);
            }
            _ => (),
        }
        return b.nat;
    }
    // Windshot has a spear in this version, not the bow in the form study.
    if roll == 3 {
        b.f(0x714235)
            .ror(grepp - v * 0.68, grepp + v * 0.94, 0.02, 0.017, 7);
        b.f(0xb7c5d0)
            .mask(BRONS)
            .ror(grepp + v * 0.92, grepp + v * 1.24, 0.066, 0., 6);
        b.f(0xffffff).mask(TYG).duk(
            grepp + v * 0.9,
            grepp + v * 0.78,
            grepp + v * 0.78 - Vec3::Z * 0.24,
            grepp + v * 0.9 - Vec3::Z * 0.18,
        );
    } else {
        let m = Modell::ny(PEOPLE[roll]);
        m.bygg(&mut b.nat, |namn, _| {
            let (s, rot) = match namn {
                "WalkingStick" => (-1., -1.42),
                "WayShield" => (1., 0.),
                "WardHammer" | "SteamerLadle" => (-1., -1.68),
                "WeaverStaff" | "Plumb" => (-1., 0.78),
                _ => return None,
            };
            let ankare = m.led(if s > 0. || namn == "WalkingStick" {
                "GripL"
            } else {
                "GripR"
            });
            let tr = M4::flytt(sida(GREPP, s))
                .mul(&M4::rx(rot))
                .mul(&M4::flytt(-ankare));
            let mut del = Del::ny(if s < 0. { 34 } else { 33 }, sida(AXEL, s), tr);
            del.kna = ARMBAGE.y;
            del.yta = match namn {
                "Plumb" => GLOD,
                "SteamerLadle" | "WardHammer" | "WayShield" => BRONS,
                _ => VAV,
            };
            Some(del)
        });
    }
    if roll > 0 && avstand != 2 {
        for j in 0..=niva {
            let a = grepp + v * (0.092 + j as f32 * 0.037);
            b.f([0xce8e65, 0xc8d0de, 0xffe08a][niva as usize])
                .mask(BRONS)
                .ror(a, a + v * 0.018, 0.032, 0.032, 6);
        }
    }
    b.nat
}

// Start from the seat's model size. The rider's height is set by the server's Rid.
// Bellowram has a high saddle, so the horns need no scaling.
fn djur(fil: &[u8], sort: Sort) -> Nat {
    let sits = sort.def().rid.unwrap().sits;
    let m = Modell::ny(fil);
    let mut n = Nat::default();
    let body = &m.json["scenes"][0]["nodes"][0];
    let art = m.json["nodes"][body.as_u64().unwrap() as usize]["name"]
        .as_str()
        .unwrap();
    let tr = match art {
        // The tip of the fin on Siltwhale is higher than its back. Let the rider
        // sit between the two grips on the animal, in front of the fin.
        "Siltwhale" => M4::flytt(Vec3::Z * -m.led("GripL").z),
        "Bellowram" => M4::ETT,
        "Orrumbel" => M4 {
            y: Vec3::Y * sits / m.led("Perch1").y,
            ..M4::ETT
        },
        _ => M4 {
            y: Vec3::Y * sits / m.led("Seat1").y,
            o: Vec3::Z * -m.led("Seat1").z,
            ..M4::ETT
        },
    };
    m.bygg(&mut n, |namn, p| {
        let mut d = Del::ny(40, tr.p(p), tr);
        d.yta = PALS;
        let rot = match namn {
            "ForeL" | "ForeLKnee" | "ForeLHoof" | "FrontPadL" | "ElbowL" => "ForeL",
            "ForeR" | "ForeRKnee" | "ForeRHoof" | "FrontPadR" | "ElbowR" => "ForeR",
            "HindL" | "HindLKnee" | "HindLHoof" => "HindL",
            "HindR" | "HindRKnee" | "HindRHoof" => "HindR",
            "RearL" | "RearLKnee" => "RearL",
            "RearR" | "RearRKnee" => "RearR",
            "ThighL" | "KneeL" | "AnkleL" | "HindPadL" => "ThighL",
            "ThighR" | "KneeR" | "AnkleR" | "HindPadR" => "ThighR",
            "ShinL0" | "CoxaL0" => "CoxaL0",
            "ShinL1" | "CoxaL1" => "CoxaL1",
            "ShinL2" | "CoxaL2" => "CoxaL2",
            "ShinR0" | "CoxaR0" => "CoxaR0",
            "ShinR1" | "CoxaR1" => "CoxaR1",
            "ShinR2" | "CoxaR2" => "CoxaR2",
            "Neck" | "Head" | "HornL" | "HornR" | "AntlerL" | "AntlerR"
                if matches!(art, "Brindlehorn" | "Skerrick") =>
            {
                "Neck"
            }
            "Head" | "HornL" | "HornR" => "Head",
            _ => namn,
        };
        d.pivot = tr.p(m.led(rot));
        d.ben = match rot {
            "ForeL" | "CoxaL0" | "CoxaL2" => 41,
            "ForeR" | "CoxaR0" | "CoxaR2" => 42,
            "HindL" | "RearL" | "ThighL" | "CoxaL1" => 43,
            "HindR" | "RearR" | "ThighR" | "CoxaR1" => 44,
            "Neck" | "Head" => 45,
            "Tail" => 46,
            "WingL" | "FinL" => 47,
            "WingR" | "FinR" => 48,
            "MandibleL" => 49,
            "MandibleR" => 50,
            "Bellows" | "Pouch" => 51,
            _ => 40,
        };
        if (41..=44).contains(&d.ben) && rot != namn {
            let knee = tr
                .p(m.led(&match rot {
                    "ThighL" | "ThighR" => rot.replace("Thigh", "Knee"),
                    "ForeL" | "ForeR" if art == "Gullump" => rot.replace("Fore", "Elbow"),
                    _ if rot.starts_with("Coxa") => rot.replace("Coxa", "Shin"),
                    _ => format!("{rot}Knee"),
                }));
            d.kna = knee.y;
            // These joints turn about X. Carry the actual knee depth in
            // the unused X component so the lower leg stays on its hinge.
            if crate::gait::hoofed(sort) { d.pivot.x = knee.z; }
        }
        Some(d)
    });
    n
}

/// The unridden studies keep their sculpted size and joints. Joint names are
/// the sculptor's; anything unnamed here rides on the body.
pub fn wild(file: &[u8]) -> Nat {
    let m = Modell::ny(file);
    let has = |name: &str| m.json["nodes"].as_array().unwrap().iter().any(|v| v["name"] == name);
    let mut n = Nat::default();
    m.bygg(&mut n, |name, p| {
        let mut d = Del::ny(40, p, M4::ETT);
        d.yta = PALS;
        let left = name.contains('L') && !name.ends_with('R');
        let bone = |l: i32| if left { l } else { l + 1 };
        // Six-legged climbers carry their weight on alternating tripods.
        let row = name.bytes().find(u8::is_ascii_digit).map_or(1, |c| c - b'0');
        let side = if left { "L" } else { "R" };
        let (ben, root) = if name.starts_with("Fore") {
            (bone(41), format!("Fore{side}"))
        } else if name.starts_with("Hind") {
            (bone(43), format!("Hind{side}"))
        } else if ["Hip", "Knee", "Palm"].iter().any(|k| name.starts_with(k)) {
            let tripod = if row == 2 { 43 } else { 41 };
            let digit = name.bytes().any(|c| c.is_ascii_digit());
            let left = name.contains(&format!("L{row}"));
            let side = if left { "L" } else { "R" };
            let root = if digit { format!("Hip{side}{row}") } else { name.to_owned() };
            (if left { tripod } else { tripod + 1 }, root)
        } else if name.starts_with("Wing") || name.starts_with("Wrist") || name.starts_with("Fin") {
            (bone(47), format!("{}{side}", if name.starts_with("Fin") { "Fin" } else { "Wing" }))
        } else if name.starts_with("Flipper") {
            (bone(41), name.to_owned())
        } else if ["Head", "Ear", "Feeler", "Jaw", "Horn"].iter().any(|k| name.starts_with(k)) {
            (45, if has("Head") { "Head".to_owned() } else { name.to_owned() })
        } else if name.starts_with("Tail") || name.starts_with("Streamer") {
            (46, name.to_owned())
        } else {
            (40, name.to_owned())
        };
        d.ben = ben;
        if has(&root) {
            d.pivot = m.led(&root);
        }
        if (41..=44).contains(&ben) && name != root {
            let knee = [root.replace("Hip", "Knee"), format!("{}Knee{side}", &root[..4.min(root.len())])]
                .into_iter()
                .find(|k| *k != root && has(k));
            if let Some(k) = knee {
                d.kna = m.led(&k).y;
            }
        }
        Some(d)
    });
    n
}

pub const SADEL: u32 = 411;
fn sadel() -> Nat {
    let mut b = B::ny();
    b.ben(40, Vec3::ZERO, -99.);
    b.f(0x643333)
        .tapp(vec3(0., 2.22, 0.), (0.56, 0.56), (0.32, 0.36), 0.72);
    b.f(0xb65434)
        .tapp(vec3(0., 2.93, 0.), (0.36, 0.4), (0.32, 0.38), 0.14);
    for s in [-1., 1.] {
        b.f(0xe4ac4b).mask(BRONS).ror(
            vec3(0.33 * s, 3., 0.),
            vec3(0.6 * s, 2.2, 0.),
            0.04,
            0.04,
            7,
        );
        b.f(0x602932).ror(
            vec3(0.38 * s, 2.99, 0.38),
            vec3(0.38 * s, 3.21, 0.38),
            0.046,
            0.04,
            7,
        );
    }
    b.f(0xd3aa62).ror(
        vec3(-0.4, 3.21, 0.38),
        vec3(0.4, 3.21, 0.38),
        0.033,
        0.033,
        7,
    );
    b.nat
}
fn pibble() -> Nat {
    let m = Modell::ny(include_bytes!("../../design/veyr-study/Pibble.glb"));
    let mut b = B::ny();
    m.bygg(&mut b.nat, |namn, p| {
        let mut d = Del::ny(60, p, M4::ETT);
        d.ben = match namn {
            // The stone in the study has no identity and must never show
            // together with the real stone that the server has moved.
            "Stone" => return None,
            "FootL" => 61,
            "FootR" => 62,
            "PawL" => 63,
            "PawR" => 64,
            "Tail" => 65,
            "EyeL" | "EyeR" | "LightL" | "LightR" => 66,
            _ => 60,
        };
        d.yta = if namn.starts_with("Light") {
            GLOD
        } else {
            PALS
        };
        Some(d)
    });
    // Three uneven layers of fur with tips around the back. Keep the nose,
    // ears and real position of the two paws.
    b.ben(60, Vec3::ZERO, -99.);
    for i in 0..3 {
        let y = 0.11 + 0.058 * i as f32;
        for j in 0..15 {
            let a = (j as f32 - 7.) * 0.245 + 0.084 * (i % 2) as f32;
            let v = vec3(a.sin(), 0., -a.cos());
            let h = vec3(0., y, 0.);
            let r = 0.155 - (y - 0.158).abs() * 0.43;
            let r1 = vec3(v.x * 1.18, 0., v.z) * r;
            b.f([0xb94a1e, 0xd36527, 0xd87630, 0xc9531e][(i + j) % 4])
                .mask(PALS)
                .ror(
                    h + r1 * 0.83 + Vec3::Y * 0.03,
                    h + r1 * 1.16 - Vec3::Y * 0.046,
                    0.038,
                    0.,
                    5,
                );
        }
    }
    b.f(0x4c201b)
        .mask(PALS)
        .klot(vec3(0., 0.193, 0.155), vec3(0.023, 0.012, 0.009), 1, 0.);
    b.f(0xff9984)
        .mask(PALS)
        .klot(vec3(0., 0.189, 0.161), vec3(0.012, 0.005, 0.005), 0, 0.);
    b.nat
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn arkivets_nara_figurer() {
        for k in (0..15)
            .chain(100..115)
            .chain(310..317)
            .chain([400, 401, 402, 404, 405, PIBBLE, SADEL])
        {
            let n = nat(k).unwrap();
            let antal = n.p.len();
            assert!(antal >= 3 && antal % 3 == 0);
            assert_eq!(antal, n.n.len());
            assert_eq!(antal, n.f.len());
            assert_eq!(antal, n.uv.len());
            assert_eq!(antal, n.led.len());
            assert!(n.p.iter().all(|p| p.is_finite()));
            assert!(n.n.iter().all(|p| p.is_finite()));
            assert!(
                n.f.iter()
                    .flatten()
                    .all(|f| f.is_finite() && *f >= 0. && *f <= 1.001)
            );
            let (min, max) =
                n.p.iter()
                    .fold((f32::MAX, f32::MIN), |(a, b), p| (a.min(p.y), b.max(p.y)));
            eprintln!("{k}: {} tris, height {min:.3}–{max:.3}", antal / 3);
            if k < 15 {
                assert!(min.abs() < 1e-3);
                assert!((1.70..1.90).contains(&max));
                for (ben, tecken) in [(33, 1.), (34, -1.)] {
                    let avst =
                        n.p.iter()
                            .zip(n.uv.iter())
                            .filter(|(_, u)| u[0] == ben as f32)
                            .map(|(p, _)| p.distance(sida(GREPP, tecken)))
                            .fold(f32::MAX, f32::min);
                    assert!(avst < 0.06);
                }
            }
            if k == PIBBLE {
                assert!(max <= 0.35 && min.abs() < 0.01);
            }
        }
    }
    #[test]
    fn hantverkare_delar_dockans_grepp() {
        let (forsta, _) = hantverkare("Iven Pike").unwrap();
        for k in forsta..forsta + (karna::uppdrag::alla().iter().filter(|a| a.hos.is_none()).count() as u32 - 6) {
            for lod in [0, 2000] {
                let n = nat(lod + k).unwrap();
                for (ben, s) in [(33., 1.), (34., -1.)] {
                    let avst = (0..n.p.len())
                        .filter(|&i| n.uv[i][0] == ben)
                        .map(|i| n.p[i].distance(sida(GREPP, s)))
                        .fold(f32::MAX, f32::min);
                    assert!(avst < 0.06, "{k}: grepp {avst}");
                }
            }
        }
    }
    #[test]
    fn utrustning_a_07() {
        for (lod, budget) in [(0, 18000), (1000, 5000), (2000, 900)] {
            let antal = |k: u32| nat(lod + k).unwrap().p.len() / 3;
            let drakter: Vec<_> = (0..15).map(antal).collect();
            let verktyg: Vec<_> = (100..115).map(antal).collect();
            eprintln!("{lod} outfits {drakter:?}, tools {verktyg:?}");
            let vinge = crate::modeller::vinge(lod / 1000).p.len() / 3;
            let surf = crate::modeller::surfskold().p.len() / 3;
            eprintln!("Wing {vinge}, surf shield {surf}");
            for d in &drakter {
                assert!(d + vinge <= budget);
                for v in &verktyg {
                    assert!(d + v + surf <= budget);
                }
            }
        }
    }
}
