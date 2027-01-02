"""Render exact V116 rest and authored kneel poses for offline review."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V116_visual.py -- V116.glb output-dir")
source, output = map(Path, args)
output.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 520
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.15, 0.16, 0.18, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(action for action in bpy.data.actions if action.name.startswith("action_V116_kneel"))
armature.animation_data_create()
meshes = [obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.name.startswith(("Cube", "Icosphere"))]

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


armature.data.pose_position = "REST"
armature.animation_data.action = None
scene.frame_set(0)
center, span = bounds(meshes)
for name, direction in (("neutral-front", (0, -6, 0.35)), ("neutral-quarter", (3, -5, 1.0)), ("neutral-rear", (0, 6, 0.35))):
    render(name, direction, center, span * 1.13)

armature.data.pose_position = "POSE"
armature.animation_data.action = action
scene.frame_set(51, subframe=0.2)
bpy.context.view_layer.update()
kneel_center, kneel_span = bounds(meshes)
render("kneel-front", (0, -6, 0.35), kneel_center, kneel_span * 1.13)
render("kneel-quarter", (3, -5, 1.0), kneel_center, kneel_span * 1.13)
target = section_center(
    [
        "Left lamellar row 1", "Left lamellar row 2", "Left lamellar row 3",
        "Right lamellar row 1", "Right lamellar row 2", "Right lamellar row 3",
        "Left boot fastenings", "Right boot fastenings",
    ]
)
render("kneel-lamella-close", (3, -5, 0.6), target, kneel_span * 0.58)

record = {
    "id": "V116",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "views": ["neutral-front", "neutral-quarter", "neutral-rear", "kneel-front", "kneel-quarter", "kneel-lamella-close"],
    "authored_action": "action_V116_kneel",
    "authored_frame": 51.2,
    "same_source": True,
    "live_pose": False,
    "note": "Exact imported GLB with its embedded materials in Blender Eevee. These are offline inspection proxies, not Godot GPU or hardware-performance evidence.",
}
(output / "V116_visual.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")), flush=True)
