//! Small work parties on the Reach roads. Only the index of locations is
//! global. A site surveys its own ground when its first cell wakes.
use super::{islands::Round, *};
use Sort::*;
use karna::kemi::Mark;
use std::{collections::HashMap, sync::OnceLock};

pub(super) mod commons;
mod lanes;
pub(super) mod wild;
pub(super) use lanes::name;

const ROAD: u64 = 1 << 63 | 1 << 50;
#[derive(Clone, Copy)]
enum Work {
    Relay,
    Pasture,
    Crossing,
    Watch,
    Hunt,
    Outriders,
    Market,
    Runner,
    Pair,
    Grazing,
    Range,
    Fold,
}

struct Stop {
    anchor: Vec2,
    along: Vec2,
    species: Sort,
    work: Work,
    people: u16,
    key: usize,
    paths: OnceLock<Vec<(usize, Round)>>,
}
struct Atlas {
    sites: HashMap<usize, Stop>,
    cells: HashMap<Cell, Vec<usize>>,
}
fn point(p: Vec2, y: f32) -> Vec3 {
    vec3(p.x, y, p.y)
}
fn flat(p: Vec3) -> Vec2 {
    vec2(p.x, p.z)
}

impl Atlas {
    fn stop(&mut self, key: usize, anchor: Vec2, direction: Vec2, district: usize, work: Work) {
        let species = wards::district(district).mount;
        let people = match species {
            _ if matches!(work, Work::Fold) => u16::from(wards::district(district).people),
            _ if district == 0 || district == 11 => 2,
            Stenbagge => 0,
            Flotare => 1,
            Vindlopare => 3,
            _ => 4,
        };
        let site = Stop {
            anchor,
            along: direction.normalize(),
            species,
            work,
            people,
            key,
            paths: OnceLock::new(),
        };
        assert!(self.sites.insert(key, site).is_none());
        let a = Cell::vid(0, point(anchor - Vec2::splat(21.), 0.));
        let b = Cell::vid(0, point(anchor + Vec2::splat(21.), 0.));
        for x in a.x..=b.x {
            for z in a.z..=b.z {
                self.cells.entry(Cell { x, z, ..a }).or_default().push(key);
            }
        }
    }
}

fn atlas() -> &'static Atlas {
    static TABLE: OnceLock<Atlas> = OnceLock::new();
    TABLE.get_or_init(|| {
        use Work::*;
        let mut a = Atlas {
            sites: HashMap::new(),
            cells: HashMap::new(),
        };
        for (i, town) in YTTRE.iter().enumerate() {
            let key = i * 128;
            let out = town.mitt.normalize();
            let m = town.mitt;
            // Crews at the quay. Each satellite has its own receiving party.
            a.stop(
                key,
                town.kaj() - (town.kaj() - m).normalize() * 12.,
                town.kaj() - m,
                i,
                Crossing,
            );
            for k in 0..2 {
                let v = town.mal(k) - m;
                for (j, t) in [0.26, 0.54, 0.77, 0.984].into_iter().enumerate() {
                    let work = match j {
                        0 => Pasture,
                        1 => Relay,
                        2 => Crossing,
                        _ => Watch,
                    };
                    a.stop(key + 1 + 8 * k + j, m + v * t, v, i, work);
                }
                // A detour behind the workplace leads to a hunting ground.
                a.stop(
                    key + 5 + 8 * k,
                    m + v * 0.69 + v.normalize().perp() * if k == 0 { 80. } else { -80. },
                    v,
                    i,
                    Hunt,
                );
            }
            // The end of each work road opens into a different landscape.
            // Inshore, follow the cart tracks up the ridge. At the outer
            // workplace the packs shelter either side of the windbreak.
            for k in 0..2 {
                let v = town.mal(k) - m;
                let d = v.normalize();
                let fan = if k == 0 {
                    [(96., 58.), (176., -92.), (245., 36.), (310., -60.)]
                } else {
                    [(80., -106.), (78., 115.), (178., 205.), (162., -183.)]
                };
                for (j, (forward, side)) in fan.into_iter().enumerate() {
                    a.stop(
                        key + 100 + k * 4 + j,
                        m + v + d * forward + d.perp() * side,
                        d,
                        i,
                        Hunt,
                    );
                }
            }
            // The ring road has two camps, a local landmark, a vent and
            // a watchtower. Use the same positions as the coastal artwork.
            for j in 0..5 {
                let t = (j as f32 + 1. + 0.46 * (hash(i as i32, j as i32) - 0.5)) / 6.;
                let p = coast_road(i, t);
                let d = coast_road(i, t + 0.001) - coast_road(i, t - 0.001);
                a.stop(
                    key + 16 + j,
                    p,
                    d,
                    i,
                    [Relay, Pasture, Crossing, Watch, Relay][j],
                );
                if j == 1 || j == 3 {
                    a.stop(
                        key + 24 + j,
                        p + d.normalize().perp() * if j == 1 { 76. } else { -76. },
                        d,
                        i,
                        Hunt,
                    );
                }
            }
            // The old lamps mark where hunters leave the coastal road.
            // Bellowers gather on wet banks, Grudgebacks shelter behind
            // the ridges, and Beamers overlook the exposed high passes.
            for (j, (t, across)) in [
                (0.117, -114.),
                (0.156, 197.),
                (0.241, 131.),
                (0.277, -162.),
                (0.354, 224.),
                (0.402, -118.),
                (0.49, -226.),
                (0.531, 167.),
                (0.632, 262.),
                (0.733, -147.),
                (0.81, 209.),
                (0.885, -104.),
            ]
            .into_iter()
            .enumerate()
            {
                let p = coast_road(i, t);
                let d = coast_road(i, t + 0.001) - coast_road(i, t - 0.001);
                a.stop(key + 110 + j, p + d.normalize().perp() * across, d, i, Hunt);
            }
            // Drovers moving between the camps.
            for j in 0..6 {
                let t = (j as f32 + 0.5) / 6.;
                let p = coast_road(i, t);
                let d = coast_road(i, t + 0.001) - coast_road(i, t - 0.001);
                a.stop(
                    key + 32 + j,
                    p,
                    d,
                    (i + usize::from(j >= 3)) % 12,
                    if j % 3 == 0 { Pasture } else { Crossing },
                );
            }
            // Pairs of Stiflings scouting the lower bends. Leave room to
            // pass on the opposite side and keep them away from residents.
            for (j, t) in [0.211, 0.45, 0.789].into_iter().enumerate() {
                let p = coast_road(i, t);
                let d = coast_road(i, t + 0.001) - coast_road(i, t - 0.001);
                let q = p + d.normalize().perp() * if (j + i) % 2 == 0 { 23. } else { -23. };
                if a.sites.values().all(|s| s.anchor.distance(q) > 57.) {
                    a.stop(key + 96 + j, q, d, i, Outriders);
                }
            }
            if i % 3 != 0 {
                continue;
            }
            let home = (i / 3 + 2) % 4;
            let village = by(home);
            // Familiar mounts and a last guide near each of the four homes.
            for (j, goal) in [dungeon(home), out * 150., REGION[home].mitt]
                .into_iter()
                .enumerate()
            {
                for (k, t) in [0.23, 0.54, 0.82].into_iter().enumerate() {
                    let (site, tangent) = karna::varld::foundry::on_road(village, goal, t);
                    a.stop(
                        key + 40 + j * 4 + k,
                        site,
                        tangent,
                        i,
                        [Relay, Pasture, Crossing][k],
                    );
                }
            }
            let road = INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y);
            for (j, leg) in road.windows(2).enumerate() {
                let d = leg[1] - leg[0];
                a.stop(
                    key + 56 + j,
                    leg[0] + d * 0.56,
                    d,
                    i,
                    [Watch, Relay, Pasture, Crossing, Watch, Pasture, Relay][j],
                );
                if j == 2 || j == 4 {
                    a.stop(
                        key + 68 + j,
                        leg[0] + d * 0.56 + d.normalize().perp() * 88.,
                        d,
                        i,
                        Hunt,
                    );
                }
            }
            for (j, work) in [
                Watch, Crossing, Relay, Pasture, Crossing, Relay, Pasture, Crossing, Relay,
            ]
            .into_iter()
            .enumerate()
            {
                a.stop(key + 80 + j, out * (1440. + 132. * j as f32), out, i, work);
            }
        }
        for (i, goal) in [by(0), by(3), LA.normalize() * 150.]
            .into_iter()
            .enumerate()
        {
            for (j, t) in [0.21, 0.48, 0.79].into_iter().enumerate() {
                a.stop(
                    2048 + 4 * i + j,
                    LA.lerp(goal, t),
                    goal - LA,
                    [6, 3, 9][i],
                    [Relay, Crossing, Pasture][j],
                );
            }
        }
        lanes::extend(&mut a);
        commons::extend(&mut a);
        a
    })
}

