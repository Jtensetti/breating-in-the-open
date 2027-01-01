"""Measure 833's cross-pocket action from paired Godot CPU-skinned geometry.

The pocket mouth is the upper connected boundary band of each named pocket.
This is a geometry proxy for the stitched opening: it does not simulate coins,
hand softness, seam force or continuous contact between the 60 Hz samples.
"""
from collections import Counter
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree, distance

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "e8dac18dd680d8d2e3e4923c8d1ad902433112517d405779909c9591ee315114"


def boundary(mesh):
    faces = []
    offset = 0
    for surface in mesh["surfaces"]:
        count = len(surface["vertices"]) // 3
        idx = np.asarray(surface["index"], dtype=np.int64).reshape(-1, 3) + offset
        faces.extend(idx.tolist())
        offset += count
    edges = Counter()
    for tri in faces:
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            edges[tuple(sorted((int(a), int(b))))] += 1
    return np.asarray([edge for edge, count in edges.items() if count == 1], dtype=np.int64)


def principal_spans(points):
    centred = points - points.mean(0)
    _, _, axes = np.linalg.svd(centred, full_matrices=False)
    projected = centred @ axes.T
    return np.sort((projected.max(0) - projected.min(0)) * 1000.0)


def principal_span(points):
    return float(principal_spans(points)[-1])


def nearest_series(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def mouth(mesh, xyz, authored_action):
    edges = boundary(mesh)
    boundary_vertices = np.unique(edges)
    rest = xyz[authored_action[0], boundary_vertices]
    threshold = np.quantile(rest[:, 2], 0.72)
    rim = boundary_vertices[rest[:, 2] >= threshold]
    assert len(rim) >= 8
    rim_edges = np.asarray([e for e in edges if e[0] in set(rim) and e[1] in set(rim)], dtype=np.int64)
    assert len(rim_edges) >= 4
    return rim, rim_edges


def frame_result(values, samples, action, fn):
    i = int(fn(values))
    return {"value_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "833" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray([i for i, row in enumerate(data["samples"]) if row[0] == "action_833_pockets"])
    assert len(action) == 129
    authored = action * 2
    live = authored + 1
    meshes = {
        name: worldskin(data["meshes"][name], ids, tf)[0]
        for name in ("Left coin pocket", "Right coin pocket", "Left paw", "Right paw")
    }
    result = {"id": "833", "source_sha256": data["sha"], "clip": "action_833_pockets", "frames": 129, "sample_rate_hz": 60, "cross_reaches": {}, "pockets": {}}
    reach_frames = {}
    for paw_side, pocket_side in (("Left", "Right"), ("Right", "Left")):
        pocket_name = pocket_side + " coin pocket"
        paw_name = paw_side + " paw"
        rim, _ = mouth(data["meshes"][pocket_name], meshes[pocket_name], authored)
        authored_gap = nearest_series(meshes[paw_name][authored], meshes[pocket_name][authored][:, rim])
        live_gap = nearest_series(meshes[paw_name][authored], meshes[pocket_name][live][:, rim])
        own_name = paw_side + " coin pocket"
        own_rim, _ = mouth(data["meshes"][own_name], meshes[own_name], authored)
        own_gap = nearest_series(meshes[paw_name][authored], meshes[own_name][authored][:, own_rim])
        minimum = int(live_gap.argmin())
        reach_frames[paw_side.lower()] = int(data["samples"][action[minimum]][1])
        result["cross_reaches"][paw_side.lower() + "_paw_to_" + pocket_side.lower() + "_pocket"] = {
            "authored_minimum": frame_result(authored_gap, data["samples"], action, np.argmin),
            "live_minimum": frame_result(live_gap, data["samples"], action, np.argmin),
            "own_side_minimum": frame_result(own_gap, data["samples"], action, np.argmin),
            "live_rim_clearance_change_at_closest_mm": float(live_gap[minimum] - authored_gap[minimum]),
        }
    for side in ("Left", "Right"):
        pocket_name = side + " coin pocket"
        paw_name = ("Right" if side == "Left" else "Left") + " paw"
        xyz = meshes[pocket_name]
        rim, rim_edges = mouth(data["meshes"][pocket_name], xyz, authored)
        authored_rim = xyz[authored][:, rim]
        live_rim = xyz[live][:, rim]
        opening_authored = np.asarray([principal_span(v) for v in authored_rim])
        opening_live = np.asarray([principal_span(v) for v in live_rim])
        # The longest paw axis includes wrist-to-claw length.  Admission is
        # governed by the middle principal span across the knuckle body.
        paw_span = np.asarray([principal_spans(v)[-2] for v in meshes[paw_name][authored]])
        authored_edges = np.linalg.norm(xyz[authored][:, rim_edges[:, 0]] - xyz[authored][:, rim_edges[:, 1]], axis=2) * 1000.0
        live_edges = np.linalg.norm(xyz[live][:, rim_edges[:, 0]] - xyz[live][:, rim_edges[:, 1]], axis=2) * 1000.0
        allowance = opening_live - paw_span
        result["pockets"][side.lower()] = {
            "rim_vertices": int(len(rim)),
            "stitched_boundary_edges": int(len(rim_edges)),
            "opening_principal_span_mm": [float(opening_live.min()), float(opening_live.max())],
            "opposite_paw_knuckle_principal_span_mm": [float(paw_span.min()), float(paw_span.max())],
            "minimum_geometric_width_allowance_mm": float(allowance.min()),
            "maximum_authored_to_live_opening_span_delta_mm": float(np.abs(opening_live - opening_authored).max()),
            "maximum_stitched_edge_length_change_mm": float(np.abs(live_edges - authored_edges).max()),
            "maximum_vertex_delta_mm": float(np.linalg.norm(xyz[live] - xyz[authored], axis=2).max() * 1000.0),
        }
        assert result["pockets"][side.lower()]["minimum_geometric_width_allowance_mm"] > 0.0
        assert result["pockets"][side.lower()]["maximum_stitched_edge_length_change_mm"] < 0.001
    result["alternating_reach"] = {
        "left_paw_closest_frame": reach_frames["left"],
        "right_paw_closest_frame": reach_frames["right"],
        "frame_separation": abs(reach_frames["left"] - reach_frames["right"]),
        "seconds": abs(reach_frames["left"] - reach_frames["right"]) / 60.0,
    }
    assert result["alternating_reach"]["frame_separation"] > 20
    result["limits"] = [
        "Pocket mouth is an upper boundary-band proxy selected from the actual mesh; semantic stitch tags are not exported.",
        "Positive geometric width allowance compares principal spans and does not prove a deformable paw can enter the full pocket volume.",
        "Clearances are vertex samples at 60 Hz and do not establish continuous triangle separation.",
        "The child rig, proportions, clothing cut and source GLB are not modified by this isolated controller trial.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
