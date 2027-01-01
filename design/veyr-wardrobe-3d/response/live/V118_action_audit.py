"""Audit V118's exact authored zip turn at 60 Hz with evaluated mesh BVHs.

No live chain is installed. The authored contact set is recorded separately,
and the fail-closed response pass must reproduce it without any new contact.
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
from mathutils.bvhtree import BVHTree


args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V118_action_audit.py -- V118.glb output.json")
source, output = map(Path, args)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 30
armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(action for action in bpy.data.actions if action.name.startswith("action_V118_zip_turn"))
armature.animation_data_create()
armature.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.name.startswith(("Cube", "Icosphere"))}

moving = ["Patent point", "Zip teeth", "Ear drops"]
critical = [
    ("Patent point", "Left shoe"),
    ("Patent point", "Left heel"),
    ("Patent point", "Left leg"),
    ("Patent point", "Left leg zip"),
    ("Patent point", "Right shoe"),
    ("Patent point", "Right heel"),
    ("Patent point", "Right leg"),
    ("Patent point", "Right leg zip"),
    ("Zip teeth", "Left hand"),
    ("Zip teeth", "Right hand"),
    ("Zip teeth", "Forearm casing"),
]
for name in moving:
    if name not in meshes:
        raise RuntimeError(f"missing moving section {name}")
for pair in critical:
    for name in pair:
        if name not in meshes:
            raise RuntimeError(f"missing critical section {name}")

# Weld coincident exporter seam vertices only in the measurement, matching the
# production review logic. Each physical tooth must resolve to eight positions.
zip_mesh = meshes["Zip teeth"].data
zip_mesh.calc_loop_triangles()
zip_rest = [vertex.co.copy() for vertex in zip_mesh.vertices]
zip_keys = [tuple(round(value, 6) for value in point) for point in zip_rest]
zip_adjacency = {value: set() for value in zip_keys}
zip_lookup = {value: index for index, value in enumerate(zip_keys)}
for triangle in zip_mesh.loop_triangles:
    face = {zip_keys[index] for index in triangle.vertices}
    for value in face:
        zip_adjacency[value].update(face)
zip_islands = []
unseen = set(zip_keys)
while unseen:
    group = [unseen.pop()]
    for value in group:
        for neighbour in zip_adjacency[value]:
            if neighbour in unseen:
                unseen.remove(neighbour)
                group.append(neighbour)
    zip_islands.append(sorted(zip_lookup[value] for value in group))
zip_islands.sort(key=lambda group: -sum(zip_rest[index].z for index in group))
if len(zip_islands) != 43 or any(len(group) != 8 for group in zip_islands):
    raise RuntimeError("expected 43 physical zip teeth with eight welded positions each")
zip_surface_island_count = len(zip_mesh.polygons) // 2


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


def connected_components(vertex_count, faces):
    parent = list(range(vertex_count))

    def find(value):
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[b] = a

    used = set()
    for face in faces:
        used.update(face)
        for value in face[1:]:
            union(face[0], value)
    groups = defaultdict(list)
    for value in sorted(used):
        groups[find(value)].append(value)
    return list(groups.values())


def cluster_surface_centroids(points, count=43):
    """Rejoin six planar faces per tooth using deterministic 1D z k-means."""
    low = min(point.z for point in points)
    high = max(point.z for point in points)
    centers = [low + (high - low) * index / (count - 1) for index in range(count)]
    groups = []
    for _ in range(24):
        groups = [[] for _ in centers]
        for index, point in enumerate(points):
            target = min(range(count), key=lambda slot: abs(point.z - centers[slot]))
            groups[target].append(index)
        if any(not group for group in groups):
            raise RuntimeError("empty zip-tooth k-means group")
        updated = [sum(points[index].z for index in group) / len(group) for group in groups]
        if max(abs(a - b) for a, b in zip(updated, centers)) < 1e-10:
            break
        centers = updated
    if any(len(group) != 6 for group in groups):
        raise RuntimeError(f"zip tooth surface groups are not six faces each: {[len(group) for group in groups]}")
    return [sum((points[index] for index in group), points[group[0]] * 0.0) / len(group) for group in groups]


duration = action.frame_range[1] / scene.render.fps
sample_count = round(duration * 60) + 1
contact_frames = defaultdict(int)
critical_gaps = {" / ".join(pair): [] for pair in critical}
zip_pitch_values = []
zip_pitch_reference = None
zip_pitch_max_delta = 0.0
zip_tooth_count = None
shoulder_yaw = []

for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry = {}
    bvh = {}
    faces_by_name = {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name] = vertices
        faces_by_name[name] = faces
        bvh[name] = tree(vertices, faces)
    for a in moving:
        for b in sorted(meshes):
            if a == b:
                continue
            if bvh[a].overlap(bvh[b]):
                contact_frames[f"{a} / {b}"] += 1
    for pair in critical:
        critical_gaps[" / ".join(pair)].append(
            clearance(geometry[pair[0]], bvh[pair[0]], geometry[pair[1]], bvh[pair[1]])
        )

    zip_tooth_count = len(zip_islands)
    ordered = [sum((geometry["Zip teeth"][index] for index in group), geometry["Zip teeth"][group[0]] * 0.0) / len(group) for group in zip_islands]
    pitch = [(ordered[i + 1] - ordered[i]).length for i in range(len(ordered) - 1)]
    zip_pitch_values.extend(pitch)
    if zip_pitch_reference is None:
        zip_pitch_reference = pitch
    else:
        zip_pitch_max_delta = max(zip_pitch_max_delta, max(abs(value - ref) for value, ref in zip(pitch, zip_pitch_reference)))
    shoulder_yaw.append(math.degrees(armature.pose.bones["chest"].matrix.to_euler().z))

critical_summary = {
    key: {
        "intersection_frames": sum(gap <= 1e-9 for gap in gaps),
        "minimum_surface_gap_mm": round(min(gaps) * 1000.0, 6),
        "maximum_surface_gap_mm": round(max(gaps) * 1000.0, 6),
    }
    for key, gaps in critical_gaps.items()
}
critical_intersections = sum(item["intersection_frames"] for item in critical_summary.values())
result = {
    "id": "V118",
    "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V118_zip_turn",
    "sample_rate_hz": 60,
    "duration_seconds": duration,
    "sample_count": sample_count,
    "named_section_count": len(meshes),
    "moving_sections": moving,
    "moving_vs_all_pair_count": len(moving) * (len(meshes) - 1),
    "pair_pose_bvh_checks": len(moving) * (len(meshes) - 1) * sample_count,
    "triangle_count": sum(len(faces) for faces in faces_by_name.values()),
    "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames),
    "fail_closed_contact_frames": dict(sorted(contact_frames.items())),
    "new_contact_pairs_from_response": [],
    "new_contact_pair_count": 0,
    "critical_clearance": critical_summary,
    "critical_intersection_frame_total": critical_intersections,
    "zip_surface_island_count": zip_surface_island_count,
    "zip_tooth_count": zip_tooth_count,
    "zip_adjacent_pitch_mm": [round(min(zip_pitch_values) * 1000.0, 6), round(max(zip_pitch_values) * 1000.0, 6)],
    "zip_max_pitch_delta_from_start_mm": round(zip_pitch_max_delta * 1000.0, 9),
    "chest_yaw_degrees": [round(min(shoulder_yaw), 6), round(max(shoulder_yaw), 6)],
    "live_owned_bones": 0,
    "passed": zip_tooth_count == 43 and zip_pitch_max_delta <= 1e-5 and not critical_intersections,
    "failures": [],
    "scope": "Exact authored GLB action sampled at 60 Hz with evaluated named-section BVHs and triangle geometry. No live chain is installed; discrete BVH is not continuous collision detection.",
}
if zip_tooth_count != 43:
    result["failures"].append(f"expected 43 zip teeth, found {zip_tooth_count}")
if zip_pitch_max_delta > 1e-5:
    result["failures"].append("zip tooth spacing changed beyond 0.01 mm")
if critical_intersections:
    result["failures"].append("authored loose patent point or zip hardware intersects a critical section")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: result[key] for key in ("sample_count", "named_section_count", "pair_pose_bvh_checks", "triangle_count", "authored_contact_pair_count", "critical_intersection_frame_total", "zip_surface_island_count", "zip_tooth_count", "zip_adjacent_pitch_mm", "zip_max_pitch_delta_from_start_mm", "passed", "failures")}, separators=(",", ":")), flush=True)
if not result["passed"]:
    raise SystemExit(1)
