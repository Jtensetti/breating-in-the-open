"""Matched renders of actual 821 authored/live CPU-skinned geometry.

Frame 32 is the measured right-paw upward reach. Both takes share every camera
and source albedo/metallic/roughness approximation. This is a Blender 4.3.2
geometry proxy, not a Godot GPU or weather-shader capture.
"""
from pathlib import Path
import json, sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

src, out = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
out.mkdir(parents=True, exist_ok=True)
data = json.loads(src.read_text())
ids = {b["index"]: i for i, b in enumerate(data["bones"])}
tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
    len(data["samples"]) * 2, len(ids), 3, 4
)
sample = next(
    i for i, row in enumerate(data["samples"])
    if row[0] == "action_821_haul" and row[1] == 32
)

moving = (
    "Left pleated ventilation gusset", "Right pleated ventilation gusset",
    "Left round ear", "Right round ear", "Short tail",
    "Left flaring coat skirt", "Right flaring coat skirt", "Short front lining",
    "Left raised cornflowers", "Right raised cornflowers", "Two skirt clasps",
)
score = 0.0
for name in moving:
    xyz, _ = worldskin(data["meshes"][name], ids, tf[2 * sample : 2 * sample + 2])
    score = max(score, float(np.linalg.norm(xyz[0] - xyz[1], axis=1).max() * 1000.0))

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, source):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    bsdf = result.node_tree.nodes.get("Principled BSDF")
    color = result.node_tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Color"
    result.node_tree.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = source.get("roughness", 0.65)
    bsdf.inputs["Metallic"].default_value = source.get("metallic", 0.0)
    return result


for take_index, take in enumerate(("Authored", "Live")):
    collection = bpy.data.collections.new(take)
    bpy.context.scene.collection.children.link(collection)
    for name, source in data["meshes"].items():
        xyz, faces = worldskin(source, ids, tf[2 * sample + take_index : 2 * sample + take_index + 1])
        vertices = xyz[0][:, [0, 2, 1]] * np.array([1, -1, 1])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(), [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        colors = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        vertex_offset = polygon_offset = 0
        for surface_index, surface in enumerate(source["surfaces"]):
            count = len(surface["vertices"]) // 3
            face_count = len(surface["index"]) // 3
            rgba = (
                np.asarray(surface["colors"]).reshape(count, 4)
                if len(surface["colors"]) == count * 4
                else np.tile(surface["material"].get("albedo", [0.4, 0.4, 0.4, 1]), (count, 1))
            )
            for index, value in enumerate(rgba):
                colors.data[vertex_offset + index].color = value.tolist()
            mesh.materials.append(material(f"{take}-{name}-{surface_index}", surface["material"]))
            for polygon in list(mesh.polygons)[polygon_offset : polygon_offset + face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            vertex_offset += count
            polygon_offset += face_count

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
# The production worker's Blender build has no OpenImageDenoise support.
# Keep the proxy reproducible by using real 8-sample output without denoising.
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.render.resolution_x = 520
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.20, 0.22, 0.25, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.65
scene.view_settings.view_transform = "AgX"
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
scene.camera = camera
for location, power, size in (((3, -4, 5), 700, 4), ((-4, -1, 3), 500, 3), ((2, 4, 5), 900, 3)):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()

all_vertices = [
    obj.matrix_world @ Vector(vertex.co)
    for collection in (bpy.data.collections["Authored"], bpy.data.collections["Live"])
    for obj in collection.objects for vertex in obj.data.vertices
]
minimum = Vector(tuple(min(vertex[i] for vertex in all_vertices) for i in range(3)))
maximum = Vector(tuple(max(vertex[i] for vertex in all_vertices) for i in range(3)))
center = (minimum + maximum) * 0.5
span = max(maximum - minimum)
views = (
    ("front-quarter", (3, -5, 1.3), center, span * 1.14),
    ("rear", (0, 6, 0.7), center, span * 1.14),
    ("side", (6, 0, 0.7), center, span * 1.14),
    ("right-underarm", (-4, -5, 1.1), Vector((-0.15, -0.02, 1.30)), 0.64),
)
for label, direction, focus, scale in views:
    camera.location = focus + Vector(direction).normalized() * 6
    camera.rotation_euler = (focus - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    for take in ("Authored", "Live"):
        for candidate in ("Authored", "Live"):
            bpy.data.collections[candidate].hide_render = take != candidate
        scene.render.image_settings.file_format = "JPEG"
        scene.render.filepath = str(out / f"{label}-{take}.jpg")
        bpy.ops.render.render(write_still=True)

(out / "pose.json").write_text(json.dumps({
    "id": "821",
    "source_sha256": data["sha"],
    "sample": data["samples"][sample],
    "selection": "measured right-paw maximum-height upward reach",
    "maximum_live_displacement_mm_at_pose": score,
    "moving_sections": list(moving),
    "camera": "shared orthographic pose-matched framing",
    "material_note": "Blender approximated source albedo/metallic/roughness with vertex color; no weather shader",
}, indent=2) + "\n")
