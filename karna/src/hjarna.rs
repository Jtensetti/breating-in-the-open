//! En enda hjärna för alla medspelare: följeslagare i spelet, robotar i testerna och autopiloten.
//!
//! Den vet inget om enskilda banor. Den läser samma material som kemin och räknar ut vad som behövs:
//! "det där är is, alltså behöver jag eld, närmaste eld finns där".
use crate::brus::Slump;
use crate::data::*;
use crate::instans::{Instans, Rum};
use crate::kemi::*;
use crate::kropp::{Indata, Lage, Omgivning, knapp};
use crate::proto::{JagLage, Rorelse};
use crate::strid::*;
use crate::varld::*;
use glam::{Vec2, Vec3, vec2};

#[derive(Clone, Debug)]
pub struct Sedd { pub id: u64, pub sort: Sort, pub fiende: bool, pub van: bool, pub r: Rorelse }
pub struct Sinnen<'a> { pub id: u64, pub mote: Option<&'a crate::mote::Mote>, pub jag: &'a JagLage, pub sedda: &'a [Sedd], pub o: &'a Omgivning<'a> }
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Mal { Vila, Folj(u64), Ga(Vec3), /** Ta sig fram till slutet av rummet. */ Rensa, /** Strid vid en plats. */ Hall(Vec3, f32), Grepp(u8), Fanga(u64), Slapp(u64) }
pub struct Hjarna {
    pub roll: u8, pub mal: Mal, slump: Slump, vag: Vec<Vec2>, vagmal: Vec3, vagt: f32,
    forra: Vec3, fast: f32, sido: f32, sidodir: Vec2, tid: f32, blinka: bool, slot: f32,
    vantar_pa_byte: Option<(u8, f32)>,
    pending_vent: Option<(u8, Mal, f32)>,
    pub sikte: Vec2, lat: f32, undvek: f32, ge_upp: Vec<(u64, f32)>, puffat: f32, uppehall: f32,
}

const fn el_for(sparr: Sort) -> El { match sparr { Sort::IsKnut | Sort::Ranka => El::Eld, Sort::GnistKnut => El::Blixt, _ => El::Vatten } }
fn sparr_sort(s: u8) -> Sort { [Sort::IsKnut, Sort::GlodKnut, Sort::SlaggKnut, Sort::GnistKnut][s as usize & 3] }
fn duger(behov: El, har: El) -> bool { behov == har || (behov == El::Vatten && har == El::Kold) }

impl Hjarna {
    pub fn ny(roll: u8, fro: u64) -> Self {
        Hjarna { roll, vantar_pa_byte: None, pending_vent: None, mal: Mal::Vila, slump: Slump(fro), vag: vec![], vagmal: Vec3::ZERO, vagt: 0.0, forra: Vec3::ZERO, fast: 0.0, sido: 0.0, sidodir: Vec2::X, tid: 0.0, blinka: false, slot: 0.0, sikte: Vec2::ZERO, lat: 0.0, undvek: 0.0, ge_upp: vec![], puffat: 0.0, uppehall: 0.0 }
    }
    /// Tänk en gång. `dt` är tiden sedan förra tanken.
    pub fn tank(&mut self, s: &Sinnen, dt: f32) -> Indata {
        let mut i = self.tank_om(s, dt);
        // Vad den än tänker på: ingen faller fritt med en vinge på ryggen
        let k = &s.jag.kropp; if s.jag.nere <= 0.0 && s.jag.fast == 0 && (k.lage == Lage::Luft && k.vel.y < -7.0 || k.lage == Lage::Glid) { i.knappar |= knapp::HOPP; }
        i
    }
    fn tank_om(&mut self, s: &Sinnen, dt: f32) -> Indata {
        if let Some((gammalt, kvar)) = self.vantar_pa_byte {
            self.vantar_pa_byte = (s.jag.kit.valt == gammalt && kvar > dt).then_some((gammalt, kvar - dt));
        }
        self.tid += dt;
        self.blinka = !self.blinka;
        self.slot -= dt; self.undvek -= dt; self.sido -= dt; self.lat -= dt; self.puffat -= dt;
        self.ge_upp.retain_mut(|g| { g.1 -= dt; g.1 > 0.0 });
        let mut i = Indata { yaw: self.sikte.x, pitch: 0.0, ..Default::default() };
        let j = s.jag;
        let p = j.kropp.pos;
        if j.nere > 0.0 || j.hp <= 0.0 { return i; }
        // Fastnat? Räkna bara när vi försökt röra oss.
        if self.lat > 0.0 { self.fast = 0.0; }
        if p.distance(self.forra) > 0.8 { self.forra = p; self.fast = 0.0; } else { self.fast += dt; }

        if j.fast != 0 { return self.pa_ryggen(s, i); }
        if self.undvik(s, &mut i) {
            self.pending_vent = None;
            return i;
        }
        // A teammate's movement can arrive before the grip reply. Do not
        // change handles mid-request. A new order or a closed vent wins.
        if let Some((handle, order, until)) = self.pending_vent {
            if order == self.mal && self.tid < until
                && s.mote.is_some_and(|m| m.oppen() && m.grepp(s.id, p) == Some(crate::mote::Grepp::Ta(handle))) {
                self.lat = 0.4;
                return i;
            }
            self.pending_vent = None;
        }
        let arbete = s.mote.is_some_and(|m| m.haller(s.id).is_some() || m.oppen()) || matches!(self.mal, Mal::Grepp(_));
        if arbete && self.samarbeta(s, &mut i, dt) { return i; }
        let mal = self.malpos(s);
        if j.hp < j.maxhp * 0.45 && self.laka(s, &mut i, dt) { return i; }
        if self.losa(s, &mut i, dt) { return i; }
        // Den som är på väg försvarar sig men jagar inte. Efter tolv sekunders strid, eller med halva livet kvar, springer hen vidare i åtta
        let resa = matches!(self.mal, Mal::Ga(_)) && matches!(s.o.rum, Rum::Varld);
        if resa && self.uppehall >= 0.0 && j.hp < j.maxhp * 0.5 && s.sedda.iter().any(|x| x.fiende && x.r.hp > 0.0 && x.r.pos.distance(p) < 12.0) { self.uppehall = -8.0; }
        if self.uppehall < 0.0 { self.uppehall = (self.uppehall + dt).min(0.0); }
        if !(resa && self.uppehall < 0.0) && self.slass(s, &mut i, dt, mal) { if resa { self.uppehall += dt; if self.uppehall > 12.0 { self.uppehall = -8.0; } } return i; }
        if !arbete && self.samarbeta(s, &mut i, dt) { return i; }
        if self.uppehall > 0.0 { self.uppehall = (self.uppehall - dt).max(0.0); }
        if j.hp < j.maxhp * 0.75 && j.matt <= 0.0 && j.ater <= 0.0 { i.knappar |= self.tryck(knapp::ATA); }
        if let Some((m, nog)) = mal { if vec2(m.x - p.x, m.z - p.z).length() > nog { self.ga(s, m, &mut i, dt); if p.distance(m) > 14.0 && j.kropp.ork > 35.0 { i.knappar |= knapp::SPRING; } } else { self.lat = 0.5; } } else { self.lat = 0.5; }
        i
    }
    fn tryck(&self, k: u16) -> u16 { if self.blinka { k } else { 0 } }

