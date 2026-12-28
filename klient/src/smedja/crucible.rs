//! Orrek's spray and the hatch floats use the same reported state as the fight.
//! Nothing keeps running here after a cancelled strike or a change of room.
use super::{B, BRONS, GLOD, GULD, KOPPAR, MALM, Mote, Nat, STILL, TAU, VIT, Vad, Vec3, vec3};
use karna::data::{Form, Sort};

const ARC: u32 = 956;
const BLADE: u32 = 957;
const CALL: u32 = 958;
const DRAW: u32 = 959;
const POST: Vec3 = vec3(0.91, 0., 0.42);

pub(super) fn stem(b: &mut B) {
    // Continue the existing winch post, clear of the line and moving doors.
    b.f(MALM).kon(POST + Vec3::Y * 0.96, 0.07, 0.056, 1.91, 8);
    for y in [1.12, 2.82] {
        b.f(KOPPAR).mask(BRONS).kon(POST + Vec3::Y * y, 0.18, 0.12, 0.11, 8);
    }
}

pub(super) fn mesh(key: u32) -> Option<Nat> {
    let mut b = B::ny();
    match key {
        ARC => {
            // Low arcs of spatter, seen broadside from either side of the rim.
            for side in [-1., 1.] {
                let foot = vec3(side * 0.96, 0.07, 0.);
                let bend = vec3(side * 0.52, 0.5, 0.);
                b.f(0xff511b).mask(GLOD).ror(foot, bend, 0.096, 0.055, 4);
                b.f(0xffbd54).mask(GLOD).ror(bend, vec3(side * 0.14, 0.66, 0.), 0.055, 0., 4);
            }
            b.f(0xffeba5).mask(GLOD).kon(Vec3::Y * 0.59, 0.065, 0., 0.11, 5);
        }
        BLADE => {
            // Thin, forward-swept blades leave the view down the cleave open.
            let bend = vec3(0., 1.1, 0.12);
            b.f(0xff4a21).mask(GLOD).ror(Vec3::ZERO, bend, 0.138, 0.078, 5);
            b.f(0xffdc93).mask(GLOD).ror(bend, vec3(0., 3.5, 0.58), 0.078, 0., 5);
            b.f(0xff8a30).mask(GLOD).ror(
                vec3(0., 0.51, -0.15), vec3(0., 1.97, -0.05), 0.062, 0., 4,
            );
        }
        CALL | DRAW => {
            // An unanswered hatch has a flared, glowing mouth. Air passing
            // through a held hatch lifts a narrower double-banded piston.
            let open = key == DRAW;
            let lip = if open { 0.235 } else { 0.39 };
            b.f(KOPPAR).mask(BRONS).kon(Vec3::Y * -0.16, lip, 0.16, 0.32, 10);
            b.f(GULD).mask(BRONS).kon(Vec3::Y * 0.16, 0.19, 0.13, 0.06, 10);
            if open {
                for y in [-0.16, 0.025] {
                    b.f(0x54f3dc).mask(GLOD).kon(Vec3::Y * y, 0.25, 0.249, 0.09, 10);
                }
            } else {
                b.f(0xffb032).mask(GLOD).kon(Vec3::Y * -0.19, 0.411, 0.34, 0.14, 10);
            }
        }
        _ => return None,
    }
    Some(b.nat)
}

fn floats(m: &Mote, mut emit: impl FnMut(u32, Vec3)) {
    let Vad::Degel(d) = m.vad else { return };
    if !d.oppen || m.klar { return; }
    let short = m.hallna() < m.behov();
    for k in 0..m.antal() {
        let foot = m.plats[k] + POST;
        if m.hand[k] != 0 {
            emit(DRAW, foot + Vec3::Y * (1.45 + d.luft.clamp(0., 1.) * 1.09));
        } else if short {
            emit(CALL, foot + Vec3::Y * 2.54);
        }
    }
}

use crate::warning::Strike as Warning;

