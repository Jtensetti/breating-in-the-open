"""Offline selected-pair triangle overlap checks on Godot CPU-skinned poses.

Run with Blender's Python: blender -b --python-exit-code 1 -P audit_live_111.py
-- /path/to/capture /path/to/result.json . No source assets are changed.
"""
import json
import struct
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

PARTS = ["Silver braid", "Top flap", "Canvas pack", "Harness Y",
         "Left long ear", "Right long ear"]
PAIRS = [("Silver braid", p) for p in PARTS[1:]]

def main():
    directory, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    manifest = json.loads((directory / "manifest.json").read_text())
    records = manifest["pose_records"]
    if not records or set(manifest["parts"]) != set(PARTS):
        raise ValueError("Incomplete pose manifest")
    sizes = [manifest["parts"][p]["vertices"] for p in PARTS]
    faces = {p: list(zip(*[iter(manifest["parts"][p]["triangles"])] * 3)) for p in PARTS}
    for p, count in zip(PARTS, sizes):
        if not faces[p] or max(max(f) for f in faces[p]) >= count or min(min(f) for f in faces[p]) < 0:
            raise ValueError(f"Bad mesh indices: {p}")
    expected_bytes = sum(sizes) * 12 * len(records)
    file = directory / "poses.f32"
    if file.stat().st_size != expected_bytes:
        raise ValueError("Capture byte count differs from manifest")
    overlaps = []
    summary = {}
    seen = set()
    with file.open("rb") as source:
        for record in records:
            key = record["clip"], record["wind"], record["frame"]
            if key in seen:
                raise ValueError(f"Duplicate pose {key}")
            seen.add(key)
            trees = {}
            for p, count in zip(PARTS, sizes):
                raw = source.read(count * 12)
                vertices = list(struct.iter_unpack("<fff", raw))
                trees[p] = BVHTree.FromPolygons(vertices, faces[p], all_triangles=True)
            label = record["wind"]
            s = summary.setdefault(label, {"poses": 0, "collision_poses": 0, "pair_hits": {}, "max_joint_deg": 0.0})
            s["poses"] += 1
            s["max_joint_deg"] = max(s["max_joint_deg"], record["head_joint_offset_deg"])
            found = False
            for a, b in PAIRS:
                hit = trees[a].overlap(trees[b])
                if hit:
                    found = True
                    name = f"{a} / {b}"
                    s["pair_hits"][name] = s["pair_hits"].get(name, 0) + 1
                    overlaps.append(dict(record, pair=name, triangle_pairs=len(hit)))
            if found:
                s["collision_poses"] += 1
    wind_counts = {k: v["poses"] for k, v in summary.items()}
    if len(wind_counts) != 6 or len(set(wind_counts.values())) != 1:
        raise ValueError("Incomplete wind/clip coverage")
    result = {k: manifest[k] for k in ("id", "glb_sha256", "angle_limit_degrees", "sample_hz", "wind_mps")}
    result.update({"pairs": PAIRS, "poses": len(records), "summary": summary,
                   "overlaps": overlaps, "scope": "Sampled triangle overlaps on named pairs only; no continuous collision, render or gameplay certification."})
    output.write_text(json.dumps(result, indent=2) + "\n")
    print("LIVE_MESH", json.dumps({"poses":len(records), "summary":summary, "overlap_records":len(overlaps)}))
    if overlaps:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