    fn malpos(&self, s: &Sinnen) -> Option<(Vec3, f32)> {
        match self.mal {
            Mal::Vila | Mal::Grepp(_) => None,
            Mal::Folj(id) | Mal::Fanga(id) | Mal::Slapp(id) => s.sedda.iter().find(|x| x.id == id).map(|x| (x.r.pos, 3.0 + self.roll as f32 * 0.8)),
            Mal::Ga(p) => Some((p, 1.5)),
            Mal::Hall(p, r) => Some((p, r)),
            Mal::Rensa => {
                // Närmaste stängda port är målet. Annars kistan.
                let p = s.jag.kropp.pos;
                let mut v: Vec<&Sedd> = s.sedda.iter().filter(|x| matches!(x.sort, Sort::Kista) && x.r.hp > 0.0).collect();
                v.sort_by(|a, b| a.r.pos.distance(p).total_cmp(&b.r.pos.distance(p)));
                v.first().map(|x| (x.r.pos, 1.8)).or_else(|| if let Rum::Instans(i) = s.o.rum { i.narmaste(p, |c| c == b'T').map(|p| (p, 1.8)) } else { None })
            }
        }
    }

    /// Människans robot får börja ett arbete. En följeslagare hjälper den som börjat, eller lyder en order.
    fn samarbeta(&mut self, s: &Sinnen, i: &mut Indata, dt: f32) -> bool {
        let (Some(m), Rum::Instans(inst)) = (s.mote, s.o.rum) else { return false };
        if m.klar { return false; }
        let p = s.jag.kropp.pos;
        let (haller, behov, foljare) = (m.haller(s.id), m.behov(), s.id >> 62 == 1);
        if let Mal::Grepp(k) = self.mal {
            if haller == Some(k) { self.lat = 0.4; return true; }
            return self.till_plats(s, inst, m.plats[k as usize % m.antal()], i, dt);
        }
        if matches!(self.mal, Mal::Slapp(_)) { return false; }
        if haller.is_some() { self.lat = 0.4; return true; }
        let borja = match self.mal { Mal::Rensa | Mal::Fanga(_) => true, Mal::Folj(_) => m.spelare_haller(), _ => false };
        if behov == 0 || !borja { return false; }
        if m.bunden() && (m.post().distance(p) > 40. || self.vag_till(s, inst, m.post()).is_none()) { return false; }
        let van = |x: &&Sedd| x.van && x.r.hp > 0.0;
        // Någon måste ha händerna fria att lossa linan. Annars står alla och bromsar en bunden vagn.
        let spelare = s.sedda.iter().filter(van).filter(|x| x.sort == Sort::Spelare).count() + usize::from(!foljare);
        let grepp_som_behovs = if m.bunden() { behov.min(spelare.saturating_sub(1)) } else { behov };
        let narmast = |q: Vec3| s.sedda.iter().filter(van).filter(|x| (x.sort == Sort::Foljare) == foljare && m.haller(x.id).is_none()).all(|x| x.r.pos.distance(q) >= p.distance(q));
        if m.hallna() < grepp_som_behovs {
            let k = (0..m.antal()).filter(|&k| m.hand[k] == 0 && narmast(m.plats[k])).min_by(|&a, &b| m.plats[a].distance(p).total_cmp(&m.plats[b].distance(p)));
            if let Some(k) = k && self.till_plats(s, inst, m.plats[k], i, dt) { return true; }
        }
        if self.mal == Mal::Rensa && m.bunden() && m.hallna() >= grepp_som_behovs && narmast(m.post()) {
            return self.till_plats(s, inst, m.post(), i, dt);
        }
        if matches!(self.mal, Mal::Rensa | Mal::Fanga(_)) && let Some((q, het)) = m.axel() && !matches!(m.vad, crate::mote::Vad::Vagn(v) if v.kilad) {
            let har = self.har(s, El::Vatten);
            if het && har { self.skjut(s, El::Vatten, q, 1.2, i, dt); return true; }
            if !har && self.hamta(s, El::Vatten, i, dt) { return true; }
        }
        false
    }
    fn till_plats(&mut self, s: &Sinnen, inst: &Instans, q: Vec3, i: &mut Indata, dt: f32) -> bool {
        let p = s.jag.kropp.pos; let d = vec2(q.x - p.x, q.z - p.z).length();
        if d > 1.1 {
            if self.vag_till(s, inst, q).is_none() { return false; }
            self.ga(s, q, i, dt); if d > 7.0 && s.jag.kropp.ork > 40.0 { i.knappar |= knapp::SPRING; }
        } else {
            self.lat = 0.4;
            // E växlar. Vänta in svaret, annars släpper nästa tryck greppet igen på ett långsamt nät.
            if self.slot <= 0.0 {
                i.knappar |= knapp::ANVAND;
                self.slot = 0.8;
                if let Some(m) = s.mote && m.oppen()
                    && let Some(crate::mote::Grepp::Ta(handle)) = m.grepp(s.id, p) {
                    self.pending_vent = Some((handle, self.mal, self.tid + 1.5));
                }
            }
        }
        true
    }

