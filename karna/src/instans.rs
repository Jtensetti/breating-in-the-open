//! Private rooms for a group: dungeons and raids. The maps are text. Each character is a tile of 3 x 3 metres.
use crate::data::Sort;
use crate::kemi::Mark;
use crate::varld::Hinder;
use glam::{Vec2, Vec3, vec2, vec3};
use std::collections::VecDeque;

pub const T: f32 = 3.0;
pub struct Mall { pub namn: [&'static str; 2], pub grupp: (u8, u8), pub mork: bool, pub smyg: bool, pub karta: &'static [&'static str] }

/// Who waits in the last chamber of a dungeon. The shield is a knot of the
/// same four kinds as on the doors, so the hall has already taught its answer.
pub struct Leader { pub name: &'static str, pub sort: Sort, pub shield: u8 }
pub static LEADERS: [Leader; 4] = [
    Leader { name: "Marn, Keeper of the Pour", sort: Sort::Buse, shield: 2 },
    Leader { name: "The Watching Lintel", sort: Sort::Stralare, shield: 0 },
    Leader { name: "Velket the Listener", sort: Sort::Skuggvakt, shield: 3 },
    Leader { name: "Old Moth-Eater", sort: Sort::Blasare, shield: 1 },
];

// # wall   X low wall (climb)   . stone   g grass   ~ water   s snow   a ash   l lava   1 2 ledges
// A B walls that change places with the world's breathing   ^ updraft   S start
// L campfire  z storm plant  R vine  I/E/G/N knots (ice, ember, slag, spark)  D gate  T chest
// m choker  M bully  b blower  v beamer  p shadow watch  W boss
pub static MALLAR: [Mall; 9] = [
    Mall { namn: ["The Bellfoundry", "The Bellfoundry"], grupp: (1, 5), mork: false, smyg: false, karta: &[
        "#####################",
        "#########SSS#########",
        "########.....########",
        "#######...L...#######",
        "######.ggggggg.######",
        "#####..g.m.m.g..#####",
        "#####RR#######RR#####",
        "####...g.....g...####",
        "####.X....v....X.####",
        "####.....X.X.....####",
        "####..X.......X..####",
        "####.s..m...m..s.####",
        "####.ss...N...ss.####",
        "####..z.......z..####",
        "##########D##########",
        "#####.....~.....#####",
        "####..L..~~~..L..####",
        "####..I..~~~..E..####",
        "####.....~~~.....####",
        "####...b.....b...####",
        "####.X...v.v...X.####",
        "####......G......####",
        "##########D##########",
        "#####...........#####",
        "####..s...W...s..####",
        "####.....M.M...v.####",
        "####..L.......z..####",
        "#######...T...#######",
        "#####################",
    ] },
    Mall { namn: ["The House That Walks", "The House That Walks"], grupp: (1, 5), mork: false, smyg: false, karta: &[
        "#####################",
        "#########SSS#########",
        "########.L.z.########",
        "#...A...........B...#",
        "#.#.###.#####.###.#.#",
        "#.#...A...m...B...#.#",
        "#.###.#.##A##.#.###.#",
        "#...B...~~~~~...A...#",
        "###.###.~~~~~.###.###",
        "#.m.A...~~I~~...B.m.#",
        "#.#.#.#.~~~~~.#.#.#.#",
        "#.#...#.......#...#.#",
        "#.###.##B###B##.###.#",
        "#...N.....m.....E...#",
        "##########D##########",
        "#...s.....A.....s...#",
        "#.###.###.#.###.###.#",
        "#...B...b...b...A...#",
        "###.#.#.#####.#.#.###",
        "#L..A...G.M.....B..z#",
        "#.####.###A###.####.#",
        "#.......~~~~~.......#",
        "##########D##########",
        "#######.M.W.M.#######",
        "#######...T...#######",
        "#####################",
    ] },
    Mall { namn: ["The Blind Menagerie", "The Blind Menagerie"], grupp: (1, 5), mork: false, smyg: true, karta: &[
        "#####################",
        "#########SSS#########",
        "#########...#########",
        "#####.....X.....#####",
        "####..X.......X..####",
        "####.....p.......####",
        "####.XX.....XX.X.####",
        "####.......p.....####",
        "####.X..XX..~~X..####",
        "####..L...E...z..####",
        "##########D##########",
        "####..s.......s..####",
        "####.XX..p..XX...####",
        "####.........X...####",
        "####.X.XX......p.####",
        "####......XX.....####",
        "####..~~..p...L..####",
        "####..~~..I..X...####",
        "##########D##########",
        "#####.....N.....#####",
        "####..X.......X..####",
        "####..z...W...s..####",
        "####......T......####",
        "#####################",
    ] },
    Mall { namn: ["The Last Lantern", "The Last Lantern"], grupp: (1, 5), mork: true, smyg: false, karta: &[
        "#####################",
        "#########SSS#########",
        "########..L..########",
        "#####ggg.....ggg#####",
        "####gg.XggggggX.gg###",
        "####g.gg..m..ggg.g###",
        "####gRR######RRgg.###",
        "####gg.g...g..gg.g###",
        "####g.X..m...m.Xg.###",
        "####gg....E....ggg###",
        "####g.L.~~~~..s.gg###",
        "##########D##########",
        "####ggg.g...g.ggg.###",
        "####g.X...b...X.gg###",
        "####gg..m...m...g.###",
        "####g.L...I...z.gg###",
        "####gggg.XXX.gggg.###",
        "####g....N.G....gg###",
        "####g.s.~~.~~.L.g.###",
        "##########D##########",
        "#####gg.M...M.gg#####",
        "####gg....W....gg####",
        "####.L..s...~~.L.####",
        "########..T..########",
        "#####################",
    ] },
    Mall { namn: ["The Crucible of Kharoven", "The Crucible of Kharoven"], grupp: (8, 16), mork: false, smyg: false, karta: ARENA0 },
    Mall { namn: ["The Sea That Swallowed Heaven", "The Sea That Swallowed Heaven"], grupp: (8, 16), mork: false, smyg: false, karta: ARENA1 },
    Mall { namn: ["The Court of Hollow Kings", "The Court of Hollow Kings"], grupp: (8, 16), mork: false, smyg: false, karta: ARENA2 },
    Mall { namn: ["The Mother of Thunder", "The Mother of Thunder"], grupp: (8, 16), mork: false, smyg: false, karta: ARENA3 },
    Mall { namn: ["The Last Exhalation", "The Last Exhalation"], grupp: (8, 16), mork: true, smyg: false, karta: ARENA4 },
];
const ARENA0: &[&str] = &[
    "#######################",
    "##########SSS##########",
    "########.......########",
    "######..L..I..z..######",
    "#####.....m.m.....#####",
    "###########D###########",
    "#####.....aaa.....#####",
    "####..~~..aaa..ll..####",
    "###..~~~..aaa..lll..###",
    "##...~~...aaa...ll...##",
    "##.......aaaaa.......##",
    "##..X...aaaaaaa...X..##",
    "##......aaaWaaa......##",
    "##..X...aaaaaaa...X..##",
    "##.......aaaaa.......##",
    "##...ll...aaa...ss...##",
    "###..lll..aaa..sss..###",
    "####..ll..aaa..ss..####",
    "#####.....aTa.....#####",
    "#######################",
];
const ARENA1: &[&str] = &[
    "#######################",
    "##########SSS##########",
    "########.......########",
    "######..L..E..s..######",
    "#####.~~..m.m..~~.#####",
    "###########D###########",
    "#####....z...z....#####",
    "####..~~~.....~~~..####",
    "###..~~~~.....~~~~..###",
    "##....~~.......~~....##",
    "##..z.............z..##",
    "##....X....W....X....##",
    "##..z.............z..##",
    "##....~~.......~~....##",
    "###..~~~~.....~~~~..###",
    "####..~~~.....~~~..####",
    "#####...L..T..L...#####",
    "#######################",
];
const ARENA2: &[&str] = &[
    "#######################",
    "##########SSS##########",
    "########sssssss########",
    "######..L..G.~z..######",
    "#####..s..m.m..s..#####",
    "###########D###########",
    "#####..L.sssss.L..#####",
    "####....sssssss....####",
    "###..ssssssssssss...###",
    "##..ss...sssss...ss..##",
    "##.L....sssssss....L.##",
    "##.....ssssWssss.....##",
    "##.L....sssssss....L.##",
    "##..ss...sssss...ss..##",
    "###..ssssssssssss...###",
    "####....sssssss....####",
    "#####..L.ssTss.L..#####",
    "#######################",
];
const ARENA3: &[&str] = &[
    "#######################",
    "##########SSS##########",
    "########.......########",
    "######..s..N..z..######",
    "#####.....m.m.....#####",
    "###########D###########",
    "#####..~~.....~~..#####",
    "####..~~~.ggg.~~~..####",
    "###...~~.ggggg.~~...###",
    "##.....ggggggggg.....##",
    "##..X...ggggggg...X..##",
    "##.....ggggWgggg.....##",
    "##..X...ggggggg...X..##",
    "##.....ggggggggg.....##",
    "###...ss.ggggg.ss...###",
    "####..sss.ggg.sss..####",
    "#####..ss..T..ss..#####",
    "#######################",
];
const ARENA4: &[&str] = &[
    "###############################",
    "##############SSS##############",
    "##########...........##########",
    "#######.....L.....L.....#######",
    "#####...~~~.........sss...#####",
    "####...~~~~~.......sssss...####",
    "###.....~~~.........sss.....###",
    "###..z...................z..###",
    "##...........................##",
    "##....L.................L....##",
    "##...........................##",
    "##.............W.............##",
    "##...........................##",
    "##....L.................L....##",
    "##...........................##",
    "###..z...................z..###",
    "###.....sss.........~~~.....###",
    "####...sssss.......~~~~~...####",
    "#####...sss.........~~~...#####",
    "#######.....L.....L.....#######",
    "##########....T......##########",
    "###############################",
];
/// The tile for the raid in Breath Pillar i, or The First Breath.
pub const RAID0: usize = 4;
pub const URANDAN: usize = 8;

pub enum Rum { Varld, Instans(Box<Instans>) }
pub struct Instans { pub mall: usize, pub w: i32, pub h: i32, rutor: Vec<u8>, pub start: Vec3 }
pub struct Fynd { pub sort: Sort, pub pos: Vec3, pub avdelning: u8, pub leader: bool }

/// The coordinates of instances start here, so that plain world positions never collide.
impl Instans {
    pub fn ny(mall: usize) -> Self {
        let k = MALLAR[mall].karta;
        let (w, h) = (k[0].len() as i32, k.len() as i32);
        let rutor: Vec<u8> = k.iter().flat_map(|r| r.bytes()).collect();
        let mut i = Instans { mall, w, h, rutor, start: Vec3::ZERO };
        let n: Vec<_> = i.alla().filter(|r| r.2 == b'S').collect();
        i.start = i.mitt(n[n.len() / 2].0, n[n.len() / 2].1);
        i
    }
    pub fn mall(&self) -> &'static Mall { &MALLAR[self.mall] }
    fn alla(&self) -> impl Iterator<Item = (i32, i32, u8)> + '_ { (0..self.h).flat_map(move |j| (0..self.w).map(move |i| (i, j, self.ruta(i, j)))) }
    pub fn ruta(&self, i: i32, j: i32) -> u8 { if i < 0 || j < 0 || i >= self.w || j >= self.h { b'#' } else { self.rutor[(j * self.w + i) as usize] } }
    pub fn vid(&self, x: f32, z: f32) -> (i32, i32) { ((x / T).floor() as i32, (z / T).floor() as i32) }
    pub fn mitt(&self, i: i32, j: i32) -> Vec3 { let (x, z) = ((i as f32 + 0.5) * T, (j as f32 + 0.5) * T); vec3(x, self.golv(x, z), z) }
    pub fn golv(&self, x: f32, z: f32) -> f32 { let (i, j) = self.vid(x, z); match self.ruta(i, j) { b'~' => -2.6, b'l' => 0.1, _ => 0.5 } }
    pub fn vatten(&self, x: f32, z: f32) -> f32 { let (i, j) = self.vid(x, z); if self.ruta(i, j) == b'~' { 0.15 } else { -1e6 } }
    pub fn mark(&self, x: f32, z: f32) -> Mark {
        let (i, j) = self.vid(x, z);
        match self.ruta(i, j) { b'g' => Mark::Gras, b'~' => Mark::Vatten, b's' => Mark::Sno, b'a' => Mark::Aska, b'l' => Mark::Lava, _ => Mark::Sten }
    }
    pub fn uppvind(&self, x: f32, z: f32) -> f32 { let (i, j) = self.vid(x, z); if self.ruta(i, j) == b'^' { 13.0 } else { 0.0 } }
    /// The wall height of the tile right now. A and B stand up every other half breath.
    pub fn vagg(&self, i: i32, j: i32, t: f64) -> f32 {
        let fas = t.rem_euclid(60.0) < 30.0;
        match self.ruta(i, j) { b'#' => 9.0, b'X' => 2.8, b'1' => 4.0, b'2' => 8.0, b'A' if fas => 6.0, b'B' if !fas => 6.0, _ => 0.0 }
    }
    pub fn hinder(&self, p: Vec3, r: f32, t: f64, ut: &mut Vec<Hinder>) {
        let (a, b) = (self.vid(p.x - r, p.z - r), self.vid(p.x + r, p.z + r));
        for j in a.1..=b.1 { for i in a.0..=b.0 {
            let v = self.vagg(i, j, t);
            if v > 0.0 { let m = vec2((i as f32 + 0.5) * T, (j as f32 + 0.5) * T); ut.push(Hinder { klattra: v < 6.0, ..Hinder::lada(m.x, m.y, T / 2.0, T / 2.0, 0.0, -4.0, 0.5 + v) }); }
        } }
    }
    pub fn avdelning(&self, j: i32) -> u8 { (0..j).filter(|&r| (0..self.w).any(|i| self.ruta(i, r) == b'D')).count() as u8 }
    pub fn fynd(&self) -> Vec<Fynd> {
        self.alla().filter_map(|(i, j, c)| {
            let sort = match c {
                b'm' => Sort::Kvaving, b'M' => Sort::Buse, b'b' => Sort::Blasare, b'v' => Sort::Stralare, b'p' => Sort::Skuggvakt,
                b'I' => Sort::IsKnut, b'E' => Sort::GlodKnut, b'G' => Sort::SlaggKnut, b'N' => Sort::GnistKnut, b'D' => Sort::Dorr, b'R' => Sort::Ranka, b'T' => Sort::Kista,
                b'W' if self.mall < RAID0 => LEADERS[self.mall].sort,
                b'W' => [Sort::Slaggfadern, Sort::Gnistmodern, Sort::Isfadern, Sort::Glodfodd, Sort::Urandan][self.mall - RAID0],
                _ => return None,
            };
            Some(Fynd { sort, pos: self.mitt(i, j), avdelning: self.avdelning(j), leader: c == b'W' && self.mall < RAID0 })
        }).collect()
    }
    /// Fixed sources: campfires and storm plants.
    pub fn kallor(&self) -> impl Iterator<Item = (crate::kemi::El, Vec3)> + '_ {
        self.alla().filter_map(|(i, j, c)| match c { b'L' => Some((crate::kemi::El::Eld, self.mitt(i, j))), b'z' => Some((crate::kemi::El::Blixt, self.mitt(i, j))), _ => None })
    }
    /// The nearest tile of a ground type, for the brain.
    pub fn narmaste(&self, p: Vec3, f: impl Fn(u8) -> bool) -> Option<Vec3> {
        self.alla().filter(|r| f(r.2)).map(|r| self.mitt(r.0, r.1)).min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)))
    }
    /// The shortest way in tiles. `sparrad` says whether a tile is closed (gates, vines).
    pub fn vag(&self, fran: Vec3, till: Vec3, t: f64, sparrad: impl Fn(i32, i32) -> bool) -> Option<Vec<Vec2>> {
        let (s, m) = (self.vid(fran.x, fran.z), self.vid(till.x, till.z));
        let n = (self.w * self.h) as usize;
        let ix = |p: (i32, i32)| (p.1 * self.w + p.0) as usize;
        if s.0 < 0 || s.1 < 0 || s.0 >= self.w || s.1 >= self.h || m.0 < 0 || m.1 < 0 || m.0 >= self.w || m.1 >= self.h { return None; }
        let mut fore = vec![u32::MAX; n];
        let mut ko = VecDeque::from([s]);
        fore[ix(s)] = ix(s) as u32;
        let ok = |i: i32, j: i32| (i, j) == m || (self.vagg(i, j, t) == 0.0 && !matches!(self.ruta(i, j), b'l') && !sparrad(i, j));
        while let Some(p) = ko.pop_front() {
            if p == m {
                let mut v = vec![]; let mut q = ix(p);
                while q != ix(s) { v.push(vec2(((q as i32 % self.w) as f32 + 0.5) * T, ((q as i32 / self.w) as f32 + 0.5) * T)); q = fore[q] as usize; }
                v.reverse();
                return Some(v);
            }
            for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)] {
                let q = (p.0 + dx, p.1 + dz);
                if q.0 < 0 || q.1 < 0 || q.0 >= self.w || q.1 >= self.h || fore[ix(q)] != u32::MAX || !ok(q.0, q.1) { continue; }
                if dx != 0 && dz != 0 && (!ok(p.0 + dx, p.1) || !ok(p.0, p.1 + dz)) { continue; }
                fore[ix(q)] = ix(p) as u32; ko.push_back(q);
            }
        }
        None
    }
}

