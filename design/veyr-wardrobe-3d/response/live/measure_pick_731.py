"""Measure the 731 pick action in captured Godot CPU-skinned geometry.

The opening metrics are sampled rim vertex distances, not signed surface
clearance or continuous collision. Blender BVH reports cover triangle crossings.
"""
from pathlib import Path
import json
import sys

import numpy as np

from audit_hair_stress import worldskin

SHA = "9c3db448694ba5595d598d9bdd468c4821a70669c2a7ce3416ad02429ec09970"
ACTION = "action_731_pick"
FOLD = "Open cherry fold"


def vertex_groups(mesh, bone_names):
    vertices = []
    dominant = []
    weighted = {}
    offset = 0
    palette = [bone_names.get(index, str(index)) for index in mesh["bones"]]
    for surface in mesh["surfaces"]:
        xyz = np.asarray(surface["vertices"], dtype=np.float32).reshape(-1, 3)
        weights = np.asarray(surface["weight"], dtype=np.float32).reshape(len(xyz), -1)
        joints = np.asarray(surface["joint"], dtype=np.int32).reshape(weights.shape)
        vertices.append(xyz)
        best = np.argmax(weights, axis=1)
        dominant.extend(palette[index] for index in joints[np.arange(len(xyz)), best])
        for palette_index, name in enumerate(palette):
            rows = np.flatnonzero(((joints == palette_index) & (weights > 0)).any(axis=1)) + offset
            if len(rows):
                weighted.setdefault(name, []).extend(rows.tolist())
        offset += len(xyz)
    return np.concatenate(vertices), np.asarray(dominant), {
        key: np.asarray(value, dtype=np.int32) for key, value in weighted.items()
    }


def ranges(indices):
    if not len(indices):
        return []
    output = []
    start = previous = int(indices[0])
    for value in map(int, indices[1:]):
        if value != previous + 1:
            output.append([start, previous])
            start = value
        previous = value
    output.append([start, previous])
    return output


def nearest(left, right):
    return float(np.linalg.norm(left[:, None, :] - right[None, :, :], axis=2).min())


