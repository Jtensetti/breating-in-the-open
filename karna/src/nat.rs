//! Tillförlitlig och otillförlitlig trafik över UDP. Ren logik utan socket, så att förluster kan testas exakt.
//!
//! Lägen skickas otillförlitligt (ett tappat läge ersätts av nästa). Händelser, byten och kommandon
//! skickas tillförlitligt och i ordning, även om paket försvinner.
use std::collections::{BTreeMap, VecDeque};

pub const MTU: usize = 1180;
const HUVUD: usize = 21;
const BIT: usize = 900;
const FONSTER: usize = 96;
pub const TYST_MS: u64 = 12_000;

struct Frag { id: u32, slut: bool, data: Vec<u8>, sant: Option<u64>, forsok: u32 }
pub struct Lank {
    pub token: u64, ut: VecDeque<Frag>, nasta_ut: u32,
    vantar: u32, buffert: BTreeMap<u32, (bool, Vec<u8>)>, halv: Vec<u8>,
    pub rtt: f32, eko: Option<(u16, u64)>, pub senast_hord: u64, ack_skyldig: bool, pub byte_ut: u64,
}
pub struct Mottaget<'a> { pub meddelanden: Vec<Vec<u8>>, pub lage: &'a [u8] }

pub fn token_ur(p: &[u8]) -> Option<u64> { Some(u64::from_le_bytes(p.get(..8)?.try_into().ok()?)) }

impl Lank {
    pub fn ny(token: u64, nu: u64) -> Self {
        Lank { token, ut: VecDeque::new(), nasta_ut: 0, vantar: 0, buffert: BTreeMap::new(), halv: vec![], rtt: 150.0, eko: None, senast_hord: nu, ack_skyldig: false, byte_ut: 0 }
    }
    pub fn skicka(&mut self, data: &[u8]) {
        let mut bitar = data.chunks(BIT).peekable();
        if data.is_empty() { return; }
        while let Some(b) = bitar.next() {
            self.ut.push_back(Frag { id: self.nasta_ut, slut: bitar.peek().is_none(), data: b.to_vec(), sant: None, forsok: 0 });
            self.nasta_ut += 1;
        }
    }
    pub fn ko(&self) -> usize { self.ut.len() }
    pub fn dod(&self, nu: u64) -> bool { nu.saturating_sub(self.senast_hord) > TYST_MS }

    /// Bygg paket att skicka nu. `lage` är det otillförlitliga innehållet (får vara tomt).
    pub fn paket(&mut self, nu: u64, lage: &[u8], ut: &mut Vec<Vec<u8>>) {
        let vanta = (self.rtt * 1.5 + 30.0).clamp(50.0, 700.0) as u64;
        let mut klara: Vec<usize> = (0..self.ut.len().min(FONSTER)).filter(|&i| self.ut[i].sant.is_none_or(|s| nu >= s + vanta * (1 + self.ut[i].forsok.min(4) as u64) / 2)).collect();
        klara.reverse();
        let mut kvar_lage = !lage.is_empty();
        if !kvar_lage && klara.is_empty() && !self.ack_skyldig { return; }
        for _ in 0..12 {
            let mut p = Vec::with_capacity(MTU);
            p.extend(self.token.to_le_bytes());
            p.extend(self.vantar.to_le_bytes());
            let bitar = self.buffert.keys().filter(|&&k| k > self.vantar && k <= self.vantar + 32).fold(0u32, |b, k| b | 1 << (k - self.vantar - 1));
            p.extend(bitar.to_le_bytes());
            p.extend((nu as u16).to_le_bytes());
            let eko = self.eko.map(|(t, d)| t.wrapping_add((nu - d) as u16)).unwrap_or(0);
            p.extend(eko.to_le_bytes());
            p.push(self.eko.is_some() as u8);
            let reserv = if kvar_lage { lage.len() } else { 0 };
            while let Some(&i) = klara.last() {
                let f = &mut self.ut[i];
                if p.len() + 6 + f.data.len() + reserv.min(MTU - HUVUD) > MTU && !(p.len() == HUVUD && !kvar_lage) { break; }
                klara.pop();
                p[HUVUD - 1] += 2;
                p.extend(f.id.to_le_bytes());
                p.extend((f.data.len() as u16 | (f.slut as u16) << 15).to_le_bytes());
                p.extend(&f.data);
                f.sant = Some(nu); f.forsok += 1;
            }
            if kvar_lage && p.len() + lage.len() <= MTU + 200 { p.extend(lage); kvar_lage = false; }
            self.byte_ut += p.len() as u64;
            ut.push(p);
            if klara.is_empty() && !kvar_lage { break; }
        }
        self.ack_skyldig = false;
    }

