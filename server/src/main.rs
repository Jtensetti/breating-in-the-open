//! Servern till Breathing in the open. Samma program kör din egen värld och ett kluster.
mod bok; mod hjarta; mod innehall; mod ipc; mod nod; mod prov; mod robot; mod sim; mod strand;
#[cfg(test)] mod steg2;
#[cfg(test)] mod verktygsprov;
use std::sync::Arc;
use std::sync::atomic::AtomicBool;

pub fn arg(namn: &str) -> Option<String> { let a: Vec<String> = std::env::args().collect(); a.iter().position(|x| x == namn).and_then(|i| a.get(i + 1).cloned()) }
pub fn flagga(namn: &str) -> bool { std::env::args().any(|x| x == namn) }
fn tal<T: std::str::FromStr>(namn: &str, annars: T) -> T { arg(namn).and_then(|s| s.parse().ok()).unwrap_or(annars) }

/// En karaktärsfil går att ändra, så att ta emot den är att lita på den som kommer. I din egen värld är det på.
/// Så snart världen är öppen för andra (--publik, flera processer) måste ägaren välja det med --import.
fn import_tillaten() -> bool { let egen = std::env::args().nth(1).is_none_or(|l| l == "varld") && tal("--noder", 1) == 1 && !flagga("--publik"); !flagga("--ingen-import") && (egen || flagga("--import")) }

pub fn val(port: u16, fil: String) -> hjarta::Val { hjarta::Val { port, nodport: tal("--nodport", port), fil, tempo: tal("--tempo", 1.0), importera: import_tillaten(), tak: arg("--tak").and_then(|s| s.parse().ok()), intern: arg("--intern").unwrap_or("127.0.0.1".into()), starttid: arg("--starttid").and_then(|s| s.parse().ok()), matt: arg("--matt") } }

fn main() {
    let lage = std::env::args().nth(1).unwrap_or("varld".into());
    let port: u16 = tal("--port", 7777);
    let fil = arg("--fil").unwrap_or("min.varld".into());
    let evigt = Arc::new(AtomicBool::new(false));
    // När spelet som startade oss försvinner ska vi också göra det
    if flagga("--med-foralder") { let s = evigt.clone(); std::thread::spawn(move || { let mut b = [0u8; 1]; loop { match std::io::Read::read(&mut std::io::stdin(), &mut b) { Ok(0) | Err(_) => break, _ => {} } } s.store(true, std::sync::atomic::Ordering::Relaxed); std::thread::sleep(std::time::Duration::from_millis(800)); std::process::exit(0); }); }
    match lage.as_str() {
        // Allt i en process: din egen värld
        "varld" if tal("--noder", 1) == 1 => {
            let mut h = match hjarta::Hjarta::ny(val(port, fil)) { Ok(h) => h, Err(e) => { eprintln!("Kunde inte starta världen: {e}"); std::process::exit(2) } };
            let s = evigt.clone();
            let publik = arg("--publik").unwrap_or_default();
            std::thread::spawn(move || nod::Nod::ny(&format!("127.0.0.1:{}", tal("--nodport", port)), port.wrapping_add(1), &publik, "127.0.0.1").kor(s));
            h.kor(evigt, Some(port));
        }
        // Hjärtat och flera processer på samma maskin. Dör en process startas en ny.
        "varld" => {
            let n: usize = tal("--noder", 1);
            let exe = std::env::current_exe().unwrap();
            let e2 = evigt.clone();
            std::thread::spawn(move || { let mut barn: Vec<Option<std::process::Child>> = (0..n).map(|_| None).collect(); loop {
                for (i, b) in barn.iter_mut().enumerate() { if b.as_mut().is_none_or(|c| !matches!(c.try_wait(), Ok(None))) { *b = std::process::Command::new(&exe).args(["nod", "--med-foralder", "--hjarta", &format!("127.0.0.1:{}", tal("--nodport", port)), "--port", &(port + 1 + i as u16).to_string(), "--publik", &arg("--publik").unwrap_or_default()]).stdin(std::process::Stdio::piped()).spawn().ok(); } }
                if e2.load(std::sync::atomic::Ordering::Relaxed) { break; }
                std::thread::sleep(std::time::Duration::from_millis(500));
            } });
            let mut h = hjarta::Hjarta::ny(val(port, fil)).expect("hjärtat startar");
            h.kor(evigt, Some(port));
        }
        "hjarta" => { let mut h = hjarta::Hjarta::ny(val(port, fil)).expect("hjärtat startar"); println!("REDO {port}"); h.kor(evigt, None); }
        "nod" => nod::Nod::ny(&arg("--hjarta").expect("--hjarta adress:port"), tal("--port", 0), &arg("--publik").unwrap_or_default(), &arg("--intern").unwrap_or("127.0.0.1".into())).kor(evigt),
        "revision" => { let db = rusqlite::Connection::open(&fil).unwrap(); match bok::Bok::revision(&db) { Ok((n, k)) => println!("Boken stämmer: {n} händelser, {k} konton"), Err(e) => { println!("FEL: {e}"); std::process::exit(1) } } }
        "robot" => robot::huvud(),
        _ => { eprintln!("server varld [--port 7777] [--fil min.varld] [--noder 1] [--publik adress] [--tak N] [--import | --ingen-import]\nserver hjarta | nod --hjarta adress:port | revision --fil X | robot ..."); std::process::exit(2) }
    }
}
