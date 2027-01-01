#!/usr/bin/env python3
"""The licence texts that must travel with the game, in licenser/.

  licences.py           write Rust.txt from the sources of every library in Cargo.lock
  licences.py --check   exit 1 if a library in Cargo.lock is missing from it

Godot.txt is the engine's own Engine.get_license_text() with its copyright list.
"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "licenser/Rust.txt"


def locked():
    found = re.findall(r'\[\[package\]\]\nname = "(.+?)"\nversion = "(.+?)"\nsource', (ROOT / "Cargo.lock").read_text())
    return [f"{n} {v}" for n, v in found]


def write():
    meta = json.loads(subprocess.run(["cargo", "metadata", "--offline", "--locked", "--format-version", "1"],
                                     cwd=ROOT, check=True, capture_output=True, text=True).stdout)
    texts, bare = {}, []
    for p in sorted(meta["packages"], key=lambda p: p["name"]):
        if not p["source"]:
            continue
        name, folder = f"{p['name']} {p['version']}", pathlib.Path(p["manifest_path"]).parent
        files = sorted(f for f in folder.iterdir() if f.is_file() and re.match(r"(?i)(un)?licen[sc]e|copying|copyright", f.name))
        mit = [f for f in files if "mit" in f.name.lower()]
        if mit and " OR " in p["license"].replace("/", " OR "):
            files = mit   # the library leaves the choice to us
        if not files:
            bare.append(f"{name}: {p['license']}, {', '.join(p['authors']) or 'its contributors'}, {p['repository']}")
        for f in files:
            texts.setdefault(f.read_text(errors="replace").strip(), []).append(name)
    parts = ["Libraries inside the client and the server, with the licence each one is used under.\n"
             "The godot crates are used unmodified under MPL 2.0. Their source: https://github.com/godot-rust/gdext"]
    if bare:
        parts.append("Packages that carry no licence file of their own:\n" + "\n".join(bare))
    parts += [", ".join(sorted(set(names))) + "\n\n" + text for text, names in texts.items()]
    OUT.write_text(("\n\n" + "=" * 80 + "\n\n").join(parts) + "\n")


if sys.argv[1:] != ["--check"]:
    write()
text = OUT.read_text()
missing = [name for name in locked() if name not in text]
print(f"licences: {len(locked())} libraries, {len(missing)} missing {missing or ''}".rstrip())
sys.exit(bool(missing))
