//! A single executable for local worlds and clusters.
mod bok; mod hjarta; mod innehall; mod ipc; mod nod; mod prov; mod robot; mod sim; mod strand;
#[cfg(test)] mod steg2;
#[cfg(test)] mod verktygsprov;
use std::sync::Arc;
use std::sync::atomic::AtomicBool;

// Preserve the original launch commands for existing hosts. Normalise
// option names only during comparison, never inside a filename or address.
fn option(key: &str) -> &str {
    match key {
        "--file" => "--fil", "--nodes" => "--noder", "--public" => "--publik",
        "--limit" => "--tak", "--node-port" => "--nodport", "--private" => "--intern",
        "--no-import" => "--ingen-import", "--coordinator" => "--hjarta",
        "--with-parent" => "--med-foralder", "--start-time" => "--starttid",
        "--metrics" => "--matt", _ => key,
    }
}
pub fn arg(namn: &str) -> Option<String> { let a: Vec<String> = std::env::args().collect(); a.iter().position(|x| option(x) == namn).and_then(|i| a.get(i + 1).cloned()) }
pub fn flagga(namn: &str) -> bool { std::env::args().any(|x| option(&x) == namn) }
fn tal<T: std::str::FromStr>(namn: &str, annars: T) -> T { arg(namn).and_then(|s| s.parse().ok()).unwrap_or(annars) }

/// Hosts that expose the world or use multiple workers opt into character imports.
fn local_world() -> bool {
    matches!(std::env::args().nth(1).as_deref(), None | Some("world" | "varld"))
        && tal("--noder", 1) == 1 && !flagga("--publik")
}
/// Your own world listens to this computer only. Players elsewhere need --public.
pub fn player_side() -> &'static str {
    if local_world() { "127.0.0.1" } else { "0.0.0.0" }
}
fn import_tillaten() -> bool {
    !flagga("--ingen-import") && (local_world() || flagga("--import"))
}

pub fn val(port: u16, fil: String) -> hjarta::Val { hjarta::Val { port, nodport: tal("--nodport", port), fil, tempo: tal("--tempo", 1.0), importera: import_tillaten(), tak: arg("--tak").and_then(|s| s.parse().ok()), intern: arg("--intern").unwrap_or("127.0.0.1".into()), starttid: arg("--starttid").and_then(|s| s.parse().ok()), matt: arg("--matt") } }

fn main() {
    let lage = std::env::args().nth(1).unwrap_or("world".into());
    let port: u16 = tal("--port", 7777);
    let fil = arg("--fil").unwrap_or("min.varld".into());
    let evigt = Arc::new(AtomicBool::new(false));
    // When the game that started us goes away, so should we
    if flagga("--med-foralder") { let s = evigt.clone(); std::thread::spawn(move || { let mut b = [0u8; 1]; loop { match std::io::Read::read(&mut std::io::stdin(), &mut b) { Ok(0) | Err(_) => break, _ => {} } } s.store(true, std::sync::atomic::Ordering::Relaxed); std::thread::sleep(std::time::Duration::from_millis(800)); std::process::exit(0); }); }
    match lage.as_str() {
        // Everything in one process: your own world
        "world" | "varld" if tal("--noder", 1) == 1 => {
            let mut h = match hjarta::Hjarta::ny(val(port, fil)) { Ok(h) => h, Err(e) => { eprintln!("Could not start world: {e}"); std::process::exit(2) } };
            let s = evigt.clone();
            let publik = arg("--publik").unwrap_or_default();
            std::thread::spawn(move || {
                // Without its worker the world is empty. Save and close instead.
                struct Close(Arc<AtomicBool>);
                impl Drop for Close { fn drop(&mut self) { self.0.store(true, std::sync::atomic::Ordering::Relaxed); } }
                let _close = Close(s.clone());
                nod::Nod::ny(&format!("127.0.0.1:{}", tal("--nodport", port)), port.wrapping_add(1), &publik, "127.0.0.1").kor(s)
            });
            h.kor(evigt, Some(port));
        }
        // The heart and several processes on one machine. If a process dies, a new one is started.
        "world" | "varld" => {
            let n: usize = tal("--noder", 1);
            let exe = std::env::current_exe().unwrap();
            let e2 = evigt.clone();
            std::thread::spawn(move || { let mut barn: Vec<Option<std::process::Child>> = (0..n).map(|_| None).collect(); loop {
                for (i, b) in barn.iter_mut().enumerate() { if b.as_mut().is_none_or(|c| !matches!(c.try_wait(), Ok(None))) { *b = std::process::Command::new(&exe).args(["nod", "--med-foralder", "--hjarta", &format!("127.0.0.1:{}", tal("--nodport", port)), "--port", &(port + 1 + i as u16).to_string(), "--publik", &arg("--publik").unwrap_or_default()]).stdin(std::process::Stdio::piped()).spawn().ok(); } }
                if e2.load(std::sync::atomic::Ordering::Relaxed) { break; }
                std::thread::sleep(std::time::Duration::from_millis(500));
            } });
            let mut h = hjarta::Hjarta::ny(val(port, fil)).expect("coordinator failed to start");
            h.kor(evigt, Some(port));
        }
        "coordinator" | "hjarta" => { let mut h = hjarta::Hjarta::ny(val(port, fil)).expect("coordinator failed to start"); println!("READY {port}"); h.kor(evigt, None); }
        "node" | "nod" => nod::Nod::ny(&arg("--hjarta").expect("--coordinator address:port"), tal("--port", 0), &arg("--publik").unwrap_or_default(), &arg("--intern").unwrap_or("127.0.0.1".into())).kor(evigt),
        "audit" | "revision" => { let db = rusqlite::Connection::open(&fil).unwrap(); match bok::Bok::revision(&db) { Ok((n, k)) => println!("Ledger balanced: {n} events, {k} accounts"), Err(e) => { println!("ERROR: {e}"); std::process::exit(1) } } }
        "backup" => {
            let copy = format!("{fil}.bak");
            let open = rusqlite::Connection::open_with_flags(&fil, rusqlite::OpenFlags::SQLITE_OPEN_READ_WRITE).map_err(|e| e.to_string());
            match open.and_then(|db| bok::Bok::backup(&db, &copy)) { Ok(()) => println!("Saved {copy}"), Err(e) => { eprintln!("ERROR: {e}"); std::process::exit(1) } }
        }
        "robot" => robot::huvud(),
        _ => { eprintln!("server world [--port 7777] [--file FILE] [--nodes 1] [--public ADDRESS] [--limit N] [--import | --no-import]\nserver coordinator | node --coordinator ADDRESS:PORT | audit --file FILE | backup --file FILE | robot ..."); std::process::exit(2) }
    }
}