    fn undvik(&mut self, s: &Sinnen, i: &mut Indata) -> bool {
        let j = s.jag; let p = j.kropp.pos;
        for x in s.sedda.iter().filter(|x| x.fiende) {
            let Some((a, kvar)) = x.r.attack() else { continue };
            let Some(att) = x.sort.def().attacker.get(a) else { continue };
            let vek = kvar < 0.42 && kvar > 0.02;
            match att.form {
                // A ground shock needs time for lift as well as a round trip.
                // Release the button once airborne so a dodge cannot unfurl a wing.
                Form::Ring { r } if x.r.pos.distance(p) < r + 2.0 && kvar < 0.5 => {
                    if matches!(j.kropp.lage, Lage::Mark | Lage::Surf) && !j.kropp.hoppade {
                        i.knappar |= knapp::HOPP;
                    }
                    if kvar < 0.2 {
                        i.dir = vec2(p.x - x.r.pos.x, p.z - x.r.pos.z).normalize_or(Vec2::X) * 0.6;
                    }
                    return true;
                }
                Form::Kon { .. } | Form::Cirkel { .. } if vek && self.undvek <= 0.0 && i_form(att.form, x.r.pos, x.r.yaw, p, 0.6) => {
                    // Värnet parerar, de andra rullar undan
                    let bort = vec2(p.x - x.r.pos.x, p.z - x.r.pos.z).normalize_or(Vec2::X);
                    if self.roll == 0 { if kvar < 0.2 { i.knappar |= knapp::PARERA; i.yaw = (-bort.x).atan2(-bort.y); self.undvek = 0.5; } return kvar < 0.2; }
                    if j.kropp.ork > 16.0 { i.dir = bort; i.knappar |= knapp::RULLA; self.undvek = 0.8; return true; }
                }
                Form::Strale { r } if kvar < 0.7 && x.r.pos.distance(p) < r => {
                    let d = vec2(p.x - x.r.pos.x, p.z - x.r.pos.z).normalize_or(Vec2::X);
                    let rikt = vec2(x.r.yaw.sin(), x.r.yaw.cos());
                    if rikt.dot(d) > 0.97 { i.dir = d.perp() * if x.id % 2 == 0 { 1.0 } else { -1.0 }; if self.undvek <= 0.0 && kvar < 0.35 && j.kropp.ork > 16.0 { i.knappar |= knapp::RULLA; self.undvek = 0.8; } else { i.knappar |= knapp::SPRING; } return true; }
                }
                _ => {}
            }
        }
        false
    }

    /// Ånga läker. Finns den nära går vi dit, annars äter vi.
    fn laka(&mut self, s: &Sinnen, i: &mut Indata, dt: f32) -> bool {
        let p = s.jag.kropp.pos;
        let (cx, cz) = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
        let mut bast: Option<(f32, Vec3)> = None;
        for dx in -5..=5 { for dz in -5..=5 { if (s.o.falt)(cx + dx, cz + dz) == Some(Falt::Anga) { let q = Vec3::new((cx + dx) as f32 * RUTA + 1.0, p.y, (cz + dz) as f32 * RUTA + 1.0); let d = q.distance(p); if bast.is_none_or(|b| d < b.0) { bast = Some((d, q)); } } } }
        if let Some((d, q)) = bast { if d > 1.0 { self.ga(s, q, i, dt); } else { self.lat = 0.4; } return true; }
        if s.jag.ater > 0.0 { self.lat = 0.4; return true; }
        if s.jag.matt <= 0.0 && !s.sedda.iter().any(|x| x.fiende && x.r.hp > 0.0 && x.r.pos.distance(p) < 5.0) { i.knappar |= self.tryck(knapp::ATA); }
        false
    }

    /// Knutar, rankor och sköldar: ta reda på vad som krävs, hämta det och använd det.
    fn losa(&mut self, s: &Sinnen, i: &mut Indata, dt: f32) -> bool {
        let p = s.jag.kropp.pos;
        let oppet = |x: &&Sedd| {
            if x.r.hp <= 0.0 { return false; }
            if x.sort.knut() || x.sort == Sort::Ranka { return true; }
            x.sort.boss() && x.sort != Sort::Urandan && x.r.sparr().is_some()
        };
        let mut v: Vec<&Sedd> = s.sedda.iter().filter(oppet).filter(|x| !self.ge_upp.iter().any(|g| g.0 == x.id)).filter(|x| matches!(s.o.rum, Rum::Instans(_)) || x.r.pos.distance(p) < 30.0).collect();
        v.sort_by(|a, b| a.r.pos.distance(p).total_cmp(&b.r.pos.distance(p)));
        // Följare löser det som är nära. Den som rensar tar allt i sin avdelning.
        for x in v.into_iter().take(4) {
            let d = x.r.pos.distance(p);
            if !matches!(self.mal, Mal::Rensa) && d > 26.0 { continue; }
            // Avbryt bara för en fiende som stridsvalet kan nå. Annars
            // kan den som står bakom porten hindra oss från att öppna den.
            if !x.sort.boss() && s.sedda.iter().any(|f| f.fiende && f.r.hp > 0. && !f.sort.boss()
                && f.sort != Sort::Fro && f.r.pos.distance_squared(p) < 49.
                && match s.o.rum {
                    Rum::Instans(inst) => self.vag_till(s, inst, f.r.pos).is_some(),
                    Rum::Varld => true,
                }) { return false; }
            if x.sort.boss() && self.roll == 0 { continue; } // värnet håller blicken
            if let Rum::Instans(inst) = s.o.rum && self.vag_till(s, inst, x.r.pos).is_none() { continue; }
            let sort = if x.sort.boss() { sparr_sort(x.r.sparr().unwrap()) } else { x.sort };
            let skor = x.r.flaggor & flagga::SKOR != 0;
            if sort == Sort::SlaggKnut && skor || (sort == Sort::Ranka && !self.har(s, El::Eld) && self.roll == 0) { self.hugg(s, x, i, dt); return true; }
            if x.r.flaggor & flagga::BRAND != 0 && sort == Sort::Ranka { return false; }
            let behov = el_for(sort);
            if self.puffat > 0.0 && d < 14.0 { self.lat = 0.3; return false; }
            if self.har(s, behov) { if self.skjut(s, behov, x.r.pos + Vec3::Y * if x.sort.boss() { 2.5 } else { 1.0 }, x.sort.def().r, i, dt) { self.puffat = 0.9; } return true; }
            if self.hamta(s, behov, i, dt) { return true; }
            self.ge_upp.push((x.id, 4.0));
        }
        false
    }
    fn har(&self, s: &Sinnen, behov: El) -> bool { El::ALLA.into_iter().any(|e| duger(behov, e) && s.jag.kit.har(e)) }

