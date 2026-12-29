//! Between work sites. Keep the existing regional crews and their IDs.
//! The innermost streets carry pedestrians, the open lanes carry small
//! pairs of animals and the longer approaches carry mounted trade.
use super::*;
use Work::*;
pub(super) const FIRST: usize = 2100;
pub(super) const CAIRNFALL: usize = 3740;
const QUAY_ANGLES: [f32; 4] = [0.52, 2.1, 3.8, 5.2];

impl Atlas {
    fn lane(&mut self, key: usize, p: Vec2, along: Vec2, district: usize, job: Work) {
        let mut work = job;
        for old in self.sites.values() {
            let d = old.anchor.distance_squared(p);
            if matches!(old.work, Outriders | Hunt) {
                if d < 56. * 56. {
                    work = Grazing;
                }
            } else if d < 18. * 18. && !matches!(job, Market) {
                return;
            }
        }
        self.stop(key, p, along, district, work);
    }
}

pub(super) fn extend(a: &mut Atlas) {
    for (i, o) in YTTRE.iter().enumerate() {
        let key = FIRST + 128 * i;
        // The narrow quay, the bookkeeper's yard and the two trades
        // inside each port get foot traffic between the doors.
        let out = o.mitt.normalize();
        for (j, angle) in QUAY_ANGLES.into_iter().enumerate() {
            let d = out * angle.cos() + out.perp() * angle.sin();
            a.lane(key + j, o.mitt + 18. * d, d.perp(), i, Market);
        }
        for k in 0..2 {
            let v = o.mal(k) - o.mitt;
            // Cart leaving the yard, grazers at the turn and a runner
            // approaching the duty station from the opposite direction.
            for (j, (t, job)) in [
                (0.131, Runner),
                (0.395, Grazing),
                (0.657, Runner),
                (0.873, Pair),
            ]
            .into_iter()
            .enumerate()
            {
                a.lane(key + 4 + k * 5 + j, o.mitt + v * t, v, i, job);
            }
        }
        // Alternate droves with long solo rounds. Split intervals according
        // to the actual fire and tower positions on the bends.
        let mut marks = vec![0., 1.];
        marks.extend((0..6).map(|j| (j as f32 + 0.5) / 6.));
        marks.extend((0..5).map(|j| (j as f32 + 1. + 0.46 * (hash(i as i32, j) - 0.5)) / 6.));
        marks.sort_by(f32::total_cmp);
        for (j, pair) in marks.windows(2).enumerate() {
            let t = (pair[0] + pair[1]) * 0.5;
            let d = coast_road(i, t + 0.001) - coast_road(i, t - 0.001);
            let work = match (i + j) % 5 {
                0 | 2 => Pair,
                1 => Runner,
                _ => Grazing,
            };
            a.lane(
                key + 16 + j,
                coast_road(i, t),
                d,
                (i + usize::from(t > 0.5)) % 12,
                work,
            );
        }
        if i % 3 != 0 {
            continue;
        }
        let home = (i / 3 + 2) % 4;
        let village = by(home);
        // Keep clear of the practice kit and the village arrival. Walk
        // along the shopfronts between the forge, cottages and stables.
        for j in [0, 2, 3, 4, 6, 7, 8] {
            let angle = (j as f32 + 0.5) * std::f32::consts::TAU / 9. + 0.35;
            let d = vec2(angle.cos(), angle.sin());
            a.lane(key + 32 + j, village + d * 28., d.perp(), i, Market);
        }
        for (j, goal) in [dungeon(home), out * 150., REGION[home].mitt]
            .into_iter()
            .enumerate()
        {
            for (k, t) in [0.37, 0.68, 0.926].into_iter().enumerate() {
                let (site, tangent) = karna::varld::foundry::on_road(village, goal, t);
                a.lane(
                    key + 44 + j * 4 + k,
                    site,
                    tangent,
                    i,
                    [Pair, Grazing, Runner][k],
                );
            }
        }
        let road = INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y);
        for (j, leg) in road.windows(2).enumerate() {
            let d = leg[1] - leg[0];
            a.lane(
                key + 60 + j * 2,
                leg[0] + 0.12 * d,
                d,
                i,
                [Pair, Runner, Grazing, Runner, Pair, Grazing, Runner][j],
            );
            if d.length() > 168. {
                a.lane(key + 61 + j * 2, leg[0] + 0.818 * d, d, i, Pair);
            }
        }
        for j in 0..10 {
            let work = [
                Grazing, Runner, Pair, Grazing, Runner, Pair, Runner, Grazing, Runner, Pair,
            ][j];
            a.lane(key + 76 + j, out * (1374. + 132. * j as f32), out, i, work);
        }
        a.lane(key + 87, out * 2625., out, i, Runner);
    }
    for (i, goal) in [by(0), by(3), LA.normalize() * 150.]
        .into_iter()
        .enumerate()
    {
        for (j, t) in [0.342, 0.639, 0.91].into_iter().enumerate() {
            a.lane(
                3700 + 4 * i + j,
                LA.lerp(goal, t),
                goal - LA,
                [6, 3, 9][i],
                [Grazing, Pair, Runner][j],
            );
        }
    }
    // Append after the original roster so the names of older residents
    // survive. The road and the shore trail share the terrain centreline.
    let road = cairnfall::ROAD;
    let slip = cairnfall::SLIP;
    for (j, (start, end, work)) in [
        (road[2], road[3], Grazing),
        (road[3], road[4], Pair),
        (road[6], road[7], Market),
        (slip[0], slip[1], Relay),
        (slip[4], slip[5], Runner),
    ]
    .into_iter()
    .enumerate()
    {
        a.stop(CAIRNFALL + j, start.lerp(end, 0.5), end - start, 4, work);
    }
    let inn = cairnfall::HOSTEL;
    a.stop(CAIRNFALL + 5, inn[2].lerp(inn[3], 0.7), inn[3] - inn[2], 4, Market);
    let quarry = cairnfall::QUARRY;
    a.stop(CAIRNFALL + 6, quarry[2].lerp(quarry[3], 0.5),
        quarry[3] - quarry[2], 4, Market);
    let weigh = cairnfall::WEIGH;
    a.stop(CAIRNFALL + 7, weigh[2].lerp(weigh[3], 0.5),
        weigh[3] - weigh[2], 4, Market);
    let haul = cairnfall::HAUL;
    a.stop(CAIRNFALL + 8, haul[4].lerp(haul[5], 0.5), haul[5] - haul[4], 4, Pair);
    for j in 0..12 {
        let angle = (j as f32 + 0.5) * std::f32::consts::TAU / 12. + 0.13;
        let d = vec2(angle.cos(), angle.sin());
        a.lane(3720 + j, LA + d * 38., d.perp(), 9, Market);
    }
}

