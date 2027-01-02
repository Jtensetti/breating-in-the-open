"""Add exactly the observed S108 shell candidate triangles.

The source is an exact full-pair BVH report from the same imported rig.  This
does not waive a contact: it turns the observed local triangles into runtime
guards, after which the complete trace is captured and audited again.
"""
from pathlib import Path
import json, sys

import numpy as np

from fit_weather_probes_S108_hostess import weighted_point
from audit_hair_stress import worldskin


def main():
    capture, audit, probes = map(Path, sys.argv[1:])
    data = json.loads(capture.read_text())
    report = json.loads(audit.read_text())
    doc = json.loads(probes.read_text())
    assert data["sha"] == report["sha256"] == doc["sha"]
    assert data["id"] == report["id"] == doc["id"] == "S108"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    names = {b["index"]: b["name"] for b in data["bones"]}
    tf = np.fromfile(capture.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )[::2]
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
        # Add exact vertex-pair guards around every observed triangle pair.
        # They retain 90% of the minimum authored separation across all clips.
        ga,fa=worldskin(data["meshes"][left],ids,tf)
        gb,fb=worldskin(data["meshes"][right],ids,tf)
        seen={(row[0],row[1],int(row[2]),int(row[3])) for row in doc["probes"]}
        added=0
        for ia,ib in sorted(set(map(tuple,pairs))):
            for va in fa[ia]:
                for vb in fb[ib]:
                    key=(left,right,int(va),int(vb))
                    if key in seen:continue
                    dist=float(np.linalg.norm(ga[:,va]-gb[:,vb],axis=1).min())
                    if dist<=.0001:continue
                    doc["probes"].append([left,right,int(va),int(vb),round(dist*.9,7),weighted_point(data["meshes"][left],int(va),names),weighted_point(data["meshes"][right],int(vb),names),dist])
                    seen.add(key);added+=1
        print("added local point guards",left,right,added)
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
            xyz, faces = worldskin(data["meshes"][mesh_name], ids, tf[:1])
            faces = np.asarray(faces)
            chosen = indices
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
        # This writes an experimental point-guard set for the retained rejected
        # investigation only. It did not reconcile Blender's centre-seam BVH
        # contacts with Godot's coplanar primitive, so no triangle cross-product
        # is installed and the accepted controller does not own the shell.
    doc["patches"] = patches
    probes.write_text(json.dumps(doc, indent=2) + "\n")


if __name__ == "__main__":
    main()
