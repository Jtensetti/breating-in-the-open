//! Kite's End. Each stone exists once in the world's row. A grip moves
//! that very stone. None of the actions creates an item in a bag.
use crate::{DT, Vec2, Vec3, brus::mjuk, vec2, vec3};
use serde::{Deserialize, Serialize};

pub const AXEL: Vec3 = Vec3::new(115., 335.85, 297.);
pub const LINA: Vec3 = Vec3::new(117.25, 332.5, 297.);
/// From the axle to the striking ball. The rod carries most of the mass, so
/// the clapper swings like the shorter pendulum PULL.
pub const ARM: f32 = 2.25;
const PULL: f32 = 1.5;
const VAGG: f32 = 0.56;
const STRAND: Vec3 = Vec3::new(115., 330., 310.);
const H: f32 = 0.09;
const ANTAL: usize = 6;
const MASSA: [f32; ANTAL] = [2.4, 2.1, 2.5, 0.35, 0.41, 0.38];

#[derive(Clone, Copy, PartialEq, Debug, Serialize, Deserialize)]
pub enum Grepp {
    Ta(u8),
    Lagg(u8),
    Hang(u8),
    Lossa(u8),
}

/// What the clients concerned need to see. A player can hold one stone at
/// a time, even when two nodes hand in an intent for the same moment.
#[derive(Clone, Copy, PartialEq, Debug, Serialize, Deserialize)]
pub struct Back {
    pub pibble: Vec3,
    pub yaw: f32,
    pub stenar: [Vec3; ANTAL],
    pub bar: Option<u8>,
    pub vikt: Option<u8>,
    pub vinkel: f32,
    pub slag: u64,
    pub tid_slag: f64,
    pub styrka: f32,
    hand: [Option<u64>; ANTAL],
}

fn bo(i: usize) -> Vec3 {
    STRAND + vec3((i % 3) as f32 * 0.63 - 0.63, H, if i < 3 { 0.5 } else { -0.5 })
}
fn fot(p: Vec3) -> Vec3 { vec3(p.x, floor(p.x, p.z) + H, p.z) }

/// The bell gate stands on a brow above the lawn, and the brook spills into a
/// clear pool a hand below it. Heights count from the lawn, in island XZ.
pub const BROW: f32 = 1.5;
const POOL: Vec2 = vec2(0., 12.2);
const POOL_HALF: Vec2 = vec2(5., 3.);
pub const POOL_LEVEL: f32 = -0.14;

/// Metres from the pool's shoreline. Negative over the water.
pub fn pool_bank(q: Vec2) -> f32 {
    let d = q - POOL;
    let far = d.length();
    if far < 0.01 { return -POOL_HALF.y; }
    let a = d.y.atan2(d.x);
    let edge = far / (d / POOL_HALF).length() * (1. + 0.05 * (3. * a + 0.7).sin() + 0.03 * (5. * a).cos());
    far - edge
}
pub fn garden(q: Vec2) -> f32 {
    let bank = pool_bank(q);
    BROW * mjuk(8.2, 2.9, q.distance(vec2(-5., -3.4)))
        + POOL_LEVEL * mjuk(0.4, 0., bank) - 0.92 * mjuk(0., -1.5, bank)
}
/// Ground height on the garden side of the island, in world coordinates.
pub fn floor(x: f32, z: f32) -> f32 {
    let (ox, oz, y, _) = crate::varld::OAR[0];
    y + garden(vec2(x - ox, z - oz))
}
/// The surface of the brook or the pool below it.
pub fn water(p: Vec3) -> Option<f32> {
    if i_backen(p) { return Some(330.12); }
    let (x, z, y, _) = crate::varld::OAR[0];
    ((y - 1.5..y + 2.).contains(&p.y) && pool_bank(vec2(p.x - x, p.z - z)) < 0.).then_some(y + POOL_LEVEL)
}
fn pa_on(p: Vec3) -> bool {
    let (x, z, y, r) = crate::varld::OAR[0];
    (p.x - x).hypot(p.z - z) < r - 1. && (p.y - y).abs() < 3.
}
fn klapp(v: f32) -> Vec3 { AXEL + vec3(0., -v.cos(), v.sin()) * ARM }
fn fram(yaw: f32) -> Vec3 { vec3(yaw.sin(), 0., yaw.cos()) }