// The first two walkable beats get the stories. A blocked slot passes its
// story on to the next worker, never its name. Survey only this quay and
// only on a conversation, once the atlas has finished construction.
pub(super) fn quay_voice(key: usize, slot: u64) -> Option<&'static str> {
    const STORIES: [[&str; 2]; 12] = [
        ["quay_runner", "quay_crack"],
        ["quay_creel", "quay_bobbin"],
        ["quay_rope", "quay_shuttle"],
        ["quay_hem", "quay_glare"],
        ["quay_block", "quay_adze"],
        ["quay_clay", "quay_milk"],
        ["quay_soot", "quay_cinder"],
        ["quay_canopy", "quay_pump"],
        ["quay_graft", "quay_pip"],
        ["quay_jury", "quay_vote"],
        ["quay_spool", "quay_thread"],
        ["quay_sledge", "quay_thaw"],
    ];
    let offset = key.checked_sub(FIRST)?;
    if offset % 128 >= QUAY_ANGLES.len() || slot > 1 {
        return None;
    }
    let district = offset / 128;
    let stories = STORIES.get(district)?;
    let mut role = 0;
    for stop in FIRST + district * 128..=key {
        let Some(site) = atlas().sites.get(&stop) else {
            continue;
        };
        if !matches!(site.work, Market) {
            continue;
        }
        for &(beat, _) in site.rounds() {
            if (stop, beat as u64) == (key, slot) {
                return Some(stories[role]);
            }
            role += 1;
            if role == stories.len() {
                return None;
            }
        }
    }
    None
}

