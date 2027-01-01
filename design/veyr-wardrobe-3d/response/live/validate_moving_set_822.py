"""Prove the final plate-822 controller's complete affected mesh set.

This compares every imported vertex at every captured authored/live pose.  It is
separate from the collision audit: its purpose is to show that reducing the BVH
matrix from the rejected 12-section experiment to four sections did not omit
any geometry that the accepted controller actually moves.
"""
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


EXPECTED_MOVING = [
    "Rolled fleece collar",
    "Cap cord and tassel",
    "Left round ear",
    "Right round ear",
]
EXPECTED_OWNED_BONES = ["fleece.L", "fleece.R", "ear.L", "ear.R", "tassel"]


def main() -> None:
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :])
    data = json.loads(src.read_text())
    samples = data["samples"]
    bone_rows = data["bones"]
    bone_ids = {row["index"]: i for i, row in enumerate(bone_rows)}
    matrices = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(samples) * 2, len(bone_ids), 3, 4
    )
    assert data["id"] == "822"
    assert data["sha"] == "155dd28929477c4fdf963f151eb423964ea0153a969bf222ea674185a40f3a6e"
    assert len(data["parts"]) == 34

    mesh_results = {}
    observed_moving = []
    exact_unchanged = []
    for name in data["parts"]:
        positions, _faces = worldskin(data["meshes"][name], bone_ids, matrices)
        authored = positions[::2]
        live = positions[1::2]
        deltas_mm = np.linalg.norm(authored - live, axis=2) * 1000.0
        exact = bool(np.array_equal(authored, live))
        peak = float(deltas_mm.max())
        changed_poses = int((deltas_mm.max(axis=1) > 0.000001).sum())
        changed_vertices = int((deltas_mm.max(axis=0) > 0.000001).sum())
        mesh_results[name] = {
            "exact_authored_live_identity": exact,
            "peak_vertex_delta_mm": peak,
            "changed_poses_over_1e_6_mm": changed_poses,
            "changed_vertices_over_1e_6_mm": changed_vertices,
        }
        if exact:
            exact_unchanged.append(name)
        else:
            observed_moving.append(name)

    observed_pair_count = len(observed_moving) * len(exact_unchanged) + (
        len(observed_moving) * (len(observed_moving) - 1) // 2
    )
    report = {
        "id": "822",
        "scenario": data["scenario"],
        "sha256": data["sha"],
        "poses": len(samples),
        "named_mesh_count": len(data["parts"]),
        "expected_owned_bones": EXPECTED_OWNED_BONES,
        "expected_moving_meshes": EXPECTED_MOVING,
        "observed_moving_meshes": observed_moving,
        "exact_unchanged_meshes": exact_unchanged,
        "exact_unchanged_count": len(exact_unchanged),
        "complete_pair_formula": "C(moving,2) + moving*unchanged",
        "complete_pair_count": observed_pair_count,
        "all_affected_geometry_included": observed_moving == EXPECTED_MOVING,
        "all_other_named_geometry_exactly_unchanged": len(exact_unchanged) == 30,
        "mesh_results": mesh_results,
        "interpretation": (
            "The accepted controller owns only collar-side, ear and tassel bones. "
            "Every one of 34 named meshes was compared vertex-for-vertex at all 809 "
            "authored/live pose pairs. Exactly four meshes changed; the other 30 were "
            "bit-identical. Therefore 6 moving/moving plus 120 moving/unchanged pairs "
            "is the complete named-pair audit for the accepted controller."
        ),
    }
    assert report["all_affected_geometry_included"]
    assert report["all_other_named_geometry_exactly_unchanged"]
    assert observed_pair_count == 126
    dst.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "observed_moving_meshes", "exact_unchanged_count", "complete_pair_count",
        "all_affected_geometry_included")}, indent=2))


if __name__ == "__main__":
    main()
