#!/usr/bin/env python3
"""Check goals A–J, running independent tests in parallel. Never retry a failed test."""
import os, pathlib, re, shutil, subprocess, sys, threading, time
ROT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROT)
UT = ROT / "build/verify"; shutil.rmtree(UT, ignore_errors=True); UT.mkdir(parents=True)
KARNOR = os.cpu_count() or 4; T0 = time.time()
SV = "target/release/server"; SPEL = "./breathing.x86_64"
resultat = {}   # test ID -> (passed, seconds, raw output)
las = threading.Condition(); ledigt = [max(KARNOR * 1.0, 2.0)]

# Preserve log filenames, CLI switches and machine-readable markers from the test harness.
LABELS = {
    "bygg": "Build", "enhetsprov": "Unit tests", "last-1100-4": "Load (1,100 bots on 4 workers)",
    "genomspelning": "Offline playthrough", "krasch": "Worker restarts",
    "klient-bygget": "Packaged client", "klient-kallan": "Source client",
    "texter": "English copy", "inget-tak": "Population limits", "prov-tak": "Population test",
    "prov-handel": "Trade", "prov-klan": "Clans", "prov-strid": "Combat", "prov-krig": "War",
    "prov-karavan": "Caravans", "prov-chatt": "Chat", "prov-fusk": "Client restrictions", "prov-delat": "Shared view",
}
BATTLE = r"(?<=in one battle )\d+(?= \(median\))"
TRANSFERS = r"\d+(?= handovers between processes)"

def summary(test, line):
    if test == "last-1100-4": return f"{line} bots in one battle (median)"
    if test == "krasch":
        if line.isdigit(): return f"{line} transfers between workers"
        if line.startswith("audit: "): return line.replace("audit:", "ledger audit:")
        return re.sub(r"bags: (\d+) players see exactly what the ledger says, (\d+) see something else",
                      r"inventories matching the ledger: \1, mismatches: \2", line)
    if test.startswith("prov-"): return re.sub(r"PASSED (\d+) of (\d+) checks", r"\1 of \2 checks", line)
    if test.startswith("rum-"):
        return re.sub(r"PASSED (.+) by (\d+) players (.+) falls, rtt (\d+) ms, loss (\d+) %",
                      r"\1 · \2 players \3 times downed, RTT \4 ms, \5% packet loss", line)
    return line

def kor(namn, kmd, vikt=1.0, tid=600, krav=(), forbud=(), kod=0, cwd=ROT, visa=None):
    """Require all patterns in krav and reject any matches from forbud."""
    vikt = min(vikt, max(KARNOR * 1.0, 2.0))
    with las:
        while ledigt[0] < vikt - 1e-6: las.wait()
        ledigt[0] -= vikt
    t = time.time(); hem = UT / "hem" / namn; hem.mkdir(parents=True, exist_ok=True); fil = UT / f"{namn}.txt"
    miljo = {**os.environ, "TMPDIR": str(hem)}
    if "breathing" in " ".join(kmd) or "--path" in kmd: miljo |= {"HOME": str(hem), "XDG_DATA_HOME": str(hem / "data"), "XDG_CONFIG_HOME": str(hem / "conf")}
    with open(fil, "w") as f:
        try: k = subprocess.run(kmd, stdout=f, stderr=subprocess.STDOUT, timeout=tid, cwd=cwd, env=miljo).returncode
        except subprocess.TimeoutExpired: k = None; f.write("\nTIMEOUT\n")
    text = fil.read_text(errors="replace"); brist = []
    if k != kod: brist.append(f"timed out after {tid} s" if k is None else f"exit code {k}")
    brist += [f"missing {m!r}" for m in krav if not re.search(m, text, re.M)]
    brist += [f"unexpected {m!r}" for m in forbud if re.search(m, text, re.M)]
    ok = not brist; s = time.time() - t
    with las:
        ledigt[0] += vikt; resultat[namn] = (ok, s, text); las.notify_all()
        rad = ""
        if visa:
            matches = re.findall(visa, text, re.M)[-3:]
            rad = "  " + " | ".join(summary(namn, x if isinstance(x, str) else x[0]) for x in matches)
        label = LABELS.get(namn, namn.replace("rum-", "Encounter "))
        print(f"[{time.time() - T0:5.0f} s] {'PASS' if ok else 'FAIL'} {label} ({s:.0f} s){rad[:230]}{'  ' + ', '.join(brist) if brist else ''}")
        if not ok: print("\n".join("      | " + r[:220] for r in text.strip().splitlines()[-14:]))
    shutil.rmtree(hem, ignore_errors=True)
    return ok
