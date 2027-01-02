//! The link to Godot: takes input, runs the same rules as the server and draws the world.
mod ljud;
mod gait;
mod halls;
mod surface;
mod soundings;
mod foreshore;
mod arbete;
mod skargard;
mod streaming;
mod horizon;
#[cfg(test)]
mod sightlines;
mod kit;
mod smedja;
mod warning;
mod verktyg;
mod groves;
mod fauna;
mod critters;
mod neighbours;
mod residents;
mod streets; mod contact;
mod bygg; mod effekter; mod modeller; mod rita; mod terrang;
use crate::effekter::{Moln, elfarg};
use crate::rita::*;
use crate::terrang::{Fabrik, Nyckel, Order};
use godot::classes::{ArrayMesh, Image, Material, MeshInstance3D, MultiMeshInstance3D, OmniLight3D, RenderingServer, image};
use godot::prelude::*;
use karna::brus::{hash, mjuk};
use karna::data::{Form, Lag, Sak, Sort};
use karna::hjarna::{Hjarna, Mal};
use karna::instans::{MALLAR, Rum, T, URANDAN};
use karna::kemi::{El, Falt, Handelse, Mark, RUTA, flagga};
use karna::kropp::{Indata, Lage, knapp};
use karna::proto::*;
use karna::session::{Fas, Session};
use karna::varld::*;
use karna::{Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::rc::Rc;

fn warning_shape(form: Form) -> (f32, f32) {
    match form {
        // strid::i_form tests distance to the edge of the player.
        Form::Kon { r, halv } => (r + Sort::Spelare.def().r, halv),
        Form::Cirkel { r } | Form::Ring { r } => (r + Sort::Spelare.def().r, std::f32::consts::PI),
        Form::Strale { r } => (r, 0.025),
        Form::Skott { .. } => (3.0, 0.12),
    }
}

// The choice of people belongs to departures from Kite’s End. A wind well on
// another island must not seem to open the same menu. Lifts are handled separately.
fn vid_avfard(p: Vec3) -> bool {
    let (x, z, y, r) = OAR[0];
    let q = vec2(p.x - x, p.z - z);
    ((r - 7.).powi(2)..=r*r).contains(&q.length_squared())
        && (p.y - (y + o_relief(0, q))).abs() < 1.0
}

#[test]
fn folkval_vid_avfard_och_inte_vid_vindbrunnen() {
    assert!(!vid_avfard(START));
    assert!(!vid_avfard(vec3(112., 330., 288.)));
    assert!(vid_avfard(vec3(108., 330., 271.)));
    for z in 270..=272 {
        for x in 107..=109 {
            let at = vec3(x as f32, 330., z as f32);
            assert_eq!(o_hojd(at), Some(at.y), "the departure apron must be clear");
            assert!(vid_avfard(at));
        }
    }
    let slope = vec3(139., o_yta(139., 280.).unwrap(), 280.);
    assert!(slope.y > 331. && vid_avfard(slope));
    assert!(!vid_avfard(slope + Vec3::Y * 2.));
    assert!(vid_avfard(vec3(120., 330., 333.)));
    assert!(!vid_avfard(vec3(120., 330., 335.)));
    assert!(!vid_avfard(vec3(120., 10., 333.)));
    for &(x, z, y, _) in &OAR[1..] {
        assert!(!vid_avfard(vec3(x, y, z)));
    }
}

struct Tillagg;
#[gdextension]
unsafe impl ExtensionLibrary for Tillagg {}

/// A dungeon leader or the old one in a pack. Nothing else of their size bears a name.
/// Campfires, thunder plants and the lamps and hearths a hall was built with.
fn hall_lights(i: &karna::instans::Instans, p: Vec3, fires: &mut Vec<(Vec3, f32)>, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
    for (el, q) in i.kallor() { if el == El::Eld { fires.push((q, 0.4)); } else { lights.push((q.distance(p), q + Vec3::Y * 1.6, 0xb08aff, 7.0)); } }
    lights.extend(halls::lamps(i).into_iter().map(|(q, c, r)| (q.distance(p) + 2., q, c, r)));
}
/// A creature with a name of its own: a hall's leader or one of the wilds.
fn named_foe(s: &Ser) -> bool { s.lag == Lag::Kvav && !s.sort.boss() && !s.namn.is_empty() }
/// Which of the four dungeon leaders this is, if any.
fn hall_leader(s: &Ser) -> Option<u32> { karna::instans::LEADERS.iter().position(|l| l.sort == s.sort && l.name == s.namn).map(|k| k as u32) }

pub const FOLKFARG: [u32; 5] = [0xd9502e, 0x2f93b8, 0x8fb4f0, 0x9a62d0, 0xc9a24a];
struct Visad { pos: Vec3, yaw: f32, fas: f32, gang: f32, traffad: f32, stor: bool, arbete: f32, bruk: bool, redskap: u8, slag: f32, sista_attack: Option<usize>, dold: bool, wardrobe: Option<(u32, f32)> }
struct Bricka { timber: Vec<ecology::Plant>, lod: u8, rot: Gd<Node3D>, obj: Vec<Obj>, dirty: bool }
/// Bits for the figure shader: what the rules say, soaked by rain, and 16 for
/// somebody under open sky, where snow and ash settle on the shoulders.
// shortcut: both end at the doorstep instead of thawing. Ease them per figure
// if travellers stand in doorways often enough for it to show.
fn weathered(state: u16, p: Vec3, room: &Rum, cover: &surface::Cover, rain: f32) -> f32 {
    let open = matches!(room, Rum::Varld) && !ar_under(p.y) && cover.open(p);
    let soaked = if open && rain > 0.25 { flagga::BLOT } else { 0 };
    (state & 15 | soaked | if open { 16 } else { 0 }) as f32
}

#[derive(GodotClass)]
#[class(base = Node3D)]
pub struct Varldsvy {
    base: Base<Node3D>,
    s: Option<Session>, varld: Rc<Varld>, fabrik: Option<Fabrik>, brickor: HashMap<Nyckel, Bricka>, bestallda: HashMap<Nyckel, u8>,
    forest: groves::Forest,
    removed: streaming::Removed,
    /// Metres to the nearest ground tile still missing, and still too coarse. Below zero for none.
    behind: [f32; 2],
    spring_mat: Option<Gd<Material>>,
    #[export] mark_mat: Option<Gd<Material>>, #[export] vatten_mat: Option<Gd<Material>>, #[export] gras_mat: Option<Gd<Material>>, #[export] court_glass: Option<Gd<Material>>, #[export] figur_mat: Option<Gd<Material>>, #[export] tree_mat: Option<Gd<Material>>,
    /// The same three for tiles past the reach of the shadows, drawn in one pass.
    #[export] mark_far: Option<Gd<Material>>, #[export] figur_far: Option<Gd<Material>>, #[export] figur_body: Option<Gd<Material>>, #[export] tree_far: Option<Gd<Material>>,
    #[export] moln_mat: Option<Gd<Material>>, #[export] ljus_mat: Option<Gd<Material>>, #[export] varning_mat: Option<Gd<Material>>, #[export] hall_air: Option<Gd<Material>>, #[export] is_mat: Option<Gd<Material>>, #[export] gras_mesh: Option<Gd<ArrayMesh>>,
    /// 0 low, 1 medium, 2 high
    #[export] kvalitet: i32,
    #[export] reduced_motion: bool,
    herds: critters::Herds,
    streets_folk: residents::Streets,
    neighbours: neighbours::Neighbours,
    review: Option<(u32, Vec3, f32)>,
    #[export] sjal: i32,
    // "calling" is the original wire silhouette. A craft pack is local,
    // like the scarf. Neither of these fields records a pledge.
    #[export] calling: i32,
    #[export] craft: i32,
    pibble_steg: Option<(Vec3, f32, f32)>,
    skyline: horizon::Skyline,
    #[export] rackvidd: f32,
    grupper: HashMap<u32, Grupp>, obj_mesh: HashMap<(u8, u8), Gd<ArrayMesh>>, visade: HashMap<u64, Visad>, moln: Moln, partiklar: Option<(Grupp, Grupp)>, lampor: Vec<Gd<OmniLight3D>>, room: (u32, u8, Option<Vec3>),
    varning: Option<Gd<MeshInstance3D>>, faltyta: Option<Gd<MeshInstance3D>>, isyta: Option<Gd<MeshInstance3D>>, falt_sum: u64, rainfall: f32, cover: surface::Cover, rumsrot: Option<Gd<Node3D>>, rumsmall: i32, vaggar: Vec<(Gd<Node3D>, i32, i32, f32)>, statiska: Vec<Gd<Node3D>>,
    ack: f32, forra: Vec3, nu: Vec3, mjukfel: Vec3, jag: JagLage, sista_yaw: f32, hander: VarArray, mer_json: GString, varld_json: GString, mer_ny: bool, varld_ny: bool, varld_forra: Option<VarldMer>,
    feet: contact::Feet,
    hjarna: Option<Hjarna>, tid: f32, dark: bool, steg_ljud: f32, antal_figurer: i32, sista_ind: Indata, tapped: u16, forra_lage: Lage,
}
impl Varldsvy {
    /// The material of something that stands in a tile at this level of detail.
    fn standing(&self, tree: bool, lod: u8) -> &Gd<Material> {
        match (tree, lod > 0) {
            (true, false) => &self.tree_mat, (true, true) => &self.tree_far,
            (false, false) => &self.figur_mat, (false, true) => &self.figur_far,
        }.as_ref().unwrap()
    }
}
/// Placed objects that are living trees and use tree.gdshader.
fn tree(o: Objekt) -> bool { matches!(o, Objekt::Lov | Objekt::Gran | Objekt::Alder | Objekt::Fir | Objekt::Palm | Objekt::Dod) }
fn farg(h: u32) -> [f32; 3] { bygg::rgb(h) }
fn json_heltal(v: serde_json::Value) -> serde_json::Value { use serde_json::Value::*; match v { Number(n) => match n.as_f64() { Some(f) if n.is_f64() && f.fract() == 0.0 && f.abs() < 9e15 => Number((f as i64).into()), _ => Number(n) }, Array(a) => Array(a.into_iter().map(json_heltal).collect()), Object(o) => Object(o.into_iter().map(|(k, v)| (k, json_heltal(v))).collect()), x => x } }

#[godot_api]
impl INode3D for Varldsvy {
    fn init(base: Base<Node3D>) -> Self {
        Varldsvy { base, feet: Default::default(), s: None, skyline: Default::default(), varld: Rc::new(Varld::ny()), fabrik: None, brickor: HashMap::new(), bestallda: HashMap::new(), forest: Default::default(), removed: Default::default(), behind: [-1.; 2], mark_mat: None, vatten_mat: None, spring_mat: None, gras_mat: None, court_glass: None, figur_mat: None, tree_mat: None, mark_far: None, figur_far: None, figur_body: None, tree_far: None, moln_mat: None, ljus_mat: None, varning_mat: None, hall_air: None, is_mat: None, gras_mesh: None, kvalitet: 1, reduced_motion: false, herds: Default::default(), streets_folk: Default::default(), neighbours: Default::default(), review: None, sjal: 0, calling: -1, craft: -1, pibble_steg: None, rackvidd: 1700.0,
            grupper: HashMap::new(), obj_mesh: HashMap::new(), visade: HashMap::new(), moln: Moln::default(), partiklar: None, lampor: vec![], room: (0, u8::MAX, None), varning: None, faltyta: None, isyta: None, falt_sum: 0, rainfall: 0., cover: Default::default(), rumsrot: None, rumsmall: -1, vaggar: vec![], statiska: vec![],
            ack: 0.0, forra: START, nu: START, mjukfel: Vec3::ZERO, jag: Default::default(), sista_yaw: 0.0, hander: VarArray::new(), mer_json: GString::new(), varld_json: GString::new(), mer_ny: false, varld_ny: false, varld_forra: None, hjarna: None, tid: 0.0, dark: false, steg_ljud: 0.0, antal_figurer: 0, sista_ind: Default::default(), tapped: 0, forra_lage: Lage::Mark }
    }
    fn ready(&mut self) {
        let mut rot = self.base().clone().upcast::<Node3D>();
        for _ in 0..8 { let mut l = OmniLight3D::new_alloc(); l.set_visible(false); rot.add_child(&l); self.lampor.push(l); }
        let ny = |mat: &Option<Gd<Material>>, rot: &mut Gd<Node3D>| { let mut m = MeshInstance3D::new_alloc(); if let Some(x) = mat { m.set_material_override(x); } m.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); rot.add_child(&m); m };
        self.varning = Some(ny(&self.varning_mat, &mut rot)); self.faltyta = Some(ny(&self.varning_mat, &mut rot)); self.isyta = Some(ny(&self.is_mat, &mut rot));
        let kvad = rita::yta(&[vec3(-1.0, -1.0, 0.0), vec3(-1.0, 1.0, 0.0), vec3(1.0, 1.0, 0.0), vec3(1.0, -1.0, 0.0)], None, &[[1.0; 4]; 4], Some(&[0, 1, 2, 0, 2, 3]));
        if let (Some(a), Some(b)) = (self.moln_mat.clone(), self.ljus_mat.clone()) { self.partiklar = Some((Grupp::ny(&mut rot, &kvad, &a, false), Grupp::ny(&mut rot, &kvad, &b, false))); }
    }
}
#[godot_api]
impl Varldsvy {
    #[func]
    fn anslut(&mut self, adress: GString, namn: GString, nyckel: GString, origin: i32, local_rate: f64) -> bool {
        let Ok(mut s) = Session::with_origin(&adress.to_string(), &namn.to_string(), &nyckel.to_string(), self.varld.clone(), origin.clamp(0,4) as u8) else { return false };
        // A local time-scaled host advances the same fixed movement ticks
        // as prediction. Otherwise the clock snaps on every sync and a
        // steady sprint measures as alternating long and short strides.
        if local_rate.is_finite() && local_rate > 0. {
            s.tempo = local_rate;
        }
        // Never show an earlier refusal or a different traveller's last step.
        self.hander = VarArray::new();
        self.varld.reset_cuts();
        self.varld.gap_oppet.set(false);
        self.visade.clear();
        self.varld_forra = None;
        self.jag = Default::default();
        self.ack = 0.0;
        self.mjukfel = Vec3::ZERO;
        self.forra = START;
        self.nu = START;
        self.tapped = 0;
        self.s = Some(s);
        true
    }
    #[func] fn importera(&mut self, data: PackedByteArray) { if let Some(s) = &mut self.s { s.importera(data.to_vec()); } }
    #[func] fn koppla_fran(&mut self) {
        self.varld.reset_cuts();
        self.s = None; self.rensa_rum(); self.visade.clear(); self.pibble_steg = None; self.moln = Moln::default();
        for g in self.grupper.values_mut() { g.skicka(); }
    }
    /// 0 av, 1 loggar in, 2 kopplar, 3 inne, 4 nekad
    #[func] fn fas(&self) -> i32 { self.s.as_ref().map_or(0, |s| match s.fas { Fas::Loggar => 1, Fas::Kopplar => 2, Fas::Inne => 3, Fas::Nekad => 4 }) }
    #[func] fn nekad(&self) -> GString { self.s.as_ref().map_or(GString::new(), |s| GString::from(s.nekad.as_str())) }
    #[func] fn daligt_nat(&mut self, ms: i32, forlust: f32) { if let Some(s) = &mut self.s { s.daligt_nat(ms as u64, forlust); } }
    #[func] fn tid(&self) -> f64 { self.s.as_ref().map_or(0.0, |s| s.tid()) }
    /// The day fraction, from the head script. The session is lent out while a
    /// frame is drawn, so the lamps cannot ask it for the time.
    #[func] fn day_clock(&mut self, day: f64) { self.dark = towns::people::dark((day - 0.36) * karna::varld::towns::people::DAY); }
    #[func] fn andning(&self) -> f32 { karna::varld::andning(self.tid()) }
    #[func] fn vindvarsel(&self) -> f32 { karna::varld::vindvarsel(self.tid()) }
    #[func] fn natlage(&self) -> VarDictionary { self.s.as_ref().map_or(VarDictionary::new(), |s| vdict! { "rtt" => s.rtt(), "tyst" => s.tyst_ms() as i64, "synliga" => s.andra.len() as i64, "ritade" => self.antal_figurer, "byten" => s.byten as i64,
        "terrain_tiles" => self.brickor.len() as i64, "collision_chunks" => self.varld.antal_bitar() as i64,
        "tile_jobs" => self.fabrik.as_ref().map_or(0, |f| f.vantar) as i64, "missing_at" => self.behind[0], "coarse_at" => self.behind[1] }) }

    /// One frame: read the network, count forward in fixed steps, draw.
    #[func] fn bild(&mut self, dt: f32, dir: Vector2, yaw: f32, pitch: f32, knappar: i32, kamera: Vector3) {
        self.tid += dt;
        let Some(mut s) = self.s.take() else {
            let p = g3(kamera);
            self.landskap(p, self.rumsmall >= 0, &Default::default());
            self.skyline(p, self.rumsmall >= 0);
            let mut lights = vec![];
            streets::spill(p, &mut lights);
            self.hearthlight(p, dt, &mut lights);
            if self.rumsmall >= 0 {
                let mut fires = vec![];
                lights.clear();
                hall_lights(&karna::instans::Instans::ny(self.rumsmall as usize), p, &mut fires, &mut lights);
                self.flames(&fires, p, dt, &mut lights);
            }
            self.near_lights(&mut lights, self.rumsmall >= 0);
            self.wildlife(self.tid as f64, p, None, dt);
            if let Some((key, at, yaw)) = self.review {
                let f = farg(FOLKFARG[0]);
                self.grupp(key).lagg(at, yaw, 1., [f[0], f[1], f[2], 0.4], [0.; 4]);
            }
            // A hall on show keeps the figures gallerirum placed in it.
            if self.rumsmall < 0 { for g in self.grupper.values_mut() { g.skicka(); } }
            self.partikelsteg(dt);
            return
        };
        s.show_calling(self.calling);
        s.las();
        let held = Indata { dir: vec2(dir.x, dir.y), yaw, pitch, knappar: knappar as u16 }.tvatta();
        self.sista_ind = held;
        // A tap between two steps waits here for the next one.
        self.tapped |= held.knappar;
        let mut ind = Indata { knappar: self.tapped, ..held };
        self.ack += dt * s.tempo as f32;
        let mut n = 0;
        while self.ack >= karna::DT { self.ack -= karna::DT; n += 1; if n > 12 { self.ack = 0.0; break; } s.steg(ind); (ind, self.tapped) = (held, 0); let j = s.forutsag(); self.forra = self.nu; self.nu = j.kropp.pos; self.jag = j; if self.forra.distance(self.nu) > 6.0 { self.forra = self.nu; } }
        let ut: Vec<TillKlient> = s.ut.drain(..).collect();
        for m in ut { self.meddelande(&s, m); }
        if self.varld_forra.as_ref() != Some(&s.vmer) { self.varld_forra = Some(s.vmer.clone()); self.varld_json = GString::from(serde_json::to_string(&s.vmer).unwrap_or_default().as_str()); self.varld_ny = true; }
        let i_rum = matches!(s.rum, Rum::Instans(_));
        let p = self.min_pos();
        self.landskap(if s.har { p } else { g3(kamera) }, i_rum, &s.borta);
        self.skyline(g3(kamera), i_rum);
        self.rum(&s);
        self.figurer(&s, dt, g3(kamera));
        self.falten(&s);
        self.omgivning(&s, p, g3(kamera), dt);
        self.partikelsteg(dt);
        self.s = Some(s);
    }
    #[func] fn pos(&self) -> Vector3 { v3(self.min_pos()) }
    #[func] fn jag(&self) -> VarDictionary {
        let j = &self.jag;
        let mangd: VarArray = j.kit.mangd.iter().map(|&m| (m as i32).to_variant()).collect();
        vdict! { "pos" => self.pos(), "yaw" => j.kropp.yaw, "fart" => v3(j.kropp.vel), "lage" => j.kropp.lage as i32, "hp" => j.hp, "maxhp" => j.maxhp, "ork" => j.kropp.ork, "maxork" => j.maxork, "trott" => j.kropp.trott > 0.0, "verktyg" => j.kit.valt as i32, "mangd" => &mangd, "vila" => j.kit.vila, "kapacitet" => j.kit.kapacitet as i32, "matt" => j.matt, "ater" => j.ater, "strid" => j.strid, "nere" => j.nere, "tamjer" => j.tamjer, "fast" => j.fast != 0, "tryck" => j.tryck, "rider" => j.rider.map_or(-1, |r| r as i32), "saddle_height" => j.rider.and_then(|r| r.def().rid).map_or(0., |r| r.sits), "st" => j.st.flaggor() as i32, "id" => self.s.as_ref().map_or(0, |s| s.id) as i64, "mall" => self.s.as_ref().and_then(|s| s.mall).map_or(-1, |m| m as i32) }
    }
    #[func] fn mer(&mut self) -> GString { self.mer_ny = false; self.mer_json.clone() }
    #[func] fn ny_mer(&self) -> bool { self.mer_ny }
    #[func] fn varlden(&mut self) -> GString { self.varld_ny = false; self.varld_json.clone() }
    #[func] fn ny_varld(&self) -> bool { self.varld_ny }
    #[func] fn handelser(&mut self) -> VarArray { std::mem::take(&mut self.hander) }
    /// Read only while the pool is in view. Everyone sees the shoal split
    /// when a swimmer enters or a cold patch reaches the orange line.
    #[func] fn shoal_disturbed(&self) -> bool {
        let Some(s) = &self.s else { return false };
        if s.mall.is_some() { return false; }
        let c = inkwell::shoal();
        let k = &self.jag.kropp;
        if k.lage == Lage::Sim && k.pos.distance_squared(c) < 36. { return true; }
        if s.andra.values().any(|g| g.ser.sort == Sort::Spelare && g.r.hp > 0.
            && g.r.lage() == Lage::Sim && g.r.pos.distance_squared(c) < 36.) { return true; }
        let (x, z) = ((c.x / RUTA).floor() as i32, (c.z / RUTA).floor() as i32);
        (x-2..=x+2).any(|i| (z-2..=z+2).any(|j| s.falt.get(&(i, j)) == Some(&Falt::Is)))
    }
    /// The same two-metre cells as boot contact and the visible ice skin.
    #[func] fn river_ice(&self, p: Vector3) -> bool {
        let Some(s) = &self.s else { return false };
        if !matches!(s.rum, Rum::Varld) || ar_under(self.nu.y)
            || karna::kropp::ground::sky_field(self.nu) { return false; }
        let cell = ((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32);
        s.falt.get(&cell) == Some(&Falt::Is)
    }
    #[func] fn river_signs(&self) -> Vector4 {
        let Some(s) = &self.s else {return Vector4::ZERO};
        if !matches!(s.rum,Rum::Varld) {return Vector4::ZERO;}
        let Some((at,kind))=surface::river_signs(self.nu) else {return Vector4::ZERO};
        let cell=((at.x/RUTA).floor() as i32,(at.z/RUTA).floor() as i32);
        if matches!(s.falt.get(&cell),Some(Falt::Is|Falt::Kol)){return Vector4::ZERO;}
        Vector4::new(at.x,at.y,at.z,kind as f32)
    }
    #[func] fn picnic_spots(&self) -> VarArray {
        [117, 133].into_iter().map(|i| v3(karna::uppdrag::oplats(i)).to_variant()).collect()
    }
    /// Chimney tops in the towns around a point. w is 1 above a smith's forge.
    #[func] fn town_smoke(&self, p: Vector3) -> PackedVector4Array {
        streets::smoke(vec3(p.x, p.y, p.z), 130.).into_iter().map(|(q, forge)| Vector4::new(q.x, q.y, q.z, f32::from(forge))).collect()
    }
    #[func] fn village_flows(&self, i: i32) -> VarArray { streets::village::flows(i.max(0) as usize) }
    #[func] fn worksites(&self) -> VarArray {
        karna::uppdrag::worksites().iter().map(|row| {
            varray![v3(row[0]), v3(row[1]), v3(row[2])].to_variant()
        }).collect()
    }
    #[func] fn worksite_done(&self, i: i32) -> bool {
        (0..4).contains(&i) && self.s.as_ref().is_some_and(|s|
            s.journal.minnen.contains(&karna::uppdrag::Spar::Worksite(i as u8)))
    }
    #[func] fn rescue_mask(&self) -> i32 {
        self.s.as_ref().map_or(0, |s| i32::from(rescue::mask(&s.journal)))
    }
    #[func] fn field_notes(&self) -> GString {
        self.s.as_ref().map_or_else(||GString::from("[]"), |s| GString::from(arbete::notes(s).as_str()))
    }
    #[func] fn arbeten(&self) -> GString {
        self.s.as_ref().map_or_else(||GString::from("[]"), |s| GString::from(arbete::lista(s).as_str()))
    }
    /// Send an intent in the same JSON format as the protocol.
    #[func] fn kmd(&mut self, j: GString) -> bool { let Ok(v) = serde_json::from_str::<serde_json::Value>(&j.to_string()) else { return false }; match serde_json::from_value::<Kmd>(json_heltal(v)) { Ok(k) => { if let Some(s) = &mut self.s { s.kmd(k); } true } Err(e) => { godot_error!("unrecognised command {j}: {e}"); false } } }

    #[func] fn kamera_fri(&self, fran: Vector3, till: Vector3) -> f32 {
        let Some(s) = &self.s else { return 1.0 }; let (a, b) = (g3(fran), g3(till));
        let f = |_: i32, _: i32| None; let bo = |id: u32| s.borta.contains(&id); let o = s.omgivning(&[], &f, &bo); let mut h = vec![];
        let n = (a.distance(b) / 0.35).ceil().max(1.0) as i32;
        for i in 1..=n { let t = i as f32 / n as f32; let p = a.lerp(b, t); let hinder = { o.hinder(p, 0.25, &mut h); h.iter().any(|h| p.y > h.y0 && p.y < h.y1 && (h.r > 0.26 || h.hx > 0.0)) }; if p.y < o.mark(p) + 0.25 || hinder { return ((i as f32 - 1.5) / n as f32).max(0.08); } }
        1.0
    }
    /// Metres of water over a point, or 0 in the open. The camera dips under a swimmer.
    #[func] fn submerged(&self, p: Vector3) -> f32 {
        let Some(s) = self.s.as_ref().filter(|s| s.har) else { return 0. };
        let (bo, f) = (|id: u32| s.borta.contains(&id), |_: i32, _: i32| None);
        let o = s.omgivning(&[], &f, &bo);
        (o.vatten(g3(p)) - p.y).max(0.)
    }
    #[func] fn foundry_spill(&self) -> PackedVector2Array {
        PackedVector2Array::from(&foundry::SPILL.map(|p| Vector2::new(p.x,p.y))[..])
    }
    #[func] fn foundry_lane(&self) -> PackedVector2Array {
        PackedVector2Array::from(&foundry::LANE[1..].iter().map(|p| Vector2::new(p.x,p.y)).collect::<Vec<_>>()[..])
    }
    #[func] fn ward_door_open(&self, id: i64) -> bool {
        self.s.as_ref().is_some_and(|s| s.borta.contains(&(id as u32)))
    }
    #[func] fn town_tour(&self) -> VarArray { streets::tour() }
    #[func] fn town_visits(&self, layer:i32) -> VarArray { streets::visits(layer) }
    #[func] fn town_step(&self, from:Vector3, to:Vector3) -> Vector3 {
        let p=g3(from)-Vec3::Y*1.65;
        let mut next=g3(to)-Vec3::Y*1.65;
        let mut nearby=vec![];
        towns::obstacles(next,0.22,&mut nearby);
        for block in &nearby {
            if block.y1 <= p.y+0.5 && block.avst(next.x,next.z).0<=0. {
                next.y=next.y.max(block.y1);
            }
        }
        if nearby.iter().any(|h|h.y1>next.y+0.5 && h.y0<next.y+1.75) {return from;}
        v3(next+Vec3::Y*1.65)
    }
    #[func] fn survey_floor(&self, x: f32, z: f32) -> f32 {
        let deck = expanse::landings::gangway();
        if deck.avst(x,z).0 <= 0. { deck.y1 } else { surface_floor(x,z) }
    }
    #[func] fn cave_floor(&self, x: f32, z: f32) -> f32 { self.varld.hojd(x, z, true) }
    #[func] fn hojd(&self, x: f32, z: f32) -> f32 { karna::varld::hojd(x, z) }
    /// The id of the material, or -1 when no source can be reached in this direction.
    #[func] fn material_nu(&self) -> i32 {
        let Some(s) = &self.s else { return -1 };
        let f = |x: i32, z: i32| s.falt.get(&(x, z)).copied();
        let b = |id: u32| s.borta.contains(&id);
        let e = s.hinder();
        let o = s.omgivning(&e, &f, &b);
        let bas = karna::verktyg::kroppsbas(self.jag.kropp.pos, self.jag.rider);
        karna::strid::hamta_material(&o, bas, self.sista_ind.sikte()).map_or(-1, |(el, _)| el as i32)
    }
    /// What E does right now: [key, name, kind]
    /// The nearest thing in the world that gives `sak`, or the nearest forge for `sak` = -1. Used by the playthrough.
    #[func] fn narmast(&self, sak: i32) -> Vector3 {
        let p = self.jag.kropp.pos; let mut b: Option<Vec3> = None;
        let borta = self.s.as_ref().map(|s| &s.borta);
        self.varld.objekt_nara(p, 140.0, |o| { let ratt = if sak < 0 { o.sort == Objekt::Smedja } else { o.ger().is_some_and(|g| g.0 as i32 == sak) }; if ratt && o.pos.distance_squared(p) <= 140. * 140. && !borta.is_some_and(|x| x.contains(&o.id)) && b.is_none_or(|q| q.distance(p) > o.pos.distance(p)) { b = Some(o.pos); } });
        if sak == karna::data::Sak::Tra.0 as i32 {
            self.varld.plants_near(p, 140., |tree| {
                let d = tree.pos.distance_squared(p);
                if d <= 140. * 140. && tree.yield_item().is_some() && !self.varld.cut_down(tree.key())
                    && b.is_none_or(|q| q.distance_squared(p) > d) { b = Some(tree.pos); }
            });
        }
        b.map_or(Vector3::ZERO, |b| Vector3::new(b.x, b.y, b.z))
    }
    #[func] fn gard(&self) -> VarArray {
        karna::gard::PLATS.iter().map(|&(art,x,z,a,s)| varray![art,x,z,a,s].to_variant()).collect()
    }
    /// Kite's End: each paved walk as points on the ground, and its width in slabs.
    #[func] fn garden_paths(&self) -> VarArray {
        karna::gard::paths().iter().map(|(row, width)| {
            let row: PackedVector3Array = row.iter().map(|p| Vector3::new(p.x, karna::back::floor(p.x, p.y), p.y)).collect();
            varray![&row, *width].to_variant()
        }).collect()
    }
    #[func] fn garden_floor(&self, x: f32, z: f32) -> f32 { karna::back::floor(x, z) }
    #[func] fn stationer(&self) -> VarArray {
        hissar().into_iter().flat_map(|(a,b,_)| [v3(a).to_variant(),v3(b).to_variant()])
            .chain(regional_lifts().iter().chain(outer_lifts()).flat_map(|lift| [v3(lift.top).to_variant(),v3(lift.bottom).to_variant()])).collect()
    }
    /// Unmarked galleries are built from the same slabs used by the movement solver.
    #[func] fn mine_cuts(&self) -> VarArray {
        passages::cuts().iter().enumerate().flat_map(|(i,c)| {
            [&c.surface,&c.lower].into_iter().map(move |line| {
                let below = ar_under(line[0].y);
                let route: VarArray = line.iter().map(|p| v3(*p).to_variant()).collect();
                let stone: VarArray = c.rock.iter().filter(|h| ar_under(h.y0) == below).map(|h| {
                    let centre = Vector3::new(h.x, (h.y0+h.y1)*0.5, h.z);
                    let size = Vector3::new(h.hx*2., h.y1-h.y0, h.hz*2.);
                    varray![centre, size].to_variant()
                }).collect();
                varray![i as i32, &route, &stone].to_variant()
            })
        }).collect()
    }
    #[func] fn vind_vid(&self, p: Vector3) -> Vector2 {
        let v = vind(g3(p), self.tid()); Vector2::new(v.x,v.y)
    }
    #[func] fn backen(&self) -> VarDictionary {
        let Some(b) = self.s.as_ref().and_then(|s| s.back.as_ref()) else {return VarDictionary::new()};
        let stenar: VarArray = b.stenar.iter().map(|&p| v3(p).to_variant()).collect();
        vdict!{"stenar"=>&stenar,"vinkel"=>b.vinkel,"slag"=>b.slag as i64,"tid_slag"=>b.tid_slag,"styrka"=>b.styrka,"vikt"=>b.vikt.is_some()}
    }
    #[func]
    fn order_nu(&self) -> GString {
        let Some(s) = &self.s else { return GString::new() };
        let Some(m) = s.mote.filter(|m| !m.klar) else { return GString::new() };
        if !s.andra.values().any(|g| g.ser.sort == Sort::Foljare && g.r.hp > 0.0) {
            return GString::new();
        }
        GString::from(match m.utpekad(self.jag.kropp.pos, self.sista_ind.yaw) {
            Some(k) if m.hand[k] == 0 => "hall",
            Some(k) if m.hand[k] >> 62 == 1 => "slapp",
            _ => "fanga",
        })
    }
    #[func] fn anvand_nu(&self) -> VarArray {
        let Some(s) = &self.s else { return VarArray::new() };
        // The server dismounts before considering a door, person or entrance.
        if self.jag.rider.is_some() { return varray!["kliv_av", "", -1]; }
        let p = self.jag.kropp.pos; let mut b: Option<(f32, String, String, i32)> = None;
        let mut prova = |d: f32, k: &str, n: String, x: i32| {
            if b.as_ref().is_none_or(|b| match (k == "hjalp_upp", b.1 == "hjalp_upp") {
                (true, false) => true,
                (false, true) => false,
                _ => d < b.0,
            }) {
                b = Some((d, k.into(), n, x));
            }
        };
        for g in s.andra.values() { let d = g.r.pos.distance(p) - g.ser.sort.def().r; let n = || if g.ser.namn.is_empty() { String::new() } else { g.ser.namn.clone() }; let so = g.ser.sort; if g.r.hp <= 0.0 && g.r.lage() != Lage::Nere { continue; }
            match so { Sort::Kista if d < 2.0 => prova(d, "oppna", n(), so as i32), Sort::Fro if d < 2.0 => prova(d, "ta_suck", n(), so as i32), Sort::Ledare | Sort::Folk if d < 2.4 => prova(d, "prata", n(), so as i32), Sort::Urandan if d < 3.6 && g.r.flaggor & flagga::STEL != 0 => prova(d, "klattra_upp", n(), so as i32), Sort::Spelare | Sort::Foljare if d < 2.4 && g.r.lage() == Lage::Nere => prova(d, "hjalp_upp", n(), so as i32), q if d < 2.6 && q.def().rid.is_some() && !matches!(q, Sort::Urandan) => prova(d, "rid", n(), so as i32), _ => {} } }
        if s.mall.is_none() && self.jag.fast==0 {
            if self.jag.kropp.lage == Lage::Mark {
                if let Some(lot)=wards::door_at(p) {
                    if !s.borta.contains(&lot.id) {return varray!["ward_open",lot.name(),-1];}
                } else if let Some(lot)=wards::counter(p) {
                    if let Some((code,cost,count,item))=lot.trade() {
                        let price=format!("{} {} for 1 {}",count,cost.namn()[0],item.namn()[0]);
                        return varray!["ward_trade",price.as_str(),code as i32];
                    }
                    match lot.kind {
                        2 => return varray!["ward_forge",lot.name(),-1],
                        3 => return varray!["ward_rest",lot.name(),-1],
                        5|6 => return varray!["ward_cook",lot.name(),-1],
                        _ => {}
                    }
                }
                if self.jag.hp > 0. && self.jag.nere <= 0. && !self.jag.st.last()
                    && b.as_ref().is_none_or(|b| b.1 != "hjalp_upp")
                    && let Some(site) = rescue::readable(p, |a, b| {
                        s.omgivning(&[], &|_, _| None, &|id| s.borta.contains(&id)).fri_sikt(a, b)
                    }) {
                    return varray!["read_signal", site.name, -1];
                }
            }
            if let Some((key,mal))=hiss(p) {
                let key=if ar_under(mal.y) && !s.mer.valt {"g_valj_folk"}
                    else if let Some((i,_))=passages::crossing(p) {
                        let sealed = s.vmer.released & (1<<i)==0;
                        if ar_under(mal.y) && !s.vmer.gap {"g_four_leaves"}
                        else if ar_under(mal.y) && sealed {"g_latched"}
                        else if !ar_under(mal.y) && s.vmer.gap && s.mer.valt && sealed {"g_pull_catch"}
                        else {key}
                    } else {key};
                return varray![key,"",-1];
            }
            if let Some(key)=s.back.as_ref().and_then(|q|q.val(s.id,p)) {return varray![key,"",-1];}
            if b.is_none() && !s.mer.valt && vid_avfard(p) && self.ingang(p).is_none() {
                return varray!["g_valj_folk","",-1];
            }
        }
        if b.as_ref().is_none_or(|b| b.1 != "hjalp_upp") {
            if let Some(k) = s.mote.and_then(|m| m.val(s.id, p)) {
                return varray![k, "", -1];
            }
        }
        if b.is_none() { if let Some(m) = self.ingang(p) { return varray!["ga_in", MALLAR[m].namn[0], m as i32]; } if matches!(s.rum, Rum::Instans(_)) { return VarArray::new(); } }
        if b.is_none() && let Some(near) = self.neighbours.close() {
            return varray![if self.neighbours.counter { "counter" } else { "greet" }, near.person.given, -1];
        }
        if b.is_none() && self.at_stage().is_some() { return varray!["ferry", "", -1]; }
        b.map_or(VarArray::new(), |b| varray![b.1.as_str(), b.2.as_str(), b.3])
    }
    /// The timetable on the stage underfoot: port and seconds, soonest first.
    #[func] fn ferry_hours(&self) -> VarArray {
        use karna::varld::{YTTRE, ferry};
        let (Some(s), Some(port)) = (&self.s, self.at_stage()) else { return VarArray::new() };
        let n = YTTRE.len();
        let mut rows = [(port, (port + 1) % n), ((port + n - 1) % n, (port + n - 1) % n)].map(|(line, to)| (YTTRE[to].ort, ferry::wait(line, port, s.tid())));
        rows.sort_by(|a, b| a.1.total_cmp(&b.1));
        rows.iter().map(|(to, wait)| varray![*to, *wait as i64].to_variant()).collect()
    }
    /// Where a port's stage leaves the quay, its outer end and its direction.
    #[func] fn ferry_stage(&self, port: i64) -> PackedVector2Array {
        let (a, b, d) = karna::varld::ferry::stage(port.rem_euclid(12) as usize);
        [a, b, d].iter().map(|q| Vector2::new(q.x, q.y)).collect()
    }
    /// Place of one raft, the port it lies at or -1, and for how long.
    #[func] fn ferry_raft(&self, line: i64) -> VarArray {
        let r = karna::varld::ferry::raft(line.rem_euclid(12) as usize, self.s.as_ref().map_or(0., |s| s.tid()));
        varray![v3(r.pos), r.moored.map_or(-1, |m| m.0 as i64), r.moored.map_or(0., |m| m.1)]
    }
    /// What the resident within reach could tell a traveller. Names and
    /// numbers only: the words are in `text.gd`.
    #[func] fn overheard(&self) -> VarArray { self.neighbours.overheard() }
    #[func] fn greet(&mut self) -> VarDictionary {
        let Some(t) = self.s.as_ref().map(|s| s.tid()) else { return VarDictionary::new() };
        self.neighbours.greet(t)
    }
    /// The same words about one resident, wherever they are in the district.
    #[func] fn resident(&mut self, id: i64) -> VarDictionary {
        let Some(t) = self.s.as_ref().map(|s| s.tid()) else { return VarDictionary::new() };
        self.neighbours.about(id as u64, t)
    }
    fn ingang(&self, p: Vec3) -> Option<usize> { let s = self.s.as_ref()?; if s.mall.is_some() { return None; } let q = vec2(p.x, p.z); if ar_under(p.y) { let m = REGION[2].mitt; return (q.distance(m - m.normalize() * 30.0) < 10.0).then_some(URANDAN); } if p.y > hojd(p.x, p.z) + 4.0 { return None; } (0..4).find(|&i| q.distance(dungeon(i)) < 6.0).or_else(|| (0..4).find(|&i| q.distance(REGION[i].mitt - REGION[i].mitt.normalize() * 9.0) < 6.0).map(|i| i + 4)) }
    #[func] fn skyltar(&self, kam: Vector3, max: i32) -> VarArray {
        let Some(s) = &self.s else { return VarArray::new() }; let k = g3(kam); let mut v: Vec<(f32, u64)> = s.andra.iter().filter(|(_, g)| g.r.hp > 0.0 && (!g.ser.namn.is_empty() || g.ser.fientlig || g.r.hp < 1.0) && !g.ser.sort.knut() && !matches!(g.ser.sort, Sort::Dorr | Sort::Kista | Sort::Fro)).map(|(i, g)| (g.r.pos.distance(k) - if g.ser.sort.boss() { 100.0 } else { 0.0 }, *i)).filter(|x| x.0 < 42.0).collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0)); v.truncate(max as usize);
        v.into_iter().filter_map(|(_, i)| { let g = &s.andra[&i]; let p = self.visade.get(&i)?.pos; Some(vdict! { "id" => i as i64, "namn" => g.ser.namn.as_str(), "klan" => g.ser.klan.as_str(), "sort" => g.ser.sort as i32, "hp" => g.r.hp, "fiende" => g.ser.fientlig, "markt" => g.ser.markt, "grupp" => g.ser.grupp != 0 && g.ser.grupp == s.mer.gruppid, "folk" => match g.ser.lag { Lag::Folk(f) => f as i32, _ => -1 }, "boss" => g.ser.sort.boss() || named_foe(&g.ser), "sparr" => g.r.sparr().map_or(-1, |s| s as i32), "pa_kna" => g.r.flaggor & flagga::STEL != 0, "pos" => v3(p + Vec3::Y * (g.ser.sort.def().h + if g.ser.rider.is_some() { 1.6 } else { 0.35 })) }.to_variant()) }).collect()
    }
    #[func] fn narliggande(&self) -> VarArray { let Some(s) = &self.s else { return VarArray::new() }; let p = self.jag.kropp.pos; let mut v: Vec<_> = s.andra.values().filter(|g| g.ser.sort == Sort::Spelare).map(|g| (g.r.pos.distance(p), g.ser.namn.as_str())).collect(); v.sort_by(|a, b| a.0.total_cmp(&b.0)); v.truncate(12); v.into_iter().map(|x| x.1.to_variant()).collect() }
    #[func] fn survey_relief(&self, n: i32) -> Option<Gd<Image>> { kartblad(n, terrang::world_relief) }
    #[func] fn sky_floor(&self, x: f32, z: f32) -> f32 { o_yta(x,z).unwrap_or(0.) }
    #[func] fn kartbild(&self, n: i32) -> Option<Gd<Image>> { kartblad(n, terrang::karta) }
    #[func] fn kustbild(&self, n: i32) -> Option<Gd<Image>> { kartblad(n, terrang::ytterkarta) }
    #[func] fn djupbild(&self, n: i32) -> Option<Gd<Image>> { kartblad(n, djupkarta) }
    /// All the content the menus need, from the same tables as the rules.
    #[func] fn tabeller() -> VarDictionary {
        let namn = |n: [String; 2]| varray![n[0].as_str(), n[1].as_str()]; let st = |n: [&str; 2]| varray![n[0], n[1]];
        let mut saker = VarDictionary::new(); for i in (0..Sak::GRUND).chain(100..124) { let s = Sak(i); saker.set(&(i as i32).to_variant(), &vdict! { "namn" => &namn(s.namn()), "mat" => s.mat(), "utr" => &s.utr().map_or(VarArray::new(), |u| varray![u.0 as i32, u.1 as i32, u.2 as i32]) }.to_variant()); }
        let recept: VarArray = karna::data::recept().iter().map(|(s, k)| vdict! { "sak" => s.0 as i32, "kostar" => &k.iter().map(|c| varray![c.0.0 as i32, c.1 as i32].to_variant()).collect::<VarArray>() }.to_variant()).collect();
        vdict! { "atlas" => &kartografi(), "saker" => &saker, "recept" => &recept, "sorter" => &(0..Sort::ANTAL).map(|i| st(Sort::fran(i as u8).def().namn).to_variant()).collect::<VarArray>(), "regioner" => &REGION.iter().map(|r| vdict! { "namn" => &st(r.namn), "folk" => &st(r.folk), "mitt" => Vector2::new(r.mitt.x, r.mitt.y) }.to_variant()).collect::<VarArray>(), "mallar" => &MALLAR.iter().map(|m| vdict! { "namn" => &st(m.namn), "max" => m.grupp.1 as i32 }.to_variant()).collect::<VarArray>(), "byar" => &(0..4).map(|i| Vector2::new(by(i).x, by(i).y).to_variant()).collect::<VarArray>(), "dungeons" => &(0..4).map(|i| Vector2::new(dungeon(i).x, dungeon(i).y).to_variant()).collect::<VarArray>(), "vindpelare" => &(0..VINDPELARE).map(|i| Vector2::new(vindpelare(i).x, vindpelare(i).y).to_variant()).collect::<VarArray>(), "la" => Vector2::new(LA.x, LA.y), "inriktning" => &karna::data::INRIKTNING.iter().map(|n| st(*n).to_variant()).collect::<VarArray>() }
    }
    /// Autopilot: the same brain as the robots. The test feeds the answer in as ordinary key presses.
    #[func] fn auto(&mut self, mal: GString, plats: Vector3, dt: f32) -> VarDictionary {
        let Some(s) = &self.s else { return VarDictionary::new() }; let h = self.hjarna.get_or_insert_with(|| Hjarna::ny(1, 77));
        h.mal = match mal.to_string().as_str() { "ga" => Mal::Ga(g3(plats)), "rensa" => Mal::Rensa, "hall" => Mal::Hall(g3(plats), 10.0), _ => Mal::Vila };
        let i = s.tank(h, dt); vdict! { "dir" => Vector2::new(i.dir.x, i.dir.y), "yaw" => i.yaw, "pitch" => i.pitch, "knappar" => i.knappar as i32 }
    }
    #[func] fn zon(&self) -> i32 { let i = self.s.as_ref().is_some_and(|s| s.mall.is_some()); karna::strid::zon(i as u32, self.jag.kropp.pos) as i32 }
    #[func] fn region(&self) -> i32 { let p = self.jag.kropp.pos; region_vid(vec2(p.x, p.z)).map_or(-1, |r| r as i32) }
    /// The same traveller in the name choice and in the world you play.
    #[func] fn provfigur(&self) -> Gd<ArrayMesh> { rita::nat(&kit::nat(kit::traveller_key(self.calling, self.craft)).unwrap()) }
    /// All figures lined up, for review.
    #[func] fn galleri(&mut self, p: Vector3) {
        if self.s.is_some() { return; }
        self.rensa_rum();
        let p = g3(p); let f = farg(FOLKFARG[0]);
        let mut x = 0.0;
        for d in 0..5u32 { for n in 0..3 { if d == 0 && n > 0 { continue; } let q = p + vec3(x, 0.0, 0.0); let c = farg(FOLKFARG[((d + n) % 4) as usize]); let c = [c[0], c[1], c[2], hash(d as i32, n as i32 + 3)]; self.grupp(d * 3 + n).lagg(q, 0.0, 1.0, c, [0.0, 0.0, 0.0, 0.0]); self.grupp(100 + d * 3 + n).lagg(q, 0.0, 1.0, c, [0.0, 0.0, 0.0, 0.0]); x += 1.4; } }
        for (i,key) in [405,400,401,402,404,kit::PIBBLE].iter().enumerate() {
            self.grupp(*key).lagg(p + vec3(1.35 * i as f32, 0., 4.), 0., 1., [1.;4], [0.;4]);
        }
        // Poser
        for i in 0..18 { let q = p + vec3(i as f32 * 1.7, 0.0, -5.0); let c = [f[0], f[1], f[2], hash(i, 8)]; let (pose, fl, gang) = if i < 9 { (i as f32, 0.0, if i == 0 { 1.0 } else { 0.6 }) } else { (0.45, 64.0 * (i - 8) as f32, 0.0) }; let e = [1.0, gang, pose, fl]; self.grupp(3).lagg(q, 0.6, 1.0, c, e); if !matches!(i, 2..=4 | 17) { self.grupp(103).lagg(q, 0.6, 1.0, c, e); } if i == 2 { self.grupp(200).lagg(q, 0.6, 1.0, c, e); } }
        let mut x = 0.0; let mut z = -14.0;
        for i in 5..Sort::ANTAL { let s = Sort::fran(i as u8); let r = s.def().r.max(1.2); if x + r > 46.0 { x = 0.0; z -= 16.0; } x += r + 0.8; self.grupp(300 + i as u32).lagg(p + vec3(x, 0.0, z), 0.4, 1.0, [f[0], f[1], f[2], 0.5], [1.0, 0.5, 0.0, 0.0]); x += r + 0.8; }
        for g in self.grupper.values_mut() { g.skicka(); }
    }
    /// One server creature on the spot, for visual review without a session.
    #[func] fn review_kind(&mut self, kind: i32, p: Vector3, yaw: f32) {
        if self.s.is_some() { return; }
        self.rensa_rum();
        self.review = Some((300 + kind as u32, g3(p), yaw));
    }
    /// A plate of every wild species for docs and visual review.
    #[func] fn wild_gallery(&mut self, p: Vector3, only: i32, phase: f32, pose: f32) {
        if self.s.is_some() { return; }
        self.rensa_rum();
        for (i, w) in fauna::Wild::ALL.iter().enumerate() {
            if only >= 0 && only as usize != i { continue; }
            let q = g3(p) + if only >= 0 { Vec3::ZERO } else { vec3((i % 8) as f32 * 3., 0., -((i / 8) as f32) * 4.) };
            self.grupp(w.key(true)).lagg(q, 0.55, 1., [1., 1., 1., 0.4], [phase, if phase > 0. { 0.9 } else { 0. }, pose, 0.]);
        }
        for g in self.grupper.values_mut() { g.skicka(); }
    }
    /// Region, body, pace and race of every baked character, in index order.
    #[func] fn resident_cast(&mut self, rows: PackedVector4Array) {
        let row = |v: &Vector4| [v.x, v.y, v.z, v.w];
        self.streets_folk.cast(rows.as_slice().iter().map(row));
        self.neighbours.cast(rows.as_slice().iter().map(row));
    }
    /// The townsfolk in view. See `residents::foot` for the rows.
    #[func] fn residents(&mut self, hour: f32, eye: Vector3, dt: f32, limit: i32, reach: f32) -> PackedFloat32Array {
        let outside = self.rumsmall < 0 && self.s.as_ref().is_none_or(|s| matches!(s.rum, Rum::Varld));
        if !outside { return PackedFloat32Array::new(); }
        let (t, me) = match self.s.as_ref() { Some(s) => (s.tid(), Some(self.min_pos())), // Photographs choose an hour. Let everybody be where that hour finds them.
            None => ((hour as f64 - 0.36 + 40.) * towns::people::DAY + self.tid as f64, None) };
        let world = self.varld.clone();
        let limit = limit.max(0) as usize;
        let mut rows = vec![];
        self.neighbours.step(&world, t, g3(eye), me, dt, limit, reach, &mut rows);
        for (name, at, loud) in std::mem::take(&mut self.neighbours.sounds) { self.sound(name, at, loud); }
        rows.extend(self.streets_folk.step(&world, t, hour, g3(eye), me, dt, limit - rows.len() / residents::ROW, reach));
        residents::foot(&rows, g3(eye), |x, z| drawn_floor(&world, g3(eye), x, z)).into_iter().collect()
    }
    /// The animals drawn last frame as `[name, position]`, nearest first.
    #[func] fn wildlife_seen(&self, eye: Vector3) -> VarArray {
        let mut seen = self.herds.seen.clone();
        seen.sort_by(|a, b| a.1.distance_squared(g3(eye)).total_cmp(&b.1.distance_squared(g3(eye))));
        seen.iter().map(|(w, p)| varray![&GString::from(format!("{w:?}").as_str()), v3(*p)].to_variant()).collect()
    }
    #[func] fn wild_names() -> PackedStringArray {
        fauna::Wild::ALL.iter().map(|w| GString::from(format!("{w:?}").as_str())).collect()
    }
    /// A still hall with its leader in place. Never use it in a game session.
    #[func] fn gallerirum(&mut self, mall: i32) {
        if self.s.is_some() { return; }
        self.rensa_rum();
        if (0..MALLAR.len() as i32).contains(&mall) {
            let i = karna::instans::Instans::ny(mall as usize);
            self.rumsgolv(&i, 0.);
            if matches!(mall, 0 | 4) { self.visa_grepp(&i); }
            for f in i.fynd().iter().filter(|f| mall != 4 && (f.leader || f.sort.boss())) {
                let (key, size) = if f.leader { (340 + mall as u32, 1.35) } else { (300 + f.sort as u32, 1.) };
                let c = farg(FOLKFARG[4]);
                self.grupp(key).lagg(f.pos, std::f32::consts::PI, size, [c[0], c[1], c[2], 0.5], [0.; 4]);
            }
        }
        for g in self.grupper.values_mut() { g.skicka(); }
    }
    /// The hall the client has built, or -1 under open sky.
    #[func] fn hall(&self) -> i32 { self.rumsmall }
    #[func] fn region_vid(&self, p: Vector3) -> i32 { if p.y > 125.0 || ar_under(p.y) { return -1; } region_vid(vec2(p.x, p.z)).map_or(-1, |r| r as i32) }
    /// Everything that stands on the ground near the eye, for skript/contact.gd.
    /// `people` are the townsfolk, whose figures live in the scene.
    #[func] fn contacts(&mut self, eye: Vector3, dt: f32, people: PackedVector3Array) -> PackedFloat32Array {
        let mut walkers: Vec<(Vec3, f32)> = people.as_slice().iter().map(|&p| (g3(p), 0.20)).collect();
        walkers.extend(self.herds.seen.iter().map(|w| (w.1, 0.20)));
        let me = self.s.as_ref().map_or(0, |s| s.id);
        walkers.extend(self.visade.iter().filter(|(id, v)| **id != me && !v.dold).map(|(_, v)| (v.pos, if v.stor { 1.3 } else { 0.24 })));
        let field = |_: i32, _: i32| None;
        let rows = if let Some(s) = &self.s {
            if s.har { walkers.push((self.nu, 0.20)); }
            let gone = |id: u32| s.borta.contains(&id);
            self.feet.buffer(&s.omgivning(&[], &field, &gone), g3(eye), dt, &walkers)
        } else if self.rumsmall < 0 {
            let o = karna::kropp::Omgivning { varld: &self.varld, rum: &Rum::Varld, tid: self.tid as f64, extra: &[], falt: &field, borta: &|_| false };
            self.feet.buffer(&o, g3(eye), dt, &walkers)
        } else { vec![] };
        PackedFloat32Array::from(rows.as_slice())
    }
    /// Frost, dry salt, soot and damp at a place in the outer world, 0 to 1.
    /// The same field that lays the ground decides the air above it.
    #[func] fn climate(&self, p: Vector3) -> Vector4 {
        let q = vec2(p.x, p.z);
        if ar_under(p.y) || q.abs().max_element() <= LOCAL_HALF { return Vector4::ZERO; }
        let w = expanse::reach::climate(q);
        Vector4::new(w.x, w.y, w.z, w.w)
    }
    #[func] fn rain_cover(&mut self) -> Option<Gd<Image>> {
        if !self.cover.dirty { return None; }
        self.cover.dirty = false;
        let size = surface::SIDE as i32;
        Image::create_from_data(size, size, false, image::Format::R8, &PackedByteArray::from(self.cover.mask.as_slice()))
    }
    /// How hard it rains on the traveller's part of the land, also seen from indoors.
    #[func] fn shower(&self) -> f32 { self.rainfall }
    #[func] fn sheltered(&self, p: Vector3) -> bool { !self.cover.open(vec3(p.x, p.y, p.z)) }
    #[func] fn rain_frame(&self) -> Vector3 {
        Vector3::new(self.cover.corner.x, self.cover.corner.y, surface::SIDE as f32)
    }
    /// Metres the fresh water around the traveller stands above its mark.
    #[func] fn high_water(&self) -> f32 {
        let Some(s) = self.s.as_ref().filter(|s| s.har && matches!(s.rum, Rum::Varld)) else { return 0. };
        if ar_under(self.nu.y) && vec2(self.nu.x, self.nu.z).abs().max_element() <= LOCAL_HALF { return 0. }
        karna::kropp::ground::high_water(self.nu, s.tid())
    }
    #[func] fn season(&self) -> f32 { karna::kropp::ground::season(self.tid()) }
    /// Rain left on each bed, in the order mark.gdshader reads them: stone, sand, mud, grass, then gravel, soil, peat, ore.
    #[func] fn ground_film(&self, edges: bool) -> Vector4 {
        use Mark::*;
        let Some(s) = self.s.as_ref().filter(|s| s.har && matches!(s.rum, Rum::Varld)) else { return Vector4::ZERO };
        let [x, y, z, w] = if edges { [Grus, Jord, Torv, Mineral] } else { [Sten, Sand, Lera, Gras] }
            .map(|m| karna::kropp::ground::wetness(m, None, karna::kropp::ground::standing(m, self.nu, s.tid())));
        Vector4::new(x, y, z, w)
    }
    #[func] fn marktyp(&self) -> i32 {
        let Some(s) = &self.s else { return 0 };
        s.omgivning(&[], &|_,_| None, &|_| false).marktyp(self.nu) as i32
    }
    /// Animals in sight that can be won, nearest first: [sort, position, yaw]. Read by the pilots.
    #[func] fn mounts_near(&self) -> VarArray {
        let Some(s) = &self.s else { return VarArray::new() };
        let mut v: Vec<_> = s.andra.values().filter(|g| g.ser.sort.def().rid.is_some_and(|r| r.tam) && g.r.hp > 0.).collect();
        v.sort_by(|a, b| a.r.pos.distance(self.nu).total_cmp(&b.r.pos.distance(self.nu)));
        v.into_iter().map(|g| varray![g.ser.sort as i32, v3(g.r.pos), g.r.yaw].to_variant()).collect()
    }
    /// The bed at a point and the field lying on it, or -1. Read by the pilots.
    #[func] fn ground_at(&self, p: Vector3) -> Vector2i {
        let Some(s) = &self.s else { return Vector2i::new(-1, -1) };
        let bed = s.omgivning(&[], &|_,_| None, &|_| false).marktyp(g3(p));
        let field = s.falt.get(&((p.x / RUTA).floor() as i32, (p.z / RUTA).floor() as i32));
        Vector2i::new(bed as i32, field.map_or(-1, |f| *f as i32))
    }
    #[func] fn uppvind(&self) -> f32 { let Some(s) = &self.s else { return 0.0 }; let f = |x: i32, z: i32| s.falt.get(&(x, z)).copied(); let b = |_: u32| false; s.omgivning(&[], &f, &b).uppvind(self.nu) }
}

