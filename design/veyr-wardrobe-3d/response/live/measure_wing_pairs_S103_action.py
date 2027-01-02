"""Measure S103's two exported wing pairs and harness clearance at 60 Hz."""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

from audit_hair_stress import worldskin


def main():
    src, dst = map(Path, sys.argv[1:])
    data = json.loads(src.read_text())
    assert data["id"] == "S103"
    samples = data["samples"]
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    names = {b["name"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(samples) * 2, len(ids), 3, 4
    )
    action_rows = [i for i, row in enumerate(samples) if row[0] == "action_S103_check_harness"]
    assert len(action_rows) == 129 and [samples[i][1] for i in action_rows] == list(range(129))
    authored_frames = np.asarray(action_rows) * 2
    live_frames = authored_frames + 1
    wing_names = ["Left long wing", "Right long wing", "Left lesser wing", "Right lesser wing"]
    obstacles = ["Flight webbing", "Cold light", "Wing sockets"]
    geo = {
        name: worldskin(data["meshes"][name], ids, tf)[0]
        for name in wing_names + obstacles
    }

    tips = {}
    for side in ("L", "R"):
        fore = tf[authored_frames, names[f"fore_tip.{side}"], :, 3]
        hind = tf[authored_frames, names[f"hind_tip.{side}"], :, 3]
        separation = np.linalg.norm(fore - hind, axis=1) * 1000
        tips[side] = {
            "fore_tip_travel_mm": float(np.linalg.norm(fore - fore[0], axis=1).max() * 1000),
            "hind_tip_travel_mm": float(np.linalg.norm(hind - hind[0], axis=1).max() * 1000),
            "fore_hind_tip_separation_min_mm": float(separation.min()),
            "fore_hind_tip_separation_max_mm": float(separation.max()),
            "separation_range_mm": float(separation.max() - separation.min()),
        }

    clearances = {}
    for wing in wing_names:
        clearances[wing] = {}
        for obstacle in obstacles:
            best = (float("inf"), -1)
            for frame in range(len(action_rows)):
                a = geo[wing][live_frames[frame]]
                b = geo[obstacle][live_frames[frame]]
                value = float(cKDTree(b).query(a, k=1)[0].min() * 1000)
                if value < best[0]:
                    best = (value, frame)
            clearances[wing][obstacle] = {"minimum_vertex_gap_mm": best[0], "frame": best[1]}

    movement = {}
    for wing in wing_names:
        delta = np.linalg.norm(geo[wing][authored_frames] - geo[wing][live_frames], axis=2) * 1000
        movement[wing] = {
            "maximum_live_displacement_mm": float(delta.max()),
            "moving_action_frames_over_0_1mm": int((delta.max(axis=1) > 0.1).sum()),
        }

    report = {
        "id": "S103",
        "source_sha256": data["sha"],
        "clip": "action_S103_check_harness",
        "frames": len(action_rows),
        "sample_rate_hz": 60,
        "exported_pairs": {
            "fore_pair": ["fore_root.L -> fore_mid.L -> fore_tip.L", "fore_root.R -> fore_mid.R -> fore_tip.R"],
            "hind_pair": ["hind_root.L -> hind_mid.L -> hind_tip.L", "hind_root.R -> hind_mid.R -> hind_tip.R"],
            "same_side_tip_metrics": tips,
        },
        "wing_live_movement": movement,
        "live_harness_clearance": clearances,
        "accepted": all(v["moving_action_frames_over_0_1mm"] > 0 for v in movement.values()),
        "limits": [
            "Bone-tip travel and nearest-vertex gaps are geometric proxies, not aerodynamic force or continuous collision.",
            "The four named membranes are driven by four distinct exported three-bone chains; this does not add a fifth or sixth visual tip.",
            "The separate full named-pair BVH audit checks sampled triangle intersections at 60 Hz.",
            "No renderer, GPU, hardware-performance, crowd, or global model result is claimed.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