impl Default for Back {
    fn default() -> Self {
        let mut stenar = std::array::from_fn(bo);
        stenar[0] += vec3(-2.2, 0., 0.5);
        stenar[4] += vec3(3., 0., -2.4);
        Self {
            pibble: STRAND + vec3(-1., 0., -1.5), yaw: 0., stenar, bar: None,
            vikt: None, vinkel: 0., slag: 0, tid_slag: 0., styrka: 0., hand: [None; ANTAL],
        }
    }
}

impl Back {
    pub fn bar_sten(&self, id: u64) -> bool { self.hand.contains(&Some(id)) }
    fn fri(&self, i: usize) -> bool {
        self.hand[i].is_none() && self.bar != Some(i as u8) && self.vikt != Some(i as u8)
    }
    pub fn grepp(&self, id: u64, p: Vec3) -> Option<Grepp> {
        if !pa_on(p) { return None; }
        let vid_lina = p.distance(LINA) < 2.35;
        if let Some(i) = self.hand.iter().position(|&a| a == Some(id)) {
            return Some(if vid_lina && self.vikt.is_none() {
                Grepp::Hang(i as u8)
            } else {
                Grepp::Lagg(i as u8)
            });
        }
        if vid_lina && let Some(i) = self.vikt { return Some(Grepp::Lossa(i)); }
        (0..ANTAL).filter(|&i| self.fri(i) && self.stenar[i].distance(p) < 1.65)
            .min_by(|&i, &j| self.stenar[i].distance_squared(p).total_cmp(&self.stenar[j].distance_squared(p)))
            .map(|i| Grepp::Ta(i as u8))
    }
    pub fn val(&self, id: u64, p: Vec3) -> Option<&'static str> {
        self.grepp(id, p).map(|a| match a {
            Grepp::Ta(_) => "g_sten", Grepp::Lagg(_) => "g_lagg_sten",
            Grepp::Hang(_) => "g_vikt", Grepp::Lossa(_) => "g_lossa",
        })
    }

    /// The same choice again on the owning process. An old grip must never
    /// become a new grip on the neighbouring stone if someone else got there first.
    pub fn anvand(&mut self, id: u64, p: Vec3, yaw: f32, avsikt: Grepp) -> bool {
        if !yaw.is_finite() || self.grepp(id, p) != Some(avsikt) { return false; }
        match avsikt {
            Grepp::Ta(i) | Grepp::Lossa(i) => {
                if self.vikt == Some(i) { self.vikt = None; }
                self.hand[i as usize] = Some(id);
                self.folj_hand(i as usize, p, yaw);
            }
            Grepp::Lagg(i) => {
                self.hand[i as usize] = None;
                self.stenar[i as usize] = fot(p + fram(yaw) * 0.8);
            }
            Grepp::Hang(i) => {
                self.hand[i as usize] = None;
                self.vikt = Some(i);
                self.stenar[i as usize] = LINA;
            }
        }
        true
    }
    fn folj_hand(&mut self, i: usize, p: Vec3, yaw: f32) {
        self.stenar[i] = p + vec3(0., 1., 0.) + fram(yaw) * 0.52;
    }
    /// A lost grip (jumping off, disconnecting or a restart) leaves the stone at
    /// its last safe place. It gets no new identity.
    pub fn hander(&mut self, mut hand: impl FnMut(u64) -> Option<(Vec3, f32)>) {
        for i in 0..ANTAL {
            if let Some(id) = self.hand[i] {
                if let Some((p, yaw)) = hand(id).filter(|(p, yaw)| pa_on(*p) && yaw.is_finite()) {
                    self.folj_hand(i, p, yaw);
                } else {
                    self.stenar[i] = fot(self.stenar[i]);
                    self.hand[i] = None;
                }
            }
        }
    }
    fn tassar(&mut self) {
        // A stone in the wrong place comes first. If none lies wrong, follow a
        // hand with a stone. An animal with nothing stays by the real row.
        let fel = || (0..ANTAL)
            .filter(|&i| self.fri(i) && self.stenar[i].distance(bo(i)) > 0.08)
            .min_by(|&i,&j| self.stenar[i].distance_squared(self.pibble).total_cmp(&self.stenar[j].distance_squared(self.pibble)));
        let (mal, stopp, hamta) = if let Some(i) = self.bar {
            (bo(i as usize), 0.178, None)
        } else if let Some(i) = fel() {
            (self.stenar[i], 0.178, Some(i))
        } else if let Some(i) = self.hand.iter().position(Option::is_some) {
            (self.stenar[i], 0.82, None)
        } else {
            (STRAND + vec3(-1.4, 0., 0.), 0.08, None)
        };
        let d = vec3(mal.x - self.pibble.x, 0., mal.z - self.pibble.z);
        let avst = d.length();
        if avst > 0.01 { self.yaw = d.x.atan2(d.z); }
        if avst > stopp + 0.02 {
            let fart = if self.bar.is_some() { 1.1 } else { 1.8 };
            self.pibble += d / avst * (avst - stopp).min(fart * DT);
            self.pibble.y = floor(self.pibble.x, self.pibble.z);
        } else if let Some(i) = self.bar.take() {
            self.stenar[i as usize] = mal;
        } else if let Some(i) = hamta {
            self.bar = Some(i as u8);
        }
        if let Some(i) = self.bar {
            self.stenar[i as usize] = self.pibble + fram(self.yaw) * 0.178 + Vec3::Y * 0.145;
        }
    }
}

