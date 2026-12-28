"""Reopen both sides of a Leth sale on a recovered copy of a closed test world."""
import argparse
import filecmp
import hashlib
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

import offline_world as world
from market_audit import read_market
from prova_aterbesok import packa, starta
from prova_macos import kor


def check_profile(profile, snapshot):
    for name, copy in world.FILES.items():
        path, archived = profile / name, snapshot / copy
        if name == world.SETTINGS and not path.exists() and not archived.exists():
            continue
        world.require(filecmp.cmp(path, archived, shallow=False),
                      f"The saved {name} differs from its snapshot.")


def recover(home, root, program, rollback=None):
    source, = home.rglob(world.WORLD)
    snapshot = root / "closed"
    world.transfer("snapshot", source.parent, snapshot)
    sale = read_market(snapshot / world.FILES[world.WORLD])
    replay(home, source, snapshot, root / "recovered", program, sale)
    if rollback is not None:
        # Never pass the candidate's upgraded files to the older binary.
        # Keep both homes intact throughout the comparison.
        replay(home, source, snapshot, root / "rollback", rollback, sale)
        print("Rollback passed. Both travellers reopened the pre-upgrade snapshot.")
    print("Market recovery passed. Both travellers, delivery, balances and postings preserved.")


def replay(home, source, snapshot, target, program, sale):
    restored = target / source.relative_to(home)
    restored.parent.parent.mkdir(mode=0o700, parents=True)
    world.transfer("restore", snapshot, restored.parent)
    check_profile(source.parent, snapshot)
    check_profile(restored.parent, snapshot)
    sale.check_return(read_market(restored))
    print("Closed market restored. One completed sale and no outstanding listings.", flush=True)
    for traveller in sale.travellers:
        keys = ("name", "id", "x", "z", "coins", "berries", "seeds")
        args = ["market_return", *(f"{k}={getattr(traveller, k)}" for k in keys),
                f"whole={int(sale.whole)}"]
        starta(program, target, args, ("MARKET RETURN DONE: 6 of 6 checks",))
        world.require(list(target.rglob(world.WORLD)) == [restored],
                      "Unexpected extra world on return.")
        world.require(filecmp.cmp(restored.with_name(world.PLAYER),
                                   snapshot / world.FILES[world.PLAYER], shallow=False),
                      "Local player identity changed on return.")
        sale.check_return(read_market(restored))
        check_profile(source.parent, snapshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="Local archive with the 27-check Leth route.")
    parser.add_argument("new", type=Path, help="Local archive with the market return pilot.")
    parser.add_argument("--rollback", action="store_true",
                        help="Also test an independent restore with the old client. Both builds need the return pilot.")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.error("This test requires macOS.")
    with tempfile.TemporaryDirectory(prefix="veyr-market-") as temp:
        root = Path(temp).resolve()
        for role, archive in (("Sale", args.old), ("Return", args.new)):
            print(role, "SHA256", hashlib.sha256(archive.read_bytes()).hexdigest(), flush=True)
        old = packa(args.old, root / "old")
        new = packa(args.new, root / "new")
        first = root / "first"
        first.mkdir(mode=0o700)
        world.require(kor(old, first, "leth"), "The original Leth journey failed.")
        recover(first / "leth", root, new, old if args.rollback else None)


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Market recovery failed. {exc}")
