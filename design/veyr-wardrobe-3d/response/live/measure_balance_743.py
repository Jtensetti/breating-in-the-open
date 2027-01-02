"""Measure the 743 balance action on the actual captured Godot skin.

This is discrete 60 Hz kinematic and vertex evidence.  It does not claim
continuous collision, a physical gangway, or raster visibility.
"""
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def dominant_labels(mesh, bone_names):
    labels = []
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"]).reshape(-1, 4)
        joint = np.asarray(surface["joint"]).reshape(-1, 4)
        bones = np.asarray(mesh["bones"])
        for row, values in zip(joint, weight):
            labels.append(bone_names[bones[row[np.argmax(values)]]])
    return np.asarray(labels)


def main(source, destination):
    data = json.loads(source.read_text())
    assert data["id"] == "743" and data["sha"] == "8d8d224cee84feb977c282cd54049ef848b0e8feaafedef65793a0623b9886ca"
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    by_name = {row["name"]: i for i, row in enumerate(data["bones"])}
    names = {row["index"]: row["name"] for row in data["bones"]}
    selected = [i for i, row in enumerate(data["samples"])
                if row[0] == "action_743_balance"]
    assert len(selected) == 129
    transforms = np.fromfile(source.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4)
    pair_rows = np.ravel([[2*i, 2*i+1] for i in selected])
    pose = transforms[pair_rows]

    states = {}
    for state_index, state in enumerate(("authored", "live")):
        sample = pose[state_index::2]
        left_foot = sample[:, by_name["foot.L"], 1, 3]
        right_foot = sample[:, by_name["foot.R"], 1, 3]
        left_hand = sample[:, by_name["hand.L"], :, 3]
        right_hand = sample[:, by_name["hand.R"], :, 3]
        hips = sample[:, by_name["hips"], :, 3]
        left_step = np.where(left_foot - right_foot > .02)[0]
        right_step = np.where(right_foot - left_foot > .02)[0]
        assert len(left_step) >= 30 and len(right_step) >= 30
        states[state] = {
            "left_step_frames_over_20mm": left_step.tolist(),
            "right_step_frames_over_20mm": right_step.tolist(),
            "left_peak_frame": int(np.argmax(left_foot)),
            "right_peak_frame": int(np.argmax(right_foot)),
            "left_peak_height_m": float(left_foot.max()),
            "right_peak_height_m": float(right_foot.max()),
            "minimum_hand_span_m": float(np.linalg.norm(left_hand-right_hand, axis=1).min()),
            "maximum_hand_span_m": float(np.linalg.norm(left_hand-right_hand, axis=1).max()),
            "minimum_hand_height_above_hips_m": float(min(
                (left_hand[:, 1]-hips[:, 1]).min(),
                (right_hand[:, 1]-hips[:, 1]).min())),
        }

    coat = data["meshes"]["Storm coat with open back skirts"]
    coat_xyz, _ = worldskin(coat, ids, pose)
    labels = dominant_labels(coat, names)
    left_vent = coat_xyz[:, labels == "vent.L"].mean(1)
    right_vent = coat_xyz[:, labels == "vent.R"].mean(1)
    brush, _ = worldskin(data["meshes"]["Brush through the centre vent"], ids, pose)
    brush_center = brush.mean(1)
    lo = np.minimum(left_vent[:, 0], right_vent[:, 0])
    hi = np.maximum(left_vent[:, 0], right_vent[:, 0])
    margin = np.minimum(brush_center[:, 0]-lo, hi-brush_center[:, 0])
    assert (margin > 0).all()

    hood, _ = worldskin(data["meshes"]["Peaked rain hood"], ids, pose)
    hood_delta_mm = float(np.abs(hood[::2]-hood[1::2]).max() * 1000)
    assert hood_delta_mm == 0.0
    ears = {}
    for name in ("Left upright ear", "Right upright ear"):
        vertices, _ = worldskin(data["meshes"][name], ids, pose)
        delta = vertices[1::2].mean(1)-vertices[::2].mean(1)
        length = np.linalg.norm(delta, axis=1)
        ears[name] = {"peak_centroid_response_mm": float(length.max()*1000),
                      "frames_over_0_1mm": int((length > .0001).sum())}
        assert ears[name]["frames_over_0_1mm"] > 100

    result = {
        "id": "743", "source_sha256": data["sha"],
        "scenario": data["scenario"], "action": "action_743_balance",
        "poses": len(selected), "states": states,
        "ears": ears,
        "hood_max_authored_live_vertex_delta_mm": hood_delta_mm,
        "vent_centroid_lateral_separation_m": {
            "minimum": float(np.abs(left_vent[:, 0]-right_vent[:, 0]).min()),
            "maximum": float(np.abs(left_vent[:, 0]-right_vent[:, 0]).max())},
        "brush_centroid_inside_vent_samples": int((margin > 0).sum()),
        "brush_centroid_vent_margin_m": {"minimum": float(margin.min()),
                                           "maximum": float(margin.max())},
        "scope": "Discrete 60 Hz bone-origin, dominant-weight vent-centroid and CPU-skinned vertex measurements; not continuous collision, a physical gangway, raster visibility or surface signed distance."
    }
    destination.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"states": states, "ears": ears,
                      "hood_mm": hood_delta_mm,
                      "vent_min_m": result["vent_centroid_lateral_separation_m"]["minimum"],
                      "brush_margin_m": result["brush_centroid_vent_margin_m"]["minimum"]}))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    main(*map(Path, args))
