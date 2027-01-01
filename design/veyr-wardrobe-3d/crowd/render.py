"""Render three copies of the same original rig with matched pose, camera and lighting."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("id", choices=["111", "V405"])
cli.add_argument("out", type=Path)
args = cli.parse_args(sys.argv[sys.argv.index("--") + 1:])
registry = json.loads((here.parent / f"materials/bindings/close-{args.id[0]}.json").read_text())
asset = registry["assets"][args.id]
source = here.parent / f"rigged/{args.id}.glb"
if hashlib.sha256(source.read_bytes()).hexdigest() != asset["sha256"]:
    raise ValueError("Stale source rig")
report = json.loads((here / "evidence.json").read_text())
gains = report["preview_rgb_gains"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 1500, 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.render.filepath = str(args.out.resolve())
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Sky")
scene.world.color = (0.27, 0.32, 0.42)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in scene.objects if o.type == "ARMATURE")
rig.animation_data.action = next(a for a in bpy.data.actions if a.name.startswith("idle-loop"))
rig.animation_data.use_nla = False
scene.frame_set(9)
meshes = [o for o in scene.objects if o.type == "MESH" and o.material_slots]
if {o.name for o in meshes} != set(asset["meshes"]):
    raise ValueError("Imported section mismatch")
bbox = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
height = max(v.z for v in bbox)
width = max(v.x for v in bbox) - min(v.x for v in bbox)
gap = max(height * .53, width * 1.07)
# Freeze only the preview copies at exactly the same skinned pose.
deps = bpy.context.evaluated_depsgraph_get()
copies = []
for obj in meshes:
    data = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    copies.append((data, obj.matrix_world.copy(), obj.name))
    obj.hide_render = True
cache = {}
for position, key in [(-1, "resident/28"), (0, None), (1, "resident/29")]:
    for mesh, matrix, name in copies:
        if key and name == "Cheek paint" and args.id == "111" and not report["preview_marks"][key]:
            continue
        obj = bpy.data.objects.new("Proof " + name, mesh)
        scene.collection.objects.link(obj)
        obj.matrix_world = matrix
        obj.location.x += position * gap
        if key is None:
            continue
        for slot, row in zip(obj.material_slots, asset["meshes"][name], strict=True):
            layer = report["layers"].get(row[1], 0)
            if not layer:
                continue
            if row[3] not in ("semantic", "source-reviewed"):
                raise ValueError("Unexpected dye policy")
            token = (slot.material, key, layer)
            if token not in cache:
                mat = slot.material.copy()
                tree = mat.node_tree
                socket = tree.nodes["Principled BSDF"].inputs["Base Color"]
                original = socket.links[0].from_socket
                multiply = tree.nodes.new("ShaderNodeMixRGB")
                multiply.blend_type = "MULTIPLY"
                multiply.use_clamp = True
                multiply.inputs[0].default_value = 1.0
                multiply.inputs[2].default_value = (*gains[key][layer-1], 1)
                tree.links.new(original, multiply.inputs[1])
                tree.links.new(multiply.outputs[0], socket)
                cache[token] = mat
            slot.link = "OBJECT"
            slot.material = cache[token]

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.006))
ground = bpy.data.materials.new("Slate")
ground.diffuse_color = (.068, .083, .105, 1)
bpy.context.object.data.materials.append(ground)
for location, energy, size, color in [
    ((-3.1,-3.9,5.5), 520, 4.5, (1,.87,.73)),
    ((3.5,-2,3.8), 320, 4.0, (.75,.87,1)),
    ((.5,2.4,4.2), 510, 3.5, (1,.89,.76)),
]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy, light.data.shape, light.data.size, light.data.color = energy, "DISK", size, color
    aim(light, (0,0,height*.55))
bpy.ops.object.camera_add(location=(0,-8,height*.52+.93))
camera = bpy.context.object
scene.camera = camera
aim(camera, (0,0,height*.51))
camera.data.type = "ORTHO"
camera.data.ortho_scale = max(3.08*gap, height*1.76)
bpy.ops.render.render(write_still=True)
