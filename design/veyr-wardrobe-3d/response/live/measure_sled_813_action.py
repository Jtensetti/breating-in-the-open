"""Measure 813's authored sled action, toggle grip, seat pad and tail opening.

Uses actual Godot CPU-skinned vertices from an accepted live trace. There is no
sledge or mitten mesh in the GLB, so those literal contacts are not inferred.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def bone(data, name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)


def hips_local(points, transforms):
    basis = transforms[:, :, :3]
    origin = transforms[:, :, 3]
    return np.asarray([np.linalg.solve(r, (p - t).T).T for p, r, t in zip(points, basis, origin)])


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "813"
    assert data["sha"] == "6b53515525ddc0f723c578d7cb30c4a7bf1da16ea065ad5379700c9bc556a338"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(data["samples"]) * 2, len(ids), 3, 4)
    action = np.asarray([i for i, sample in enumerate(data["samples"]) if sample[0] == "action_813_sled"])
    # The imported action has 129 discrete 60 Hz samples in the Godot trace.
    # Do not infer this from Blender's source-action frame range: the trace is
    # the exact lifecycle input audited below.
    assert len(action) == 129
    authored = action * 2
    live = authored + 1
    meshes = {
        name: worldskin(data["meshes"][name], ids, tf)[0]
        for name in [
            "Left paw", "Right paw", "Seat reinforcement", "Sled tail",
            "Rear brace", "Toggle placket", "Wood toggle 425",
            "Wood toggle 517", "Wood toggle 602",
        ]
    }
    assert np.array_equal(meshes["Seat reinforcement"][authored], meshes["Seat reinforcement"][live])
    assert np.array_equal(meshes["Toggle placket"][authored], meshes["Toggle placket"][live])
    for name in ("Wood toggle 425", "Wood toggle 517", "Wood toggle 602"):
        assert np.array_equal(meshes[name][authored], meshes[name][live])

    hips_tf = tf[authored, ids[bone(data, "hips")]]
    seat_local = hips_local(meshes["Seat reinforcement"][authored], hips_tf)
    seat_extent = (seat_local.max(1) - seat_local.min(1)) * 1000
    seat_centroid = seat_local.mean(1) * 1000
    depth = seat_extent[:, 1]
    thickness_change = (depth - depth[0])
    padding_tf = tf[authored, ids[bone(data, "SeatPadding")], :, :3]
    singular = np.linalg.svd(padding_tf, compute_uv=False)
    relative_scale = singular / singular[0]

    toggles = {}
    paw_names = ("Left paw", "Right paw")
    for name in ("Wood toggle 425", "Wood toggle 517", "Wood toggle 602"):
        xyz = meshes[name][authored]
        extent = (xyz.max(1) - xyz.min(1)) * 1000
        nearest = {}
        for paw in paw_names:
            gap = np.asarray([
                cKDTree(toggle).query(hand, k=1)[0].min() * 1000
                for toggle, hand in zip(xyz, meshes[paw][authored])
            ])
            nearest[paw] = {
                "minimum_vertex_clearance_mm": float(gap.min()),
                "nearest_frame": int(data["samples"][action[int(gap.argmin())]][1]),
            }
        toggles[name] = {
            "maximum_dimension_mm": float(extent.max()),
            "minimum_dimension_mm": float(extent.min()),
            "mean_dimensions_mm": [float(x) for x in extent.mean(0)],
            "nearest_paw": nearest,
        }

    tail = meshes["Sled tail"][live]
    seat = meshes["Seat reinforcement"][live]
    brace = meshes["Rear brace"][live]
    tail_seat = np.asarray([cKDTree(s).query(t, k=1)[0].min() * 1000 for t, s in zip(tail, seat)])
    tail_brace = np.asarray([cKDTree(s).query(t, k=1)[0].min() * 1000 for t, s in zip(tail, brace)])
    tail_centroid_local = hips_local(tail, hips_tf).mean(1) * 1000
    seat_bounds = np.stack((seat_local.min(1), seat_local.max(1)), axis=1) * 1000
    lateral_margin = np.minimum(
        tail_centroid_local[:, 0] - seat_bounds[:, 0, 0],
        seat_bounds[:, 1, 0] - tail_centroid_local[:, 0],
    )

    result = {
        "id": "813",
        "source_sha256": data["sha"],
        "clip": "action_813_sled",
        "frames": int(len(action)),
        "toggle_grip_proxy": {
            "toggles": toggles,
            "interpretation": "Actual toggle size and discrete paw-to-toggle vertex clearance; no mitten mesh is present.",
        },
        "seat_reinforcement": {
            "depth_mm_at_start": float(depth[0]),
            "minimum_depth_mm": float(depth.min()),
            "minimum_depth_frame": int(data["samples"][action[int(depth.argmin())]][1]),
            "maximum_depth_change_from_start_mm": float(np.abs(thickness_change).max()),
            "maximum_centroid_rearward_change_mm": float((seat_centroid[:, 1] - seat_centroid[0, 1]).max()),
            "seatpadding_relative_principal_scale_min": float(relative_scale.min()),
            "seatpadding_relative_principal_scale_max": float(relative_scale.max()),
            "additive_vertex_delta_mm": 0.0,
        },
        "tail_opening": {
            "minimum_tail_to_seat_reinforcement_clearance_mm": float(tail_seat.min()),
            "minimum_tail_to_rear_brace_clearance_mm": float(tail_brace.min()),
            "minimum_tail_centroid_lateral_margin_inside_seat_bounds_mm": float(lateral_margin.min()),
            "sample_count": int(len(action)),
        },
        "limits": [
            "The GLB contains no sledge or mitten mesh.",
            "Seat depth and principal scale are discrete authored-pose measurements, not pressure simulation.",
            "Tail clearance is discrete live vertex sampling, not continuous collision.",
        ],
    }
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

