"""Audit V120's exact authored crosswind at 60 Hz with evaluated triangle BVHs."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V120_action_audit.py -- V120.glb output.json")
source, output = map(Path, args)
HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 30
rig = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(item for item in bpy.data.actions if item.name.startswith("action_V120_crosswind"))
rig.animation_data_create(); rig.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and obj.find_armature() == rig}
points = [f"{side} point {index}" for side in ("Right", "Left") for index in range(3)]
critical_pairs = []
for point in points:
    side = point.split()[0]
    for target in (f"{side} hand", f"{side} leg", f"{side} shoe"):
        critical_pairs.append((point, target))
critical_pairs += [("Closed cape", f"{side} {target}") for side in ("Left", "Right") for target in ("hand", "leg", "shoe")]
critical_pairs += [("Storm collar", "Left horn"), ("Storm collar", "Right horn")]
missing = sorted({name for pair in critical_pairs for name in pair if name not in meshes})
if missing: raise RuntimeError(f"missing named sections: {missing}")


def world_geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph); mesh = evaluated.to_mesh(); matrix = evaluated.matrix_world
    mesh.calc_loop_triangles()
    vertices = [matrix @ vertex.co for vertex in mesh.vertices]
    faces = [tuple(triangle.vertices) for triangle in mesh.loop_triangles]
    evaluated.to_mesh_clear()
    return vertices, faces


def make_tree(vertices, faces):
    return BVHTree.FromPolygons(vertices, faces, all_triangles=True, epsilon=1e-6)


def clearance(vertices_a, tree_a, vertices_b, tree_b):
    if tree_a.overlap(tree_b): return 0.0
    distances = []
    for point in vertices_a:
        hit = tree_b.find_nearest(point)
        if hit: distances.append(hit[3])
    for point in vertices_b:
        hit = tree_a.find_nearest(point)
        if hit: distances.append(hit[3])
    return min(distances) if distances else math.inf


duration = action.frame_range[1] / scene.render.fps
sample_count = round(duration * 60) + 1
point_z = {name: [] for name in points}
pair_gaps = {" / ".join(pair): [] for pair in critical_pairs}
contact_frames = defaultdict(int)
cape_spans, cape_components = [], []
pair_set = sorted({tuple(sorted((point, other))) for point in points for other in meshes if other != point})
triangle_count = 0
for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0; base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get(); geometry, trees = {}, {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name], trees[name] = vertices, make_tree(vertices, faces)
        if sample == 0: triangle_count += len(faces)
    for a, b in pair_set:
        if trees[a].overlap(trees[b]): contact_frames[f"{a} / {b}"] += 1
    for pair in critical_pairs:
        pair_gaps[" / ".join(pair)].append(clearance(geometry[pair[0]], trees[pair[0]], geometry[pair[1]], trees[pair[1]]))
    for name in points: point_z[name].append(sum((v.z for v in geometry[name]), 0.0) / len(geometry[name]))
    xs = [v.x for v in geometry["Closed cape"]]; cape_spans.append(max(xs) - min(xs))
    # Exact mesh topology is stable under skinning; report the number of connected vertex components.
    if sample == 0:
        obj = meshes["Closed cape"].data; parent = list(range(len(obj.vertices)))
        def find(i):
            while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
            return i
        def union(a, b):
            a, b = find(a), find(b)
            if a != b: parent[b] = a
        used = set()
        for poly in obj.polygons:
            ids = list(poly.vertices); used.update(ids)
            for index in ids[1:]: union(ids[0], index)
        cape_components.append(len({find(index) for index in used}))

peaks = {}
for name, values in point_z.items():
    baseline = values[0]
    delta = [value - baseline for value in values]
    index = max(range(len(delta)), key=delta.__getitem__)
    peaks[name] = {"sample": index, "frame": index / 2.0, "time_s": index / 60.0, "centroid_z_lift_mm": round(delta[index] * 1000.0, 6)}
expected_order = ["Right point 0", "Right point 1", "Right point 2", "Left point 0", "Left point 1", "Left point 2"]
peak_frames = [peaks[name]["frame"] for name in expected_order]
sequential = all(a < b for a, b in zip(peak_frames, peak_frames[1:]))
critical = {key: {"intersection_frames": sum(gap <= 1e-9 for gap in gaps), "minimum_gap_mm": round(min(gaps) * 1000.0, 6), "maximum_gap_mm": round(max(gaps) * 1000.0, 6)} for key, gaps in pair_gaps.items()}
intersection_total = sum(row["intersection_frames"] for row in critical.values())
result = {
    "id": "V120", "source_head": HEAD, "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V120_crosswind", "sample_rate_hz": 60, "duration_seconds": duration, "sample_count": sample_count,
    "named_section_count": len(meshes), "triangle_count": triangle_count,
    "moving_sections": points, "moving_vs_all_pair_count": len(pair_set), "pair_pose_bvh_checks": len(pair_set) * sample_count,
    "critical_pair_count": len(critical_pairs), "critical_pair_pose_checks": len(critical_pairs) * sample_count,
    "authored_contact_frames": dict(sorted(contact_frames.items())), "authored_contact_pair_count": len(contact_frames),
    "critical_clearance": critical, "critical_intersection_frame_total": intersection_total,
    "point_centroid_peak_lifts": peaks, "expected_sequential_order": expected_order, "sequential_outer_point_lift": sequential,
    "closed_cape_connected_components": cape_components[0], "closed_cape_world_x_span_m": [round(min(cape_spans), 9), round(max(cape_spans), 9)],
    "inner_flank_closure": {"criterion": "unchanged authored Closed cape topology plus zero exact triangle intersections against hands, legs, and shoes; attached point/cape root contacts are inventoried separately", "authored_component_count": cape_components[0], "maintained": cape_components[0] == 9 and not any(row["intersection_frames"] for key, row in critical.items() if key.startswith("Closed cape /"))},
    "live_owned_bones": 0, "new_contact_pairs_from_response": [], "new_contact_pair_count": 0,
    "passed": sequential and intersection_total == 0 and cape_components[0] == 9, "failures": [],
    "scope": "Exact authored GLB action sampled at 60 Hz with evaluated named-section triangle BVHs. No live chain is installed; discrete BVH is not continuous collision detection.",
}
if not sequential: result["failures"].append("authored outer-point centroid peaks are not strictly sequential")
if intersection_total: result["failures"].append("authored critical exact meshes intersect")
if cape_components[0] != 9: result["failures"].append("Closed cape authored topology changed from nine islands")
output.parent.mkdir(parents=True, exist_ok=True); output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: result[key] for key in ("sample_count", "named_section_count", "triangle_count", "moving_vs_all_pair_count", "pair_pose_bvh_checks", "critical_pair_pose_checks", "authored_contact_pair_count", "critical_intersection_frame_total", "point_centroid_peak_lifts", "inner_flank_closure", "passed", "failures")}, separators=(",", ":")), flush=True)
raise SystemExit(0 if result["passed"] else 1)
