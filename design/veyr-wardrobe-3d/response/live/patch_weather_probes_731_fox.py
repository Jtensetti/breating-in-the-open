"""Add only observed 731 candidate-contact triangles and their one-ring
neighbours to the measured point guards. Input is an identical-rig Blender BVH
trace, so the patch is local to the exact approved GLB hash.
"""
from pathlib import Path
import json
import sys

import numpy as np

from fit_weather_probes_731_fox import weighted_point
from audit_hair_stress import worldskin


def main():
    capture, audit, probes = map(Path, sys.argv[1:4])
    data = json.loads(capture.read_text())
    report = json.loads(audit.read_text())
    document = json.loads(probes.read_text())
    assert data["sha"] == report["sha256"] == document["sha"]
    assert data["id"] == report["id"] == document["id"] == "731"
    assert report["scenario"] in ("gust", "reverse")
    ids = {bone["index"]: i for i, bone in enumerate(data["bones"])}
    names = {bone["index"]: bone["name"] for bone in data["bones"]}
    transforms = np.fromfile(capture.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4)[:1]
    patches = document.setdefault("patches", [])
    trace = sys.argv[4] if len(sys.argv) > 4 else report["scenario"]
    assert all(patch.get("source_trace") != trace for patch in patches)
    for key, record in report["pairs"].items():
        if not record["introduced"]:
            continue
        first, second = key.split(" / ")
        pairs = [pair for sample in record["introduced_samples"]
                 for pair in sample["triangle_pairs"]]
        patch = {
            "a": first,
            "b": second,
            "triangles_a": [],
            "triangles_b": [],
            "reason": f"{record['introduced']} newly intersecting pair poses",
            "source_trace": trace,
        }
        for axis, name, target in ((0, first, "triangles_a"),
                                   (1, second, "triangles_b")):
            indices = sorted({pair[axis] for pair in pairs})
            xyz, faces = worldskin(data["meshes"][name], ids, transforms)
            faces = np.asarray(faces)
            rounded = np.round(xyz[0, faces] * 20000).astype(int)
            seeds = {tuple(vertex) for index in indices for vertex in rounded[index]}
            chosen = sorted(set(indices) | {
                i for i, triangle in enumerate(rounded)
                if sum(tuple(vertex) in seeds for vertex in triangle) >= 2
            })
            patch[target] = [{
                "index": int(index),
                "vertices": [weighted_point(data["meshes"][name], int(vertex), names)
                             for vertex in faces[index]],
            } for index in chosen]
            print(name, len(indices), len(chosen), chosen)
        patches.append(patch)
    document["patches"] = patches
    probes.write_text(json.dumps(document, indent=2) + "\n")


if __name__ == "__main__":
    main()
