//! How bodies move. The server runs this for real. The client runs exactly the same to avoid waiting.
use crate::brus::lerp;
use crate::instans::Rum;
use crate::kemi::{Falt, Mark, RUTA};
use crate::varld::*;
use glam::{Vec2, Vec3, vec2, vec3};
use serde::{Deserialize, Serialize};

pub mod ground;
mod current;

pub mod knapp {
    pub const HOPP: u16 = 1;
    pub const SPRING: u16 = 2;
    pub const SLAG: u16 = 4;
    pub const FYLL: u16 = 8;
    pub const BRUKA: u16 = 16;
    pub const RULLA: u16 = 32;
    pub const ANVAND: u16 = 64;
    pub const SURF: u16 = 128;
    pub const PARERA: u16 = 256;
    pub const VISSLA: u16 = 512;
    pub const ATA: u16 = 1024;
    pub const BYT: u16 = 2048;
    pub const WALK: u16 = 4096;
}
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Indata { pub dir: Vec2, pub yaw: f32, pub pitch: f32, pub knappar: u16 }
impl Indata {
    pub fn har(&self, k: u16) -> bool { self.knappar & k != 0 }
    /// The server never trusts numbers from outside.
    pub fn tvatta(mut self) -> Self {
        if !self.dir.is_finite() { self.dir = Vec2::ZERO; }
        self.dir = self.dir.clamp_length_max(1.0);
        if !self.yaw.is_finite() { self.yaw = 0.0; }
        self.pitch = if self.pitch.is_finite() { self.pitch.clamp(-1.5, 1.5) } else { 0.0 };
        self
    }
    pub fn sikte(&self) -> Vec3 { let (s, c) = self.yaw.sin_cos(); let (sp, cp) = self.pitch.sin_cos(); vec3(s * cp, sp, c * cp) }
}
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[repr(u8)]
pub enum Lage { #[default] Mark, Luft, Glid, Klattra, Sim, Surf, Rulla, Nere }
impl Lage { pub fn fran(n: u8) -> Lage { use Lage::*; [Mark, Luft, Glid, Klattra, Sim, Surf, Rulla, Nere][(n as usize).min(7)] } }

#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Kropp {
    pub pos: Vec3, pub vel: Vec3, pub yaw: f32, pub lage: Lage, pub ork: f32,
    pub rull: f32, pub rulldir: Vec2, pub luft: f32, pub vagg: Vec3, pub trott: f32, pub hoppade: bool,
    /// How long you have pressed against a wall. Only then do you start to climb, so that trees are not climbed by mistake.
    pub tryck: f32,
    /// The downward speed at the last landing, 0 if there was no landing this step.
    pub duns: f32,
    /// Locally accumulated fractions of a horizontal position step. The
    /// authoritative position and the existing save and packet layouts stay intact.
    #[serde(skip)]
    pub motion_remainder: Vec2,
}

fn distant(p: Vec3) -> bool { p.x.abs().max(p.z.abs()) > LOCAL_HALF }

impl Kropp {
    fn advance(&mut self, movement: Vec3) {
        // Near 400 km, adjacent f32 positions are 3.125 cm apart. Preserve
        // the unrepresented part of each move, even for tiny analog inputs.
        // Leave the original area's movement and contact rounding unchanged.
        if !distant(self.pos) {
            self.motion_remainder = Vec2::ZERO;
            self.pos += movement;
            return;
        }
        let before = self.pos;
        let delta = self.motion_remainder + vec2(movement.x, movement.z);
        self.pos += vec3(delta.x, movement.y, delta.y);
        self.motion_remainder = delta - vec2(self.pos.x - before.x, self.pos.z - before.z);
    }

