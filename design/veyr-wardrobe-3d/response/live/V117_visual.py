"""Render exact V117 rest and authored scan poses for offline comparison."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V117_visual.py -- V117.glb output-dir")
source, output = map(Path, args)
output.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 460
scene.render.resolution_y = 460
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.view_settings.look = "AgX - Medium High Contrast"
if scene.world is None:
    scene.world = bpy.data.worlds.new("V117 review world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.15, 0.16, 0.18, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

rig = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(item for item in bpy.data.actions if item.name.startswith("action_V117_scan"))
rig.animation_data_create()
meshes = [obj for obj in bpy.data.objects if obj.type == "MESH" and obj.find_armature() == rig]

bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
scene.camera = camera
for location, energy, size in [((3.5, -4.5, 5.0), 800, 4.0), ((-4.0, -1.0, 3.5), 500, 3.0), ((2.5, 4.5, 5.0), 900, 3.0)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()


def bounds(objects):
    points = [obj.matrix_world @ Vector(corner) for obj in objects for corner in obj.bound_box]
    low = Vector(tuple(min(point[i] for point in points) for i in range(3)))
    high = Vector(tuple(max(point[i] for point in points) for i in range(3)))
    return (low + high) * 0.5, max(high - low)


def section_center(names):
    selected = [obj for obj in meshes if obj.name in names]
    points = [obj.matrix_world @ Vector(corner) for obj in selected for corner in obj.bound_box]
    return sum(points, Vector()) / len(points)


def render(name, direction, target, scale):
    camera.location = target + Vector(direction).normalized() * 6.0
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = str(output / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)


rig.data.pose_position = "REST"
rig.animation_data.action = None
scene.frame_set(0)
center, span = bounds(meshes)
for name, direction in (("rest-front", (0, -6, 0.35)), ("rest-quarter", (3, -5, 0.8)), ("rest-rear", (0, 6, 0.35))):
    render(name, direction, center, span * 1.13)

rig.data.pose_position = "POSE"
rig.animation_data.action = action
scene.frame_set(32)
bpy.context.view_layer.update()
scan_center, scan_span = bounds(meshes)
render("scan-front", (0, -6, 0.35), scan_center, scan_span * 1.13)
render("scan-quarter", (3, -5, 0.8), scan_center, scan_span * 1.13)
target = section_center([
    "Right silver bracer", "Right hand", "Left antler", "Right antler", "Left forks", "Right forks",
    "Left inner leaves", "Right inner leaves", "Loose locks", "Gathered locks",
])
render("scan-bracer-antler-close", (3, -5, 0.35), target, scan_span * 0.62)

record = {
    "id": "V117",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "views": ["rest-front", "rest-quarter", "rest-rear", "scan-front", "scan-quarter", "scan-bracer-antler-close"],
    "authored_action": "action_V117_scan",
    "authored_frame": 32,
    "same_source": True,
    "live_pose": False,
    "note": "Exact imported GLB with embedded materials in Blender Eevee; authored action only. Offline proxy, not Godot GPU or hardware-performance evidence.",
}
(output / "V117_visual.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")), flush=True)