fn strike(
    (form, origin, yaw, progress): Warning,
    floor: &mut Vec<Warning>,
    mut emit: impl FnMut(u32, Vec3, f32, f32),
) {
    // i_form subtracts the target radius before checking range. The floor
    // represents a standing player's feet. Vertical clearance differs sharply.
    let body = Sort::Spelare.def().r;
    crate::warning::project((form, origin, yaw, progress), floor);
    let direction = |a: f32| vec3(a.sin(), 0., a.cos());
    let scale = 0.64 + 0.36 * progress;
    match form {
        Form::Ring { .. } => {
            let (reach, _) = crate::warning_shape(form);
            for (radius, count) in [(3.7, 8), (reach - 0.2, 26)] {
                for i in 0..count {
                    let a = TAU * i as f32 / count as f32;
                    emit(ARC, origin + direction(a) * radius, a, scale);
                }
            }
        }
        Form::Kon { r, halv } => {
            for side in [-1., 1.] {
                let a = yaw + side * (halv - 0.07);
                for i in 0..5 {
                    let radius = (r + body - 0.65) * (0.32 + i as f32 * 0.17);
                    emit(BLADE, origin + direction(a) * radius, a, scale);
                }
            }
        }
        _ => {},
    }
}

impl crate::Varldsvy {
    pub(super) fn vent_floats(&mut self, m: &Mote) {
        floats(m, |key, p| self.grupp(key).lagg(p, 0., 1., VIT, STILL));
    }

