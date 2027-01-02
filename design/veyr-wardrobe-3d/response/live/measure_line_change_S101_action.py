"""Measure S101 split-sole and sleeve/elbow proxies over line-change action.

Values are discrete 60 Hz measurements of Godot CPU-skinned geometry. Distinct
inner/outer pad meshes and their lowest vertex heights are contact-area proxies;
they do not prove pressure, friction, line contact, or physical foot planting.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "388d715b3caff02b6b0efc22b5c8eaf0664496865ddaa542090c6a4320388dec"
CLIP = "action_S101_line_change"


def nearest_series(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def point(values, samples, action, fn):
    i = int(fn(values))
    return {"value_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "S101" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(data["samples"]) * 2, len(ids), 3, 4)
    action = np.asarray([i for i, row in enumerate(data["samples"]) if row[0] == CLIP])
    assert len(action) == 129
    authored = action * 2
    live = authored + 1
    names = [
        "Left inner pad", "Left outer pad", "Right inner pad", "Right outer pad",
        "Left gathered cuff", "Left sleeve", "Forearm casing", "Hinge",
        "Upper casing", "Shoulder cup",
    ]
    geo = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}
    result = {
        "id": "S101", "source_sha256": data["sha"], "clip": CLIP,
        "frames": int(len(action)), "sample_rate_hz": 60,
        "split_sole_contact_proxy": {}, "left_bunched_sleeve_to_metal_elbow": {},
    }
    floors = {}
    for side in ("Left", "Right"):
        inner = geo[f"{side} inner pad"][authored]
        outer = geo[f"{side} outer pad"][authored]
        inner_floor = inner[:, :, 1].min(1) * 1000.0
        outer_floor = outer[:, :, 1].min(1) * 1000.0
        delta = inner_floor - outer_floor
        floors[side] = np.minimum(inner_floor, outer_floor)
        inner_centroid = inner[:, :, (0, 2)].mean(1)
        outer_centroid = outer[:, :, (0, 2)].mean(1)
        separation = np.linalg.norm(inner_centroid - outer_centroid, axis=1) * 1000.0
        result["split_sole_contact_proxy"][side.lower()] = {
            "contact_area_meshes": [f"{side} inner pad", f"{side} outer pad"],
            "horizontal_centroid_separation_mm": {
                "minimum": float(separation.min()), "maximum": float(separation.max())
            },
            "inner_minus_outer_lowest_vertex_mm": {
                "minimum": point(delta, data["samples"], action, np.argmin),
                "maximum": point(delta, data["samples"], action, np.argmax),
                "range_mm": float(delta.max() - delta.min()),
                "sign_changes": int(np.count_nonzero(np.signbit(delta[1:]) != np.signbit(delta[:-1]))),
                "inner_lower_frames": int(np.count_nonzero(delta < 0.0)),
                "outer_lower_frames": int(np.count_nonzero(delta > 0.0)),
            },
            "vertical_excursion_mm": {
                "inner": float(inner_floor.max() - inner_floor.min()),
                "outer": float(outer_floor.max() - outer_floor.min()),
            },
        }
    line_delta = floors["Left"] - floors["Right"]
    result["split_sole_contact_proxy"]["between_feet_lowest_contact_proxy_mm"] = {
        "minimum": point(line_delta, data["samples"], action, np.argmin),
        "maximum": point(line_delta, data["samples"], action, np.argmax),
        "range_mm": float(line_delta.max() - line_delta.min()),
        "sign_changes": int(np.count_nonzero(np.signbit(line_delta[1:]) != np.signbit(line_delta[:-1]))),
        "left_lower_frames": int(np.count_nonzero(line_delta < 0.0)),
        "right_lower_frames": int(np.count_nonzero(line_delta > 0.0)),
    }
    for cloth in ("Left gathered cuff", "Left sleeve"):
        result["left_bunched_sleeve_to_metal_elbow"][cloth] = {}
        for metal in ("Forearm casing", "Hinge", "Upper casing", "Shoulder cup"):
            authored_gap = nearest_series(geo[cloth][authored], geo[metal][authored])
            live_gap = nearest_series(geo[cloth][live], geo[metal][live])
            result["left_bunched_sleeve_to_metal_elbow"][cloth][metal] = {
                "authored_minimum": point(authored_gap, data["samples"], action, np.argmin),
                "live_minimum": point(live_gap, data["samples"], action, np.argmin),
                "maximum_authored_to_live_gap_change_mm": float(np.abs(live_gap - authored_gap).max()),
            }
    result["limits"] = [
        "Inner and outer pads are distinct named meshes driven by authored Inner/Outer foot bones. Their lowest vertices and centroids are geometric contact proxies, not pressure, friction, balance, or line-contact simulation.",
        "The response layer never owns Inner.L, Outer.L, Inner.R, Outer.R, Sole.L, Sole.R, foot, shin, thigh, shell, or prosthetic arm bones.",
        "Nearest-vertex sleeve/elbow gaps at 60 Hz are diagnostics. The separate full named-mesh BVH audit checks sampled introduced triangle intersections.",
        "No continuous collision, Godot GPU rendering, hardware performance, or global model result is claimed.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    summary = {
        "left_transfer": result["split_sole_contact_proxy"]["left"]["inner_minus_outer_lowest_vertex_mm"],
        "right_transfer": result["split_sole_contact_proxy"]["right"]["inner_minus_outer_lowest_vertex_mm"],
        "between_feet_transfer": result["split_sole_contact_proxy"]["between_feet_lowest_contact_proxy_mm"],
        "minimum_live_gathered_cuff_to_metal_mm": min(v["live_minimum"]["value_mm"] for v in result["left_bunched_sleeve_to_metal_elbow"]["Left gathered cuff"].values()),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
