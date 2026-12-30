//! Walk authored routes through the same world and controller used in game.
use crate::varld::Varld;
use glam::Vec2;

/// Return None if blocked, or whether the traveller needed to climb.
pub(super) fn traverse(world: &Varld, steps: &[Vec2], floor: fn(Vec2) -> f32) -> Option<bool> {
    use crate::instans::Rum;
    use crate::kropp::{Indata, Kropp, Lage, MANNISKA, Omgivning, steg};
    use glam::{vec2, vec3};
    let start = *steps.first()?;
    let env = Omgivning {
        varld: world,
        rum: &Rum::Varld,
        tid: 0.,
        extra: &[],
        falt: &|_, _| None,
        borta: &|_| false,
    };
    let mut body = Kropp {
        pos: vec3(start.x, floor(start), start.y),
        ork: MANNISKA.maxork,
        ..Default::default()
    };
    let mut climbed = false;
    for &dest in &steps[1..] {
        // Twice the normal travel time, plus time to start or turn.
        let distance = dest.distance(vec2(body.pos.x, body.pos.z));
        let seconds = 4. + 2. * distance / MANNISKA.ga;
        for _ in 0..(seconds / crate::DT).ceil() as usize {
            let delta = dest - vec2(body.pos.x, body.pos.z);
            if delta.length() < 0.6 {
                break;
            }
            let input = Indata {
                dir: delta.normalize(),
                ..Default::default()
            };
            steg(&mut body, &MANNISKA, &input, &env, false, crate::DT);
            climbed |= body.lage == Lage::Klattra;
        }
        if dest.distance(vec2(body.pos.x, body.pos.z)) >= 0.6 {
            return None;
        }
    }
    Some(climbed)
}
