"""Measure plate 832's exported strike, cuffs and apron from a paired capture.

The GLB contains no hammer mesh. Consequently the moving right paw is a
trajectory proxy only: this script does not claim hammer-head/off-hand
clearance. The full named-pair triangle audit covers the meshes that exist.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "44633ae6f652f30deae946188f1cc7f1c8e9690f70ef6997d8908c5e63e43777"


def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "832" and data["sha"] == SHA
    samples = data["samples"]
    action = np.asarray([i for i, row in enumerate(samples) if row[0] == "action_832_strike"])
    assert len(action) == 129 and np.array_equal(action, np.arange(129))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    bone_names = {row["name"]: i for i, row in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(samples) * 2, len(ids), 3, 4
    )
    authored = action * 2
    live = authored + 1
    required = [
        "Left paw", "Right paw", "Left lacing", "Right lacing",
        "Left forge sleeve", "Right forge sleeve", "Hammer apron",
        "Left apron return", "Right apron return",
    ]
    meshes = {name: worldskin(data["meshes"][name], ids, transforms)[0] for name in required}
    right_hand = transforms[authored, bone_names["hand.R"], :, 3]
    left_hand = transforms[authored, bone_names["hand.L"], :, 3]
    bottom = int(right_hand[:, 2].argmin())
    top = int(right_hand[:, 2].argmax())

    states = {}
    for label, rows in (("authored", authored), ("live", live)):
        cuffs = {}
        for side in ("Left", "Right"):
            paw = meshes[f"{side} paw"][rows]
            lacing = meshes[f"{side} lacing"][rows]
            sleeve = meshes[f"{side} forge sleeve"][rows]
            paw_lacing = nearest(paw, lacing)
            paw_sleeve = nearest(paw, sleeve)
            cuffs[side.lower()] = {
                "paw_to_lacing_range_mm": [float(paw_lacing.min()), float(paw_lacing.max())],
                "paw_to_sleeve_range_mm": [float(paw_sleeve.min()), float(paw_sleeve.max())],
            }
        right_paw = meshes["Right paw"][rows]
        left_paw = meshes["Left paw"][rows]
        paw_separation = nearest(right_paw, left_paw)
        hips = transforms[rows, bone_names["hips"], :, 3]
        left_return = meshes["Left apron return"][rows].mean(axis=1)
        right_return = meshes["Right apron return"][rows].mean(axis=1)
        return_midline = np.abs((left_return[:, 0] + right_return[:, 0]) * 0.5 - hips[:, 0]) * 1000.0
        states[label] = {
            "cuffs": cuffs,
            "right_paw_to_off_hand_range_mm": [float(paw_separation.min()), float(paw_separation.max())],
            "right_paw_to_off_hand_at_bottom_mm": float(paw_separation[bottom]),
            "apron_return_midline_error_mm": [float(return_midline.min()), float(return_midline.max())],
        }

    right_excursion = np.ptp(right_hand, axis=0) * 1000.0
    left_excursion = np.ptp(left_hand, axis=0) * 1000.0
    accepted = (
        right_excursion[2] > 500.0
        and states["live"]["right_paw_to_off_hand_at_bottom_mm"] > 800.0
        and states["live"]["cuffs"]["left"]["paw_to_lacing_range_mm"][1] < 20.0
        and states["live"]["cuffs"]["right"]["paw_to_lacing_range_mm"][1] < 20.0
        and states["live"]["apron_return_midline_error_mm"][1] < 0.5
    )
    report = {
        "id": "832",
        "source_sha256": data["sha"],
        "clip": "action_832_strike",
        "samples": int(len(action)),
        "strike_proxy": {
            "moving_hand": "right",
            "bottom_frame": bottom,
            "top_frame": top,
            "right_hand_xyz_excursion_mm": right_excursion.tolist(),
            "left_hand_xyz_excursion_mm": left_excursion.tolist(),
        },
        "states": states,
        "accepted": bool(accepted),
        "limits": [
            "The accepted GLB has no hammer mesh; right-paw motion is only a trajectory proxy.",
            "No hammer-head/off-hand or hammer/workpiece clearance is claimed.",
            "Cuff fit uses nearest sampled vertices and does not prove continuous seam tension.",
            "Apron centring uses the left/right return centroids about the imported hips origin.",
            "All measurements are discrete 60 Hz CPU-skinned samples.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    if not accepted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