impl Varldsvy {
    fn min_pos(&self) -> Vec3 { if self.s.as_ref().is_some_and(|s| !s.har) { return START; } self.forra.lerp(self.nu, (self.ack / karna::DT).clamp(0.0, 1.0)) + self.mjukfel }
    fn rot(&self) -> Gd<Node3D> { self.base().clone().upcast::<Node3D>() }
    fn hand(&mut self, d: VarDictionary) { if self.hander.len() < 400 { self.hander.push(&d.to_variant()); } }
    fn meddelande(&mut self, s: &Session, m: TillKlient) {
        match m {
            TillKlient::Hande(h) => self.hande(s, h),
            TillKlient::Jag(j) => { self.mer_json = GString::from(serde_json::to_string(&*j).unwrap_or_default().as_str()); self.mer_ny = true; }
            TillKlient::Instans(m) => { self.visade.clear(); self.hand(vdict! { "typ" => "rum", "mall" => m.map_or(-1, |m| m as i32) }); }
            TillKlient::Chatt { kanal, fran, text } => self.hand(vdict! { "typ" => "chatt", "kanal" => kanal as i32, "fran" => fran.as_str(), "text" => text.as_str() }),
            TillKlient::Sag { nyckel, arg } => { let a: VarArray = arg.iter().map(|a| a.as_str().to_variant()).collect(); self.hand(vdict! { "typ" => "sag", "nyckel" => nyckel.as_str(), "arg" => &a }); }
            TillKlient::Journal(_) => self.hand(vdict! { "typ" => "journal" }),
            TillKlient::Tal { vem, nyckel } => self.hand(vdict! { "typ" => "tal", "vem" => vem.as_str(), "nyckel" => nyckel.as_str() }),
            TillKlient::Nej(n) => self.hand(vdict! { "typ" => "nej", "nyckel" => n.as_str() }),
            TillKlient::Marknad(b) => { let j = serde_json::to_string(&b).unwrap_or_default(); self.hand(vdict! { "typ" => "marknad", "json" => j.as_str() }); }
            TillKlient::Byte(b) => { let j = serde_json::to_string(&b).unwrap_or_default(); self.hand(vdict! { "typ" => "byte", "json" => j.as_str() }); }
            TillKlient::Counter { seed, floor, rows } => {
                use karna::varld::towns::{outer, trade};
                let book = trade::town(seed).map(|t| &trade::books()[t]);
                let rows: VarArray = rows.iter().map(|&(good, ask, give)| {
                    let from = book.and_then(|b| b.from[trade::GOODS.iter().position(|&g| g == good)?]).map_or("", |t| outer()[t as usize].name);
                    varray![good.0 as i64, ask as i64, give as i64, from].to_variant()
                }).collect();
                self.hand(vdict! { "typ" => "counter", "seed" => seed as i64, "floor" => floor as i64, "rows" => &rows });
            }
            TillKlient::Known { who, days, deals } => self.hand(vdict! { "typ" => "known", "who" => who as i64, "days" => days as i64, "deals" => deals as i64 }),
            TillKlient::Karaktar(d) => self.hand(vdict! { "typ" => "karaktar", "data" => &PackedByteArray::from(d.as_slice()) }),
            _ => {}
        }
    }
    fn ljud(&mut self, namn: &str, p: Vec3) { self.sound(namn, p, 1.); }
    fn sound(&mut self, namn: &str, p: Vec3, loud: f32) { self.hand(vdict! { "typ" => "ljud", "namn" => namn, "pos" => v3(p), "loud" => loud }); }
    fn vem(&self, s: &Session, alias: u32) -> Option<(u64, Vec3, f32)> { if alias == 0 { return Some((s.id, self.min_pos(), 1.7)); } s.andra.iter().find(|g| g.1.r.alias == alias).map(|(i, g)| (*i, self.visade.get(i).map_or(g.r.pos, |v| v.pos), g.ser.sort.def().h)) }
    fn hande(&mut self, s: &Session, h: Hande) {
        match h {
            // Only grips and shots the server has approved. Alias 0 is your own
            // person. A neighbour with a hand close by never gets the movement.
            Hande::Stopp { alias, nr, pos } => self.moln.stopp((alias, nr), pos),
            Hande::Puff { alias, nr, fran, vel, el, kraft, kvar } => {
                if !self.moln.puff((alias, nr), fran, vel, el, kraft, kvar) { return; }
                if let Some((id, _, _)) = self.vem(s, alias) {
                    if let Some(v) = self.visade.get_mut(&id) {
                        v.arbete = verktyg::TID;
                        v.bruk = true;
                        v.redskap = el as u8 + 1;
                        if vel.x * vel.x + vel.z * vel.z > 0.0001 { v.yaw = vel.x.atan2(vel.z); }
                    }
                }
                self.ljud("bruka", fran);
                self.ljud(["puff_luft","puff_eld","puff_vatten","puff_kold","puff_blixt"][el as usize], fran);
            }
            Hande::Skott { fran, dir, fart, el } => { let f = el.map_or(0xe8dcc0, elfarg); for k in 0..14 { let b = 0.02 * k as f32; self.moln.p.push(effekter::P { pos: fran - dir * b * fart * 0.4, fart: dir * fart, t: 0.0, liv: 2.2, r0: 0.34 - 0.018 * k as f32, r1: 0.12, farg: [farg(f)[0], farg(f)[1], farg(f)[2], 0.8], form: match el { Some(El::Eld) => 1.0, Some(El::Vatten) => 4.0, Some(El::Kold) => 3.0, Some(El::Blixt) => 5.0, _ => 0.0 }, lyft: 0.0, broms: 0.0, ljus: el.is_some() }); } self.ljud("skott", fran); }
            Hande::Strale { fran, till } => { self.moln.linje(fran, till, 0xff7a2e); self.moln.small(till, 0xffb04a, 16, 6.0, 0.0, 0.16); self.ljud("strale", till); }
            Hande::Traff { alias, skada, vad, kritisk } => { let Some((id, p, h)) = self.vem(s, alias) else { return }; let m = p + Vec3::Y * h * 0.6;
                let jag = id == s.id;
                if skada > 0 { if let Some(v) = self.visade.get_mut(&id) { if v.traffad < if v.stor { -0.9 } else { -0.12 } { v.traffad = if v.stor { 0.09 } else { 0.18 }; } } self.moln.small(m, if jag { 0xff6a5a } else { 0xfff0c0 }, if kritisk { 18 } else { 8 }, if kritisk { 9.0 } else { 6.0 }, 0.0, 0.13); }
                match vad { Handelse::Anga => for _ in 0..14 { self.moln.anga(p, 1.2); }, Handelse::Fryst | Handelse::Kyla => self.moln.small(m, 0xcff4ff, 22, 4.5, 3.0, 0.17), Handelse::Kross => { self.moln.small(m, 0xdff8ff, 46, 11.0, 3.0, 0.24); } Handelse::Kedja | Handelse::Stot => { self.moln.small(m, 0xd8b4ff, 20, 8.0, 5.0, 0.3); if jag || id != 0 { let q = m + vec3(0.0, 5.0, 0.0); self.moln.linje(q, m, 0xd8b4ff); } } Handelse::Blot => self.moln.small(m, 0x6fcaf0, 16, 5.0, 4.0, 0.13), Handelse::Brand => for _ in 0..10 { self.moln.eld(m, 0.5); }, _ => {} }
                self.ljud(match vad { Handelse::Kross => "kross", Handelse::Fryst => "frys", Handelse::Kedja | Handelse::Stot => "blixt", Handelse::Anga => "anga", Handelse::Knuff => "knuff", _ if skada == 0 => "dov", _ if kritisk => "tung", _ => "traff" }, p);
                self.hand(vdict! { "typ" => "traff", "pos" => v3(p + Vec3::Y * (h + 0.2)), "skada" => skada as i32, "vad" => vad as i32, "kritisk" => kritisk, "jag" => jag });
            }
            Hande::Small { pos, vad: Handelse::Kedja } => {
                self.moln.small(pos + Vec3::Y * 0.09, 0x98a8ff, 11, 2.3, 5., 0.1);
                self.ljud("ore_arc", pos);
            }
            Hande::Small { pos, vad } => { let f = match vad { Handelse::Bruten => 0x9affea, Handelse::Kross => 0xdff8ff, _ => 0xd8c8b0 }; self.moln.small(pos, f, 60, 13.0, if vad == Handelse::Bruten { 0.0 } else { 2.0 }, 0.3); self.moln.ring(pos - Vec3::Y, 6.0, f); self.ljud(if vad == Handelse::Bruten { "bruten" } else { "fall" }, pos); }
            Hande::Ring { pos, r } => { self.moln.ring(pos, r, 0xd8c8b0); self.ljud("ring", pos); }
            Hande::Dog { alias } => { if let Some((id, p, h)) = self.vem(s, alias) { if id != s.id && self.rumsmall < 0 { self.herds.fell(p, s.tid()); } let m = p + Vec3::Y * h * 0.5; let kvav = s.andra.get(&id).is_some_and(|g| matches!(g.ser.lag, Lag::Kvav)); if kvav { self.moln.small(m, 0x6a5a7a, 26, 5.0, 2.0, 0.6); self.moln.small(m, 0xeafff8, 22, 7.0, 6.0, 0.35); } self.ljud(if id == s.id { "jag_faller" } else { "dog" }, p); if id == s.id { self.hand(vdict! { "typ" => "nere" }); } } }
            Hande::Fyllde { alias, el: Some(el) } => {
                if let Some((id, p, _)) = self.vem(s, alias) {
                    let yaw = if let Some(v) = self.visade.get_mut(&id) {
                        v.arbete = verktyg::TID;
                        v.bruk = false;
                        v.redskap = el as u8 + 1;
                        v.yaw
                    } else { self.sista_ind.yaw };
                    let sits = if id == s.id { self.jag.rider } else { s.andra.get(&id).and_then(|g| g.ser.rider) };
                    let h = sits.and_then(|r| r.def().rid).map_or(0.,|r| r.sits-0.82);
                    let hand = karna::verktyg::grepp(p+Vec3::Y*h, vec3(yaw.sin(), 0., yaw.cos()));
                    self.moln.fyll(hand, el);
                    self.ljud("fyll", hand);
                }
            }
            Hande::Fyllde { el: None, .. } => {}
        }
    }

