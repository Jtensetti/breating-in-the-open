#!/usr/bin/env python3
"""List what the character models can move in the face.

    python3 tools/residents/controls.py <design/veyr-wardrobe-3d>

Reads the joint names, blend shapes and clip names of every rigged GLB, and the
size of every distance mesh. Nothing is changed.
"""
import json, pathlib, struct, sys

CLIPS = {"idle-loop", "walk-loop", "turn"}


def read(path):
    with open(path, "rb") as f:
        f.seek(12)
        size, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(size))


def triangles(doc):
    return sum(doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"])


root = pathlib.Path(sys.argv[1])
files = sorted((root / "rigged").glob("*.glb"))
eyes, jaws, shapes, short, heavy = [], [], [], [], []
for path in files:
    doc = read(path)
    names = [doc["nodes"][j].get("name", "").lower() for s in doc.get("skins", []) for j in s["joints"]]
    if any("eye" in n for n in names): eyes.append(path.stem)
    if any("jaw" in n for n in names): jaws.append(path.stem)
    if any("targets" in p for m in doc["meshes"] for p in m["primitives"]): shapes.append(path.stem)
    clips = {a.get("name", "") for a in doc.get("animations", [])}
    if not CLIPS <= clips or not any(c.startswith("action") for c in clips): short.append(path.stem)
    for tier, most in (("40m", 5000), ("120m", 900)):
        n = triangles(read(root / "lod" / tier / path.name))
        if n > most: heavy.append(f"{path.stem} {tier} {n}")
print(f"{len(files)} rigged models")
print(f"eye joints: {len(eyes)} {' '.join(eyes)}")
print(f"jaw joints: {len(jaws)} {' '.join(jaws)}")
print(f"blend shapes: {len(shapes)} {' '.join(shapes)}")
print(f"without idle, walk, turn or action: {len(short)} {' '.join(short)}")
print(f"over the triangle budget at 40 or 120 m: {len(heavy)}", *heavy[:12], sep="\n  ")