/// Count movement even when nobody sees the place. The speed stays on the server.
#[derive(Clone, Copy, Default, PartialEq, Debug, Serialize, Deserialize)]
pub struct Strand {
    pub bild: Back,
    fart: f32,
}

impl Strand {
    /// The distance swept by the air jet in this very step, with its direction.
    /// Even a clapper at rest can get a push without striking.
    pub fn vindstot(&mut self, fran: Vec3, till: Vec3, kraft: f32) -> bool {
        let v = till - fran;
        let l2 = v.length_squared();
        if l2 <= 0. || !l2.is_finite() || !kraft.is_finite() { return false; }
        let q = klapp(self.bild.vinkel);
        // Two adjoining stretches share an end point. Count only the
        // stretch that really passes the clapper's nearest point.
        let t = (q - fran).dot(v) / l2;
        if !(0.0..1.0).contains(&t) { return false; }
        let nara = fran + v * t;
        if nara.distance_squared(q) > 0.67 * 0.67 { return false; }
        let tangent = vec3(0., self.bild.vinkel.sin(), self.bild.vinkel.cos());
        self.fart += tangent.dot(v.normalize()) * kraft.clamp(0., 3.) * 3.2;
        true
    }

    pub fn steg(&mut self, tid: f64, hinder: impl Fn(Vec3) -> bool) {
        let vind = crate::varld::vind(AXEL, tid).y;
        let b = &mut self.bild;
        b.tassar();
        let massa = b.vikt.map_or(0., |i| MASSA[i as usize]);
        let (v, klang) = pendel(&mut self.fart, b.vinkel, massa, vind, hinder);
        b.vinkel = v;
        if let Some(styrka) = klang {
            b.styrka = styrka;
            b.slag += 1;
            b.tid_slag = tid;
        }
    }
}

// Torque about a free axis. The force in the line depends only on the load,
// never on the name of the object. Tell metal contact from a braking body.
fn pendel(fart: &mut f32, v: f32, massa: f32, vind: f32, hinder: impl Fn(Vec3) -> bool) -> (f32, Option<f32>) {
    let g = crate::kropp::G;
    let moment = -g / PULL * v.sin() + 3.7 * vind * vind.abs() + g * massa * 0.55 / (2. * PULL * PULL);
    *fart = (*fart + moment * DT).clamp(-5., 5.) * (-1.25 * DT).exp();
    let ny = v + *fart * DT;
    let kant = ny.clamp(-VAGG, VAGG);
    if hinder(klapp(kant)) {
        *fart = 0.;
        return (v, None);
    }
    if ny != kant {
        let anslag = fart.abs();
        *fart *= -0.29;
        return (kant, (anslag > 0.4).then_some((anslag / 3.).min(1.)));
    }
    (ny, None)
}

const EYE: Vec2 = Vec2::new(120., 307.);

pub fn i_backen(p: Vec3) -> bool {
    let (x, z, y, radius) = crate::varld::OAR[0];
    (p.z - EYE.y).abs() <= 1.5 && (y - 1.5..y + 2.).contains(&p.y)
        && vec2(p.x - x, p.z - z).length_squared() <= radius * radius
}