def samtidigt(jobb):
    tr = [threading.Thread(target=kor, args=j[:2], kwargs=j[2]) for j in jobb]
    for x in tr: x.start(); time.sleep(0.05)
    for x in tr: x.join()
def ok(*namn): return all(resultat.get(n, (False,))[0] for n in namn)

GODOTFEL = [r"SCRIPT ERROR", r"SHADER ERROR", r"^ERROR", r"panicked"]
# 1. Build both platforms from source.
print(f"Host: {KARNOR} CPU cores. The Linux client runs under a virtual display with software rendering.")
if not kor("bygg", ["bash", "tools/bygg.sh", "linux", "windows"], tid=2400): print("Build failed. Cannot run the remaining checks."); sys.exit(1)
godot = subprocess.run(["bash", "-c", "source tools/verktyg.sh; echo $GODOT"], capture_output=True, text=True).stdout.strip().splitlines()[-1]
kor("enhetsprov", ["cargo", "test", "--release", "--workspace", "--locked"], tid=1500, krav=[r"varje_kemiregel_galler_varje_varelse \.\.\. ok", r"samma_regler_for_alla \.\.\. ok", r"elden_sprids_med_vinden_och_vatten_stoppar_den \.\.\. ok", r"anga_laker_van_som_fiende \.\.\. ok", r"blixten_kedjar_aven_till_den_som_kastade_den \.\.\. ok", r"is_bar_och_eld_lyfter \.\.\. ok"], forbud=[r"FAILED", r"[1-9]\d* ignored", r"[1-9]\d* filtered"], visa=r"\d+ passed; \d+ failed")
def exportlogg():
    fel = [f"{f.name}: {r}" for f in (ROT / "build").glob("export-*.log") for r in f.read_text(errors="replace").splitlines() if re.search("ERROR", r)]
    slag = {"build/linux/breathing.x86_64": b"\x7fELF", "build/linux/server": b"\x7fELF", "build/windows/breathing.exe": b"MZ", "build/windows/server.exe": b"MZ"}
    fel += [f"{p} is missing or has the wrong file format" for p, m in slag.items() if not (ROT / p).exists() or (ROT / p).open("rb").read(len(m)) != m]
    for p in slag:
        if (ROT / p).is_file(): print(f"      {p}: {(ROT / p).stat().st_size / 1e6:.0f} MB")
    resultat["filer"] = (not fel, 0, "\n".join(fel)); [print("      ERROR", x) for x in fel]
exportlogg()