    fn keep_in_world(&mut self) {
        // Each layer shares the same square. Stop outward momentum only,
        // keeping motion along the edge, including climbing and free fall.
        for (p, speed, carry) in [
            (&mut self.pos.x, &mut self.vel.x, &mut self.motion_remainder.x),
            (&mut self.pos.z, &mut self.vel.z, &mut self.motion_remainder.y),
        ] {
            if *p >= HALF_WORLD {
                *p = HALF_WORLD;
                *speed = speed.min(0.);
                *carry = carry.min(0.);
            } else if *p <= -HALF_WORLD {
                *p = -HALF_WORLD;
                *speed = speed.max(0.);
                *carry = carry.max(0.);
            }
        }
    }
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Fysik { pub r: f32, pub h: f32, pub ga: f32, pub spring: f32, pub hopp: f32, pub simmar: bool, pub glider: bool, pub klattrar: bool, pub maxork: f32, pub i_strid: bool, pub orkfaktor: f32, pub rider: bool }
// All speed targets use metres per second. Veyr has no character level gate.
pub const WALK: f32 = 5. / 3.6;
pub const JOG: f32 = 9. / 3.6;
pub const SPRINT: f32 = 24. / 3.6;
pub const WING: f32 = 57.6 / 3.6;
pub const SKERRICK: f32 = 96. / 3.6;
pub const TRIM: f32 = 10.5;
pub const MANNISKA: Fysik = Fysik { r: 0.4, h: 1.7, ga: JOG, spring: SPRINT, hopp: 8.6, simmar: false, glider: true, klattrar: true, maxork: 100.0, i_strid: false, orkfaktor: 1.0, rider: false };
pub const G: f32 = 23.0;

/// Everything a body needs to know about the place it is in.
pub struct Omgivning<'a> {
    pub varld: &'a Varld, pub rum: &'a Rum, pub tid: f64,
    pub extra: &'a [Hinder],
    pub falt: &'a dyn Fn(i32, i32) -> Option<Falt>,
    /// Felled trees: ids that no longer exist.
    pub borta: &'a dyn Fn(u32) -> bool,
}
impl Omgivning<'_> {
    pub fn falt_vid(&self, x: f32, z: f32) -> Option<Falt> { (self.falt)((x / RUTA).floor() as i32, (z / RUTA).floor() as i32) }
    pub fn vatten(&self, p: Vec3) -> f32 {
        match self.rum {
            Rum::Instans(i) => i.vatten(p.x, p.z),
            Rum::Varld if let Some(level) = crate::back::water(p) => level,
            Rum::Varld if ar_under(p.y) => deep_water(p).map_or(-1e6, |level| {
                if distant(p) { ground::lifted(level, ground::high_water(p, self.tid)) } else { level }
            }),
            Rum::Varld if p.y > 150. && !distant(p) => spring_water(p).unwrap_or(-1e6),
            Rum::Varld if p.y > 150. => expanse::sky::water(p).map_or(-1e6, |w| w.0),
            Rum::Varld if p.y > 120. && o_hojd(p).is_some() => -1e6,
            Rum::Varld if distant(p) && let Some(s)=expanse::reach::contact(vec2(p.x,p.z)) => {
                if s.lava {-1e6} else {ground::lifted(s.level, ground::high_water(p, self.tid))}
            }
            Rum::Varld if let Some(s) = rivers::sample(vec2(p.x, p.z)) => ground::lifted(s.level, ground::high_water(p, self.tid)),
            Rum::Varld if p.y > 60. || (self.varld.gap_oppet.get() && vec2(p.x, p.z).length() < GAP_R) => -1e6,
            Rum::Varld => 0.,
        }
    }
    pub fn mark(&self, p: Vec3) -> f32 {
        let h = match self.rum {
            Rum::Varld if let Some(y) = o_hojd(p) => y,
            Rum::Varld => { let u = ar_under(p.y); if !u && self.varld.gap_oppet.get() && vec2(p.x, p.z).length() < GAP_R { return -1e6; } self.varld.hojd(p.x, p.z, u) }
            Rum::Instans(i) => i.golv(p.x, p.z),
        };
        let v = self.vatten(p);
        if h < v && self.falt_vid(p.x, p.z) == Some(Falt::Is) { v + 0.12 } else { h }
    }
    pub fn marktyp(&self, p: Vec3) -> Mark {
        match self.rum {
            Rum::Varld if p.y > 120. && distant(p) && let Some(m) = expanse::sky::footing(p) => m,
            Rum::Varld if let Some((i,q))=skargard::fot(p) => {
                if i==0 && crate::back::water(vec3(p.x,OAR[i].2,p.z)).is_some() {Mark::Vatten}
                else if island_spring(i).is_some_and(|s| s.crossing(q) && p.y >= OAR[i].2+s.deck()-0.05) { Mark::Tra }
                else {o_marktyp(i,q)}
            }
            Rum::Varld => wards::deck(p).unwrap_or_else(|| {
                let under = ar_under(p.y);
                let m = self.varld.mark(p.x, p.z, under);
                let drowned = !matches!(m, Mark::Vatten | Mark::Lava) && p.y <= 150.
                    && self.varld.hojd(p.x, p.z, under) < self.vatten(p);
                if drowned { Mark::Vatten } else { m }
            }),
            Rum::Instans(i) => i.mark(p.x,p.z)
        }
    }
    pub fn normal(&self, p: Vec3) -> Vec3 {
        match self.rum {
            Rum::Varld if p.y > 120. && distant(p) && let Some((_, n)) = expanse::sky::support(p) => n,
            Rum::Varld if let Some((i,q))=skargard::fot(p) => {
                if island_spring(i).is_some_and(|s| s.crossing(q) && p.y >= OAR[i].2+s.deck()-0.05) { Vec3::Y }
                else { o_normal(i,q) }
            }
            Rum::Varld if wards::deck(p).is_some() => Vec3::Y,
            Rum::Varld => self.varld.normal(p.x,p.z,ar_under(p.y)),
            _ => Vec3::Y
        }
    }
    pub fn hinder(&self, p: Vec3, r: f32, ut: &mut Vec<Hinder>) {
        self.hinder_for(p, r, 0., ut);
    }
    fn hinder_for(&self, p: Vec3, r: f32, hojd: f32, ut: &mut Vec<Hinder>) {
        ut.clear();
        match self.rum {
            Rum::Varld => {
                vaults::obstacles(p, r, ut);
                passages::obstacles(p, r, ut);
                expanse::landings::obstacles(p, r, ut);
                towns::obstacles(p, r, ut);
                for site in rescue::sites() {
                    let q = site.pos;
                    if (p - q).with_y(0.).length_squared() < (r + site.radius).powi(2) {
                        ut.push(Hinder { klattra: false,
                            ..Hinder::cyl(q.x, q.z, site.radius, q.y - 0.35, q.y + site.height) });
                    }
                }
                if ar_under(p.y) && vec2(p.x, p.z).distance_squared(NEDRE) <= (VALV_R + r).powi(2) {
                    ut.push(Hinder { klattra: false, ..Hinder::cyl(NEDRE.x, NEDRE.y, VALV_R, -590., -588.) });
                }
                self.varld.plants_near(p, r + 5., |plant| {
                    if let Some(h) = plant.obstacle() && h.avst(p.x, p.z).0 < r && !self.varld.cut_down(plant.key()) {
                        ut.push(h);
                    }
                });
                self.varld.objekt_nara(p, r + 7.0, |o| {
                    if self.varld.gap_oppet.get() && SLUSS.contains(&o.id) { return; }
                    if o.sort == Objekt::Waypost {
                        let post = Hinder {
                            id:o.id,
                            ..Hinder::cyl(o.pos.x + o.rot.sin()*0.52*o.s, o.pos.z - o.rot.cos()*0.52*o.s,
                                0.13*o.s, o.pos.y - 0.48*o.s,o.pos.y + 4.85*o.s)
                        };
                        if post.avst(p.x,p.z).0 < r { ut.push(post); }
                    }
                    let Some(h) = o.hinder() else { return };
                    if h.avst(p.x, p.z).0 >= r || (self.borta)(o.id) { return; }
                    if school::remnant(o) == Some(school::Remnant::Hall) {
                        school::obstacles(o,p,r,ut);
                    } else if inkwell::is_pump(o) {
                        ut.push(h);
                        for (width,depth,top) in [(0.34,0.85,6.0),(1.91,0.18,7.54)] {
                            let drive=Hinder { id:o.id, ..Hinder::lada(o.pos.x,o.pos.z,width,depth,o.rot,
                                o.pos.y+3.17,o.pos.y+top) };
                            if drive.avst(p.x,p.z).0<r { ut.push(drive); }
                        }
                    } else if sky_houses::is_house(o) {
                        sky_houses::obstacles(o, p, r, ut);
                    } else {
                        ut.push(h);
                    }
                });
                if p.y > 120. && distant(p) {
                    if let Some(h) = expanse::sky::obstacle(p, r, hojd) { ut.push(h); }
                } else if p.y > 120.0 {
                    skargard::nara(p,r,|i| {
                        let (x,z,y,rr)=OAR[i];
                        let q=vec2(p.x-x,p.z-z);
                        // Keel shelves reach past the turf.
                        if q.length_squared() >= (rr+r+2.*keel::SHELF).powi(2) {return;}
                        if let Some(s) = island_spring(i) {
                            let deck = s.bridge(i);
                            if deck.avst(p.x, p.z).0 < r { ut.push(deck); }
                        }
                        for k in 0..keel::count(i) {
                            let shelf = keel::shelf(i, k);
                            if shelf.avst(p.x, p.z).0 < r { ut.push(shelf); }
                        }
                        // The head meets the widest part of the cliff first.
                        // A sight line samples the profile at the intersection.
                        let h = klippdjup(rr, i);
                        let radie = cliff_radius(i,q, (y - p.y - hojd) / h);
                        if q.length_squared() < (radie+r).powi(2) { ut.push(Hinder::cyl(x, z, radie, y - h, y - skargard::dip(i, q))); }
                    });
                }
                else if !self.varld.gap_oppet.get() && !ar_under(p.y) && vec2(p.x, p.z).length() < GAP_R + r { ut.push(Hinder::cyl(0.0, 0.0, GAP_R, 8.0, 12.9)); }
                crate::gard::hinder(p, r, ut);
                crate::varld::wards::obstacles(p, r, self.borta, ut);
                crate::varld::villages::obstacles(p, r, ut);
                // The moving-landmark query returns the whole cluster within 30 m.
                // Match the footprint filtering used by static obstacles so a
                // distant vine cannot stop a hand or ray at the same elevation.
                let first = ut.len();
                vandrar_hinder(p, self.tid, ut);
                for i in (first..ut.len()).rev() {
                    if ut[i].avst(p.x, p.z).0 >= r { ut.remove(i); }
                }
            }
            Rum::Instans(i) => i.hinder(p, r, self.tid, ut),
        }
        ut.extend(self.extra.iter().filter(|h| h.avst(p.x, p.z).0 < r));
    }
    /// A tended fire gives a small, steady thermal. The pressure wave
    /// through a grate is stronger and can carry a wing much higher.
    pub fn uppvind(&self, p: Vec3) -> f32 {
        let mut u: f32 = 0.0;
        if let Rum::Varld = self.rum {
            let below = ar_under(p.y);
            u = expanse::landings::draft(p, self.tid);
            let wave = if below { 0. } else { andning(self.tid).max(0.) };
            self.varld.objekt_nara(p, 5., |o| match o.sort {
                Objekt::Andhal if wave > 0.05 && p.y + 0.5 >= o.pos.y
                    && (o.pos.x - p.x).hypot(o.pos.z - p.z) < 5. => {
                    u = u.max(15. * wave);
                }
                Objekt::Lager => {
                    // Anchor the column to this hearth, never to the terrain
                    // below a floating island. Let it fade at the rim and top.
                    let d = (p - o.pos) / o.s;
                    if (0.0..18.0).contains(&d.y) {
                        let edge = crate::brus::mjuk(2.6, 1.45, d.x.hypot(d.z));
                        let heat = crate::brus::mjuk(18., 11., d.y);
                        u = u.max(7.6 * o.s.sqrt() * edge * heat);
                    }
                }
                _ => {}
            });
            if !below {
                // Beside every Breath Pillar there is always a little lift
                for r in &REGION { let m = r.mitt + r.mitt.normalize().perp() * 14.0; if m.distance(vec2(p.x, p.z)) < 6.0 { u = u.max(12.0); } }
            }
        } else if let Rum::Instans(i) = self.rum { u = u.max(i.uppvind(p.x, p.z)); }
        if p.y - self.mark(p) < 26.0 {
            let mut eld = 0;
            for i in -1..=1 { for j in -1..=1 { if self.falt_vid(p.x + i as f32 * RUTA, p.z + j as f32 * RUTA) == Some(Falt::Eld) { eld += 1; } } }
            if eld > 0 { u = u.max(6.0 + eld as f32 * 1.6); }
        }
        u.min(16.0)
    }
    /// Return the top support and distinguish a raised deck from the soil beneath it.
    pub fn stod(&self, p: Vec3, hinder: &[Hinder]) -> (f32, Vec3, Option<Mark>) {
        let mut b = (self.mark(p), Vec3::ZERO, None);
        for h in hinder {
            if h.y1 > b.0 && h.y1 <= p.y + 0.6 && h.avst(p.x, p.z).0 < 0.0 {
                b = (h.y1, h.fart, Some(h.surface));
            }
        }
        b
    }
    /// Clear sight between two points (for guards and beams).
    pub fn fri_sikt(&self, a: Vec3, b: Vec3) -> bool {
        // A timber partition can be thinner than the old outdoor ray step.
        let step = if matches!(self.rum, Rum::Varld)
            && (a.y.max(b.y) > 150. || towns::across(a,b) || wards::across(a,b) || cairnfall::crosses_lodges(a, b) || school::crosses_hall(a, b)) { 0.12 } else { 1.2 };
        let n = (a.distance(b) / step).ceil().max(1.0);
        let mut buf = vec![];
        for i in 1..n as i32 {
            let p = a.lerp(b, i as f32 / n);
            if p.y < self.mark(p) { return false; }
            self.hinder(p, 0.0, &mut buf);
            if buf.iter().any(|h| p.y > h.y0 && p.y < h.y1) { return false; }
        }
        true
    }
}

