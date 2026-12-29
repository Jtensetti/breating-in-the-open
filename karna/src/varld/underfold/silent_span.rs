//! The road crews returned to the Silent Span after the Still Accord.
//! Two settlements grew up around its failed counterweights, on separate
//! levels connected by a rim road and a shorter lower crossing.
use super::{ground, work_lane, Piece, PORTS, Vec2, Vec3, vec2};
use super::Objekt::*;
use crate::{brus::{lerp, mjuk}, varld::segavst};

pub const RIM: [Vec2; 15] = [
    vec2(0., -54.),
    vec2(38., -61.),
    vec2(83., -73.),
    vec2(130., -79.),
    vec2(176., -68.),
    vec2(216., -46.),
    vec2(248., -10.),
    vec2(264., 31.),
    vec2(252., 74.),
    vec2(218., 103.),
    vec2(174., 115.),
    vec2(122., 104.),
    vec2(77., 82.),
    vec2(38., 62.),
    vec2(0., 53.),
];

pub const LOW_ROAD: [Vec2; 8] = [
    vec2(83., -73.),
    vec2(89., -35.),
    vec2(118., -3.),
    vec2(145., 10.),
    vec2(145., 50.),
    vec2(174., 70.),
    vec2(198., 84.),
    vec2(218., 103.),
];

pub const CROSSING: [Vec2; 5] = [
    vec2(145., 50.),
    vec2(180., 48.),
    vec2(210., 42.),
    vec2(231., 36.),
    vec2(264., 31.),
];

const LOW_YARD: Vec2 = vec2(140., 37.);
const HIGH_YARD: Vec2 = vec2(230., 36.);

pub(super) const WORKS: &[Piece] = &[
    (Obelisk, 26., -76., 2.2),
    (Glodlok, 54., -50., 1.4),
    (Torn, 112., -97., 2.7),
    (Sten, 151., -101., 3.8),
    (Kristall, 178., -89., 1.8),
    (Obelisk, 204., -77., 3.4),
    (Glodlok, 219., -24., 1.3),
    (Torn, 258., -42., 2.4),
    (Sten, 279., -5., 3.8),
    (Glodlok, 283., 27., 1.6),
    (Obelisk, 276., 69., 4.2),
    (Kristall, 269., 98., 1.5),
    (Torn, 235., 117., 2.6),
    (Glodlok, 202., 124., 1.5),
    (Sten, 165., 137., 2.9),
    (Obelisk, 132., 123., 3.),
    (Glodlok, 90., 103., 1.4),
    (Sten, 45., 86., 2.6),
    (Obelisk, 21., 74., 1.9),
    (Hydda, 120., 29., 1.1),
    (Hydda, 124., 48., 1.),
    (Smedja, 119., 63., 1.15),
    (Lager, 108., 41., 1.),
    (Stall, 166., 24., 1.2),
    (Hydda, 174., 10., 1.05),
    (Lager, 182., 21., 0.9),
    (Mur, 107., 58., 1.3),
    (Mur, 176., 33., 1.2),
    (Glodlok, 158., 34., 1.3),
    (Kristall, 114., 12., 1.2),
    (Dod, 101., 23., 1.3),
    (Svamptrad, 95., 47., 3.),
    (Svamptrad, 96., 69., 4.2),
    (Svamptrad, 178., 89., 3.2),
    (Hydda, 220., 11., 1.12),
    (Hydda, 238., 12., 0.95),
    (Smedja, 234., -7., 1.2),
    (Lager, 209., 3., 1.),
    (Stall, 219., 65., 1.1),
    (Hydda, 233., 58., 1.03),
    (Lager, 239., 73., 0.95),
    (Mur, 215., 21., 1.2),
    (Glodlok, 246., 48., 1.4),
    (Kristall, 207., 60., 1.3),
    (Svamptrad, 200., 19., 3.5),
    (Kristall, 193., -21., 1.8),
    (Sten, 185., -43., 2.4),
    (Svamptrad, 160., -15., 2.8),
    (Svamptrad, 66., -15., 2.6),
    (Kristall, 72., -1., 1.6),
    (Glodlok, 76., -44., 1.2),
    (Sten, 104., -55., 1.5),
    (Obelisk, 131., -19., 1.5),
    (Glodlok, 157., 72., 1.3),
    (Kristall, 135., 85., 1.4),
    (Glodlok, 64., 65., 1.3),
    (Sten, 45., 37., 2.),
];

// Use the same rounded origin as the original fixed pieces, without
// touching deep_sites() while the terrain sampler is initializing.
fn frame() -> (Vec2, Vec2, f32) {
    let (a, b) = work_lane(PORTS[2]);
    let f = (b - super::YTTRE[PORTS[2]].mitt).normalize();
    ((b * 0.5).round() * 2., f, a.distance(b))
}
pub fn position(q: Vec2) -> Vec2 {
    let (centre, f, _) = frame();
    centre + f.perp() * q.x + f * q.y
}
fn local(p: Vec2) -> Option<Vec2> {
    let (centre, f, _) = frame();
    let d = p - centre;
    if d.length_squared() > 385. * 385. { return None; }
    let q = vec2(d.dot(f.perp()), d.dot(f));
    ((-3. ..320.).contains(&q.x) && (-128. ..166.).contains(&q.y)).then_some(q)
}

