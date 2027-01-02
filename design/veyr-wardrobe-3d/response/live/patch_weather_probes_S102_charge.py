"""Add only observed S102 pack candidate triangles and one-ring neighbours.

The source is an exact full-pair BVH report from the same imported rig.  This
does not waive a contact: it turns the observed local triangles into runtime
guards, after which the complete trace is captured and audited again.
"""
from pathlib import Path
import json, sys

import numpy as np

from fit_weather_probes_S102_charge import weighted_point
from audit_hair_stress import worldskin


def main():
    capture, audit, probes = map(Path, sys.argv[1:])
    data = json.loads(capture.read_text())
    report = json.loads(audit.read_text())
    doc = json.loads(probes.read_text())
    assert data["sha"] == report["sha256"] == doc["sha"]
    assert data["id"] == report["id"] == doc["id"] == "S102"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    names = {b["index"]: b["name"] for b in data["bones"]}
    tf = np.fromfile(capture.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )[:1]
    patches = doc.setdefault("patches", [])
    assert all(p["source_trace"] != report["scenario"] for p in patches)
    for key, record in report["pairs"].items():
        if not record["introduced"]:
            continue
        left, right = key.split(" / ")
        pairs = [
            pair
            for sample in record["introduced_samples"]
            for pair in sample["triangle_pairs"]
        ]
        patch = {
            "a": left,
            "b": right,
            "triangles_a": [],
            "triangles_b": [],
            "reason": f"{record['introduced']} newly intersecting pair poses",
            "source_trace": report["scenario"],
        }
        for axis, mesh_name, field in (
            (0, left, "triangles_a"),
            (1, right, "triangles_b"),
        ):
            indices = sorted({pair[axis] for pair in pairs})
            xyz, faces = worldskin(data["meshes"][mesh_name], ids, tf)
            faces = np.asarray(faces)
            rounded = np.round(xyz[0, faces] * 20000).astype(int)
            shared_vertices = {tuple(v) for i in indices for v in rounded[i]}
            chosen = sorted(
                set(indices)
                | {
                    i
                    for i, tri in enumerate(rounded)
                    if sum(tuple(v) in shared_vertices for v in tri) >= 2
                }
            )
            for i in chosen:
                patch[field].append(
                    {
                        "index": int(i),
                        "vertices": [
                            weighted_point(data["meshes"][mesh_name], int(k), names)
                            for k in faces[i]
                        ],
                    }
                )
            print(mesh_name, len(indices), len(chosen), chosen)
        patches.append(patch)
    doc["patches"] = patches
    probes.write_text(json.dumps(doc, indent=2) + "\n")


if __name__ == "__main__":
    main()
