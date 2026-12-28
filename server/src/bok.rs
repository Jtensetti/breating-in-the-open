//! Bokföringen. Den enda platsen där någon kan få eller förlora något.
//!
//! Dubbel bokföring: varje rad har en motrad, så summan av alla konton är alltid noll för varje sak.
//! Konto 0 är världen. Den får gå minus, ingen annan. Varje händelse har ett nummer och bokförs en gång,
//! även om samma meddelande kommer flera gånger efter en krasch.
use karna::data::Sak;
use rusqlite::{Connection, params};
use std::collections::{BTreeMap, HashMap, HashSet};

pub const VARLDEN: i64 = 0;
pub fn marknad(id: u64) -> i64 { 1 << 50 | id as i64 }
pub fn vagn(id: u64) -> i64 { 1 << 51 | (id & 0xffff_ffff_ffff) as i64 }

pub struct Bok { pub db: Connection, pub saldo: HashMap<i64, BTreeMap<u16, i64>>, i_tx: bool, nyss: HashSet<u64>, pub antal: u64 }
impl Bok {
    pub fn oppna(fil: &str) -> rusqlite::Result<Self> {
        let db = if fil == ":memory:" { Connection::open_in_memory()? } else { Connection::open(fil)? };
        db.execute_batch("PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;
            CREATE TABLE IF NOT EXISTS saldo(konto INTEGER, sak INTEGER, antal INTEGER NOT NULL, PRIMARY KEY(konto, sak)) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS bok(op INTEGER, konto INTEGER, sak INTEGER, antal INTEGER);
            CREATE TABLE IF NOT EXISTS op(id INTEGER PRIMARY KEY, orsak TEXT);
            CREATE TABLE IF NOT EXISTS kar(id INTEGER PRIMARY KEY, namn TEXT UNIQUE COLLATE NOCASE, nyckel TEXT, data TEXT);
            CREATE TABLE IF NOT EXISTS kv(nyckel TEXT PRIMARY KEY, data TEXT);")?;
        let mut saldo: HashMap<i64, BTreeMap<u16, i64>> = HashMap::new();
        { let mut q = db.prepare("SELECT konto, sak, antal FROM saldo")?; let r = q.query_map([], |r| Ok((r.get::<_, i64>(0)?, r.get::<_, u16>(1)?, r.get::<_, i64>(2)?)))?; for x in r { let (k, s, a) = x?; saldo.entry(k).or_default().insert(s, a); } }
        Ok(Bok { db, saldo, i_tx: false, nyss: HashSet::new(), antal: 0 })
    }
    pub fn har(&self, konto: i64, s: Sak) -> i64 { self.saldo.get(&konto).and_then(|m| m.get(&s.0)).copied().unwrap_or(0) }
    pub fn saker(&self, konto: i64) -> Vec<(Sak, u32)> { self.saldo.get(&konto).map(|m| m.iter().filter(|x| *x.1 > 0).map(|x| (Sak(*x.0), *x.1 as u32)).collect()).unwrap_or_default() }
    fn borja(&mut self) { if !self.i_tx { self.db.execute_batch("BEGIN").unwrap(); self.i_tx = true; } }
    /// Skriv allt sedan sist till disken. Inget svar får lämna hjärtat före detta.
    pub fn klar(&mut self) { if self.i_tx { self.db.execute_batch("COMMIT").unwrap(); self.i_tx = false; if self.nyss.len() > 200_000 { self.nyss.clear(); } } }
    pub fn gjord(&self, op: u64) -> bool { self.nyss.contains(&op) || self.db.prepare_cached("SELECT 1 FROM op WHERE id=?").unwrap().exists([op as i64]).unwrap() }
    /// Bokför allt eller inget. Falskt om den redan är gjord, inte går jämnt ut eller om någon inte har råd.
    pub fn flytta(&mut self, op: u64, orsak: &str, rader: &[(i64, Sak, i64)]) -> bool {
        if self.gjord(op) { return false; }
        let mut netto: BTreeMap<(i64, u16), i64> = BTreeMap::new(); let mut summa: BTreeMap<u16, i64> = BTreeMap::new();
        for &(k, s, a) in rader { if !s.giltig() || a.unsigned_abs() > 1 << 40 { return false; } *netto.entry((k, s.0)).or_default() += a; *summa.entry(s.0).or_default() += a; }
        if summa.values().any(|&v| v != 0) { return false; }
        if netto.iter().any(|(&(k, s), &a)| k != VARLDEN && a < 0 && self.har(k, Sak(s)) + a < 0) { return false; }
        self.borja();
        self.db.prepare_cached("INSERT INTO op VALUES(?,?)").unwrap().execute(params![op as i64, orsak]).unwrap();
        for ((k, s), a) in netto {
            if a == 0 { continue; }
            let v = self.saldo.entry(k).or_default().entry(s).or_default(); *v += a;
            self.db.prepare_cached("INSERT INTO bok VALUES(?,?,?,?)").unwrap().execute(params![op as i64, k, s, a]).unwrap();
            self.db.prepare_cached("INSERT INTO saldo VALUES(?,?,?) ON CONFLICT(konto,sak) DO UPDATE SET antal=excluded.antal").unwrap().execute(params![k, s, *v]).unwrap();
        }
        self.nyss.insert(op); self.antal += 1;
        true
    }
    pub fn spara_kar(&mut self, id: u64, data: &str) { self.borja(); self.db.prepare_cached("UPDATE kar SET data=? WHERE id=?").unwrap().execute(params![data, id as i64]).unwrap(); }
    pub fn spara(&mut self, nyckel: &str, data: &str) { self.borja(); self.db.prepare_cached("INSERT INTO kv VALUES(?,?) ON CONFLICT(nyckel) DO UPDATE SET data=excluded.data").unwrap().execute(params![nyckel, data]).unwrap(); }
    pub fn las(&self, nyckel: &str) -> Option<String> { self.db.query_row("SELECT data FROM kv WHERE nyckel=?", [nyckel], |r| r.get(0)).ok() }
    /// Revision: stämmer varje saldo med sina rader, går allt jämnt ut och är ingen skyldig något?
    pub fn revision(db: &Connection) -> Result<(u64, u64), String> {
        let q = |s: &str| db.query_row(s, [], |r| r.get::<_, i64>(0)).unwrap();
        let fel = q("SELECT COUNT(*) FROM (SELECT sak FROM saldo GROUP BY sak HAVING SUM(antal)<>0)"); if fel > 0 { return Err(format!("{fel} saker går inte jämnt ut")); }
        let fel = q("SELECT COUNT(*) FROM saldo WHERE konto<>0 AND antal<0"); if fel > 0 { return Err(format!("{fel} konton är minus")); }
        let fel = q("SELECT COUNT(*) FROM (SELECT konto k, sak s, antal a FROM saldo) LEFT JOIN (SELECT konto k2, sak s2, SUM(antal) b FROM bok GROUP BY konto, sak) ON k=k2 AND s=s2 WHERE a<>COALESCE(b,0)"); if fel > 0 { return Err(format!("{fel} saldon stämmer inte med raderna")); }
        let fel = q("SELECT COUNT(*) FROM (SELECT op FROM bok GROUP BY op, sak HAVING SUM(antal)<>0)"); if fel > 0 { return Err(format!("{fel} händelser går inte jämnt ut")); }
        Ok((q("SELECT COUNT(*) FROM op") as u64, q("SELECT COUNT(DISTINCT konto) FROM saldo") as u64))
    }
}
#[cfg(test)]
mod test {
    use super::*;
    #[test]
    fn inget_skapas_dubbelt_eller_ur_intet() {
        let mut b = Bok::oppna(":memory:").unwrap();
        assert!(b.flytta(1, "fynd", &[(0, Sak::Tra, -5), (7, Sak::Tra, 5)]));
        assert!(!b.flytta(1, "fynd", &[(0, Sak::Tra, -5), (7, Sak::Tra, 5)]), "samma händelse två gånger");
        assert!(!b.flytta(2, "", &[(7, Sak::Tra, 5)]), "går inte jämnt ut");
        assert!(!b.flytta(3, "", &[(7, Sak::Tra, -6), (8, Sak::Tra, 6)]), "har inte råd");
        assert!(!b.flytta(4, "", &[(7, Sak(999), -1), (8, Sak(999), 1)]), "okänd sak");
        assert!(!b.flytta(5, "", &[(7, Sak::Tra, -4), (7, Sak::Tra, -4), (8, Sak::Tra, 8)]), "samma sak två gånger");
        assert!(b.flytta(6, "byte", &[(7, Sak::Tra, -2), (8, Sak::Tra, 2)]));
        assert_eq!((b.har(7, Sak::Tra), b.har(8, Sak::Tra), b.har(0, Sak::Tra)), (3, 2, -5));
        b.klar();
        assert_eq!(Bok::revision(&b.db), Ok((2, 3)));
    }
}
