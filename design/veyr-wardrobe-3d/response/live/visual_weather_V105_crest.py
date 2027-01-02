"""Blender proxy of actual Godot CPU-skinned V105 authored/live geometry.

Matched samples and shared cameras are used. This is not a Godot GPU image,
weather-shader validation, or hardware-performance measurement.
"""
from pathlib import Path
import json, sys
import numpy as np
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

src, out = map(Path, sys.argv[sys.argv.index("--") + 1:])
out.mkdir(parents=True, exist_ok=True)
d = json.loads(src.read_text())
ids = {b["index"]: i for i, b in enumerate(d["bones"])}
tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(d["samples"]) * 2, len(ids), 3, 4)
indices = [i for i, r in enumerate(d["samples"]) if r[0] == "action_V105_points"]
# Frame 64 at 60 Hz is the source pose sheet's frame 32: the deepest squat,
# with knees bent, both heels planted and both heel coils compressed.
sample_index = next(i for i in indices if d["samples"][i][1] == 64)
print("Visual pose", d["samples"][sample_index], flush=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(label, source):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    vertex = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Color"
    mat.node_tree.links.new(vertex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = source.get("roughness", 0.65)
    bsdf.inputs["Metallic"].default_value = source.get("metallic", 0.0)
    return mat

for take_index, take_name in enumerate(("Authored", "Live")):
    collection = bpy.data.collections.new(take_name)
    bpy.context.scene.collection.children.link(collection)
    for name, mesh_data in d["meshes"].items():
        xyz, faces = worldskin(mesh_data, ids, tf[2 * sample_index + take_index:2 * sample_index + take_index + 1])
        vertices = xyz[0][:, [0, 2, 1]] * np.array([1, -1, 1])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(), [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        colors = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        vertex_offset = 0
        face_offset = 0
        for surface_index, surface in enumerate(mesh_data["surfaces"]):
            count = len(surface["vertices"]) // 3
            face_count = len(surface["index"]) // 3
            rgba = np.array(surface["colors"]).reshape(count, 4) if len(surface["colors"]) == count * 4 else np.tile(surface["material"].get("albedo", [0.4, 0.4, 0.4, 1]), (count, 1))
            for k, row in enumerate(rgba):
                colors.data[vertex_offset + k].color = row.tolist()
            mesh.materials.append(material(f"{take_name}-{name}-{surface_index}", surface["material"]))
            for polygon in list(mesh.polygons)[face_offset:face_offset + face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            vertex_offset += count
            face_offset += face_count

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 16
scene.render.image_settings.color_mode = "RGB"
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.image_settings.quality = 85
scene.render.resolution_percentage = 100
scene.render.resolution_x = 560
scene.render.resolution_y = 560
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.20, 0.23, 0.25, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.7
scene.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
scene.camera = camera
for location, power, size in [((3, -4, 5), 700, 4), ((-4, -1, 3), 500, 3), ((2, 4, 5), 900, 3)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()

all_vertices = [obj.matrix_world @ vertex.co for collection in (bpy.data.collections["Authored"], bpy.data.collections["Live"]) for obj in collection.objects for vertex in obj.data.vertices]
minimum = Vector(tuple(min(v[i] for v in all_vertices) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in all_vertices) for i in range(3)))
center = (minimum + maximum) * 0.5
span = max(maximum - minimum)

def render_pair(label, target, direction, scale):
    camera.location = target + Vector(direction).normalized() * 6
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    for take in ("Authored", "Live"):
        for name in ("Authored", "Live"):
            bpy.data.collections[name].hide_render = take != name
        scene.render.filepath = str(out / f"{label}-{take}.jpg")
        bpy.ops.render.render(write_still=True)

for label, direction in (("front", (0, -6, 0.5)), ("quarter", (3, -5, 1.2)), ("rear", (0, 6, 0.7))):
    render_pair(label, center, direction, span * 1.15)

def mesh_center(collection_name, names):
    vertices = []
    collection = bpy.data.collections[collection_name]
    for name in names:
        obj = collection.objects.get(name)
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
    return sum(vertices, Vector()) / len(vertices)

render_pair("crest-horn-collar-close", mesh_center("Authored", ["Short crest", "Combed hair", "Left horn", "Right horn", "Work collar"]), (0, -6, 0.3), span * 0.36)
render_pair("metal-hand-case-close", mesh_center("Authored", ["Left hand", "Left tool case", "Left elbow cap"]), (0, -6, 0.3), span * 0.32)
render_pair("heel-coils-close", mesh_center("Authored", ["Left heel coil", "Right heel coil", "Left shoe", "Right shoe"]), (0, -6, 0.2), span * 0.32)

(out / "pose.json").write_text(json.dumps({
    "id": "V105",
    "source_sha256": d["sha"],
    "sample": d["samples"][sample_index],
    "camera": "Shared orthographic pose-matched framing for each authored/live pair",
    "focus": ["short crest between animator-owned horns and collar", "left metal hand reaching the tan case", "both planted shoes and compressed heel coils"],
    "material_note": "Blender approximated source albedo/metallic/roughness with vertex color; no weather shader or Godot GPU renderer claim"
}, indent=2) + "\n")
