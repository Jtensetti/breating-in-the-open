"""Measure plate 822's slow head-turn/collar action from an accepted Godot capture.

This is a discrete 60 Hz geometry proxy.  It measures actual CPU-skinned
vertices and imported bone transforms; it is not cloth pressure simulation.
"""
from pathlib import Path
import json, math, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :])
    data = json.loads(src.read_text())
    assert data["id"] == "822"
    assert data["sha"] == "155dd28929477c4fdf963f151eb423964ea0153a969bf222ea674185a40f3a6e"
    samples = data["samples"]
    action_indices = [i for i, row in enumerate(samples) if row[0] == "action_822_watch"]
    assert len(action_indices) == 129 and action_indices == list(range(129))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    names = {row["name"]: i for i, row in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(samples) * 2, len(ids), 3, 4
    )
    action_tf = transforms[: 2 * len(action_indices)]
    meshes = {}
    for name in [
        "Rolled fleece collar",
        "Muzzle and lips",
        "Left round ear",
        "Right round ear",
        "Cap cord and tassel",
    ]:
        meshes[name] = worldskin(data["meshes"][name], ids, action_tf)[0]

    head_basis = action_tf[::2, names["head"], :, :3]
    forward = head_basis[:, :, 2]
    yaw = np.degrees(np.unwrap(np.arctan2(forward[:, 0], forward[:, 2])))
    yaw_range = float(yaw.max() - yaw.min())

    states = {}
    for offset, label in [(0, "authored"), (1, "live")]:
        collar = meshes["Rolled fleece collar"][offset::2]
        muzzle = meshes["Muzzle and lips"][offset::2]
        tassel = meshes["Cap cord and tassel"][offset::2]
        extent_y = collar.max(axis=1)[:, 1] - collar.min(axis=1)[:, 1]
        collapse_frame = int(extent_y.argmin())
        ear_clearance = {}
        for ear in ["Left round ear", "Right round ear"]:
            ear_xyz = meshes[ear][offset::2]
            distance = [
                float(cKDTree(collar[i]).query(ear_xyz[i])[0].min())
                for i in range(len(action_indices))
            ]
            ear_clearance[ear] = min(distance) * 1000.0
        states[label] = {
            "collar_vertical_extent_min_mm": float(extent_y.min() * 1000.0),
            "collar_vertical_extent_max_mm": float(extent_y.max() * 1000.0),
            "collar_vertical_extent_change_mm": float(np.ptp(extent_y) * 1000.0),
            "minimum_extent_frame": collapse_frame,
            "minimum_muzzle_above_collar_mm": float(
                np.min(muzzle.max(axis=1)[:, 1] - collar.max(axis=1)[:, 1]) * 1000.0
            ),
            "minimum_tassel_bottom_above_collar_mm": float(
                np.min(tassel.min(axis=1)[:, 1] - collar.max(axis=1)[:, 1]) * 1000.0
            ),
            "minimum_ear_to_collar_vertex_clearance_mm": ear_clearance,
        }

    accepted = (
        yaw_range > 80.0
        and states["authored"]["collar_vertical_extent_change_mm"] > 15.0
        and states["live"]["minimum_muzzle_above_collar_mm"] > 90.0
        and states["live"]["minimum_tassel_bottom_above_collar_mm"] > 50.0
        and min(states["live"]["minimum_ear_to_collar_vertex_clearance_mm"].values()) > 100.0
    )
    report = {
        "id": "822",
        "source_sha256": data["sha"],
        "clip": "action_822_watch",
        "samples": len(action_indices),
        "head_yaw_range_degrees": yaw_range,
        "states": states,
        "accepted": accepted,
        "limits": [
            "Discrete 60 Hz CPU-skinning measurement.",
            "Collar compression is represented by vertical mesh-extent change, not pressure or a cloth solve.",
            "Vertex clearance does not replace the full named-pair triangle-BVH audit.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    if not accepted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
