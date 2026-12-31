//! Editing tool for the survey book. Rebuild only after changing a district or
//! the terrain below it, inspect the diff and run all the approach tests.
//! cargo test -p karna --lib write_town_survey -- --ignored --nocapture
use super::*;
use crate::varld::towns::{Front, apron_depth};
use crate::{
    brus::hash,
    varld::{
        self,
        expanse::{landings, prospect},
        passages,
    },
};
use glam::Vec2;
use std::{collections::HashMap, fmt::Write};

mod growth;
mod quarters;

pub(super) struct Street {
    pub path: Vec<Vec2>,
    pub style: Style,
    pub tenants: &'static [Use],
    pub width: f32,
    pub existing: bool,
}

#[derive(Clone, Copy)]
struct Space {
    p: Vec2,
    x: Vec2,
    half: Vec2,
}
impl Space {
    fn span(self, a: Vec2) -> f32 {
        self.half.x * self.x.dot(a).abs() + self.half.y * self.x.perp_dot(a).abs()
    }
    fn touches(self, b: Self) -> bool {
        let d = self.p - b.p;
        [self.x, self.x.perp(), b.x, b.x.perp()]
            .into_iter()
            .all(|a| d.dot(a).abs() < self.span(a) + b.span(a))
    }
    fn road(a: Vec2, b: Vec2, w: f32) -> Self {
        Self {
            p: a.lerp(b, 0.5),
            x: (b - a).normalize(),
            half: vec2(a.distance(b) * 0.5 + w, w),
        }
    }
    fn lot(b: &Building) -> Self {
        if b.front() == Front::Glass {
            return Self {
                p: xz(b.pos),
                x: Vec2::from_angle(-b.yaw),
                half: vec2(b.hx + 2.65, b.hz + 3.45),
            };
        }
        // Reserve room on three sides for eaves and traffic. The front
        // has its own stair landing, also for the stable's wider entrance.
        Self {
            p: xz(b.world(vec3(0., 0., 1.15))),
            x: Vec2::from_angle(-b.yaw),
            half: vec2(b.hx + 1.15, b.hz + 2.30),
        }
    }
}
pub(super) fn overlaps(a: &Building, b: &Building) -> bool {
    if matches!(a.front(), Front::Terrace | Front::Neon) && a.seed / 10_000 == b.seed / 10_000 {
        // Adjacent lots in a surveyed row meet along the party wall.
        // Test the whole floor plate and entrance stoop with a tolerance
        // of ten micrometres for projection into the local frame.
        let row = |b: &Building| Space {
            p: xz(b.pos),
            x: Vec2::from_angle(-b.yaw),
            half: vec2(b.hx - 0.00001, b.hz + apron_depth(b)),
        };
        return row(a).touches(row(b));
    }
    Space::lot(a).touches(Space::lot(b))
}