#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn kartorna_ar_hela_och_gar_att_losa() {
        for m in 0..MALLAR.len() {
            let k = MALLAR[m].karta;
            assert!(k.iter().all(|r| r.len() == k[0].len()), "{}: ojämna rader {:?}", MALLAR[m].namn[0], k.iter().map(|r| r.len()).collect::<Vec<_>>());
            let i = Instans::ny(m);
            for f in i.fynd() {
                // Reachable from the start in at least one of the two phases of the breath, with gates open
                let v = [0.0, 40.0].iter().any(|&t| i.vag(i.start, f.pos, t, |_, _| false).is_some());
                assert!(v, "{}: {:?} vid {:?} går inte att nå", MALLAR[m].namn[0], f.sort, i.vid(f.pos.x, f.pos.z));
            }
            assert!(i.fynd().iter().any(|f| f.sort == Sort::Kista));
        }
    }
    /// Every section with a knot has at least one source that solves it, in the same or an earlier section.
    #[test]
    fn varje_knut_har_sin_losning_inom_rackhall() {
        for m in 0..MALLAR.len() {
            let i = Instans::ny(m);
            let har = |avd: u8, c: &[u8]| i.alla().any(|r| c.contains(&r.2) && i.avdelning(r.1) <= avd);
            for f in i.fynd().iter().filter(|f| f.sort.knut()) {
                let ok = match f.sort { Sort::IsKnut => har(f.avdelning, b"Ll"), Sort::GnistKnut => har(f.avdelning, b"z"), _ => har(f.avdelning, b"~s") };
                assert!(ok, "{}: {:?}", MALLAR[m].namn[0], f.sort);
            }
            // The same holds for the shield of whoever waits in the last chamber.
            if let Some(l) = LEADERS.get(m) {
                let c: &[u8] = [&b"Ll"[..], b"~s", b"~s", b"z"][l.shield as usize];
                let found: Vec<_> = i.fynd().into_iter().filter(|f| f.leader).collect();
                assert!(found.len() == 1 && found[0].sort == l.sort && har(found[0].avdelning, c), "{}", l.name);
                let chest = i.fynd().into_iter().find(|f| f.sort == Sort::Kista).unwrap();
                assert_eq!(found[0].avdelning, chest.avdelning, "{} guards the chest", l.name);
            }
        }
    }
}
