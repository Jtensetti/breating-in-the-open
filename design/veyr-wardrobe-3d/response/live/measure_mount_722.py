"""Measure the 722 brush lift and skirt clearances in paired 60 Hz Godot captures."""
import json
from pathlib import Path
import sys
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree

SHA = "7f1328dee2a5cf78942c10cacb9b75864b0c79191b787f55a23d66392e7d88fc"
BRUSH = "White tipped brush"
TROUSERS = "Joined seat and folded trousers"


def measure(path):
    data = json.loads(path.read_text())
    assert data["id"] == "722" and data["sha"] == SHA and data["hz"] == 60
    frames = [i for i, row in enumerate(data["samples"]) if row[0] == "action_722_mount"]
    assert [data["samples"][i][1] for i in frames] == list(range(129))
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    bones = {b["name"]: b["index"] for b in data["bones"]}
    captured = np.fromfile(path.with_suffix(".f32"), dtype="<f4")
    tf = captured.reshape(len(data["samples"]), 2, len(ids), 3, 4)[frames]
    for name in ("brush_00", "thigh.L", "thigh.R", "shin.L", "shin.R"):
        assert np.allclose(tf[:, 0, ids[bones[name]], :, 3], tf[:, 1, ids[bones[name]], :, 3], rtol=0, atol=1e-6)
    tf = tf.reshape(-1, len(ids), 3, 4)
    meshes = data["meshes"]
    brush, _ = worldskin(meshes[BRUSH], ids, tf)
    pants, faces = worldskin(meshes[TROUSERS], ids, tf)
    assert np.array_equal(pants[::2], pants[1::2])
    surface, = meshes[BRUSH]["surfaces"]
    joints = np.array(surface["joint"]).reshape(brush.shape[1], -1)
    weights = np.array(surface["weight"]).reshape(joints.shape)
    root_index = meshes[BRUSH]["bones"].index(bones["brush_00"])
    root = np.any((joints == root_index) & (weights >= 0.8), axis=1)
    assert root.sum() > 0
    heights = brush[:, :, 1].min(axis=1).reshape(-1, 2).astype(float) * 1000
    rise = heights[64] - heights[0]
    assert rise.min() > 0
    result = {"frames": len(frames), "brush_tip_start_mm": heights[0].round(5).tolist(),
              "brush_tip_midpoint_mm": heights[64].round(5).tolist(),
              "brush_rise_mm": rise.round(5).tolist(), "root_vertices": int(root.sum()), "gaps_mm": {}}
    trousers = [tree(xyz, faces) for xyz in pants[::2]]
    for side in ("Left", "Right"):
        skirt, triangles = worldskin(meshes[side + " riding skirt"], ids, tf)
        gaps = {"brush_to_skirt": [], "root_to_skirt": [], "skirt_to_trousers": []}
        for i, xyz in enumerate(skirt):
            bvh = tree(xyz, triangles)
            distances = np.asarray([bvh.find_nearest(Vector(v))[-1] for v in brush[i]])
            gaps["brush_to_skirt"].append(distances.min())
            gaps["root_to_skirt"].append(distances[root].min())
            gaps["skirt_to_trousers"].append(min(trousers[i // 2].find_nearest(Vector(v))[-1] for v in xyz))
        for key, values in gaps.items():
            samples = np.asarray(values).reshape(-1, 2) * 1000
            assert np.isfinite(samples).all() and samples.min() > 0
            result["gaps_mm"][side + " " + key] = {
                "minimum": samples.min(axis=0).round(5).tolist(),
                "minimum_frame": samples.argmin(axis=0).tolist(),
                "midpoint": samples[64].round(5).tolist()}
    return data["scenario"], result


if __name__ == "__main__":
    dst, *sources = map(Path, sys.argv[sys.argv.index("--") + 1:])
    reports = dict(measure(source) for source in sources)
    assert sources and len(reports) == len(sources)
    document = {"id": "722", "sha256": SHA, "hz": 60,
                "columns": ["authored", "live"],
                "method": "Each named source vertex to the closest triangle of the target. Brush root vertices have at least 80% brush_00 weight. Tip height is the lowest brush vertex in Godot Y. Mount midpoint is sample 64 of 0 through 128.",
                "scenarios": reports}
    dst.write_text(json.dumps(document, indent=2) + "\n")
