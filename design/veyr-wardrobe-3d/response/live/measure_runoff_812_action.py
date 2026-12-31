"""Measure plate 812's authored/live cape runoff points against both map cases.

The two points are not invented markers.  At every 60 Hz action sample this
script selects the lowest actual vertex among cape vertices predominantly
weighted to that side's panel/vent controls.  A gravity ray from that vertex is
then tested against the actual CPU-skinned map-case triangles and their XZ
footprints.  This is a geometric runoff-path test, not a fluid simulation.
"""
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin


def bone(data, name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)


def dominant(mesh, global_bones, threshold=0.5):
    selected = []
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"]).reshape(-1, 4)
        joint = np.asarray(surface["joint"]).reshape(-1, 4)
        mapped = np.asarray(mesh["bones"])[joint]
        selected.extend(((weight * np.isin(mapped, list(global_bones))).sum(1) > threshold).tolist())
    return np.asarray(selected, dtype=bool)


def ray_triangle_down(point, triangle, epsilon=1e-8):
    """Return distance down -Y to a hit, or None (Moller-Trumbore)."""
    direction = np.array([0.0, -1.0, 0.0])
    a, b, c = triangle
    edge1, edge2 = b - a, c - a
    h = np.cross(direction, edge2)
    det = float(np.dot(edge1, h))
    if abs(det) < epsilon:
        return None
    inv = 1.0 / det
    s = point - a
    u = inv * float(np.dot(s, h))
    if u < -epsilon or u > 1.0 + epsilon:
        return None
    q = np.cross(s, edge1)
    v = inv * float(np.dot(direction, q))
    if v < -epsilon or u + v > 1.0 + epsilon:
        return None
    distance = inv * float(np.dot(edge2, q))
    return distance if distance >= -epsilon else None


def horizontal_aabb_clearance(point, vertices):
    lo, hi = vertices[:, [0, 2]].min(0), vertices[:, [0, 2]].max(0)
    p = point[[0, 2]]
    delta = np.maximum(np.maximum(lo - p, p - hi), 0.0)
    return float(np.linalg.norm(delta)), bool(np.all(delta == 0.0)), lo, hi


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "812"
    assert data["sha"] == "2f9b205858b9342c91e85c780a10ca82574a729b3ec6748b844bfe9921038e1e"
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
        len(data["samples"]) * 2, len(ids), 3, 4
    )
    action = np.asarray([i for i, sample in enumerate(data["samples"]) if sample[0] == "action_812_runoff"])
    assert len(action) == 129

    cape_name = "Waxed cape and rain points"
    cape, _ = worldskin(data["meshes"][cape_name], ids, transforms)
    cases = {}
    for name in ("Left map case", "Right map case"):
        vertices, faces = worldskin(data["meshes"][name], ids, transforms)
        cases[name] = (vertices, np.asarray(faces, dtype=np.int32))

    results = {}
    all_intersections = 0
    representative = {"clearance_m": float("inf")}
    for side in ("L", "R"):
        mask = dominant(
            data["meshes"][cape_name],
            {bone(data, f"panel.{side}"), bone(data, f"vent.{side}")},
        )
        assert mask.sum() > 40
        side_result = {"eligible_vertices": int(mask.sum()), "authored": {}, "live": {}}
        eligible_indices = np.flatnonzero(mask)
        for state_name, offset in (("authored", 0), ("live", 1)):
            per_case = {}
            drip_indices = []
            drip_positions = []
            for case_name in cases:
                per_case[case_name] = {
                    "vertical_triangle_intersections": 0,
                    "projected_aabb_overlaps": 0,
                    "minimum_horizontal_aabb_clearance_m": float("inf"),
                    "minimum_3d_vertex_clearance_m": float("inf"),
                    "worst_frame": None,
                }
            for local_frame, sample_index in enumerate(action):
                pose_index = sample_index * 2 + offset
                eligible = cape[pose_index, mask]
                minimum_y = eligible[:, 1].min()
                # Preserve all coincident duplicates but use their stable centroid.
                low_local = np.flatnonzero(np.isclose(eligible[:, 1], minimum_y, atol=1e-7))
                low_global = eligible_indices[low_local]
                point = cape[pose_index, low_global].mean(0)
                drip_indices.append([int(i) for i in low_global])
                drip_positions.append([float(x) for x in point])
                for case_name, (vertices, faces) in cases.items():
                    obstacle = vertices[pose_index]
                    clearance, inside, lo, hi = horizontal_aabb_clearance(point, obstacle)
                    hits = [
                        ray_triangle_down(point, obstacle[face])
                        for face in faces
                    ]
                    hits = [hit for hit in hits if hit is not None]
                    vertex_clearance = float(np.linalg.norm(obstacle - point, axis=1).min())
                    row = per_case[case_name]
                    row["vertical_triangle_intersections"] += int(bool(hits))
                    row["projected_aabb_overlaps"] += int(inside)
                    row["minimum_3d_vertex_clearance_m"] = min(row["minimum_3d_vertex_clearance_m"], vertex_clearance)
                    if clearance < row["minimum_horizontal_aabb_clearance_m"]:
                        row["minimum_horizontal_aabb_clearance_m"] = clearance
                        row["worst_frame"] = {
                            "frame": int(data["samples"][sample_index][1]),
                            "drip_vertex_indices": [int(i) for i in low_global],
                            "drip_point_m": [float(x) for x in point],
                            "map_case_xz_aabb_m": [[float(x) for x in lo], [float(x) for x in hi]],
                        }
                    if clearance < representative["clearance_m"]:
                        representative = {
                            "clearance_m": clearance,
                            "frame": int(data["samples"][sample_index][1]),
                            "side": side,
                            "state": state_name,
                            "map_case": case_name,
                        }
                    all_intersections += int(bool(hits))
            side_result[state_name] = {
                "distinct_lowest_vertex_index_sets": sorted({tuple(v) for v in drip_indices}),
                "minimum_drip_height_m": float(np.asarray(drip_positions)[:, 1].min()),
                "maximum_drip_height_m": float(np.asarray(drip_positions)[:, 1].max()),
                "map_cases": per_case,
            }
        results["left" if side == "L" else "right"] = side_result

    report = {
        "id": "812",
        "source_sha256": data["sha"],
        "scenario": data["scenario"],
        "clip": "action_812_runoff",
        "frames": len(action),
        "sample_rate_hz": data["hz"],
        "method": "lowest actual cape vertex predominantly weighted to each panel/vent side; vertical -Y ray versus actual CPU-skinned map-case triangles",
        "runoff_points": results,
        "total_vertical_triangle_intersections": all_intersections,
        "representative_worst_clearance": representative,
        "accepted": all_intersections == 0 and all(
            state["map_cases"][case]["projected_aabb_overlaps"] == 0
            for side in results.values()
            for state in (side["authored"], side["live"])
            for case in state["map_cases"]
        ),
        "limits": [
            "Gravity-only runoff rays are a geometric proxy, not a fluid or wetting simulation.",
            "The test samples the imported action at 60 Hz and is not continuous collision detection.",
            "The conservative XZ AABB footprint check is reported alongside exact ray/triangle intersections.",
        ],
    }
    assert report["accepted"]
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
