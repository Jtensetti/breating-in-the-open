"""Measure the ears of the Salt Hoof courier through her complete listen clip.

Blender background invocation takes a result path and one or more Godot
capture files after --. Sampled ear-vertex to triangle distances supplement
the separate named pair BVH crossing audit.
"""
from pathlib import Path
import json
import sys
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree

SHA = "321f5f2580a76fa0cdde08dbfd102f8a4f42ac447650b508b9f612ca89283544"
HAT = ("Perforated straw crown", "Wide woven brim", "Sea blue twisted hatband",
       "Knotted scarf and silk ends")
EARS = ("Left cupped fox ear", "Right cupped fox ear")


def angles(child, parent):
    # Both matrices already map the same rest-space basis into the posed frame.
    relative = parent.transpose(0, 2, 1) @ child
    skew = relative - relative.transpose(0, 2, 1)
    sine = np.linalg.norm(skew, axis=(1, 2)) / (2 * np.sqrt(2))
    cosine = (np.trace(relative, axis1=1, axis2=2) - 1) / 2
    return np.degrees(np.arctan2(sine, cosine))


def measure(path):
    data = json.loads(path.read_text())
    assert data["id"] == "721" and data["sha"] == SHA and data["hz"] == 60
    frames = [i for i, row in enumerate(data["samples"]) if row[0] == "action_721_listen"]
    assert [data["samples"][i][1] for i in frames] == list(range(129))
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    names = {b["index"]: b["name"] for b in data["bones"]}
    captured = np.fromfile(path.with_suffix(".f32"), dtype="<f4")
    transforms = captured.reshape(len(data["samples"]), 2, len(ids), 3, 4)[frames]
    transforms = transforms.reshape(-1, len(ids), 3, 4)
    meshes = data["meshes"]
    ear = meshes[EARS[0]]
    skin = {names[b]: transforms[:, ids[b], :, :3] @ np.array(v).reshape(3, 4)[:, :3]
            for b, v in zip(ear["bones"], ear["binds"]) if b in ids}
    rotation = {label: angles(skin[label], skin[parent]).reshape(-1, 2)
                for label, parent in (("ear.L", "head"), ("ear.R", "head"), ("head", "neck"))}
    assert np.array_equal(skin["head"][::2], skin["head"][1::2])
    assert rotation["head"].max() < .001
    full = np.minimum(rotation["ear.L"][:, 0], rotation["ear.R"][:, 0]) > 179.99
    assert full.any()
    assert min(rotation["ear.L"][full, 1].min(), rotation["ear.R"][full, 1].min()) > 179.45
    report = {"frames": len(frames), "both_ears_back_frames": np.flatnonzero(full).tolist(),
              "max_local_degrees": {k: v.max(axis=0).round(6).tolist() for k, v in rotation.items()},
              "minimum_degrees_both_back": {k: rotation[k][full].min(axis=0).round(6).tolist()
                                             for k in ("ear.L", "ear.R")}, "gaps_mm": {}}
    ear_vertices = {name: worldskin(meshes[name], ids, transforms)[0] for name in EARS}
    for surface in HAT:
        points, faces = worldskin(meshes[surface], ids, transforms)
        gaps = {name: [] for name in EARS}
        for frame, xyz in enumerate(points):
            bvh = tree(xyz, faces)
            for name in EARS:
                distance = min(bvh.find_nearest(Vector(v))[-1] for v in ear_vertices[name][frame])
                gaps[name].append(distance * 1000)
        for name in EARS:
            distances = np.asarray(gaps[name]).reshape(-1, 2)
            report["gaps_mm"][name + " / " + surface] = {
                "minimum": distances.min(axis=0).round(5).tolist(),
                "minimum_frame": distances.argmin(axis=0).tolist(),
                "minimum_both_back": distances[full].min(axis=0).round(5).tolist()}
    return data["scenario"], report


if __name__ == "__main__":
    dst, *sources = map(Path, sys.argv[sys.argv.index("--") + 1:])
    assert sources
    results = dict(measure(source) for source in sources)
    assert len(results) == len(sources)
    document = {"id": "721", "sha256": SHA, "hz": 60,
                "columns": ["authored", "live"],
                "method": "Each ear vertex to nearest triangle on the named surface. Local angles use inverse bind and captured parent rotation. Full rear pose means both authored ears exceed 179.99 degrees.",
                "scenarios": results}
    dst.write_text(json.dumps(document, indent=2) + "\n")
