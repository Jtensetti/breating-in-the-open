#!/usr/bin/env python3
"""Play one world for a long time and say whether anything creeps.

Runs the existing bot load test, then samples memory, tick time and creature
counts while it plays. Afterwards the same world is started again and every
bot has to find its bag and its place. Exit 1 if anything failed.

    python3 tools/soak.py target/release/server --seconds 2940
"""
import argparse, json, os, re, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
from statistics import mean


def quarter(rows, n):
    """Mean of one quarter of a run. The first holds the warm-up."""
    q = len(rows) // 4
    return mean(rows[n * q:(n + 1) * q])


def creep(rows, allowed):
    """How much the last quarter exceeds the second, and whether that passes."""
    a, b = quarter(rows, 1), quarter(rows, 3)
    return a, b, b <= a * allowed


def memory_mb(pid, rss):
    """Memory in MB. macOS compresses what rests, which resident size leaves out and a leak would hide in."""
    if sys.platform != "darwin":
        return int(rss) / 1024
    out = subprocess.run(["/usr/bin/footprint", "-f", "bytes", pid], capture_output=True, text=True).stdout
    found = re.search(r"Footprint: (\d+) B", out)
    return int(found[1]) / 2**20 if found else None


def processes(pid):
    """Memory in MB for the coordinator and each world process."""
    out = subprocess.run(["ps", "-axo", "pid=,ppid=,rss=,args="], capture_output=True, text=True).stdout
    mine = [l.split(None, 3) for l in out.splitlines()]
    return {("coordinator" if " hjarta --port" in a else "world " + a.split()[-1]): mb
            for child, parent, rss, a in mine if int(parent) == pid and " skara " not in a and (mb := memory_mb(child, rss))}


def saved(path):
    db = sqlite3.connect(path)
    return {name: json.loads(j)["pos"] for _, name, _, j in db.execute("SELECT * FROM kar")}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("server", type=Path)
    p.add_argument("--seconds", type=int, default=2940, help="a game day is 1440")
    p.add_argument("--bots", type=int, default=80)
    p.add_argument("--port", type=int, default=24100)
    a = p.parse_args()
    server = str(a.server.resolve())
    bad = []

    def check(ok, text):
        print(("  ok    " if ok else "  FAIL  ") + text, flush=True)
        if not ok:
            bad.append(text)

    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "TMPDIR": tmp, "HOME": tmp}
        fight = a.bots // 3
        run = subprocess.Popen([server, "robot", "last", "--antal", str(a.bots), "--strid", str(fight), "--noder", "2",
                                "--tid", str(a.seconds), "--port", str(a.port)], env=env, stdout=subprocess.PIPE, text=True)
        memory = {}
        while run.poll() is None:
            for who, mb in processes(run.pid).items():
                memory.setdefault(who, []).append(mb)
            time.sleep(min(10, a.seconds / 40))
        out = run.stdout.read()
        print(out)
        world = next(Path(tmp).glob("bio-prov-*.varld"))
        rows = {}
        for line in Path(f"{world}.matt").read_text().splitlines():
            n, *v = line.split()
            rows.setdefault(n, []).append([float(x) for x in v])
        print(f"SOAK {a.seconds} s, {a.seconds / 1440:.1f} game days, {a.bots} bots")
        for who, mb in sorted(memory.items()):
            x, y, ok = creep(mb, 1.15)
            check(ok, f"memory {who}: {x:.0f} to {y:.0f} MB, peak {max(mb):.0f}")
        for n, v in rows.items():
            x, y, ok = creep([r[0] for r in v], 1.25)
            check(ok or y < 5, f"tick, world process {n}: {x:.2f} to {y:.2f} ms, slowest {max(r[1] for r in v[10:]):.0f} ms")
            lost = v[-1][2] - v[10][2]
            check(lost <= len(v) * 30 / 1000, f"ticks lost, world process {n}: {lost:.0f} of {len(v) * 30}")
        both = [sum(r) for r in zip(*([r[4] for r in v] for v in rows.values()))]
        x, y, ok = creep(both, 1.25)
        check(ok and y > x * 0.75, f"creatures and travellers awake: {x:.0f} to {y:.0f}, most {max(both):.0f}")
        bags = re.search(r"väskor: (\d+) .*?, (\d+) ser", out)
        check(bool(bags) and int(bags[1]) >= a.bots * 0.97 and bags[2] == "0", f"bags match the ledger: {bags and bags[1]} of {a.bots}")
        check("revision: Ok" in out, "the ledger balances after the run")
        here = re.search(r"robotar inne (\d+) av", out)
        check(bool(here) and int(here[1]) >= a.bots * 0.97, f"fewest bots online at any second: {here and here[1]} of {a.bots}")

        # The same world again, without the processes that wrote it.
        before = saved(world)
        again = subprocess.Popen([server, "world", "--file", str(world), "--port", str(a.port + 50), "--no-import"],
                                 env=env, stdout=subprocess.PIPE, text=True)
        try:
            while "READY" not in (line := again.stdout.readline()):
                if not line:
                    raise SystemExit("the world did not start again")
            bots = subprocess.run([server, "robot", "skara", "--fran", "0", "--till", str(a.bots), "--strid", str(a.bots), "--tid", "6",
                                   "--port", str(a.port + 50)], env=env, capture_output=True, text=True, timeout=90).stdout
        finally:
            again.terminate()
            again.wait(20)
        after = saved(world)
        seen = bots.count("\nI ") + bots.startswith("I ")
        moved = {n: sum((p - q) ** 2 for p, q in zip(before[n], after[n])) ** 0.5 for n in before}
        check(seen == a.bots, f"after a restart {seen} of {a.bots} bots are back with a bag")
        # Nine seconds on foot, or carried by a fall, covers well under 200 m.
        check(max(moved.values()) < 200, f"farthest anyone was from where the world was left: {max(moved.values()):.0f} m")
        audit = subprocess.run([server, "audit", "--file", str(world)], capture_output=True, text=True)
        check(audit.returncode == 0, audit.stdout.strip())
    print("SOAK PASSED" if not bad else f"SOAK FAILED: {len(bad)}")
    return bool(bad)


if __name__ == "__main__":
    # The judge itself: a flat run passes and a leak of a third does not.
    assert creep([10] * 8, 1.15)[2] and not creep([9, 9, 9, 9, 11, 11, 12, 12], 1.15)[2]
    sys.exit(main())