    pub fn ta_emot<'a>(&mut self, nu: u64, p: &'a [u8]) -> Option<Mottaget<'a>> {
        if p.len() < HUVUD || token_ur(p)? != self.token { return None; }
        let u32v = |i: usize| u32::from_le_bytes(p[i..i + 4].try_into().unwrap());
        let u16v = |i: usize| u16::from_le_bytes(p[i..i + 2].try_into().unwrap());
        let (ack, bitar) = (u32v(8), u32v(12));
        self.ut.retain(|f| !(f.id < ack || (f.id > ack && f.id <= ack.saturating_add(32) && bitar >> (f.id - ack - 1) & 1 == 1)));
        self.eko = Some((u16v(16), nu));
        if p[20] & 1 == 1 { let r = (nu as u16).wrapping_sub(u16v(18)); if r < 5000 { self.rtt += (r as f32 - self.rtt) * 0.1; } }
        self.senast_hord = nu;
        let mut i = HUVUD;
        let mut meddelanden = vec![];
        for _ in 0..p[20] >> 1 {
            if i + 6 > p.len() { return None; }
            let (id, l) = (u32v(i), u16v(i + 4));
            let n = (l & 0x7fff) as usize;
            i += 6;
            if i + n > p.len() { return None; }
            if id >= self.vantar && id < self.vantar + 4 * FONSTER as u32 { self.buffert.entry(id).or_insert_with(|| (l >> 15 == 1, p[i..i + n].to_vec())); }
            self.ack_skyldig = true;
            i += n;
        }
        while let Some((slut, d)) = self.buffert.remove(&self.vantar) {
            self.vantar += 1;
            if self.halv.len() + d.len() > 1 << 20 { return None; }
            self.halv.extend(d);
            if slut { meddelanden.push(std::mem::take(&mut self.halv)); }
        }
        Some(Mottaget { meddelanden, lage: &p[i..] })
    }
}

/// Ett dåligt nät: fördröjning, jitter och förlust. Används i tester och av robotar.
pub struct Dalignat { pub ms: u64, pub forlust: f32, pub slump: crate::brus::Slump, ko: Vec<(u64, Vec<u8>)> }
impl Dalignat {
    pub fn ny(ms: u64, forlust: f32, fro: u64) -> Self { Dalignat { ms, forlust, slump: crate::brus::Slump(fro), ko: vec![] } }
    pub fn in_(&mut self, nu: u64, p: Vec<u8>) { if self.slump.f() >= self.forlust { let j = self.slump.n(self.ms as usize / 5 + 1) as u64; self.ko.push((nu + self.ms + j, p)); } }
    pub fn ut(&mut self, nu: u64) -> Vec<Vec<u8>> { let (a, b) = std::mem::take(&mut self.ko).into_iter().partition(|x| x.0 <= nu); self.ko = b; let mut a: Vec<_> = a; a.sort_by_key(|x| x.0); a.into_iter().map(|x| x.1).collect() }
}

#[cfg(test)]
mod test {
    use super::*;
    fn kor(forlust: f32, ms: u64) {
        let (mut a, mut b) = (Lank::ny(7, 0), Lank::ny(7, 0));
        let (mut ab, mut ba) = (Dalignat::ny(ms, forlust, 1), Dalignat::ny(ms, forlust, 2));
        let mut fick = vec![];
        for i in 0..300u32 { a.skicka(&vec![i as u8; 1 + (i as usize * 37) % 4000]); }
        for nu in (0..60_000).step_by(33) {
            let mut v = vec![];
            a.paket(nu, b"lage", &mut v); v.drain(..).for_each(|p| ab.in_(nu, p));
            b.paket(nu, b"", &mut v); v.drain(..).for_each(|p| ba.in_(nu, p));
            for p in ab.ut(nu) { fick.extend(b.ta_emot(nu, &p).unwrap().meddelanden); }
            for p in ba.ut(nu) { a.ta_emot(nu, &p).unwrap(); }
            if fick.len() == 300 && a.ko() == 0 { break; }
        }
        assert_eq!(fick.len(), 300, "förlust {forlust}");
        for (i, m) in fick.iter().enumerate() { assert_eq!(m.len(), 1 + (i * 37) % 4000); assert!(m.iter().all(|&x| x == i as u8)); }
        assert_eq!(a.ko(), 0);
        if ms > 0 { assert!((a.rtt - 2.2 * ms as f32).abs() < ms as f32 * 1.2 + 40.0, "rtt {}", a.rtt); }
    }
    #[test] fn allt_kommer_fram_i_ordning() { kor(0.0, 0); kor(0.02, 50); kor(0.3, 100); }
    #[test]
    fn skrap_kraschar_inte() {
        let mut s = crate::brus::Slump(5);
        let mut l = Lank::ny(1, 0);
        for n in 0..3000 { let mut p: Vec<u8> = (0..n % 90).map(|_| s.nasta() as u8).collect(); if p.len() > 8 { p[..8].copy_from_slice(&1u64.to_le_bytes()); } let _ = l.ta_emot(10, &p); }
    }
}
