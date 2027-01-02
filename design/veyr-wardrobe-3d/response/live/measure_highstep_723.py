"""Measure 723's actual Godot CPU-skinned high-step task.

Axial boot/cuff overlap and nearest-vertex distances are supplemental metrics;
they do not prove watertight clothing or continuous signed surface clearance.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin

source, output = map(Path, sys.argv[1:])
data = json.loads(source.read_text())
assert data["id"] == "723"
ids = {bone["index"]: i for i, bone in enumerate(data["bones"])}
names = {bone["name"]: i for i, bone in enumerate(data["bones"])}
selected = [i for i, row in enumerate(data["samples"])
            if row[0] == "action_723_highstep"]
transforms = np.fromfile(source.with_suffix(".f32"), dtype="<f4").reshape(
    len(data["samples"]) * 2, len(ids), 3, 4)
transforms = transforms[np.ravel([[i * 2, i * 2 + 1] for i in selected])]
parts = {
    name: worldskin(data["meshes"][name], ids, transforms)[0]
    for name in (
        "Left boot turnup", "Right boot turnup", "Left paddock boot",
        "Right paddock boot", "Left tucked trouser",
        "Gathered blue trousers", "White-tipped brush",
        "Overlapping wool coat", "Red hat band and knot", "Soft olive hat",
    )
}
coverage = {}
for side, suffix, trouser in (
    ("Left", "L", "Left tucked trouser"),
    ("Right", "R", "Gathered blue trousers"),
):
    foot = transforms[:, names[f"foot.{suffix}"], :, 3]
    shin = transforms[:, names[f"shin.{suffix}"], :, 3]
    axis = shin - foot
    axis /= np.linalg.norm(axis, axis=1)[:, None]
    project = lambda name: np.sum(
        (parts[name] - foot[:, None, :]) * axis[:, None, :], axis=2)
    values = (project(f"{side} boot turnup").max(1) -
              project(trouser).min(1)).reshape(-1, 2) * 1000
    assert (values > 0).all()
    coverage[side] = {
        "minimum_authored_mm": float(values[:, 0].min()),
        "minimum_live_mm": float(values[:, 1].min()),
        "maximum_live_mm": float(values[:, 1].max()),
        "samples_mm": values.tolist(),
    }

clearance = {}
for a, b in (
    ("White-tipped brush", "Left paddock boot"),
    ("White-tipped brush", "Right paddock boot"),
    ("White-tipped brush", "Overlapping wool coat"),
    ("Red hat band and knot", "Soft olive hat"),
):
    values = np.array([
        cKDTree(y).query(x)[0].min() * 1000
        for x, y in zip(parts[a], parts[b])
    ]).reshape(-1, 2)
    clearance[f"{a} / {b}"] = {
        "minimum_authored_mm": float(values[:, 0].min()),
        "minimum_live_mm": float(values[:, 1].min()),
        "samples_mm": values.tolist(),
    }

result = {
    "id": "723",
    "source_sha256": data["sha"],
    "scenario": data["scenario"],
    "action": "action_723_highstep",
    "poses": len(selected),
    "scope": "Projected axial overlap and nearest-vertex distances; not signed or continuous collision.",
    "boot_trouser_overlap": coverage,
    "clearances": clearance,
}
output.write_text(json.dumps(result, indent=2) + "\n")
print({k: v["minimum_live_mm"] for k, v in coverage.items()})
print({k: v["minimum_live_mm"] for k, v in clearance.items()})
