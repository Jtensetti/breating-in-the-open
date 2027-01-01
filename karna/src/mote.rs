//! Places that a body must hold on to. The same answer for human, companion and robot.
use crate::instans::Instans;
use crate::kemi::{El, Handelse, RANKA, TRA, Tillstand, paverka};
use crate::kropp::knapp;
use crate::varld::Hinder;
use crate::{DT, Vec3};
use serde::{Deserialize, Serialize};

pub const NARA: f32 = 1.9;
const TAPPAR: f32 = 2.6;
/// Hands are enough for one thing at a time.
pub const SLAPPER: u16 =
    knapp::SLAG | knapp::FYLL | knapp::BRUKA | knapp::PARERA | knapp::RULLA | knapp::HOPP;
const MJUKT: f32 = 0.24;
const LUFTTID: f32 = 8.0;
const INANDNING: f32 = 24.0;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Grepp {
    Ta(u8),
    Slapp(u8),
    Lossa,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Order {
    Hall(u8),
    Fanga,
    Slapp,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Nytt {
    Inget,
    Lossnade,
    Het,
    Kilad,
    Reste,
    Fri,
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Vagn {
    pub fran: Vec3,
    pub till: Vec3,
    pub post: Vec3,
    pub lage: f32,
    pub fart: f32,
    pub hetta: f32,
    pub rep: bool,
    pub kilad: bool,
    pub rep_st: Tillstand,
    pub axel_st: Tillstand,
}
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Degel {
    pub behov: u8,
    pub oppen: bool,
    pub luft: f32,
    pub kvar: f32,
}
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub enum Vad {
    Vagn(Vagn),
    Degel(Degel),
}
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Mote {
    pub plats: [Vec3; 4],
    pub hand: [u64; 4],
    antal: u8,
    pub klar: bool,
    pub vad: Vad,
}

impl Vagn {
    pub fn pos(&self) -> Vec3 {
        self.fran.lerp(self.till, self.lage)
    }
    fn axel(&self) -> Vec3 {
        self.pos() + Vec3::Y * 0.8
    }
    fn lina(&self) -> Vec3 {
        self.post + Vec3::Y * 1.6
    }
}
impl Mote {
    pub fn ny(i: &Instans) -> Option<Self> {
        let r = |k, j| i.mitt(k, j);
        let (plats, antal, vad) = match i.mall {
            0 => (
                [r(11, 23), r(13, 26), Vec3::ZERO, Vec3::ZERO],
                2,
                Vad::Vagn(Vagn {
                    fran: r(12, 23),
                    till: r(12, 26),
                    post: r(14, 23),
                    lage: 0.0,
                    fart: 0.0,
                    hetta: 0.0,
                    rep: true,
                    kilad: false,
                    rep_st: Default::default(),
                    axel_st: Default::default(),
                }),
            ),
            4 => (
                [r(5, 10), r(17, 10), r(5, 14), r(17, 14)],
                4,
                Vad::Degel(Degel {
                    behov: 2,
                    oppen: false,
                    luft: 0.0,
                    kvar: 0.0,
                }),
            ),
            _ => return None,
        };
        Some(Mote {
            plats,
            hand: [0; 4],
            antal,
            klar: false,
            vad,
        })
    }
    pub fn antal(&self) -> usize {
        self.antal as usize
    }
    pub fn haller(&self, id: u64) -> Option<u8> {
        (0..self.antal())
            .find(|&k| id != 0 && self.hand[k] == id)
            .map(|k| k as u8)
    }
    pub fn hallna(&self) -> usize {
        self.hand.iter().filter(|h| **h != 0).count()
    }
    pub fn spelare_haller(&self) -> bool {
        self.hand.iter().any(|h| *h != 0 && h >> 62 == 0)
    }
    pub fn bunden(&self) -> bool {
        matches!(self.vad, Vad::Vagn(v) if v.rep)
    }
    pub fn oppen(&self) -> bool {
        matches!(self.vad, Vad::Degel(d) if d.oppen)
    }
    pub fn post(&self) -> Vec3 {
        if let Vad::Vagn(v) = self.vad {
            v.post
        } else {
            Vec3::ZERO
        }
    }
    /// The place of the axle, and whether it needs cooling now.
    pub fn axel(&self) -> Option<(Vec3, bool)> {
        if let Vad::Vagn(v) = self.vad {
            Some((
                v.axel(),
                !v.rep && !v.kilad && (v.hetta > 0.5 || v.axel_st.brand > 0.0),
            ))
        } else {
            None
        }
    }
    pub fn behov(&self) -> usize {
        match self.vad {
            _ if self.klar => 0,
            Vad::Vagn(v) => {
                if v.kilad {
                    1
                } else {
                    2
                }
            }
            Vad::Degel(d) => {
                if d.oppen {
                    d.behov as usize
                } else {
                    0
                }
            }
        }
    }
    pub fn grepp(&self, id: u64, p: Vec3) -> Option<Grepp> {
        if self.klar || id == 0 {
            return None;
        }
        if let Some(k) = self.haller(id) {
            return Some(Grepp::Slapp(k));
        }
        (0..self.antal())
            .filter(|&k| self.hand[k] == 0 && self.plats[k].distance(p) < NARA)
            .min_by(|&a, &b| {
                self.plats[a]
                    .distance_squared(p)
                    .total_cmp(&self.plats[b].distance_squared(p))
            })
            .map(|k| Grepp::Ta(k as u8))
            .or_else(|| (self.bunden() && self.post().distance(p) < NARA).then_some(Grepp::Lossa))
    }
    pub fn val(&self, id: u64, p: Vec3) -> Option<&'static str> {
        self.grepp(id, p).map(|g| match g {
            Grepp::Slapp(_) => "slapp",
            Grepp::Lossa => "lossa_lina",
            Grepp::Ta(_) => {
                if matches!(self.vad, Vad::Vagn(_)) {
                    "broms"
                } else {
                    "lucka"
                }
            }
        })
    }
    pub fn anvand(&mut self, id: u64, p: Vec3, avsikt: Grepp) -> bool {
        if self.grepp(id, p) != Some(avsikt) {
            return false;
        }
        match avsikt {
            Grepp::Ta(k) => self.hand[k as usize] = id,
            Grepp::Slapp(_) => self.slapp(id),
            Grepp::Lossa => {
                if let Vad::Vagn(v) = &mut self.vad {
                    v.rep = false;
                }
            }
        }
        true
    }
    pub fn slapp(&mut self, id: u64) {
        for h in &mut self.hand {
            if *h == id {
                *h = 0;
            }
        }
    }
    pub fn nar(&self, id: u64, p: Vec3) -> bool {
        self.haller(id)
            .is_some_and(|k| self.plats[k as usize].distance(p) < TAPPAR)
    }
    pub fn behall(&mut self, finns: impl Fn(u64) -> bool) {
        for h in &mut self.hand {
            if *h != 0 && !finns(*h) {
                *h = 0;
            }
        }
    }
    /// The place someone is looking at.
    pub fn utpekad(&self, p: Vec3, yaw: f32) -> Option<usize> {
        let fram = Vec3::new(yaw.sin(), 0.0, yaw.cos());
        let mot = |k: usize| {
            let d = self.plats[k] - p;
            Vec3::new(d.x, 0.0, d.z).normalize_or_zero().dot(fram)
        };
        (0..self.antal())
            .filter(|&k| self.plats[k].distance(p) < 45.0 && mot(k) > 0.94)
            .max_by(|&a, &b| mot(a).total_cmp(&mot(b)))
    }
    pub fn hinder(&self) -> Option<Hinder> {
        let Vad::Vagn(v) = self.vad else { return None };
        let q = v.pos();
        Some(Hinder {
            fart: if self.klar {
                Vec3::ZERO
            } else {
                (v.till - v.fran) * v.fart
            },
            ..Hinder::lada(q.x, q.z, 0.9, 0.9, 0.0, q.y - 0.5, q.y + 1.6)
        })
    }
    /// The same chemistry for puff and jet: the line is plant, the axle is wood.
    pub fn element(&mut self, a: Vec3, b: Vec3, r: f32, el: El) -> Option<(Vec3, Handelse)> {
        if self.klar {
            return None;
        }
        let Vad::Vagn(v) = &mut self.vad else {
            return None;
        };
        let d = b - a;
        let l = d.length_squared();
        let avstand = |q: Vec3| {
            (a + d * if l > 0.0 {
                ((q - a).dot(d) / l).clamp(0.0, 1.0)
            } else {
                0.0
            })
            .distance(q)
        };
        let (lina, axel) = (v.lina(), v.axel());
        // Measure along the rope, from the knot to the cart. A thin rope
        // can be hit midway, even where the line passes over a player's head.
        let till_axel = avstand(axel);
        if v.rep
            && let Some(q) = (0..24)
                .map(|i| lina.lerp(axel, i as f32 / 24.))
                .min_by(|a, b| avstand(*a).total_cmp(&avstand(*b)))
            && avstand(q) < r.min(till_axel)
        {
            return Some((q, paverka(&RANKA, &mut v.rep_st, el, false).vad));
        }
        if till_axel >= r {
            return None;
        }
        let u = paverka(&TRA, &mut v.axel_st, el, false);
        if matches!(
            u.vad,
            Handelse::Blot | Handelse::Anga | Handelse::Slackt | Handelse::Kyla | Handelse::Trog
        ) {
            v.hetta = 0.0;
        }
        Some((axel, u.vad))
    }
    /// Damage reaches only this far. The rest is air. `kroppar` = the group that gave the room its load.
    pub fn knaboj(&mut self, kroppar: usize) -> bool {
        if self.klar {
            return false;
        }
        let Vad::Degel(d) = &mut self.vad else {
            return false;
        };
        if !d.oppen {
            *d = Degel {
                behov: match kroppar {
                    0 | 1 => 1,
                    2..=10 => 2,
                    11..=13 => 3,
                    _ => 4,
                },
                oppen: true,
                luft: 0.0,
                kvar: INANDNING,
            };
        }
        true
    }
    pub fn steg(&mut self) -> Nytt {
        if self.klar {
            return Nytt::Inget;
        }
        let n = self.hallna();
        let nytt = match &mut self.vad {
            Vad::Vagn(v) => vagnsteg(v, n as f32),
            Vad::Degel(d) if d.oppen => {
                if n >= d.behov as usize {
                    d.luft += DT / LUFTTID;
                } else {
                    d.luft = (d.luft - DT / (LUFTTID * 2.0)).max(0.0);
                    d.kvar -= DT;
                }
                if d.luft >= 1.0 {
                    d.oppen = false;
                    Nytt::Fri
                } else if d.kvar <= 0.0 {
                    d.oppen = false;
                    d.luft = 0.0;
                    Nytt::Reste
                } else {
                    Nytt::Inget
                }
            }
            _ => Nytt::Inget,
        };
        if nytt == Nytt::Fri {
            self.klar = true;
            self.hand = [0; 4];
        }
        nytt
    }
}
fn vagnsteg(v: &mut Vagn, n: f32) -> Nytt {
    v.rep_st.ticka(DT);
    v.axel_st.ticka(DT);
    if v.rep {
        // The line burns through after a second. Water has time to save it.
        if v.rep_st.brand > 0.0 && v.rep_st.brand < 2.0 {
            v.rep = false;
            return Nytt::Lossnade;
        }
        return Nytt::Inget;
    }
    if v.kilad {
        v.fart = if n > 0.0 { 0.03 } else { 0.0 };
    } else {
        let broms = 0.14 * n.min(2.0) * if v.axel_st.brand > 0.0 { 0.5 } else { 1.0 };
        v.fart = (v.fart + (0.30 - broms - 0.25 * v.fart) * DT).max(0.0);
    }
    v.lage += v.fart * DT;
    let fore = v.hetta;
    if n > 0.0 && !v.kilad && v.axel_st.blot <= 0.0 && v.axel_st.kyla <= 0.0 {
        v.hetta = (v.hetta + v.fart * n * DT).min(1.0);
    } else {
        v.hetta = (v.hetta - 0.05 * DT).max(0.0);
    }
    if v.hetta >= 1.0 && v.axel_st.brand <= 0.0 {
        paverka(&TRA, &mut v.axel_st, El::Eld, false);
    }
    // A cart that goes too fast can catch anywhere on the slope. No jump
    // to a scripted point when an overheated wheel loses its grip.
    if !v.kilad && v.lage >= 0.35 && v.fart > MJUKT {
        v.lage = v.lage.min(0.99);
        v.fart = 0.;
        v.kilad = true;
        return Nytt::Kilad;
    }
    if v.lage >= 1.0 {
        v.lage = 1.0;
        v.fart = 0.0;
        return Nytt::Fri;
    }
    if fore < 0.6 && v.hetta >= 0.6 {
        Nytt::Het
    } else {
        Nytt::Inget
    }
}

#[cfg(test)]
mod test {
    use super::*;
    fn ny(mall: usize) -> Mote {
        Mote::ny(&Instans::ny(mall)).unwrap()
    }
    fn kor(m: &mut Mote, sek: f32, kyl: bool) -> Vec<Nytt> {
        (0..(sek * 30.0) as usize)
            .filter_map(|_| {
                let n = m.steg();
                if n == Nytt::Het && kyl {
                    let q = m.axel().unwrap().0;
                    m.element(q, q, 0.5, El::Kold);
                }
                (n != Nytt::Inget).then_some(n)
            })
            .collect()
    }
    fn ta(m: &mut Mote, k: usize, id: u64) {
        let p = m.plats[k];
        assert!(m.anvand(id, p, Grepp::Ta(k as u8)));
    }
    #[test]
    fn tva_bromsar_och_kyla_ger_mjuk_landning() {
        let mut m = ny(0);
        ta(&mut m, 0, 1);
        ta(&mut m, 1, 2);
        let p = m.post();
        assert!(m.anvand(3, p, Grepp::Lossa));
        let h = kor(&mut m, 30.0, true);
        assert!(m.klar && !h.contains(&Nytt::Kilad), "{h:?}");
    }
    #[test]
    fn narvaro_racker_inte_men_felet_gar_att_laga() {
        let mut m = ny(0);
        let p = m.post();
        m.anvand(3, p, Grepp::Lossa);
        assert!(
            kor(&mut m, 60.0, false).contains(&Nytt::Kilad) && !m.klar,
            "nobody holds: the cart stands still"
        );
        ta(&mut m, 0, 1);
        kor(&mut m, 30.0, false);
        assert!(m.klar, "one hand winds it down");
    }
    #[test]
    fn okyld_axel_ger_kilad_vagn() {
        let mut m = ny(0);
        ta(&mut m, 0, 1);
        ta(&mut m, 1, 2);
        let p = m.post();
        m.anvand(3, p, Grepp::Lossa);
        assert!(kor(&mut m, 20.0, false).contains(&Nytt::Kilad));
    }
    #[test]
    fn eld_branner_linan_och_vatten_raddar_den() {
        for (vatten, rep) in [(false, false), (true, true)] {
            let mut m = ny(0);
            let q = m.post() + Vec3::Y * 1.6;
            m.element(q, q, 0.5, El::Eld);
            if vatten {
                m.element(q, q, 0.5, El::Vatten);
            }
            kor(&mut m, 1.5, false);
            assert_eq!(m.bunden(), rep);
        }
    }
    #[test]
    fn pelaren_kraver_luft_for_varje_gruppstorlek() {
        for (n, behov) in [(1, 1), (8, 2), (12, 3), (16, 4)] {
            let mut m = ny(4);
            assert!(m.knaboj(n));
            assert_eq!(m.behov(), behov);
            for k in 0..behov - 1 {
                ta(&mut m, k, k as u64 + 1);
            }
            assert_eq!(
                kor(&mut m, 30.0, false),
                vec![Nytt::Reste],
                "one hatch too few"
            );
            m.knaboj(n);
            ta(&mut m, behov - 1, 99);
            assert_eq!(kor(&mut m, 9.0, false), vec![Nytt::Fri]);
        }
    }
}