    /// Gå till närmaste källa och fyll motsvarande verktyg. Falskt om ingen finns.
    fn hamta(&mut self, s: &Sinnen, el: El, i: &mut Indata, dt: f32) -> bool {
        let p = s.jag.kropp.pos;
        let sikt = Indata { yaw: i.yaw, ..Default::default() }.sikte();
        if let Some((e, _)) = hamta_material(s.o, p, sikt) && duger(el, e) { i.knappar |= self.tryck(knapp::FYLL); self.lat = 0.4; return true; }
        let kalla = match s.o.rum {
            Rum::Instans(inst) => {
                let mut v: Vec<Vec3> = inst.kallor().filter(|k| duger(el, k.0)).map(|k| k.1).collect();
                let c: &[u8] = match el { El::Eld => b"l", El::Vatten => b"~s", El::Kold => b"s", _ => b"" };
                if !c.is_empty() { let mut r: Vec<Vec3> = vec![]; for j in 0..inst.h { for k in 0..inst.w { if c.contains(&inst.ruta(k, j)) { r.push(inst.mitt(k, j)); } } } r.sort_by(|a, b| a.distance(p).total_cmp(&b.distance(p))); v.extend(r.into_iter().take(5)); }
                v.sort_by(|a, b| a.distance(p).total_cmp(&b.distance(p)));
                v.into_iter().take(6).find(|q| self.vag_till(s, inst, *q).is_some())
            }
            Rum::Varld => {
                let mut b: Option<Vec3> = None;
                s.o.varld.objekt_nara(p, 70.0, |o| { let e = match o.sort { Objekt::Lager => El::Eld, Objekt::Askvaxt => El::Blixt, Objekt::Kristall => El::Kold, _ => return }; if duger(el, e) && b.is_none_or(|q| q.distance(p) > o.pos.distance(p)) { b = Some(o.pos); } });
                if b.is_none() { for r in 1..12 { for k in 0..12 { let a = k as f32 * 0.5236; let q = p + Vec3::new(a.cos(), 0.0, a.sin()) * r as f32 * 6.0; if b.is_none() && s.o.marktyp(q).material().is_some_and(|e| duger(el, e)) { b = Some(q); } } } }
                b
            }
        };
        let Some(k) = kalla else { return false };
        let d = vec2(k.x - p.x, k.z - p.z);
        i.yaw = d.x.atan2(d.y); self.sikte.x = i.yaw;
        self.ga(s, k, i, dt);
        true
    }

    /// Tab går ett steg. Vid hög tur-och-returtid kan ett andra tryck
    /// annars passera rätt redskap innan vi har fått se det. En utebliven
    /// ändring (t.ex. en avbruten handling) får ett nytt försök efter 0,6 s.
    fn redo(&mut self, s: &Sinnen, el: El, i: &mut Indata) -> bool {
        if self.vantar_pa_byte.is_some() { return false; }
        let kit = &s.jag.kit;
        if kit.i_hand().is_some_and(|e| duger(el, e) && kit.har(e)) { return true; }
        if self.blinka {
            self.vantar_pa_byte = Some((kit.valt, 0.6));
            i.knappar |= knapp::BYT;
        }
        false
    }

    fn skjut(&mut self, s: &Sinnen, el: El, mal: Vec3, r: f32, i: &mut Indata, dt: f32) -> bool {
        let p = s.jag.kropp.pos + Vec3::Y * 1.14;
        let d = mal - p;
        let l = d.length() - r;
        let fri = s.o.fri_sikt(p, mal - d.normalize_or_zero() * (r + 0.6));
        i.yaw = d.x.atan2(d.z); i.pitch = (d.y / d.length().max(0.1)).asin(); self.sikte = vec2(i.yaw, i.pitch);
        // Sikta över målet för att kompensera fallet. En urladdning
        // kräver att spetsen kommer ända fram.
        let avstand = match el { El::Blixt => 1.4, El::Vatten | El::Luft => 4.8, _ => 7.5 };
        if l > avstand || !fri { self.ga(s, mal, i, dt); i.yaw = self.sikte.x; return false; }
        self.lat = 0.4;
        if !self.redo(s, el, i) { return false; }
        if let Some(e) = s.jag.kit.i_hand() && !matches!(e, El::Blixt | El::Luft) {
            let (fart, _) = crate::verktyg::bana(e, 1.);
            let tid = (d.length() - 0.68).max(0.) / fart;
            i.pitch = (d.y + 0.5 * crate::kropp::G * tid * tid).atan2((vec2(d.x, d.z).length() - 0.68).max(0.1));
        }
        if s.jag.kit.vila <= 0.0 && self.slot <= 0.0 && self.blinka { i.knappar |= knapp::BRUKA; self.slot = 0.35; return true; }
        false
    }

    fn hugg(&mut self, s: &Sinnen, x: &Sedd, i: &mut Indata, dt: f32) {
        let p = s.jag.kropp.pos;
        let d = vec2(x.r.pos.x - p.x, x.r.pos.z - p.z);
        i.yaw = d.x.atan2(d.y); self.sikte.x = i.yaw;
        if d.length() - x.sort.def().r > 1.7 { self.ga(s, x.r.pos, i, dt); i.yaw = self.sikte.x; if d.length() > 7.0 && s.jag.kropp.ork > 40.0 { i.knappar |= knapp::SPRING; } }
        else { self.lat = 0.4; i.knappar |= self.tryck(knapp::SLAG); }
    }