# 2. Run load tests in isolation to avoid contention with other tests.
kor("last-1100-4", [SV, "robot", "last", "--antal", "1100", "--strid", "560", "--noder", "4", "--tid", "35", "--port", "21000"], vikt=99, krav=[r"^PASSED"], visa=BATTLE)
kapacitet = {}
for noder, steg in ((1, (1000, 1400, 1800, 2200, 2600)), (2, (1800, 2400, 3000, 3600, 4200)), (4, (2500, 3000, 3500, 4000, 4500))):
    for i, n in enumerate(steg):
        namn = f"kapacitet-{noder}-{n}"
        k = subprocess.run([SV, "robot", "last", "--antal", str(n), "--strid", "300", "--noder", str(noder), "--tid", "22", "--port", str(21100 + noder * 100 + i * 20), "--kapacitet"], capture_output=True, text=True, timeout=300)
        m = re.search(r"CAPACITY processes \d+ robots (\d+) (\w+) ms ([\d.]+) dropped (\S+) server ([\d.]+) robots ([\d.]+) heart ([\d.]+)", k.stdout); (UT / f"{namn}.txt").write_text(k.stdout + k.stderr)
        if not m: break
        print(f"[{time.time() - T0:5.0f} s]     Workers: {noder}, bots: {n}. {'Keeping up' if m[2] == 'KEEPS_UP' else 'Falling behind'}, {m[3]} ms per 33 ms tick, {m[4]} dropped ticks. CPU cores: world {m[5]}, coordinator {m[7]}, bots {m[6]}")
        if m[2] != "KEEPS_UP": kapacitet[noder] = (*kapacitet.get(noder, (0,))[:1], m); break
        kapacitet[noder] = (n, None)

# 3. Run all remaining independent tests in parallel.
F = [(m, 5) for m in range(4)] + [(m, n) for m in range(4, 9) for n in (8, 16)]
DELAR = ["handel", "klan", "strid", "krig", "karavan", "chatt", "fusk", "tak", "delat"]
xvfb = ["xvfb-run", "-a", "-s", "-screen 0 1280x960x24"]; bygge = ROT / "build/linux"; bilder = UT / "bilder"; bilder.mkdir()
jobb = [("genomspelning", ["bash", str(ROT / "tools/utan_nat.sh"), *xvfb, SPEL, "--resolution", "1280x720", "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--", "genomspelning", f"ut={bilder}", "tempo=4"], dict(vikt=1.5, tid=1700, cwd=bygge, krav=[r"Network cards in the test: \['lo'\]", r"THE FIRST BREATH IS FREE", r"PLAYTHROUGH COMPLETE"], forbud=GODOTFEL, visa=r"THE FIRST BREATH IS FREE|entered The Underfold|cleared The .*")),
        ("krasch", [SV, "robot", "last", "--antal", "600", "--strid", "260", "--noder", "3", "--tid", "45", "--doda", "5", "--port", "22000"], dict(vikt=1.0, krav=[r"^PASSED", r" 0 see something else", r"audit: Ok"], visa=TRANSFERS + r"|bags: .*|audit: Ok\S+ \S+")),
        ("klient-bygget", [*xvfb, SPEL, "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--", "klient", "tyst=1"], dict(vikt=1.0, cwd=bygge, krav=[r"CLIENT DONE"], forbud=GODOTFEL, visa=r"CLIENT.*")),
        ("klient-kallan", [godot, "--headless", "--path", "spel", "--audio-driver", "Dummy", "--", "klient", "tyst=1"], dict(vikt=1.0, krav=[r"CLIENT DONE"], forbud=GODOTFEL, visa=r"CLIENT.*")),
        ("assets", ["python3", "tools/assets.py", "--check"], dict(vikt=0.2, krav=[r"^assets: \d+ files match"], visa=r"^assets: .*")),
        ("texter", ["python3", "tools/textprov.py"], dict(vikt=0.2, krav=[r"^English game copy .* 0 errors$"], visa=r"English game copy .*")),
        ("licences", ["python3", "tools/licences.py", "--check"], dict(vikt=0.2, krav=[r"^licences: \d+ libraries, 0 missing"], visa=r"^licences: .*")),
        ("inget-tak", ["python3", "tools/takprov.py"], dict(vikt=0.2, krav=[r" 0 unclassified limits"], visa=r".*unclassified limits.*"))]
