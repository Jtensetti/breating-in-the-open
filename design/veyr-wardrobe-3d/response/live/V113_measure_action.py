"""Exact-topology 60 Hz rail-lift evidence for V113.

This consumes the Godot-authored/live transform pairs and checks the plate's
motion note without changing the model. It is discrete evidence, not continuous
collision detection or a force/load claim.
"""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree


def nearest_mm(a, b):
    return float(cKDTree(b).query(a)[0].min() * 1000.0)


def main():
    capture, pose_source, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(capture.read_text()); source = json.loads(pose_source.read_text())
    samples = d["samples"]
    action = [i for i, row in enumerate(samples) if row[0] == "action_V113_rail_lift"]
    assert len(action) == 129 and [samples[i][1] for i in action] == list(range(129))
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    names = {b["name"]: i for i, b in enumerate(d["bones"])}
    tf = np.fromfile(capture.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    poses = np.ravel([[i * 2, i * 2 + 1] for i in action])
    needed = [
        "Left cuff", "Right cuff", "Left battery pocket", "Right battery pocket",
        "Left wrist pivot", "Right wrist pivot", "Left gauntlet scales", "Right gauntlet scales",
        "Left hand", "Right hand", "Striped work vest", "Long central plait",
    ]
    geo = {n: worldskin(d["meshes"][n], ids, tf[poses]) for n in needed}

    # Grip/bearing origins are direct rig evidence. The two bearing bones share
    # the authored wrist-pivot origin with their corresponding hand at rest.
    grip = {}
    for side in ("L", "R"):
        g = tf[np.asarray(action) * 2, names[f"Grip{side}"], :, 3]
        h = tf[np.asarray(action) * 2, names[f"hand.{side}"], :, 3]
        b = tf[np.asarray(action) * 2, names[f"bearing.{side}"], :, 3]
        gap = np.linalg.norm(h - b, axis=1) * 1000.0
        grip[side] = {
            "grip_height_m": [float(g[:, 1].min()), float(g[:, 1].max())],
            "bearing_to_hand_origin_mm": [float(gap.min()), float(gap.max())],
        }
    gl = tf[np.asarray(action) * 2, names["GripL"], :, 3]
    gr = tf[np.asarray(action) * 2, names["GripR"], :, 3]
    grip_span = np.linalg.norm(gl - gr, axis=1)
    grip_height_diff = np.abs(gl[:, 1] - gr[:, 1])

    # Exact mesh-surface clearance for the explicit cuff/pocket motion check.
    clearance = {}
    contacts = {}
    for side in ("Left", "Right"):
        pairs = [(f"{side} cuff", f"{side} battery pocket"),
                 (f"{side} hand", f"{side} battery pocket"),
                 (f"{side} gauntlet scales", f"{side} battery pocket")]
        for a, b in pairs:
            va, fa = geo[a]; vb, fb = geo[b]; key = a + " / " + b
            dist = [[], []]; hits = [0, 0]
            for f in range(129):
                for live in (0, 1):
                    k = f * 2 + live
                    dist[live].append(nearest_mm(va[k], vb[k]))
                    hits[live] += bool(tree(va[k], fa).overlap(tree(vb[k], fb)))
            clearance[key] = {
                "authored_minimum_mm": float(min(dist[0])), "live_minimum_mm": float(min(dist[1])),
                "authored_minimum_frame_60hz": int(np.argmin(dist[0])),
                "live_minimum_frame_60hz": int(np.argmin(dist[1])),
            }
            contacts[key] = {"authored_intersection_frames": hits[0], "live_intersection_frames": hits[1]}

    # Central plait clearance against action-critical hard/cloth sections.
    plait = geo["Long central plait"][0]
    plait_clearance = {}
    for target in ("Left cuff", "Right cuff", "Left gauntlet scales", "Right gauntlet scales",
                   "Left hand", "Right hand", "Left battery pocket", "Right battery pocket", "Striped work vest"):
        other = geo[target][0]; rows = []
        for live in (0, 1):
            x = np.asarray([nearest_mm(plait[2*f+live], other[2*f+live]) for f in range(129)])
            rows.append({"minimum_mm": float(x.min()), "minimum_frame_60hz": int(x.argmin())})
        plait_clearance[target] = {"authored": rows[0], "live": rows[1]}

    action_owned = [n for n in needed if n != "Long central plait"]
    max_action_delta = max(float(np.linalg.norm(geo[n][0][::2] - geo[n][0][1::2], axis=2).max() * 1000.0) for n in action_owned)
    src_action = source["action_V113_rail_lift"]
    report = {
        "id": "V113", "title": "The Rail Breaker", "clip": "action_V113_rail_lift",
        "sha256": d["sha"], "capture_frames_60hz": 129,
        "source_pose_report_sha256": hashlib.sha256(pose_source.read_bytes()).hexdigest(),
        "wrist_and_grip": {
            "captured": grip,
            "grip_span_m": [float(grip_span.min()), float(grip_span.max())],
            "grip_height_difference_m": [float(grip_height_diff.min()), float(grip_height_diff.max())],
            "source_30hz_work_check": src_action["work_check"],
        },
        "cuff_to_battery_pocket": {"surface_clearance": clearance, "bvh_intersections": contacts},
        "plait_clearance": plait_clearance,
        "ownership": {
            "live": ["plait", "beard_tip"],
            "animator": "rail lift, wrists/bearings, cuffs, battery pockets, gauntlets, hands, torso and legs",
            "max_action_owned_vertex_delta_mm": max_action_delta,
        },
        "scope": "Exact imported topology at 60 Hz. Sampled discrete BVH; no continuous collision, load, force, or hardware claim.",
    }
    assert max_action_delta < 0.0001
    assert all(v["live_intersection_frames"] == v["authored_intersection_frames"] for v in contacts.values())
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"frames": 129, "max_action_owned_delta_mm": max_action_delta,
                      "grip_span_m": report["wrist_and_grip"]["grip_span_m"],
                      "minimum_cuff_pocket_mm": min(v["live_minimum_mm"] for k,v in clearance.items() if "cuff" in k)}, indent=2))


if __name__ == "__main__": main()
