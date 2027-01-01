//! Offline extension of the survey. Roads grow from existing paving, not from
//! a regular tiling. The bank, dry ground and existing deeds can veto any turn.
//! Only the accepted book is used by a running game.
use super::*;
use crate::varld::towns::{all, fields};
use std::collections::BTreeMap;

const COURT: u32 = 0;
const STEAD: u32 = 1;
const HAMLET: u32 = 2;
const MARKET: u32 = 3;
const CROFT: u32 = 4;
const CELL: f32 = 40.;

// Bounds checks are local even when a port has thousands of plots.
#[derive(Default)]
struct Reserve(BTreeMap<(i32, i32), Vec<Space>>);
impl Reserve {
    fn keys(s: Space) -> impl Iterator<Item = (i32, i32)> {
        let r = Vec2::splat(s.half.length());
        let a = ((s.p - r) / CELL).floor().as_ivec2();
        let b = ((s.p + r) / CELL).floor().as_ivec2();
        (a.x..=b.x).flat_map(move |x| (a.y..=b.y).map(move |y| (x, y)))
    }
    fn add(&mut self, s: Space) {
        for k in Self::keys(s) {
            self.0.entry(k).or_default().push(s);
        }
    }
    fn touches(&self, s: Space) -> bool {
        Self::keys(s).any(|k| {
            self.0
                .get(&k)
                .is_some_and(|v| v.iter().any(|a| a.touches(s)))
        })
    }
}
struct Survey {
    id: usize,
    town: Town,
    stone: Reserve,
    lanes: Reserve,
    g: Ground,
}
impl Survey {
    fn new(id: usize) -> Self {
        let old = &all()[id];
        let mut stone = Reserve::default();
        for b in &old.buildings {
            stone.add(Space::lot(b));
        }
        for f in fields::plots() {
            stone.add(Space {
                p: f.centre,
                x: f.x,
                half: f.half + Vec2::splat(1.),
            });
        }
        let mut lanes = Reserve::default();
        for s in protected(old, id, &districts::streets(id, old)) {
            lanes.add(s);
        }
        for &(a, b, w) in &old.lanes {
            lanes.add(Space::road(xz(a), xz(b), w));
        }
        Self {
            id,
            town: empty(id),
            stone,
            lanes,
            g: Ground::for_town(old),
        }
    }
    // A crossing uses the same height and water tests as the older streets.
    // Keep only endpoints in the book. Paving samples the terrain again.
    fn path(&mut self, a: Vec2, b: Vec2, w: f32) -> Option<(Vec3, Vec3, f32)> {
        let d = a.distance(b);
        if d < 0.32 || self.stone.touches(Space::road(a, b, w)) {
            return None;
        }
        let n = (d / 1.65).ceil() as i32;
        let edge = (b - a).normalize().perp() * w;
        let first = self.g.paved(a, edge)?;
        let mut last = first;
        for i in 1..=n {
            let at = if i == n {
                b
            } else {
                a.lerp(b, i as f32 / n as f32)
            };
            let p = self.g.paved(at, edge)?;
            if (p.y - last.y).abs() > 0.34 * xz(last).distance(at) {
                return None;
            }
            last = p;
        }
        Some((first, last, w))
    }
    fn keep(&mut self, link: (Vec3, Vec3, f32)) {
        let (a, b, w) = link;
        // An oriented strip must not have a square end the size of the road.
        let v = xz(b) - xz(a);
        self.lanes.add(Space {
            p: xz(a) + v * 0.5,
            x: v.normalize(),
            half: vec2(v.length() * 0.5 + 0.12, w),
        });
        self.town.lanes.push(link);
    }
    fn house(
        &mut self,
        at: Vec2,
        out: Vec2,
        setback: f32,
        form: u32,
        ticket: i32,
        kind: Use,
    ) -> bool {
        let r = |i| hash(ticket, i);
        let hx = 5.2 + 1.98 * r(52);
        let hz = 5.75 + 1.73 * r(53);
        let p = at + out * (hz + setback);
        let rural = matches!(form, STEAD | CROFT);
        let floors = match form {
            COURT => 2 + (3.4 * r(54)) as u8,
            MARKET => 2 + (3. * r(54)) as u8,
            HAMLET => 1 + (2.65 * r(54)) as u8,
            _ => 1 + (r(54) > 0.59) as u8,
        };
        let climate = reach::climate(p);
        let w = climate.max_element();
        let style = if w == climate.x {
            if rural || r(12) < 0.6 {
                Style::Frost
            } else {
                Style::Slate
            }
        } else if w == climate.y {
            if r(12) < 0.76 {
                Style::Ochre
            } else {
                Style::Sail
            }
        } else if w == climate.z {
            if r(12) < 0.77 {
                Style::Cinder
            } else {
                Style::Slate
            }
        } else if rural || r(12) < 0.47 {
            Style::Timber
        } else {
            Style::Salt
        };
        let seed = 3_400_000_000
            + form * 100_000_000
            + (self.id as u32) * 1_000_000
            + self.town.buildings.len() as u32;
        let mut b = Building {
            pos: vec3(p.x, 0., p.y),
            hx,
            hz,
            kind,
            style,
            seed,
            floors,
            yaw: (-out.x).atan2(-out.y),
            rise: 0.,
            foundation: 0.,
        };
        // No house is a copy of one built just before it on the same corner.
        let cut = |h: &Building| (h.style, h.floors, h.hx.round() as i32, h.hz.round() as i32);
        for _ in 0..3 {
            let near = self.town.buildings.iter().rev().take(6);
            if !rural && near.into_iter().any(|h| cut(h) == cut(&b)) {
                let low = if form == HAMLET { 1 } else { 2 };
                b.floors = low + (b.floors + 1 - low) % 3;
            }
        }
        let lot = Space::lot(&b);
        if self.stone.touches(lot)
            || self.lanes.touches(lot)
            || prospect::crosses_view(p, hx.hypot(hz) + 2.)
        {
            return false;
        }
        let stop = xz(b.world(vec3(0., 0., hz + 2.35)));
        let Some(link) = self.path(at, stop, if rural { 0.96 } else { 1.17 }) else {
            return false;
        };
        if self.g.place(&mut b).is_none() || b.pos.y + 3.4 * b.floors as f32 + 5. > 149. {
            return false;
        }
        self.keep(link);
        self.stone.add(lot);
        self.town.buildings.push(b);
        true
    }
    /// Is there level, dry ground for houses along most of this stretch?
    fn buildable(&mut self, u: Vec2, v: Vec2) -> bool {
        let side = (v - u).normalize().perp();
        let n = (u.distance(v) / 7.).ceil() as i32;
        let mut good = 0;
        for i in 0..n {
            let p = u.lerp(v, (i as f32 + 0.5) / n as f32);
            for s in [-1., 1.] {
                let h = [5., 11., 18.].map(|d| self.g.bed(p + side * s * d));
                if let [Some(a), Some(b), Some(c)] = h
                    && a.max(b).max(c) - a.min(b).min(c) < 1.3
                {
                    good += 1;
                }
            }
        }
        good * 4 >= n * 6
    }
    /// Gables stand side by side, two metres apart, and step a little in and
    /// out of line. Court quarters stand tall and hamlet lanes stay low.
    /// A missing plot now and then is a passage or a yard gate.
    fn rows(&mut self, u: Vec2, v: Vec2, w: f32, form: u32, key: i32) {
        let along = (v - u).normalize();
        for s in 0..2 {
            let out = along.perp() * (1. - 2. * s as f32);
            let (mut d, mut k) = (1.5, 0);
            loop {
                let ticket = key.wrapping_mul(151).wrapping_add(43 * s + k);
                let q = |i| hash(ticket, i);
                let half = 5.2 + 1.98 * q(52) + 1.35;
                if k > 24 || d + 2. * half > u.distance(v) + 1.5 {
                    break;
                }
                let kind = match q(3) {
                    n if n < 0.23 => Use::Hall,
                    n if n < 0.57 => Use::Shop,
                    _ => Use::House,
                };
                let lean = Vec2::from_angle((q(1) - 0.5) * 0.06).rotate(out);
                let setback = w + 3.75 + 0.9 * q(2);
                let at = u + along * (d + half);
                let built = q(6) > 0.07 && self.house(at, lean, setback, form, ticket, kind);
                d += if built { 2. * half } else { 3. };
                k += 1;
            }
        }
    }
    // Families built against one side of a lane before its workshops filled
    // the opposite bank. A few back courts retain a separate, crooked neck.
    fn populate(&mut self, a: Vec2, knee: Vec2, end: Vec2, form: u32, key: i32) {
        let axis = (end - knee).normalize();
        let r = |i| hash(key, i);
        let before = self.town.buildings.len();
        if form == MARKET {
            for (j, (u, v)) in [(a, knee), (knee, end)].into_iter().enumerate() {
                let along = (v - u).normalize();
                for s in 0..2 {
                    let mut d = 6. + r(40 + s + 2 * j as i32) * 11.;
                    let mut k = 0;
                    while d < u.distance(v) - 3. {
                        let ticket = key
                            .wrapping_mul(151)
                            .wrapping_add(43 * s + j as i32 * 17 + k);
                        let q = |i| hash(ticket, i);
                        let out = Vec2::from_angle((q(1) - 0.5) * 0.46)
                            .rotate(along.perp() * (1. - 2. * s as f32));
                        let kind = if q(3) < 0.25 {
                            Use::Hall
                        } else if q(3) < 0.75 {
                            Use::Shop
                        } else {
                            Use::House
                        };
                        self.house(u + along * d, out, 5.9 + q(2) * 6.8, form, ticket, kind);
                        d += 15. + 6. * q(5);
                        k += 1;
                    }
                }
            }
        } else if form == COURT && r(66) < 0.63 {
            // The first hall lies across the old path. A long wing follows
            // the plot boundary. The short return either leans away from
            // the cart entrance or pinches it into a narrow passage.
            let swing = (r(70) - 0.5) * 0.46;
            let across = axis.perp();
            let hand = if r(74) < 0.5 { 1. } else { -1. };
            let close = 12. + r(75) * 4.;
            self.house(
                end,
                Vec2::from_angle(swing).rotate(axis),
                close,
                form,
                key,
                Use::Shop,
            );
            for (i, side) in [hand, -hand].into_iter().enumerate() {
                let out = Vec2::from_angle((r(79 + i as i32) - 0.5) * 0.24).rotate(across * side);
                let width = 8.3 + r(76 + i as i32) * 6.7;
                self.house(
                    end,
                    out,
                    width,
                    form,
                    key.wrapping_add(1 + i as i32),
                    Use::House,
                );
                if (i == 0 || r(80) > 0.42) && end.distance(knee) > 20. {
                    let gate = end - axis * (17.5 + 2.7 * r(81 + i as i32));
                    self.house(
                        gate,
                        out,
                        width + r(86) * 4.,
                        form,
                        key.wrapping_add(3 + i as i32),
                        if i == 0 { Use::Hall } else { Use::House },
                    );
                }
            }
        } else if form == CROFT {
            let out = Vec2::from_angle(r(11) * 1.8 - 0.9).rotate(axis);
            self.house(
                end,
                out,
                5. + r(5) * 6.,
                form,
                key,
                if r(8) < 0.84 { Use::House } else { Use::Shop },
            );
        } else {
            // Different histories leave a cut corner, missing short wing,
            // staggered yard, long stock pen, or an almost closed court.
            let (count, radius, opening) = match form {
                COURT => (
                    5 + (3. * r(21)) as i32,
                    12.3 + 6.6 * r(22),
                    0.68 + 0.43 * r(23),
                ),
                STEAD => (
                    3 + (2. * r(21)) as i32,
                    12. + 9. * r(22),
                    1.05 + 0.55 * r(23),
                ),
                _ => (
                    4 + (3. * r(21)) as i32,
                    15. + 10. * r(22),
                    0.83 + 0.78 * r(23),
                ),
            };
            let angle = std::f32::consts::PI - opening;
            let turn = r(30) * 0.42 - 0.21;
            for k in 0..count {
                let ticket = key.wrapping_mul(147).wrapping_add(k);
                let q = |i| hash(ticket, i);
                let t = -angle
                    + 2. * angle * (k as f32 / (count - 1) as f32)
                    + turn
                    + 0.22 * (q(0) - 0.5);
                let mut out = Vec2::from_angle(t).rotate(axis);
                let stretch = 1. + 0.34 * turn * t;
                let kind = if form == STEAD {
                    match k {
                        0 => Use::House,
                        1 => Use::Hall,
                        _ if q(3) < 0.34 => Use::Shop,
                        _ => Use::House,
                    }
                } else if q(3) < 0.235 {
                    Use::Hall
                } else if q(3) < 0.53 {
                    Use::Shop
                } else {
                    Use::House
                };
                // A wing tied to the old property line faces across its
                // neighbour, instead of pointing every door at one spot.
                if k % 2 == 1 {
                    out = Vec2::from_angle((q(4) - 0.5) * 0.51).rotate(out);
                }
                self.house(
                    end,
                    out,
                    (radius * stretch + q(2) * 4.).max(8.),
                    form,
                    ticket,
                    kind,
                );
            }
        }
        if self.town.buildings.len() == before {
            self.house(
                end,
                axis,
                7.,
                if form == STEAD { CROFT } else { form },
                key,
                Use::House,
            );
        }
    }
}

