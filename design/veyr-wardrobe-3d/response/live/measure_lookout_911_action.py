"""Measure 911's authored uphill scan and live pack/berry clearance.

All values use actual CPU-skinned GLB geometry at 60 Hz.  They do not infer
continuous collision, branch elasticity, wind force or gameplay visibility.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "e535b38eea05e588363b1550aed72967aa68a1854b129414cadcef0161571f42"

def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])

def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "911" and data["sha"] == SHA
    samples = data["samples"]
    action = np.asarray([i for i, row in enumerate(samples) if row[0] == "action_911_lookout"])
    assert len(action) == 129 and np.array_equal(action, np.arange(129))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    authored, live = action * 2, action * 2 + 1
    names = ["Left living antler", "Right living antler", "Canvas pack", "Pack flap with tree", "Berry stems"]
    geo = {n: worldskin(data["meshes"][n], ids, tf)[0] for n in names}
    antlers = np.concatenate([geo["Left living antler"], geo["Right living antler"]], axis=1)
    pack = np.concatenate([geo["Canvas pack"], geo["Pack flap with tree"]], axis=1)
    berry = geo["Berry stems"]
    antler_centroid = antlers[authored].mean(axis=1)
    scan_vertical = float(np.ptp(antler_centroid[:, 1]) * 1000.0)
    scan_depth = float(np.ptp(antler_centroid[:, 2]) * 1000.0)
    states = {}
    for label, rows in (("authored", authored), ("live", live)):
        ap = nearest(antlers[rows], pack[rows])
        ab = nearest(antlers[rows], berry[rows])
        states[label] = {
            "antler_to_pack_min_mm": float(ap.min()),
            "antler_to_pack_frame": int(ap.argmin()),
            "antler_to_berry_stems_min_mm": float(ab.min()),
            "antler_to_berry_stems_frame": int(ab.argmin()),
        }
    berry_delta = np.linalg.norm(berry[live] - berry[authored], axis=2)
    pack_delta = np.linalg.norm(pack[live] - pack[authored], axis=2)
    report = {
        "id": "911", "source_sha256": data["sha"], "clip": "action_911_lookout",
        "frames": int(len(action)), "sample_rate_hz": 60,
        "authored_scan": {"antler_centroid_vertical_excursion_mm": scan_vertical,
                          "antler_centroid_depth_excursion_mm": scan_depth},
        "states": states,
        "maximum_live_berry_stem_vertex_delta_mm": float(berry_delta.max() * 1000.0),
        "maximum_live_pack_vertex_delta_mm": float(pack_delta.max() * 1000.0),
        "accepted": bool(states["live"]["antler_to_pack_min_mm"] > 20.0 and
                         states["live"]["antler_to_berry_stems_min_mm"] > 2.0 and
                         berry_delta.max() > 0.00005),
        "limits": [
            "Antler, pack and berry distances are nearest sampled vertices; the full named-pair BVH audit checks sampled intersections.",
            "The authored action owns the head and antler scan. The response layer does not rotate antlers or rewrite the action.",
            "Berry-stem displacement is a bounded visual response, not measured botanical elasticity or force.",
            "Discrete 60 Hz samples do not establish between-sample clearance or renderer performance.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    if not report["accepted"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
