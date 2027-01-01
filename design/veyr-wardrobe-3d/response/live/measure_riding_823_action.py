"""Measure plate 823's authored riding lean and guarded live sash response.

The measurement uses actual Godot CPU-skinned vertices from an accepted trace.
It distinguishes the two decorative red-horse meshes from a physical mount:
the GLB contains no horse body, saddle or reins.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def bone(data, name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)


def local_points(points, transforms):
    basis = transforms[:, :, :3]
    origin = transforms[:, :, 3]
    return np.asarray([np.linalg.solve(r, (p - t).T).T for p, r, t in zip(points, basis, origin)])


def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000 for x, y in zip(a, b)])


def result_min(values, samples, action):
    i = int(values.argmin())
    return {"minimum_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def bone_weight_mask(mesh, bone_index, threshold=.2):
    result = []
    for surface in mesh["surfaces"]:
        count = len(surface["vertices"]) // 3
        joints = np.asarray(surface["joint"]).reshape(count, -1)
        weights = np.asarray(surface["weight"]).reshape(count, -1)
        bound = np.asarray([mesh["bones"][i] for i in joints.flat]).reshape(joints.shape)
        result.extend(np.where(bound == bone_index, weights, 0).sum(1) > threshold)
    return np.asarray(result)


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "823"
    assert data["sha"] == "ff093b3dcc52419c61073211da898122944eca615c1c19e0a4d49a19983ae8be"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(data["samples"]) * 2, len(ids), 3, 4)
    action = np.asarray([i for i, sample in enumerate(data["samples"]) if sample[0] == "action_823_lean"])
    assert len(action) > 40
    authored = action * 2
    live = authored + 1
    names = [
        "Cloth girdle", "Side knot", "Long tie", "Short tie", "Short tawny tail",
        "Left riding skirt", "Right riding skirt", "Left red horse", "Right red horse",
        "Oak toggle 495", "Oak toggle 563", "Oak toggle 635",
    ]
    meshes = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}

    assert np.array_equal(meshes["Cloth girdle"][authored], meshes["Cloth girdle"][live])
    assert np.array_equal(meshes["Side knot"][authored], meshes["Side knot"][live])
    for name in ("Oak toggle 495", "Oak toggle 563", "Oak toggle 635"):
        assert np.array_equal(meshes[name][authored], meshes[name][live])

    hips_tf = tf[authored, ids[bone(data, "hips")]]
    girdle_local = local_points(meshes["Cloth girdle"][authored], hips_tf)
    waist_index = bone(data, "WaistFold")
    waist_mask = bone_weight_mask(data["meshes"]["Cloth girdle"], waist_index)
    assert int(waist_mask.sum()) == 142
    weighted_girdle = girdle_local[:, waist_mask]
    weighted_extent = (weighted_girdle.max(1) - weighted_girdle.min(1)) * 1000
    # The authored WaistFold scale compresses its weighted band along local
    # axis 1; unweighted outer girdle vertices intentionally retain the full
    # garment AABB and are excluded from this local deformation measurement.
    compression_extent = weighted_extent[:, 1]
    weighted_displacement = np.linalg.norm(weighted_girdle - weighted_girdle[0], axis=2) * 1000
    waist_basis = tf[authored, ids[waist_index], :, :3]
    singular = np.linalg.svd(waist_basis, compute_uv=False)
    relative_scale = singular / singular[0]

    knot_local = local_points(meshes["Side knot"][authored], hips_tf)
    knot_centroid = knot_local.mean(1) * 1000
    knot_toggle = {}
    tie_toggle = {}
    for toggle in ("Oak toggle 495", "Oak toggle 563", "Oak toggle 635"):
        knot_gap = nearest(meshes["Side knot"][authored], meshes[toggle][authored])
        knot_toggle[toggle] = result_min(knot_gap, data["samples"], action)
        tie_toggle[toggle] = {}
        for tie in ("Long tie", "Short tie"):
            a = nearest(meshes[tie][authored], meshes[toggle][authored])
            l = nearest(meshes[tie][live], meshes[toggle][live])
            tie_toggle[toggle][tie] = {
                "authored": result_min(a, data["samples"], action),
                "live": result_min(l, data["samples"], action),
            }

    tail = meshes["Short tawny tail"][live]
    opening = np.concatenate([
        meshes["Left riding skirt"][live], meshes["Right riding skirt"][live],
        meshes["Left red horse"][live], meshes["Right red horse"][live],
    ], axis=1)
    tail_gap = nearest(tail, opening)

    minimum_frame_i = int(compression_extent.argmin())
    result = {
        "id": "823",
        "source_sha256": data["sha"],
        "clip": "action_823_lean",
        "frames": int(len(action)),
        "girdle_compression": {
            "waistfold_weighted_vertex_count": int(waist_mask.sum()),
            "compression_axis_extent_mm_at_start": float(compression_extent[0]),
            "minimum_compression_axis_extent_mm": float(compression_extent.min()),
            "minimum_depth_frame": int(data["samples"][action[minimum_frame_i]][1]),
            "maximum_extent_reduction_from_start_mm": float(max(0.0, compression_extent[0] - compression_extent.min())),
            "maximum_weighted_vertex_displacement_from_start_mm": float(weighted_displacement.max()),
            "maximum_mean_weighted_vertex_displacement_from_start_mm": float(weighted_displacement.mean(1).max()),
            "waistfold_relative_principal_scale_min": float(relative_scale.min()),
            "waistfold_relative_principal_scale_max": float(relative_scale.max()),
            "additive_vertex_delta_mm": 0.0,
        },
        "side_knot": {
            "minimum_lateral_centroid_offset_from_hips_mm": float(np.abs(knot_centroid[:, 0]).min()),
            "toggle_clearance": knot_toggle,
            "additive_vertex_delta_mm": 0.0,
        },
        "tie_to_toggle_clearance": tie_toggle,
        "tail_opening": {
            **result_min(tail_gap, data["samples"], action),
            "comparison": "live tail vertices against both riding skirts and both decorative red-horse meshes",
        },
        "mount_geometry": {
            "physical_horse_mesh": False,
            "saddle_mesh": False,
            "rein_mesh": False,
            "decorative_red_horse_meshes": ["Left red horse", "Right red horse"],
        },
        "limits": [
            "The GLB contains no physical horse, saddle or reins; seated support/contact is not verified.",
            "Girdle compression is authored WaistFold deformation, not pressure simulation.",
            "Clearances are discrete 60 Hz vertex samples, not continuous collision.",
        ],
    }
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
