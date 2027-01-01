#!/usr/bin/env python3
"""Follow docs/SERVER.md as a host would: start a public world, let bots play, back it up while
they play, lose the power, audit, and open the backup as a new world with the same bots.
With --old the world is made by an earlier release, patched to the new one and rolled back.

  host_rehearsal.py <path to the server binary> [--old <earlier binary>] [--port 9300]
"""
import argparse, pathlib, shutil, sqlite3, subprocess, tempfile, time

p = argparse.ArgumentParser()
p.add_argument("server")
p.add_argument("--old")
p.add_argument("--port", type=int, default=9300)
a = p.parse_args()
server = str(pathlib.Path(a.server).resolve())
old = str(pathlib.Path(a.old or a.server).resolve())
faults = 0


def check(name, ok):
    global faults
    faults += not ok
    print(("  ok    " if ok else "  FAIL  ") + name, flush=True)


def bots(server, port, seconds=12):
    out = subprocess.run([server, "robot", "skara", "--till", "20", "--strid", "0", "--tid", str(seconds), "--port", str(port)],
                         capture_output=True, text=True, cwd=home, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr[-200:]


def audit(server, file):
    out = subprocess.run([server, "audit", "--file", str(file)], capture_output=True, text=True, cwd=home)
    return out.returncode == 0 and "Ledger balanced" in out.stdout, (out.stdout + out.stderr).strip()


def characters(file):
    with sqlite3.connect(file) as db:
        tables = [t for (t,) in db.execute("select name from sqlite_master where type='table'")]
        return {t: db.execute(f'select count(*) from "{t}"').fetchone()[0] for t in tables}


with tempfile.TemporaryDirectory() as home:
    home = pathlib.Path(home)
    world, copy = home / "shared.varld", home / "backup.varld"
    start = lambda server, file, port: subprocess.Popen([server, "world", "--public", "127.0.0.1", "--nodes", "2", "--file", str(file), "--port", str(port)],
                                                cwd=home, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    host = start(old, world, a.port)
    try:
        time.sleep(3)
        check("a public world with two processes starts", host.poll() is None)
        print("        " + bots(old, a.port)[:180])
        playing = subprocess.Popen([old, "robot", "skara", "--till", "20", "--strid", "0", "--tid", "12", "--port", str(a.port)],
                                   cwd=home, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(5)
        made = subprocess.run(["sqlite3", str(world), f".backup {copy}"], capture_output=True, text=True)
        check("the backup command works while people play", made.returncode == 0 and copy.stat().st_size > 0)
    finally:
        host.kill()   # the power goes, nothing is saved on the way out
        host.wait()
    playing.wait(60)
    time.sleep(3)   # the two processes notice and leave their ports
    for name, file in (("the world after the power cut", world), ("the backup", copy)):
        ok, text = audit(old, file)
        check(f"{name}: {text[:90]}", ok)
    before = characters(copy)
    patched, back = home / "patched.varld", home / "rolled-back.varld"
    shutil.copy(copy, patched)
    shutil.copy(copy, back)
    for name, binary, file, port in (("the backup, on the new release", server, patched, a.port + 50),
                                     ("rolled back to the earlier release", old, back, a.port + 100)):
        host = start(binary, file, port)
        try:
            time.sleep(3)
            check(f"{name}: opens as a world of its own", host.poll() is None)
            print("        " + bots(binary, port)[:180])
        finally:
            host.terminate()
            host.wait(20)
        after = characters(file)
        lost = [t for t in before if after.get(t, 0) < before[t]]
        check(f"{name}: no character, item or booking was lost {lost or ''}", not lost and before["kar"] == 20)
        ok, text = audit(binary, file)
        check(f"{name}: {text[:90]}", ok)
    print("        rows before and after", {t: (before[t], after[t]) for t in before if before[t]})
print("HOST REHEARSAL " + ("PASSED" if not faults else "FAILED"))
raise SystemExit(bool(faults))
