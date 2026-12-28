//! Optional network trials. Only the inputs of the logged-in robot players
//! change. Companions, room state, inventories and server rules are untouched.
//!
//! --g07                  observe the ordinary party
//! --material water|ice   Bellfoundry, gather and throw this coolant only
//! --without bottle|scoop Crucible, walk to an alternative if a tool is missing
use super::Robot;
use crate::{arg, flagga};
use karna::data::{Sort, egenskaper};
use karna::instans::Rum;
use karna::kemi::El;
use karna::kropp::{Indata, knapp};
use karna::mote::{Grepp, Vad};
use karna::proto::{Hande, TillKlient};
use karna::session::Session;
use karna::strid::hamta_material;
use karna::{Vec3, vec2};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Mode {
    Control,
    Material(El),
    Without(El),
}

fn other(el: El) -> El {
    match el {
        El::Vatten => El::Kold,
        El::Kold => El::Vatten,
        _ => unreachable!("only the two coolants are interchangeable"),
    }
}

impl Mode {
    fn excluded(self) -> Option<El> {
        match self {
            Self::Control => None,
            Self::Without(tool) => Some(tool),
            Self::Material(material) => Some(other(material)),
        }
    }

    fn label(self) -> &'static str {
        match self {
            Self::Control => "control",
            Self::Material(El::Vatten) => "water",
            Self::Material(_) => "ice",
            Self::Without(El::Vatten) => "without-bottle",
            Self::Without(_) => "without-scoop",
        }
    }
}

pub(super) fn options(room: usize, n: usize, companions: u8) -> Result<Option<Mode>, &'static str> {
    let value = |key| flagga(key).then(|| arg(key).unwrap_or_default());
    let mode = match (
        value("--material").as_deref(),
        value("--without").as_deref(),
    ) {
        (None, None) if !flagga("--g07") => return Ok(None),
        (None, None) => Mode::Control,
        (Some("water"), None) => Mode::Material(El::Vatten),
        (Some("ice"), None) => Mode::Material(El::Kold),
        (None, Some("bottle")) => Mode::Without(El::Vatten),
        (None, Some("scoop")) => Mode::Without(El::Kold),
        _ => return Err("choose --material water|ice or --without bottle|scoop separately"),
    };
    match (room, n, companions, mode) {
        (0, 5, 0, Mode::Control | Mode::Material(_))
        | (0, 1, 4, Mode::Control | Mode::Material(_))
        | (4, 8 | 16, 0, Mode::Control | Mode::Without(_)) => Ok(Some(mode)),
        _ => Err(
            "Bellfoundry needs 5 players or 1 + 4 companions, Crucible needs 8 or 16 players with no companions. Check the room and trial option.",
        ),
    }
}

#[derive(Default)]
struct Counts {
    fills: [usize; 5],
    throws: [usize; 5],
    blocked_fill: usize,
    blocked_use: usize,
    grips: usize,
    wet: bool,
    cold: bool,
    jammed: bool,
    peak_grips: usize,
    companion_peak: usize,
}

impl Counts {
    // Own events have alias zero. Counting every event received by each
    // observer would multiply the number of throws by the party size.
    fn event(&mut self, message: &TillKlient) {
        match message {
            TillKlient::Hande(Hande::Fyllde {
                alias: 0,
                el: Some(el),
            }) => self.fills[*el as usize] += 1,
            TillKlient::Hande(Hande::Puff { alias: 0, el, .. }) => self.throws[*el as usize] += 1,
            _ => {}
        }
    }
}

pub(super) struct Trial {
    mode: Mode,
    counts: Counts,
    fetching: u8,
    holding: bool,
    cooling: u32,
}

impl Trial {
    pub(super) fn new(mode: Mode) -> Self {
        Self {
            mode,
            counts: Counts::default(),
            fetching: 0,
            holding: false,
            cooling: 0,
        }
    }

    pub(super) fn observe(&mut self, session: &Session) {
        for message in &session.ut {
            self.counts.event(message);
        }
        let Some(m) = session.mote else { return };
        let c = &mut self.counts;
        if let Vad::Vagn(cart) = m.vad {
            c.wet |= cart.axel_st.blot > 0.;
            c.cold |= cart.axel_st.kyla > 0.;
            c.jammed |= cart.kilad;
        }
        c.peak_grips = c.peak_grips.max(m.hallna());
        c.companion_peak = c
            .companion_peak
            .max(m.hand.iter().filter(|id| **id >> 62 == 1).count());
        let holding = m.haller(session.id).is_some();
        self.counts.grips += usize::from(holding && !self.holding);
        self.holding = holding;
    }

