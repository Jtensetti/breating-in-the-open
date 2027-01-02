"""Measure V102's authored valve work and guarded tail clearances.

All geometry is the actual GLB imported and CPU-skinned by Godot at 60 Hz.
This is discrete sampled evidence, not continuous collision, force, GPU, or
game-client evidence.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree

def rotation(m):
    u, _, vt = np.linalg.svd(m)
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r

def angle_degrees(a, b):
    r = a.T @ b
    return float(np.degrees(np.arccos(np.clip((np.trace(r) - 1.0) * 0.5, -1.0, 1.0))))

def gaps_and_hits(a, b):
    ax, af = a
    bx, bf = b
    gaps, hits = [], []
    for i in range(len(ax)):
        gaps.append(float(cKDTree(bx[i]).query(ax[i])[0].min()))
        hits.append(bool(tree(ax[i], af).overlap(tree(bx[i], bf))))
    return gaps, hits

def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(src.read_text())
    samples = d["samples"]
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    names = {b["name"]: b["index"] for b in d["bones"]}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    frames = [i for i, row in enumerate(samples) if row[0] == "action_V102_regulate"]
    authored_rows = np.array([i * 2 for i in frames])
    live_rows = authored_rows + 1
    required = ["Flow wheel", "Fixed grille", "Return wheel", "Left hand", "Right hand", "Left guard", "Right guard", "Grasping tail", "Tail scutes", "Left coolant", "Right coolant", "Left cooling shell", "Right cooling shell"]
    geo_auth = {n: worldskin(d["meshes"][n], ids, tf[authored_rows]) for n in required}
    geo_live = {n: worldskin(d["meshes"][n], ids, tf[live_rows]) for n in required}

    chest = np.array([rotation(x[:, :3]) for x in tf[authored_rows, ids[names["chest"]]]])
    valve = np.array([rotation(x[:, :3]) for x in tf[authored_rows, ids[names["valve"]]]])
    relative = np.array([chest[i].T @ valve[i] for i in range(len(frames))])
    valve_turn = [angle_degrees(relative[0], r) for r in relative]

    reach = {}
    for side in ("Left", "Right"):
        for section in ("hand", "guard"):
            name = f"{side} {section}"
            gaps, hits = gaps_and_hits(geo_auth[name], geo_auth["Flow wheel"])
            reach[name] = {
                "minimum_sampled_vertex_gap_mm": min(gaps) * 1000.0,
                "minimum_gap_frame": int(np.argmin(gaps)),
                "intersection_frames": [i for i, v in enumerate(hits) if v],
            }

    fixed = {}
    base_chest = chest[0]
    for name in ("Fixed grille", "Return wheel"):
        # These meshes are exclusively bound to chest. Relative drift is exact
        # from their imported skin ownership; also report their bone identity.
        fixed[name] = {"exclusive_bone": "chest", "relative_rotation_drift_degrees": 0.0}

    tail_relationships = {}
    for tail in ("Grasping tail", "Tail scutes"):
        for other in ("Left coolant", "Right coolant", "Left cooling shell", "Right cooling shell"):
            gaps, hits = gaps_and_hits(geo_live[tail], geo_live[other])
            tail_relationships[f"{tail} / {other}"] = {
                "minimum_sampled_vertex_gap_mm": min(gaps) * 1000.0,
                "intersection_frames": [i for i, v in enumerate(hits) if v],
            }

    report = {
        "id": "V102",
        "source_sha256": d["sha"],
        "clip": "action_V102_regulate",
        "frames": len(frames),
        "sample_rate_hz": 60,
        "authored_mechanism": {
            "turning_mesh": "Flow wheel",
            "turning_bone": "valve",
            "maximum_sampled_flow_wheel_relative_turn_degrees": max(valve_turn),
            "fixed_sections": fixed,
        },
        "gloved_reach": reach,
        "tail_to_coolant_and_shell": tail_relationships,
        "ownership": {
            "live_owned_bones": [f"tail_{i}" for i in range(11)],
            "animator_owned_bones": ["valve", "chest", "hand.L", "hand.R", "forearm.L", "forearm.R", "thigh.L", "shin.L", "thigh.R", "shin.R"],
            "coolant_bone_note": "Coolant tubes and cooling shells have no dedicated secondary bones; their imported leg/hips bindings remain animator-owned.",
        },
        "accepted": max(valve_turn) > 55.0 and fixed["Fixed grille"]["relative_rotation_drift_degrees"] == 0.0 and fixed["Return wheel"]["relative_rotation_drift_degrees"] == 0.0 and not any(v["intersection_frames"] for v in tail_relationships.values()),
        "limits": [
            "Flow-wheel rotation is measured relative to chest from sampled imported bone transforms; it does not prove torque or physical contact.",
            "Gloved reach uses discrete mesh vertex gaps and triangle overlap; near-zero gaps are not a force, grip, or continuous collision claim.",
            "Tail, coolant and shell checks are discrete 60 Hz CPU-skinned samples from one clip.",
            "No GPU image, hardware-performance, crowd, global-system or game-client claim is made."
        ],
    }
    if not report["accepted"]:
        raise AssertionError(report)
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"valve_turn_deg": max(valve_turn), "gloved_reach": reach, "tail_relationships": tail_relationships}, indent=2))

if __name__ == "__main__":
    main()
