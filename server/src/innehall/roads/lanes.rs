//! Between work sites. Keep the existing regional crews and their IDs.
//! The innermost streets carry pedestrians, the open lanes carry small
//! pairs of animals and the longer approaches carry mounted trade.
use super::*;
use Work::*;
pub(super) const FIRST: usize = 2100;
pub(super) const CAIRNFALL: usize = 3740;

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
        for (j, angle) in [0.52f32, 2.1, 3.8, 5.2].into_iter().enumerate() {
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

// Full names distinguish workers even where two families share a yard.
// A fixed ID permutation keeps names independent of spawn and visit order.
pub(in crate::innehall) fn name(id: u64) -> Option<String> {
    if id & !0xffff != ROAD {
        return None;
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
