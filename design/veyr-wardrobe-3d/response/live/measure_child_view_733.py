"""Measure the 733 crossing step from an external child's-eye-height view.

Rays are cast from a frontal point at the imported head/eye height to every
shoe vertex against the actual CPU-skinned apron triangles.  This establishes
sampled apron occlusion only; it is not a camera-frustum, raster or continuous
collision test.
"""
from pathlib import Path
import json, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def visible(tree, eye, vertices):
    count = 0
    nearest = float("inf")
    for row in vertices:
        delta = Vector(row) - eye
        distance = delta.length
        hit = tree.ray_cast(eye, delta.normalized(), distance)
        blocked = hit[0] is not None and hit[3] < distance - 0.001
        count += not blocked
        if hit[0] is not None:
            nearest = min(nearest, hit[3])
    return int(count), float(count / len(vertices)), nearest


def main(source, output):
    data = json.loads(source.read_text())
    assert data["id"] == "733"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    names = {b["name"]: i for i, b in enumerate(data["bones"])}
    samples = [i for i, row in enumerate(data["samples"])
               if row[0] == "action_733_cross"]
    transforms = np.fromfile(source.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4)
    pair_rows = np.ravel([[2*i, 2*i+1] for i in samples])
    pose = transforms[pair_rows]
    apron, apron_faces = worldskin(data["meshes"]["Blue striped apron"], ids, pose)
    shoes = {side: worldskin(data["meshes"][side+" shoe"], ids, pose)[0]
             for side in ("Left", "Right")}
    head = pose[:, names["head"]]
    # Godot coordinates are X right, Y up, Z forward.  Use the character's
    # moving head height but keep the observer three metres in front of the
    # current garment/toe envelope; this is a silhouette-view measure, not a
    # first-person ray from the character's own face.
    eyes = head[:, :, 3].copy()
    front_z = np.maximum(apron[:, :, 2].max(axis=1),
                         np.maximum(shoes["Left"][:, :, 2].max(axis=1),
                                    shoes["Right"][:, :, 2].max(axis=1)))
    eyes[:, 0] += 1.8
    eyes[:, 2] = front_z + 3.0
    eyes[:, 1] += 0.03
    rows = []
    for sample_order, sample_index in enumerate(samples):
        for state_index, state in enumerate(("authored", "live")):
            i = sample_order * 2 + state_index
            tree = BVHTree.FromPolygons(apron[i].tolist(), apron_faces, all_triangles=True)
            row = {"frame": int(data["samples"][sample_index][1]), "state": state}
            for side in ("Left", "Right"):
                count, fraction, first = visible(tree, Vector(eyes[i]), shoes[side][i])
                row[side.lower()+"_visible_vertices"] = count
                row[side.lower()+"_visible_fraction"] = fraction
                row[side.lower()+"_first_apron_hit_m"] = None if not np.isfinite(first) else first
            rows.append(row)
    summary = {}
    for state in ("authored", "live"):
        chosen = [r for r in rows if r["state"] == state]
        summary[state] = {side: {
            "minimum_visible_vertices": min(r[side+"_visible_vertices"] for r in chosen),
            "minimum_visible_fraction": min(r[side+"_visible_fraction"] for r in chosen),
        } for side in ("left", "right")}
    paired = []
    by_frame = {}
    for row in rows:
        by_frame.setdefault(row["frame"], {})[row["state"]] = row
    for frame, states in by_frame.items():
        if set(states) != {"authored", "live"}:
            continue
        floor = min(states[state][side+"_visible_fraction"]
                    for state in states for side in ("left", "right"))
        if floor > 0:
            paired.append({"frame": frame, "minimum_visible_fraction": floor})
    result = {
        "id": "733", "source_sha256": data["sha"],
        "action": "action_733_cross", "poses": len(samples),
        "paired_states": len(rows), "observer_offset_m": [1.8, 0.03, 3.0],
        "summary": summary, "paired_both_visible": paired,
        "requirement_pass": bool(paired), "samples": rows,
        "scope": "Sampled ray/apron occlusion from an external front-quarter point at moving head/eye height to actual shoe vertices; not raster, frustum, full-body self-occlusion or continuous physics.",
    }
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(summary)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(*map(Path, args))
