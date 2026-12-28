"""Starta två egna Mac-arkiv i samma tillfälliga hem och följ en gammal karaktär."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile

import check
from build_macos import APP


def packa(arkiv, katalog):
    subprocess.run(["ditto", "-x", "-k", arkiv, katalog], check=True)
    app = katalog / APP
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
    fel = check.check("macos", app)
    if fel:
        raise ValueError("\n".join(fel))
    return app / "Contents" / "MacOS" / check.mac_name(app)


def starta(program, hem, args, slut):
    env = dict(os.environ, HOME=str(hem), CFFIXED_USER_HOME=str(hem))
    svar = subprocess.run([program, "--headless", "--audio-driver", "Dummy", "--", *args],
                          env=env, cwd=hem, text=True, timeout=240,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if (svar.returncode or svar.stdout.splitlines().count(slut) != 1
            or re.search(r"ERROR:|MISSLYCK|^\s*FEL ", svar.stdout, re.M)):
        print(svar.stdout, flush=True)
        raise ValueError(f"{args[0]} nådde inte sitt slutvillkor.")
    for rad in svar.stdout.splitlines():
        if rad == slut or (args[0] == "aterbesok" and "  ok  " in rad):
            print(rad, flush=True)


def las(fil):
    if not fil.is_file():
        raise ValueError("Provvärlden saknas.")
    with closing(sqlite3.connect(str(fil))) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Provvärlden är skadad.")
        (nummer, namn, data), = db.execute("SELECT id, namn, data FROM kar")
        kar = json.loads(data)
        saldo = list(db.execute("SELECT konto, sak, antal FROM saldo WHERE konto > 0 ORDER BY konto, sak"))
        if namn != "Knappen" or not saldo:
            raise ValueError("Fel karaktär eller tomt saldo i provvärlden.")
        return (nummer, namn, kar["mer"]["fron"], saldo), kar["pos"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gammalt", type=Path, help="Eget arkiv före verktygsbytet (ae514ee).")
    parser.add_argument("nytt", type=Path, help="Eget arkiv med återbesöksprov.")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("Mac-provet behöver macOS.")
    with tempfile.TemporaryDirectory(prefix="veyr-ater-") as temp:
        rot = Path(temp).resolve()
        hem = rot / "hem"
        hem.mkdir()
        gammalt = packa(args.gammalt, rot / "gammalt")
        nytt = packa(args.nytt, rot / "nytt")
        starta(gammalt, hem, ["klient"], "KLIENTPROV KLART: 1132 av 1132 krav")
        fil, = hem.rglob("min.varld")
        fore, (x, _, z) = las(fil)
        val = fil.with_name("installningar.cfg")
        if "[tangenter]" in val.read_text(encoding="utf-8"):
            raise ValueError("Det gamla provet sparade oväntade knappval.")
        with val.open("a", encoding="utf-8") as cfg:
            cfg.write('\n[tangenter]\nin=[["t", 74], ["a", 4, 1]]\nut=[["t", 75], ["a", 5, 1]]\n')
        starta(nytt, hem, ["aterbesok", f"id={fore[0]}", f"x={x}", f"z={z}"],
               "ÅTERBESÖK KLART: 5 av 5 krav")
        efter, _ = las(fil)
        if fore != efter or list(hem.rglob("min.varld")) != [fil]:
            raise ValueError("Värld, karaktär, frön eller saldon ändrades vid återkomst.")
        print("Samma värld, karaktär, frön och saldon. Båda integritetsproven godkända.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Fel vid återbesök. {exc}")