struct Ground {
    layer: Layer,
    isle: Option<sky::Isle>,
    heights: HashMap<(i32, i32), f32>,
}
impl Ground {
    fn for_town(t: &Town) -> Self {
        Self {
            layer: t.layer,
            isle: sky::all().iter().find(|o| o.centre == t.centre).copied(),
            heights: HashMap::new(),
        }
    }
    // Cache the expensive vertices, keeping the collision mesh diagonal.
    fn bed(&mut self, p: Vec2) -> Option<f32> {
        if self.layer == Layer::Drift {
            let o = self.isle?;
            let q = p - o.centre;
            let (h, n) = o.deck(q)?;
            let pos = vec3(p.x, h, p.y);
            return (n.y >= 0.855 && !sky::glacier(pos) && sky::water(pos).is_none()).then_some(h);
        }
        let lo = (p * 0.5).floor() * 2.;
        let v = (p - lo) * 0.5;
        let f = if self.layer == Layer::Reach {
            varld::hojd
        } else {
            varld::hojd_under
        };
        let h = varld::Bit::triangle(
            [
                lo,
                lo + Vec2::X * 2.,
                lo + Vec2::Y * 2.,
                lo + Vec2::splat(2.),
            ]
            .map(|c| {
                *self
                    .heights
                    .entry((c.x as i32, c.y as i32))
                    .or_insert_with(|| f(c.x, c.y))
            }),
            v.x,
            v.y,
        );
        let dry = if self.layer == Layer::Reach {
            h > 0.85 && reach::contact(p).is_none_or(|s| h > s.level + 0.35 && !s.glacier)
        } else {
            deep::waters::sample(p).is_none_or(|s| h > s.level + 0.40)
        };
        dry.then_some(h)
    }
    fn paved(&mut self, p: Vec2, edge: Vec2) -> Option<Vec3> {
        let h = self.bed(p)?;
        if (self.bed(p - edge)? - h).abs() > 0.45 * edge.length()
            || (self.bed(p + edge)? - h).abs() > 0.45 * edge.length()
        {
            return None;
        }
        Some(vec3(p.x, h, p.y))
    }
    fn place(&mut self, b: &mut Building) -> Option<()> {
        use Use::*;
        let q = |x, z| xz(b.world(vec3(x, 0., z)));
        let cap = match b.kind {
            Stable => 0.40,
            Tent => 0.48,
            Monument => 1.35,
            _ => 1.27,
        };
        let foot = b.hz + 2.4;
        let h = self.bed(q(0., foot))?;
        let mut high = h;
        let mut low = h;
        let island = self.layer == Layer::Drift;
        // The soft peat pockets at Wispwater need piles. Keep the weight
        // of a full masonry footing on the firm tongue above the fen.
        let fen = self.layer == Layer::Reach
            && xz(b.pos).distance_squared(reach::SIGHTS[15].1) < 400. * 400.;
        let mut sample = |p: Vec2| {
            let y = self.bed(p)?;
            if fen && reach::ground(p, y, 1.).material == crate::kemi::Mark::Torv {
                return None;
            }
            high = high.max(y);
            low = low.min(y);
            (high - h <= cap - 0.085 && high - low <= 2.25).then_some(())
        };
        for x in [-b.hx, 0., b.hx] {
            for z in [-b.hz, b.hz] {
                sample(q(x, z))?;
            }
        }
        let sleeve = if b.kind == Stable { 2.90 } else { 1.30 };
        for x in [-sleeve, sleeve] {
            sample(q(x, foot))?;
        }
        // The entire floor plate, including loose soil outside a tent's seams.
        let nx = (2. * b.hx).ceil() as i32;
        let nz = (2. * b.hz).ceil() as i32;
        for i in 0..=nx {
            for j in 0..=nz {
                sample(q(
                    b.hx * (2. * i as f32 / nx as f32 - 1.),
                    b.hz * (2. * j as f32 / nz as f32 - 1.),
                ))?;
            }
        }
        for x in [-sleeve, 0., sleeve] {
            for z in [0.6, 1.2, 1.8] {
                sample(q(x, b.hz + z))?;
            }
        }
        // Capture every vertex in the plan as well, even a sharp one
        // missed by the rotated metre grid near a cut.
        if !island {
            let r = b.hx.hypot(b.hz).ceil() as i32 / 2 + 1;
            let centre = (xz(b.pos) / 2.).floor() * 2.;
            for i in -r..=r {
                for j in -r..=r {
                    let p = centre + vec2(i as f32, j as f32) * 2.;
                    let local = xz(b.local(vec3(p.x, 0., p.y))).abs();
                    if local.x < b.hx + 0.4 && local.y < b.hz + 0.4 {
                        sample(p)?;
                    }
                }
            }
        }
        b.pos.y = high + 0.085;
        b.rise = b.pos.y - h;
        b.foundation = b.pos.y - low + 0.48;
        Some(())
    }
}

