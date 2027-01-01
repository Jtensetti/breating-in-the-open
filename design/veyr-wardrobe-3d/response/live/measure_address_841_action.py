"""Measure 841's exported chest reach and bell clearances from paired poses.

This is a discrete 60 Hz measurement of geometry that exists in the GLB.  It
does not infer continuous cloth collision, sound, force or a physical bell
simulation.  The companion full-pair BVH audit checks introduced intersections.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "3c80e6b50bc51c212b37ce9b1d9ba9ef615ddf02f6f27c127daf58995681fb2f"


def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "841" and data["sha"] == SHA
    samples = data["samples"]
    action = np.asarray([i for i, row in enumerate(samples) if row[0] == "action_841_address"])
    assert len(action) == 129 and np.array_equal(action, np.arange(129))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    bone_names = {row["name"]: i for i, row in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(samples) * 2, len(ids), 3, 4
    )
    authored, live = action * 2, action * 2 + 1
    names = [
        "Hollow presentation bell", "Hanging clapper", "Bear head and ruff",
        "Offset front and chest", "Left inset collar", "Left paw",
    ]
    meshes = {n: worldskin(data["meshes"][n], ids, transforms)[0] for n in names}
    left = transforms[authored, bone_names["hand.L"], :, 3]
    right = transforms[authored, bone_names["hand.R"], :, 3]
    reach_frame = int(left[:, 0].argmin())

    states = {}
    for label, rows in (("authored", authored), ("live", live)):
        bell_head = nearest(meshes["Hollow presentation bell"][rows], meshes["Bear head and ruff"][rows])
        bell_chest = nearest(meshes["Hollow presentation bell"][rows], meshes["Offset front and chest"][rows])
        bell_collar = nearest(meshes["Hollow presentation bell"][rows], meshes["Left inset collar"][rows])
        clapper_head = nearest(meshes["Hanging clapper"][rows], meshes["Bear head and ruff"][rows])
        paw_bell = nearest(meshes["Left paw"][rows], meshes["Hollow presentation bell"][rows])
        states[label] = {
            "bell_to_head_min_mm": float(bell_head.min()),
            "bell_to_chest_min_mm": float(bell_chest.min()),
            "bell_to_left_collar_min_mm": float(bell_collar.min()),
            "clapper_to_head_min_mm": float(clapper_head.min()),
            "reaching_paw_to_bell_min_mm": float(paw_bell.min()),
        }

    bell_delta = np.linalg.norm(
        meshes["Hollow presentation bell"][live] - meshes["Hollow presentation bell"][authored], axis=2
    ).max() * 1000.0
    clapper_delta = np.linalg.norm(
        meshes["Hanging clapper"][live] - meshes["Hanging clapper"][authored], axis=2
    ).max() * 1000.0
    left_excursion = np.ptp(left, axis=0) * 1000.0
    right_excursion = np.ptp(right, axis=0) * 1000.0
    accepted = (
        left_excursion[0] > 400.0
        and right_excursion[0] < 50.0
        and states["live"]["bell_to_head_min_mm"] > 150.0
        and states["live"]["bell_to_chest_min_mm"] > 25.0
        and states["live"]["reaching_paw_to_bell_min_mm"] > 40.0
        and bell_delta > 0.1
        and clapper_delta > bell_delta
    )
    report = {
        "id": "841", "source_sha256": data["sha"], "clip": "action_841_address",
        "samples": int(len(action)), "sample_rate_hz": 60,
        "chest_reach": {
            "reaching_hand": "left", "closest_to_midline_frame": reach_frame,
            "left_hand_xyz_excursion_mm": left_excursion.tolist(),
            "right_hand_xyz_excursion_mm": right_excursion.tolist(),
        },
        "states": states,
        "maximum_live_bell_vertex_delta_mm": float(bell_delta),
        "maximum_live_clapper_vertex_delta_mm": float(clapper_delta),
        "accepted": bool(accepted),
        "limits": [
            "Nearest-vertex gaps do not prove continuous surface clearance between 60 Hz samples.",
            "The clapper and bell intentionally overlap in the authored assembly; the BVH audit treats authored contacts as baseline rather than inventing separation.",
            "The rigid bell joint uses bounded additive rotation; the metal mesh is not deformed and no acoustic response is claimed.",
            "The full-pair audit, not these descriptive distances, is authoritative for introduced sampled intersections.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    if not accepted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