// A small, bounded working set for placement. Never rebuild a path on a tick.
thread_local! { static SURVEY:Varld=Varld::ny(); }
impl Stop {
    fn rounds(&self) -> &[(usize, Round)] {
        self.paths.get_or_init(|| {
            SURVEY.with(|v| {
                use Work::*;
                let a = self.species;
                let party: &[Sort] = match self.work {
                    Fold => &[Folk, a, a],
                    Range => unreachable!("range parties use local cells"),
                    Market => &[Folk, Folk],
                    Runner => &[Folk],
                    Pair => &[Folk, a],
                    Grazing => &[a, a],
                    Watch => &[Folk, Folk, a],
                    Relay => &[Folk, a],
                    Pasture => &[a, a, a],
                    Crossing => &[a, Folk],
                    Outriders => &[Kvaving, Kvaving],
                    Hunt => match a {
                        Flotare => &[Blasare, Kvaving, Kvaving],
                        Stenbagge => &[Buse, Kvaving],
                        Vindlopare => &[Stralare, Kvaving],
                        _ => &[Buse, Kvaving, Kvaving],
                    },
                };
                let mut paths = Vec::new();
                for (slot, &sort) in party.iter().enumerate() {
                    let sign = if (self.key + slot) % 2 == 0 { 1. } else { -1. };
                    let d = self.along;
                    let origin = self.anchor + d * [-4., 4., 8.][slot];
                    let lengths: &[f32] = match self.work {
                        _ if commons::street(self.key) || commons::salt_steps(self.key) || commons::high_moor(self.key) || commons::graft(self.key) => &[8., 6., 4., 3.],
                        Runner => &[18., 13., 9., 5., 3.],
                        Market => &[7., 5., 3.],
                        _ => &[9., 5., 3.],
                    };
                    let street = commons::street(self.key) || commons::salt_steps(self.key) || commons::high_moor(self.key) || commons::graft(self.key) || matches!(self.work, Fold);
                    let shoulders: &[f32] = if street {
                        &[5.5, 4., 6.5, -5.5, -4., -6.5]
                    } else {
                        &[4.1, 6.6, -4.1, -7., 9.2, -10.]
                    };
                    // Shift along a street to keep a whole beat in one cell,
                    // including cardinal streets parallel to a cell boundary.
                    let shifts: &[f32] = if street { &[0., -4., 4., -8.] } else { &[0.] };
                    let ground = if street { Market } else { self.work };
                    'found: for &length in lengths {
                        for q in shifts.iter().flat_map(|&along| shoulders.iter().map(move |&dx| {
                            origin + along * d + sign * dx * d.perp()
                        })) {
                            let start = q - d * length * 0.5;
                            let end = q + d * length * 0.5;
                            if Cell::vid(0, point(start, 0.)) != Cell::vid(0, point(end, 0.)) {
                                continue;
                            }
                            // A sprinting Skerrick needs room to brake before a seam.
                            if [start, end].iter().any(|q| {
                                let f = q.rem_euclid(Vec2::splat(CELL));
                                f.min_element() < 0.7 || f.max_element() > CELL - 0.7
                            }) {
                                continue;
                            }
                            let clear = (0..=length as u32).all(|n| {
                                let p = start + d * n as f32;
                                paths.iter().all(|(_, r): &(usize, Round)| {
                                    r.nearest(p).distance(p) > sort.def().r + r.sort.def().r + 0.9
                                }) && clear_ground(v, p, sort, ground)
                            });
                            if clear {
                                let at = |q: Vec2| point(q, v.hojd(q.x, q.y, false));
                                paths.push((
                                    slot,
                                    Round {
                                        sort,
                                        start: at(start),
                                        end: at(end),
                                    },
                                ));
                                break 'found;
                            }
                        }
                    }
                }
                v.glom(point(self.anchor, 0.), 90.);
                paths
            })
        })
    }
}