fn protected(t: &Town, id: usize, paths: &[Street]) -> Vec<Space> {
    let c = t.centre;
    let mut areas = vec![];
    let mut strip = |p: &[Vec2], w: f32| {
        for pair in p.windows(2) {
            areas.push(Space::road(pair[0], pair[1], w));
        }
    };
    for s in paths {
        strip(&s.path, s.width);
    }
    if t.layer == Layer::Reach {
        strip(&prospect::trail(id), 3.6);
        strip(prospect::work_path(id), 3.6);
        if id < 4 {
            strip(&landings::tracks()[id], 4.6);
            if id == 3 {
                strip(&landings::tracks()[4], 4.6);
            }
        }
    }
    if id >= 56 {
        let (_, index, station) = BYWAYS[id - 56];
        let road = deep::roads()[index];
        let path: Vec<_> = (-14..=14)
            .map(|k| road.point(station + k as f32 * 10. / road.length()))
            .collect();
        strip(&path, 6.8);
    }
    if t.layer == Layer::Under && id < 56 {
        strip(&deep::trails()[id - 40].path, 3.);
        strip(&[c, c + deep::chamber_bearing(id - 40) * 170.], 4.);
        for r in deep::roads() {
            for (end, sign) in [(0., 1.), (1., -1.)] {
                if c.distance(r.point(end)) < 10. {
                    let path: Vec<_> = (0..=14)
                        .map(|k| r.point(end + sign * k as f32 * 20. / r.length()))
                        .collect();
                    strip(&path, 6.8);
                }
            }
        }
    }
    if t.layer == Layer::Drift {
        let isle = sky::all().iter().find(|o| o.centre == c).unwrap();
        let way = isle.landing().unwrap().points.map(|q| q + c);
        strip(&way, 2.4);
        strip(&[way[0], way[7]], 4.1);
        if id == 22 {
            // At Ovenbird a second take-off crosses the shoulder on the
            // way back to the drying yard. A roof here stalls the wing.
            let yard = *landings::tracks()[2].last().unwrap();
            strip(&[way[0], yard], 7.5);
        }
    } else {
        for cut in passages::cuts() {
            let lines = if t.layer == Layer::Reach {
                &cut.surface
            } else {
                &cut.lower
            };
            if c.distance(xz(lines[0])) < 500. {
                strip(&lines.iter().copied().map(xz).collect::<Vec<_>>(), 7.);
            }
        }
        areas.push(Space {
            p: c,
            x: Vec2::X,
            half: Vec2::splat(13.),
        });
    }
    if id < 4 {
        for f in landings::fixtures().iter().filter(|f| f.port == id) {
            areas.push(Space {
                p: vec2(f.solid.x, f.solid.z),
                x: Vec2::X,
                half: Vec2::splat(5.),
            });
        }
    }
    areas
}

fn design(kind: Use, style: Style, seed: u32) -> Building {
    use Use::*;
    let roll = |n| hash(seed as i32, n);
    let houses = if roll(6) < 0.48 { 1 } else { 2 };
    let (a, b, u, v, floors) = match kind {
        House if houses == 1 => (3.25, 3.55, 1.85, 1.50, 1),
        House => (3.95, 5.05, 1.80, 1.60, 2),
        Shop => (4.15, 5.15, 2.10, 1.45, houses),
        Forge => (4.45, 4.65, 1.75, 2.15, 1),
        Stable => (5.30, 5.50, 1.75, 2.40, 1),
        Barn => (4.60, 6.45, 1.75, 2.85, 1),
        Inn => (5.10, 5.90, 2.30, 1.85, 2),
        Hall => (6.25, 6.45, 2.60, 2.50, 2),
        Tower => (3.91, 5.01, 0.80, 0.85, 3 + (roll(9) > 0.42) as u8),
        Castle => (8.65, 8.85, 2.35, 2.95, 3),
        Palace => (11.25, 8.35, 2.65, 2.50, 3),
        Ruin => (3.25, 3.45, 3.80, 3.55, 1),
        Monument => (1.84, 1.84, 0.95, 0.95, 1),
        Tent => (2.46, 2.61, 1.15, 1.15, 1),
        Dungeon => (6.65, 7.15, 2.45, 2.55, 1),
    };
    Building {
        kind,
        style,
        seed,
        pos: Vec3::ZERO,
        yaw: 0.,
        hx: a + u * roll(1),
        hz: b + v * roll(2),
        floors,
        foundation: 0.,
        rise: 0.,
    }
}