    // ---- Landskapet ----
    fn landskap(&mut self, p: Vec3, dold: bool, removed: &std::collections::HashSet<u32>) {
        for b in self.brickor.values_mut() { if b.rot.is_visible() == dold { b.rot.set_visible(!dold); } }
        for n in &mut self.statiska { if n.is_visible() == dold { n.set_visible(!dold); } }
        if dold || self.mark_mat.is_none() { return; }
        if self.fabrik.is_none() { self.fabrik = Some(Fabrik::ny(3)); self.fasta(); }
        let under = ar_under(p.y);
        self.refresh_timber();
        // The live Session is borrowed by bild and is absent from self.s here.
        if let Some(changes) = self.removed.update(removed) {
            for b in self.brickor.values_mut() {
                b.dirty |= b.obj.iter().any(|o| changes.contains(&o.id));
            }
        }
        let r = if under { self.rackvidd.min(520.0) } else { self.rackvidd };
        let nr = (r / terrang::RUTA).ceil() as i32; let (cx, cz) = ((p.x / terrang::RUTA).floor() as i32, (p.z / terrang::RUTA).floor() as i32);
        // A walker on an island needs the doorway mesh even high above the valley.
        let on_island = p.y > 150. && o_yta(p.x,p.z).is_some_and(|deck| (p.y-deck).abs() < 45.);
        let hog = if p.y > hojd(p.x, p.z) + 90.0 && !under && !on_island { 0.0 } else { [150.0, 200.0, 290.0][self.kvalitet.clamp(0, 2) as usize] };
        let horizon = streaming::Horizon::new(p, self.jag.kropp.vel, hog);
        let mut requests = Vec::new();
        let mut wanted = HashMap::with_capacity(self.brickor.len());
        self.behind = [-1.; 2];
        for dz in -nr..=nr { for dx in -nr..=nr {
            let key = (under, cx + dx, cz + dz);
            let current = self.brickor.get(&key).map(|b| b.lod);
            let Some((lod, priority)) = horizon.request(key.1,key.2,current,r) else { continue };
            wanted.insert(key,lod);
            // The nearest tile still missing and the nearest still drawn too coarsely.
            if current.is_none_or(|c| c > lod) {
                let edge = |p: f32, k: i32| (k as f32 * terrang::RUTA - p).max(p - (k + 1) as f32 * terrang::RUTA).max(0.);
                let far = vec2(edge(p.x, key.1), edge(p.z, key.2)).length();
                let near = &mut self.behind[current.is_some() as usize];
                if *near < 0. || far < *near { *near = far; }
            }
            if current != Some(lod) && !self.bestallda.contains_key(&key) {
                requests.push((priority, Order { nyckel: key, lod }));
            }
        } }
        requests.sort_by(|a, b| a.0.total_cmp(&b.0));
        let retired: Vec<Nyckel> = self.brickor.keys().filter(|k| !wanted.contains_key(k)).copied().collect();
        for k in retired { if let Some(mut b) = self.brickor.remove(&k) { b.rot.queue_free(); } }
        // GPU submission must stay on the main thread. A heavy tile may
        // finish over budget, but a second one then waits for another frame.
        let start = std::time::Instant::now();
        let mut installs = 0;
        while installs < streaming::INSTALLS {
            if installs > 0 && start.elapsed().as_micros() >= streaming::INSTALL_BUDGET_US { break; }
            let f = self.fabrik.as_mut().unwrap();
            let Ok(k) = f.klara.try_recv() else { break };
            f.vantar -= 1;
            self.bestallda.remove(&k.nyckel);
            if streaming::install(wanted.get(&k.nyckel).copied(),k.lod,self.brickor.get(&k.nyckel).map(|b|b.lod)) {
                self.bricka(k);
                installs += 1;
            }
        }
        // A discarded reply frees its slot for this frame, including on layer changes.
        let f = self.fabrik.as_mut().unwrap();
        for (_, order) in requests {
            if f.vantar >= streaming::JOBS || f.order.send(order).is_err() { break; }
            self.bestallda.insert(order.nyckel, order.lod);
            f.vantar += 1;
        }
        // Only rebuild affected batches. Prefer changes near the player's hands.
        if let Some(key) = self.brickor.iter().filter(|(_, b)| b.dirty)
            .min_by(|(a, _), (b, _)| {
                let dist = |k: &Nyckel| (k.1 - cx).pow(2) + (k.2 - cz).pow(2);
                dist(a).cmp(&dist(b))
            }).map(|(key, _)| *key)
        {
            let b = self.brickor.get_mut(&key).unwrap();
            b.dirty = false;
            let (mut rot, obj, lod) = (b.rot.clone(), b.obj.clone(), b.lod);
            if let Some(mut g) = rot.get_node_or_null("obj") {
                g.set_name("retired");
                g.queue_free();
            }
            self.ting(&mut rot, &obj, lod);
        }
        self.varld.glom(p, 260.0);
    }
    fn bricka(&mut self, k: terrang::Klar) {
        let mut rot = Node3D::new_alloc();
        let mut m = MeshInstance3D::new_alloc(); m.set_mesh(&rita::terrain(&k.p, Some(&k.n), &k.f, Some(&k.ix), k.trail.as_deref(), Some(&k.ground), (!k.soaks.is_empty()).then_some(&k.soaks[..]))); m.set_material_override(if k.lod > 0 { &self.mark_far } else { &self.mark_mat }.as_ref().unwrap());
        // The title camera can isolate the terrain without hiding gameplay objects.
        m.set_layer_mask(1 | if k.nyckel.0 { 1 << 18 } else { 1 << 16 });
        if k.lod > 0 { m.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); } rot.add_child(&m);
        if !k.nyckel.0 {
            foreshore::populate(k.nyckel, |nat, solid, base| {
                let mut m = MeshInstance3D::new_alloc();
                let tread = (!solid.klattra).then(|| nat.p.iter().map(|p| {
                    if base + p.y >= solid.y1 - 0.01 { 1. } else { 0. }
                }).collect::<Vec<_>>());
                m.set_mesh(&rita::yta_med_stig(&nat.p, Some(&nat.n), &nat.f, None, tread.as_deref()));
                m.set_material_override(self.mark_mat.as_ref().unwrap());
                m.set_position(Vector3::new(solid.x, base, solid.z));
                m.set_rotation(Vector3::new(0., -solid.rot, 0.));
                m.set_layer_mask(1 | (1 << 16));
                rot.add_child(&m);
            });
        }
        if !k.vp.is_empty() { let mut m = MeshInstance3D::new_alloc(); m.set_mesh(&rita::yta(&k.vp, None, &k.vf, None)); m.set_layer_mask(1 | if k.nyckel.0 { 1 << 15 } else { 1 << 13 }); m.set_material_override(self.vatten_mat.as_ref().unwrap()); m.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); rot.add_child(&m); }
        if let (Some(gm), Some(mat)) = (&self.gras_mesh, &self.gras_mat) { for (n, g) in k.gras.iter().enumerate() {
            // One tuft in three carries the meadow to its far edge. The other two
            // fill it close by. A negative alpha tells gras.gdshader to sink them early.
            let sparse: Vec<_> = g.iter().step_by(3).collect();
            let fill: Vec<_> = if self.kvalitet == 0 { vec![] } else { g.iter().enumerate().filter(|(i, _)| i % 3 != 0).map(|(_, x)| x).collect() };
            for (tufts, reach, near) in [(sparse, 118., false), (fill, 78., true)] {
                if tufts.is_empty() { continue; }
                let mut mm = godot::classes::MultiMesh::new_gd(); mm.set_transform_format(godot::classes::multi_mesh::TransformFormat::TRANSFORM_3D); mm.set_use_colors(true); mm.set_mesh(gm); mm.set_instance_count(tufts.len() as i32);
                let mitt = vec3((k.nyckel.1 as f32 + ((n % 4) as f32 + 0.5) / 4.0) * terrang::RUTA, tufts[0].0.y, (k.nyckel.2 as f32 + ((n / 4) as f32 + 0.5) / 4.0) * terrang::RUTA);
                let mut b = Vec::with_capacity(tufts.len() * 16);
                for (p, f, s) in tufts { plats(&mut b, *p - mitt, p.x * 7.0 + p.z * 3.0, *s); b.extend([f[0], f[1], f[2], if near { -1. - f[3] } else { f[3] }]); }
                mm.set_buffer(&PackedFloat32Array::from(b.as_slice()));
                let mut nod = MultiMeshInstance3D::new_alloc(); nod.set_multimesh(&mm); nod.set_material_override(mat); nod.set_position(v3(mitt)); nod.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); nod.set_visibility_range_end(reach); rot.add_child(&nod);
            }
        } }
        let (timber, mut ground): (Vec<_>, Vec<_>) = k.vegetation.into_iter().partition(|p| p.yield_item().is_some());
        ground.extend(k.accents);
        streets::install(self, &mut rot, k.blocks, k.lod);
        self.groves(&mut rot, &ground, k.lod);
        self.timber(&mut rot, &timber, k.lod);
        for o in k.oar { self.himmelo(&mut rot, o, k.lod); }
        self.ting(&mut rot, &k.obj, k.lod);
        self.rot().add_child(&rot);
        if let Some(mut g) = self.brickor.insert(k.nyckel, Bricka { timber, lod: k.lod, rot, obj: k.obj, dirty: false }) { g.rot.queue_free(); }
    }
    fn obj_mesh(&mut self, o: Objekt, detalj: u32) -> Gd<ArrayMesh> { self.obj_mesh.entry((o as u8, detalj as u8)).or_insert_with(|| {
        let n = modeller::objekt(o, detalj);
        // A palm is a few single fronds. Every other tree carries a closed crown.
        use Objekt::*;
        let n = if tree(o) || matches!(o, Sten | Svamptrad | Ring | Stubbe | Windfall | Glodlok | Askvaxt) { n.round() } else { n };
        if !tree(o) || o == Objekt::Palm { return rita::nat(&n); }
        // The islands' and Kharoven's trees hang separate leaves. Even styles are the far model.
        let far = (o == Objekt::Lov && detalj >= 2).then(|| modeller::objekt(o, detalj & !1).round().soften());
        rita::nat_far(&n.soften(), far.as_ref())
    }).clone() }
    fn ting(&mut self, rot: &mut Gd<Node3D>, obj: &[Obj], lod: u8) {
        let mut hall = Node3D::new_alloc(); hall.set_name("obj");
        let mut per: HashMap<(u8, u8), Vec<&Obj>> = HashMap::new();
        for o in obj {
            if self.removed.contains(o.id) || (lod == 2 && matches!(o.sort, Objekt::Sten | Objekt::Askvaxt | Objekt::Ring | Objekt::Kristall | Objekt::Glodlok | Objekt::Lager | Objekt::Trade)) { continue; }
            let himmel = o.pos.y > 150. && (matches!(o.sort, Objekt::Lov | Objekt::Hydda | Objekt::Stall | Objekt::Smedja | Objekt::Torn) || o.ger()==Some(Sak::Malm));
            let stil = if karna::varld::villages::blossom(o) { modeller::BLOSSOM as u8 }
                else if karna::varld::villages::cypress(o) { modeller::CYPRESS as u8 }
                else if o.sort == Objekt::Lov && !himmel && o.pos.y > 0.
                && vec2(o.pos.x, o.pos.z).distance_squared(REGION[0].mitt) < 380.*380. { 240 }
                else if o.sort == Objekt::Spill { (o.id & 3) as u8 }
                else if o.sort == Objekt::Waypost { karna::varld::roadside::cargo(o) as u8 } else if o.sort == Objekt::Trade { (o.id >> 8) as u8 } else if karna::varld::sky_houses::locked_beacon(o) { modeller::wick::STYLE }
                else if let Some(part) = karna::varld::school::remnant(o) { modeller::school::style(part) }
                else if karna::varld::inkwell::is_pump(o) { modeller::inkwell::STYLE }
                else if karna::varld::cairnfall::is_lodge(o) { modeller::lodges::STYLE }
                else if himmel { 2 } else { modeller::hometowns::style(o).unwrap_or_else(|| modeller::hamnhus::stil(o)) };
            per.entry((o.sort as u8, stil)).or_default().push(o);
        }
        for ((_, stil), v) in per {
            let sort = v[0].sort;
            let fin = lod == 0 || matches!(sort, Objekt::Pelare | Objekt::Hydda | Objekt::Vindpelare);
            let mesh = self.obj_mesh(sort, if matches!(sort, Objekt::Waypost | Objekt::Spill) { stil as u32 + if fin {16} else {0} }
                else if sort == Objekt::Trade { stil as u32 } else if stil == 0 { fin as u32 } else { stil as u32 + (lod < 2) as u32 });
            let mut mm = godot::classes::MultiMesh::new_gd(); mm.set_transform_format(godot::classes::multi_mesh::TransformFormat::TRANSFORM_3D); mm.set_use_colors(true); mm.set_use_custom_data(true); mm.set_mesh(&mesh); mm.set_instance_count(v.len() as i32);
            let mitt = v[0].pos; let mut b = vec![];
            for o in v {
                let yaw = if !matches!(sort, Objekt::Lov | Objekt::Trade | Objekt::Waypost) && modeller::hometowns::ALL.contains(&stil) { modeller::hometowns::facing(o) } else { -o.rot };
                plats(&mut b, o.pos - mitt, yaw, o.s);
                let p = vec2(o.pos.x, o.pos.z);
                let f = match sort {
                    Objekt::Fir | Objekt::Alder | Objekt::Windfall | Objekt::Litter | Objekt::Rush | Objekt::Stubbe |
                    Objekt::Trade | Objekt::Waypost | Objekt::Spill | Objekt::LostLoom => [1., 1., 1.],
                    Objekt::Lov if stil as u32 == modeller::BLOSSOM => { let h = hash(o.id as i32, 7); [1., 0.88 + 0.16 * h, 0.94 + 0.08 * h] }
                    Objekt::Gran if stil as u32 == modeller::CYPRESS => [1., 1., 1.],
                    Objekt::Lov if stil == 240 => [1., 0.84 + 0.22 * hash(o.id as i32, 7), 0.92],
                    Objekt::Torn if matches!(stil, modeller::wick::STYLE | modeller::inkwell::STYLE) => [1., 1., 1.],
                    Objekt::Mur if (modeller::school::FIRST..=modeller::school::LAST).contains(&stil) => [1., 1., 1.],
                    _ if stil == modeller::lodges::STYLE => [1., 1., 1.],
                    _ if modeller::hometowns::ALL.contains(&stil) => farg(FOLKFARG[modeller::hometowns::town(stil)]),
                    _ if stil >= 4 => farg(modeller::hamnhus::garn(p)),
                    Objekt::Lov if stil == 2 => [1., 0.8 + 0.25 * hash(o.id as i32, 5), 0.92],
                    Objekt::Lov | Objekt::Gran | Objekt::Palm | Objekt::Ring | Objekt::Dod => { let h = hash(o.id as i32, 5); let w = pragel(p); if sort == Objekt::Lov && h > 0.86 { [1.25, 0.95, 0.75] } else { let g = 0.85 + h * 0.3; [g * (1.0 + w[3] * 0.2), g, g * (1.0 - w[0] * 0.2)] } }
                    _ => { let i = if p.distance(LA) < 200.0 { 4 } else { (0..4).min_by(|&a, &b| p.distance(REGION[a].mitt).total_cmp(&p.distance(REGION[b].mitt))).unwrap() }; farg(FOLKFARG[i]) }
                };
                // Trees that stand in snow carry some, see tree.gdshader.
                let snow = (tree(sort) && o.pos.y < 150. && !ar_under(o.pos.y) && self.varld.mark(p.x, p.y, false) == Mark::Sno) as u8 as f32;
                b.extend([f[0], f[1], f[2], hash(o.id as i32, 9)]); b.extend([0.0, snow, 200.0, 0.0]);
            }
            mm.set_buffer(&PackedFloat32Array::from(b.as_slice()));
            let mut nod = MultiMeshInstance3D::new_alloc(); nod.set_multimesh(&mm); nod.set_material_override(self.standing(tree(sort), lod)); nod.set_position(v3(mitt)); if lod > 0 { nod.set_cast_shadows_setting(godot::classes::geometry_instance_3d::ShadowCastingSetting::OFF); }
            hall.add_child(&nod);
        }
        rot.add_child(&hall);
    }
    /// The Gap and its lid stay visible throughout the surface layer.
    fn fasta(&mut self) {
        let mat = self.figur_mat.clone().unwrap(); let mut rot = self.rot();
        let mut lagg = move |n: bygg::Nat, p: Vec3, namn: &str| {
            let mut g = Grupp::ny(&mut rot, &rita::nat(&n), &mat, true);
            g.nod.set_name(namn);
            // Static meshes have a known extent. Empty instances in the buffer
            // must not pull the bounds back to the world's origin.
            let (mut lo, mut hi) = (Vec3::splat(f32::MAX), Vec3::splat(f32::MIN));
            for &q in &n.p { lo = lo.min(q); hi = hi.max(q); }
            if !n.p.is_empty() {
                let ram = godot::builtin::Aabb::new(v3(p+lo-Vec3::ONE), v3(hi-lo+Vec3::splat(2.)));
                g.nod.set_custom_aabb(ram);
            }
            g.lagg(p, 0.0, 1.0, [1.0, 1.0, 1.0, 0.3], [0.0, 0.0, 200.0, 0.0]);
            g.skicka();
            g.nod.clone().upcast::<Node3D>()
        };
        let mut v = vec![];
        let mut b = bygg::B::ny(); b.f(0x6f6a78).kon(vec3(0.0, 9.0, 0.0), GAP_R, GAP_R, 3.9, 32); b.f(0x4a4458).kon(vec3(0.0, 12.9, 0.0), 21.0, 20.5, 0.08, 32); b.f(0x7fe8d8).mask(bygg::GLOD); b.med(bygg::M4::flytt(vec3(0.0, 13.02, 0.0)).mul(&bygg::M4::rx(1.5708)), |b| { b.hjul(Vec3::ZERO, 17.0, 0.35, 0.03, 40).hjul(Vec3::ZERO, 11.0, 0.3, 0.03, 30).hjul(Vec3::ZERO, 5.0, 0.3, 0.03, 20); }); for k in 0..4 { b.med(bygg::M4::ry(k as f32 * 0.7854), |b| { b.lada(vec3(0.0, 13.0, 0.0), 0.14, 0.04, 17.0); }); }
        v.push(lagg(b.nat, Vec3::ZERO, "gaplock"));
        let mut b = bygg::B::ny(); for k in 0..32 { let q = |k: usize, r: f32, y: f32| { let a = k as f32 / 32.0 * 6.2832; vec3(a.cos() * r, y, a.sin() * r) }; b.f(0x5a5468).fyr(q(k + 1, GAP_R, 13.0), q(k, GAP_R, 13.0), q(k, GAP_R - 3.0, -24.0), q(k + 1, GAP_R - 3.0, -24.0)); b.f(0x2a2440).fyr(q(k + 1, GAP_R - 3.0, -24.0), q(k, GAP_R - 3.0, -24.0), q(k, GAP_R - 9.0, -110.0), q(k + 1, GAP_R - 9.0, -110.0)); b.f(0x0a0814).tri(q(k, GAP_R - 9.0, -110.0), vec3(0.0, -112.0, 0.0), q(k + 1, GAP_R - 9.0, -110.0)); }
        v.push(lagg(b.nat, Vec3::ZERO, "gapet"));
        // Static rock uses the exact extents used by the movement solver.
        // Hinder rotates positive X towards Z, the inverse of Godot yaw.
        for cut in &vaults::CUTS {
            let mut rock = bygg::B::ny();
            rock.f(0x80766c);
            for slab in cut.spans() {
                let centre = vec3(slab.x, (slab.y0 + slab.y1) * 0.5, slab.z);
                let frame = bygg::M4::flytt(centre).mul(&bygg::M4::ry(-slab.rot));
                rock.med(frame, |b| {
                    b.lada(Vec3::ZERO, slab.hx, (slab.y1 - slab.y0) * 0.5, slab.hz);
                });
            }
            let mut m = MeshInstance3D::new_alloc();
            m.set_mesh(&rita::yta(&rock.nat.p, Some(&rock.nat.n), &rock.nat.f, None));
            m.set_material_override(self.mark_mat.as_ref().unwrap());
            m.set_name(cut.name);
            m.set_layer_mask(1 | (1 << 16));
            self.rot().add_child(&m);
            v.push(m.upcast::<Node3D>());
        }
        self.statiska = v;
    }

    // ---- Dungeons and raids ----
    fn rensa_rum(&mut self) { if let Some(mut r) = self.rumsrot.take() { r.queue_free(); } self.vaggar.clear(); self.rumsmall = -1; }
    fn rum(&mut self, s: &Session) {
        let Rum::Instans(i) = &s.rum else { if self.rumsmall >= 0 { self.rensa_rum(); } return };
        self.rumsgolv(i, s.tid());
    }
    fn rumsgolv(&mut self, i: &karna::instans::Instans, tid: f64) {
        if self.rumsmall != i.mall as i32 {
            self.rensa_rum(); self.rumsmall = i.mall as i32;
            let mut rot = Node3D::new_alloc(); let mall = i.mall;
            let (vagg, topp, golv) = halls::STONE[mall];
            let mut b = bygg::B::ny(); b.ton = 0.07; let (mut vp, mut vf) = (vec![], vec![]); let (mut gp, mut gn, mut gf) = (vec![], vec![], vec![]);
            for j in 0..i.h { for k in 0..i.w {
                let c = i.ruta(k, j); let (x, z) = (k as f32 * T, j as f32 * T); let m = vec3(x + T / 2.0, 0.0, z + T / 2.0);
                let y = i.golv(m.x, m.z);
                if c != b'#' {
                    let mk = i.mark(m.x, m.z);
                    for a in 0..2 { for d in 0..2 { let q = |u: f32, v: f32| { let (px, pz) = (x + (a as f32 + u) * T / 2.0, z + (d as f32 + v) * T / 2.0); vec3(px, y, pz) }; for (u, v) in [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.0, 1.0), (1.0, 0.0)] { let p = q(u, v); gp.push(p); gn.push(Vec3::Y); let mut f = if mk == Mark::Sten { let h = hash((k * 2 + a) * 13, (j * 2 + d) * 7) * 0.13 + 0.92; let f = farg(golv); [f[0] * h * 0.6, f[1] * h * 0.6, f[2] * h * 0.62, 0.0] } else { terrang::markfarg(mk, p.x, p.z) }; if mk == Mark::Sno { f = [f[0] * 0.62, f[1] * 0.68, f[2] * 0.76, f[3]]; } if mk == Mark::Vatten { f = [0.35, 0.42, 0.42, 0.0]; } gf.push(f); } } }
                    for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { let (g, r) = (i.golv(m.x + dx as f32 * T, m.z + dz as f32 * T), i.ruta(k + dx, j + dz)); if g > y + 0.05 && r != b'#' { let n = vec3(-dx as f32, 0.0, -dz as f32); let t = vec3(dz as f32, 0.0, -dx as f32); let e = m + vec3(dx as f32, 0.0, dz as f32) * T / 2.0; let q = [e - t * T / 2.0 + Vec3::Y * y, e + t * T / 2.0 + Vec3::Y * y, e + t * T / 2.0 + Vec3::Y * g, e - t * T / 2.0 + Vec3::Y * g]; for ix in [0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0] { gp.push(q[ix]); gn.push(n); let f = farg(vagg); gf.push([f[0] * 0.8, f[1] * 0.8, f[2] * 0.8, 0.0]); } } }
                    if c == b'~' { for (u, v) in [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.0, 1.0), (1.0, 0.0)] { vp.push(vec3(x + u * T, 0.15, z + v * T)); vf.push([0.45, 0.0, 0.0, 1.0]); } }
                }
                let h = match c { b'#' => 9.0, b'X' => 2.8, b'1' => 4.0, b'2' => 8.0, _ => 0.0 };
                // Only walls next to floor are built
                if h > 0.0 && (-1..=1).any(|a| (-1..=1).any(|d| i.ruta(k + a, j + d) != b'#')) {
                    let u = hash(k * 31 + mall as i32, j * 17);
                    if c == b'#' { let hh = halls::height(mall, u); b.f(vagg).tapp(vec3(m.x, -3.2, m.z), (T / 2.0, T / 2.0), (T / 2.0, T / 2.0), 3.2 + hh * 0.55); b.tapp(vec3(m.x, hh * 0.55, m.z), (T / 2.0, T / 2.0), (T / 2.0 - 0.12, T / 2.0 - 0.12), hh * 0.45); b.f(topp).tapp(vec3(m.x, hh, m.z), (T / 2.0 + 0.06, T / 2.0 + 0.06), (T / 2.0 - 0.1, T / 2.0 - 0.1), 0.35 + u * 0.3);
                        for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { let fri = i.ruta(k + dx, j + dz) != b'#'; if !fri { continue; } let e = m + vec3(dx as f32, 0.0, dz as f32) * (T / 2.0 + 0.02); let (hx, hz) = if dx != 0 { (0.1, T / 2.0) } else { (T / 2.0, 0.1) }; b.f(topp).lada(e + Vec3::Y * 0.75, hx, 0.25, hz).lada(e + Vec3::Y * 4.4, hx * 0.8, 0.12, hz); }
                    } else { b.f(topp).tapp(vec3(m.x, 0.4, m.z), (T / 2.0, T / 2.0), (T / 2.0 - 0.08, T / 2.0 - 0.08), h - 0.25).f(vagg).tapp(vec3(m.x, 0.15 + h, m.z), (T / 2.0 + 0.03, T / 2.0 + 0.03), (T / 2.0 - 0.02, T / 2.0 - 0.02), 0.35); }
                }
                if matches!(c, b'A' | b'B') { let mut v = bygg::B::ny(); v.f(topp).tapp(vec3(0.0, -6.0, 0.0), (T / 2.0 - 0.02, T / 2.0 - 0.02), (T / 2.0 - 0.02, T / 2.0 - 0.02), 6.0); v.f(0x7fe8d8).mask(bygg::GLOD); for r in 0..4 { v.med(bygg::M4::ry(r as f32 * 1.5708), |b| { b.lada(vec3(0.0, -0.8, T / 2.0), T / 2.0 - 0.3, 0.06, 0.03); }); }
                    let mut g = Grupp::ny(&mut rot, &rita::nat(&v.nat), self.figur_mat.as_ref().unwrap(), true); g.lagg(Vec3::ZERO, 0.0, 1.0, [1.0, 1.0, 1.0, 0.3], [0.0, 0.0, 200.0, 0.0]); g.skicka(); let mut n = g.nod.clone().upcast::<Node3D>(); n.set_position(v3(m)); self.vaggar.push((n, k, j, 0.0)); }
            } }
            smedja::inred(&mut b, i);
            let mut air = halls::air::Air::default();
            halls::dress(&mut b, &mut air, i);
            let mut m = MeshInstance3D::new_alloc(); m.set_mesh(&rita::air(&air)); m.set_material_override(self.hall_air.as_ref().unwrap()); rot.add_child(&m);
            for (el, p) in i.kallor() { let o = if el == El::Eld { Objekt::Lager } else { Objekt::Askvaxt }; let n = modeller::objekt(o, 1); for q in 0..n.p.len() { b.nat.p.push(n.p[q] * 0.85 + p); b.nat.n.push(n.n[q]); b.nat.f.push(n.f[q]); b.nat.uv.push(n.uv[q]); b.nat.led.push(n.led[q]); } }
            let mut g = Grupp::ny(&mut rot, &rita::nat(&b.nat), self.figur_mat.as_ref().unwrap(), true); g.lagg(Vec3::ZERO, 0.0, 1.0, [1.0, 1.0, 1.0, 0.3], [0.0, 0.0, 200.0, 0.0]); g.skicka();
            let mut m = MeshInstance3D::new_alloc(); m.set_mesh(&rita::yta(&gp, Some(&gn), &gf, None)); m.set_material_override(self.mark_mat.as_ref().unwrap()); rot.add_child(&m);
            if !vp.is_empty() { let mut m = MeshInstance3D::new_alloc(); m.set_mesh(&rita::yta(&vp, None, &vf, None)); m.set_material_override(self.vatten_mat.as_ref().unwrap()); rot.add_child(&m); }
            self.rot().add_child(&rot); self.rumsrot = Some(rot);
        }
        for (n, k, j, h) in &mut self.vaggar { let mal = i.vagg(*k, *j, tid); *h += (mal - *h) * 0.08; let mut p = n.get_position(); p.y = 0.5 + *h; n.set_position(p); n.set_visible(*h > 0.05); }
    }

    // ---- Figurer ----
    fn grupp(&mut self, nyckel: u32) -> &mut Grupp {
        if !self.grupper.contains_key(&nyckel) {
            let n = fauna::nat(nyckel).or_else(|| kit::nat(nyckel)).or_else(|| verktyg::nat(nyckel)).or_else(|| smedja::nat(nyckel)).unwrap_or_else(|| {
                let niva = nyckel / 1000;
                let nyckel = nyckel % 1000;
                match nyckel { 0..=99 => modeller::manniska(nyckel as usize / 3, nyckel as usize % 3), 100..=199 => modeller::vapen((nyckel - 100) as usize / 3, (nyckel - 100) as usize % 3), 200 => modeller::vinge(niva), 201 => modeller::surfskold(), 202 => modeller::berg(), 203 => modeller::rocka(), 204 => modeller::ferry::raft(), 205 => modeller::ferry::stage(), 206 => modeller::ferry::rotor(), 340..=343 => modeller::leaders::hall(nyckel - 340), _ => modeller::varelse(Sort::fran((nyckel - 300) as u8)) }
            });
            let mut rot = self.rot(); let casts = !matches!(nyckel, 956..=957 | 960..=963 | 966..=972);
            // Rafts and the great sky beasts are ground to stand on and stay whole.
            let mat = if (201..=206).contains(&nyckel) { &self.figur_mat } else { &self.figur_body };
            let g = Grupp::ny(&mut rot, &rita::nat(&n), mat.as_ref().unwrap(), casts); self.grupper.insert(nyckel, g);
        }
        self.grupper.get_mut(&nyckel).unwrap()
    }
    /// The distance concerns ornament, never which players can take part.
    fn fjarr(&self, p: Vec3) -> u32 {
        let (nara, mellan) = match self.kvalitet { 0 => (14., 52.), 1 => (25., 70.), _ => (34., 90.) };
        let d = p.distance_squared(self.min_pos());
        if d > mellan * mellan { 2000 } else if d > nara * nara { 1000 } else { 0 }
    }
    /// Slope for the feet of a figure in the open. Rooms have level floors.
    fn slope(&self, p: Vec3, lage: Lage) -> Vec2 {
        if self.rumsmall >= 0 || lage != Lage::Mark || self.fjarr(p) == 2000 { return Vec2::ZERO; }
        residents::slope(p, |x, z| drawn_floor(&self.varld, p, x, z))
    }
    #[allow(clippy::too_many_arguments)]
    fn person(&mut self, id: u64, p: Vec3, yaw: f32, folk: usize, drakt: u16, vapen: u16, pose: f32, fas: f32, gang: f32, fl: f32, lage: Lage, rider: Option<Sort>, appearance: Option<(i32, i32, i32)>, bar: bool, val: Option<(u8, bool)>) {
        let f = farg(FOLKFARG[folk.min(4)]); let slump = (id.wrapping_mul(0x9E3779B97F4A7C15) >> 40) as f32 / 16777216.0;
        let farg = [f[0], f[1], f[2], slump];
        let lod = self.fjarr(p);
        let hand = fl as u32 / 64;
        let last = bar && hand != 10 && pose < 1.;
        let tom = val.is_some() && hand == 0;
        let fri = !last && hand != 10 && !matches!(lage, Lage::Glid | Lage::Klattra | Lage::Rulla | Lage::Nere);
        let grip = val.filter(|(nr,_)| fri && (1..=5).contains(nr) && matches!(hand, 0 | 7 | 8));
        let hand = if last { 9 } else if grip.is_some() && hand == 0 { 11 }
            else if grip.is_none() && matches!(hand,7 | 8) { 0 } else { hand };
        let (sjal, ancestry, craft) = appearance.unwrap_or((0, -1, -1));
        // Pose 11 shares the mount's phase without consuming hand or scarf bits.
        let hoof = rider.is_some_and(gait::hoofed) && lage == Lage::Mark;
        let pose = if hoof { 11. + pose.fract() } else { pose };
        let egen = [fas + 8. * sjal.clamp(0, 3) as f32, gang, pose, fl % 64. + 64. * hand as f32];
        let (d, dn) = Sak(drakt).utr().map_or((0, 0), |u| (u.0 as u32 + 1, u.2 as u32)); let (v, vn) = Sak(vapen).utr().map_or((0, 0), |u| (u.0 as u32 + 1, u.2 as u32));
        let slope = self.slope(p, lage);
        let mut q = p;
        if let Some(r) = rider {
            let mode = if hoof { 11. } else if lage == Lage::Glid { 2. } else { 0. };
            let mount = [fas, gang, mode, 0.];
            if r == Sort::Jattebock { self.grupp(kit::SADEL).lagg(p, yaw, 1., farg, mount); self.grupp(kit::SADEL).on_slope(slope); }
            let beast = self.grupp(300 + r as u32);
            beast.lagg(p, yaw, 1.0, farg, mount);
            beast.on_slope(slope);
            q += Vec3::Y * (r.def().rid.map_or(1.5, |r| r.sits) - 0.82);
        }
        // Keep the same silhouette across distance bands. The far rig
        // shares one mesh across all three tiers of the same outfit.
        let outfit = d * 3 + if lod == 2000 { 0 } else { dn };
        let key = if outfit == 0 && lod == 0 {
            kit::traveller_key(ancestry, craft)
        } else {
            lod + kit::appearance_key(ancestry, outfit)
        };
        // Somebody in the saddle leaves the slope to the mount.
        let slope = if rider.is_some() { Vec2::ZERO } else { slope };
        let body = self.grupp(key);
        body.lagg(q, yaw, 1.0, farg, egen);
        body.on_slope(slope);
        if let Some((nr, fylld)) = grip {
            let tool = self.grupp(verktyg::nyckel(lod, nr, fylld));
            tool.lagg(q, yaw, 1., farg, egen);
            tool.on_slope(slope);
        } else if fri && lage != Lage::Sim && hand != 6 && (!tom || v > 0) {
            let k = v * 3 + if lod == 2000 { 2100 } else { 100 + vn };
            let weapon = self.grupp(if tom { k + 50 } else { k });
            weapon.lagg(q, yaw, 1.0, farg, egen);
            weapon.on_slope(slope);
        }
        if lage == Lage::Glid && rider.is_none() { self.grupp(lod + 200).lagg(q, yaw, 1.0, farg, egen); }
        if lage == Lage::Surf { self.grupp(201).lagg(q, yaw, 1.0, farg, [0.0, 0.0, 200.0, 0.0]); }
    }
    fn footfall(&mut self, s: &Session, at: Vec3, force: usize) {
        let fields = |x, z| s.falt.get(&(x,z)).copied();
        let removed = |id| s.borta.contains(&id);
        let dynamic = s.hinder();
        let o = s.omgivning(&dynamic, &fields, &removed);
        let (sound, trail) = surface::tread(&o, at);
        self.ljud(sound, at);
        if let Some(worn) = s.mer.drakt.and_then(gait::worn) { self.ljud(worn, at); }
        if self.kvalitet == 0 { return; }
        match trail {
            gait::Disturbance::Dust(colour, fly) => {
                for _ in 0..force { self.moln.damm(at, colour, fly); }
            }
            gait::Disturbance::Spray(colour) => {
                self.moln.splash(at.with_y(at.y.max(o.vatten(at))), colour, force.min(3) + 2);
            }
            gait::Disturbance::None => {}
        }
    }

    fn ferries(&mut self, t: f64, eye: Vec3) {
        use karna::varld::{YTTRE, ferry};
        use modeller::ferry::PIECE;
        let still = [0., 0., 0., 0.];
        for i in 0..YTTRE.len() {
            let r = ferry::raft(i, t);
            if r.pos.distance(eye) < 900. {
                let way = f64::from(r.moored.is_none());
                self.grupp(204).lagg(r.pos, -r.rot, 1., [1., 1., 1., 0.5], still);
                self.grupp(206).lagg(r.pos, (t * (0.25 + 1.1 * way)).rem_euclid(std::f64::consts::TAU) as f32, 1., [1., 1., 1., 0.5], still);
            }
            let (a, b, d) = ferry::stage(i);
            if eye.distance(vec3(a.x, 0., a.y)) < 700. {
                let n = (a.distance(b) / PIECE).ceil() as usize;
                for k in 0..n {
                    let q = b - d * (k as f32 + 0.5) * PIECE;
                    self.grupp(205).lagg(vec3(q.x, 0., q.y), -d.y.atan2(d.x), 1., [1., 1., 1., 0.5], still);
                }
            }
        }
    }
    fn at_stage(&self) -> Option<usize> {
        let p = self.jag.kropp.pos;
        if matches!(self.s.as_ref()?.rum, Rum::Instans(_)) || p.y.abs() > 4. { return None; }
        (0..karna::varld::YTTRE.len()).find(|&i| karna::varld::ferry::stage(i).1.distance(vec2(p.x, p.z)) < 9.)
    }
    fn wildlife(&mut self, t: f64, eye: Vec3, me: Option<Vec3>, dt: f32) {
        if self.rumsmall >= 0 { return; }
        let mut shown = vec![];
        let world = self.varld.clone();
        self.herds.step(&world, t, eye, me, dt, self.kvalitet, self.reduced_motion, &mut shown);
        for w in shown { self.grupp(w.key).lagg(w.pos, w.yaw, w.size, w.tint, w.pose); }
        for (name, at, loud) in std::mem::take(&mut self.herds.calls) { self.sound(name, at, loud); }
    }
    fn figurer(&mut self, s: &Session, dt: f32, eye: Vec3) {
        if matches!(s.rum, Rum::Varld) { let p = self.min_pos(); self.wildlife(s.tid(), p, Some(p), dt); }
        if let Some(m) = s.mote.as_ref() { self.motet(m, dt); }
        let mitt = self.min_pos(); let mut n = 0;
        if let Some(b) = s.back.as_ref().filter(|b| matches!(s.rum, Rum::Varld) && b.pibble.distance_squared(mitt) < 70. * 70.) {
            let (forra, fas, takt) = self.pibble_steg.unwrap_or((b.pibble, 0., 0.));
            let stracka = forra.distance(b.pibble).min(0.20);
            let fas = (fas + stracka * 24.) % std::f32::consts::TAU;
            let takt = (takt * (-dt * 9.).exp()).max((stracka / dt.max(0.001)).min(1.));
            self.pibble_steg = Some((b.pibble, fas, takt));
            let pose = if b.bar.is_some() { 1. } else { 0. };
            self.grupp(kit::PIBBLE).lagg(b.pibble, b.yaw, 1., [1.,1.,1.,0.2], [fas,takt,pose,0.]);
        } else {
            self.pibble_steg = None;
        }
        let nu_ms = |g: &karna::session::Granne| (s.tyst_ms() as f32 / 1000.0 + 0.03).min(0.2) * if g.r.hp > 0.0 { 1.0 } else { 0.0 };
        self.visade.retain(|i, _| *i == s.id || s.andra.contains_key(i));
        let ids: Vec<u64> = s.andra.keys().copied().collect();
        let mut varn: Vec<(Form, Vec3, f32, f32)> = vec![];
        let mut raid = Vec::new(); let mut calls: Vec<(&str, Vec3)> = vec![];
        for id in ids {
            let g = &s.andra[&id]; let so = g.ser.sort; let mal = g.r.pos + g.fart.clamp_length_max(if g.r.lage() == Lage::Glid { 54. } else { 26. }) * nu_ms(g);
            let v = self.visade.entry(id).or_insert(Visad { pos: g.r.pos, yaw: g.r.yaw, fas: (id % 628) as f32 / 100.0, gang: 0.0, traffad: -1.0, stor: g.ser.sort.boss(), arbete: 0., bruk: false, redskap: 0, slag: 0.0, sista_attack: None, dold: false, wardrobe: None });
            let forra = v.pos;
            if v.pos.distance(mal) > 7.0 { v.pos = mal; } else { v.pos += (mal - v.pos) * (1.0 - (-dt * 14.0).exp()); }
            // Friends step out of the picture when the camera ends up inside them. Foes never do.
            v.dold = matches!(so, Sort::Spelare | Sort::Foljare | Sort::Vakt | Sort::Folk) && !g.ser.fientlig && gait::fills_view(eye, v.pos, so.def().h, v.dold);
            // A nearby resident turns towards the traveller. This only changes the local pose.
            let toward = mitt - v.pos;
            let face = if so == Sort::Ledare && toward.length_squared() < 3.2 * 3.2 {
                toward.x.atan2(toward.z)
            } else { g.r.yaw };
            let dy = (face - v.yaw + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
            if !v.bruk || v.arbete <= 0. { v.yaw += dy * (1.0 - (-dt * 12.0).exp()); }
            let fart = vec2(v.pos.x - forra.x, v.pos.z - forra.z).length() / dt.max(0.001);
            let (swing, cadence) = match g.ser.rider {
                Some(r) => gait::mounted(fart, r, g.r.lage()),
                None => stride(fart, so.def().h / 1.7),
            };
            v.gang += (swing - v.gang) * (1.0 - (-dt * 9.0).exp());
            v.fas = (v.fas + dt * cadence) % 6.2832; v.traffad -= dt; v.arbete -= dt;
            let lage = g.r.lage(); let mut pose = lage as u8 as f32; let fl = weathered(g.r.flaggor, v.pos, &s.rum, &self.cover, self.rainfall) + if v.traffad > 0.0 { 32.0 } else { 0.0 };
            let orrek = so == Sort::Slaggfadern && s.mote.as_ref().is_some_and(|m| m.oppen());
            if orrek { pose = 10.; }
            let boss_kna = so == Sort::Urandan && g.r.flaggor & flagga::STEL != 0; if boss_kna { pose = 9.0; }
            let mut hand = 0.0; let mut prog = 0.0;
            let mut raid_attack = None; let mut body = -1.;
            let leader = so.boss().then(|| so as usize - Sort::Slaggfadern as usize);
            if let Some((a, kvar)) = g.r.attack() {
                if so == Sort::Spelare || so == Sort::Foljare || so.def().attacker.is_empty() {
                    hand = 1.0 + (a % 3) as f32;
                    prog = 1.0 - (kvar / karna::strid::SLAGTID[a % 3]).clamp(0.0, 1.0);
                    if v.sista_attack != Some(a) { v.slag = 1.0; }
                } else if let Some(at) = so.def().attacker.get(a) {
                    hand = 4.0;
                    prog = 1.0 - (kvar / at.sikta).clamp(0.0, 1.0);
                    if let Some(b) = leader && !orrek && !boss_kna && g.r.hp > 0. {
                        if v.sista_attack != Some(a) { calls.push((ljud::LEADERS[b], g.r.pos + Vec3::Y * so.def().h * 0.7)); }
                        hand = (12 + b * 3 + a) as f32; v.slag = 1.;
                    } else if let Some(name) = ljud::life::mob(so) && v.sista_attack != Some(a) && g.r.hp > 0. { calls.push((name, g.r.pos + Vec3::Y * so.def().h * 0.7)); }
                    if g.ser.fientlig || matches!(so.def().lag, Lag::Vild) {
                        if so.boss() {
                            if !orrek && !boss_kna && g.r.hp > 0. { raid_attack = Some(at.form); }
                        } else if g.r.hp > 0. {
                            varn.push((at.form, g.r.pos, g.r.yaw, prog));
                        }
                    }
                }
                v.sista_attack = Some(a);
            } else if let (Some(b), Some(a), true) = (leader, v.sista_attack, v.slag > 0. && g.r.hp > 0. && !orrek && !boss_kna) {
                // Half a second to draw the weapon arm back after the blow.
                v.slag -= dt * 2.; hand = (12 + b * 3 + a) as f32; body = 1. - 0.2 * v.slag.max(0.);
            } else {
                v.sista_attack = None;
                // At peace they are heard now and then, each at its own time.
                if let Some(name) = ljud::life::mob(so) && g.r.hp > 0. && g.ser.rider.is_none() && v.pos.distance(mitt) < 60. && ljud::life::beat(s.tid(), dt, id as f32 % 97. * 0.41, 19. + (id % 7) as f32 * 2., false) {
                    calls.push((name, g.r.pos + Vec3::Y * so.def().h * 0.7));
                }
            }
            if g.r.flaggor & bitar::PARERAR != 0 { hand = 5.0; } else if g.r.flaggor & bitar::ATER != 0 { hand = 6.0; } else if v.arbete > 0.0 { hand = if v.bruk { 8.0 } else { 7.0 }; prog = 1.0 - v.arbete / verktyg::TID; }
            let verktyg = if matches!(hand as i32, 7 | 8) { v.redskap } else { g.r.verktyg() };
            // Amounts are kept private. Show the content to others only when it fills the tool.
            let val = matches!(so, Sort::Spelare | Sort::Foljare).then_some((verktyg, hand == 7.));
            if g.ser.rider.is_some() { pose = 8.0; }
            let (p, yaw, fas, gang, dold) = (v.pos, v.yaw, v.fas, v.gang, v.dold); let egen = pose + if hand < 12. { prog } else if body < 0. { prog * 0.8 } else { body }.clamp(0.0, 0.97); let fl = fl + 64.0 * hand; let hp = g.r.hp;
            let folk = match g.ser.lag { Lag::Folk(f) => f as usize, _ => 4 };
            // Sample a neutral road crew's district once, never mid-stride.
            let wardrobe = (so == Sort::Folk).then(|| *v.wardrobe.get_or_insert_with(|| kit::bybo(id, folk, g.r.pos)));
            if let Some(form) = raid_attack {
                // Place the strike at the reported position, independent of body interpolation.
                self.warn_raid(s, so, (form, g.r.pos, g.r.yaw, prog), &mut raid);
            }
            if dold || (hp <= 0.0 && !orrek && !matches!(so, Sort::Spelare | Sort::Foljare)) { continue; }
            n += 1;
            let (dr, va, ri) = (g.ser.drakt, g.ser.vapen, g.ser.rider);
            let vild = matches!(so.def().lag, Lag::Vild);
            let bar = s.back.as_ref().is_some_and(|b| b.bar_sten(id));
            let fl = if self.dra(s.mote.as_ref(), id, p, yaw) { 640. + fl % 64. } else { fl };
            match so {
                Sort::Spelare | Sort::Foljare => self.person(id, p, yaw, folk, dr, va, egen, fas, gang, fl, lage, ri, Some((0, g.look.calling(), -1)), bar, val),
                Sort::Vakt => self.person(id, p, yaw, folk, Sak::rustning(0, 0, 0).0, Sak::rustning(2, 1, 0).0, egen, fas, gang, fl, lage, None, Some((0, kit::species(id), -1)), false, None),
                Sort::Ledare if let Some(key) = kit::invanare(&g.ser.namn) => {
                    self.grupp(key).lagg(p,yaw,1.,[1.,1.,1.,(id % 89) as f32 / 89.],[fas,gang,egen,fl]);
                }
                Sort::Ledare if let Some((key, langd)) = kit::hantverkare(&g.ser.namn) => {
                    let lod = if self.fjarr(p) == 2000 { 2000 } else { 0 };
                    self.grupp(lod + key).lagg(p, yaw, langd, [1., 1., 1., (id % 89) as f32 / 89.], [fas, gang, egen, fl]);
                }
                Sort::Ledare => self.person(id, p, yaw, folk, Sak::rustning([0, 3, 2, 1, 1, 1][folk.min(5)], 0, 2).0, Sak::rustning([0, 3, 2, 1, 1, 1][folk.min(5)], 1, 1).0, egen, fas, gang, fl, lage, None, None, false, None),
                Sort::Folk if let Some((key, langd)) = wardrobe => {
                    let f = farg(FOLKFARG[folk.min(4)]);
                    let slump = (id.wrapping_mul(0x9E3779B97F4A7C15) >> 40) as f32 / 16777216.0;
                    let lod = if self.fjarr(p) == 2000 { 2000 } else { 0 };
                    self.grupp(lod + key).lagg(p, yaw, langd, [f[0], f[1], f[2], slump], [fas, gang, egen, fl]);
                }
                _ => { let f = if let Lag::Folk(f) = g.ser.lag { farg(FOLKFARG[f as usize % 5]) } else { farg(FOLKFARG[4]) }; let v = 0.92 + (id % 17) as f32 * 0.01; let c = if vild { [v, v, v, 0.5] } else { [f[0], f[1], f[2], 0.5] }; let yaw = if matches!(so, Sort::Byggmur | Sort::Byggport | Sort::Byggtorn | Sort::Byggsmedja | Sort::Hjartsten) { -g.r.yaw } else { yaw }; let slope = self.slope(p, lage); let size = if named_foe(&g.ser) { 1.35 } else { 1. }; let beast = self.grupp(hall_leader(&g.ser).map_or(300 + so as u32, |k| 340 + k)); beast.lagg(p, yaw, size, c, [fas, gang, egen, fl]); beast.on_slope(slope); }
            }
            // What burns, freezes and chokes shows in the air around it
            if p.distance(mitt) < 60.0 { let h = so.def().h; if g.r.flaggor & flagga::BRAND != 0 && self.moln.s.f() < dt * 45. { self.moln.eld(p + Vec3::Y * h * 0.4, so.def().r * 0.8); } if g.r.flaggor & flagga::BLOT != 0 && self.moln.s.f() < dt * 6.0 { self.moln.small(p + Vec3::Y * h * 0.5, 0x6fcaf0, 1, 1.0, 4.0, 0.07); } if matches!(so.def().lag, Lag::Kvav) && !so.boss() && self.moln.s.f() < dt * 3.0 { self.moln.kvav(p); } if so == Sort::Fro && self.moln.s.f() < dt * 8.0 { self.moln.stoft(p + Vec3::Y, 0xc8fff0, 0.7); } }
        }
        for (name, p) in calls { self.ljud(name, p); }
        // Myself
        if s.har {
            let j = self.jag; let p = mitt; let v = vec2(j.kropp.vel.x, j.kropp.vel.z).length(); let lage = j.kropp.lage;
            let u = self.visade.entry(s.id).or_insert(Visad { pos: p, yaw: j.kropp.yaw, fas: 0.0, gang: 0.0, traffad: -1.0, stor: false, arbete: 0., bruk: false, redskap: 0, slag: 0.0, sista_attack: None, dold: false, wardrobe: None });
            u.pos = p; let mal = if self.sista_ind.knappar & (knapp::PARERA | knapp::BRUKA) != 0 || u.slag > 0.0 { self.sista_ind.yaw } else { j.kropp.yaw };
            let dy = (mal - u.yaw + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
            if !u.bruk || u.arbete <= 0. { u.yaw += dy * (1.0 - (-dt * 18.0).exp()); }
            let (g, cadence) = if lage == Lage::Klattra {
                ((j.kropp.vel.length() / 2.5).min(1.0), 1.1 + j.kropp.vel.length() * 2.6)
            } else if let Some(r) = j.rider {
                gait::mounted(v, r, lage)
            } else { stride(v, 1.0) };
            u.gang += (g - u.gang) * (1.0 - (-dt * 12.0).exp());
            u.fas = (u.fas + dt * cadence) % 6.2832; u.traffad -= dt; u.arbete -= dt;
            if u.slag > 0.0 { u.slag -= dt; }
            if self.sista_ind.har(knapp::SLAG) && u.slag <= 0.0 && j.nere <= 0.0 && j.fast == 0 { let k = u.sista_attack.map_or(0, |k| (k + 1) % 3); u.sista_attack = Some(k); u.slag = karna::strid::SLAGTID[k]; self.hander.push(&vdict! { "typ" => "ljud", "namn" => "svep", "pos" => v3(p), "loud" => 1.0f32 }.to_variant()); }
            if u.slag < -0.5 { u.sista_attack = None; }
            u.slag = u.slag.max(-1.0); if u.slag <= 0.0 { u.slag -= dt; }
            let (mut hand, mut prog) = (0.0, 0.0); if u.slag > 0.0 { let k = u.sista_attack.unwrap_or(0); hand = 1.0 + k as f32; prog = 1.0 - u.slag / karna::strid::SLAGTID[k]; } else if self.sista_ind.har(knapp::PARERA) { hand = 5.0; } else if j.ater > 0.0 { hand = 6.0; } else if u.arbete > 0.0 { hand = if u.bruk { 8.0 } else { 7.0 }; prog = 1.0 - u.arbete / verktyg::TID; }
            let pose = if j.rider.is_some() { 8.0 } else { lage as u8 as f32 } + prog.clamp(0.0, 0.97); let fl = weathered(j.st.flaggor(), p, &s.rum, &self.cover, self.rainfall) + if u.traffad > 0.0 { 32.0 } else { 0.0 } + 64.0 * hand;
            let nr = if matches!(hand as i32, 7 | 8) { u.redskap } else { j.kit.valt };
            let fylld = nr.checked_sub(1).and_then(|i| j.kit.mangd.get(i as usize)).is_some_and(|&n| n > 0);
            let (yaw, fas, gang, dold) = (u.yaw, u.fas, u.gang, u.dold); self.sista_yaw = yaw;
            let (dr, va) = (s.mer.drakt.map_or(0, |d| d.0), s.mer.vapen.map_or(0, |d| d.0)); let folk = if s.mer.valt { s.mer.folk as usize } else { 4 };
            let fl = if !dold && self.dra(s.mote.as_ref(), s.id, p, yaw) { 640. + fl % 64. } else { fl };
            if !dold { self.person(s.id, p, yaw, folk, dr, va, pose, fas, gang, fl, lage, j.rider, Some((self.sjal, self.calling, self.craft)), s.back.as_ref().is_some_and(|b| b.bar_sten(s.id)), Some((nr, fylld))); }
            // By the second, not by the frame, or a fast computer hides the traveller in flames.
            if j.st.brand > 0.0 && self.moln.s.f() < dt * 45. { self.moln.eld(p + Vec3::Y * 0.5, 0.3); }
            // Landings and steps use the same material as the controller.
            if j.kropp.duns > 7.0 && self.forra_lage != Lage::Mark { self.ljud("landar", p); self.footfall(s, p, 5); }
            if lage == Lage::Glid && self.forra_lage != Lage::Glid { self.ljud("vinge", p); }
            if lage == Lage::Mark && v > 1.0 {
                if let Some(r) = j.rider.filter(|&r| gait::hoofed(r)) {
                    if let Some(hit) = gait::contact(r, yaw, fas, gang, cadence * dt) {
                        let at = p + hit.offset;
                        self.ljud(hit.sound, at);
                        self.footfall(s, at, usize::from(hit.hind && v > 4.));
                    }
                } else {
                    self.steg_ljud += cadence * dt;
                    if self.steg_ljud >= std::f32::consts::PI {
                        self.steg_ljud -= std::f32::consts::PI;
                        self.footfall(s, p, usize::from(v > 4.));
                    }
                }
            }
            if lage == Lage::Surf { self.moln.damm(p, 0xd8ccb0, 1.); }
            self.forra_lage = lage;
        }
        if matches!(s.rum, Rum::Varld) && !ar_under(mitt.y) { for (i, (vad, p, _, rot)) in vandrare(s.tid()).into_iter().enumerate() { if p.distance(mitt) > 1300.0 { continue; } let yaw = -rot + if vad == Vandrare::Berg { std::f32::consts::PI } else { std::f32::consts::PI }; let k = if vad == Vandrare::Berg { 202 } else { 203 }; let fas = ((s.tid() * if k == 202 { 0.55 } else { 0.9 } + i as f64) % std::f64::consts::TAU) as f32; self.grupp(k).lagg(p, yaw, 1.0, [1.0, 1.0, 1.0, 0.5], [fas, if k == 202 { 0.35 } else { 1.0 }, 0.0, 0.0]); } }
        if matches!(s.rum, Rum::Varld) && !ar_under(mitt.y) { self.ferries(s.tid(), mitt); }
        self.antal_figurer = n;
        for g in self.grupper.values_mut() { g.skicka(); }
        self.varningar(s, &varn, &raid);
    }
    /// Every attack is drawn on the ground before it lands. The shape fills when it is time.
    fn varningar(&mut self, s: &Session, v: &[warning::Strike], raid: &[warning::Strike]) {
        let Some(mut nod) = self.varning.clone() else { return };
        if v.is_empty() && raid.is_empty() { nod.set_visible(false); return; }
        let f = |x: i32, z: i32| s.falt.get(&(x, z)).copied(); let b = |_: u32| false; let o = s.omgivning(&[], &f, &b);
        let (mut p, mut c) = (vec![], vec![]);
        // A nearby crowd cannot displace a raid tell. In rooms split
        // the footprint at water, ice and climbable ledges.
        for &hit @ (form, m, yaw, prog) in raid.iter().chain(v.iter().take(24)) {
            if let Rum::Instans(room) = &s.rum
                && warning::floor(room, &o, hit, &mut p, &mut c) { continue; }
            let (r, halv) = warning_shape(form);
            let n = if matches!(form, Form::Ring { .. }) { 56 } else if halv > 1.0 { 28 } else { 12 };
            let k = if r > 15.0 { 14 } else { 6 };
            let q = |i: usize, j: usize| { let a = yaw - halv + 2.0 * halv * i as f32 / n as f32; let d = r * j as f32 / k as f32; let w = if matches!(form, Form::Strale { .. }) { 0.35 } else { 0.0 }; let sid = vec2(yaw.cos(), -yaw.sin()) * w * (i as f32 / n as f32 * 2.0 - 1.0); let x = m.x + a.sin() * d + sid.x; let z = m.z + a.cos() * d + sid.y; vec3(x, o.mark(vec3(x, m.y, z)).max(o.vatten(vec3(x, m.y, z))).clamp(m.y - 3.0, m.y + 3.0) + 0.12, z) };
            for i in 0..n { for j in 0..k { let (u0, u1) = (j as f32 / k as f32, (j + 1) as f32 / k as f32); let kant = |i: usize| if halv > 3.0 { 0.0 } else { (i as f32 / n as f32 * 2.0 - 1.0).abs() }; for (a, b, u) in [(i, j, u0), (i + 1, j, u0), (i + 1, j + 1, u1), (i, j, u0), (i + 1, j + 1, u1), (i, j + 1, u1)] { p.push(q(a, b)); c.push([u, kant(a), 0.0, prog]); } } }
        }
        if p.is_empty() { nod.set_visible(false); return; }
        nod.set_mesh(&rita::yta(&p, None, &c, None)); nod.set_visible(true);
    }
    /// Overlapping charts may carry the same cells at different heights.
    fn falten(&mut self, s: &Session) {
        let pa_o = matches!(s.rum, Rum::Varld) && karna::kropp::ground::sky_field(self.nu);
        let layer = if matches!(s.rum, Rum::Instans(_)) { 3u64 }
            else if pa_o { 2 } else { u64::from(ar_under(self.nu.y)) };
        let sum = s.falt.iter().fold((layer << 61) | s.falt.len() as u64, |a, (k, v)| a.wrapping_add((k.0 as u64).wrapping_mul(73856093) ^ (k.1 as u64).wrapping_mul(19349663) ^ (*v as u64 + 1).wrapping_mul(83492791)));
        if sum == self.falt_sum { return; } self.falt_sum = sum;
        let b = |_: u32| false; let f = |_: i32, _: i32| None; let o = s.omgivning(&[], &f, &b);
        let (mut p, mut c, mut ip, mut inn, mut ic) = (vec![], vec![], vec![], vec![], vec![]); let y0 = self.nu.y;
        for (&(x, z), &v) in &s.falt {
            let (x0, z0) = (x as f32 * RUTA, z as f32 * RUTA);
            let mut mitt = vec3(x0 + 1., y0, z0 + 1.);
            if pa_o { let Some(y) = o_yta(mitt.x, mitt.z) else { continue }; mitt.y = y; }
            let h = |dx: f32, dz: f32| {
                let q = vec3(x0 + dx * RUTA, y0, z0 + dz * RUTA);
                let m = if pa_o {
                    // Follow the slope at each corner. Clamp offshore corners
                    // to the cell center to keep the overlay on the island.
                    o_yta(q.x, q.z).unwrap_or(mitt.y)
                } else if matches!(s.rum, Rum::Instans(_)) { o.mark(mitt) } else { o.mark(q) };
                let water = o.vatten(q.with_y(m));
                vec3(q.x, surface::top(m, water, v == Falt::Is), q.z)
            };
            let k = [h(0.0, 0.0), h(1.0, 0.0), h(1.0, 1.0), h(0.0, 1.0)];
            // Island meshes have a 3 cm visual offset above their relief.
            let bias = Vec3::Y * if pa_o { 0.06 } else if layer == 0 && streets::paved(vec2(mitt.x, mitt.z)) { 0.09 } else { 0.02 };
            // Which sides run on into the same kind. The shader feathers the rest.
            let beside = [(x, z - 1), (x + 1, z), (x, z + 1), (x - 1, z)].map(|c| s.falt.get(&c) == Some(&v));
            let joined = surface::sides(beside);
            // Ice on water is a slab to stand on. On land it is a skin of frost.
            let film = v == Falt::Is && o.vatten(mitt) <= o.mark(mitt);
            match v {
                Falt::Is if film => for i in surface::FACE { ip.push(k[i] + bias); inn.push(Vec3::Y); ic.push([surface::UV[i][0], surface::UV[i][1], joined, 0.]); }
                Falt::Is => { let e = bias; for i in surface::FACE { ip.push(k[i] + e); inn.push(Vec3::Y); ic.push([0.72, 0.9, 1.0, 1.0]); } for i in 0..4 { let j = (i + 1) % 4; if beside[i] { continue; } let n = [vec3(0.0, 0.0, -1.0), Vec3::X, Vec3::Z, vec3(-1.0, 0.0, 0.0)][i]; let l = Vec3::Y * 0.25; for q in [k[i] + e, k[i] - l, k[j] - l, k[i] + e, k[j] - l, k[j] + e] { ip.push(q); inn.push(n); ic.push([0.55, 0.8, 0.95, 1.0]); } } }
                Falt::Kol | Falt::Blott | Falt::Eld => { let t = match v { Falt::Kol if matches!(s.rum, Rum::Varld) && karna::kropp::ground::lava_cell(&self.varld, mitt) => 1.0, Falt::Kol => 0.5, Falt::Eld => 0.6, _ => 0.3 }; for i in surface::FACE { p.push(k[i] + bias); c.push([surface::UV[i][0], surface::UV[i][1], joined, t]); } }
                _ => {}
            }
        }
        if let Some(n) = &mut self.faltyta { n.set_mesh(&rita::yta(&p, None, &c, None)); } if let Some(n) = &mut self.isyta { n.set_mesh(&rita::yta(&ip, Some(&inn), &ic, None)); }
    }
    fn near_lights(&mut self, lights: &mut [(f32, Vec3, u32, f32)], enclosed: bool) {
        use godot::classes::light_3d::Param;
        lights.sort_by(|a, b| a.0.total_cmp(&b.0));
        let dark = self.dark;
        for (i, l) in self.lampor.iter_mut().enumerate() {
            let Some(&(d, q, c, r)) = lights.get(i).filter(|light| light.0 < 60.) else {
                l.set_visible(false);
                continue;
            };
            let f = farg(c);
            let power = if r == streets::SIGN_RANGE {
                2.85 * ((14. - d) / 5.).clamp(0.,1.)
            } else if r == streets::LAMP_RANGE {
                // Turned down by day, when the windows do the work.
                if dark { 2.3 } else { 1.1 }
            } else {
                (2.2 + (self.tid * 9.0 + i as f32 * 2.0).sin() * 0.25) * if enclosed { 1.4 } else if dark { 2.1 } else { 1.0 }
            };
            l.set_visible(true);
            l.set_position(v3(q));
            l.set_color(Color::from_rgb(f[0], f[1], f[2]));
            l.set_param(Param::RANGE, r);
            l.set_param(Param::ENERGY, power);
        }
    }

    /// One room at a time is darker away from its windows, and its lamp lights it.
    fn roomlight(&mut self, house: Option<&towns::Building>, p: Vec3, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
        let mut server = RenderingServer::singleton();
        let Some(h) = house else {
            server.global_shader_parameter_set("room_size", &Vector4::ZERO.to_variant());
            return;
        };
        server.global_shader_parameter_set("room_at", &Vector4::new(h.pos.x, h.pos.y, h.pos.z, h.yaw).to_variant());
        server.global_shader_parameter_set("room_size", &Vector4::new(h.hx, h.hz, h.floors as f32 * towns::STOREY, 1.).to_variant());
        let floor = ((p.y - h.pos.y + 0.3) / towns::STOREY).clamp(0., h.floors.saturating_sub(1) as f32) as u8;
        if (self.room.0, self.room.1) != (h.seed, floor) {
            self.room = (h.seed, floor, modeller::towns::lamplight(h, floor));
        }
        if let Some(q) = self.room.2 {
            lights.push((p.distance(q), q, 0xffdcb6, streets::LAMP_RANGE));
        }
    }

    /// Flames and light from every hearth that somebody keeps.
    fn hearthlight(&mut self, eye: Vec3, dt: f32, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
        if self.dark {
            streets::village::lanterns(eye, lights);
        }
        let indoors = self.neighbours.hearths.iter().map(|&at| (at, at + Vec3::Y * 0.9));
        for (at, glow) in indoors.chain(streets::village::ovens(eye)) {
            let d = at.distance(eye);
            // shortcut: no shadows, so the glow reaches a neighbour's wall. Give it a room box when rooms get reflection probes
            lights.push((d, glow, 0xff8636, 13.));
            if d < 20. && self.moln.s.f() < dt * 14. {
                self.moln.eld(at - Vec3::Y * 0.2, 0.14);
            }
        }
    }
    fn flames(&mut self, fires: &[(Vec3, f32)], p: Vec3, dt: f32, lights: &mut Vec<(f32, Vec3, u32, f32)>) {
        for (q, r) in fires { let d = q.distance(p); if d < 60.0 && self.moln.s.f() < dt * if d < 25.0 { 26.0 } else { 10.0 } { self.moln.eld(*q + Vec3::Y * 0.15, *r); } lights.push((d, *q + Vec3::Y * 1.0, 0xff9a4a, 15.0)); }
    }
    /// Fires, steam clouds, lamps, updrafts and whatever floats in the air.
    fn omgivning(&mut self, s: &Session, p: Vec3, kam: Vec3, dt: f32) {
        let mut ljus: Vec<(f32, Vec3, u32, f32)> = vec![];
        let i_rum = matches!(s.rum, Rum::Instans(_)); let under = !i_rum && ar_under(p.y); let b = |_: u32| false; let f = |_: i32, _: i32| None; let o = s.omgivning(&[], &f, &b);
        let mut eldar: Vec<(Vec3, f32)> = vec![]; let mut vind = vec![];
        let a = karna::varld::andning(s.tid());
        match &s.rum {
            Rum::Instans(i) => hall_lights(i, p, &mut eldar, &mut ljus),
            Rum::Varld => self.varld.objekt_nara(p, 70.0, |x| { let d = x.pos.distance(p); match x.sort {
                Objekt::Lager => {
                    eldar.push((x.pos, 0.4 * x.s));
                    if d < 68.0 && !s.borta.contains(&x.id) {
                        if let Some(groups) = &mut self.partiklar {
                            effekter::campfire_draft(groups, x, kam, s.tid(), self.kvalitet == 0);
                        }
                    }
                }
                Objekt::Glodlok => ljus.push((d, x.pos + Vec3::Y * 1.3, 0xffb84a, 14.0)), Objekt::Kristall => ljus.push((d + 12.0, x.pos + Vec3::Y, 0x7fc8f0, 8.0)), Objekt::Askvaxt => ljus.push((d + 14.0, x.pos + Vec3::Y * 1.8, 0xc08bff, 6.0)), Objekt::Andhal if a > 0.05 => vind.push((x.pos, 2.4 * x.s, 15.0 * a)), Objekt::Hydda => ljus.push((d + 20.0, x.pos + Vec3::Y * 1.8, 0xffcf80, 9.0)), _ => {} } }),
        }
        if let Some(groups) = &mut self.partiklar {
            self.moln.river_cues(groups, p, kam, s, self.kvalitet == 0, self.reduced_motion);
        }
        if !i_rum && !under {
            for (vent, flow) in expanse::landings::steam(p, s.tid()) {
                if vent.distance(p) < 65. && self.moln.s.f() < dt * 18. * flow {
                    self.moln.anga(vent, 0.66);
                    self.moln.uppvind(vent, 1.15, 3.8 * flow);
                }
            }
        }
        self.flames(&eldar, p, dt, &mut ljus);
        for (q, r, k) in vind { if q.distance(p) < 55.0 && self.moln.s.f() < dt * 22.0 { self.moln.uppvind(q, r, k); } }
        let sky = !i_rum && karna::kropp::ground::sky_field(p);
        let rutor: Vec<((i32, i32), Falt)> = s.falt.iter().map(|x| (*x.0, *x.1)).collect(); let tat = (240.0 / rutor.len().max(1) as f32).min(1.0);
        for ((x, z), v) in rutor { let m = vec3(x as f32 * RUTA + 1.0, p.y, z as f32 * RUTA + 1.0); let d = vec2(m.x - p.x, m.z - p.z).length(); if d > 65.0 || !matches!(v, Falt::Eld | Falt::Anga | Falt::Kvav) { continue; } let y = if sky { let Some(y)=o_yta(m.x,m.z) else {continue}; y } else {o.mark(m)}; let q = vec3(m.x, y.max(o.vatten(m)), m.z); let t = self.moln.s.f(); match v { Falt::Eld => { if t < dt * 22.0 * tat { self.moln.eld(q, 0.9); } ljus.push((d + 3.0, q + Vec3::Y, 0xff7a2a, 11.0)); } Falt::Anga => if t < dt * 7.0 * tat { self.moln.anga(q, 1.0); }, _ => if t < dt * 4.0 * tat { self.moln.kvav(q); } } }

        if !i_rum && !under { streets::spill(p, &mut ljus); }
        self.roomlight(if i_rum { None } else { streets::room(p) }, p, &mut ljus);
        if !i_rum { self.hearthlight(kam, dt, &mut ljus); }
        self.near_lights(&mut ljus, i_rum || under);
        // Outside the eaves the rain stays visible even when the traveller
        // takes shelter. Share the local cover mask with the ground shader.
        self.rainfall = if s.har && !i_rum { karna::kropp::ground::rain(p, s.tid()) } else { 0. };
        // Snow and ash lie on travellers too, so their roofs count in any weather.
        let land = if i_rum { Vector4::ZERO } else { self.climate(v3(p)) };
        // Peat holds a shower longest. While it does, dry ground under a roof has to show.
        if self.rainfall > 0. || land.x.max(land.z) > 0.35 || (s.har && !i_rum && karna::kropp::ground::standing(Mark::Torv, p, s.tid()) > 0.) {
            let removed = |id| s.borta.contains(&id);
            let scene = s.omgivning(&[], &f, &removed);
            self.cover.update(&scene, p);
        }
        // Windborne seeds, ash, snow and spores.
        let q = vec2(p.x, p.z); let w = pragel(q); let t = self.moln.s.f(); let nara = kam.lerp(p, 1.6);
        if !i_rum && t < dt * 9.0 { let c = if under { 0x9affd8 } else if w[0] > 0.4 { 0xff9a5a } else if w[2] > 0.4 { 0xffffff } else if w[3] > 0.4 { 0xe0b8ff } else { 0xfff4c0 }; self.moln.stoft(nara + Vec3::Y * 2.0, c, 13.0); if w[2] > 0.4 && !under { for _ in 0..5 { self.moln.stoft(nara + Vec3::Y * 4.0, 0xffffff, 15.0); } } } else if i_rum && t < dt * 5.0 { self.moln.stoft(p + Vec3::Y * 2.0, 0xe8dcc0, 9.0); }
        let _ = mjuk;
    }
    fn partikelsteg(&mut self, dt: f32) {
        let v = self.s.as_ref().map_or(Vec2::ZERO, |s| karna::varld::vind(self.nu, s.tid())); self.moln.steg(dt, vec3(v.x, 0.0, v.y));
        if let Some((a, b)) = &mut self.partiklar { for p in &self.moln.p { let t = p.t / p.liv; let r = p.r0 + (p.r1 - p.r0) * t; let alfa = p.farg[3] * (1.0 - t) * (t * 9.0).min(1.0); let g = if p.ljus { &mut *b } else { &mut *a }; g.lagg(p.pos, 0.0, r, [p.farg[0], p.farg[1], p.farg[2], alfa], [p.form, t, p.fart.x * 0.1, p.fart.y * 0.1]); } a.skicka(); b.skicka(); }
    }
}


// Tufts grow right up to the edge of the walks that gard.gd paves.
fn bar_stig(q: Vec2) -> bool {
    if (q.y - 7.).abs() < 1.76 || (q.x + 5.).hypot(q.y - 10.) < 2.45
        || (q.x + 5.).hypot(q.y + 3.) < 2.4 { return true; }
    let p = q + vec2(OAR[0].0, OAR[0].1);
    karna::gard::paths().iter().any(|(row, width)| {
        let reach = *width as f32 * 0.405 + 0.12;
        row.iter().any(|a| a.distance_squared(p) < reach * reach)
    })
}

fn kartblad(n: i32, relief: fn(usize) -> Vec<u8>) -> Option<Gd<Image>> {
    if !(1..=1024).contains(&n) { return None; }
    let d = relief(n as usize);
    Image::create_from_data(n, n, false, image::Format::RGB8, &PackedByteArray::from(d.as_slice()))
}

/// The island outline follows the walkable shoreline. Sample terrain colours
/// inland from the rim with the same north-west light as the rest of the map.
fn okort(i: usize) -> VarDictionary {
    let (x, z, _, _) = OAR[i];
    let mut strand = PackedVector2Array::new();
    let mut ton = PackedColorArray::new();
    for steg in 0..24 {
        let v = Vec2::from_angle(std::f32::consts::TAU * steg as f32 / 24.);
        let q = v * strandradie(i, v);
        let p = q * 0.65;
        let [r, g, b, _] = terrang::markfarg(o_marktyp(i, p), x + p.x, z + p.y);
        let ljus = 0.78 - (v.x + v.y) * 0.17;
        strand.push(Vector2::new(q.x, q.y));
        ton.push(Color::from_rgb(r * ljus, g * ljus, b * ljus));
    }
    let galler: PackedVector2Array = vindbrunn(i).into_iter().chain(bryggbrunn(i))
        .map(|p| Vector2::new(p.x, p.z)).collect();
    vdict! { "strand" => &strand, "ton" => &ton, "galler" => &galler }
}

/// Only public destinations. Preserve elevation when a town lies below
/// an island. Draw each shared stretch of an air route once.
fn kartografi() -> VarDictionary {
    let mut streck = std::collections::BTreeSet::new();
    for led in FLYGLEDER {
        for par in led.windows(2) { streck.insert((par[0].min(par[1]), par[0].max(par[1]))); }
    }
    let leder: VarArray = streck.into_iter().map(|(a, b)| varray![a as i32, b as i32].to_variant()).collect();
    let oar: VarArray = OAR.iter().enumerate().map(|(i, &(x, z, y, r))| {
        let story = karna::island_life::island_story(i);
        let (cost, count, goods) = karna::proto::barter_terms(i).expect("charted trade");
        let account = vdict! {
            "worker" => story.worker, "work" => story.work, "line" => story.line,
            "give" => cost.0 as i32, "count" => count as i32, "receive" => goods.0 as i32,
        };
        varray![story.name, Vector2::new(x, z), y, r, &okort(i), &account].to_variant()
    }).collect();
    let kust: VarArray = YTTRE.iter().map(|ort| {
        let q = |p: Vec2| Vector2::new(p.x, p.y);
        varray![ort.ort, q(ort.mitt), ort.land, ort.leder[0], q(ort.mal(0)), ort.leder[1], q(ort.mal(1))].to_variant()
    }).collect();
    let mut places: VarArray = karna::varld::cairnfall::PLACES.iter().map(|&(name, p, radius)| {
        varray![name, Vector2::new(p.x, p.y), radius, YTTRE[4].land].to_variant()
    }).collect();
    let xy = |p:Vec3| Vector2::new(p.x,p.z);
    let moor = &wards::all()[0];
    for (name, p, radius) in [
        ("The High Moor", moor.point(-104., -8.), 55.),
        ("The Watchman's Rest", moor.point(-104., -100.), 14.),
    ] {
        places.push(&varray![name,xy(p),radius,YTTRE[0].land].to_variant());
    }
    let salt = &wards::all()[3];
    for (name, p, radius) in [
        ("The Salt Steps", salt.point(-96., 4.), 55.),
        ("The Returning Inn", salt.point(-96., -99.), 14.),
    ] {
        places.push(&varray![name,xy(p),radius,YTTRE[3].land].to_variant());
    }
    let pear = &wards::all()[8];
    for (name, p, radius) in [
        ("The Graft Court", pear.point(98., 8.), 48.),
        ("The Keeper's Rest", pear.point(83., -40.), 14.),
    ] {
        places.push(&varray![name,xy(p),radius,YTTRE[8].land].to_variant());
    }
    let loom = OAR[179];
    let shelf = vec2(-132., -104.);
    let ledge = vec3(loom.0 + shelf.x, loom.2 + o_relief(179,shelf), loom.1 + shelf.y);
    let yards: VarArray = wards::all().iter().map(|w| {
        let d = wards::district(w.index);
        let h = w.screen();
        let p = w.yard();
        vdict! {
            "name" => d.yard, "site" => v3(p), "back" => Vector2::new(w.back.x,w.back.y),
            "height" => h.y1-p.y, "screen" => format!("{:?}", d.screen),
            "mount" => d.mount.def().namn[1], "flock" => format!("{:?}", d.flock),
            "people" => REGION[d.people as usize].folk[1], "hall" => wards::estates()[w.index][0].name(),
        }.to_variant()
    }).collect();
    // Put the drovers' cloths on opposite verges. Keep the centre of each
    // real pass clear, even when the path banks steeply towards the sea.
    let reins: VarArray = karna::uppdrag::saddle::passes().iter().map(|gate| {
        let root = |side: f32| {
            let q = vec2(gate.point.x, gate.point.z) + gate.verge * side * karna::uppdrag::saddle::HALF_WIDTH;
            v3(vec3(q.x, hojd(q.x, q.y), q.y))
        };
        varray![gate.theme as i32, root(-1.), root(1.)].to_variant()
    }).collect();
    let cuts: VarArray = vaults::CUTS.iter().map(|cut| {
        let q = cut.centre;
        let axis = cut.axis();
        varray![cut.name, Vector3::new(q.x,cut.bed,q.y), Vector3::new(axis.x,0.,axis.y)].to_variant()
    }).collect();
    let rescue_lines: VarArray = rescue::sites().iter().map(|site| {
        varray![v3(site.pos), v3(site.facing())].to_variant()
    }).collect();
    let ward_centres: VarArray = wards::all().iter().map(|w|v3(w.point(0.,0.)).to_variant()).collect();
    let estates:VarArray=wards::estates().iter().map(|lots|{
        let cluster:VarArray=lots.iter().map(|l|{
            varray![l.id as i64,l.theme as i32,l.kind as i32,v3(l.centre),
                Vector2::new(l.back.x,l.back.y),l.width,l.depth,l.height].to_variant()
        }).collect();
        cluster.to_variant()
    }).collect();
    let mut crossings=VarArray::new();
    let mut details=VarArray::new();
    for w in wards::all(){
        let at=w.point(0.,0.);
        places.push(&varray![w.name,xy(at),68.,YTTRE[w.index].land].to_variant());
        details.push(&varray![w.name,xy(at),at.y,w.index as i32].to_variant());
        if let Some((deck,width,length))=w.span(){
            crossings.push(&varray![w.index as i32,v3(deck),Vector2::new(w.back.x,w.back.y),width,length].to_variant());
        }
    }
    let mut streams=VarArray::new();
    for r in rivers::all(){
        let nodes:VarArray=r.nodes.iter().map(|p|xy(*p).to_variant()).collect();
        streams.push(&nodes.to_variant());
        // Put the bearing in the tidal reach where the current opens
        // into the sea. The final control point itself is offshore.
        for (name,p) in [(r.source,r.nodes[0]),(r.mouth,karna::uppdrag::waterline::mouth(r))] {
            places.push(&varray![name,xy(p),26.,r.name].to_variant());
            details.push(&varray![name,xy(p),p.y,r.index as i32].to_variant());
        }
        let p=r.nodes[5];
        places.push(&varray![r.name,xy(p),32.,YTTRE[r.index].land].to_variant());
    }
    let banks: VarArray = strand::islands().iter().map(|a| {
        let t = a.centre;
        let pos = Vector2::new(t.x,t.y);
        places.push(&varray![a.name,pos,118.,YTTRE[a.index].land].to_variant());
        varray![a.name,pos,hojd(t.x,t.y),a.index as i32].to_variant()
    }).collect();
    let waterlines: VarArray = rivers::all().iter().map(|r| {
        let course: VarArray = r.nodes.iter().map(|p|v3(*p).to_variant()).collect();
        let times = PackedFloat32Array::from(r.drift_times().as_slice());
        varray![r.index as i32,&course,&times].to_variant()
    }).collect();
    let far: VarArray = expanse::reach::SIGHTS.iter().enumerate().map(|(i,&(name, q))| {
        let station = expanse::deep::SIGHTS.iter().position(|s| s.1 == q);
        let cave = station.map_or(name, |n| expanse::deep::SIGHTS[n].0);
        let vector = |p: Vec2| Vector2::new(p.x,p.y);
        let deep_axis = station.map_or(Vec2::NEG_Y, expanse::deep::chamber_bearing);
        let bearings = varray![vector(expanse::prospect::bearing(i)),
                                vector(expanse::sky::bearing(q)),vector(deep_axis)];
        let y = o_yta(q.x,q.y).expect("a sky landing for each outer survey stop");
        varray![name, Vector2::new(q.x,q.y), surface_floor(q.x,q.y), y, under_floor(q.x,q.y),
                expanse::sky::SIGHTS[i], cave, &bearings, vector(expanse::sky::approach(q)), &soundings::stops(i,station)].to_variant()
    }).collect();
    let deep: VarArray = karna::varld::deep_sites().iter().map(|site| {
        varray![site.name, Vector2::new(site.landmark.x, site.landmark.z), site.landmark.y].to_variant()
    }).collect();
    let lifts: VarArray = regional_lifts().iter().chain(outer_lifts()).map(|lift|
        varray![lift.name, Vector2::new(lift.bottom.x, lift.bottom.z), lift.bottom.y].to_variant()
    ).collect();
    let pool = inkwell::shoal();
    let roots: VarArray = [(-6., 0.), (4., -2.), (2., 2.)].map(|(x, z)| {
        let (x, z) = (pool.x + x, pool.z + z);
        v3(vec3(x, hojd_under(x, z), z)).to_variant()
    }).into_iter().collect();
    let marks: VarArray = inkwell::ford_marks().into_iter().map(|p| v3(p).to_variant()).collect();
    let kaj = hissar()[1].1;
    // Source shelter and combat boundaries from the same rules as the server.
    vdict! {
        "world_half" => HALF_WORLD, "far_places" => &far,
        "reach_places" => &places, "ward_centres" => &ward_centres, "estates" => &estates,
        "banks" => &banks, "waterlines" => &waterlines, "yards" => &yards, "loom_shelf" => v3(ledge),
        "rescue_lines" => &rescue_lines, "cuts" => &cuts,
        "bridle_posts" => &reins, "crossings" => &crossings, "chart_details" => &details, "streams" => &streams,
        "shoal" => v3(pool), "sounder" => v3(inkwell::sounder()), "reef_roots" => &roots, "ford_marks" => &marks,
        "kust" => &kust, "oar" => &oar, "leder" => &leder, "deep_sites" => &deep, "regional_lifts" => &lifts,
        "kaj" => v3(kaj), "spegel" => hojd_under(0., 0.),
        "byfred" => BY_FRED, "lafred" => karna::strid::LA_FRED,
        "krig" => KRIG_R, "ficka" => FICKA_R,
    }
}

/// The Underfold shows ground elevations without private discoveries.
fn djupkarta(n: usize) -> Vec<u8> {
    let mut bild = Vec::with_capacity(n * n * 3);
    let steg = 8000. / n as f32;
    let mut forra = vec![UNDER; n];
    for j in 0..n {
        let mut vanster = UNDER;
        for (i, ovan) in forra.iter_mut().enumerate() {
            let h = hojd_under(i as f32 * steg - 4000., j as f32 * steg - 4000.);
            let ljus = (((*ovan + vanster) * 0.5 - h) / steg).clamp(-0.5, 0.5);
            let f = ((h - UNDER) * 0.013 + 0.6 + ljus).clamp(0., 1.);
            bild.extend([(31. + 33. * f) as u8, (32. + 86. * f) as u8, (59. + 66. * f) as u8]);
            *ovan = h;
            vanster = h;
        }
    }
    bild
}

/// The ground as drawn, in the layer that `at` is in.
fn drawn_floor(world: &Varld, at: Vec3, x: f32, z: f32) -> f32 {
    match towns::Layer::at(at) {
        towns::Layer::Drift => o_yta(x, z).unwrap_or(f32::MIN),
        layer => world.hojd(x, z, layer == towns::Layer::Under),
    }
}

// Angular stride frequency, in radians/s. A five km/h walk takes just
// under two steps per second. Shorter animals need more steps per metre.
fn stride(speed: f32, scale: f32) -> (f32, f32) {
    let v = speed / scale.max(0.7);
    let cadence = (4.0 + 1.35 * v).min(14.);
    let swing = (v / (0.53 * cadence)).min(1.45);
    (swing, cadence)
}
