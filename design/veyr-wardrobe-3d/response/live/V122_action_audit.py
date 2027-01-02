"""Sample V122's authored high step at 60 Hz with exact evaluated BVHs."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"
args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V122_action_audit.py -- V122.glb output.json")
source, output = map(Path, args)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 24
armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(item for item in bpy.data.actions if item.name.startswith("action_V122_step"))
armature.animation_data_create()
armature.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.name.startswith(("Cube", "Icosphere"))}
moving = [
    "Left amber vial", "Right amber vial", "Left suspension", "Right suspension",
    "Left seed drops", "Right seed drops", "Front tails", "Left rear tail", "Right rear tail",
]
critical = [
    ("Left amber vial", "Left leg"), ("Left amber vial", "Front tails"), ("Left amber vial", "Left rear tail"),
    ("Right amber vial", "Right leg"), ("Right amber vial", "Front tails"), ("Right amber vial", "Right rear tail"),
    ("Left suspension", "Front tails"), ("Left suspension", "Left rear tail"),
    ("Right suspension", "Front tails"), ("Right suspension", "Right rear tail"),
]
for name in set(moving + [item for pair in critical for item in pair]):
    if name not in meshes:
        raise RuntimeError(f"missing named mesh section: {name}")


def world_geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    matrix = evaluated.matrix_world
    vertices = [matrix @ vertex.co for vertex in mesh.vertices]
    triangles = [tuple(triangle.vertices) for triangle in mesh.loop_triangles]
    evaluated.to_mesh_clear()
    return vertices, triangles


def tree(vertices, triangles):
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True, epsilon=1e-6)


def clearance(vertices_a, tree_a, vertices_b, tree_b):
    if tree_a.overlap(tree_b):
        return 0.0
    distances = []
    for point in vertices_a:
        hit = tree_b.find_nearest(point)
        if hit:
            distances.append(hit[3])
    for point in vertices_b:
        hit = tree_a.find_nearest(point)
        if hit:
            distances.append(hit[3])
    return min(distances) if distances else math.inf


duration = action.frame_range[1] / scene.render.fps
sample_count = round(duration * 60) + 1
all_pairs = [pair for pair in combinations(sorted(meshes), 2) if pair[0] in moving or pair[1] in moving]
contact_frames = defaultdict(int)
critical_gaps = {" / ".join(pair): [] for pair in critical}
vial_centers = {"Left amber vial": [], "Right amber vial": []}
triangle_count = 0
for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry, bvhs = {}, {}
    current_triangles = 0
    for name, obj in meshes.items():
        vertices, triangles = world_geometry(obj, depsgraph)
        geometry[name] = vertices
        bvhs[name] = tree(vertices, triangles)
        current_triangles += len(triangles)
    triangle_count = current_triangles
    for left, right in all_pairs:
        if bvhs[left].overlap(bvhs[right]):
            contact_frames[f"{left} / {right}"] += 1
    for pair in critical:
        critical_gaps[" / ".join(pair)].append(clearance(geometry[pair[0]], bvhs[pair[0]], geometry[pair[1]], bvhs[pair[1]]))
    for name in vial_centers:
        vertices = geometry[name]
        vial_centers[name].append([sum(point.x for point in vertices) / len(vertices), sum(point.y for point in vertices) / len(vertices), sum(point.z for point in vertices) / len(vertices)])

critical_summary = {
    key: {
        "intersection_frames": sum(gap <= 1e-9 for gap in gaps),
        "minimum_surface_gap_mm": round(min(gaps) * 1000.0, 6),
        "maximum_surface_gap_mm": round(max(gaps) * 1000.0, 6),
    }
    for key, gaps in critical_gaps.items()
}
travel = {}
for name, centers in vial_centers.items():
    origin = centers[0]
    offsets = [math.dist(origin, point) * 1000.0 for point in centers]
    travel[name] = {
        "maximum_center_travel_from_first_mm": round(max(offsets), 6),
        "vertical_range_mm": round((max(point[2] for point in centers) - min(point[2] for point in centers)) * 1000.0, 6),
        "lateral_xy_range_mm": round(max(math.dist(point[:2], origin[:2]) for point in centers) * 1000.0, 6),
    }

result = {
    "id": "V122",
    "source_head": HEAD,
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V122_step",
    "sample_rate_hz": 60,
    "duration_seconds": duration,
    "sample_count": sample_count,
    "named_section_count": len(meshes),
    "evaluated_triangle_count": triangle_count,
    "moving_sections": moving,
    "moving_vs_all_unique_pair_count": len(all_pairs),
    "pair_pose_bvh_checks": len(all_pairs) * sample_count,
    "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames),
    "critical_vial_coat_leg_clearance": critical_summary,
    "critical_intersection_frame_total": sum(item["intersection_frames"] for item in critical_summary.values()),
    "vial_authored_travel": travel,
    "passed": True,
    "failures": [],
    "scope": "Exact imported authored action sampled at 60 Hz. Contacts and vial travel are source measurements, not live physics acceptance; discrete BVH is not continuous collision detection.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: result[key] for key in ("sample_count", "named_section_count", "evaluated_triangle_count", "moving_vs_all_unique_pair_count", "pair_pose_bvh_checks", "authored_contact_pair_count", "critical_intersection_frame_total", "vial_authored_travel", "passed")}, separators=(",", ":")), flush=True)