    pub(crate) fn warn_raid(
        &mut self, session: &karna::session::Session, sort: Sort, hit: Warning, floor: &mut Vec<Warning>,
    ) {
        let (form, p, yaw, progress) = hit;
        if matches!(form, Form::Skott { .. }) {
            // The target can still move. The server aims only on release.
            super::charge::emit(sort, p, progress, |key, at, heading, scale| {
                self.grupp(key).lagg(at, heading, scale, VIT, STILL);
            });
            return;
        }
        let field = |x, z| session.falt.get(&(x, z)).copied();
        let o = session.omgivning(&[], &field, &|_| false);
        let place = |key, at, angle, scale| {
            if let Some((foot, height)) = crate::warning::anchor(&o, hit, at, scale) {
                self.grupp(key).place_upright(foot, angle, scale, height, VIT, STILL);
            }
        };
        if sort == Sort::Slaggfadern {
            strike(hit, floor, place);
        } else {
            crate::warning::project(hit, floor);
            match sort {
                Sort::Isfadern | Sort::Urandan => super::tells::emit(sort, form, p, yaw, progress, place),
                _ => super::sparks::emit(sort, form, p, yaw, progress, place),
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bygg::M4;
    use karna::instans::Instans;
    use karna::mote::Grepp;
    use karna::strid::i_form;

    #[test]
    fn every_ground_shock_covers_contact_and_the_full_player_radius() {
        for sort in [Sort::Stenrygg, Sort::Isfadern, Sort::Slaggfadern, Sort::Urandan] {
            let form = sort.def().attacker.iter()
                .find(|a| matches!(a.form, Form::Ring { .. })).unwrap().form;
            let (r, half) = crate::warning_shape(form);
            assert_eq!(half, std::f32::consts::PI);
            for d in [0., 0.2 * r, r - 0.01, r + 0.01] {
                let hit = i_form(form, Vec3::ZERO, 0., -Vec3::Z * d, Sort::Spelare.def().r);
                assert_eq!(hit, d < r, "{sort:?} at {d}");
            }
        }
    }

    #[test]
    fn orrek_floor_covers_the_actual_hit_including_contact_and_outer_edge() {
        let p = Instans::ny(4).mitt(11, 12);
        let body = Sort::Spelare.def().r;
        for attack in Sort::Slaggfadern.def().attacker {
            for yaw in [-2.7, 0., 1.4] {
                let mut floor = vec![];
                strike((attack.form, p, yaw, 0.6), &mut floor, |_, _, _, _| {});
                for step in 0..48 {
                    let a = TAU * step as f32 / 48.;
                    let dir = vec3(a.sin(), 0., a.cos());
                    for d in [0., 0.66, 0.74, 2.9, 8.33, 8.46, 14.33, 14.46] {
                        let q = p + dir * d;
                        let marked = floor.iter().any(|&(f, origin, angle, progress)| {
                            assert_eq!((origin, angle, progress), (p, yaw, 0.6));
                            let v = q - origin;
                            let (r, half) = crate::warning_shape(f);
                            v.length() < r && (half == std::f32::consts::PI
                                || v.normalize_or_zero().dot(vec3(angle.sin(), 0., angle.cos())) > half.cos())
                        });
                        assert_eq!(marked, i_form(attack.form, p, yaw, q, body), "{attack:?} {q:?}");
                    }
                }
            }
        }
    }

    #[test]
    fn orrek_spray_grows_inside_the_correct_strike_and_shows_its_clearance() {
        let p = Instans::ny(4).mitt(11, 12);
        let body = Sort::Spelare.def().r;
        let yaw = -1.32;
        for attack in Sort::Slaggfadern.def().attacker {
            let mut last = 0.;
            for prog in [0., 0.55, 1.] {
                let mut top = 0.0_f32;
                let mut triangles = 0;
                strike((attack.form, p, yaw, prog), &mut vec![], |key, at, angle, scale| {
                    let n = super::super::nat(key).unwrap();
                    let basis = M4::ry(angle);
                    triangles += n.p.len() / 3;
                    for v in n.p {
                        let q = at + basis.v(v) * scale;
                        top = top.max(q.y - p.y);
                        assert!(i_form(attack.form, p, yaw, vec3(q.x, p.y, q.z), body));
                    }
                });
                assert!(top > last && triangles <= 2000);
                last = top;
            }
            let q = p + vec3(yaw.sin(), 0., yaw.cos()) * 4.;
            assert!(i_form(attack.form, p, yaw, q + Vec3::Y * (last - 0.01), body));
            assert!(!i_form(attack.form, p, yaw, q + Vec3::Y * (last + 0.01), body));
        }
    }

    fn gauges(m: &Mote) -> Vec<(u32, Vec3)> {
        let mut v = Vec::new();
        floats(m, |key, p| v.push((key, p)));
        v
    }

    #[test]
    fn hatch_calls_follow_the_real_quorum_and_pistons_follow_air_loss() {
        for party in [1, 8, 12, 16] {
            let mut m = Mote::ny(&Instans::ny(4)).unwrap();
            assert!(gauges(&m).is_empty());
            assert!(m.knaboj(party));
            for k in 0..m.behov() {
                let visible = gauges(&m);
                assert_eq!(visible.len(), m.antal());
                assert_eq!(visible.iter().filter(|v| v.0 == CALL).count(), m.antal() - k);
                assert!(m.anvand(k as u64 + 1, m.plats[k], Grepp::Ta(k as u8)));
            }
            let start = gauges(&m);
            assert_eq!(start.len(), m.behov());
            assert!(start.iter().all(|v| v.0 == DRAW));
            for _ in 0..90 { m.steg(); }
            let raised = gauges(&m);
            assert!(raised[0].1.y > start[0].1.y);
            let last = m.behov() - 1;
            m.slapp(last as u64 + 1);
            for _ in 0..60 { m.steg(); }
            let short = gauges(&m);
            assert_eq!(short[last].0, CALL);
            if last > 0 { assert!(short[0].1.y < raised[0].1.y); }
            for _ in 0..800 { m.steg(); }
            assert!(!m.klar && gauges(&m).is_empty());
            assert!(m.knaboj(party));
            assert!(m.anvand(99, m.plats[last], Grepp::Ta(last as u8)));
            for _ in 0..270 { m.steg(); }
            assert!(m.klar && gauges(&m).is_empty());
        }
    }

    #[test]
    fn raid_details_have_valid_glowing_surfaces() {
        for key in (ARC..=963).chain(966..=972) {
            assert!(crate::kit::nat(key).is_none() && crate::verktyg::nat(key).is_none());
            let n = super::super::nat(key).unwrap();
            assert!(n.p.iter().all(|p| p.is_finite()));
            assert!(n.n.iter().all(|p| p.is_normalized()));
            assert!(n.uv.iter().any(|u| u[1] == GLOD));
        }
    }
}