    fn slass(&mut self, s: &Sinnen, i: &mut Indata, dt: f32, mal: Option<(Vec3, f32)>) -> bool {
        let p = s.jag.kropp.pos;
        let rack = if matches!(s.o.rum, Rum::Instans(_)) { 32.0 } else if matches!(self.mal, Mal::Ga(_)) { 9.0 } else { 20.0 };
        let kan = |x: &&Sedd| x.fiende && x.r.hp > 0.0 && x.r.pos.distance(p) < rack && !matches!(x.sort, Sort::Fro) && (x.r.pos.y - p.y).abs() < 12.0;
        let mut v: Vec<&Sedd> = s.sedda.iter().filter(kan).collect();
        // Frusna mål först: de krossas. Sedan de närmaste.
        v.sort_by(|a, b| { let k = |x: &Sedd| x.r.pos.distance(p) - if x.r.flaggor & flagga::FRUSEN != 0 { 9.0 } else { 0.0 } + if self.ge_upp.iter().any(|g| g.0 == x.id) { 60.0 } else { 0.0 }; k(a).total_cmp(&k(b)) });
        let Some(x) = (if let Rum::Instans(inst) = s.o.rum { v.iter().take(6).find(|x| self.vag_till(s, inst, x.r.pos).is_some()) } else { v.first() }) else { return false };
        // Följare lämnar inte sin ledare långt bakom sig
        if let (Mal::Folj(_) | Mal::Fanga(_) | Mal::Slapp(_), Some((m, _))) = (self.mal, mal) && m.distance(p) > 30.0 { return false; }
        if let (Mal::Hall(c, r), true) = (self.mal, true) && x.r.pos.distance(c) > r + 15.0 { return false; }
        if self.fast > 5.0 { self.ge_upp.push((x.id, 6.0)); self.fast = 0.0; }
        let d = x.r.pos.distance(p) - x.sort.def().r;
        let f = x.r.flaggor;
        // Urandan på knä: upp på ryggen
        if x.sort == Sort::Urandan && f & flagga::STEL != 0 {
            let sort = x.r.sparr().map(sparr_sort);
            let redo = sort.is_none_or(|q| self.har(s, el_for(q)));
            if redo { if d < 2.6 { i.knappar |= self.tryck(knapp::ANVAND); self.lat = 0.4; } else { self.ga(s, x.r.pos, i, dt); i.knappar |= knapp::SPRING; } return true; }
            if self.hamta(s, el_for(sort.unwrap()), i, dt) { i.knappar |= knapp::SPRING; return true; }
        }
        // Ha rätt element redo till Urandans nästa knut
        if x.sort == Sort::Urandan && self.roll != 0 && let Some(q) = x.r.sparr().map(sparr_sort) && !self.har(s, el_for(q)) && self.hamta(s, el_for(q), i, dt) { return true; }
        if f & flagga::FRUSEN != 0 { self.hugg(s, x, i, dt); return true; }
        // Vävare och skyttar använder det de bär när det ger en reaktion
        if self.roll != 0 && x.sort != Sort::Urandan && s.jag.kit.vila <= 0.0 && d < 13.0 && self.puffat <= 0.0 {
            for el in El::ALLA.into_iter().filter(|&e| e != El::Luft && s.jag.kit.har(e)) {
                let bra = match el { El::Kold => f & flagga::BRAND == 0, El::Blixt => s.jag.st.blot <= 0.0 || d > KEDJA * 2.0, El::Vatten => f & (flagga::BLOT | flagga::BRAND) == 0, El::Eld => f & (flagga::BLOT | flagga::BRAND) == 0, _ => false };
                if bra { if self.skjut(s, el, x.r.pos + Vec3::Y * x.sort.def().h * 0.5, x.sort.def().r, i, dt) { self.puffat = 1.2; } return true; }
            }
            if s.jag.kit.mangd.iter().all(|&n| n == 0) {
                let sikt = Indata { yaw: i.yaw, ..Default::default() }.sikte();
                if hamta_material(s.o, p, sikt).is_some() { i.knappar |= self.tryck(knapp::FYLL); return true; }
            }
        }
        // Ångkokaren blåser ånga åt den som är svagast: vatten på eld eller eld på blött
        self.hugg(s, x, i, dt);
        true
    }

    fn pa_ryggen(&mut self, s: &Sinnen, mut i: Indata) -> Indata {
        let Some(x) = s.sedda.iter().find(|x| x.id == s.jag.fast) else { return i };
        let Some(q) = x.r.sparr().map(sparr_sort) else { return i };
        if q == Sort::SlaggKnut && x.r.flaggor & flagga::SKOR != 0 { i.knappar |= self.tryck(knapp::SLAG); return i; }
        let el = el_for(q);
        if !self.har(s, el) { return i; }
        if self.redo(s, el, &mut i) && self.blinka && s.jag.kit.vila <= 0. { i.knappar |= knapp::BRUKA; }
        i
    }

    fn vag_till(&self, s: &Sinnen, inst: &Instans, m: Vec3) -> Option<Vec<Vec2>> {
        let mut sparr: Vec<(i32, i32)> = s.sedda.iter().filter(|x| matches!(x.sort, Sort::Dorr | Sort::Ranka) && x.r.hp > 0.0).map(|x| inst.vid(x.r.pos.x, x.r.pos.z)).collect();
        if let Some(h) = s.mote.and_then(|m| m.hinder()) { sparr.push(inst.vid(h.x, h.z)); }
        let v = inst.vag(s.jag.kropp.pos, m, s.o.tid, |i, j| sparr.contains(&(i, j)));
        // En vandrande vägg kan stå i vägen just nu men inte om en stund
        v.or_else(|| inst.vag(s.jag.kropp.pos, m, s.o.tid + 30.0, |i, j| sparr.contains(&(i, j))))
    }

    fn ga(&mut self, s: &Sinnen, m: Vec3, i: &mut Indata, dt: f32) {
        let p = s.jag.kropp.pos;
        self.vagt -= dt;
        let rakt = vec2(m.x - p.x, m.z - p.z);
        let mut mot = rakt;
        match s.o.rum {
            Rum::Instans(inst) => {
                if self.vagt <= 0.0 || self.vagmal.distance(m) > 2.0 { self.vag = self.vag_till(s, inst, m).unwrap_or_default(); self.vagmal = m; self.vagt = 0.7; }
                while self.vag.len() > 1 && self.vag[0].distance(vec2(p.x, p.z)) < 0.9 { self.vag.remove(0); }
                if let Some(&q) = self.vag.first() && self.vag.len() > 1 { mot = q - vec2(p.x, p.z); }
                // Vänta vid en vägg som snart flyttar sig
                let (a, b) = inst.vid(p.x + mot.normalize_or_zero().x * 1.8, p.z + mot.normalize_or_zero().y * 1.8);
                if inst.vagg(a, b, s.o.tid) >= 6.0 && matches!(inst.ruta(a, b), b'A' | b'B') { self.lat = 0.5; return; }
            }
            Rum::Varld => {
                if rakt.length() > 90.0 {
                    if self.vagt <= 0.0 || self.vagmal.distance(m) > 20.0 { self.vag = fard(vec2(p.x, p.z), vec2(m.x, m.z)); self.vagmal = m; self.vagt = 25.0; }
                    while self.vag.len() > 1 && self.vag[0].distance(vec2(p.x, p.z)) < 9.0 { self.vag.remove(0); }
                    if let Some(&q) = self.vag.first() { mot = q - vec2(p.x, p.z); }
                }
            }
        }
        i.dir = mot.normalize_or_zero();
        if matches!(s.o.rum, Rum::Varld) && !kettle::indoors(m) && let Some(d) = kettle::detour(p, i.dir) { i.dir = d; }
        if matches!(s.o.rum, Rum::Varld) && matches!(s.jag.kropp.lage, Lage::Mark | Lage::Luft | Lage::Glid) {
            // Gå runt lava: vrid så lite som möjligt, och håll fast vid den sida du valt
            let het = |d: Vec2| [2.5f32, 5.0, 8.0].iter().any(|r| { let q = p + Vec3::new(d.x, 0.0, d.y) * *r; s.o.marktyp(q) == Mark::Lava });
            if s.o.marktyp(p) == Mark::Lava {
                if let Some(d) = (0..80).map(|k| Vec2::from_angle(k as f32 * 0.7854) * (1.5 + (k / 8) as f32 * 1.5)).find(|d| s.o.marktyp(p + Vec3::new(d.x, 0.0, d.y)) != Mark::Lava) { i.dir = d.normalize(); i.knappar |= knapp::SPRING; return; }
            } else if het(i.dir) {
                let sida = if self.sidodir.x >= 0.0 { 1.0 } else { -1.0 };
                if let Some(d) = (1..=16).map(|k| { let a = ((k + 1) / 2) as f32 * 0.35 * if k % 2 == 1 { sida } else { -sida }; Vec2::from_angle(a).rotate(i.dir) }).find(|d| !het(*d)) { i.dir = d; }
            }
        }
        if self.fast > 0.9 && self.sido <= 0.0 { let a = i.dir.to_angle() + if self.slump.f() < 0.5 { 1.0 } else { -1.0 } * self.slump.mellan(0.7, 1.9); self.sidodir = Vec2::from_angle(a); self.sido = 0.9; self.fast = 0.4; }
        if self.sido > 0.0 { i.dir = self.sidodir; if self.blinka { i.knappar |= knapp::HOPP; } }
        if s.jag.kropp.lage == Lage::Sim && self.blinka { i.knappar |= knapp::HOPP; }
        if s.jag.kropp.lage == Lage::Luft && s.jag.kropp.vel.y < -7.0 || s.jag.kropp.lage == Lage::Glid { i.knappar |= knapp::HOPP; }
        let _ = Lage::Mark;
    }
}

