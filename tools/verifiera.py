#!/usr/bin/env python3
"""Kör alla prov för punkt A–J. Det som är oberoende körs samtidigt. Inget prov görs om: ett fel är ett fel."""
import os, pathlib, re, shutil, subprocess, sys, threading, time
ROT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROT)
UT = ROT / "build/verify"; shutil.rmtree(UT, ignore_errors=True); UT.mkdir(parents=True)
KARNOR = os.cpu_count() or 4; T0 = time.time()
SV = "target/release/server"; SPEL = "./breathing.x86_64"
resultat = {}   # namn -> (ok, sekunder, text)
las = threading.Condition(); ledigt = [max(KARNOR * 1.0, 2.0)]

def kor(namn, kmd, vikt=1.0, tid=600, krav=(), forbud=(), kod=0, cwd=ROT, visa=None):
    """krav: mönster som ska finnas i utskriften. forbud: mönster som inte får finnas."""
    vikt = min(vikt, max(KARNOR * 1.0, 2.0))
    with las:
        while ledigt[0] < vikt - 1e-6: las.wait()
        ledigt[0] -= vikt
    t = time.time(); hem = UT / "hem" / namn; hem.mkdir(parents=True, exist_ok=True); fil = UT / f"{namn}.txt"
    miljo = {**os.environ, "TMPDIR": str(hem)}
    if "breathing" in " ".join(kmd) or "--path" in kmd: miljo |= {"HOME": str(hem), "XDG_DATA_HOME": str(hem / "data"), "XDG_CONFIG_HOME": str(hem / "conf")}
    with open(fil, "w") as f:
        try: k = subprocess.run(kmd, stdout=f, stderr=subprocess.STDOUT, timeout=tid, cwd=cwd, env=miljo).returncode
        except subprocess.TimeoutExpired: k = "tiden slut"; f.write("\nTIDEN SLUT\n")
    text = fil.read_text(errors="replace"); brist = []
    if k != kod: brist.append(f"kod {k}")
    brist += [f"saknar {m!r}" for m in krav if not re.search(m, text, re.M)]
    brist += [f"innehåller {m!r}" for m in forbud if re.search(m, text, re.M)]
    ok = not brist; s = time.time() - t
    with las:
        ledigt[0] += vikt; resultat[namn] = (ok, s, text); las.notify_all()
        rad = ""
        if visa: rad = "  " + " | ".join(x if isinstance(x, str) else x[0] for x in re.findall(visa, text, re.M)[-3:])
        print(f"[{time.time() - T0:5.0f} s] {'ok ' if ok else 'FEL'} {namn} ({s:.0f} s){rad[:230]}{'  ' + ', '.join(brist) if brist else ''}")
        if not ok: print("\n".join("      | " + r[:220] for r in text.strip().splitlines()[-14:]))
    shutil.rmtree(hem, ignore_errors=True)
    return ok
def samtidigt(jobb):
    tr = [threading.Thread(target=kor, args=j[:2], kwargs=j[2]) for j in jobb]
    for x in tr: x.start(); time.sleep(0.05)
    for x in tr: x.join()
def ok(*namn): return all(resultat.get(n, (False,))[0] for n in namn)

GODOTFEL = [r"SCRIPT ERROR", r"SHADER ERROR", r"^ERROR", r"panicked"]
# 1. Bygg allt från källkoden, för båda systemen
print(f"Maskin: {KARNOR} kärnor. Ingen skärm och inget grafikkort: Linuxspelet ritas i mjukvara.")
if not kor("bygg", ["bash", "tools/bygg.sh", "linux", "windows"], tid=2400): print("Bygget gick inte. Inget mer kan provas."); sys.exit(1)
godot = subprocess.run(["bash", "-c", "source tools/verktyg.sh; echo $GODOT"], capture_output=True, text=True).stdout.strip().splitlines()[-1]
kor("enhetsprov", ["cargo", "test", "--release", "--workspace", "--locked"], tid=1500, krav=[r"varje_kemiregel_galler_varje_varelse \.\.\. ok", r"samma_regler_for_alla \.\.\. ok", r"elden_sprids_med_vinden_och_vatten_stoppar_den \.\.\. ok", r"anga_laker_van_som_fiende \.\.\. ok", r"blixten_kedjar_aven_till_den_som_kastade_den \.\.\. ok", r"is_bar_och_eld_lyfter \.\.\. ok"], forbud=[r"FAILED", r"[1-9]\d* ignored", r"[1-9]\d* filtered"], visa=r"\d+ passed; \d+ failed")
def exportlogg():
    fel = [f"{f.name}: {r}" for f in (ROT / "build").glob("export-*.log") for r in f.read_text(errors="replace").splitlines() if re.search("ERROR", r)]
    slag = {"build/linux/breathing.x86_64": b"\x7fELF", "build/linux/server": b"\x7fELF", "build/windows/breathing.exe": b"MZ", "build/windows/server.exe": b"MZ"}
    fel += [f"{p} saknas eller har fel format" for p, m in slag.items() if not (ROT / p).exists() or (ROT / p).open("rb").read(len(m)) != m]
    for p in slag: print(f"      {p}: {(ROT / p).stat().st_size / 1e6:.0f} MB")
    resultat["filer"] = (not fel, 0, "\n".join(fel)); [print("      FEL", x) for x in fel]
