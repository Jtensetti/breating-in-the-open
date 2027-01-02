"""Sample V119 spread-to-tuck at 60 Hz with exact imported mesh BVHs."""
from __future__ import annotations
import hashlib, json, math, sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V119_action_audit.py -- V119.glb output.json")
source, output = map(Path, args)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = 24
armature = next(o for o in bpy.data.objects if o.type == "ARMATURE")
action = next(a for a in bpy.data.actions if a.name.startswith("action_V119_spread_to_tuck"))
armature.animation_data_create()
armature.animation_data.action = action
meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(("Cube", "Icosphere"))}
moving = ["Plait", "Left feelers", "Right feelers", "Left long wing", "Left lesser wing", "Right long wing", "Right lesser wing", "Left pouch", "Right pouch"]
critical = [("Plait", n) for n in ("Wing sockets", "Left long wing", "Left lesser wing", "Right long wing", "Right lesser wing")]
for name in moving:
    if name not in meshes: raise RuntimeError(f"missing moving section {name}")
for pair in critical:
    if pair[1] not in meshes: raise RuntimeError(f"missing critical section {pair[1]}")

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
all_pairs = [pair for pair in combinations(sorted(meshes), 2) if pair[0] in moving or pair[1] in moving]
contact_frames = defaultdict(int)
critical_gaps = {" / ".join(pair): [] for pair in critical}
pouch_delta = []
for sample in range(sample_count):
    frame = sample * scene.render.fps / 60.0
    base = math.floor(frame)
    scene.frame_set(base, subframe=frame - base)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    geometry, bvh = {}, {}
    for name, obj in meshes.items():
        vertices, faces = world_geometry(obj, depsgraph)
        geometry[name], bvh[name] = vertices, tree(vertices, faces)
    for a, b in all_pairs:
        if bvh[a].overlap(bvh[b]): contact_frames[f"{a} / {b}"] += 1
    for pair in critical:
        critical_gaps[" / ".join(pair)].append(clearance(geometry[pair[0]], bvh[pair[0]], geometry[pair[1]], bvh[pair[1]]))
    left_z = sum(v.z for v in geometry["Left pouch"]) / len(geometry["Left pouch"])
    right_z = sum(v.z for v in geometry["Right pouch"]) / len(geometry["Right pouch"])
    pouch_delta.append((left_z - right_z) * 1000.0)
critical_summary = {key: {"intersection_frames": sum(g <= 1e-9 for g in gaps), "minimum_surface_gap_mm": round(min(gaps) * 1000.0, 6), "maximum_surface_gap_mm": round(max(gaps) * 1000.0, 6)} for key, gaps in critical_gaps.items()}
unsafe = sum(item["intersection_frames"] for item in critical_summary.values())
result = {
    "id": "V119", "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "clip": "action_V119_spread_to_tuck",
    "sample_rate_hz": 60, "duration_seconds": duration, "sample_count": sample_count,
    "moving_sections": moving, "named_section_count": len(meshes), "moving_vs_all_unique_pair_count": len(all_pairs),
    "pair_pose_checks": len(all_pairs) * sample_count, "authored_contact_frames": dict(sorted(contact_frames.items())),
    "authored_contact_pair_count": len(contact_frames), "critical_plait_wing_clearance": critical_summary,
    "critical_intersection_frame_total": unsafe,
    "pouch_center_height_delta_mm": [round(min(pouch_delta), 6), round(max(pouch_delta), 6)],
    "pouch_relative_delta_from_first_mm": [round(min(v - pouch_delta[0] for v in pouch_delta), 6), round(max(v - pouch_delta[0] for v in pouch_delta), 6)],
    "passed": unsafe == 0, "failures": [] if unsafe == 0 else ["Authored plait intersects wing root, hinge, or membrane in sampled spread-to-tuck action."],
    "scope": "Exact imported authored action sampled at 60 Hz; pouch heights are descriptive; discrete BVH is not continuous collision detection and does not establish a live-response pass.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: result[k] for k in ("sample_count", "named_section_count", "moving_vs_all_unique_pair_count", "pair_pose_checks", "authored_contact_pair_count", "critical_intersection_frame_total", "pouch_center_height_delta_mm", "passed")}, separators=(",", ":")), flush=True)
if not result["passed"]: raise SystemExit(1)
