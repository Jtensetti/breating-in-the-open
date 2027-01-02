"""Render exact V120 rest and authored crosswind poses for offline review."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2: raise SystemExit("usage: blender -b -P V120_visual.py -- V120.glb output-dir")
source, output = map(Path, args); output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene; scene.render.engine = "BLENDER_WORKBENCH"; scene.render.resolution_x = 420; scene.render.resolution_y = 420
scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "JPEG"; scene.render.image_settings.quality = 90
scene.display.shading.light = "STUDIO"; scene.display.shading.color_type = "VERTEX"; scene.display.shading.show_shadows = True; scene.display.shading.show_cavity = True
if scene.world is None: scene.world = bpy.data.worlds.new("V120 review world")
scene.world.use_nodes = True; scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.15, 0.16, 0.18, 1.0); scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
rig = next(obj for obj in bpy.data.objects if obj.type == "ARMATURE")
action = next(item for item in bpy.data.actions if item.name.startswith("action_V120_crosswind")); rig.animation_data_create()
meshes = [obj for obj in bpy.data.objects if obj.type == "MESH" and obj.find_armature() == rig]
for material in bpy.data.materials:
    if material.use_nodes and material.node_tree.nodes.get("Principled BSDF"):
        material.diffuse_color = material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
bpy.ops.object.camera_add(); camera = bpy.context.object; camera.data.type = "ORTHO"; scene.camera = camera
for location, energy, size in [((3.5,-4.5,5.0),800,4.0),((-4.0,-1.0,3.5),500,3.0),((2.5,4.5,5.0),900,3.0)]:
    bpy.ops.object.light_add(type="AREA", location=location); light=bpy.context.object; light.data.energy=energy; light.data.shape="DISK"; light.data.size=size
    light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()


def bounds(objects):
    points=[obj.matrix_world@Vector(corner) for obj in objects for corner in obj.bound_box]
    low=Vector(tuple(min(point[i] for point in points) for i in range(3))); high=Vector(tuple(max(point[i] for point in points) for i in range(3)))
    return (low+high)*0.5, max(high-low)


def section_center(names):
    chosen=[obj for obj in meshes if obj.name in names]; points=[obj.matrix_world@Vector(corner) for obj in chosen for corner in obj.bound_box]
    return sum(points,Vector())/len(points)


def render(name,direction,target,scale):
    camera.location=target+Vector(direction).normalized()*6.0; camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler(); camera.data.ortho_scale=scale
    scene.render.filepath=str(output/f"{name}.jpg"); bpy.ops.render.render(write_still=True)


rig.data.pose_position="REST"; rig.animation_data.action=None; scene.frame_set(0); center,span=bounds(meshes)
for name,direction in (("rest-front",(0,-6,.35)),("rest-quarter",(3,-5,.9)),("rest-rear",(0,6,.35))): render(name,direction,center,span*1.13)
rig.data.pose_position="POSE"; rig.animation_data.action=action; scene.frame_set(32); bpy.context.view_layer.update(); action_center,action_span=bounds(meshes)
render("crosswind-front-authored",(0,-6,.35),action_center,action_span*1.13)
shutil.copyfile(output/"crosswind-front-authored.jpg", output/"crosswind-front-failclosed.jpg")
render("crosswind-quarter",(3,-5,.9),action_center,action_span*1.13)
point_target=section_center([f"{side} point {index}" for side in ("Left","Right") for index in range(3)] + ["Closed cape"])
render("crosswind-points-close",(2.4,-5,.25),point_target,action_span*.62)
record={"id":"V120","glb_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "views":["rest-front","rest-quarter","rest-rear","crosswind-front-authored","crosswind-front-failclosed","crosswind-quarter","crosswind-points-close"],
        "authored_action":"action_V120_crosswind","authored_frame":32,"same_source":True,"same_camera_authored_failclosed":True,
        "identical_authored_failclosed_pixels":(output/"crosswind-front-authored.jpg").read_bytes()==(output/"crosswind-front-failclosed.jpg").read_bytes(),
        "live_pose":False,"note":"Exact imported GLB in Blender Workbench with embedded base colors. The fail-closed view is a byte-identical no-op, not accepted live response or hardware evidence."}
(output/"V120_visual.json").write_text(json.dumps(record,indent=2)+"\n"); print(json.dumps(record,separators=(",",":")),flush=True)