    // One decision per 0.1 s. Held inputs and network retries are not counted
    // as additional attempts. The server independently checks hand and source.
    pub(super) fn decide(&mut self, s: &Session, input: &mut Indata) {
        let Some(excluded) = self.mode.excluded() else {
            return;
        };
        let replacement = other(excluded);
        if input.har(knapp::FYLL) && source(s, *input) == Some(excluded) {
            input.knappar &= !knapp::FYLL;
            self.counts.blocked_fill += 1;
            if self.fetching == 0 {
                self.fetching = 150;
            }
        }
        if input.har(knapp::BRUKA) && s.jag.kit.i_hand() == Some(excluded) {
            input.knappar &= !knapp::BRUKA;
            self.counts.blocked_use += 1;
        }
        // Near a snow bank a moving hand may reach the next tile before
        // the request arrives. Stop and re-check the real source first.
        if input.har(knapp::FYLL) && s.jag.kropp.vel.length() > 0.35 {
            *input = Indata {
                yaw: input.yaw,
                ..Default::default()
            };
        }
        if matches!(self.mode, Mode::Material(_))
            && let Some(action) = self.cool_axle(s, replacement, *input)
        {
            *input = action;
            return;
        }
        if s.jag.nere > 0. || self.holding || s.jag.kit.har(replacement) {
            self.fetching = 0;
        }
        if self.fetching == 0 {
            return;
        }
        self.fetching -= 1;
        if input.har(knapp::RULLA | knapp::PARERA | knapp::SLAG | knapp::ANVAND) {
            return;
        }
        if let Some(mut action) = fetch(s, replacement) {
            // A fill requires a fresh press after a lost response.
            if self.fetching % 2 == 0 {
                action.knappar &= !knapp::FYLL;
            }
            *input = action;
        } else {
            self.fetching = 0;
        }
    }

    // Before undoing the knot, the player who reaches the post walks to
    // the opposite side of the axle. A frontal throw can hit the rope.
    // Wait for the replicated material state rather than counting a miss.
    fn cool_axle(&mut self, s: &Session, el: El, input: Indata) -> Option<Indata> {
        let m = s.mote?;
        let p = s.jag.kropp.pos;
        let confirmed = if el == El::Vatten {
            self.counts.wet
        } else {
            self.counts.cold
        };
        if !m.bunden() || confirmed || self.holding || s.jag.nere > 0. {
            self.cooling = 0;
            return None;
        }
        if self.cooling == 0
            && !(input.har(knapp::ANVAND) && m.grepp(s.id, p) == Some(Grepp::Lossa))
        {
            return None;
        }
        self.cooling += 1;
        if !s.jag.kit.har(el) {
            let mut action = fetch(s, el)?;
            if self.cooling % 2 == 0 {
                action.knappar &= !knapp::FYLL;
            }
            return Some(action);
        }
        let (axle, _) = m.axel()?;
        let speed = karna::verktyg::bana(el, egenskaper(s.mer.drakt, s.mer.vapen).rackvidd).0;
        let (spot, mut action) = throw_line(axle, speed);
        // Slow the approach before aiming. At network latency a full-speed
        // change of direction can oscillate either side of the throwing spot.
        let delta = vec2(spot.x - p.x, spot.z - p.z);
        if delta.length() > 0.045 {
            let dir = if delta.length() > 3. {
                route(s, spot)?
            } else {
                (delta * 0.38).clamp_length_max(1.)
            };
            return Some(Indata {
                dir,
                ..Default::default()
            });
        }
        if self.cooling % 6 == 1 && s.jag.kropp.vel.length() < 0.35 {
            action.knappar = if s.jag.kit.i_hand() == Some(el) {
                knapp::BRUKA
            } else {
                knapp::BYT
            };
        }
        Some(action)
    }
}

// Approach from the open side of the cart. Account for the offset of
// the throwing hand and the fall over two simulation steps. Aim just
// short of the timber side, where the end of the axle is exposed.
fn throw_line(axle: Vec3, speed: f32) -> (Vec3, Indata) {
    let flight = 2. * karna::DT;
    let pitch = ((-0.34 + 0.5 * karna::kropp::G * flight * flight) / (speed * flight)).asin();
    let action = Indata {
        yaw: std::f32::consts::PI,
        pitch,
        ..Default::default()
    };
    let hand = karna::verktyg::grepp(Vec3::ZERO, action.sikte());
    let contact = axle + Vec3::new(-0.15, 0., 1.045);
    let spot = contact - hand - action.sikte() * (speed * flight)
        + Vec3::Y * (0.5 * karna::kropp::G * flight * flight);
    (spot, action)
}