/// Resväg längs vägnätet.
pub fn fard(a: Vec2, b: Vec2) -> Vec<Vec2> {
    let v = vagar();
    let mut n: Vec<Vec2> = vec![a, b];
    let ix = |p: Vec2, n: &mut Vec<Vec2>| n.iter().position(|q| q.distance(p) < 1.0).unwrap_or_else(|| { n.push(p); n.len() - 1 });
    let mut kant: Vec<(usize, usize, f32)> = vec![];
    for (p, q) in v {
        let (i, j) = (ix(p, &mut n), ix(q, &mut n));
        // Gå av och på vägen där den är närmast
        let mut punkter = vec![(0.0, i), (1.0, j)];
        for (e, m) in [(0, a), (1, b)] { let t = ((m - p).dot(q - p) / (q - p).length_squared()).clamp(0.0, 1.0); let c = p.lerp(q, t); if c.distance(m) < 420.0 { let k = ix(c, &mut n); kant.push((e, k, c.distance(m) * 1.5)); punkter.push((t, k)); } }
        punkter.sort_by(|x, y| x.0.total_cmp(&y.0));
        for w in punkter.windows(2) { kant.push((w[0].1, w[1].1, n[w[0].1].distance(n[w[1].1]))); }
    }
    kant.push((0, 1, a.distance(b) * 1.9));
    let mut d = vec![f32::INFINITY; n.len()]; let mut fore = vec![0; n.len()]; let mut klar = vec![false; n.len()];
    d[0] = 0.0;
    while let Some(u) = (0..n.len()).filter(|&i| !klar[i] && d[i].is_finite()).min_by(|&x, &y| d[x].total_cmp(&d[y])) {
        klar[u] = true;
        if u == 1 { break; }
        for &(x, y, l) in &kant { for (x, y) in [(x, y), (y, x)] { if x == u && d[u] + l < d[y] { d[y] = d[u] + l; fore[y] = u; } } }
    }
    let mut ut = vec![b]; let mut k = 1;
    while fore[k] != 0 && ut.len() < 200 { k = fore[k]; ut.push(n[k]); }
    ut.reverse();
    ut
}

#[cfg(test)]
mod test {
    use super::*;

    /// Isolate one uninterrupted shock on the flat Crucible floor. The two
    /// 10 Hz clocks can each start on any of three 30 Hz simulation ticks.
    /// Fixed delays model elapsed time, not packet loss or a real connection.
    #[test]
    fn orrek_jump_timing_by_client_phase() {
        use crate::DT;
        use crate::proto::bitar;
        use std::collections::VecDeque;

        let world = Varld::ny();
        let arena = Instans::ny(4);
        let boss = arena.fynd().into_iter().find(|f| f.sort == Sort::Slaggfadern).unwrap();
        let (index, attack) = boss.sort.def().attacker.iter().enumerate()
            .find(|(_, a)| matches!(a.form, Form::Ring { .. })).unwrap();
        let vents = crate::mote::Mote::ny(&arena);
        let room = Rum::Instans(Box::new(arena));
        let trial = |snapshot: usize, think: usize, down: usize, up: usize, lag: u8| {
            let mut j = JagLage { hp: 100., maxhp: 100., maxork: 100., orkfaktor: 1.,
                strid: true, ..Default::default() };
            j.kropp.pos = boss.pos + Vec3::Z * 3.8;
            j.kropp.ork = 100.;
            let mut seen = [Sedd { id: 2, sort: boss.sort, fiende: true, van: false,
                r: Rorelse { pos: boss.pos, hp: 1., ..Default::default() } }];
            let mut player = j;
            let mut brain = Hjarna::ny(0, 5);
            brain.mal = Mal::Rensa;
            let mut input = Indata::default();
            let mut pending = VecDeque::new();
            let mut commands = VecDeque::from(vec![input; up + 1]);
            // mobsteg subtracts DT on the tick the wind-up begins. Nearby
            // bodies and attack flags use pre-step positions, our body post-step.
            let mut left = attack.sikta - DT;
            for tick in 1..=90 {
                let phase = (left * 30.).clamp(0., 127.) as u8;
                left -= DT;
                let o = Omgivning { varld: &world, rum: &room, tid: (tick as f32 * DT) as f64,
                    extra: &[], falt: &|_, _| None, borta: &|_| false };
                let fy = fysik(&j);
                if left <= 0. {
                    // A miss must come from jumping, never from walking out.
                    let mut flat = j.kropp.pos;
                    flat.y = boss.pos.y;
                    assert!(i_form(attack.form, boss.pos, 0., flat, fy.r));
                    return !i_form(attack.form, boss.pos, 0., j.kropp.pos, fy.r);
                }
                crate::kropp::steg(&mut j.kropp, &fy, &commands.pop_front().unwrap(), &o, false, DT);
                if lag == 0 { assert_ne!(j.kropp.lage, Lage::Glid); }
                if tick % 3 == snapshot {
                    pending.push_back((tick + down, phase, j));
                }
                if pending.front().is_some_and(|p| p.0 == tick) {
                    let (_, raw, own) = pending.pop_front().unwrap();
                    player = own;
                    seen[0].r.flaggor = ((index + 1) as u16) << bitar::ATTACK;
                    // Zero preserves the wire value. Adding three ticks
                    // probes reacting 100 ms later with the very same brain.
                    seen[0].r.fas = raw + lag;
                }
                if tick % 3 == think {
                    input = brain.tank(&Sinnen { id: 1, mote: vents.as_ref(),
                        jag: &player, sedda: &seen, o: &o }, 0.1);
                }
                commands.push_back(input);
            }
            panic!("Orrek's shock did not resolve");
        };
        // 3 ticks = configured 100 ms. 5 ticks approximates the observed
        // 167 ms RTT, including normal scheduling. Both are round trips.
        for (down, up) in [(0, 0), (2, 1), (2, 3)] {
            let cleared = [9, 6, 3, 0].map(|lag| {
                let mut count = 0;
                for snapshot in 0..3 {
                    for think in 0..3 {
                        count += usize::from(trial(snapshot, think, down, up, lag));
                    }
                }
                count
            });
            eprintln!("Orrek RTT {} ticks, extra lag [300,200,100,0] ms: {cleared:?} clear out of 9", down + up);
            assert_eq!(cleared[3], 9, "{cleared:?}");
        }
    }