fn clear_ground(v: &Varld, p: Vec2, sort: Sort, work: Work) -> bool {
    let y = v.hojd(p.x, p.y, false);
    let at = point(p, y);
    let distance = vag_avst(p);
    if sort.def().lag == Lag::Kvav {
        let clear = if matches!(work, Work::Outriders) {
            (17.0..32.).contains(&distance)
        } else {
            distance >= 60.
        };
        if !clear || zon(0, at) != Zon::Ytan || YTTRE.iter().any(|o| o.mitt.distance(p) < 150.) {
            return false;
        }
    } else if matches!(work, Work::Range) {
        if distance < 13. {
            return false;
        }
    } else if matches!(work, Work::Market) {
        if distance < 2.6
            || (0..4).any(|i| by(i).distance(p) < 19.)
            || p.distance(LA) < 29.
            || YTTRE.iter().any(|o| o.mitt.distance(p) < 15.)
        {
            return false;
        }
    } else if distance < 2.6 || distance > 12. {
        return false;
    }
    if y < 0.7
        || v.normal(p.x, p.y, false).y < 0.92
        || matches!(v.mark(p.x, p.y, false), Mark::Lava | Mark::Vatten)
    {
        return false;
    }
    let mut blocks = Vec::new();
    if matches!(work, Work::Market) {
        wards::obstacles(at, sort.def().r + 0.55, &|_| false, &mut blocks);
        karna::varld::villages::obstacles(at, sort.def().r + 0.55, &mut blocks);
        if blocks.iter().any(|h| h.y1 > y && h.y0 < y + sort.def().h) { return false; }
    }
    let mut free = true;
    v.objekt_nara(at, 7., |o| {
        if (o.pos.y - y).abs() < 6.
            && (o
                .hinder()
                .is_some_and(|h| h.avst(p.x, p.y).0 < sort.def().r + 0.55)
                || matches!(o.sort, Objekt::Lager | Objekt::Andhal | Objekt::Port)
                    && flat(o.pos).distance(p) < 4.)
        {
            free = false;
        }
    });
    free
}
pub(super) fn populate(c: Cell, out: &mut Vec<Bo>) {
    // Roll the old slots first so the cleared lane never renumbers a saved
    // resident, quest giver or mount. Keep the contested centre unchanged.
    out.retain(|b| {
        b.sort.def().lag != Lag::Kvav
            || flat(b.pos).length() < KRIG_R
            || (vag_avst(flat(b.pos)) > b.sort.def().syn + 5.
                && atlas().cells.get(&c).into_iter().flatten().all(|key| {
                    let site = &atlas().sites[key];
                    site.key >= lanes::FIRST
                        || matches!(site.work, Work::Hunt | Work::Outriders)
                        || site.anchor.distance(flat(b.pos)) > 42.
                }))
    });
    let Some(sites) = atlas().cells.get(&c) else {
        return;
    };
    for key in sites {
        let site = &atlas().sites[key];
        for &(slot, path) in site.rounds() {
            if Cell::vid(0, path.start) == c {
                out.push(Bo {
                    id: ROAD | (*key as u64) << 4 | slot as u64,
                    sort: path.sort,
                    pos: path.start,
                    folk: None,
                    nr: site.people,
                });
            }
        }
    }
}

// Give each witness a stable voice by station and slot, independent of
// arrival order and the direction a traveller takes through the district.
pub(crate) fn casting_voice(id: u64, clapper: Option<bool>) -> Option<(String, &'static str)> {
    if id & !0xffff != ROAD {
        return None;
    }
    let key = (id as usize & 0xffff) >> 4;
    if let Some(voice) = lanes::quay_voice(key, id & 15) {
        return Some((name(id)?, voice));
    }
    if (commons::FOLD..commons::FOLD + YTTRE.len()).contains(&key) && id & 15 == 0 {
        return Some((name(id)?, wards::district(key - commons::FOLD).saying));
    }
    if let Some((ward, role)) = commons::speaker((id as usize & 0xffff) >> 4, id & 15) {
        let voices = [
            ["casting_hullfast_hands", "casting_hullfast_neighbour", "casting_hullfast_drover"],
            ["casting_pillowbank_hands", "casting_pillowbank_neighbour", "casting_pillowbank_drover"],
            ["casting_easting_hands", "casting_easting_neighbour", "casting_easting_drover"],
            ["casting_salt_hands", "casting_salt_neighbour", "casting_salt_drover"],
            ["casting_vesper_hands", "casting_vesper_neighbour", "casting_vesper_drover"],
            ["casting_kilnsea_hands", "casting_kilnsea_neighbour", "casting_kilnsea_drover"],
            ["casting_greasewater_hands", "casting_greasewater_neighbour", "casting_greasewater_drover"],
            ["casting_ladles_hands", "casting_ladles_neighbour", "casting_ladles_drover"],
            ["casting_pippin_hands", "casting_pippin_neighbour", "casting_pippin_drover"],
            ["casting_fenmarket_hands", "casting_fenmarket_neighbour", "casting_fenmarket_drover"],
            ["casting_needle_hands", "casting_needle_neighbour", "casting_needle_drover"],
            ["casting_winter_hands", "casting_winter_neighbour", "casting_winter_drover"],
            ["casting_kettle_flour", "casting_kettle_wood", "casting_kettle_post"],
            ["casting_brindle_cork", "casting_brindle_net", "casting_brindle_post"],
            ["casting_crow_boots", "casting_crow_dogs", "casting_crow_post"],
            ["casting_reedle_ink", "casting_reedle_meter", "casting_reedle_post"],
        ];
        return Some((name(id)?, voices[ward][role]));
    }
    const MOOR: usize = commons::HIGH_MOOR;
    if let Some(voice) = match (key, id & 15) {
        (MOOR, 0) => Some("casting_moor_rope"),
        (MOOR, 1) => Some("casting_moor_forge"),
        (k, 0) if k == MOOR + 1 => Some("casting_moor_table"),
        (k, 1) if k == MOOR + 1 => Some("casting_moor_rest"),
        (k, 0) if k == MOOR + 2 => Some("casting_moor_fold"),
        _ => None,
    } {
        return Some((name(id)?, voice));
    }
    const STEPS: usize = commons::SALT_STEPS;
    if let Some(voice) = match (key, id & 15) {
        (STEPS, 0) => Some("casting_steps_scale"),
        (STEPS, 1) => Some("casting_steps_oven"),
        (k, 0) if k == STEPS + 1 => Some("casting_steps_inn"),
        (k, 1) if k == STEPS + 1 => Some("casting_steps_cloth"),
        (k, 0) if k == STEPS + 2 => Some("casting_steps_herd"),
        _ => None,
    } {
        return Some((name(id)?, voice));
    }
    const GRAFT: usize = commons::GRAFT;
    if let Some(voice) = match (key, id & 15) {
        (GRAFT, 0) => Some("casting_graft_press"),
        (GRAFT, 1) => Some("casting_graft_stock"),
        (k, 0) if k == GRAFT + 1 => Some("casting_graft_fold"),
        _ => None,
    } {
        return Some((name(id)?, voice));
    }
    const PASS: usize = lanes::CAIRNFALL + 1;
    const YARD: usize = lanes::CAIRNFALL + 2;
    const SLIP: usize = lanes::CAIRNFALL + 3;
    const FERRY: usize = lanes::CAIRNFALL + 4;
    const HOSTEL: usize = lanes::CAIRNFALL + 5;
    const QUARRY: usize = lanes::CAIRNFALL + 6;
    const WEIGH: usize = lanes::CAIRNFALL + 7;
    const WEDGE: usize = lanes::CAIRNFALL + 8;
    const SOUTH: usize = 6 * 128;
    const RELAY: usize = SOUTH + 40;
    const PAIR: usize = lanes::FIRST + SOUTH + 44;
    const CROSSING: usize = SOUTH + 42;
    const RUNNER: usize = lanes::FIRST + SOUTH + 46;
    let key = match ((id as usize & 0xffff) >> 4, id & 15) {
        (PASS, 0) => "casting_cairn_pass",
        (YARD, 0) => "casting_cairn_rails",
        (YARD, 1) => "casting_cairn_guest",
        (SLIP, 0) => "casting_cairn_slip",
        (FERRY, 0) => "casting_cairn_bells",
        (HOSTEL, 0) => "casting_cairn_roll",
        (HOSTEL, 1) => "casting_cairn_iron",
        (QUARRY, 0) => "casting_cairn_quarry",
        (QUARRY, 1) => "casting_cairn_shelf",
        (WEIGH, 0) => "casting_cairn_weights",
        (WEIGH, 1) => "casting_cairn_empty",
        (WEDGE, 0) => "casting_cairn_wedge",
        (RELAY, 0) => "casting_rim",
        (PAIR, 0) => "casting_haul",
        (CROSSING, 1) => "casting_strip",
        (RUNNER, 0) => match clapper {
            None => "casting_sail",
            Some(false) => "casting_pattern",
            Some(true) => "casting_chime",
        },
        _ => return None,
    };
    Some((name(id)?, key))
}