fn source(s: &Session, action: Indata) -> Option<El> {
    let obstacles = s.hinder();
    let field = |x, z| s.falt.get(&(x, z)).copied();
    let gone = |id| s.borta.contains(&id);
    let place = s.omgivning(&obstacles, &field, &gone);
    hamta_material(&place, s.jag.kropp.pos, action.sikte()).map(|r| r.0)
}

// Walk to a real, reachable source. In particular a visible snow patch on
// the far side of a locked gate is no substitute for water within reach.
fn fetch(s: &Session, replacement: El) -> Option<Indata> {
    let Rum::Instans(room) = &s.rum else {
        return None;
    };
    let p = s.jag.kropp.pos;
    let tile = if replacement == El::Vatten {
        b'~'
    } else {
        b's'
    };
    let mut sources = Vec::new();
    for z in 0..room.h {
        for x in 0..room.w {
            if room.ruta(x, z) == tile {
                sources.push(room.mitt(x, z));
            }
        }
    }
    sources.sort_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)));
    for goal in sources {
        let Some(dir) = route(s, goal) else { continue };
        let here = vec2(p.x, p.z);
        let target = vec2(goal.x, goal.z);
        let yaw = (goal.x - p.x).atan2(goal.z - p.z);
        let mut action = Indata {
            yaw,
            ..Default::default()
        };
        if source(s, action) == Some(replacement) {
            if s.jag.kropp.vel.length() < 0.35 {
                action.knappar = knapp::FYLL;
            }
        } else {
            action.dir = dir;
            if target.distance(here) > 7. && s.jag.kropp.ork > 35. {
                action.knappar = knapp::SPRING;
            }
        }
        return Some(action);
    }
    None
}

fn route(s: &Session, goal: Vec3) -> Option<karna::Vec2> {
    let Rum::Instans(room) = &s.rum else {
        return None;
    };
    let p = s.jag.kropp.pos;
    let mut barriers: Vec<_> = s
        .andra
        .values()
        .filter(|g| g.r.hp > 0. && matches!(g.ser.sort, Sort::Dorr | Sort::Ranka))
        .map(|g| room.vid(g.r.pos.x, g.r.pos.z))
        .collect();
    if let Some(cart) = s.mote.and_then(|m| m.hinder()) {
        barriers.push(room.vid(cart.x, cart.z));
    }
    let path = room.vag(p, goal, s.tid(), |x, z| barriers.contains(&(x, z)))?;
    let target = vec2(goal.x, goal.z);
    let point = if path.len() > 1 { path[0] } else { target };
    Some((point - vec2(p.x, p.z)).normalize_or_zero())
}

pub(super) fn report(mode: Mode, robots: &[Robot], cleared: bool) -> bool {
    let mut total = Counts::default();
    let mut holders = 0;
    for robot in robots {
        let c = &robot.trial.as_ref().unwrap().counts;
        for i in 0..5 {
            total.fills[i] += c.fills[i];
            total.throws[i] += c.throws[i];
        }
        total.blocked_fill += c.blocked_fill;
        total.blocked_use += c.blocked_use;
        total.grips += c.grips;
        total.wet |= c.wet;
        total.cold |= c.cold;
        total.jammed |= c.jammed;
        total.peak_grips = total.peak_grips.max(c.peak_grips);
        total.companion_peak = total.companion_peak.max(c.companion_peak);
        holders += usize::from(c.grips > 0);
    }
    let exercised = exercised(mode, &total);
    if robots[0].s.mall == Some(0) {
        println!(
            "G-07 cart observations: wet_axle={} cold_axle={} jammed={}",
            total.wet, total.cold, total.jammed
        );
    }
    println!(
        "G-07 peak_grips={} peak_companion_grips={}",
        total.peak_grips, total.companion_peak
    );
    println!(
        "G-07 {} robot players only: server fills/throws",
        mode.label()
    );
    for (i, label) in ["bellows", "embers", "water", "ice", "charge"]
        .iter()
        .enumerate()
    {
        println!("  {label} {}/{}", total.fills[i], total.throws[i]);
    }
    println!(
        "G-07 blocked_fills={} blocked_uses={} grips={} holders={} exercised={exercised} cleared={cleared}",
        total.blocked_fill, total.blocked_use, total.grips, holders
    );
    exercised && cleared
}