fn road(q: Vec2) -> f32 {
    RIM.windows(2).chain(LOW_ROAD.windows(2)).chain(CROSSING.windows(2))
        .map(|w| segavst(q, w[0], w[1])).fold(f32::INFINITY, f32::min)
}
fn yard(q: Vec2) -> f32 {
    q.distance(LOW_YARD).min(q.distance(HIGH_YARD))
}

// Include the grazing shelf in recovery and keep roots and boulders off
// the tether line. Saved Copperjaws keep their original spawn addresses.
fn pasture(q: Vec2) -> bool {
    segavst(q, vec2(186., 0.), vec2(202., 2.)) < 12.
}
pub(super) fn cleared(p: Vec2) -> bool {
    local(p).is_some_and(|q| road(q) < 8. || yard(q) < 44. || pasture(q))
}
pub(super) fn in_yard(p: Vec2) -> bool {
    local(p).is_some_and(|q| road(q) < 39. || yard(q) < 51. || pasture(q))
}

// Preserve the approach down from Easting. The two yards are broad benches
// rather than isolated flat discs; the surrounding ridge stays irregular.
pub(super) fn grade(p: Vec2, original: f32, start: f32, end: f32) -> f32 {
    let Some(q) = local(p) else { return original };
    let (_, _, length) = frame();
    // A continuous saddle between the workbenches. Blending two flat
    // discs here used to put the entire climb into a twelve metre lip.
    let approach = lerp(start, end, (1. + q.y / length).clamp(0., 1.));
    let base = lerp(approach, end, mjuk(8., 85., q.x));
    let ridge = 15. * mjuk(18., 111., q.x) + 10. * mjuk(165., 212., q.x);
    let hollow = 12. * mjuk(87., 34., q.distance(LOW_YARD));
    let target = base + ridge - hollow;
    let edge = mjuk(3., 22., q.x) * mjuk(320., 286., q.x)
        * mjuk(-128., -101., q.y) * mjuk(166., 139., q.y);
    let cut = mjuk(36., 10., road(q)).max(mjuk(59., 44., yard(q)));
    lerp(original, target, edge * (0.62 + 0.38 * cut))
}

pub fn resident(index: usize) -> Vec3 {
    ground(position([vec2(136., 39.), vec2(239., 27.)][index]), true)
}
pub fn herd() -> [Vec3; 3] {
    [vec2(192., -5.), vec2(198., 3.), vec2(185., 2.)].map(|q| ground(position(q), true))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::varld::{ar_under, deep_yard, Varld};

    #[test]
    fn both_yards_and_all_three_roads_share_the_underfold() {
        let world = Varld::ny();
        for path in [&RIM[..], &LOW_ROAD[..], &CROSSING[..]] {
            for pair in path.windows(2) {
                let a = pair[0];
                let b = pair[1];
                let n = (a.distance(b) / 2.).ceil() as usize;
                let mut last = None::<f32>;
                for k in 0..=n {
                    let q = a.lerp(b, k as f32 / n as f32);
                    let p = position(q);
                    let h = world.hojd(p.x, p.y, true);
                    assert!(ar_under(h));
                    assert!(cleared(p), "growth on {q}");
                    assert_eq!(deep_yard(p).map(|s| s.name), Some("The Silent Span"));
                    if let Some(y) = last {
                        assert!((h-y).abs() < 1.8, "steep route at {p}");
                    }
                    last = Some(h);
                }
            }
        }
        let low = resident(0);
        let high = resident(1);
        assert!(high.y - low.y > 15., "yards should be on different levels");
        for p in [low, high].into_iter().chain(herd()) {
            assert!(ar_under(p.y));
            assert_eq!(deep_yard(vec2(p.x,p.z)).map(|s| s.name), Some("The Silent Span"));
        }
    }
}

#[cfg(test)]
#[test]
fn workers_can_retrace_the_rim_the_bowl_and_the_saddle() {
    use crate::{DT, HZ, instans::Rum, kropp::{Indata,Kropp,Lage,MANNISKA,Omgivning,steg}, varld::Varld};
    let world=Varld::ny();
    let env=Omgivning {varld:&world,rum:&Rum::Varld,tid:0.,extra:&[],falt:&|_,_|None,borta:&|_| false};
    for path in [&RIM[..], &LOW_ROAD[..], &CROSSING[..]] {
        let start=position(path[0]);
        let mut k=Kropp{pos:Vec3::new(start.x,world.hojd(start.x,start.y,true),start.y),ork:MANNISKA.maxork,..Default::default()};
        for &q in path.iter().skip(1).chain(path.iter().rev().skip(1)) {
            let at=position(q);
            for _ in 0..28*HZ {
                let d=at-vec2(k.pos.x,k.pos.z);
                if d.length()<0.45 {break;}
                steg(&mut k,&MANNISKA,&Indata{dir:d.normalize(),..Default::default()},&env,false,DT);
                assert_eq!(k.lage,Lage::Mark,"lost footing at {:?} toward {q}",k.pos);
            }
            assert!(at.distance(vec2(k.pos.x,k.pos.z))<0.45,"blocked at {:?} toward {q}",k.pos);
        }
    }
}
