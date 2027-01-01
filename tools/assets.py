#!/usr/bin/env python3
"""Manifest of the baked files the client ships: spel/assets.json.

  assets.py          write the manifest
  assets.py --check  exit 1 when a file, its source or its place of use has changed
"""
import hashlib, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "spel/assets.json"
# First match wins. The text says how to make the file again.
SOURCES = [
    ("spel/residents/", "tools/residents/bake.gd from design/veyr-wardrobe-3d at dd2e19a1 on design/veyr-kit-1.5.1"),
    ("spel/bilder/paint.png", "tools/paint/make_textures.gd"),
    ("spel/bilder/clouds.png", "tools/paint/make_textures.gd"),
    ("spel/bilder/leaves.png", "tools/paint/make_textures.gd"),
    ("spel/bilder/", "illustration made for the game, see CREDITS.md"),
    ("spel/verkstad/Signal.glb", "design/verkstad/Signal.sculta"),
    ("spel/verkstad/", "design/veyr-kit/props/build.py"),
    ("spel/typsnitt/", "font under licenses/, see CREDITS.md"),
    ("spel/ikon.svg", "drawn by hand for the game"),
]
KINDS = {".res", ".glb", ".png", ".webp", ".ttf", ".otf", ".svg"}


def manifest():
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "spel"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    files = sorted(f for f in listed if pathlib.Path(f).suffix in KINDS)
    code = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for top, pattern in (("spel", "*.gd"), ("spel", "*.tscn"), ("spel", "project.godot"), ("klient/src", "*.rs"))
            for p in (ROOT / top).rglob(pattern) if "/prov/" not in p.as_posix() and "/.godot/" not in p.as_posix()}
    rows = []
    for f in files:
        source = next((s for prefix, s in SOURCES if f.startswith(prefix)), None)
        if source is None:
            sys.exit(f"{f} has no source in {pathlib.Path(__file__).name}")
        name = pathlib.Path(f)
        # Files in a numbered family are loaded by folder.
        family = name.stem.rstrip("0123456789")
        users = sorted(c for c, text in code.items() if name.name in text) or sorted(
            c for c, text in code.items() if f"res://{name.parent.name}/" in text or family and family + "%d" in text)
        data = (ROOT / f).read_bytes()
        rows.append({"path": f, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "source": source, "used_by": users})
    return rows


if __name__ == "__main__":
    text = "[\n" + ",\n".join(json.dumps(r) for r in manifest()) + "\n]\n"
    if "--check" in sys.argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("spel/assets.json is out of date: run python3 tools/assets.py")
        print(f"assets: {text.count(chr(10)) - 2} files match spel/assets.json")
    else:
        OUT.write_text(text, encoding="utf-8")