    #[test]
    fn wait_for_the_vent_grip_before_chasing_another_handle() {
        use crate::mote::{Grepp, Mote};
        let world = Varld::ny();
        let arena = Instans::ny(4);
        let mut vents = Mote::ny(&arena).unwrap();
        assert!(vents.knaboj(8));
        let room = Rum::Instans(Box::new(arena));
        let o = Omgivning { varld: &world, rum: &room, tid: 12., extra: &[],
            falt: &|_, _| None, borta: &|_| false };
        let mut j = JagLage { hp: 100., maxhp: 100., ..Default::default() };
        j.kropp.pos = vents.plats[0] + Vec3::X * 0.6;
        let closer = [Sedd { id: 2, sort: Sort::Spelare, van: true, fiende: false,
            r: Rorelse { pos: vents.plats[0], hp: 1., ..Default::default() } }];
        let decide = |brain: &mut Hjarna, m: &Mote, nearby: &[Sedd]| {
            brain.tank(&Sinnen { id: 1, mote: Some(m), jag: &j, sedda: nearby, o: &o }, 0.1)
        };
        let start = || {
            let mut brain = Hjarna::ny(1, 5);
            brain.mal = Mal::Rensa;
            assert!(decide(&mut brain, &vents, &[]).har(knapp::ANVAND));
            brain
        };
        for winner in [1, 2] {
            let mut brain = start();
            let mut server = vents;
            assert!(server.anvand(winner, j.kropp.pos, Grepp::Ta(0)));
            // A nearer teammate arrives before the ordered grip confirmation.
            for _ in 0..10 {
                let input = decide(&mut brain, &vents, &closer);
                assert_eq!(input.dir, Vec2::ZERO);
                assert_eq!(input.knappar, 0);
            }
            let next = decide(&mut brain, &server, &closer);
            assert_eq!(next.dir == Vec2::ZERO, winner == 1);
            assert!(!next.har(knapp::ANVAND));
        }
        let mut brain = start();
        let retries = (0..20).filter(|_| decide(&mut brain, &vents, &[]).har(knapp::ANVAND)).count();
        assert_eq!(retries, 1, "retry a lost input, never chatter");
        let mut brain = start();
        brain.mal = Mal::Grepp(1);
        assert_ne!(decide(&mut brain, &vents, &[]).dir, Vec2::ZERO);

        let mut brain = start();
        let mut closed = vents;
        if let crate::mote::Vad::Degel(d) = &mut closed.vad { d.oppen = false; }
        decide(&mut brain, &closed, &[]);
        assert!(brain.pending_vent.is_none());

        // A ground shock reaching the vent must interrupt the wait.
        let mut brain = start();
        let sort = Sort::Slaggfadern;
        let ring = sort.def().attacker.iter().position(|a| matches!(a.form, Form::Ring { .. })).unwrap();
        let threat = Sedd { id: 3, sort, fiende: true, van: false,
            r: Rorelse { pos: j.kropp.pos + Vec3::Z * 3.8, hp: 1.,
                flaggor: ((ring + 1) as u16) << crate::proto::bitar::ATTACK, fas: 12, ..Default::default() } };
        assert!(decide(&mut brain, &vents, &[threat]).har(knapp::HOPP));
        assert!(brain.pending_vent.is_none());
    }

    #[test]
    fn stangd_port_hindrar_fienden_fran_att_avbryta_arbetet() {
        let v = Varld::ny();
        let inst = Instans::ny(1);
        let sedd = |id, sort, pos| Sedd { id, sort, fiende: sort == Sort::Buse, van: false,
            r: Rorelse { pos, hp: 100., ..Default::default() } };
        let knut = sedd(2, Sort::SlaggKnut, inst.mitt(8, 19));
        let port = sedd(3, Sort::Dorr, inst.mitt(10, 22));
        let fiende = sedd(4, Sort::Buse, inst.mitt(10, 23));
        let mut j = JagLage { hp: 100., maxhp: 100., ..Default::default() };
        j.kropp.pos = inst.mitt(10, 21);
        assert!(j.kropp.pos.distance(fiende.r.pos) < 7.);
        j.kit.fyll(El::Vatten, false);
        let rum = Rum::Instans(Box::new(inst));
        let sedda = [knut, fiende, port];
        for antal in [3, 2] {
            let o = Omgivning { varld: &v, rum: &rum, tid: 35., extra: &[], falt: &|_, _| None, borta: &|_| false };
            let s = Sinnen { id: 1, mote: None, jag: &j, sedda: &sedda[..antal], o: &o };
            let mut h = Hjarna::ny(1, 5);
            h.mal = Mal::Rensa;
            let mut i = Indata::default();
            assert_eq!(h.losa(&s, &mut i, 0.1), antal == 3);
            if antal == 3 { assert!(i.dir.y < 0., "ska lämna vattnet mot knuten"); }
        }
    }

