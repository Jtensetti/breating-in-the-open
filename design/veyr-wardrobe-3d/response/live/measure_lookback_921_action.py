"""Measure ID 921's authored/live look-back motion from captured geometry.

All values are discrete 60 Hz Blender/Python measurements of the Godot CPU-
skinned capture. The source has two meshes named as suede thigh and saddle
patches, but no saddle mesh; they are riding-patch proxies only.
"""
from pathlib import Path
import json, math, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "f7e6b6f192c9fa55211feeefa6a4af2e0973f4136c0f381e70e363d1fdda0a9e"
CLIP = "action_921_lookback"


def nearest_series(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def point(values, samples, action, fn):
    i = int(fn(values))
    return {"value_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def projected_angle(a, b):
    a = a.copy(); b = b.copy()
    a[1] = 0.0; b[1] = 0.0
    na = np.linalg.norm(a); nb = np.linalg.norm(b)
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return math.degrees(math.acos(float(np.clip(np.dot(a, b) / (na * nb), -1.0, 1.0))))


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "921" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    by_name = {b["name"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(data["samples"]) * 2, len(ids), 3, 4)
    action = np.asarray([i for i, row in enumerate(data["samples"]) if row[0] == CLIP])
    assert len(action) == 129 and "head" in by_name and "chest" in by_name
    authored = action * 2
    live = authored + 1
    names = [
        "Gathered side knot and tails", "Left shoulder plait", "Rear plait and woven tendril",
        "Right shoulder plait", "Left living antler", "Right living antler", "Left seasonal leaves",
        "Right seasonal leaves", "Green shoots and buds", "Left suede thigh and saddle patch",
        "Right suede thigh and saddle patch",
    ]
    geo = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}

    look = np.asarray([
        projected_angle(tf[f, by_name["head"], :3, 2], tf[f, by_name["chest"], :3, 2])
        for f in authored
    ])
    peak = int(np.argmax(look))
    result = {
        "id": "921", "source_sha256": data["sha"], "clip": CLIP,
        "frames": int(len(action)), "sample_rate_hz": 60,
        "look_back": {
            "maximum_head_to_chest_horizontal_angle_deg": float(look[peak]),
            "frame": int(data["samples"][action[peak]][1]),
            "angle_range_deg": float(look.max() - look.min()),
        },
        "plait_to_living_branch_system": {}, "side_knot_to_riding_patch": {},
    }
    plaits = ["Left shoulder plait", "Rear plait and woven tendril", "Right shoulder plait"]
    obstacles = ["Left living antler", "Right living antler", "Left seasonal leaves", "Right seasonal leaves", "Green shoots and buds"]
    for plait in plaits:
        result["plait_to_living_branch_system"][plait] = {}
        for obstacle in obstacles:
            ag = nearest_series(geo[plait][authored], geo[obstacle][authored])
            lg = nearest_series(geo[plait][live], geo[obstacle][live])
            result["plait_to_living_branch_system"][plait][obstacle] = {
                "authored_minimum": point(ag, data["samples"], action, np.argmin),
                "live_minimum": point(lg, data["samples"], action, np.argmin),
                "maximum_authored_to_live_gap_change_mm": float(np.abs(lg - ag).max()),
            }
    knot = geo["Gathered side knot and tails"]
    for patch in ("Left suede thigh and saddle patch", "Right suede thigh and saddle patch"):
        ag = nearest_series(knot[authored], geo[patch][authored])
        lg = nearest_series(knot[live], geo[patch][live])
        result["side_knot_to_riding_patch"][patch] = {
            "authored_minimum": point(ag, data["samples"], action, np.argmin),
            "live_minimum": point(lg, data["samples"], action, np.argmin),
            "maximum_authored_to_live_gap_change_mm": float(np.abs(lg - ag).max()),
        }
    result["limits"] = [
        "No saddle mesh exists in the GLB. The two named suede thigh and saddle patch meshes are clothing/riding-patch proxies; saddle clearance is not claimed.",
        "Nearest-vertex gaps at 60 Hz are action diagnostics, not continuous collision proof. The separate full named-mesh BVH audit checks sampled triangle intersections.",
        "Living antlers and seasonal leaves remain authored together. Only the three plaits and side knot receive additive response.",
        "The trial does not change the GLB, materials, portrait, source script or client.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "look_back": result["look_back"],
        "minimum_live_plait_branch_mm": min(v["live_minimum"]["value_mm"] for p in result["plait_to_living_branch_system"].values() for v in p.values()),
        "minimum_live_knot_patch_mm": min(v["live_minimum"]["value_mm"] for v in result["side_knot_to_riding_patch"].values()),
    }, indent=2))


if __name__ == "__main__":
    main()