/// An upwelling divides at the eye, then accelerates towards each curved lip.
/// This is the water's velocity. The controller handles ice, depth and support.
/// The clapper and Pibble's shoreline stones do not operate a sluice.
pub fn brook_current(p: Vec3) -> Vec2 {
    if !i_backen(p) {
        return Vec2::ZERO;
    }
    let (_, z, _, radius) = crate::varld::OAR[0];
    let edge = (radius * radius - (p.z - z).powi(2)).sqrt();
    let x = p.x - EYE.x;
    let run = ((x.abs() - 27.) / (edge - 27.)).clamp(0., 1.);
    let speed = (0.78 + 0.37 * run) * (x / 0.65).clamp(-1., 1.);
    vec2(speed, 0.)
}

#[cfg(test)]
mod prov {
    use super::*;
    #[test]
    fn both_arms_run_from_the_eye_to_the_curved_island_edge() {
        let (x, z, y, radius) = crate::varld::OAR[0];
        let eye = vec3(EYE.x, y + 0.12, EYE.y);
        assert_eq!(brook_current(eye), Vec2::ZERO);
        for off in [Vec3::Y * 20., -Vec3::Y * 330., Vec3::Z * 1.51, -Vec3::Z * 1.51] {
            assert_eq!(brook_current(eye + off), Vec2::ZERO);
        }
        // Every cross-section used by the water sheet and both curtains.
        for row in 0..=24 {
            let bank = EYE.y - 1.5 + row as f32 * 0.125;
            let end = (radius * radius - (bank - z).powi(2)).sqrt();
            for side in [-1., 1.] {
                let at = |d: f32| vec3(x + d * side, y + 0.12, bank);
                let mut previous = 0.;
                for i in 1..=200 {
                    let p = at((end - 0.001) * i as f32 / 200.);
                    let v = brook_current(p);
                    assert_eq!(v.y, 0.);
                    assert!(side * v.x > 0. && side * v.x >= previous);
                    assert_eq!(crate::varld::o_hojd(p), Some(y));
                    previous = side * v.x;
                }
                assert!((previous - 1.15).abs() < 0.001);
                assert_eq!(brook_current(at(end + 0.001)), Vec2::ZERO);
                assert!(crate::varld::o_hojd(at(end + 0.001)).is_none());
            }
        }
    }

    #[test]
    fn the_gate_stands_on_a_brow_above_a_pool_you_can_wade() {
        let ground = |x: f32, z: f32| crate::varld::o_yta(x, z).unwrap();
        assert!((ground(AXEL.x, AXEL.z) - 330. - BROW).abs() < 0.01);
        assert_eq!(LINA.y - ground(LINA.x, LINA.z), 1.);
        // The stone path up is a walk, and the brook keeps its level bed.
        for i in 0..40 {
            let z = 297. + i as f32 * 0.2;
            assert!((ground(115., z) - ground(115., z + 0.2)).abs() < 0.2 * 0.45, "{z}");
        }
        for i in 0..60 { assert_eq!(ground(90. + i as f32, 308.5), 330.); }
        let mid = vec3(120., ground(120., 312.), 312.);
        let depth = water(mid).unwrap() - mid.y;
        assert!((0.7..1.).contains(&depth), "{depth}");
        assert_eq!(water(vec3(120., 330., 317.)), None);
        assert_eq!(water(STRAND), None, "the bell pull swings back to dry grass");
        assert_eq!(water(mid - Vec3::Y * 300.), None);
        // Walk in between the boulders and out by the brook, on the bed all the way.
        use crate::{instans::Rum, kropp::{Indata, Kropp, MANNISKA, Omgivning, steg}, varld::Varld};
        let world = Varld::ny();
        let mut k = Kropp { pos: vec3(119.6, 330., 317.), ork: MANNISKA.maxork, ..Default::default() };
        let mut deepest = 0_f32;
        for i in 0..30 * 12 {
            let o = Omgivning { varld: &world, rum: &Rum::Varld, tid: 40. + i as f64 / 30., extra: &[], falt: &|_, _| None, borta: &|_| false };
            steg(&mut k, &MANNISKA, &Indata { dir: vec2(0., -1.), ..Default::default() }, &o, false, DT);
            assert!((k.pos.y - floor(k.pos.x, k.pos.z)).abs() < 0.2, "{k:?}");
            deepest = deepest.min(k.pos.y - 330.);
            if k.pos.z < 308.7 { break; }
        }
        assert!(deepest < -0.9 && k.pos.z < 308.7, "{deepest} {k:?}");
    }