const BRANT: f32 = 0.64;
const SWIM_DEPTH: f32 = 1.1;

#[cfg(test)]
fn heavy_going(o: &Omgivning, pos: Vec3, water: f32, ground: f32) -> bool {
    o.contact(pos, &[], (ground > o.mark(pos) + 0.1).then_some(Mark::Tra), true).resistance(water-ground) > 0.
}

pub fn steg(k: &mut Kropp, f: &Fysik, ind: &Indata, o: &Omgivning, last: bool, dt: f32) {
    thread_local! { static BUF: std::cell::RefCell<Vec<Hinder>> = const { std::cell::RefCell::new(vec![]) }; }
    // The fastest wing covers 1.77 m in a tick. Resolve short segments
    // through railings, lintels and rock without erasing the landing impact.
    let segments = if matches!(k.lage, Lage::Luft | Lage::Glid) && f.glider {
        ((vec2(k.vel.x, k.vel.z).length() * dt / 0.39).ceil() as usize).clamp(1, 8)
    } else { 1 };
    BUF.with_borrow_mut(|hinder| {
        let mut impact = 0.0_f32;
        for _ in 0..segments {
            steg_inre(k, f, ind, o, last, dt / segments as f32, hinder);
            impact = impact.max(k.duns);
        }
        k.duns = impact;
    });
}
fn steg_inre(k: &mut Kropp, f: &Fysik, ind: &Indata, o: &Omgivning, last: bool, dt: f32, hinder: &mut Vec<Hinder>) {
    k.duns = 0.0;
    o.hinder_for(k.pos, f.r + 1.2, f.h, hinder);
    let vat = o.vatten(k.pos);
    let (mark, barfart, raised) = o.stod(k.pos, hinder);
    let pa = matches!(k.lage, Lage::Mark | Lage::Surf | Lage::Rulla) && k.pos.y <= mark + 0.35;
    let dir = if last || k.lage == Lage::Nere { Vec2::ZERO } else { ind.dir };
    let hopp = ind.har(knapp::HOPP) && !last;
    let nytt_hopp = hopp && !k.hoppade;
    k.hoppade = hopp;
    let mut kostnad = 0.0;
    k.trott = (k.trott - dt).max(0.0);
    let orkar = k.ork > 0.0 && k.trott <= 0.0;
    let mut plan = vec2(k.vel.x, k.vel.z);
    let mild = if f.i_strid { 0.55 } else { 1.0 };

    if k.lage != Lage::Nere {
        let simdjup = mark < vat - SWIM_DEPTH && k.pos.y < vat - 0.55;
        let mot_vagg = k.vagg != Vec3::ZERO && dir.dot(vec2(k.vagg.x, k.vagg.z)) < -0.35;
        k.tryck = if mot_vagg { k.tryck + dt } else { 0.0 };
        if k.rull > 0.0 { k.rull -= dt; k.lage = Lage::Rulla; plan = k.rulldir * 12.0; }
        else if ind.har(knapp::RULLA) && pa && k.ork > 12.0 && dir != Vec2::ZERO && !f.rider && k.trott <= 0.0 { k.rull = 0.38; k.rulldir = dir.normalize(); k.ork -= 14.0; k.lage = Lage::Rulla; }
        else if simdjup {
            k.lage = Lage::Sim;
            let flow = o.drift(k.pos, vat, mark);
            plan = plan.lerp(flow + dir * if f.simmar { 8.5 } else { 3.6 }, 1.0 - (-5.0 * dt).exp());
            k.vel.y = lerp(k.vel.y, (vat - 0.9 - k.pos.y) * 5.0, 1.0 - (-8.0 * dt).exp());
            if !f.simmar && dir != Vec2::ZERO { kostnad = 4.0; }
            if nytt_hopp { k.vel.y = 6.0; }
            // An edge to pull yourself up on
            if mot_vagg && hopp { k.vel.y = 6.5; }
        } else if mot_vagg && f.klattrar && orkar && (!pa || hopp || k.tryck > 0.3) {
            // Climb: straight up along the wall
            k.lage = Lage::Klattra;
            k.vel.y = if k.vagg.y < 0.0 { 0.0 } else { 3.1 };
            plan = -vec2(k.vagg.x, k.vagg.z) * 1.2;
            kostnad = 8.0 * mild;
            if nytt_hopp && k.luft > 0.3 { k.vel.y = 7.5; k.ork -= 9.0; }
        } else if k.lage == Lage::Klattra && dir != Vec2::ZERO && k.vagg == Vec3::ZERO && !pa {
            // Over the edge
            k.vel.y = 5.2; plan = dir * 3.5; k.lage = Lage::Luft;
        } else if ind.har(knapp::SURF) && pa && !f.rider {
            k.lage = Lage::Surf;
            let surface = o.contact(k.pos, hinder, raised, false);
            let n = surface.normal(o, k.pos, raised.is_some(), mark, vat);
            plan += vec2(n.x, n.z) * G * dt * 1.1;
            let fart = plan.length();
            if fart > 0.5 && dir != Vec2::ZERO {
                let steer = 1.8 * (surface.grip / 10.).clamp(0.35, 1.);
                plan = plan.lerp(dir * fart, 1.0 - (-steer * dt).exp()).normalize_or_zero() * fart;
            }
            plan *= (-surface.drag * dt).exp();
            plan = plan.clamp_length_max(27.0);
            if nytt_hopp { k.vel.y = f.hopp; k.lage = Lage::Luft; }
        } else if pa {
            k.lage = Lage::Mark;
            // Recover at an ordinary pace before another burst. An existing
            // sprint can spend the final reserve. Do not throttle roaming AI.
            let moving = dir != Vec2::ZERO;
            let burst = !f.rider || f.spring > 15. / 3.6;
            let ready = f.orkfaktor == 0. || k.ork >= 0.55 * f.maxork
                || plan.length() > f.ga + (f.spring - f.ga) * 0.45;
            let spring = ind.har(knapp::SPRING) && moving && orkar && (!burst || ready);
            let surface = o.contact(k.pos, hinder, raised, f.rider);
            let n = surface.normal(o, k.pos, raised.is_some(), mark, vat);
            let (pace, grip) = surface.traverse(dir, plan, n);
            if spring && burst && f.orkfaktor > 0. {
                let resistance = surface.resistance(vat - mark);
                let rise = (-dir.dot(vec2(n.x, n.z)) - 0.21).max(0.);
                kostnad = if f.rider { 11. + 5. * resistance } else { 17. + 3. * resistance };
                kostnad += 5. * rise;
            }
            let slow = if !f.rider { WALK } else if f.h >= 2.5 { 10. / 3.6 } else { 6. / 3.6 };
            let gait = if spring { f.spring } else if ind.har(knapp::WALK) { slow.min(f.ga) } else { f.ga };
            // Hooves take longer to accelerate. The surface still bounds
            // steering and braking when the forward input is released.
            let trog = if f.rider && spring && f.orkfaktor > 0. && dir.dot(plan) >= 0. {
                grip.min(7.5)
            } else { grip };
            let vad = if vat - mark > 0.4 && !f.simmar { 0.6 } else { 1.0 };
            let desired = dir * gait * vad * pace + o.drift(k.pos, vat, mark);
            plan = plan.lerp(desired, 1.0 - (-trog * dt).exp());
            // Ice cannot hold a stationary body on a steep face.
            if surface.ice && n.y >= BRANT {
                plan += vec2(n.x, n.z) * G * dt * crate::brus::mjuk(0.99, 0.86, n.y);
            }
            if n.y < BRANT {
                let ned = vec2(n.x, n.z).normalize_or_zero();
                if dir.dot(ned) < -0.2 && orkar && f.klattrar { let lut = vec2(n.x, n.z).length() / n.y; plan = plan.clamp_length_max(3.4 / lut.max(0.8)); kostnad = 7.0 * mild; k.lage = Lage::Klattra; }
                else { plan = plan.lerp(ned * 8.0, 1.0 - (-6.0 * dt).exp()); }
            }
            if nytt_hopp { k.vel.y = f.hopp; k.lage = Lage::Luft; k.pos.y += 0.02; plan += vec2(barfart.x, barfart.z); }
        } else {
            let uppvind = o.uppvind(k.pos);
            if k.lage != Lage::Glid && k.lage != Lage::Luft { k.lage = Lage::Luft; }
            if nytt_hopp && k.luft < 0.12 && k.vel.y <= 0.0 { k.vel.y = f.hopp; } // forgiving late jump
            let vill = hopp && f.glider && (k.vel.y < 0.0 || uppvind > 0.0) && k.luft > 0.18;
            if vill {
                k.lage = Lage::Glid;
                // Tired arms keep the wing up but cannot steer it. You sink fast but do not fall to your death.
                let svag = !orkar;
                kostnad = if svag { 0.0 } else { 2.2 * mild };
                let wind = vind(k.pos, o.tid);
                let cruise = if svag { 6. } else if ind.har(knapp::WALK) { TRIM }
                    else if f.rider { SKERRICK } else { WING };
                // Tuck and point down to trade height for speed. Only a
                // following pressure wave can carry a dive to the upper limit.
                let tuck = if !svag && ind.har(knapp::SPRING) && dir.length() > 0.7 {
                    crate::brus::mjuk(0.23, 0.88, -ind.pitch)
                } else { 0. };
                let mal = if tuck > 0. {
                    let course = dir.normalize();
                    let cap = (162.5 + 28.8 * wind.dot(course).clamp(0., 1.)) / 3.6;
                    let drop = 0.42 * tuck;
                    let limit = cap * (1. - drop * drop).sqrt();
                    let ground = plan.dot(course).max(0.);
                    let target = lerp(cruise, limit, tuck);
                    let speed = (ground + (G * drop + 2.0) * dt).min(target);
                    let lateral = plan - course * plan.dot(course);
                    plan = (course * speed + lateral * (-2.2 * dt).exp()).clamp_length_max(limit);
                    // The exposed wing still catches lift as it folds into a dive.
                    (uppvind - 1.9) * (1. - tuck) - speed * drop / (1. - drop * drop).sqrt()
                } else {
                    plan = plan.lerp(dir * cruise + wind * 2., 1. - (-2.2 * dt).exp());
                    if svag { -9. } else { uppvind - 1.9 }
                };
                k.vel.y = lerp(k.vel.y, mal, 1.0 - (-(if mal > k.vel.y { 2.6 } else { 7.0 }) * dt).exp());
            } else {
                k.lage = Lage::Luft;
                plan = plan.lerp(dir * f.ga.max(plan.length().min(12.0)), 1.0 - (-1.6 * dt).exp());
                k.vel.y = (k.vel.y - G * dt).max(-42.0);
            }
        }
    } else { plan *= (-8.0 * dt).exp(); k.vel.y = (k.vel.y - G * dt).max(-42.0); }

    k.ork -= kostnad * f.orkfaktor * dt;
    if kostnad == 0.0 && matches!(k.lage, Lage::Mark | Lage::Surf | Lage::Nere) {
        let recovery = if k.lage != Lage::Mark || dir == Vec2::ZERO || f.orkfaktor == 0. { 26. }
            else if ind.har(knapp::WALK) { 11. } else if f.rider { 8. } else { 4. };
        k.ork = (k.ork + recovery * dt).min(f.maxork);
    }
    if k.ork <= 0.0 { k.ork = 0.0; if k.trott <= 0.0 { k.trott = 1.3; } }
    if last {
        plan *= (-6.0 * dt).exp();
        // A downed body already takes gravity above. Keep its rescue state
        // through contact with the floor so nearby players can still help.
        if !pa && !matches!(k.lage, Lage::Sim | Lage::Nere) {
            k.lage = Lage::Luft;
            k.vel.y = (k.vel.y - G * dt * 0.3).max(-42.0);
        }
    }
    if dir != Vec2::ZERO { k.yaw = dir.x.atan2(dir.y); }

    // Flytta
    let fore = k.pos;
    k.vel.x = plan.x; k.vel.z = plan.y;
    let steglag = matches!(k.lage, Lage::Mark | Lage::Surf | Lage::Rulla) || (k.lage == Lage::Klattra && k.vagg == Vec3::ZERO);
    if steglag { k.vel.y = 0.0; k.advance(barfart * dt); }
    k.advance(k.vel * dt);
    if k.lage == Lage::Klattra { if let Some(h) = hinder.iter().find(|h| h.fart != Vec3::ZERO && h.avst(k.pos.x, k.pos.z).0 < f.r + 0.3) { k.advance(h.fart * dt); } }
    // A rising head can enter the tapered tip of a distant island within
    // a single short step. Its cross-section was empty at the old height.
    if fore.distance_squared(k.pos) > 1.0
        || (matches!(o.rum, Rum::Varld) && k.vel.y > 0. && k.pos.y > 120. && distant(k.pos))
    {
        o.hinder_for(k.pos, f.r + 1.2, f.h, hinder);
    }
    k.vagg = Vec3::ZERO;
    for _ in 0..2 {
        for h in hinder.iter() {
            if k.pos.y >= h.y1 - 0.5 || k.pos.y + f.h <= h.y0 { continue; }
            let (d, n) = h.avst(k.pos.x, k.pos.z);
            if d >= f.r { continue; }
            // Fast descents can cross the entire step allowance in one tick.
            // If the feet crossed the top inside its footprint, let the
            // normal landing below record the impact before stopping them.
            // Crossing its height outside the footprint still hits the side.
            if fore.y >= h.y1 && d < 0. {
                let t = (fore.y - h.y1) / (fore.y - k.pos.y);
                let contact = fore.lerp(k.pos, t);
                if h.avst(contact.x, contact.z).0 < 0. { continue; }
            }
            if fore.y + f.h <= h.y0 + 0.5 && k.vel.y > 0.0 { k.pos.y = h.y0 - f.h; k.vel.y = 0.0; continue; }
            k.pos.x += n.x * (f.r - d); k.pos.z += n.y * (f.r - d);
            // Keep only the sub-step along the wall after contact.
            k.motion_remainder -= n * k.motion_remainder.dot(n);
            // A stopped mount cannot store a charge against a fence. Keep
            // tangential motion so it can still run along the rail.
            if f.rider && k.lage == Lage::Mark {
                let inward = vec2(k.vel.x, k.vel.z).dot(n).min(0.);
                k.vel.x -= n.x * inward;
                k.vel.z -= n.y * inward;
            }
            if h.klattra || k.vagg == Vec3::ZERO { k.vagg = vec3(n.x, if h.klattra { 1.0 } else { -1.0 }, n.y); }
        }
    }
    if matches!(o.rum, Rum::Varld) { k.keep_in_world(); }
    if k.vagg.y < 0.0 { k.vagg = Vec3::ZERO; }
    let (s, _, _) = o.stod(vec3(k.pos.x, k.pos.y.max(fore.y - 0.05), k.pos.z), hinder);
    let ner = if steglag && k.lage != Lage::Surf { 0.65 } else if steglag { 0.35 } else { 0.0 };
    if k.pos.y <= s + ner && k.vel.y <= 0.0 && k.lage != Lage::Sim {
        if !steglag { k.duns = -k.vel.y; }
        k.pos.y = s; k.vel.y = 0.0; k.luft = 0.0;
        if matches!(k.lage, Lage::Luft | Lage::Glid) || (k.lage == Lage::Klattra && k.vagg != Vec3::ZERO && steglag) { k.lage = Lage::Mark; }
    } else {
        if k.pos.y < s { k.pos.y = s; if k.vel.y < 0.0 { k.vel.y = 0.0; } if k.lage == Lage::Klattra { k.luft = 0.0; } }
        if k.pos.y > s + 0.05 { k.luft += dt; if steglag { k.lage = Lage::Luft; } }
    }
}