fn exercised(mode: Mode, total: &Counts) -> bool {
    mode.excluded().is_none_or(|excluded| {
        let replacement = other(excluded) as usize;
        total.fills[excluded as usize] == 0
            && total.throws[excluded as usize] == 0
            && total.fills[replacement] > 0
            && total.throws[replacement] > 0
            && match mode {
                Mode::Without(_) => total.blocked_fill + total.blocked_use > 0,
                Mode::Material(El::Vatten) => total.wet,
                Mode::Material(_) => total.cold,
                Mode::Control => true,
            }
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::Vec3;

    #[test]
    fn both_coolants_reach_the_axle_before_the_cart_or_rope() {
        use karna::instans::Instans;
        use karna::kropp::Omgivning;
        use karna::mote::Mote;
        use karna::proto::{avkvantisera, kvantisera};
        use karna::strid::forsta_stopp;
        use karna::varld::Varld;
        use karna::verktyg;
        let world = Varld::ny();
        let layout = Instans::ny(0);
        let start = Mote::ny(&layout).unwrap();
        let room = Rum::Instans(Box::new(layout));
        let obstacles = [start.hinder().unwrap()];
        let place = Omgivning {
            varld: &world,
            rum: &room,
            tid: 0.,
            extra: &obstacles,
            falt: &|_, _| None,
            borta: &|_| false,
        };
        let (axle, _) = start.axel().unwrap();
        for el in [El::Vatten, El::Kold] {
            for reach in [1., 1.25, 1.5] {
                let speed = verktyg::bana(el, reach).0;
                let (spot, input) = throw_line(axle, speed);
                let aim = avkvantisera(&kvantisera(&input)).sikte();
                for offset in [Vec3::ZERO, Vec3::X, Vec3::NEG_X, Vec3::Z, Vec3::NEG_Z] {
                    let mut cart = start;
                    let mut tip = verktyg::grepp(spot + offset * 0.045, aim);
                    let mut velocity = aim * speed;
                    for _ in 0..2 {
                        let from = tip;
                        verktyg::steg(&mut tip, &mut velocity, el, karna::DT);
                        assert!(forsta_stopp(&place, from, tip).is_none());
                        cart.element(from, tip, 1.15, el);
                    }
                    let Vad::Vagn(v) = cart.vad else {
                        unreachable!()
                    };
                    assert_eq!(v.axel_st.blot > 0., el == El::Vatten);
                    assert_eq!(v.axel_st.kyla > 0., el == El::Kold);
                    assert_eq!(v.rep_st, Default::default());
                }
            }
        }
    }

    #[test]
    fn only_a_players_own_server_events_count() {
        let mut counts = Counts::default();
        for alias in [9, 0, 7] {
            counts.event(&TillKlient::Hande(Hande::Fyllde {
                alias,
                el: Some(El::Kold),
            }));
            counts.event(&TillKlient::Hande(Hande::Puff {
                alias,
                nr: 1,
                fran: Vec3::ZERO,
                vel: Vec3::Y,
                el: El::Kold,
                kraft: 1.,
                kvar: 1.,
            }));
        }
        assert_eq!(counts.fills[El::Kold as usize], 1);
        assert_eq!(counts.throws[El::Kold as usize], 1);
    }

    #[test]
    fn room_success_cannot_mask_an_unused_or_leaking_trial() {
        for excluded in [El::Vatten, El::Kold] {
            let alternative = other(excluded);
            let mode = Mode::Without(excluded);
            let mut c = Counts::default();
            assert!(!exercised(Mode::Material(alternative), &c));
            c.fills[alternative as usize] = 1;
            assert!(!exercised(Mode::Material(alternative), &c));
            c.throws[alternative as usize] = 1;
            assert!(!exercised(Mode::Material(alternative), &c));
            c.wet = alternative == El::Vatten;
            c.cold = alternative == El::Kold;
            assert!(exercised(Mode::Material(alternative), &c));
            assert!(!exercised(mode, &c));
            c.blocked_fill = 1;
            assert!(exercised(mode, &c));
            c.throws[excluded as usize] = 1;
            assert!(!exercised(mode, &c));
            c.throws[excluded as usize] = 0;
            c.fills[excluded as usize] = 1;
            assert!(!exercised(mode, &c));
        }
    }
}