jobb += [(f"prov-{d}", [SV, "robot", "prov", "--del", d, "--port", str(23000 + i * 50)], dict(vikt=0.35, tid=900, krav=[r"^PASSED"], forbud=[r"^\s+BAD", r"panicked"], visa=r"^PASSED.*")) for i, d in enumerate(DELAR)]
jobb += [(f"rum-{m}-{n}", [SV, "robot", "rum", "--mall", str(m), "--n", str(n), "--ms", "100", "--forlust", "0.02", "--tid", "600", "--port", str(24000 + i * 20), "--tyst"], dict(vikt=0.3 if n < 16 else 0.45, tid=700, krav=[r"^PASSED"], visa=r"^PASSED.*")) for i, (m, n) in enumerate(F)]
samtidigt(jobb)

# 4. Report each goal separately.
tal = lambda namn, m: (re.search(m, resultat.get(namn, (0, 0, ""))[2]) or ["unavailable"])[0]
kap = "; ".join(f"{n} worker{'s' if n > 1 else ''}: at least {k[0]} bots" for n, k in sorted(kapacitet.items()))
rader = [("A", ok("enhetsprov"), "All unit tests, including every chemistry rule for players, residents, animals, enemies and bosses"),
    ("B", ok("genomspelning"), "Solo offline playthrough using real inputs in the packaged game, from a new character to freeing The First Breath"),
    ("C", ok("inget-tak", "prov-tak") and "protokollet_har_inget_tak_for_antalet_spelare ... ok" in resultat["enhetsprov"][2], "No population cap in the code, protocol or data. Player 100,001 can join"),
    ("D", ok("last-1100-4") and set(kapacitet) == {1, 2, 4} and all(k[0] >= 1000 for k in kapacitet.values()), f"1,100 bots on 4 workers. Median number in one battle: {tal('last-1100-4', BATTLE)}. Capacity by worker count: {kap or 'unavailable'}"),
    ("E", ok("krasch"), f"Ledger integrity after killing 5 workers during combat and trade. Transfers between workers: {tal('krasch', TRANSFERS)}"),
    ("F", ok(*[f"rum-{m}-{n}" for m, n in F]), "4 dungeons with 5 players, 5 raids with both 8 and 16 players, 100 ms latency and 2% packet loss"),
    ("G", ok("prov-delat", *[f"prov-{d}" for d in DELAR[:6]]), "One shared view of players, residents and creatures. Faction meter, Windspire wars, PvP protection, marking, caravans, trade, clans, bases, sieges and chat, including abuse cases"),
    ("H", ok("prov-fusk"), "Modified clients cannot teleport, create items or deal illegitimate damage"),
    ("I", ok("texter", "klient-bygget", "klient-kallan"), "English UI, keyboard, mouse and controller. Simulated events, no physical gamepad"),
    ("J", ok("bygg", "genomspelning", "klient-bygget") and resultat["filer"][0], "Windows and Linux builds. Only the Linux build is launched and played here")]
print("\nWhat limits throughput?")
for n, k in sorted(kapacitet.items()):
    m = k[1] if len(k) > 1 else None
    workers = f"{n} worker{'s' if n > 1 else ''}"
    if m:
        s = float(m[5]) + float(m[6]) + float(m[7])
        diagnosis = ("CPU use is high and includes the bots themselves." if s > KARNOR * 0.8 else
                     f"Only {s:.1f} of {KARNOR} cores are in use. The busiest worker may be thread-bound. More workers may help.")
        print(f"  {workers}: {m[3]} ms per tick at {m[1]} bots. {diagnosis}")
    else: print(f"  {workers}: the test did not reach a limit.")
print("  These measurements use bots on one machine. They give lower bounds on capacity.\n")
for p, o, t in rader: print(f"{'PASS' if o else 'FAIL'} {p}  {t}")
alla = all(r[1] for r in rader) and all(r[0] for r in resultat.values())
print(f"\n{'ALL CHECKS PASSED' if alla else 'VERIFICATION FAILED'} after {(time.time() - T0) / 60:.0f} minutes, {len(resultat)} test runs")
sys.exit(0 if alla else 1)