#[derive(Clone, Copy)]
struct Fork {
    p: Vec2,
    dir: Vec2,
    depth: u32,
}
fn grow(id: usize, target: usize) -> (Town, Vec<u32>) {
    let old = &all()[id];
    let mut s = Survey::new(id);
    let mut forks = Vec::new();
    let mut nodes = Reserve::default();
    let mut corners = Vec::new();
    // Start at actual paving stones around the perimeter, never a point
    // chosen in the sea or on the other side of a wall.
    for i in 0..21 {
        let dir = Vec2::from_angle(i as f32 * std::f32::consts::TAU / 21.);
        let (_, v, _) = old
            .lanes
            .iter()
            .max_by(|a, b| {
                let score = |p: Vec3| (xz(p) - old.centre).dot(dir);
                score(a.1).total_cmp(&score(b.1))
            })
            .unwrap();
        forks.push(Fork {
            p: xz(*v),
            dir,
            depth: 0,
        });
    }
    let mut cursor = 0;
    while cursor < forks.len() && s.town.buildings.len() < target && cursor < target * 40 {
        let f = forks[cursor];
        cursor += 1;
        // Hemmed in on every side. Try each corner again with new bearings.
        if cursor == forks.len() {
            forks.extend_from_within(..);
        }
        let key = (id as i32 * 1_000_000 + cursor as i32).wrapping_mul(9973);
        let r = |n| hash(key, n);
        let mut made = 0;
        for j in 0..10 {
            let turn = match j {
                0 => 0.,
                1 => 1.15,
                2 => -1.28,
                3 => 0.62,
                4 => -0.64,
                _ => (r(j + 100) - 0.5) * 4.5,
            };
            let ticket = key.wrapping_add(j * 13571);
            let q = |i| hash(ticket, i);
            let city =
                matches!(id, 0..=3 | 9 | 13) && f.p.distance(old.centre) < 910. + q(2) * 410.;
            let form = match q(3) {
                n if city && n < 0.34 => COURT,
                n if city && n < 0.84 => MARKET,
                n if !city && n < 0.35 => STEAD,
                n if !city && n < 0.48 => CROFT,
                n if !city && n < 0.61 => MARKET,
                _ => HAMLET,
            };
            let side = if r(33) < 0.5 { 1. } else { -1. };
            let dir = Vec2::from_angle(turn * side + (q(1) - 0.5) * 0.75).rotate(f.dir);
            let len = if city {
                84. + 56. * q(4)
            } else {
                78. + 86. * q(4)
            };
            let knee = f.p + dir * (len * (0.32 + 0.27 * q(5)));
            let exit = Vec2::from_angle((q(6) - 0.5) * 1.1).rotate(dir);
            let end = knee + exit * (len - knee.distance(f.p));
            let clearance = if city { 27. } else { 33. };
            let node = Space {
                p: end,
                x: Vec2::X,
                half: Vec2::splat(clearance),
            };
            if nodes.touches(node) || end.distance(old.centre) > 5900. {
                continue;
            }
            let w = if city {
                1.9 + q(9) * 0.9
            } else {
                1.12 + q(9) * 0.67
            };
            if city && !(s.buildable(f.p, knee) && s.buildable(knee, end)) {
                continue;
            }
            let Some(first) = s.path(f.p, knee, w) else {
                continue;
            };
            let Some(last) = s.path(knee, end, if city || form == MARKET { w } else { 1.19 })
            else {
                continue;
            };
            nodes.add(node);
            s.keep(first);
            s.keep(last);
            let mut streets = vec![];
            // Join older paths when they can be reached over dry ground.
            // A second exit need not point at the centre of the district.
            if q(16) < 0.64 {
                let nearest = corners
                    .iter()
                    .copied()
                    .filter(|&p| p != f.p && knee.distance_squared(p) < 92. * 92.)
                    .min_by(|&a, &b| {
                        knee.distance_squared(a)
                            .total_cmp(&knee.distance_squared(b))
                    });
                if let Some(p) = nearest
                    && (!city || s.buildable(knee, p))
                    && let Some(link) = s.path(knee, p, if city { w } else { 1.08 })
                {
                    s.keep(link);
                    streets.push((knee, p));
                }
            }
            corners.push(knee);
            if city {
                streets.extend([(f.p, knee), (knee, end)]);
                for (k, (u, v)) in streets.into_iter().enumerate() {
                    s.rows(u, v, w, form, ticket.wrapping_add(7919 * k as i32));
                }
                // A court or a hamlet closes the far end where there is room.
                if form != MARKET {
                    s.populate(f.p, knee, end, form, ticket);
                }
            } else {
                s.populate(f.p, knee, end, form, ticket);
            }
            forks.push(Fork {
                p: if form == MARKET || q(8) < 0.45 {
                    end
                } else {
                    knee
                },
                dir: exit,
                depth: f.depth + 1,
            });
            if city || form != MARKET && q(7) < 0.59 {
                forks.push(Fork {
                    p: if city { knee } else { end },
                    dir: exit,
                    depth: f.depth + 1,
                });
            }
            made += 1;
            if made >= 2 || f.depth > 0 && q(10) < 0.22 {
                break;
            }
        }
        if s.g.heights.len() > 360_000 {
            s.g.heights.clear();
        }
    }
    let mut styles = [0; 5];
    let (mut beds, mut jobs) = (0, 0);
    for b in &s.town.buildings {
        styles[((b.seed - 3_400_000_000) / 100_000_000) as usize] += 1;
        let work = match b.kind {
            Use::Hall => b.floors,
            Use::Shop => 1,
            _ => 0,
        };
        beds += u32::from(b.floors - work);
        jobs += u32::from(work);
    }
    eprintln!(
        "{id} {} {} plots {styles:?}, {beds} domestic floors, {jobs} work floors, {} links",
        old.name,
        s.town.buildings.len(),
        s.town.lanes.len()
    );
    let mut gardens = vec![];
    for b in &s.town.buildings {
        if !matches!(b.seed / 100_000_000, 35 | 38) || b.kind == Use::Hall {
            continue;
        }
        let g = fields::kitchen(b);
        let space = Space {
            p: g.centre,
            x: g.x,
            half: g.half + Vec2::splat(1.05),
        };
        if s.stone.touches(space) || s.lanes.touches(space) {
            continue;
        }
        let dry = (-6..=6).all(|x| {
            (-7..=7).all(|y| {
                s.g.bed(g.at(g.half.x * x as f32 / 6., g.half.y * y as f32 / 7.))
                    .is_some_and(|h| (h - b.pos.y).abs() < 1.65)
            })
        });
        if dry {
            gardens.push(b.seed);
            s.stone.add(space);
        }
    }
    (s.town, gardens)
}