exportlogg()

# 2. Belastningen mäts ensam på maskinen, annars mäter den grannarna
kor("last-1100-4", [SV, "robot", "last", "--antal", "1100", "--strid", "560", "--noder", "4", "--tid", "35", "--port", "21000"], vikt=99, krav=[r"^KLARAD"], visa=r"samma strid \d+ \(median\)|KLARAD.*")
kapacitet = {}
for noder, steg in ((1, (1000, 1400, 1800, 2200, 2600)), (2, (1800, 2400, 3000, 3600, 4200)), (4, (2500, 3000, 3500, 4000, 4500))):
    for i, n in enumerate(steg):
        namn = f"kapacitet-{noder}-{n}"
        k = subprocess.run([SV, "robot", "last", "--antal", str(n), "--strid", "300", "--noder", str(noder), "--tid", "22", "--port", str(21100 + noder * 100 + i * 20), "--kapacitet"], capture_output=True, text=True, timeout=300)
        m = re.search(r"KAPACITET noder \d+ robotar (\d+) (\w+) ms ([\d.]+) tappade (\S+) server ([\d.]+) robotar ([\d.]+) hjarta ([\d.]+)", k.stdout); (UT / f"{namn}.txt").write_text(k.stdout + k.stderr)
        if not m: break
        print(f"[{time.time() - T0:5.0f} s]     {noder} process(er), {n} robotar: {'hinner' if m[2] == 'HINNER' else 'hinner INTE'}, {m[3]} ms per steg av 33, {m[4]} tappade steg. Kärnor: världen {m[5]}, hjärtat {m[7]}, robotarna {m[6]}")
        if m[2] != "HINNER": kapacitet[noder] = (*kapacitet.get(noder, (0,))[:1], m); break
        kapacitet[noder] = (n, None)

# 3. Allt annat är oberoende och körs samtidigt
F = [(m, 5) for m in range(4)] + [(m, n) for m in range(4, 9) for n in (8, 16)]
DELAR = ["handel", "klan", "strid", "krig", "karavan", "chatt", "fusk", "tak"]
xvfb = ["xvfb-run", "-a", "-s", "-screen 0 1280x960x24"]; bygge = ROT / "build/linux"; bilder = UT / "bilder"; bilder.mkdir()
jobb = [("genomspelning", ["bash", str(ROT / "tools/utan_nat.sh"), *xvfb, SPEL, "--resolution", "1280x720", "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--", "genomspelning", f"ut={bilder}", "tempo=4"], dict(vikt=1.5, tid=1700, cwd=bygge, krav=[r"Nätkort i provet: \['lo'\]", r"THE FIRST BREATH IS FREE", r"PLAYTHROUGH COMPLETE"], forbud=GODOTFEL, visa=r"THE FIRST BREATH IS FREE|entered The Underfold|cleared .*pillar")),
        ("krasch", [SV, "robot", "last", "--antal", "600", "--strid", "260", "--noder", "3", "--tid", "45", "--doda", "5", "--port", "22000"], dict(vikt=1.0, krav=[r"^KLARAD", r" 0 ser något annat", r"revision: Ok"], visa=r"\d+ cellbyten mellan processer|väskor: .*|revision: Ok\S+ \S+")),
        ("klient-bygget", [*xvfb, SPEL, "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--", "klient", "tyst=1"], dict(vikt=1.0, cwd=bygge, krav=[r"CLIENT DONE"], forbud=GODOTFEL, visa=r"CLIENT.*")),
        ("klient-kallan", [godot, "--headless", "--path", "spel", "--audio-driver", "Dummy", "--", "klient", "tyst=1"], dict(vikt=1.0, krav=[r"CLIENT DONE"], forbud=GODOTFEL, visa=r"CLIENT.*")),
        ("texter", ["python3", "tools/textprov.py"], dict(vikt=0.2, krav=[r"^English game copy .* 0 errors$"], visa=r"English game copy .*")),
        ("inget-tak", ["python3", "tools/takprov.py"], dict(vikt=0.2, krav=[r" 0 unclassified limits"], visa=r".*unclassified limits.*"))]
