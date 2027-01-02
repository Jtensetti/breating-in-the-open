"""Audit V117's authored overhead scan against exact named-section BVHs.

The bark is the temporary fixture documented by src/review_horn_garden.py;
it is absent from the source character. Sampling is discrete, not CCD.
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
    raise SystemExit("usage: blender -b -P V117_scan_audit.py -- V117.glb output.json")
source, output = map(Path, args)

HEAD = "620658874be15ef68cf60dece19c9588baa07e0f"
BARK_Y = -0.81
SENSOR_LENGTH = 0.137
BARK_BOX = (-0.622, 0.154, BARK_Y - 0.23, BARK_Y, 0.0, 2.38)
UNSAFE_BARK_BOX = (BARK_BOX[0], BARK_BOX[1], BARK_BOX[2] + 0.35, BARK_BOX[3] + 0.35, BARK_BOX[4], BARK_BOX[5])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 24
rig = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(item for item in bpy.data.actions if item.name.startswith("action_V117_scan"))
rig.animation_data_create()
rig.animation_data.action = action
meshes = {obj.name: obj for obj in bpy.data.objects if obj.type == "MESH" and obj.find_armature() == rig}

critical = [
    "Right silver bracer", "Left antler", "Right antler", "Left forks", "Right forks",
    "Left inner leaves", "Right inner leaves", "Left outer leaves", "Right outer leaves",
    "Left hand", "Right hand",
]
moving = critical + ["Loose locks", "Gathered locks", "Left swept locks", "Right swept locks"]
missing = [name for name in moving if name not in meshes]
if missing:
    raise RuntimeError(f"missing named sections: {missing}")


def world_geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    matrix = evaluated.matrix_world
    vertices = [matrix @ vertex.co for vertex in mesh.vertices]
    faces = [tuple(poly.vertices) for poly in mesh.polygons]
    evaluated.to_mesh_clear()
    return vertices, faces


def make_tree(vertices, faces):
    return BVHTree.FromPolygons(vertices, faces, all_triangles=False, epsilon=1e-6)


def box_tree(box):
    x0, x1, y0, y1, z0, z1 = box
    vertices = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    faces = [(0, 1, 2, 3), (4, 5, 6, 7)] + [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)]
    return make_tree(vertices, faces)


def surface_gap(vertices_a, tree_a, vertices_b, tree_b):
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


bark = box_tree(BARK_BOX)
unsafe_bark = box_tree(UNSAFE_BARK_BOX)
duration = action.frame_range[1] / scene.render.fps
sample_count = round(duration * 60) + 1
contact_frames = defaultdict(int)
bark_hits = {name: 0 for name in critical}
unsafe_bark_hits = {name: 0 for name in critical}
bark_gaps = {name: [] for name in critical}
tip_clearances = []
measurements = defaultdict(list)

# Deduplicate moving-vs-all unordered pairs while retaining full named-section coverage.
pairs = []
for a in moving:
    for b in sorted(meshes):
        if a == b:
            continue
        pair = tuple(sorted((a, b)))
        if pair not in pairs:
            pairs.append(pair)

for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry = {}
    trees = {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name] = vertices
        trees[name] = make_tree(vertices, faces)
    for a, b in pairs:
        if trees[a].overlap(trees[b]):
            contact_frames[f"{a} / {b}"] += 1
    for name in critical:
        hits = len(trees[name].overlap(bark))
        bark_hits[name] += int(hits > 0)
        unsafe_bark_hits[name] += int(bool(trees[name].overlap(unsafe_bark)))
        bark_gaps[name].append(min(vertex.y - BARK_Y for vertex in geometry[name]))
    grip = rig.matrix_world @ rig.pose.bones["GripR"].head
    head = rig.matrix_world @ rig.pose.bones["head"].head
    measurements["grip_height_m"].append(grip.z)
    measurements["grip_above_head_m"].append(grip.z - head.z)
    measurements["sensor_gap_m"].append(grip.y - SENSOR_LENGTH - BARK_Y)
    measurements["bracer_gap_m"].append(min(vertex.y - BARK_Y for vertex in geometry["Right silver bracer"]))
    # Antler roots are intentionally seated in the hair. Audit only the exact
    # top 15% of each antler/fork section as the reproducible tip region.
    tip_points = []
    for name in ("Left antler", "Right antler", "Left forks", "Right forks"):
        z_values = sorted(point.z for point in geometry[name])
        cutoff = z_values[max(0, math.floor(len(z_values) * 0.85) - 1)]
        tip_points.extend(point for point in geometry[name] if point.z >= cutoff)
    head_hair = ("Brows and mouth", "Cheeks and nose bridge", "Combed hair", "Gathered locks", "Loose locks", "Nape", "Left swept locks", "Right swept locks")
    clearance = min(trees[name].find_nearest(point)[3] for point in tip_points for name in head_hair if trees[name].find_nearest(point))
    tip_clearances.append(clearance)
    measurements["antler_tip_to_head_hair_gap_m"].append(clearance)

bark_summary = {
    name: {
        "intersection_frames": bark_hits[name],
        "minimum_signed_y_gap_mm": round(min(bark_gaps[name]) * 1000.0, 6),
        "maximum_signed_y_gap_mm": round(max(bark_gaps[name]) * 1000.0, 6),
    }
    for name in critical
}
ranges = {key: [round(min(values), 9), round(max(values), 9)] for key, values in measurements.items()}
unsafe = sum(item["intersection_frames"] for item in bark_summary.values())
negative_hits = sum(unsafe_bark_hits.values())
result = {
    "id": "V117",
    "source_head": HEAD,
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "clip": "action_V117_scan",
    "sample_rate_hz": 60,
    "duration_seconds": duration,
    "sample_count": sample_count,
    "named_section_count": len(meshes),
    "moving_sections": moving,
    "critical_bark_sections": critical,
    "named_pair_count": len(pairs),
    "named_pair_pose_checks": len(pairs) * sample_count,
    "bark_section_pose_checks": len(critical) * sample_count,
    "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames),
    "temporary_bark_fixture": {"box_m": list(BARK_BOX), "source": "src/review_horn_garden.py"},
    "bark_clearance": bark_summary,
    "bark_intersection_frame_total": unsafe,
    "antler_tip_selection": "Top 15% by world Z of each exact antler/fork section at each sample; nearest exact named head/hair section triangle.",
    "antler_tip_sample_point_count_range": "frame-dependent exact vertex subset",
    "negative_control": {
        "description": "The same bark BVH translated 0.35 m toward the actor, deliberately unsafe and never installed.",
        "box_m": list(UNSAFE_BARK_BOX),
        "intersection_frames_by_section": unsafe_bark_hits,
        "intersection_frame_total": negative_hits,
        "detected": negative_hits > 0,
    },
    "ranges": ranges,
    "passed": unsafe == 0 and negative_hits > 0,
    "failures": (["Authored critical section intersects the temporary bark fixture."] if unsafe else []) + (["Deliberately unsafe shifted-bark negative control was not detected."] if negative_hits == 0 else []),
    "scope": "Exact imported authored action sampled at 60 Hz with exact named-section BVHs and a documented temporary bark proxy; discrete sampling is not CCD and does not establish a live-response pass.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: result[key] for key in ("sample_count", "named_section_count", "named_pair_count", "named_pair_pose_checks", "bark_section_pose_checks", "authored_contact_pair_count", "bark_intersection_frame_total", "negative_control", "passed")}, separators=(",", ":")), flush=True)
raise SystemExit(0 if result["passed"] else 1)