// Use exact IEEE metres in the shared book. A different last trigonometric
// bit on a second platform must never move a house or change a family's key.
fn write(out: &mut Vec<u8>, id: usize, t: Town) {
    out.push(id as u8);
    out.extend((t.buildings.len() as u32).to_le_bytes());
    out.extend((t.lanes.len() as u32).to_le_bytes());
    for b in t.buildings {
        out.extend([b.kind as u8, b.style as u8, b.floors]);
        out.extend(b.seed.to_le_bytes());
        for v in [
            b.pos.x,
            b.pos.y,
            b.pos.z,
            b.yaw,
            b.hx,
            b.hz,
            b.foundation,
            b.rise,
        ] {
            out.extend(v.to_le_bytes());
        }
    }
    for (a, b, w) in t.lanes {
        for v in [a.x, a.y, a.z, b.x, b.y, b.z, w] {
            out.extend(v.to_le_bytes());
        }
    }
}
#[test]
#[ignore = "Regenerate the second survey book after changing the outer districts"]
fn write_growth() {
    let mut out = b"VYR1".to_vec();
    // Only the ports are surveyed again. The six country wards need no new
    // streets, so every home there keeps its plot and number.
    let runs = [
        (0, 4900),
        (1, 5200),
        (2, 4400),
        (3, 4700),
        (9, 3800),
        (13, 3050),
    ];
    let port = |seed: u32| runs.iter().any(|r| r.0 == seed as usize / 1_000_000 % 100);
    let mut gardens: Vec<u32> = include_bytes!("../gardens.bin")
        .chunks_exact(4)
        .map(|w| u32::from_le_bytes(w.try_into().unwrap()))
        .filter(|&seed| !port(seed))
        .collect();
    let mut towns = std::collections::HashMap::new();
    std::thread::scope(|scope| {
        let workers: Vec<_> = runs
            .iter()
            .map(|&(i, n)| (i, scope.spawn(move || grow(i, n))))
            .collect();
        for (i, handle) in workers {
            let (town, accepted) = handle.join().unwrap();
            gardens.extend(accepted);
            towns.insert(i, town);
        }
    });
    for t in crate::varld::towns::outer() {
        let id = t.buildings[0].seed as usize / 1_000_000 % 100;
        write(&mut out, id, towns.remove(&id).unwrap_or_else(|| t.clone()));
    }
    gardens.sort_unstable();
    eprintln!("{} kitchen plots", gardens.len());
    std::fs::write(
        "src/varld/towns/places/gardens.bin",
        gardens
            .into_iter()
            .flat_map(u32::to_le_bytes)
            .collect::<Vec<_>>(),
    )
    .unwrap();
    std::fs::write("src/varld/towns/places/growth.bin", out).unwrap();
}
