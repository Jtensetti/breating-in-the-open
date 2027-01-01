"""Measure S404's approach-to-bench work check from the paired Godot capture.

Discrete 60 Hz CPU-skinned geometry only: no continuous collision, fabric force,
GPU render or hardware performance claim.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree

NAMES = ["Iris sash", "Outside pearls", "Inner pearls", "Left square tail",
         "Right square tail", "Coat waist"]


def settle_frame(track, tolerance):
    final = track[-1]
    distance = np.linalg.norm(track - final, axis=1)
    for i in range(len(distance)):
        if np.max(distance[i:]) <= tolerance:
            return i
    return len(distance) - 1


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(src.read_text()); samples = d["samples"]
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    frames = [i for i, row in enumerate(samples) if row[0] == "action_S404_approach_bench"]
    paired = np.ravel([[i * 2, i * 2 + 1] for i in frames])
    geo = {n: worldskin(d["meshes"][n], ids, tf[paired]) for n in NAMES}
    authored = {n: geo[n][0][::2] for n in NAMES}
    live = {n: geo[n][0][1::2] for n in NAMES}
    carrier = live["Coat waist"].mean(1)
    tracks = {n: live[n].mean(1) - carrier for n in ["Iris sash", "Outside pearls", "Left square tail", "Right square tail"]}
    settle = {n: settle_frame(v, .004) for n, v in tracks.items()}
    tail_frames = [settle["Left square tail"], settle["Right square tail"]]
    contacts = []
    gaps = []
    pearl_xyz, pearl_faces = geo["Outside pearls"]
    for k in range(len(frames)):
        pearls = pearl_xyz[k * 2 + 1]
        hit = False
        frame_gaps = []
        for tail_name in ("Left square tail", "Right square tail"):
            tail_xyz, tail_faces = geo[tail_name]
            tail = tail_xyz[k * 2 + 1]
            frame_gaps.append(float(cKDTree(tail).query(pearls)[0].min()))
            hit = hit or bool(tree(pearls, pearl_faces).overlap(tree(tail, tail_faces)))
        gaps.append(min(frame_gaps)); contacts.append(hit)
    live_delta = {n: float(np.linalg.norm(authored[n] - live[n], axis=2).max() * 1000)
                  for n in ["Iris sash", "Outside pearls", "Inner pearls", "Left square tail", "Right square tail"]}
    distinct = len({settle["Iris sash"], *tail_frames}) > 1
    report = {
        "id": "S404", "source_sha256": d["sha"], "clip": "action_S404_approach_bench",
        "frames": len(frames), "sample_rate_hz": 60,
        "ownership": {
            "live_owned_bones": ["silk", "pearls", "tail.L", "edge.L", "tail.R", "edge.R"],
            "animator_owned_examples": ["panel.L", "hem.L", "panel.R", "hem.R", "spine", "chest", "foot.L", "foot.R"]},
        "settling": {
            "sash_settle_frame": settle["Iris sash"],
            "pearl_border_settle_frame": settle["Outside pearls"],
            "left_coat_tail_settle_frame": tail_frames[0],
            "right_coat_tail_settle_frame": tail_frames[1],
            "distinct_sash_tail_timing": distinct,
            "terminal_envelope_mm": 4.0},
        "pearl_border_across_back": {
            "minimum_sampled_pearl_to_split_tail_vertex_gap_mm": float(min(gaps) * 1000),
            "sampled_pearl_tail_intersection_frames": [i for i, hit in enumerate(contacts) if hit],
            "centroid_path_length_mm": float(np.linalg.norm(np.diff(tracks["Outside pearls"], axis=0), axis=1).sum() * 1000)},
        "maximum_authored_to_live_vertex_displacement_mm": live_delta,
        "accepted": distinct and not any(contacts) and min(gaps) > .001,
        "limits": [
            "The 4 mm terminal envelope is a transparent geometric proxy for readable settling, not force or tension.",
            "Vertex gap and triangle BVH are discrete samples and do not prove continuous collision.",
            "The already published hash-bound chain patch is consumed unchanged; this package does not overwrite it.",
            "No GPU image, hardware-performance, crowd, global-system or game-client claim is made."]}
    if not report["accepted"]:
        raise AssertionError(report)
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"settling": report["settling"], "pearl_border": report["pearl_border_across_back"], "live_delta_mm": live_delta}, indent=2))


if __name__ == "__main__":
    main()
