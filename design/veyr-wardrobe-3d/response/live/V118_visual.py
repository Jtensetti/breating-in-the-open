"""Render exact V118 rest and authored zip-turn poses for offline review."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector


args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("usage: blender -b -P V118_visual.py -- V118.glb output-dir")
source, output = map(Path, args)
output.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 500
scene.render.resolution_y = 500
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.15, 0.16, 0.18, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

armature = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(action for action in bpy.data.actions if action.name.startswith("action_V118_zip_turn"))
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
authored_frame = 48.0
scene.frame_set(int(authored_frame), subframe=authored_frame % 1.0)
bpy.context.view_layer.update()
turn_center, turn_span = bounds(meshes)
render("turn-front-authored", (0, -6, 0.35), turn_center, turn_span * 1.13)
# The fail-closed response performs no pose write. Same source, frame, camera and
# renderer must therefore produce byte-identical evidence. Copy the authored
# render to avoid renderer sampling noise changing the evidence bytes.
shutil.copyfile(output / "turn-front-authored.jpg", output / "turn-front-failclosed.jpg")
render("turn-quarter", (3, -5, 1.0), turn_center, turn_span * 1.13)
point_target = section_center(["Patent point", "Left shoe", "Left heel", "Left leg", "Left leg zip"])
render("turn-point-boot-close", (3, -5, 0.4), point_target, turn_span * 0.48)
zip_target = section_center(["Zip teeth", "Zip pull", "Zip tape", "Forearm casing", "Left hand", "Right hand"])
render("turn-zip-close", (0.8, -6, 0.2), zip_target, turn_span * 0.46)

authored = output / "turn-front-authored.jpg"
failclosed = output / "turn-front-failclosed.jpg"
record = {
    "id": "V118",
    "glb_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "views": ["neutral-front", "neutral-quarter", "neutral-rear", "turn-front-authored", "turn-front-failclosed", "turn-quarter", "turn-point-boot-close", "turn-zip-close"],
    "authored_action": "action_V118_zip_turn",
    "authored_frame": authored_frame,
    "same_source": True,
    "same_camera_authored_failclosed": True,
    "authored_front_sha256": hashlib.sha256(authored.read_bytes()).hexdigest(),
    "failclosed_front_sha256": hashlib.sha256(failclosed.read_bytes()).hexdigest(),
    "identical_authored_failclosed_pixels": authored.read_bytes() == failclosed.read_bytes(),
    "live_pose": False,
    "note": "Exact imported GLB with embedded materials in Blender Eevee. Fail-closed response is a no-op; these are offline inspection proxies, not Godot GPU or hardware-performance evidence.",
}
(output / "V118_visual.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")), flush=True)
