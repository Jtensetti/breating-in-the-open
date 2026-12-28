"""Packa upp och startprova ett lokalt Mac-bygge från build_macos.py."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import check
from build_macos import APP

# Ett gammalt paket kan ignorera en ny resparameter. Kräv även rätt slutvillkor.
PROV = {
    "klient": (["klient"], 1145, "inga gamla inbjudningar efter utloggning"),
    "lek": (["lek"], 7, "gräsbrand ger uppvind på samma plats"),
    "norr": (["norr"], 3, "glidflykt till (91.0, 355.0, 158.0)"),
    "sal": (["resa", "tempo=2", "sal"], 20, "pelaren i Kharoven vaknade"),
    "leth": (["resa", "tempo=2", "leth"], 27, "såld vara borta även efter ny omstart"),
}


# Detta är provspelarens valda väg. Vanliga spelare kan välja en annan ordning.
RESMAL = (
    "väljer folk", "framme vid Old Kettle", "klarade The Bellfoundry",
    "klarade The Crucible of Kharoven", "klarade The Sea That Swallowed Heaven",
    "klarade The Court of Hollow Kings", "klarade The Mother of Thunder",
    "framme vid smedjan", "smidde och tog på sig Plain Ward Armour",
    "smidde och tog på sig Plain Ward Hammer", "smidde och tog på sig Fine Ward Armour",
    "Gapet är öppet", "nere i Underlandet", "klarade The Last Exhalation",
    "URANDAN ÄR FRI.",
)


def hel_resa(logg):
    if re.search(r"ERROR:|MISSLYCK|^\s*FEL |tappade anslutningen|panicked", logg, re.M):
        return False
    if logg.splitlines().count("GENOMSPELNING KLAR") != 1:
        return False
    fore = logg.split("GENOMSPELNING KLAR", 1)[0]
    steg = re.findall(r"^\[ *[0-9]+ s\] (.+)$", fore, re.M)
    return (len(steg) >= len(RESMAL) and steg[-1].startswith(RESMAL[-1])
            and [rad for rad in steg if rad in RESMAL] == list(RESMAL[:-1]))


def godkant(namn, logg):
    _, minst, slut = PROV[namn]
    typ = {"klient": "KLIENTPROV", "lek": "LEKPROV", "norr": "NORR"}.get(namn, "RESEPROV")
    resultat = re.findall(rf"^{typ} KLART: (\d+) av (\d+) krav$", logg, re.M)
    return (len(resultat) == 1 and int(resultat[0][0]) == int(resultat[0][1]) >= minst
            and "  ok  " + slut in logg
            and not re.search(r"ERROR:|MISSLYCK|^\s*FEL ", logg, re.M))


def langkorning(kommando, katalog, env, starttid=45, maxtid=1200):
    """Ett fast slumptalsfrö kan ge två långa prov samma lokala serverport."""
    import fcntl
    las = katalog.parent.parent / "veyr-genomspelning.lock"
    with las.open("a") as fil:
        try:
            fcntl.flock(fil, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("En annan genomspelning pågår. Kör en lång resa i taget.") from exc
        with subprocess.Popen(kommando, cwd=katalog, env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as barn:
            try:
                try:
                    logg, _ = barn.communicate(timeout=starttid)
                except subprocess.TimeoutExpired:
                    if not any(katalog.rglob("min.varld")):
                        raise ValueError("Genomspelningen startade ingen egen värld. Kontrollera om provporten används.")
                    logg, _ = barn.communicate(timeout=maxtid - starttid)
            finally:
                if barn.poll() is None:
                    barn.kill()
                    barn.wait()
            return subprocess.CompletedProcess(kommando, barn.returncode, logg)


def kor(program, hem, namn):
    katalog = hem / namn
    katalog.mkdir()
    env = dict(os.environ, HOME=str(katalog), CFFIXED_USER_HOME=str(katalog))
    hela = namn == "genomspelning"
    argument = [namn, "tempo=4"] if hela else PROV[namn][0]
    kommando = [program, "--headless", "--audio-driver", "Dummy", "--", *argument]
    if hela:
        svar = langkorning(kommando, katalog, env)
    else:
        svar = subprocess.run(kommando, cwd=katalog, env=env, text=True, timeout=1200,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    logg = svar.stdout
    print(f"\n--- {namn} ---\n{logg}", flush=True)
    profil = any(katalog.rglob("min.varld"))
    if not profil:
        print(f"{namn} saknar egen sparfil.", file=sys.stderr)
    return svar.returncode == 0 and profil and (hel_resa(logg) if hela else godkant(namn, logg))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arkiv", type=Path, help="En egen lokal Veyr-Etapp-2-macOS.zip. Spelet körs.")
    parser.add_argument("--parallellt", action="store_true", help="Kör proven samtidigt.")
    parser.add_argument("--bara-genomspelning", action="store_true", help="Kör bara den långa resan med fyra pelare i fyrdubbelt tempo.")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("Mac-provet behöver macOS.")
    with tempfile.TemporaryDirectory(prefix="veyr-prov-") as temp:
        rot = Path(temp).resolve()
        app = rot / "paket" / APP
        print("SHA256", hashlib.sha256(args.arkiv.read_bytes()).hexdigest(), flush=True)
        subprocess.run(["ditto", "-x", "-k", args.arkiv, app.parent], check=True)
        subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
        fel = check.check("macos", app)
        if fel:
            raise ValueError("\n".join(fel))
        program = app / "Contents" / "MacOS" / check.mac_name(app)
        if args.bara_genomspelning:
            return 0 if kor(program, rot, "genomspelning") else 1
        with ThreadPoolExecutor(max_workers=3 if args.parallellt else 1) as pool:
            jobb = {n: pool.submit(kor, program, rot, n) for n in PROV}
            utfall = {n: jobb[n].result() for n in PROV}
        for n, ok in utfall.items():
            print(n, "OK" if ok else "FEL")
        return 0 if all(utfall.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Fel vid paketprov. {exc}")