    #[test]
    fn vanta_pa_flaskan_aven_med_forsenat_besked() {
        let v = Varld::ny();
        let inst = Instans::ny(1);
        let q = inst.mitt(8, 19);
        let rum = Rum::Instans(Box::new(inst));
        let o = Omgivning { varld: &v, rum: &rum, tid: 10., extra: &[], falt: &|_, _| None, borta: &|_| false };
        for ryggen in [false, true] {
            for droj in [1, 2, 3, 5] {
                for tappat in [false, true] {
                    let sort = if ryggen { Sort::Urandan } else { Sort::SlaggKnut };
                    let r = Rorelse { pos: q, hp: 100., flaggor: if ryggen { 3 << crate::proto::bitar::SPARR } else { 0 }, ..Default::default() };
                    let sedda = [Sedd { id: 2, sort, fiende: ryggen, van: false, r }];
                    let mut j = JagLage { hp: 100., maxhp: 100., fast: if ryggen { 2 } else { 0 }, ..Default::default() };
                    j.kropp.pos = q + Vec3::X * 4.;
                    j.kit.fyll(El::Vatten, false);
                    j.kit.valt = 2;
                    let mut h = Hjarna::ny(1, 5);
                    h.mal = Mal::Rensa;
                    let mut hand = j.kit;
                    let mut vantande = std::collections::VecDeque::from(vec![hand; droj]);
                    let mut byten = 0;
                    let mut anvant = false;
                    for _ in 0..24 {
                        j.kit = vantande.pop_front().unwrap();
                        let ind = h.tank(&Sinnen { id: 1, mote: None, jag: &j, sedda: &sedda, o: &o }, 0.1);
                        if ind.knappar & knapp::BYT != 0 {
                            byten += 1;
                            if !tappat || byten > 1 { hand.byt(); }
                        }
                        if ind.knappar & knapp::BRUKA != 0 {
                            assert_eq!(hand.bruka(1.), Some(El::Vatten), "rygg {ryggen}, dröjsmål {droj}, tappat {tappat}");
                            anvant = true;
                            break;
                        }
                        vantande.push_back(hand);
                    }
                    assert!(anvant);
                    assert_eq!(byten, 1 + u32::from(tappat));
                }
            }
        }
    }

    /// Gå från a till b i den riktiga världen, utan fiender. Ger tiden i sekunder.
    fn vandra(a: Vec2, b: Vec2, nog: f32) -> Result<f32, String> {
        let v = Varld::ny(); let rum = Rum::Varld;
        let mut j = JagLage { hp: 100.0, maxhp: 100.0, maxork: 100.0, orkfaktor: 1.0, ..Default::default() };
        j.kropp.pos = Vec3::new(a.x, hojd(a.x, a.y) + 0.5, a.y); j.kropp.ork = 100.0;
        let mut h = Hjarna::ny(1, 5); h.mal = Mal::Ga(Vec3::new(b.x, hojd(b.x, b.y), b.y));
        let mut ind = Indata::default(); let mut lava = 0;
        for i in 0..30 * 700 {
            let o = Omgivning { varld: &v, rum: &rum, tid: i as f64 / 30.0, extra: &[], falt: &|_, _| None, borta: &|_| false };
            if i % 3 == 0 { ind = h.tank(&Sinnen { id: 0, mote: None, jag: &j, sedda: &[], o: &o }, 0.1); }
            let f = fysik(&j); crate::kropp::steg(&mut j.kropp, &f, &ind, &o, false, crate::DT);
            if o.marktyp(j.kropp.pos) == Mark::Lava && j.kropp.lage == Lage::Mark { lava += 1; if lava > 60 { return Err(format!("i lavan vid {}", j.kropp.pos)); } }
            if vec2(j.kropp.pos.x, j.kropp.pos.z).distance(b) < nog { return Ok(i as f32 / 30.0); }
        }
        Err(format!("fastnade vid {} på väg {a} -> {b}", j.kropp.pos))
    }
    #[test]
    fn man_kan_ga_overallt() {
        let port = |i: usize| REGION[i].mitt - REGION[i].mitt.normalize() * 9.0;
        let mut par = vec![(LA, vec2(20.0, 20.0))];
        for i in 0..4 { par.push((by(i), port(i))); par.push((by(i), dungeon(i))); par.push((LA, by(i))); par.push((port(i), port((i + 1) % 4))); par.push((port(i), vec2(0.0, 0.0))); }
        let fel: Vec<String> = std::thread::scope(|t| par.iter().map(|&(a, b)| t.spawn(move || vandra(a, b, 4.5))).collect::<Vec<_>>().into_iter().filter_map(|h| h.join().unwrap().err()).collect());
        assert!(fel.is_empty(), "{fel:#?}");
    }
    /// An open door is no way through. Walk past every home from every side,
    /// and out of each one.
    #[test]
    fn long_walks_pass_the_open_homes_of_old_kettle() {
        let out = |k: usize, r: f32| by(0) + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 48.) * r;
        let mut walks: Vec<(Vec2, Vec2)> = (0..48).map(|k| (out(k, 8.), out(k, 48.))).collect();
        walks.extend((0..48).map(|k| (out(k, 48.), out(k + 21, 48.))));
        for n in kettle::HOMES {
            walks.extend([0, 16, 32].map(|k| (kettle::centre(n), out(k, 48.))));
        }
        let lost: Vec<String> = std::thread::scope(|t| {
            walks.chunks(12).map(|c| t.spawn(move || c.iter().filter_map(|&(a, b)| match vandra(a, b, 4.5) {
                Ok(s) if s < 60. => None,
                Ok(s) => Some(format!("{a} -> {b} took {s} s")),
                Err(e) => Some(e),
            }).collect::<Vec<_>>())).collect::<Vec<_>>().into_iter().flat_map(|h| h.join().unwrap()).collect()
        });
        assert!(lost.is_empty(), "{lost:#?}");
    }
    #[test]
    fn farden_foljer_vagarna() {
        let v = fard(LA, REGION[2].mitt);
        assert!(v.len() > 3 && *v.last().unwrap() == REGION[2].mitt, "{v:?}");
        let l: f32 = v.windows(2).map(|w| w[0].distance(w[1])).sum();
        assert!(l < LA.distance(REGION[2].mitt) * 1.6);
        assert_eq!(fard(vec2(10.0, 100.0), vec2(20.0, 110.0)).len(), 1);
    }
}
