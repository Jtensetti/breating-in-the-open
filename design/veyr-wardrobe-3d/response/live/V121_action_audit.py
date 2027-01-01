"""Sample V121's exact switch-lead action at 60 Hz with evaluated mesh BVHs.

No live chain is installed. Authored contacts are retained as source evidence.
Discrete sampling is not continuous collision detection.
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

HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"
args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V121_action_audit.py -- V121.glb output.json")
source, output = map(Path, args)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 30
armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(action for action in bpy.data.actions if action.name.startswith("action_V121_switch_lead"))
armature.animation_data_create()
armature.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.name.startswith(("Cube", "Icosphere"))}

moving = ["Elbow pivot", "Left forearm", "Left digits", "Left palm", "Left open upper pocket", "Left pocket lid", "Lead coil", "Cowl", "Ivory shell", "Sight strip"]
clearance_pairs = [
    ("Elbow pivot", "Lead coil"),
    ("Left forearm", "Lead coil"),
    ("Left digits", "Lead coil"),
    ("Left palm", "Lead coil"),
    ("Left digits", "Left open upper pocket"),
    ("Left palm", "Left open upper pocket"),
    ("Sight strip", "Cowl"),
    ("Ivory shell", "Cowl"),
]
critical_pairs = clearance_pairs[:4]
for name in set(moving + [item for pair in clearance_pairs for item in pair]):
    if name not in meshes:
        raise RuntimeError(f"missing named mesh section {name}")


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
    values = []
    for point in vertices_a:
        hit = tree_b.find_nearest(point)
        if hit:
            values.append(hit[3])
    for point in vertices_b:
        hit = tree_a.find_nearest(point)
        if hit:
            values.append(hit[3])
    return min(values) if values else math.inf


def centroid(points):
    return sum(points, Vector()) / max(1, len(points))


duration = action.frame_range[1] / scene.render.fps
sample_count = round(duration * 60) + 1
contact_frames = defaultdict(int)
gaps = {" / ".join(pair): [] for pair in clearance_pairs}
unsafe_shift_hits = 0
unsafe_shift_trials = 0
gaze_yaw, gaze_pitch = [], []
gaze_directions, gaze_positions = [], []
triangle_count = 0

for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry, faces_by_name, bvh = {}, {}, {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name], faces_by_name[name] = vertices, faces
        bvh[name] = tree(vertices, faces)
    if sample == 0:
        triangle_count = sum(len(faces) for faces in faces_by_name.values())
    seen = set()
    for first in moving:
        for second in sorted(meshes):
            if first == second:
                continue
            pair = tuple(sorted((first, second)))
            if pair in seen:
                continue
            seen.add(pair)
            if bvh[first].overlap(bvh[second]):
                contact_frames[" / ".join(pair)] += 1
    for first, second in clearance_pairs:
        gaps[f"{first} / {second}"].append(clearance(geometry[first], bvh[first], geometry[second], bvh[second]))

    # Sensitivity control only: at the first pose, sweep a temporary copy of
    # the cable from its authored centroid to the elbow centroid.  Sampling
    # intermediate positions avoids the false-negative case where a closed
    # surface ends completely inside another without triangle crossings.
    # Nothing is installed or written to the source scene.
    if sample == 0:
        offset = centroid(geometry["Elbow pivot"]) - centroid(geometry["Lead coil"])
        for step in range(65):
            unsafe_shift_trials += 1
            fraction = step / 64.0
            shifted = [point + offset * fraction for point in geometry["Lead coil"]]
            if tree(shifted, faces_by_name["Lead coil"]).overlap(bvh["Elbow pivot"]):
                unsafe_shift_hits += 1

    gaze = armature.pose.bones["Gaze"].matrix.to_euler()
    gaze_yaw.append(math.degrees(gaze.z))
    gaze_pitch.append(math.degrees(gaze.x))
    gaze_matrix = armature.matrix_world @ armature.pose.bones["Gaze"].matrix
    gaze_directions.append((gaze_matrix.to_quaternion() @ Vector((0.0, 1.0, 0.0))).normalized())
    gaze_positions.append(gaze_matrix.translation.copy())

summary = {
    key: {
        "intersection_frames": sum(value <= 1e-9 for value in values),
        "minimum_surface_gap_mm": round(min(values) * 1000.0, 6),
        "maximum_surface_gap_mm": round(max(values) * 1000.0, 6),
    }
    for key, values in gaps.items()
}
critical_intersections = sum(summary[" / ".join(pair)]["intersection_frames"] for pair in critical_pairs)
gaze_excursion = [math.degrees(gaze_directions[0].angle(direction)) for direction in gaze_directions]
gaze_steps = [math.degrees(first.angle(second)) for first, second in zip(gaze_directions, gaze_directions[1:])]
gaze_position_span = max((position - gaze_positions[0]).length for position in gaze_positions)
unique_pairs = set()
for first in moving:
    for second in meshes:
        if first != second:
            unique_pairs.add(tuple(sorted((first, second))))

failures = []
if critical_intersections:
    failures.append("mechanical elbow, forearm, hand or digits intersect the waist lead coil")
if unsafe_shift_hits == 0:
    failures.append("unsafe shifted-cable sensitivity control was not detected")
if len(meshes) != 32 or triangle_count != 16993:
    failures.append(f"unexpected mesh/triangle inventory: {len(meshes)} / {triangle_count}")

result = {
    "id": "V121",
    "source_head": HEAD,
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V121_switch_lead",
    "sample_rate_hz": 60,
    "duration_seconds": duration,
    "sample_count": sample_count,
    "named_section_count": len(meshes),
    "moving_sections": moving,
    "moving_vs_all_unique_pair_count": len(unique_pairs),
    "pair_pose_bvh_checks": len(unique_pairs) * sample_count,
    "triangle_count": triangle_count,
    "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames),
    "critical_clearance": summary,
    "critical_intersection_frame_total": critical_intersections,
    "gaze_yaw_degrees": [round(min(gaze_yaw), 6), round(max(gaze_yaw), 6)],
    "gaze_pitch_degrees": [round(min(gaze_pitch), 6), round(max(gaze_pitch), 6)],
    "gaze_direction_excursion_degrees": [round(min(gaze_excursion), 6), round(max(gaze_excursion), 6)],
    "gaze_max_sample_step_degrees": round(max(gaze_steps), 6),
    "gaze_marker_position_span_mm": round(gaze_position_span * 1000.0, 6),
    "negative_control": {
        "description": "At the first authored pose, a temporary copy of the lead coil was swept in 65 steps from its authored centroid to the elbow-pivot centroid; no source or output pose was modified.",
        "detected": unsafe_shift_hits > 0,
        "intersection_trials": unsafe_shift_hits,
        "trial_count": unsafe_shift_trials,
    },
    "live_owned_bones": 0,
    "failures": failures,
    "passed": not failures,
    "scope": "Exact authored GLB action sampled at 60 Hz with evaluated named-section BVHs. No live chain is installed; discrete BVH is not continuous collision detection.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: result[key] for key in ("sample_count", "named_section_count", "moving_vs_all_unique_pair_count", "pair_pose_bvh_checks", "triangle_count", "authored_contact_pair_count", "critical_intersection_frame_total", "negative_control", "passed", "failures")}, separators=(",", ":")), flush=True)
if failures:
    raise SystemExit(1)