fn encode(t: &Town, id: usize) -> String {
    let mut s = format!("@ {id}\n");
    let offset = vec3(t.centre.x, 0., t.centre.y);
    for b in &t.buildings {
        let p = b.pos - offset;
        let u = USES.iter().position(|k| k == &b.kind).unwrap();
        let style = STYLES.iter().position(|k| k == &b.style).unwrap();
        writeln!(
            s,
            "{u} {style} {} {} {} {} {} {} {} {} {} {}",
            b.seed, p.x, p.y, p.z, b.yaw, b.hx, b.hz, b.floors, b.foundation, b.rise
        )
        .unwrap();
    }
    let mut last = None;
    for &(a, b, w) in &t.lanes {
        let q = b - offset;
        if last != Some((a, w)) {
            if last.is_some() {
                s.push('\n');
            }
            let p = a - offset;
            write!(s, "- {w} {} {} {}", p.x, p.y, p.z).unwrap();
        }
        write!(s, " {} {} {}", q.x, q.y, q.z).unwrap();
        last = Some((b, w));
    }
    if last.is_some() {
        s.push('\n');
    }
    s
}

fn paved_line(g: &mut Ground, a: Vec2, b: Vec2, w: f32) -> Vec<(Vec3, Vec3, f32)> {
    let count = (a.distance(b) / 2.8).ceil() as i32;
    let edge = (b - a).normalize().perp() * w;
    let mut result = vec![];
    let mut last = None::<Vec3>;
    for i in 0..=count {
        let p = a.lerp(b, i as f32 / count as f32);
        let point = g.paved(p, edge);
        if let (Some(q), Some(r)) = (last, point) {
            let h = (q.y - r.y).abs();
            if h < 0.44 * xz(q).distance(p) && g.paved(p.lerp(xz(q), 0.5), edge).is_some() {
                result.push((q, r, w));
            }
        }
        last = point;
    }
    result
}