jobb += [(f"prov-{d}", [SV, "robot", "prov", "--del", d, "--port", str(23000 + i * 50)], dict(vikt=0.35, tid=900, krav=[r"^KLARAD"], forbud=[r"^\s+FEL", r"panicked"], visa=r"^KLARAD.*")) for i, d in enumerate(DELAR)]
jobb += [(f"rum-{m}-{n}", [SV, "robot", "rum", "--mall", str(m), "--n", str(n), "--ms", "100", "--forlust", "0.02", "--tid", "600", "--port", str(24000 + i * 20), "--tyst"], dict(vikt=0.3 if n < 16 else 0.45, tid=700, krav=[r"^KLARAD"], visa=r"^KLARAD.*")) for i, (m, n) in enumerate(F)]
samtidigt(jobb)

# 4. Redovisning
tal = lambda namn, m: (re.search(m, resultat.get(namn, (0, 0, ""))[2]) or [""])[0]
kap = "; ".join(f"{n} process{'er' if n > 1 else ''}: minst {k[0]}" for n, k in sorted(kapacitet.items()))
rader = [("A", ok("enhetsprov"), "alla enhetsprov, varje kemiregel för spelare, folk, djur, fiender och bossar"),
    ("B", ok("genomspelning"), "ny karaktär till befriad Urandan med riktiga inmatningar, ensam, utan nät, i det byggda spelet"),
    ("C", ok("inget-tak", "prov-tak") and "protokollet_har_inget_tak_for_antalet_spelare ... ok" in resultat["enhetsprov"][2], "inget tak i kod, protokoll eller data. Ny spelare kommer in som nummer 100 001"),
    ("D", ok("last-1100-4") and set(kapacitet) == {1, 2, 4} and all(k[0] >= 1000 for k in kapacitet.values()), f"1 100 robotar, 4 processer, {tal('last-1100-4', r'samma strid [0-9]+')} (median). Robotar som hinns med: {kap}"),
    ("E", ok("krasch"), f"5 processer dödade mitt i strid och handel. {tal('krasch', r'[0-9]+ cellbyten mellan processer')}. Böckerna går jämnt ut"),
    ("F", ok(*[f"rum-{m}-{n}" for m, n in F]), "4 dungeons med 5, 5 raider med 8 och med 16, 100 ms och 2 % förlust"),
    ("G", ok(*[f"prov-{d}" for d in DELAR[:6]]), "falangmätare, vindpelarkrig, skydd, märkning, karavaner, handel, klaner, baser, belägring och chatt, även missbruk"),
    ("H", ok("prov-fusk"), "ändrade klienter kan inte teleportera, skapa föremål eller ge otillåten skada"),
    ("I", ok("texter", "klient-bygget", "klient-kallan"), "English UI, keyboard, mouse and controller. Simulated events, no physical gamepad"),
    ("J", ok("bygg", "genomspelning", "klient-bygget") and resultat["filer"][0], "byggt för Windows och Linux. Linuxbygget spelat här. Windowsbygget är inte startat")]
print("\nVad tar slut först?")
for n, k in sorted(kapacitet.items()):
    m = k[1] if len(k) > 1 else None
    if m: s = float(m[5]) + float(m[6]) + float(m[7]); print(f"  {n} process(er): vid {m[1]} robotar tar ett steg {m[3]} ms. " + ("Maskinens kärnor är fulla, och robotarna tar själva en del av dem." if s > KARNOR * 0.8 else f"Bara {s:.1f} av {KARNOR} kärnor används, så det är den mest belastade processens enda tråd som tar slut. Fler processer hjälper."))
    else: print(f"  {n} process(er): gränsen nåddes inte.")
print("  Siffrorna är uppmätta med robotar på en maskin, inte med människor. De är lägsta nivå, inte tak.\n")
for p, o, t in rader: print(f"{'PASS' if o else 'FAIL'} {p}  {t}")
alla = all(r[1] for r in rader) and all(r[0] for r in resultat.values())
print(f"\n{'ALLT GODKÄNT' if alla else 'INTE GODKÄNT'} efter {(time.time() - T0) / 60:.0f} minuter, {len(resultat)} provkörningar")
sys.exit(0 if alla else 1)
