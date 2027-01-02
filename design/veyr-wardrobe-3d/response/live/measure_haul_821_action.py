"""Measure ID 821's authored hand-over-hand haul and live gusset response.

This consumes the exact paired authored/live CPU-skinned Godot capture. It
does not infer pressure or airflow: the gusset opening is a geometric span
proxy and the brass fixing test is a mesh-to-sleeve proximity check.
"""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "f70f2488b7323f4542d1169ccd0cbad4f271402a219b6919580a96d90e7268ac"


def nearest_series(a, b):
    """Minimum vertex-to-vertex distance for each paired pose, in mm."""
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "821" and data["sha"] == SHA
    ids = {bone["index"]: i for i, bone in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray(
        [i for i, sample in enumerate(data["samples"]) if sample[0] == "action_821_haul"],
        dtype=np.int64,
    )
    assert len(action) == 129
    authored = action * 2
    live = authored + 1

    result = {
        "id": "821",
        "source_sha256": data["sha"],
        "clip": "action_821_haul",
        "frames": int(len(action)),
        "sample_rate_hz": 60,
        "sides": {},
    }
    peak_frames = {}
    for side in ("Left", "Right"):
        names = {
            "paw": f"{side} paw",
            "gusset": f"{side} pleated ventilation gusset",
            "stud": f"{side} gusset stud",
            "sleeve": f"{side} work sleeve",
        }
        meshes = {
            key: worldskin(data["meshes"][name], ids, transforms)[0]
            for key, name in names.items()
        }
        paw_authored = meshes["paw"][authored]
        paw_height = paw_authored[:, :, 2].mean(axis=1)
        raised = int(paw_height.argmax())
        lowered = int(paw_height.argmin())
        raised_frame = int(data["samples"][action[raised]][1])
        lowered_frame = int(data["samples"][action[lowered]][1])
        peak_frames[side] = raised_frame

        gusset_authored = meshes["gusset"][authored]
        gusset_live = meshes["gusset"][live]
        authored_span = np.ptp(gusset_authored[:, :, 0], axis=1) * 1000.0
        live_span = np.ptp(gusset_live[:, :, 0], axis=1) * 1000.0
        live_delta = np.linalg.norm(gusset_live - gusset_authored, axis=2) * 1000.0

        stud_authored = meshes["stud"][authored]
        stud_live = meshes["stud"][live]
        sleeve_authored = meshes["sleeve"][authored]
        sleeve_live = meshes["sleeve"][live]
        stud_to_sleeve_authored = nearest_series(stud_authored, sleeve_authored)
        stud_to_sleeve_live = nearest_series(stud_live, sleeve_live)

        side_result = {
            "paw_reach": {
                "raised_frame": raised_frame,
                "lowered_frame": lowered_frame,
                "vertical_excursion_mm": float((paw_height.max() - paw_height.min()) * 1000.0),
            },
            "gusset_lateral_span": {
                "authored_raised_mm": float(authored_span[raised]),
                "authored_lowered_mm": float(authored_span[lowered]),
                "authored_opening_gain_mm": float(authored_span[raised] - authored_span[lowered]),
                "live_raised_mm": float(live_span[raised]),
                "live_lowered_mm": float(live_span[lowered]),
                "live_opening_gain_mm": float(live_span[raised] - live_span[lowered]),
                "maximum_authored_to_live_vertex_delta_mm": float(live_delta.max()),
            },
            "brass_sleeve_fastening": {
                "authored_nearest_range_mm": [
                    float(stud_to_sleeve_authored.min()),
                    float(stud_to_sleeve_authored.max()),
                ],
                "live_nearest_range_mm": [
                    float(stud_to_sleeve_live.min()),
                    float(stud_to_sleeve_live.max()),
                ],
                "maximum_authored_to_live_stud_vertex_delta_mm": float(
                    np.linalg.norm(stud_live - stud_authored, axis=2).max() * 1000.0
                ),
            },
        }
        assert side_result["paw_reach"]["vertical_excursion_mm"] > 90.0
        assert side_result["gusset_lateral_span"]["authored_opening_gain_mm"] > 10.0
        assert side_result["gusset_lateral_span"]["live_opening_gain_mm"] > 10.0
        assert side_result["brass_sleeve_fastening"]["authored_nearest_range_mm"][1] < 4.0
        assert side_result["brass_sleeve_fastening"]["live_nearest_range_mm"][1] < 4.0
        assert side_result["brass_sleeve_fastening"]["maximum_authored_to_live_stud_vertex_delta_mm"] == 0.0
        result["sides"][side.lower()] = side_result

    phase = abs(peak_frames["Left"] - peak_frames["Right"])
    result["hand_over_hand"] = {
        "left_raised_frame": peak_frames["Left"],
        "right_raised_frame": peak_frames["Right"],
        "peak_frame_separation": int(phase),
        "peak_separation_seconds": float(phase / 60.0),
        "interpretation": "opposite hands peak on alternating reaches",
    }
    assert 55 <= phase <= 70
    result["limits"] = [
        "Gusset opening is the world-X span of sampled mesh vertices, not an airflow or thermal measurement.",
        "Stud anchoring is checked as exact authored/live vertex preservation plus nearest sampled sleeve-vertex proximity.",
        "Nearest sampled vertices do not prove continuous seam contact between triangles.",
        "The action is sampled at 60 Hz; unsampled instants are not covered.",
    ]
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