fn survey(id: usize) -> Town {
    let mut t = empty(id);
    let mut g = Ground::for_town(&t);
    let ways = districts::streets(id, &t);
    let mut spaces = protected(&t, id, &ways);
    // Keep exposed watch posts, camps and agricultural yards small.
    // Avoid filling both sides of each cargo path to the same depth.
    let infill = match id {
        0..4 => usize::MAX,
        4..20 => [2, 5, 1, 1, 8, 7, 1, 6, 2, 3, 2, 4, 0, 4, 1, 2][id - 4],
        20..40 => [5, 4, 1, 5, 0, 2, 0, 0, 1, 1, 1, 6, 1, 3, 0, 2, 3, 0, 1, 4][id - 20],
        40..56 => [5, 3, 2, 5, 0, 1, 1, 6, 1, 4, 0, 4, 3, 0, 0, 6][id - 40],
        _ => 0,
    };

    for (j, s) in ways.iter().enumerate() {
        let mut occupants = 0;
        for (k, pair) in s.path.windows(2).enumerate() {
            let (a, b) = (pair[0], pair[1]);
            let axis = (b - a).normalize();
            let length = a.distance(b);
            let block = id as u32 * 40_000_000 + j as u32 * 800_000 + k as u32 * 40_000;
            let paved = paved_line(&mut g, a, b, s.width);
            if !s.existing {
                t.lanes.extend_from_slice(&paved);
            }
            if s.tenants.is_empty() {
                continue;
            }
            let count = (length / 2.5).ceil() as u32;
            for step in 0..count {
                let at = a.lerp(b, (step as f32 + 0.5) / count as f32);
                if !paved
                    .iter()
                    .any(|&(p, q, _)| varld::segavst(at, xz(p), xz(q)) < 0.12)
                {
                    continue;
                }
                'front: for side in 0..2 {
                    if occupants >= s.tenants.len().saturating_add(infill) {
                        break;
                    }
                    let seed = block + step * 40 + side * 20;
                    if id >= 4 && id < 56 {
                        // Free some spans of the lower way for unloading,
                        // orchard rows and working yards between households.
                        let skip = match id {
                            19 | 16 | 4 | 14 | 17 => 0.69,
                            20..40 => 0.58,
                            40..56 => 0.47,
                            _ => 0.34,
                        };
                        if hash(seed as i32, 27) < skip {
                            continue;
                        }
                    }
                    let sign = if side == 0 { -1. } else { 1. };
                    let kind = s.tenants.get(occupants).copied().unwrap_or_else(|| {
                        // Civic commissions are finite. Infill is drawn from
                        // the small workshops or households on this street.
                        let n = (hash(seed as i32, 11) * s.tenants.len() as f32) as usize;
                        match s.tenants[n] {
                            Use::House | Use::Shop | Use::Tent | Use::Ruin | Use::Barn => {
                                s.tenants[n]
                            }
                            _ => Use::House,
                        }
                    });
                    for (n, extra) in [0., 3.2, 7.6, 13.4].into_iter().enumerate() {
                        let seed = seed + n as u32;
                        let mut plot = design(kind, s.style, seed);
                        let gap = 3.72 + s.width + extra + hash(seed as i32, 7) * 1.75;
                        let spread = if s.width > 3. { 0.064 } else { 0.20 };
                        let front = Vec2::from_angle(spread * (hash(seed as i32, 3) - 0.5))
                            .rotate(axis.perp() * sign);
                        let p = at - front * (plot.hz + gap);
                        plot.pos = vec3(p.x, 0., p.y);
                        plot.yaw = front.x.atan2(front.y);
                        let lot = Space::lot(&plot);
                        if spaces.iter().any(|&a| a.touches(lot)) {
                            continue;
                        }
                        let radius = plot.hx.hypot(plot.hz);
                        if t.layer == Layer::Reach && prospect::crosses_view(p, radius + 2.) {
                            continue;
                        }
                        if t.layer == Layer::Under
                            && deep::roads().iter().any(|r| {
                                r.overlaps(p - Vec2::splat(1.), p + Vec2::splat(1.))
                                    && r.wear(p) > 0.
                            })
                        {
                            continue;
                        }
                        let width = match kind {
                            Use::Stable => 3.15,
                            Use::Castle | Use::Palace | Use::Hall | Use::Barn | Use::Dungeon => {
                                1.90
                            }
                            Use::Tent | Use::Ruin => 0.91,
                            _ => 1.24,
                        };
                        let stop = xz(plot.world(vec3(0., 0., plot.hz + 2.35)));
                        let walk = Space::road(at, stop, width);
                        if t.buildings.iter().any(|o| walk.touches(Space::lot(o))) {
                            continue;
                        }
                        if g.place(&mut plot).is_none() {
                            continue;
                        }
                        let link = paved_line(&mut g, at, stop, width);
                        if link.len() != (at.distance(stop) / 2.8).ceil() as usize {
                            continue;
                        }
                        spaces.extend([lot, walk]);
                        t.buildings.push(plot);
                        t.lanes.extend(link);
                        occupants += 1;
                        continue 'front;
                    }
                }
            }
        }
    }
    quarters::extend(&mut t, id, &mut g, &mut spaces);
    t
}

#[test]
#[ignore = "Regenerate surveyed settlement addresses after editing districts or relief"]
fn write_town_survey() {
    let mut book = String::new();
    for id in 0..56 + BYWAYS.len() {
        let t = survey(id);
        println!(
            "{id} {} {} plots {} lanes {:?}",
            t.name,
            t.buildings.len(),
            t.lanes.len(),
            t.buildings
                .iter()
                .map(|b| b.kind)
                .collect::<std::collections::BTreeSet<_>>()
        );
        book += &encode(&t, id);
    }
    std::fs::write("src/varld/towns/places/survey.txt", book).unwrap();
}
