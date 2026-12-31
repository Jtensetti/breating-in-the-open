"""Measure ID 732's authored potter action and live weather response.

This is deliberately narrower than a cloth claim: it proves that the two front
panels are separately skinned and follow the corresponding thigh trajectory,
and that the distal brush remains clear of the two-piece rear opening.  The
source asset contains no wheel mesh, so wheel contact cannot be measured here.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def bone_index(data, name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)


def vertex_bone_share(mesh, global_bones):
    total = selected = 0.0
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"], dtype=np.float64).reshape(-1, 4)
        joint = np.asarray(surface["joint"], dtype=np.int64).reshape(-1, 4)
        global_joint = np.asarray(mesh["bones"], dtype=np.int64)[joint]
        total += float(weight.sum())
        selected += float((weight * np.isin(global_joint, list(global_bones))).sum())
    return selected / total


def dominant_mask(mesh, global_bone, threshold=0.25):
    rows = []
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"], dtype=np.float64).reshape(-1, 4)
        joint = np.asarray(surface["joint"], dtype=np.int64).reshape(-1, 4)
        global_joint = np.asarray(mesh["bones"], dtype=np.int64)[joint]
        rows.extend(((weight * (global_joint == global_bone)).sum(1) > threshold).tolist())
    return np.asarray(rows, dtype=bool)


def centered_correlation(a, b, root):
    aa = a - root
    bb = b - root
    aa = (aa - aa.mean(0)).ravel()
    bb = (bb - bb.mean(0)).ravel()
    return float(np.corrcoef(aa, bb)[0, 1])


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "732"
    assert data["sha"] == "ac3994cd1cfdfc597ea63b4ea6b0912186566379374b17bc5570b11e563827a8"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray(
        [i for i, sample in enumerate(data["samples"]) if sample[0] == "action_732_wheel"],
        dtype=np.int64,
    )
    assert len(action) == 129
    live_rows = action * 2 + 1
    authored_rows = action * 2
    root = tf[authored_rows, ids[bone_index(data, "hips")], :, 3]

    trousers_name = "Joined seat and folded trousers"
    trousers, _ = worldskin(data["meshes"][trousers_name], ids, tf)
    panels = {}
    independent_skin = {}
    panel_tracking = {}
    for side, panel_name in (("L", "Left split apron"), ("R", "Right split apron")):
        opposite = "R" if side == "L" else "L"
        panel, _ = worldskin(data["meshes"][panel_name], ids, tf)
        panels[side] = panel
        own_chain = {bone_index(data, f"panel.{side}"), bone_index(data, f"hem.{side}")}
        opposite_chain = {bone_index(data, f"panel.{opposite}"), bone_index(data, f"hem.{opposite}")}
        independent_skin[side] = {
            "mesh": panel_name,
            "own_panel_chain_weight_share": vertex_bone_share(data["meshes"][panel_name], own_chain),
            "opposite_panel_chain_weight_share": vertex_bone_share(data["meshes"][panel_name], opposite_chain),
        }
        panel_center = panel[authored_rows].mean(1)
        correlations = {}
        for thigh_side in (side, opposite):
            thigh_bone = bone_index(data, f"thigh.{thigh_side}")
            mask = dominant_mask(data["meshes"][trousers_name], thigh_bone)
            assert mask.sum() > 100
            thigh_center = trousers[authored_rows][:, mask].mean(1)
            correlations["own" if thigh_side == side else "opposite"] = centered_correlation(
                panel_center, thigh_center, root
            )
        panel_tracking[side] = correlations

    brush_name = "White tipped brush"
    brush, _ = worldskin(data["meshes"][brush_name], ids, tf)
    distal_bones = {bone_index(data, f"brush_{n:02d}") for n in (4, 5, 6)}
    distal = dominant_mask(data["meshes"][brush_name], next(iter(distal_bones)), threshold=-1)
    # Replace the permissive helper mask with the combined distal-chain weight.
    combined = []
    mesh = data["meshes"][brush_name]
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"], dtype=np.float64).reshape(-1, 4)
        joint = np.asarray(surface["joint"], dtype=np.int64).reshape(-1, 4)
        global_joint = np.asarray(mesh["bones"], dtype=np.int64)[joint]
        combined.extend(((weight * np.isin(global_joint, list(distal_bones))).sum(1) > 0.5).tolist())
    distal = np.asarray(combined, dtype=bool)
    assert distal.sum() > 100
    distal_live = brush[live_rows][:, distal]
    clearances = {}
    rear_parts = (
        "Left back apron",
        "Right back apron",
        "Left vented jacket",
        "Right vented jacket",
        trousers_name,
    )
    for name in rear_parts:
        obstacle, _ = worldskin(data["meshes"][name], ids, tf)
        obstacle_live = obstacle[live_rows]
        values = np.asarray(
            [cKDTree(other).query(tail, k=1)[0].min() * 1000.0 for tail, other in zip(distal_live, obstacle_live)]
        )
        clearances[name] = {
            "minimum_mm": float(values.min()),
            "maximum_mm": float(values.max()),
            "frames_below_1mm": int((values < 1.0).sum()),
        }

    panel_separation = np.linalg.norm(
        panels["L"][live_rows].mean(1) - panels["R"][live_rows].mean(1), axis=1
    ) * 1000.0
    result = {
        "id": "732",
        "source_sha256": data["sha"],
        "clip": "action_732_wheel",
        "frames": len(action),
        "independent_panel_skin": independent_skin,
        "authored_panel_to_thigh_trajectory_correlation": panel_tracking,
        "live_panel_centroid_separation_mm": {
            "minimum": float(panel_separation.min()),
            "maximum": float(panel_separation.max()),
        },
        "live_distal_brush_clearance_mm": clearances,
        "limits": [
            "The asset has no pottery-wheel mesh, so wheel-surface contact is not measurable.",
            "Clearance uses the distal brush (brush_04 through brush_06); the brush root is intentionally attached at the body.",
            "This is discrete 60 Hz vertex sampling, not continuous collision detection.",
        ],
    }
    # Genuine independence: each panel is overwhelmingly on its own two-bone chain,
    # never on the opposite chain, and follows its own thigh much more strongly.
    for side in ("L", "R"):
        assert independent_skin[side]["own_panel_chain_weight_share"] > 0.80
        assert independent_skin[side]["opposite_panel_chain_weight_share"] == 0.0
        assert panel_tracking[side]["own"] > 0.90
        assert panel_tracking[side]["own"] - panel_tracking[side]["opposite"] > 0.35
    assert panel_separation.min() > 100.0
    assert all(v["minimum_mm"] > 80.0 and v["frames_below_1mm"] == 0 for v in clearances.values())
    dst.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
