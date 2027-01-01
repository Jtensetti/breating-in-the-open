"""Correlate V104's actual 60 Hz live capture with its authored action record.

This is discrete CPU-skinning evidence. It does not claim continuous cloth,
optical transmission, alpha sorting, GPU rendering, or hardware performance.
"""
from pathlib import Path
import json, sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

OWNED = ["panel.L", "hem.L", "panel.R", "hem.R", "rear.L", "edge.L", "rear.R", "edge.R"]
MOVING = ["Left seam", "Left translucent shell", "Right seam", "Right translucent shell"]
HASHES = {
    "source_head": "17d3e3069f931eb0e1583908a080d3dc44941dd4",
    "rigged_glb_sha256": "077b3750d2900c73f576044292c9f5f1fec306b83e87b9a82507725c7a9a0be3",
    "model_source_sha256": "cda957805c5e8d560ebfd360549a983ea898064848ca21200496295bf8d7bce5",
    "concept_sha256": "6032ad836744467a8cc8b3f3dbc5ccecd224a629c9068b17cdd8d1046dc4019e",
    "pose_record_sha256": "e0afff862b7de01c117074512444dd3a7e9bc5ed000942ec37dbe2866fed36ce",
    "pose_sheet_sha256": "1e1a6bc144efd4904856330f47e9709c084f0ea458ebedcf246340ebd7a92184",
}

def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 3:
        raise SystemExit("capture.json pose.json output.json")
    capture_path, pose_path, out_path = map(Path, args)
    d = json.loads(capture_path.read_text())
    pose = json.loads(pose_path.read_text())
    assert d["sha"] == HASHES["rigged_glb_sha256"]
    samples = d["samples"]
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    tf = np.fromfile(capture_path.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    action_indices = [i for i, row in enumerate(samples) if row[0] == "action_V104_signal"]
    paired = np.ravel([[i * 2, i * 2 + 1] for i in action_indices])
    displacement = {}
    for name in MOVING:
        xyz, _ = worldskin(d["meshes"][name], ids, tf[paired])
        delta = np.linalg.norm(xyz[::2] - xyz[1::2], axis=2).max(1) * 1000.0
        displacement[name] = {"maximum_mm": float(delta.max()), "peak_capture_frame": int(np.argmax(delta)), "frames_over_1mm": int((delta > 1.0).sum())}
    work = pose["action_V104_signal"]["work_check"]
    ranges = work["ranges"]
    profile = d["profile"]
    stiff = profile["stiff_rain_shell"]
    silk = profile["silk_reference"]
    all_names = {b["name"] for b in d["bones"]}
    report = {
        "id": "V104", "title": "The Signal in the Fog", "source": HASHES,
        "clip": "action_V104_signal", "capture_frames_60hz": len(action_indices), "authored_work_frames_30hz": work["work_frame_count"],
        "ownership": {
            "live_owned_bones": OWNED, "all_owned_present": set(OWNED) <= all_names,
            "animator_owned_bones_checked": ["hips", "spine", "chest", "collar", "neck", "head", "hand.L", "hand.R"],
            "collar_and_mask_excluded_from_live_layer": "collar" not in OWNED and "head" not in OWNED,
            "moving_named_sections": MOVING, "other_named_sections_in_bvh_audit": d["parts"][d["moving_count"]:],
        },
        "plate_specific": {
            "front_collar_rise_m": ranges["collar_lift_m"], "head_down_degrees": ranges["down_deg"],
            "left_mask_sightline_obstructed_range": ranges["Left_obstructed"], "right_mask_sightline_obstructed_range": ranges["Right_obstructed"],
            "left_collar_gap_mm": [v * 1000 for v in ranges["Left_collar_gap_m"]], "right_collar_gap_mm": [v * 1000 for v in ranges["Right_collar_gap_m"]],
            "authored_shell_fold_degrees": ranges["shell_fold_deg"], "rear_cerise_behind_shell_fraction": ranges["rear_cerise_behind_shell"],
            "live_additive_named_section_displacement": displacement,
        },
        "stiff_corner_vs_silk": {
            "rain_shell_profile": {"map": stiff["map"], "flexibility": stiff["flexibility"], "damping": stiff["damping"]},
            "silk_reference_profile": {"map": silk["map"], "flexibility": silk["flexibility"], "damping": silk["damping"]},
            "flexibility_ratio_shell_to_silk": stiff["flexibility"] / silk["flexibility"],
            "interpretation": "The shell uses the bounded leather/stiff-panel response (four two-joint corner chains), not the silk profile. This is a response-coefficient distinction, not a physical textile measurement.",
        },
        "accepted": (len(action_indices) == 129 and work["work_frame_count"] == 65 and ranges["collar_lift_m"][1] >= 0.09 and ranges["down_deg"][1] >= 19.0 and ranges["Left_obstructed"] == [0, 0] and ranges["Right_obstructed"] == [0, 0] and ranges["rear_cerise_behind_shell"][0] >= 0.96 and max(v["maximum_mm"] for v in displacement.values()) > 10.0),
        "limits": [
            "Sightline, collar-gap, shell-fold and cerise-behind-shell values are authored discrete work-check metrics from the exact pinned pose record.",
            "The Blender audit establishes sampled triangle overlap state, not continuous collision.",
            "The cerise fraction is a geometry visibility proxy; it does not validate alpha compositing or order-independent transparency.",
            "The live capture is CPU-skinned at 60 Hz and is not a GPU render or hardware-performance measurement.",
        ],
    }
    if not report["accepted"]:
        raise AssertionError(report)
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"accepted": True, "plate_specific": report["plate_specific"], "stiff_corner_vs_silk": report["stiff_corner_vs_silk"]}, indent=2))

if __name__ == "__main__":
    main()