    fn kor(s: &mut Strand, n: usize, t: f64) {
        for i in 0..n { s.steg(t + i as f64 * DT as f64, |_| false); }
    }

    #[test]
    fn stoten_maste_traffa_och_den_kan_blockeras() {
        let q = klapp(0.);
        let mut s = Strand::default();
        assert!(!s.vindstot(q - Vec3::Z, q, 1.));
        assert!(!s.vindstot(q + Vec3::Y, q + Vec3::Y + Vec3::Z, 1.));
        assert!(s.vindstot(q, q + Vec3::Z, 1.));
        let mut bromsad = s;
        kor(&mut s, 40, 0.);
        assert_eq!(s.bild.slag, 1);
        assert!(s.bild.styrka > 0.);
        assert!(s.bild.tid_slag > 0.);
        bromsad.steg(0., |_| true);
        kor(&mut bromsad, 1800, 0.);
        assert_eq!(bromsad.bild.slag, 0);
        // A push at right angles along the axis gives no torque.
        let mut sida = Strand::default();
        assert!(sida.vindstot(q, q + Vec3::X, 2.));
        kor(&mut sida, 1800, 0.);
        assert_eq!(sida.bild.slag, 0);
    }

    #[test]
    fn lasten_styr_och_den_gar_att_ta_tillbaka() {
        for i in 0..ANTAL {
            let mut s = Strand::default();
            let p = s.bild.stenar[i];
            assert!(s.bild.anvand(4, p, 0., Grepp::Ta(i as u8)));
            assert_eq!(s.bild.val(4, LINA), Some("g_vikt"));
            assert!(s.bild.anvand(4, LINA, 0., Grepp::Hang(i as u8)));
            kor(&mut s, 120, 0.);
            assert_eq!(s.bild.slag > 0, MASSA[i] > 2., "last {} kg", MASSA[i]);
            assert_eq!(s.bild.stenar[i], LINA);
            assert!(s.bild.anvand(7, LINA, 0., Grepp::Lossa(i as u8)));
            assert!(s.bild.bar_sten(7));
            assert_eq!(s.bild.vikt, None);
        }
    }

    #[test]
    fn samtidiga_grepp_agande_och_aterhamtning() {
        let mut s = Strand::default();
        let p = s.bild.stenar[1];
        let val = s.bild.grepp(4, p).unwrap();
        assert!(!s.bild.anvand(4, p + Vec3::Y * 300., 0., val));
        assert!(s.bild.anvand(4, p, 0., val));
        assert!(!s.bild.anvand(5, p, 0., val));
        assert!(!s.bild.anvand(4, p, 0., val));
        assert_eq!(s.bild.val(4, p), Some("g_lagg_sten"));
        s.bild.hander(|_| Some((p + Vec3::X * 5., 0.)));
        assert!(s.bild.stenar[1].distance(p) > 5.);
        s.bild.hander(|_| None);
        assert!(!s.bild.bar_sten(4));
        let mut sett = false;
        for i in 0..1800 {
            s.steg(i as f64 * DT as f64, |_| false);
            if let Some(n) = s.bild.bar {
                sett = true;
                let q = s.bild.stenar[n as usize];
                assert!((q.distance(s.bild.pibble) - 0.178_f32.hypot(0.145)).abs() < 0.001);
                assert!(!s.bild.anvand(4, q, 0., Grepp::Ta(n)));
            }
        }
        assert!(sett);
        assert_eq!(s.bild.stenar, std::array::from_fn(bo));
        assert_eq!(s.bild.bar, None);
        let b = postcard::to_allocvec(&crate::proto::TillKlient::Back(s.bild)).unwrap();
        assert!(b.len() < 200);
        assert_eq!(postcard::from_bytes::<crate::proto::TillKlient>(&b).unwrap(), crate::proto::TillKlient::Back(s.bild));
    }
}
