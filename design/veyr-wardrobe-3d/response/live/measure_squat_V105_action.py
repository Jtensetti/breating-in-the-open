"""Independent 60 Hz check of V105's imported squat action.

Measurements come from the actual Godot GLB capture. The live crest pose is
compared with its paired authored pose; no source pose-report values are used
as measurements. Results are discrete kinematic/mesh evidence, not force,
continuous collision, GPU, hardware-performance or game-client evidence.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree


def axis_angle(a, b, axis=1):
    av, bv = a[:, :, axis], b[:, :, axis]
    dot = (av * bv).sum(1) / (np.linalg.norm(av, axis=1) * np.linalg.norm(bv, axis=1))
    return np.degrees(np.arccos(np.clip(dot, -1.0, 1.0)))


def mesh_gap_hits(a, b):
    ax, af = a
    bx, bf = b
    gaps, hits = [], []
    for i in range(len(ax)):
        gaps.append(float(cKDTree(bx[i]).query(ax[i])[0].min()))
        hits.append(bool(tree(ax[i], af).overlap(tree(bx[i], bf))))
    return np.array(gaps), hits


def rng(values, scale=1.0):
    values = np.asarray(values) * scale
    return [float(values.min()), float(values.max())]


def main():
    src, pose_record, dst = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(src.read_text())
    reference = json.loads(pose_record.read_text())["action_V105_points"]["work_check"]
    samples = d["samples"]
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    names = {b["name"]: b["index"] for b in d["bones"]}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    frames = [i for i, row in enumerate(samples) if row[0] == "action_V105_points"]
    assert len(frames) == 129 and [samples[i][1] for i in frames] == list(range(129))
    authored_rows = np.asarray(frames) * 2
    live_rows = authored_rows + 1
    authored, live = tf[authored_rows], tf[live_rows]

    knees, coils, heels = {}, {}, {}
    for side, label in (("L", "Left"), ("R", "Right")):
        thigh = authored[:, ids[names[f"thigh.{side}"]], :, :3]
        shin = authored[:, ids[names[f"shin.{side}"]], :, :3]
        knee = axis_angle(thigh, shin)
        knees[label] = {"range_degrees": rng(knee), "travel_degrees": float(knee.max() - knee.min())}

        foot_o = authored[:, ids[names[f"foot.{side}"]], :, 3]
        coil_o = authored[:, ids[names[f"coil.{side}"]], :, 3]
        spring_length = np.linalg.norm(coil_o - foot_o, axis=1)
        coils[label] = {
            "foot_to_coil_joint_range_mm": rng(spring_length, 1000.0),
            "sampled_compression_mm": float((spring_length.max() - spring_length.min()) * 1000.0),
        }

        shoe = worldskin(d["meshes"][f"{label} shoe"], ids, authored)
        sole = shoe[0][:, :, 2].min(1)
        heels[label] = {
            "lowest_vertex_range_m": rng(sole),
            "planted_plane_jitter_mm": float((sole.max() - sole.min()) * 1000.0),
            "reference_plane_m": float(np.median(sole)),
        }

    hip_z = authored[:, ids[names["hips"]], 2, 3]
    hip = {
        "captured_global_pose_z_range_m": rng(hip_z),
        "sampled_descent_mm": float((hip_z.max() - hip_z.min()) * 1000.0),
        "note": "The GLB skeleton-space rest offset cancels; descent is the imported hips global-pose travel.",
    }

    left_hand = worldskin(d["meshes"]["Left hand"], ids, authored)
    left_case = worldskin(d["meshes"]["Left tool case"], ids, authored)
    hand_gap, hand_hits = mesh_gap_hits(left_hand, left_case)
    reach = {
        "sections": ["Left hand", "Left tool case"],
        "minimum_sampled_vertex_gap_mm": float(hand_gap.min() * 1000.0),
        "minimum_gap_frame_60hz": int(hand_gap.argmin()),
        "maximum_sampled_vertex_gap_mm": float(hand_gap.max() * 1000.0),
        "triangle_intersection_frames": [i for i, hit in enumerate(hand_hits) if hit],
    }

    owned_bones = ["hips", "thigh.L", "shin.L", "foot.L", "coil.L", "hand.L",
                   "thigh.R", "shin.R", "foot.R", "coil.R", "hand.R"]
    bone_drift = {}
    for name in owned_bones:
        delta = np.abs(authored[:, ids[names[name]]] - live[:, ids[names[name]]])
        bone_drift[name] = float(delta.max())
    owned_sections = ["Left hand", "Left tool case", "Right hand", "Right tool case",
                      "Left shoe", "Right shoe", "Left heel coil", "Right heel coil",
                      "Left leg", "Right leg"]
    section_drift = {}
    for name in owned_sections:
        a = worldskin(d["meshes"][name], ids, authored)[0]
        b = worldskin(d["meshes"][name], ids, live)[0]
        section_drift[name] = float(np.linalg.norm(a - b, axis=2).max() * 1000.0)

    crosscheck = {
        "pose_record_work_frames_30hz": reference["work_frame_count"],
        "pose_record_ranges": reference["ranges"],
        "captured_even_frame_knee_range_degrees": rng(axis_angle(
            authored[::2, ids[names["thigh.L"]], :, :3],
            authored[::2, ids[names["shin.L"]], :, :3])),
    }

    accepted = (
        min(v["travel_degrees"] for v in knees.values()) > 60.0
        and hip["sampled_descent_mm"] > 100.0
        and min(v["sampled_compression_mm"] for v in coils.values()) > 15.0
        and max(v["planted_plane_jitter_mm"] for v in heels.values()) < 0.2
        and reach["minimum_sampled_vertex_gap_mm"] < 15.0
        and not reach["triangle_intersection_frames"]
        and max(bone_drift.values()) == 0.0
        and max(section_drift.values()) == 0.0
    )
    report = {
        "id": "V105", "source_sha256": d["sha"], "clip": "action_V105_points",
        "sample_rate_hz": 60, "frames": len(frames), "squat_knees": knees,
        "heels_planted": heels, "spring_coil_compression": coils,
        "hip_descent": hip, "metal_finger_reach_to_tan_case": reach,
        "live_layer_non_interference": {
            "live_owned_bones": ["crest"],
            "maximum_animator_owned_bone_matrix_drift": max(bone_drift.values()),
            "bone_matrix_drift": bone_drift,
            "maximum_animator_owned_section_vertex_drift_mm": max(section_drift.values()),
            "section_vertex_drift_mm": section_drift,
        },
        "published_pose_record_crosscheck": crosscheck,
        "accepted": accepted,
        "limits": [
            "Knee travel uses the angle between imported thigh/shin local Y axes in global pose.",
            "Heel planting is a stable lowest-shoe-vertex plane in skeleton space; it is not a force/contact solve.",
            "Coil compression is foot-to-coil joint travel because the imported action translates the coil joint rather than scaling the visible coil mesh.",
            "Hand/case reach is a 60 Hz vertex-gap and triangle-BVH check; it does not prove grip force or continuous-time clearance.",
            "The captured mesh-to-mesh minimum is 11.39 mm, unlike the pose report's 0.887 mm point metric; this package reports both rather than treating unlike methods as equivalent.",
        ],
    }
    if not accepted:
        raise AssertionError(json.dumps(report, indent=2))
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"accepted": accepted, "knees": knees, "heels": heels,
                      "coils": coils, "hip": hip, "reach": reach,
                      "max_owned_bone_drift": max(bone_drift.values()),
                      "max_owned_section_drift_mm": max(section_drift.values())}, indent=2))


if __name__ == "__main__":
    main()