pub(super) fn moving(e: &Varelse) -> bool {
    if wild::marked(e.id) {
        return e.rum == 0 && e.agare == 0;
    }
    e.rum == 0
        && e.id & !0xffff == ROAD
        && e.agare == 0
        && (e.sort.def().lag != Lag::Kvav || matches!((e.id >> 4) & 127, 96..=98)
            || commons::hunts(((e.id >> 4) & 4095) as usize))
}
// Scouts follow their surveyed beat only while undisturbed. Hand back to
// normal targeting, pursuit and combat as soon as anyone enters sight.
pub(super) fn react(sim: &Sim, e: &Varelse) -> bool {
    if e.sort.def().lag != Lag::Kvav {
        return false;
    }
    if e.mal != 0 || e.vakt > 0. || e.attack.is_some() || e.strid > 0. {
        return true;
    }
    let sight = e.sort.def().syn;
    let mut alert = false;
    sim.nara(0, e.k.pos, sight, |x| {
        if !alert && matches!(x.s.stat.lag, Lag::Folk(_))
            && x.s.sort != Ledare
            && x.s.hp > 0.
            && x.s.pos.distance_squared(e.k.pos) <= sight * sight
            && sim.scout_notices(e, &x.s)
        {
            alert = true;
        }
    });
    alert
}
pub(super) fn patrol(e: &Varelse) -> Option<&'static Round> {
    if !moving(e) {
        return None;
    }
    if wild::marked(e.id) {
        return wild::beat(e.id);
    }
    let key = (e.id >> 4 & 4095) as usize;
    atlas()
        .sites
        .get(&key)?
        .rounds()
        .iter()
        .find(|(slot, _)| *slot == (e.id & 15) as usize)
        .map(|p| &p.1)
}
pub(super) fn resume(s: &Sim, e: &mut Varelse) {
    if let Some(path) = patrol(e) {
        let p = path.at(s.tid, e.id);
        e.k.pos = point(p, s.varld.hojd(p.x, p.y, false));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::{collections::HashSet, time::Instant};

    #[test]
    fn low_ferry_patrols_leave_the_register_and_clerk_clear() {
        use karna::varld::school::{self, Remnant};
        let clerk = school::clerk();
        let mut desk = None;
        Varld::ny().objekt_nara(clerk, 5., |o| {
            if school::remnant(o) == Some(Remnant::Register) {
                desk = Some(flat(o.pos));
            }
        });
        let desk = desk.expect("the ferry register is in reach of its clerk");
        for key in lanes::CAIRNFALL..lanes::CAIRNFALL + 9 {
            for (_, path) in atlas().sites[&key].rounds() {
                let person = path.nearest(flat(clerk)).distance(flat(clerk));
                let register = path.nearest(desk).distance(desk);
                let r = path.sort.def().r;
                assert!(person > 2. + r && register > 1.5 + r, "round {key} crosses the desk");
                if key == lanes::CAIRNFALL + 4 {
                    println!("Nearest ferry round to clerk {person:.2} m, register {register:.2} m");
                }
            }
        }
    }

    #[test]
    fn cairnfall_residents_and_copperjaws_share_the_detour() {
        use crate::sim::Sp;
        use karna::{kropp::knapp, proto::TillKlient};
        let mut voices = HashSet::new();
        let mut mounts = 0;
        for key in lanes::CAIRNFALL..lanes::CAIRNFALL + 9 {
            for &(slot, path) in atlas().sites[&key].rounds() {
                let id = ROAD | (key as u64) << 4 | slot as u64;
                let cell = Cell::vid(0, path.start);
                let body = befolkning(cell).into_iter().find(|b| b.id == id).unwrap();
                assert_eq!(body.sort, path.sort);
                match path.sort {
                    Folk => {
                        let (name, voice) = casting_voice(id, None).unwrap();
                        let mut sim = Sim::ny(1);
                        let worker = ny_bo(&sim, &body);
                        let mut player = Varelse::ny(7, Spelare, 0, worker.k.pos + Vec3::X);
                        player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                        player.nystat(sim.tid);
                        player.ind.knappar = knapp::ANVAND;
                        sim.lagg_till(player);
                        sim.lagg_till(worker);
                        sim.steg();
                        assert!(sim.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
                            TillKlient::Tal { vem, nyckel } if vem == &name && nyckel == voice
                        )), "{name} at {:?}", path.start);
                        println!("{name} · {voice} at {:?}", path.start);
                        assert!(voices.insert(voice));
                    }
                    Stenbagge => mounts += 1,
                    _ => panic!("unexpected local {:?}", path.sort),
                }
            }
        }
        assert_eq!(voices.len(), 12);
        assert_eq!(mounts, 5);
    }

    #[test]
    fn casting_crew_can_be_heard_backwards_without_accepting_work() {
        use crate::{ipc::Op, sim::Sp};
        use karna::{kropp::knapp, proto::TillKlient};

        // Search the real route in reverse, independent of the slot numbers.
        let mut crew = HashMap::new();
        let mut cells = HashSet::new();
        for p in foundry::LANE.into_iter().chain([dungeon(0)]) {
            let at = Cell::vid(0, point(p, 0.));
            for x in at.x - 1..=at.x + 1 {
                for z in at.z - 1..=at.z + 1 {
                    let cell = Cell { x, z, ..at };
                    if !cells.insert(cell) {
                        continue;
                    }
                    for b in befolkning(cell) {
                        // The home gate shares a cell with the first foundry bend.
                        if commons::speaker((b.id as usize & 0xffff) >> 4, b.id & 15).is_some() {
                            continue;
                        }
                        if let Some((_, key)) = casting_voice(b.id, None) {
                            assert_eq!(b.sort, Folk);
                            assert!(crew.insert(key, b).is_none());
                        }
                    }
                }
            }
        }
        assert_eq!(crew.len(), 4);
        for (role, station) in [
            ("casting_sail", 0.926),
            ("casting_strip", 0.82),
            ("casting_haul", 0.37),
            ("casting_rim", 0.23),
        ] {
            let b = &crew[role];
            let site = foundry::on_road(by(0), dungeon(0), station).0;
            assert!(flat(b.pos).distance(site) < 18.);
            let mut owner = Sim::ny(1);
            let worker = ny_bo(&owner, b);
            let p = worker.k.pos;
            let name = worker.stat.namn.clone();
            println!("{name} at {p:.1?} · {role}");
            owner.lagg_till(worker);
            owner.bygg_syn();
            for state in [None, Some(false), Some(true)] {
                let mut visitor = Sim::ny(2);
                if let Some(whole) = state {
                    assert!(visitor.saml.aterlamna(whole));
                }
                let mut player = Varelse::ny(7, Spelare, 0, p + Vec3::X);
                player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                player.nystat(visitor.tid);
                player.ind.knappar = knapp::ANVAND;
                visitor.lagg_till(player);
                if state.is_none() {
                    visitor.lagg_till(ny_bo(&visitor, b));
                } else {
                    visitor.spoken.insert(b.id, (owner.syn[0].s.clone(), 1, visitor.tid));
                }
                visitor.steg();
                let expected = match (role, state) {
                    ("casting_sail", Some(false)) => "casting_pattern",
                    ("casting_sail", Some(true)) => "casting_chime",
                    _ => role,
                };
                assert!(visitor.till.iter().any(|(id, msg)| *id == 7 && matches!(msg,
                    TillKlient::Tal { vem, nyckel } if vem == &name && nyckel == expected
                )), "{role} {state:?}");
                assert!(!visitor.op.iter().any(|op| matches!(op, Op::Minne { .. })));
            }
        }
    }

    // Sample a real animal with a long enough beat to hear footsteps before
    // the visitor reaches the saddle. The two populations use different IDs.
    fn resting_grazer(off_road: bool) -> (Bo, Round, f64) {
        let mut sim = Sim::ny(1);
        for district in [3, 1, 8, 11] {
            let centre = Cell::vid(0, point(YTTRE[district].mitt, 0.));
            for x in centre.x - 4..=centre.x + 4 {
                for z in centre.z - 4..=centre.z + 4 {
                    for home in befolkning(Cell { x, z, ..centre }) {
                        if !matches!(home.sort, Ragbock | Flotare)
                            || wild::marked(home.id) != off_road
                        {
                            continue;
                        }
                        let Some(path) = patrol(&ny_bo(&sim, &home)) else { continue };
                        if flat(path.start).distance(flat(path.end)) < 8.9 {
                            continue;
                        }
                        // Spawn during an ordinary grazing pause, using the
                        // world clock to reproduce the same moment each time.
                        for tenth in 0..600 {
                            sim.tid = f64::from(tenth) / 10.;
                            if [0., 1., 2.].into_iter().all(|dt| {
                                path.at(sim.tid + dt, home.id) == flat(path.start)
                            }) {
                                return (home, *path, sim.tid);
                            }
                        }
                    }
                }
            }
        }
        panic!("no grazing stop found, off road = {off_road}");
    }

    #[test]
    fn quiet_approach_to_roaming_grazers_allows_a_real_mount() {
        use crate::sim::Sp;
        use karna::kropp::knapp;

        for off_road in [false, true] {
            let (home, path, time) = resting_grazer(off_road);
            let along = (flat(path.end) - flat(path.start)).normalize();
            let setup = || {
                let mut sim = Sim::ny(1);
                sim.tid = time;
                let p = flat(path.start) + along * 4.3;
                let mut player = Varelse::ny(7, Spelare, 0, point(p, sim.varld.hojd(p.x, p.y, false)));
                player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                player.nystat(time);
                sim.lagg_till(player);
                sim.lagg_till(ny_bo(&sim, &home));
                assert!(moving(&sim.v[1]));
                assert!(sim.v[0].k.pos.distance(sim.v[1].k.pos) < 5.);
                sim
            };

            let mut sim = setup();
            sim.v[0].ind.dir = -along;
            sim.v[0].ind.knappar = knapp::WALK;
            for _ in 0..32 {
                sim.steg();
                assert_eq!(sim.v[1].ind.dir, Vec2::ZERO, "spooked by walking");
            }
            assert!(sim.v[0].k.pos.distance(sim.v[1].k.pos) < 3.4);
            sim.v[0].ind.dir = Vec2::ZERO;
            sim.v[0].ind.knappar = knapp::ANVAND;
            for _ in 0..4 {
                sim.steg();
                sim.v[0].ind.knappar = 0;
            }
            assert_eq!(sim.v[0].jaglage().rider, Some(home.sort));

            for button in [knapp::SPRING, knapp::SLAG, knapp::WALK] {
                let mut sim = setup();
                sim.v[0].ind.knappar = button;
                if button == knapp::SLAG {
                    sim.v[0].ind.yaw = along.x.atan2(along.y);
                } else {
                    sim.v[0].ind.dir = -along;
                }
                if button == knapp::WALK {
                    sim.v[1].st.brand = 4.;
                }
                for _ in 0..6 {
                    sim.steg();
                }
                assert!(sim.v[1].ind.dir.dot(along) > 0.6, "no flight from {button}");
            }
        }
    }

    #[test]
    fn scouts_notice_close_steps_and_noise_but_cannot_see_through_cover() {
        use karna::kropp::knapp;
        let mut sim = Sim::ny(1);
        let p = vec3(0., sim.varld.hojd(0., 1600., false), 1600.);
        let guard = Varelse::ny(100, Kvaving, 0, p);
        let mut walker = Varelse::ny(1, Spelare, 0, p - Vec3::Z * 5.);
        walker.ind.knappar = knapp::WALK;
        walker.ind.dir = Vec2::Y;
        sim.lagg_till(walker);
        sim.bygg_syn();
        assert!(!react(&sim, &guard));
        sim.v[0].k.pos = p + Vec3::Z * 5.;
        sim.bygg_syn();
        assert!(react(&sim, &guard));
        sim.v[0].k.pos = p - Vec3::Z * 3.;
        sim.bygg_syn();
        assert!(react(&sim, &guard));
        sim.v[0].k.pos = p - Vec3::Z * 5.;
        // The walk button alone must not silence a moving runner.
        sim.v[0].k.vel = Vec3::Z * 4.;
        sim.bygg_syn();
        assert!(react(&sim, &guard));
        sim.lagg_till(Varelse::ny(101, Ranka, 0, p - Vec3::Z * 2.));
        sim.bygg_syn();
        assert!(!react(&sim, &guard));
    }

    #[test]
    fn a_scout_chases_the_runner_without_exposing_a_nearer_walker() {
        use crate::sim::Sp;
        use karna::kropp::knapp;
        // Bring a real patrol identity to the same clear road as the control.
        let id = (0..12).flat_map(|i| (96..=98).map(move |j| 128 * i + j))
            .find_map(|key| {
                let site = atlas().sites.get(&key)?;
                let &(slot, _) = site.rounds().first()?;
                Some(ROAD | (key as u64) << 4 | slot as u64)
            }).unwrap();
        for (guard, expected) in [(id, 2), (100, 1)] {
            let mut sim = Sim::ny(1);
            let p = vec3(0., sim.varld.hojd(0., 1600., false), 1600.);
            sim.lagg_till(Varelse::ny(guard, Kvaving, 0, p));
            for (who, z, button) in [(1, 1595., knapp::WALK), (2, 1612., knapp::SPRING)] {
                let feet = vec3(0., sim.varld.hojd(0., z, false), z);
                let mut player = Varelse::ny(who, Spelare, 0, feet);
                player.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                player.nystat(sim.tid);
                player.ind.knappar = button;
                player.ind.dir = Vec2::Y;
                sim.lagg_till(player);
            }
            for _ in 0..6 {
                sim.steg();
            }
            assert_eq!(sim.v[0].mal, expected);
            if guard != id { continue; }
            // Turning away from an already identified opponent does not
            // end pursuit when the runner slows down.
            sim.ta_bort(1);
            sim.v[1].ind.knappar = knapp::WALK;
            sim.v[1].k.vel = Vec3::ZERO;
            sim.steg();
            sim.steg();
            // Mob zero evaluates its next target on the third tick.
            sim.v[0].yaw = std::f32::consts::PI;
            sim.steg();
            assert_eq!(sim.v[0].mal, 2);
        }
    }

    #[test]
    fn scouts_leave_the_far_verge_passable_but_fight_on_approach() {
        use crate::sim::Sp;
        let mut sites = 0;
        for site in atlas()
            .sites
            .values()
            .filter(|s| matches!(s.work, Work::Outriders) && !s.rounds().is_empty())
        {
            sites += 1;
            let district = site.key / 128;
            let step = site.key % 128 - 96;
            let t = [0.211, 0.45, 0.789][step];
            let mid = coast_road(district, t);
            let away = (mid - site.anchor).normalize();
            for confront in [false, true] {
                let mut sim = Sim::ny(1);
                for &(slot, r) in site.rounds() {
                    let b = Bo {
                        id: ROAD | (site.key as u64) << 4 | slot as u64,
                        sort: r.sort,
                        pos: r.start,
                        folk: None,
                        nr: 0,
                    };
                    sim.lagg_till(ny_bo(&sim, &b));
                }
                let scouts = sim.v.len();
                // Include nearby natural enemies as well as this patrol.
                // The challenge control isolates the damage source.
                if !confront {
                    let c = Cell::vid(0, point(mid, 0.));
                    for x in c.x - 2..=c.x + 2 {
                        for z in c.z - 2..=c.z + 2 {
                            for b in befolkning(Cell { x, z, ..c }) {
                                if b.sort.def().lag == Lag::Kvav
                                    && !sim.ix.contains_key(&b.id)
                                    && flat(b.pos).distance(mid) < 90.
                                {
                                    sim.lagg_till(ny_bo(&sim, &b));
                                }
                            }
                        }
                    }
                }
                let mut traveled = 0f32;
                for _ in 0..900 {
                    sim.steg();
                    for guard in &sim.v[..scouts] {
                        traveled = traveled.max(guard.k.pos.distance(guard.hem));
                        assert!(
                            vag_avst(flat(guard.k.pos)) > 16.5,
                            "scout left verge at {:?}",
                            guard.k.pos
                        );
                    }
                }
                assert!(traveled > 2.);
                let path = |u: f32| coast_road(district, t + u) + away * 5.;
                let q = if confront {
                    flat(sim.v[0].k.pos) + away * 3.
                } else {
                    path(-0.02)
                };
                let mut visitor =
                    Varelse::ny(7, Spelare, 0, point(q, sim.varld.hojd(q.x, q.y, false)));
                visitor.sp = Some(Box::new(Sp::ny(Default::default(), 1, 1, 1)));
                visitor.nystat(sim.tid);
                let hp = visitor.hp;
                let player = sim.v.len();
                sim.lagg_till(visitor);
                if confront {
                    for _ in 0..120 {
                        sim.steg();
                    }
                    assert!(
                        sim.v[player].hp < hp,
                        "scouts did not strike at {}",
                        site.key
                    );
                } else {
                    for j in -9..=10 {
                        let dest = path(j as f32 * 0.002);
                        for _ in 0..55 {
                            let delta = dest - flat(sim.v[player].k.pos);
                            if delta.length() < 0.6 {
                                break;
                            }
                            sim.v[player].ind.dir = delta.normalize();
                            sim.steg();
                            assert!(
                                sim.v[..player].iter().all(|e| e.mal == 0),
                                "alert at {} from {:?}",
                                site.key,
                                sim.v[..player]
                                    .iter()
                                    .find(|e| e.mal != 0)
                                    .map(|e| (e.hem, e.k.pos, e.sort))
                            );
                        }
                        assert!(
                            dest.distance(flat(sim.v[player].k.pos)) < 0.7,
                            "blocked at {} {:?}",
                            site.key,
                            dest
                        );
                    }
                    assert_eq!(sim.v[player].hp, hp);
                }
            }
        }
        println!("{sites} guarded bends crossed and challenged");
        assert!(sites >= 4);
    }

    #[test]
    fn active_rounds_walk_between_real_landmarks() {
        let mut sim = Sim::ny(1);
        for &c in atlas().cells.keys() {
            let mut active = vec![];
            populate(c, &mut active);
            for b in active {
                if b.sort.def().lag != Lag::Kvav {
                    sim.lagg_till(ny_bo(&sim, &b));
                }
            }
        }
        let start = sim.v.iter().map(|e| e.k.pos).collect::<Vec<_>>();
        let mut moved = vec![0f32; start.len()];
        let mut times = vec![];
        let mut faults = HashMap::new();
        for tick in 0..900 {
            let time = Instant::now();
            sim.steg();
            if tick > 30 {
                times.push(time.elapsed().as_secs_f64() * 1000.);
            }
            assert_eq!(sim.v.len(), start.len());
            for (j, e) in sim.v.iter().enumerate() {
                let p = e.k.pos;
                moved[j] = moved[j].max(flat(start[j]).distance(flat(p)));
                if Cell::vid(0, p) != Cell::vid(0, e.hem)
                    || (p.y - sim.varld.hojd(p.x, p.z, false)).abs() > 0.05
                {
                    faults
                        .entry(e.id & 0xffff)
                        .or_insert((e.sort, tick, p, e.k.lage));
                }
            }
        }
        times.sort_by(f64::total_cmp);
        let idle = moved
            .iter()
            .enumerate()
            .filter(|(_, m)| **m < 1.)
            .map(|(i, _)| (sim.v[i].id & 0xffff, sim.v[i].sort))
            .collect::<Vec<_>>();
        println!(
            "{} surface walkers, {} moved, p95 {:.3}ms, {} footing faults",
            start.len(),
            start.len() - idle.len(),
            times[times.len() * 95 / 100],
            faults.len()
        );
        assert!(
            faults.is_empty(),
            "{:?}",
            faults.iter().take(6).collect::<Vec<_>>()
        );
        assert!(idle.is_empty(), "{idle:?}");
    }

    #[test]
    fn count_encounters() {
        let mut total = [0; 2];
        for x in -60..60 {
            for z in -60..60 {
                let mut v = original_population(Cell {
                    x,
                    z,
                    rum: 0,
                    under: false,
                });
                let count = |v: &[Bo]| v.iter().filter(|b| b.sort.def().lag == Lag::Kvav).count();
                total[0] += count(&v);
                populate(
                    Cell {
                        x,
                        z,
                        rum: 0,
                        under: false,
                    },
                    &mut v,
                );
                total[1] += count(&v);
            }
        }
        println!("Kvav population before and after {total:?}");
        assert!(total[1] > total[0]);
    }

    // The comparison above isolates the effect of the roads. This census
    // visits the final server roster after wildlife and safety filters too.
    #[test]
    #[ignore = "surveys all open-world cells and both depth bands"]
    fn count_post_filter_population() {
        let edge = (VARLD_R / CELL).ceil() as i16;
        let mut owners = HashMap::new();
        let mut layers = [[0usize; Sort::ANTAL]; 4];
        for under in [false, true] {
            for x in -edge..edge {
                for z in -edge..edge {
                    let cell = Cell { x, z, rum: 0, under };
                    for b in befolkning(cell) {
                        if let Some(previous) = owners.insert(b.id, cell) {
                            panic!("duplicate spawn {} in {previous:?} and {cell:?}", b.id);
                        }
                        assert_eq!(Cell::vid(0, b.pos), cell, "wrong cell for {}", b.id);
                        // Reach and Drift share a cell. Test the floor under
                        // this actor, not the projection of an island above it.
                        let layer = if under {
                            2
                        } else if o_hojd(b.pos).is_some() {
                            1
                        } else {
                            0
                        };
                        layers[layer][b.sort as usize] += 1;
                        layers[3][b.sort as usize] += 1;
                    }
                }
            }
        }
        assert_eq!(owners.len(), layers[3].iter().sum::<usize>());
        for (label, counts) in ["Reach", "High Drift", "Underfold", "All"].into_iter().zip(layers) {
            let mut breakdown = Vec::new();
            let mut enemies = 0;
            let mut bosses = 0;
            let mut mounts = 0;
            let mut rideable = 0;
            for (i, n) in counts.into_iter().enumerate() {
                if n == 0 {
                    continue;
                }
                let sort = Sort::fran(i as u8);
                let def = sort.def();
                breakdown.push((sort, def.namn[1], n));
                if sort.boss() {
                    bosses += n;
                } else if def.lag == Lag::Kvav {
                    enemies += n;
                }
                // Grudgebacks, giants and even a boss have saddle data.
                // Keep those out of the ordinary mount count.
                if let Some(rid) = def.rid {
                    rideable += n;
                    if rid.tam {
                        mounts += n;
                    }
                }
            }
            let folk = counts[Folk as usize];
            let leaders = counts[Ledare as usize];
            let giants = counts[Stenrygg as usize] + counts[Sandval as usize];
            println!(
                "{label} · {} spawns · {} distinct sorts · {} talkable ({folk} folk, {leaders} leaders) · \
                 {} guards · {enemies} non-boss enemies · {bosses} bosses · {giants} giants · \
                 {mounts} ordinary mounts · {rideable} rideable across all groups\n{breakdown:?}",
                counts.iter().sum::<usize>(), breakdown.len(), folk + leaders, counts[Vakt as usize],
            );
        }
    }

    #[test]
    fn each_round_has_feet_on_the_ground_and_one_owner() {
        let start = Instant::now();
        let mut ids = HashSet::new();
        let mut count = [0; 3];
        let mut residents = 0;
        let mut scouts = 0;
        let mut max = 0;
        for &c in atlas().cells.keys() {
            let mut active = vec![];
            populate(c, &mut active);
            max = max.max(active.len());
            for b in active {
                assert!(ids.insert(b.id));
                assert_eq!(Cell::vid(0, b.pos), c);
                count[if b.sort == Folk {
                    0
                } else if b.sort.def().lag == Lag::Kvav {
                    1
                } else {
                    2
                }] += 1;
            }
        }
        let survey = start.elapsed();
        let world = Varld::ny();
        for site in atlas().sites.values() {
            for (_, r) in site.rounds() {
                residents += 1;
                if matches!(site.work, Work::Outriders) {
                    scouts += 1;
                }
                for stop in 0..=20 {
                    let p = r.start.lerp(r.end, stop as f32 / 20.);
                    assert_eq!(Cell::vid(0, p), Cell::vid(0, r.start));
                    let q = flat(p);
                    assert!(
                        (world.hojd(q.x, q.y, false) - p.y).abs() < 2.5,
                        "steep slope at {p:?}"
                    );
                    if r.sort.def().lag == Lag::Kvav {
                        if matches!(site.work, Work::Outriders) {
                            assert!(vag_avst(q) > 16.);
                        } else {
                            assert!(vag_avst(q) > 58.);
                        }
                        assert_ne!(zon(0, p), Zon::Fred);
                    } else {
                        assert!(vag_avst(q) > 2.1);
                    }
                }
            }
        }
        println!(
            "survey {survey:?}, {} camps, {count:?} locals / enemies / mounts, peak +{max}",
            atlas().sites.len()
        );
        println!("{scouts} scouts");
        assert!(scouts > 4);
        assert_eq!(residents, ids.len());
        assert!(count[0] > 180 && count[1] > 40 && count[2] > 300 && max <= 12);
    }

    #[test]
    fn walks_have_shorter_gaps_between_people_or_wildlife() {
        let mut natural = HashMap::new();
        let mut survey = |label: &str, walks: Vec<Vec<Vec2>>| {
            let mut worst = [0.; 2];
            let mut total = 0.;
            for path in walks {
                let mut gap = [0f32; 2];
                for pair in path.windows(2) {
                    let dist = pair[0].distance(pair[1]);
                    total += dist;
                    let steps = (dist / 6.).ceil() as usize;
                    for k in 0..steps {
                        let p = pair[0].lerp(pair[1], k as f32 / steps as f32);
                        assert!(vag_avst(p) < 1.5, "{label} {p:?}");
                        let cell = Cell::vid(0, point(p, 0.));
                        let mut seen = [false; 2];
                        for x in cell.x - 1..=cell.x + 1 {
                            for z in cell.z - 1..=cell.z + 1 {
                                let c = Cell { x, z, ..cell };
                                let here = natural.entry(c).or_insert_with(|| {
                                    let mut orig = original_population(c);
                                    let n = orig.len();
                                    let mut extra = vec![];
                                    populate(c, &mut extra);
                                    orig.extend(extra);
                                    orig.into_iter()
                                        .enumerate()
                                        .filter(|(_, b)| {
                                            b.pos.y < 125.
                                                && (matches!(b.sort, Folk | Vakt | Ledare)
                                                    || b.sort.def().lag == Lag::Vild)
                                        })
                                        .map(|(i, b)| (usize::from(i >= n), flat(b.pos)))
                                        .collect::<Vec<_>>()
                                });
                                for &(i, q) in here.iter() {
                                    if p.distance(q) < 35. {
                                        seen[i] = true;
                                    }
                                }
                            }
                        }
                        seen[1] |= seen[0];
                        for i in 0..2 {
                            gap[i] = if seen[i] {
                                0.
                            } else {
                                gap[i] + dist / steps as f32
                            };
                            worst[i] = gap[i].max(worst[i]);
                        }
                    }
                }
            }
            println!("{label} {total:.0}m, longest gap before / after {worst:?}");
            assert!(worst[1] < worst[0] && worst[1] < 185.);
        };
        survey(
            "homes",
            (0..4)
                .map(|i| {
                    let out = by(i).normalize();
                    let first = out * INLAND_TRAIL[0].x + out.perp() * INLAND_TRAIL[0].y;
                    let mut path = if i == 0 {karna::varld::foundry::LANE.to_vec()} else {std::iter::once(by(i)).chain(karna::varld::villages::way_out(i, first)).collect()};
                    path.extend(INLAND_TRAIL.map(|q| out * q.x + out.perp() * q.y));
                    path.push(out * 2688.);
                    path
                })
                .collect(),
        );
        survey(
            "ports",
            (0..12)
                .map(|i| (0..=128).map(|j| coast_road(i, j as f32 / 128.)).collect())
                .collect(),
        );
        survey(
            "workplaces",
            YTTRE
                .iter()
                .map(|o| vec![o.mal(0), o.mitt, o.mal(1)])
                .collect(),
        );
    }
}

#[cfg(test)]
mod visibility;
