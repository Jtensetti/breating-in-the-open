"""Measure 843's squat-and-skim action from paired Godot CPU-skinned geometry.

The named Rear opening, Water tail, sleeves and paws are actual exported
sections. Vertex gaps are discrete 60 Hz geometric proxies: they do not prove
continuous collision, fabric pressure, water contact or a thrown stone.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "04471867216d20547b91bd53f4d455bd90f209495b63fe2173f3d4aff48ba91d"


def nearest_series(a, b):
    return np.asarray([
        cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)
    ])


def frame_value(values, samples, action, fn):
    i = int(fn(values))
    return {"value_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "843" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray([
        i for i, row in enumerate(data["samples"]) if row[0] == "action_843_skim"
    ])
    assert len(action) == 129
    authored = action * 2
    live = authored + 1
    names = (
        "Water tail", "Rear opening", "Left jacket skirts",
        "Right jacket skirts", "Left sleeve", "Right sleeve",
        "Left paw", "Right paw", "Cheeks and crown",
    )
    meshes = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}

    head_y = meshes["Cheeks and crown"][authored, :, 1].mean(1) * 1000.0
    deepest = int(np.argmin(head_y))
    standing = int(np.argmax(head_y))
    result = {
        "id": "843",
        "source_sha256": data["sha"],
        "clip": "action_843_skim",
        "frames": int(len(action)),
        "sample_rate_hz": 60,
        "squat": {
            "deepest_frame": int(data["samples"][action[deepest]][1]),
            "highest_frame": int(data["samples"][action[standing]][1]),
            "head_centroid_vertical_excursion_mm": float(head_y.max() - head_y.min()),
        },
        "tail_notch": {},
        "cuff_to_paw": {},
    }
    for obstacle in ("Rear opening", "Left jacket skirts", "Right jacket skirts"):
        authored_gap = nearest_series(meshes["Water tail"][authored], meshes[obstacle][authored])
        live_gap = nearest_series(meshes["Water tail"][live], meshes[obstacle][live])
        result["tail_notch"][obstacle] = {
            "authored_minimum": frame_value(authored_gap, data["samples"], action, np.argmin),
            "live_minimum": frame_value(live_gap, data["samples"], action, np.argmin),
            "maximum_authored_to_live_gap_change_mm": float(np.abs(live_gap - authored_gap).max()),
        }
    for side in ("Left", "Right"):
        authored_gap = nearest_series(meshes[f"{side} sleeve"][authored], meshes[f"{side} paw"][authored])
        live_gap = nearest_series(meshes[f"{side} sleeve"][live], meshes[f"{side} paw"][live])
        result["cuff_to_paw"][side.lower()] = {
            "authored_minimum": frame_value(authored_gap, data["samples"], action, np.argmin),
            "live_minimum": frame_value(live_gap, data["samples"], action, np.argmin),
            "maximum_authored_to_live_gap_change_mm": float(np.abs(live_gap - authored_gap).max()),
        }
    assert result["squat"]["head_centroid_vertical_excursion_mm"] > 20.0
    assert all(v["live_minimum"]["value_mm"] > 0.0 for v in result["cuff_to_paw"].values())
    result["limits"] = [
        "The GLB contains no stone or water geometry; stone release, water contact and splash are not tested.",
        "Rear opening and sleeve names identify exported sections, but no semantic cuff or notch rim vertex tags are present.",
        "Nearest-vertex gaps at 60 Hz do not establish continuous triangle separation; the separate full-pair BVH audit checks sampled intersections.",
        "The child rig, proportions, clothing cut and source GLB remain unchanged in this isolated response trial.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
