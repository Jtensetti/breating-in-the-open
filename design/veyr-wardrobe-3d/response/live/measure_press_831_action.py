"""Measure ID 831's authored bakery press and guarded sleeve response.

The GLB contains no worktop or dough.  This therefore measures the imported
paw reach, the sleeve vertical compression and exact preservation of the rigid
paws/cuffs.  It does not claim contact force, dough clearance or palm flatness.
"""
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "11288dc92ebf04577f1aeff61745201935308ab1df99e1b64b9bb8a31f38611d"


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "831" and data["sha"] == SHA
    ids = {bone["index"]: i for i, bone in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray(
        [i for i, sample in enumerate(data["samples"]) if sample[0] == "action_831_press"],
        dtype=np.int64,
    )
    assert len(action) == 129
    authored = action * 2
    live = authored + 1
    result = {
        "id": "831",
        "source_sha256": data["sha"],
        "clip": "action_831_press",
        "frames": int(len(action)),
        "sample_rate_hz": 60,
        "sides": {},
    }
    press_heights = {}
    press_frames = {}
    for side in ("Left", "Right"):
        names = {
            "paw": f"{side} paw",
            "cuff": f"{side} gathered cuff",
            "sleeve": f"{side} baker sleeve",
        }
        meshes = {
            key: worldskin(data["meshes"][name], ids, transforms)[0]
            for key, name in names.items()
        }
        paw_authored = meshes["paw"][authored]
        paw_live = meshes["paw"][live]
        cuff_authored = meshes["cuff"][authored]
        cuff_live = meshes["cuff"][live]
        sleeve_authored = meshes["sleeve"][authored]
        sleeve_live = meshes["sleeve"][live]

        # Godot import is Y-up and the baker faces towards +Z in this capture.
        # The press is therefore the maximum forward (+Z) paw reach.
        paw_centroid = paw_authored.mean(axis=1)
        paw_forward = paw_centroid[:, 2]
        press = int(paw_forward.argmax())
        release = int(paw_forward.argmin())
        press_frames[side] = int(data["samples"][action[press]][1])
        press_heights[side] = float(paw_centroid[press, 1] * 1000.0)

        authored_sep = np.linalg.norm(
            sleeve_authored.mean(axis=1) - cuff_authored.mean(axis=1), axis=1
        ) * 1000.0
        live_sep = np.linalg.norm(
            sleeve_live.mean(axis=1) - cuff_live.mean(axis=1), axis=1
        ) * 1000.0
        authored_span = np.ptp(sleeve_authored[:, :, 1], axis=1) * 1000.0
        live_span = np.ptp(sleeve_live[:, :, 1], axis=1) * 1000.0
        lower = paw_authored[press, :, 1]
        threshold = float(np.quantile(lower, 0.10))
        bottom = lower <= threshold
        side_result = {
            "paw_forward_press": {
                "press_frame": press_frames[side],
                "release_frame": int(data["samples"][action[release]][1]),
                "centroid_forward_excursion_mm": float(
                    (paw_forward[press] - paw_forward[release]) * 1000.0
                ),
                "press_centroid_height_mm": press_heights[side],
                "bottom_decile_vertex_count": int(bottom.sum()),
                "bottom_decile_vertical_range_mm": float(
                    (lower[bottom].max() - lower[bottom].min()) * 1000.0
                ),
            },
            "sleeve_compression_above_cuff": {
                "authored_press_separation_mm": float(authored_sep[press]),
                "authored_release_separation_mm": float(authored_sep[release]),
                "authored_centroid_separation_change_mm": float(authored_sep[press] - authored_sep[release]),
                "live_press_separation_mm": float(live_sep[press]),
                "live_release_separation_mm": float(live_sep[release]),
                "live_centroid_separation_change_mm": float(live_sep[press] - live_sep[release]),
                "authored_vertical_extent_reduction_mm": float(
                    authored_span[release] - authored_span[press]
                ),
                "live_vertical_extent_reduction_mm": float(
                    live_span[release] - live_span[press]
                ),
                "maximum_authored_to_live_sleeve_vertex_delta_mm": float(
                    np.linalg.norm(sleeve_live - sleeve_authored, axis=2).max() * 1000.0
                ),
            },
            "rigid_sections": {
                "maximum_paw_authored_to_live_delta_mm": float(
                    np.linalg.norm(paw_live - paw_authored, axis=2).max() * 1000.0
                ),
                "maximum_cuff_authored_to_live_delta_mm": float(
                    np.linalg.norm(cuff_live - cuff_authored, axis=2).max() * 1000.0
                ),
            },
        }
        assert side_result["paw_forward_press"]["centroid_forward_excursion_mm"] > 450.0
        assert side_result["sleeve_compression_above_cuff"]["authored_vertical_extent_reduction_mm"] > 45.0
        assert side_result["sleeve_compression_above_cuff"]["live_vertical_extent_reduction_mm"] > 45.0
        assert side_result["sleeve_compression_above_cuff"]["maximum_authored_to_live_sleeve_vertex_delta_mm"] > 1.0
        assert side_result["rigid_sections"]["maximum_paw_authored_to_live_delta_mm"] == 0.0
        assert side_result["rigid_sections"]["maximum_cuff_authored_to_live_delta_mm"] == 0.0
        result["sides"][side.lower()] = side_result

    result["paired_press"] = {
        "left_press_frame": press_frames["Left"],
        "right_press_frame": press_frames["Right"],
        "frame_separation": abs(press_frames["Left"] - press_frames["Right"]),
        "press_centroid_height_difference_mm": abs(
            press_heights["Left"] - press_heights["Right"]
        ),
    }
    assert result["paired_press"]["frame_separation"] == 0
    assert result["paired_press"]["press_centroid_height_difference_mm"] < 2.0
    result["limits"] = [
        "The imported GLB has no worktop or dough mesh, so worktop contact and dough clearance are not tested.",
        "Paw press uses maximum +Z forward reach in the Y-up Godot import; the bottom-decile Y range is descriptive and is not a palm-plane fit.",
        "Sleeve compression is the reduction in world-Y extent at forward press; centroid separation is recorded descriptively and is not pressure or fabric strain.",
        "The action is sampled at 60 Hz; unsampled instants are not covered.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
