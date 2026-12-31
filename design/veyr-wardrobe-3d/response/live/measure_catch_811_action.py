"""Measure ID 811's authored rescue catch and protected live harness geometry.

The plate asks for padded cloth to settle beneath the load webbing while the
rear brass ring keeps its diameter.  This uses the actual 129 sampled action
poses from the Godot CPU-skinned gust trace.  The cloth result is reported as
a discrete vertex-surface separation proxy, not pressure or soft-body force.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "10f5ee00ae434cb87489f765bcfb732fef71ddfbbb45779d70614076b93b45ba"


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "811" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray(
        [i for i, sample in enumerate(data["samples"]) if sample[0] == "action_811_catch"],
        dtype=np.int64,
    )
    assert len(action) == 129
    authored = action * 2
    live = authored + 1

    names = (
        "Broad padded shoulders and body",
        "Shoulder webbing",
        "Brass rescue ring",
    )
    meshes = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}
    body = meshes[names[0]][authored]
    web = meshes[names[1]][authored]
    ring = meshes[names[2]][authored]

    # Actual webbing-vertex to padded-body-vertex separations.  We retain a
    # robust median plus the nearest point: the latter alone is too sensitive
    # to one vertex pair and does not describe the broad padded region.
    gaps = []
    for padded, straps in zip(body, web):
        nearest = cKDTree(padded).query(straps, k=1)[0] * 1000.0
        gaps.append(
            [nearest.min(), np.percentile(nearest, 5), np.median(nearest), nearest.mean()]
        )
    gaps = np.asarray(gaps)
    load = int(gaps[:, 2].argmin())
    load_frame = int(data["samples"][action[load]][1])

    # Maximum actual vertex-pair distance is independent of ring orientation
    # and thus measures diameter/shape rather than its rigid catch motion.
    ring_diameter = np.asarray([pdist(vertices).max() * 1000.0 for vertices in ring])
    paired_ring_delta = (
        np.linalg.norm(
            meshes[names[2]][authored] - meshes[names[2]][live], axis=2
        ).max()
        * 1000.0
    )

    result = {
        "id": "811",
        "source_sha256": data["sha"],
        "clip": "action_811_catch",
        "frames": int(len(action)),
        "load_pose": {
            "frame": load_frame,
            "selection": "minimum median shoulder-webbing to padded-body vertex separation",
        },
        "padded_cloth_beneath_webbing": {
            "start_nearest_separation_mm": float(gaps[0, 0]),
            "minimum_nearest_separation_mm": float(gaps[:, 0].min()),
            "nearest_separation_reduction_at_load_mm": float(gaps[0, 0] - gaps[load, 0]),
            "start_median_separation_mm": float(gaps[0, 2]),
            "minimum_median_separation_mm": float(gaps[:, 2].min()),
            "median_separation_reduction_at_load_mm": float(gaps[0, 2] - gaps[load, 2]),
            "start_mean_separation_mm": float(gaps[0, 3]),
            "mean_separation_reduction_at_load_mm": float(gaps[0, 3] - gaps[load, 3]),
            "webbing_vertices_per_pose": int(web.shape[1]),
            "padded_body_vertices_per_pose": int(body.shape[1]),
        },
        "brass_rescue_ring": {
            "maximum_vertex_pair_diameter_at_start_mm": float(ring_diameter[0]),
            "minimum_diameter_over_action_mm": float(ring_diameter.min()),
            "maximum_diameter_over_action_mm": float(ring_diameter.max()),
            "diameter_range_over_action_mm": float(np.ptp(ring_diameter)),
            "diameter_change_at_load_from_start_mm": float(ring_diameter[load] - ring_diameter[0]),
            "maximum_authored_to_live_vertex_delta_mm": float(paired_ring_delta),
        },
        "limits": [
            "Cloth flattening is a discrete 60 Hz vertex-separation proxy, not a pressure or soft-body simulation.",
            "The ring diameter is the maximum sampled mesh-vertex pair distance; it is orientation independent.",
            "The live controller intentionally leaves padded body, webbing, and brass ring authored-only.",
        ],
    }
    # Plate-specific acceptance: a broad separation reduction is present, the
    # ring remains geometrically rigid, and live response cannot alter it.
    assert result["padded_cloth_beneath_webbing"]["median_separation_reduction_at_load_mm"] > 2.0
    assert result["padded_cloth_beneath_webbing"]["nearest_separation_reduction_at_load_mm"] > 4.0
    assert result["brass_rescue_ring"]["diameter_range_over_action_mm"] < 0.001
    assert result["brass_rescue_ring"]["maximum_authored_to_live_vertex_delta_mm"] == 0.0
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