#[cfg(test)]
mod test {
    use super::*;

    #[test]
    fn gallery_wear_only_spares_dry_ash_below() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 0.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        // A vent inspection track beneath the untouched sand of Copper Basin.
        let p = expanse::deep::trails()[5].path[2];
        let below = vec3(p.x, under_floor(p.x, p.y), p.y);
        let above = below.with_y(surface_floor(p.x, p.y));
        assert_eq!(o.marktyp(below), Mark::Aska);
        assert_eq!(o.marktyp(above), Mark::Sand);
        assert!(vag_avst(p) > 3.);
        assert!(!heavy_going(&o, below, o.vatten(below), below.y));
        assert!(heavy_going(&o, below, below.y + 0.5, below.y));
        assert!(heavy_going(&o, above, o.vatten(above), above.y));
    }

    #[test]
    fn distant_gaits_integrate_at_the_same_speed_in_all_quadrants() {
        let v = Varld::ny();
        for (dir, buttons, speed) in [
            (vec2(0.01, 0.08), knapp::WALK, WALK),
            (vec2(-1., 0.), knapp::WALK, WALK),
            (vec2(0.6, -0.8), 0, JOG),
            (vec2(-0.8, -0.6), knapp::SPRING, SPRINT),
        ] {
            let start = vec3(dir.x.signum() * 399_000., 1000., dir.y.signum() * 399_000.);
            // A level test platform isolates locomotion from surface relief.
            let platform = Hinder::cyl(start.x, start.z, 80., start.y - 1., start.y);
            let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 0.,
                extra: &[platform], falt: &|_, _| None, borta: &|_| false };
            let vel = vec3(dir.x, 0., dir.y) * speed;
            let mut k = Kropp { pos: start, vel, ork: 100., ..Default::default() };
            let input = Indata { dir, knappar: buttons, ..Default::default() };
            for _ in 0..4 * crate::HZ {
                steg(&mut k, &MANNISKA, &input, &o, false, crate::DT);
            }
            assert_eq!(k.lage, Lage::Mark);
            assert!((k.pos - start - vel * 4.).abs().max_element() < 0.016, "{k:?}");
        }
    }

    #[test]
    fn the_world_edge_preserves_fall_and_tangential_motion() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 0.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        for sign in [-1., 1.] {
            let mut k = Kropp { pos: vec3(sign * (HALF_WORLD - 0.0625), 1000., -399_999.),
                vel: vec3(sign * 12., -5., -4.), lage: Lage::Luft, ..Default::default() };
            steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
            assert_eq!(k.pos.x, sign * HALF_WORLD);
            assert_eq!(k.vel.x, 0.);
            assert!(k.pos.y < 1000. && k.vel.y < -5. && k.pos.z < -399_999.);
            k.pos.z = -sign * HALF_WORLD;
            k.vel.z = -sign * 10.;
            steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
            assert_eq!(k.pos.z, -sign * HALF_WORLD);
            assert_eq!(k.vel.z, 0.);
            // Tiny inward inputs must accumulate even while rounded onto the edge.
            for _ in 0..10 {
                k.advance(vec3(-sign * 0.004, 0., sign * 0.004));
                k.keep_in_world();
            }
            assert!(k.pos.x.abs() < HALF_WORLD && k.pos.z.abs() < HALF_WORLD);
        }
    }

    #[test]
    fn rounding_is_local_to_each_body_and_not_part_of_the_wire_format() {
        let legacy = [0_u8; 74]; // 18 floats, Lage::Mark and hoppade.
        let mut k: Kropp = postcard::from_bytes(&legacy).unwrap();
        assert_eq!(k, Kropp::default());
        k.motion_remainder = vec2(0.01, -0.012);
        assert_eq!(postcard::to_allocvec(&k).unwrap(), legacy);
        k.advance(vec3(0.25, 1., -0.5));
        assert_eq!(k.pos, vec3(0.25, 1., -0.5));
        assert_eq!(k.motion_remainder, Vec2::ZERO);
    }

    #[test]
    fn nearby_mountain_vines_block_only_their_actual_footprint() {
        let v = Varld::ny();
        // Captured at Crow's Rest while a mountain was passing the workshop.
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 1_798_485_255.139_405,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let p = vec3(-4.089635, 10., -575.3555);
        let water = crate::uppdrag::worksites()[2][0];
        let mut candidates = vec![];
        vandrar_hinder(p, o.tid, &mut candidates);
        let vine = candidates.iter().find(|h| h.y0 < p.y && h.y1 > p.y + 1.).unwrap();
        assert!(vine.avst(p.x, p.z).0 > 5.);
        assert_eq!(crate::strid::hamta_material(&o, p, Vec3::NEG_Z), Some((crate::kemi::El::Vatten, None)));
        assert!(o.fri_sikt(p + Vec3::Y, water + Vec3::Y));

        // A ray directed through the vine itself still meets a solid body.
        let (distance, normal) = vine.avst(p.x, p.z);
        let axis = vec3(normal.x, 0., normal.y);
        let edge = p + Vec3::Y - axis * distance;
        assert!(crate::strid::forsta_stopp(&o, edge + axis * 0.5, edge - axis * 1.5).is_some());
        assert!(!o.fri_sikt(edge + axis * 0.5, edge - axis * 1.5));
        let mut near = vec![];
        o.hinder(edge + axis * 0.3, 0.4, &mut near);
        assert!(near.iter().any(|h| h.id == vine.id));
    }

    /// A new player must survive their first flight from the sky, however little stamina they have.
    #[test]
    fn vingen_bar_hela_vagen_ner() {
        let v = Varld::ny(); let f = MANNISKA;
        let mut k = Kropp { pos: vec3(60.0, 330.0, 420.0), ork: f.maxork, ..Default::default() };
        let mut varst: f32 = 0.0;
        for i in 0..30 * 200 { let ind = Indata { dir: glam::vec2(0.0, 1.0), knappar: if i > 10 { knapp::HOPP } else { 0 }, ..Default::default() }; steg(&mut k, &f, &ind, &Omgivning { varld: &v, rum: &Rum::Varld, tid: i as f64 / 30.0, extra: &[], falt: &|_, _| None, borta: &|_| false }, false, crate::DT); varst = varst.max(k.duns); if k.lage == Lage::Mark { break; } }
        assert_eq!(k.lage, Lage::Mark, "never came down: {k:?}");
        assert!(varst < 17.0, "landade i {varst} m/s");
    }
    fn spring(k: &mut Kropp, f: &Fysik, ind: Indata, rum: &Rum, v: &Varld, sek: f32, t0: f64) {
        for i in 0..(sek * 30.0) as i32 { steg(k, f, &ind, &Omgivning { varld: v, rum, tid: t0 + i as f64 / 30.0, extra: &[], falt: &|_, _| None, borta: &|_| false }, false, crate::DT); }
    }
    fn vid(v: &Varld, p: Vec2) -> Kropp { Kropp { pos: vec3(p.x, v.hojd(p.x, p.y, false), p.y), ork: 100.0, ..Default::default() } }
    /// Sea level does not apply in the shaft. Otherwise you float in the Gap instead of falling to The Underfold.
    #[test]
    fn gapet_leder_ner() {
        let v = Varld::ny(); v.gap_oppet.set(true);
        let (f, b) = (|_: i32, _: i32| None, |_: u32| false);
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 0.0, extra: &[], falt: &f, borta: &b };
        let mut k = Kropp { pos: vec3(3.0, 13.5, 2.0), ..Default::default() };
        for _ in 0..600 { steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT); if k.pos.y < -45.0 { return; } }
        panic!("stuck at {:?} {:?}", k.pos, k.lage);
    }
    #[test]
    fn gar_springer_och_hoppar() {
        let v = Varld::ny();
        let mut k = vid(&v, LA);
        spring(&mut k, &MANNISKA, Indata { dir: vec2(1.0, 0.0), ..Default::default() }, &Rum::Varld, &v, 2.0, 0.0);
        let d = k.pos.x - LA.x;
        assert!((d - 4.845).abs() < 0.04, "two second jog from rest {d}");
        assert_eq!(k.lage, Lage::Mark);
        spring(&mut k, &MANNISKA, Indata { knappar: knapp::HOPP, ..Default::default() }, &Rum::Varld, &v, 0.3, 0.0);
        assert!(k.pos.y > 11.8);
    }
    #[test]
    fn klattrar_upp_pa_en_pelare_och_orken_tar_slut() {
        let v = Varld::ny();
        let p = vindpelare(0);
        let mut k = vid(&v, p + vec2(-3.0, 0.0));
        let f = Fysik { maxork: 200.0, ..MANNISKA };
        k.ork = 200.0;
        let mark = k.pos.y;
        spring(&mut k, &f, Indata { dir: vec2(1.0, 0.0), ..Default::default() }, &Rum::Varld, &v, 4.8, 0.0);
        assert!(k.pos.y > mark + 10.0, "got {} up", k.pos.y - mark);
        let mut k = vid(&v, p + vec2(-3.0, 0.0));
        k.ork = 12.0;
        spring(&mut k, &MANNISKA, Indata { dir: vec2(1.0, 0.0), ..Default::default() }, &Rum::Varld, &v, 2.6, 0.0);
        assert!(k.pos.y < mark + 8.0);
    }
    #[test]
    fn glider_langt_fran_himlen() {
        let v = Varld::ny();
        let mut k = Kropp { pos: START + vec3(60.0, 0.0, 40.0), ork: 100.0, lage: Lage::Luft, ..Default::default() };
        spring(&mut k, &MANNISKA, Indata { dir: vec2(1.0, 0.0), knappar: knapp::HOPP, ..Default::default() }, &Rum::Varld, &v, 30.0, 26.0);
        assert!(k.pos.x > START.x + 300.0, "{:?}", k.pos);
        assert!(k.pos.y > 180.0);
    }
    #[test]
    fn simmar_och_blir_trott() {
        let v = Varld::ny();
        let mut k = Kropp { pos: vec3(-950.0, 0.0, 130.0), ork: 100.0, lage: Lage::Luft, ..Default::default() };
        spring(&mut k, &MANNISKA, Indata { dir: vec2(0.0, 1.0), ..Default::default() }, &Rum::Varld, &v, 6.0, 0.0);
        assert_eq!(k.lage, Lage::Sim, "{k:?}");
        assert!(k.ork < 90.0);
    }
    #[test]
    fn surfar_nerfor_fjallet_snabbare_an_man_springer() {
        let v = Varld::ny();
        let p = REGION[2].mitt + vec2(0.0, 60.0);
        let mut k = vid(&v, p);
        spring(&mut k, &MANNISKA, Indata { dir: vec2(0.0, 1.0), knappar: knapp::SURF, ..Default::default() }, &Rum::Varld, &v, 0.1, 0.0);
        k.vel.z = 5.0;
        let mut topp: f32 = 0.0;
        for _ in 0..12 { spring(&mut k, &MANNISKA, Indata { dir: vec2(0.0, 1.0), knappar: knapp::SURF, ..Default::default() }, &Rum::Varld, &v, 0.5, 0.0); topp = topp.max(vec2(k.vel.x, k.vel.z).length()); }
        assert!(topp > 11.0, "{topp}");
    }
    #[test]
    fn vandrande_berg_bar_den_som_star_pa_det() {
        let v = Varld::ny();
        let (_, p, _, _) = vandrare(100.0)[0];
        let mut k = Kropp { pos: p, ork: 100.0, ..Default::default() };
        spring(&mut k, &MANNISKA, Indata::default(), &Rum::Varld, &v, 20.0, 100.0);
        let q = vandrare(120.0)[0].1;
        assert!((q - p).length() > 15.0);
        assert!(k.pos.distance(q) < 2.5, "{} from", k.pos.distance(q));
    }
    /// Ice floes carry you on the lake, and fire in the grass gives lift to a glider.
    #[test]
    fn is_bar_och_eld_lyfter() {
        let v = Varld::ny();
        let kor = |k: &mut Kropp, ind: Indata, falt: &dyn Fn(i32, i32) -> Option<Falt>, sek: f32| { let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 28.0, extra: &[], falt, borta: &|_| false }; for _ in 0..(sek * 30.0) as i32 { steg(k, &MANNISKA, &ind, &o, false, 1.0 / 30.0); } };
        let sjo = Kropp { pos: vec3(-950.0, 0.6, 130.0), ork: 100.0, lage: Lage::Luft, ..Default::default() };
        let mut k = sjo; kor(&mut k, Indata::default(), &|_, _| Some(Falt::Is), 2.0); assert!(k.lage == Lage::Mark && k.pos.y > 0.0, "{k:?}");
        let mut k = sjo; kor(&mut k, Indata::default(), &|_, _| None, 2.0); assert_eq!(k.lage, Lage::Sim);
        let y = v.hojd(330.0, 330.0, false); let luft = Kropp { pos: vec3(330.0, y + 8.0, 330.0), ork: 100.0, lage: Lage::Luft, ..Default::default() }; let ind = Indata { knappar: knapp::HOPP, ..Default::default() };
        let mut utan = luft; kor(&mut utan, ind, &|_, _| None, 1.5); let mut med = luft; kor(&mut med, ind, &|_, _| Some(Falt::Eld), 1.5);
        assert!(med.pos.y > luft.pos.y && med.pos.y > utan.pos.y + 3.0, "with fire {}, without {}", med.pos.y - y, utan.pos.y - y);
    }
}