def measure(path):
    data = json.loads(path.read_text())
    assert data["id"] == "731" and data["sha"] == SHA and data["hz"] == 60
    action = [i for i, row in enumerate(data["samples"]) if row[0] == ACTION]
    assert [data["samples"][i][1] for i in action] == list(range(129))
    bone_rows = {bone["index"]: i for i, bone in enumerate(data["bones"])}
    bone_names = {bone["index"]: bone["name"] for bone in data["bones"]}
    named_rows = {bone["name"]: i for i, bone in enumerate(data["bones"])}
    transforms = np.fromfile(path.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]), 2, len(bone_rows), 3, 4)[action]

    rest, dominant, weighted = vertex_groups(data["meshes"][FOLD], bone_names)
    left = np.flatnonzero((dominant == "panel.L") & (rest[:, 1] >= 0.88))
    right = np.flatnonzero((dominant == "panel.R") & (rest[:, 1] >= 0.88))
    load = np.flatnonzero(dominant == "load")
    assert len(left) >= 3 and len(right) >= 3 and len(load) >= 100
    skinned, _ = worldskin(data["meshes"][FOLD], bone_rows,
                           transforms.reshape(-1, len(bone_rows), 3, 4))
    skinned = skinned.reshape(len(action), 2, len(rest), 3)

    head_y = transforms[:, :, named_rows["head"], 1, 3]
    left_hand = transforms[:, :, named_rows["hand.L"], :, 3]
    right_hand = transforms[:, :, named_rows["hand.R"], :, 3]
    reach_margin = np.minimum(left_hand[:, :, 1] - head_y,
                              right_hand[:, :, 1] - head_y)
    authored_reach = reach_margin[:, 0] > 0
    live_reach = reach_margin[:, 1] > 0
    assert np.array_equal(authored_reach, live_reach) and authored_reach.any()

    lateral = (skinned[:, :, left, 0].min(axis=2) -
               skinned[:, :, right, 0].max(axis=2)) * 1000
    rim_nearest = np.asarray([
        [nearest(skinned[frame, version, left], skinned[frame, version, right]) * 1000
         for version in range(2)] for frame in range(len(action))
    ])
    rim_centres = np.linalg.norm(skinned[:, :, left].mean(axis=2) -
                                 skinned[:, :, right].mean(axis=2), axis=2) * 1000
    load_centres = skinned[:, :, load].mean(axis=2)
    load_delta = (load_centres[:, 1] - load_centres[:, 0]) * 1000
    fold_hand_gap = np.asarray([
        [[min(np.linalg.norm(skinned[frame, version] - hand, axis=1).min()
              for hand in (left_hand[frame, version], right_hand[frame, version])) * 1000]
         for version in range(2)] for frame in range(len(action))
    ]).reshape(len(action), 2)

    rigging = {}
    for mesh_name in (FOLD, "Cherry pocket gussets", "Fringed sash knot",
                      "Left apron tie", "Right apron tie",
                      "Striped apron and tail opening", "Marigold hem",
                      "White-tipped tail", "Left tufted ear", "Right tufted ear"):
        _, _, groups = vertex_groups(data["meshes"][mesh_name], bone_names)
        independent = {name: int(len(rows)) for name, rows in groups.items()
                       if name in {"load", "knot", "panel.L", "hem.L", "vent.L",
                                   "panel.R", "hem.R", "vent.R", "brush_00",
                                   "brush_01", "brush_02", "brush_03", "brush_04",
                                   "brush_05", "brush_06", "ear.L", "ear_tip.L",
                                   "ear.R", "ear_tip.R"}}
        rigging[mesh_name] = independent

    reached = np.flatnonzero(authored_reach)
    return {
        "scenario": data["scenario"],
        "action_frames": len(action),
        "both_hands_above_head": {
            "frames": reached.tolist(),
            "ranges": ranges(reached),
            "count": int(len(reached)),
            "minimum_margin_mm": float(reach_margin[authored_reach, 0].min() * 1000),
            "peak_minimum_hand_margin_mm": float(reach_margin[:, 0].max() * 1000),
            "live_equals_authored": True,
        },
        "opening": {
            "selector": "dominant panel.L/panel.R vertices with source-space Y >= 0.88 m",
            "left_rim_vertices": int(len(left)),
            "right_rim_vertices": int(len(right)),
            "minimum_lateral_gap_mm": lateral.min(axis=0).tolist(),
            "minimum_nearest_rim_vertex_mm": rim_nearest.min(axis=0).tolist(),
            "minimum_rim_centroid_span_mm": rim_centres.min(axis=0).tolist(),
            "reach_minimum_lateral_gap_mm": lateral[authored_reach].min(axis=0).tolist(),
            "reach_minimum_nearest_rim_vertex_mm": rim_nearest[authored_reach].min(axis=0).tolist(),
            "reach_minimum_rim_centroid_span_mm": rim_centres[authored_reach].min(axis=0).tolist(),
            "maximum_live_lateral_narrowing_mm": float(np.maximum(lateral[:, 0] - lateral[:, 1], 0).max()),
        },
        "loaded_fold": {
            "dominant_load_vertices": int(len(load)),
            "peak_live_displacement_mm": float(np.linalg.norm(load_delta, axis=1).max()),
            "live_vertical_delta_mm": [float(load_delta[:, 1].min()),
                                       float(load_delta[:, 1].max())],
        },
        "hand_to_fold_nearest_vertex_mm": {
            "minimum_full_action": fold_hand_gap.min(axis=0).tolist(),
            "minimum_while_both_above_head": fold_hand_gap[authored_reach].min(axis=0).tolist(),
        },
        "independent_weighted_vertex_counts": rigging,
    }


if __name__ == "__main__":
    destination, *sources = map(Path, sys.argv[1:])
    assert sources
    scenarios = {json.loads(source.read_text())["scenario"]: measure(source)
                 for source in sources}
    assert len(scenarios) == len(sources)
    document = {
        "id": "731",
        "sha256": SHA,
        "hz": 60,
        "columns": ["authored", "live"],
        "metric_limits": "Discrete 60 Hz CPU-skinned samples. Rim and hand gaps are unsigned vertex metrics, not continuous signed surface clearance. See Blender BVH reports for triangle intersections.",
        "scenarios": scenarios,
    }
    destination.write_text(json.dumps(document, indent=2) + "\n")
