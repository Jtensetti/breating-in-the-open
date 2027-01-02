"""Pose-matched authored/live review for plate 831 at the measured paw press."""
from pathlib import Path
import json, sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

src, out = map(Path, sys.argv[sys.argv.index("--") + 1 :])
out.mkdir(parents=True, exist_ok=True)
data = json.loads(src.read_text())
ids = {b["index"]: i for i, b in enumerate(data["bones"])}
transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
    len(data["samples"]) * 2, len(ids), 3, 4
)
sample_index = next(
    i for i, row in enumerate(data["samples"])
    if row[0] == "action_831_press" and row[1] == 55
)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def make_material(name, source):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    attr = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Color"
    mat.node_tree.links.new(attr.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = source.get("roughness", 0.65)
    shader.inputs["Metallic"].default_value = source.get("metallic", 0.0)
    return mat


for state_offset, state_name in ((0, "Authored"), (1, "Live")):
    collection = bpy.data.collections.new(state_name)
    bpy.context.scene.collection.children.link(collection)
    for mesh_name, mesh_data in data["meshes"].items():
        xyz, faces = worldskin(
            mesh_data, ids,
            transforms[2 * sample_index + state_offset : 2 * sample_index + state_offset + 1],
        )
        vertices = xyz[0][:, [0, 2, 1]] * np.array([1.0, -1.0, 1.0])
        mesh = bpy.data.meshes.new(mesh_name)
        mesh.from_pydata(vertices.tolist(), [], faces)
        mesh.update()
        obj = bpy.data.objects.new(mesh_name, mesh)
        collection.objects.link(obj)
        colors = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        vertex_offset = polygon_offset = 0
        for surface_index, surface in enumerate(mesh_data["surfaces"]):
            count, face_count = len(surface["vertices"]) // 3, len(surface["index"]) // 3
            rgba = (
                np.asarray(surface["colors"]).reshape(count, 4)
                if len(surface["colors"]) == count * 4
                else np.tile(surface["material"].get("albedo", [0.4, 0.4, 0.4, 1]), (count, 1))
            )
            for index, row in enumerate(rgba):
                colors.data[vertex_offset + index].color = row.tolist()
            mesh.materials.append(make_material(f"{state_name} {mesh_name} {surface_index}", surface["material"]))
            for polygon in list(mesh.polygons)[polygon_offset : polygon_offset + face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            vertex_offset += count
            polygon_offset += face_count

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 420
scene.render.resolution_y = 420
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.18, 0.19, 0.20, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.7
scene.view_settings.look = "AgX - Medium High Contrast"

bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = "ORTHO"
for location, power, size in [((3, -4, 5), 900, 4), ((-4, -1, 3), 550, 3), ((2, 4, 5), 1000, 3)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()

verts = [
    obj.matrix_world @ v.co
    for collection_name in ("Authored", "Live")
    for obj in bpy.data.collections[collection_name].objects
    for v in obj.data.vertices
]
minimum = Vector(tuple(min(v[i] for v in verts) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in verts) for i in range(3)))
center = (minimum + maximum) * 0.5
span = max(maximum - minimum)
detail = [
    obj.matrix_world @ v.co
    for collection_name in ("Authored", "Live")
    for obj in bpy.data.collections[collection_name].objects
    if obj.name in {
        "Left baker sleeve", "Right baker sleeve", "Left gathered cuff",
        "Right gathered cuff", "Left paw", "Right paw",
    }
    for v in obj.data.vertices
]
detail_min = Vector(tuple(min(v[i] for v in detail) for i in range(3)))
detail_max = Vector(tuple(max(v[i] for v in detail) for i in range(3)))
detail_center = (detail_min + detail_max) * 0.5
detail_span = max(detail_max - detail_min)
views = [
    ("front-quarter", (3, -5, 1.4), center, span * 1.12),
    ("rear-quarter", (3, 5, 1.4), center, span * 1.12),
    ("side", (6, 0, 1.0), center, span * 1.12),
    ("press-sleeves-close", (2.0, -5, 1.1), detail_center, detail_span * 1.25),
]
for label, direction, focus, scale in views:
    camera.location = focus + Vector(direction).normalized() * 6
    camera.rotation_euler = (focus - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    for take in ("Authored", "Live"):
        for collection_name in ("Authored", "Live"):
            bpy.data.collections[collection_name].hide_render = take != collection_name
        scene.render.filepath = str(out / f"{label}-{take}.jpg")
        bpy.ops.render.render(write_still=True)

(out / "pose.json").write_text(json.dumps({
    "id": "831",
    "source_sha256": data["sha"],
    "sample": data["samples"][sample_index],
    "reason": "frame 55 is the shared measured maximum-forward paw press",
    "camera": "shared orthographic pose-matched framing",
    "material_note": "Blender approximates imported vertex colour, metallic and roughness; no Godot weather shader.",
}, indent=2) + "\n")