#[cfg(test)]
mod himlaoar {
    use super::*;

    #[test]
    fn far_island_has_its_own_surface_and_stops_an_ascent_at_the_keel() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 28.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let isle = expanse::sky::all().iter()
            .max_by(|a, b| a.centre.length_squared().total_cmp(&b.centre.length_squared())).unwrap();
        let top = vec3(isle.centre.x, isle.base + isle.rings()[0].1, isle.centre.y);
        assert!(distant(top));
        let (_, normal) = expanse::sky::support(top).unwrap();
        assert_eq!(Some(o.marktyp(top)), expanse::sky::footing(top));
        assert_eq!(o.normal(top), normal);
        assert_eq!(o.mark(top), top.y);
        assert!(o.vatten(top) < 0.);
        let mut k = Kropp { pos: top + Vec3::Y * 0.25, vel: -Vec3::Y * 40.,
            lage: Lage::Luft, luft: 1., ork: 100., ..Default::default() };
        steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
        assert_eq!(k.pos, top);
        assert_eq!(k.lage, Lage::Mark);
        assert!(k.duns >= 40.);
        let keel = isle.base + isle.rings()[6].1;
        k.pos.y = keel - MANNISKA.h - 0.1;
        k.vel.y = 9.;
        k.lage = Lage::Luft;
        assert!(o.mark(k.pos) < k.pos.y);
        steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
        assert_eq!(k.vel.y, 0.);
        assert!((k.pos.y + MANNISKA.h - keel).abs() < 0.001);
    }

    #[test]
    fn fast_descent_lands_on_tolley_and_the_quarry_bridge_with_full_impact() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 28.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let (x, z, y, _) = OAR[113];
        let landing = vec3(x + 1.43, y, z + 8.82);
        let deck = island_spring(23).unwrap().bridge(23);
        for top in [landing, vec3(deck.x, deck.y1, deck.z)] {
            // A late wing opening can still leave the feet more than half
            // a metre below the surface at the end of one 30 Hz step.
            let mut k = Kropp { pos: top + Vec3::Y * 0.24, vel: -Vec3::Y * 40.96,
                lage: Lage::Luft, luft: 1., ork: 100., ..Default::default() };
            let input = Indata { knappar: knapp::HOPP, ..Default::default() };
            steg(&mut k, &MANNISKA, &input, &o, false, crate::DT);
            let impact = lerp(40.96, 1.9, 1. - (-2.6 * crate::DT).exp());
            assert!(k.pos.distance(top) < 0.001, "target {top}, result {k:?}");
            assert_eq!(k.lage, Lage::Mark);
            assert!(k.duns > 17. && (k.duns - impact).abs() < 0.001, "{k:?}");
            assert_eq!(k.vel.y, 0.);
            steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
            assert_eq!(k.duns, 0.);
        }
    }

    #[test]
    fn tolley_blocks_a_late_side_entry_and_an_ascent_from_below() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 28.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let (x, z, y, r) = OAR[113];
        let edge = z + strandradie(113, Vec2::Y);
        // The feet pass through the height of the landing while still
        // outside. Only the end of the step overlaps the cliff.
        let mut k = Kropp { pos: vec3(x, y + 0.05, edge + 0.16), vel: vec3(0., -35., -12.),
            lage: Lage::Luft, luft: 1., ork: 100., ..Default::default() };
        steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
        assert!(k.pos.z >= edge + MANNISKA.r - 0.001 && k.pos.y < y, "{k:?}");
        assert_eq!(k.duns, 0.);
        let bottom = y - klippdjup(r, 113);
        let mut k = Kropp { pos: vec3(x, bottom - MANNISKA.h - 0.1, z), vel: Vec3::Y * 9.,
            lage: Lage::Luft, luft: 1., ork: 100., ..Default::default() };
        steg(&mut k, &MANNISKA, &Indata::default(), &o, false, crate::DT);
        assert!((k.pos.y + MANNISKA.h - bottom).abs() < 0.001, "{k:?}");
        assert_eq!(k.vel.y, 0.);
        assert_eq!(k.duns, 0.);
    }

    #[test]
    fn klattrar_fran_kolen_utan_att_sla_i_ett_osynligt_tak() {
        let v = Varld::ny();
        let o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 45.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let (x,z,y,r) = OAR[13];
        let h = klippdjup(r,13);
        let mut k = Kropp {
            pos: vec3(x + cliff_radius(13,Vec2::X,0.89) + MANNISKA.r, y - h*0.89 - MANNISKA.h, z),
            vagg: vec3(1.,1.,0.), lage: Lage::Klattra, ork: 100., ..Default::default()
        };
        let ind = Indata { dir: -Vec2::X, ..Default::default() };
        for _ in 0..330 {
            let start = k.pos;
            steg(&mut k, &MANNISKA, &ind, &o, false, crate::DT);
            assert!(start.distance(k.pos) < 0.5, "a leap through the cliff {k:?}");
            if k.lage == Lage::Mark && (k.pos.y-y).abs() < 0.01 { return; }
        }
        panic!("stuck on the way up {k:?}");
    }

    #[test]
    fn topp_klippa_och_luftstrom_ar_skilda() {
        let v = Varld::ny();
        let mut o = Omgivning { varld: &v, rum: &Rum::Varld, tid: 12.,
            extra: &[], falt: &|_, _| None, borta: &|_| false };
        let mut hinder = vec![];
        for (i,&(x,z,y,r)) in OAR.iter().enumerate().skip(12) {
            let p = vec3(x,y,z);
            assert_eq!(o_hojd(p), Some(y));
            assert_eq!(o_hojd(p - Vec3::Y), None);
            assert_eq!(o_hojd(p + Vec3::X * (r + 0.1)), None);
            let mitt = p - Vec3::Y * klippdjup(r,i) * 0.76;
            o.hinder(mitt, 0.4, &mut hinder);
            assert!(hinder.iter().any(|h| h.avst(x,z).0 < 0. && h.y0 < mitt.y && h.y1 > mitt.y));
            o.tid = 12.;
            assert_eq!(o.uppvind(p), 15.);
            assert_eq!(o.uppvind(p - Vec3::Y), 0.);
            o.tid = 45.;
            assert_eq!(o.uppvind(p), 0.);
        }
    }
}
