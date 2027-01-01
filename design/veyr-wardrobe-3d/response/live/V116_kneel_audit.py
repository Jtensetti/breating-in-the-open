"""Sample V116's authored kneel at 60 Hz with exact imported mesh BVHs.

This is an offline Blender topology check. It does not create live motion or
claim continuous collision detection between the discrete samples.
"""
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


args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V116_kneel_audit.py -- V116.glb output.json")
source, output = map(Path, args)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 24
armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(action for action in bpy.data.actions if action.name.startswith("action_V116_kneel"))
armature.animation_data_create()
armature.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.name.startswith(("Cube", "Icosphere"))}

moving = [f"{side} lamellar row {row}" for side in ("Left", "Right") for row in (1, 2, 3)]
critical = []
for side in ("Left", "Right"):
    critical.extend(
        [
            (f"{side} lamellar row 3", f"{side} boot fastenings"),
            (f"{side} lamellar row 3", f"{side} welted boot"),
        ]
    )
for name in moving:
    if name not in meshes:
        raise RuntimeError(f"missing moving section {name}")
for pair in critical:
    if pair[1] not in meshes:
        raise RuntimeError(f"missing critical section {pair[1]}")


def world_geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    matrix = evaluated.matrix_world
    vertices = [matrix @ vertex.co for vertex in mesh.vertices]
    faces = [tuple(poly.vertices) for poly in mesh.polygons]
    evaluated.to_mesh_clear()
    return vertices, faces


def tree(vertices, faces):
    return BVHTree.FromPolygons(vertices, faces, all_triangles=False, epsilon=1e-6)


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
contact_frames = defaultdict(int)
critical_gaps = {" / ".join(pair): [] for pair in critical}
hip_z = []
root_z = []

for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry = {}
    bvh = {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name] = vertices
        bvh[name] = tree(vertices, faces)
    for a in moving:
        for b in sorted(meshes):
            if a == b:
                continue
            if bvh[a].overlap(bvh[b]):
                contact_frames[f"{a} / {b}"] += 1
    for pair in critical:
        key = " / ".join(pair)
        critical_gaps[key].append(clearance(geometry[pair[0]], bvh[pair[0]], geometry[pair[1]], bvh[pair[1]]))
    hip_z.append((armature.matrix_world @ armature.pose.bones["hips"].matrix.translation).z)
    root_z.append((armature.matrix_world @ armature.pose.bones["root"].matrix.translation).z)

critical_summary = {}
for key, gaps in critical_gaps.items():
    critical_summary[key] = {
        "intersection_frames": sum(gap <= 1e-9 for gap in gaps),
        "minimum_surface_gap_mm": round(min(gaps) * 1000.0, 6),
        "maximum_surface_gap_mm": round(max(gaps) * 1000.0, 6),
    }

unsafe = sum(item["intersection_frames"] for item in critical_summary.values())
result = {
    "id": "V116",
    "source_head": "a349a8bae863f961dd6313e99aa0a9bb261db8bf",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V116_kneel",
    "sample_rate_hz": 60,
    "duration_seconds": duration,
    "sample_count": sample_count,
    "moving_sections": moving,
    "named_section_count": len(meshes),
    "moving_vs_all_pair_count": len(moving) * (len(meshes) - 1),
    "pair_pose_checks": len(moving) * (len(meshes) - 1) * sample_count,
    "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames),
    "critical_bottom_row_clearance": critical_summary,
    "critical_intersection_frame_total": unsafe,
    "hips_z_range_mm": [round(min(hip_z) * 1000.0, 6), round(max(hip_z) * 1000.0, 6)],
    "root_z_range_mm": [round(min(root_z) * 1000.0, 6), round(max(root_z) * 1000.0, 6)],
    "passed": unsafe == 0,
    "failures": [] if unsafe == 0 else ["Authored bottom lamellar row intersects boot or boot fastening in sampled kneel."],
    "scope": "Exact imported authored action sampled at 60 Hz; discrete BVH is not continuous collision detection and does not establish a live-response pass.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: result[k] for k in ("sample_count", "named_section_count", "moving_vs_all_pair_count", "pair_pose_checks", "authored_contact_pair_count", "critical_intersection_frame_total", "passed", "failures")}, separators=(",", ":")), flush=True)
if not result["passed"]:
    raise SystemExit(1)
