"""Launch two Mac archives in a temporary home and follow a returning character."""
import argparse
import filecmp
from contextlib import closing, nullcontext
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
from prova_macos import client_probe


def packa(arkiv, katalog):
    subprocess.run(["ditto", "-x", "-k", arkiv, katalog], check=True)
    app = katalog / APP
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
    fel = check.check("macos", app)
    if fel:
        raise ValueError("\n".join(fel))
    return app / "Contents" / "MacOS" / check.mac_name(app)


# Older archives report their original test totals in Swedish.
OLD_RESULTS = ("KLIENTPROV KLART: 1132 av 1132 krav", "KLIENTPROV KLART: 1145 av 1145 krav")
RETURN_RESULTS = ("RETURN DONE: 5 of 5 checks",)


def starta(program, hem, args, expected):
    env = dict(os.environ, HOME=str(hem), CFFIXED_USER_HOME=str(hem))
    with client_probe() if args[0] == "klient" else nullcontext():
        svar = subprocess.run([program, "--headless", "--audio-driver", "Dummy", "--", *args],
                              env=env, cwd=hem, text=True, timeout=240,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = svar.stdout.splitlines()
    summaries = [line for line in lines if line.startswith(("KLIENTPROV KLART:", "RETURN DONE:", "MARKET RETURN DONE:"))]
    if (svar.returncode or len(summaries) != 1 or summaries[0] not in expected
            or re.search(r"ERROR:|MISSLYCK|\bFAILED\b|^\s*(?:FEL|FAIL|FAILURE)\b", svar.stdout, re.M)):
        print(svar.stdout, flush=True)
        raise ValueError(f"The {args[0]} test did not complete successfully.")
    for rad in lines:
        if rad in expected or (args[0] in ("aterbesok", "market_return") and "  ok  " in rad):
            print(rad, flush=True)


def las(fil):
    if not fil.is_file():
        raise ValueError("Missing test world.")
    with closing(sqlite3.connect(str(fil))) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Damaged test world.")
        (nummer, namn, data), = db.execute("SELECT id, namn, data FROM kar")
        kar = json.loads(data)
        saldo = list(db.execute("SELECT konto, sak, antal FROM saldo WHERE konto > 0 ORDER BY konto, sak"))
        if namn != "Knappen" or not saldo:
            raise ValueError("Wrong character or empty balance in the test world.")
        return (nummer, namn, kar["mer"]["fron"], saldo), kar["pos"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gammalt", metavar="OLD_ARCHIVE", type=Path, help="Old archive with a supported client test.")
    parser.add_argument("nytt", metavar="NEW_ARCHIVE", type=Path, help="New archive with the return test.")
    parser.add_argument("--restore", action="store_true",
                        help="Back up the closed old world and play the restored copy in a fresh home.")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("This test requires macOS.")
    with tempfile.TemporaryDirectory(prefix="veyr-ater-") as temp:
        rot = Path(temp).resolve()
        hem = rot / "hem"
        hem.mkdir()
        gammalt = packa(args.gammalt, rot / "gammalt")
        nytt = packa(args.nytt, rot / "nytt")
        starta(gammalt, hem, ["klient"], OLD_RESULTS)
        fil, = hem.rglob("min.varld")
        val = fil.with_name("installningar.cfg")
        if "[tangenter]" in val.read_text(encoding="utf-8"):
            raise ValueError("Unexpected custom key bindings in the old test.")
        with val.open("a", encoding="utf-8") as cfg:
            cfg.write('\n[tangenter]\nin=[["t", 74], ["a", 4, 1]]\nut=[["t", 75], ["a", 5, 1]]\n')
        if args.restore:
            import offline_world
            old = fil.parent
            previous = hem
            hem = rot / "recovery"
            fil = hem / fil.relative_to(previous)
            fil.parent.parent.mkdir(mode=0o700, parents=True)
            snapshot = rot / "snapshot"
            offline_world.transfer("snapshot", old, snapshot)
            offline_world.transfer("restore", snapshot, fil.parent)
            for name in offline_world.FILES:
                if not filecmp.cmp(old / name, fil.parent / name, shallow=False):
                    raise ValueError(f"{name} changed during recovery.")
            print("Closed profile matches the recovered world, identity and settings byte for byte.")
        fore, (x, _, z) = las(fil)
        starta(nytt, hem, ["aterbesok", f"id={fore[0]}", f"x={x}", f"z={z}"],
               RETURN_RESULTS)
        efter, _ = las(fil)
        if fore != efter or list(hem.rglob("min.varld")) != [fil]:
            raise ValueError("World, character, seeds or balances changed on return.")
        if args.restore:
            for name, copy in offline_world.FILES.items():
                if not filecmp.cmp(old / name, snapshot / copy, shallow=False):
                    raise ValueError(f"The original {name} changed during the return journey.")
            print("The original profile remains unchanged after playing the restored copy.")
        print("Same world, character, seeds and balances. Both integrity checks passed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Return test failed. {exc}")