// Full names distinguish workers even where two families share a yard.
// A fixed ID permutation keeps names independent of spawn and visit order.
pub(in crate::innehall) fn name(id: u64) -> Option<String> {
    if id & !0xffff != ROAD {
        return None;
    }
    // New named residents must not renumber the older procedural roster.
    let key = (id as usize & 0xffff) >> 4;
    if commons::graft(key) {
        return match (key - commons::GRAFT, id & 15) {
            (0, 0) => Some("Hester Pip".into()),
            (0, 1) => Some("Rowan Graft".into()),
            (1, 0) => Some("Ivo Branch".into()),
            _ => None,
        };
    }
    const FORE: [&str; 48] = [
        "Aster", "Merrit", "Callum", "Fay", "Otis", "Iona", "Dell", "Bea", "Lew", "Dara", "Drew",
        "Oren", "Bly", "Tam", "Tamsin", "Linn", "Keir", "Aya", "Pru", "Garth", "Kip", "Mair",
        "Jude", "Mab", "Rory", "Sorrel", "Rue", "Ebba", "Sable", "Mick", "Bryn", "Jill", "Nell",
        "Art", "Rhys", "Linnet", "Hugh", "Moss", "Flinn", "Juno", "Eben", "Rowan", "Ren", "Joy",
        "Joss", "Mae", "Pearl", "June",
    ];
    const LAST: [&str; 32] = [
        "Dale", "Kite", "Clay", "Clove", "Salt", "Cole", "Beck", "Sail", "Pin", "Ford", "Elder",
        "Rook", "Law", "Shale", "Dorn", "Ives", "Hook", "Bray", "Rush", "Elm", "Vane", "Bight",
        "Lees", "Page", "Wade", "Bell", "Snow", "Hay", "Vale", "Brook", "Wick", "Grey",
    ];
    static ROSTER: OnceLock<HashMap<u64, usize>> = OnceLock::new();
    let map = ROSTER.get_or_init(|| {
        let mut roles = Vec::new();
        for s in atlas().sites.values() {
            if commons::graft(s.key) { continue; }
            let slots: &[u64] = match s.work {
                Watch | Market => &[0, 1],
                Runner | Pair | Relay | Fold => &[0],
                Crossing => &[1],
                _ => &[],
            };
            for &slot in slots {
                roles.push(ROAD | (s.key as u64) << 4 | slot);
            }
        }
        roles.sort_unstable();
        roles
            .into_iter()
            .enumerate()
            .map(|(i, id)| (id, i))
            .collect()
    });
    let n = map.get(&id)? * 421 + 173;
    Some(format!(
        "{} {}",
        FORE[n % FORE.len()],
        LAST[n / FORE.len() % LAST.len()]
    ))
}

#[test]
fn quay_pairs_keep_their_names_when_visited_in_reverse() {
    use crate::sim::Sp;
    use karna::{kropp::knapp, proto::TillKlient};
    use std::collections::HashSet;
    let mut names = HashSet::new();
    let mut stories = HashSet::new();
    for district in 0..YTTRE.len() {
        let first = FIRST + district * 128;
        let mut workers = Vec::new();
        for key in first..first + QUAY_ANGLES.len() {
            let Some(site) = atlas().sites.get(&key) else {
                continue;
            };
            for &(slot, path) in site.rounds() {
                if path.sort == Folk {
                    workers.push((ROAD | (key as u64) << 4 | slot as u64, path.start));
                }
            }
        }
        assert!(workers.len() >= 2, "short quay crew in district {district}");
        for (i, &(id, start)) in workers.iter().enumerate().rev() {
            let voice = casting_voice(id, None);
            assert_eq!(voice, casting_voice(id, Some(true)));
            if i >= 2 {
                assert!(voice.is_none());
                continue;
            }
            let (who, story) = voice.unwrap();
            let home = befolkning(Cell::vid(0, start))
                .into_iter()
                .find(|b| b.id == id && b.sort == Folk)
                .unwrap();
            let mut sim = Sim::ny(1);
            let worker = ny_bo(&sim, &home);
            assert_eq!(who, worker.stat.namn);
            let mut player = Varelse::ny(7, Spelare, 0, worker.k.pos + Vec3::X);
            player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
            player.nystat(sim.tid);
            player.ind.knappar = knapp::ANVAND;
            sim.lagg_till(worker);
            sim.lagg_till(player);
            sim.steg();
            assert!(sim.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
                TillKlient::Tal { vem, nyckel } if vem == &who && nyckel == story
            )), "{who} at {start:?}");
            assert!(names.insert(who));
            assert!(stories.insert(story));
        }
        assert!(quay_voice(first, 2).is_none());
        assert!(quay_voice(first + 4, 0).is_none());
    }
    assert_eq!(stories.len(), YTTRE.len() * 2);
}
