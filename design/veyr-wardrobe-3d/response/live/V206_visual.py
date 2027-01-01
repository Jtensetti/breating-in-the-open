"""Pose-matched Blender proxy renders from exact V206 CPU-skinned capture bytes.

The images are offline inspection proxies. They do not prove Godot GPU output,
alpha ordering, physical cloth, continuous collision, or hardware performance.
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
tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
    len(d["samples"]) * 2, len(ids), 3, 4
)
action = [i for i, row in enumerate(d["samples"])
          if row[0] == "action_V206_rider_turn" and row[1] >= 8]
peaks = []
for sample in action:
    peak = 0.0
    for name in d["parts"][:d["moving_count"]]:
        vertices, _ = worldskin(d["meshes"][name], ids,
                                tf[sample * 2:sample * 2 + 2])
        peak = max(peak, float(np.linalg.norm(vertices[0] - vertices[1], axis=1).max()))
    peaks.append(peak)
selected = action[int(np.argmax(peaks))]
print("V206 visual pose", d["samples"][selected], "peak_m", max(peaks), flush=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, props):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    vertex = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Color"
    mat.node_tree.links.new(vertex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = props.get("roughness", 0.65)
    bsdf.inputs["Metallic"].default_value = props.get("metallic", 0.0)
    return mat

for candidate, label in enumerate(("Authored", "Live")):
    collection = bpy.data.collections.new(label)
    bpy.context.scene.collection.children.link(collection)
    for name, mesh_data in d["meshes"].items():
        xyz, faces = worldskin(mesh_data, ids,
                               tf[selected * 2 + candidate:selected * 2 + candidate + 1])
        vertices = xyz[0][:, [0, 2, 1]] * np.array([1, -1, 1])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(), [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        colors = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
        offset = 0
        face_offset = 0
        for surface_index, surface in enumerate(mesh_data["surfaces"]):
            count = len(surface["vertices"]) // 3
            face_count = len(surface["index"]) // 3
            rgba = (np.asarray(surface["colors"]).reshape(count, 4)
                    if len(surface["colors"]) == count * 4 else
                    np.tile(surface["material"].get("albedo", [0.4, 0.4, 0.4, 1]), (count, 1)))
            for i, color in enumerate(rgba):
                colors.data[offset + i].color = color.tolist()
            mesh.materials.append(material(f"{name}-{surface_index}", surface["material"]))
            for polygon in list(mesh.polygons)[face_offset:face_offset + face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            offset += count
            face_offset += face_count

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 8
scene.render.resolution_x = 420
scene.render.resolution_y = 420
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.13, 0.15, 0.18, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.6
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
scene.camera = camera
for location, power, size in [((3, -4, 5), 750, 4), ((-4, -1, 3), 500, 3), ((2, 4, 5), 900, 3)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()

all_vertices = [obj.matrix_world @ vertex.co
                for collection in (bpy.data.collections["Authored"], bpy.data.collections["Live"])
                for obj in collection.objects for vertex in obj.data.vertices]
minimum = Vector(tuple(min(v[i] for v in all_vertices) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in all_vertices) for i in range(3)))
center = (minimum + maximum) * 0.5
span = max(maximum - minimum)

def render(label, direction, target, scale):
    camera.location = target + Vector(direction).normalized() * 6
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    for take in ("Authored", "Live"):
        for collection in ("Authored", "Live"):
            bpy.data.collections[collection].hide_render = take != collection
        scene.render.filepath = str(out / f"{label}-{take}.jpg")
        bpy.ops.render.render(write_still=True)

for label, direction in (("front", (0, -6, 0.4)), ("quarter", (3, -5, 1.2)), ("rear", (0, 6, 0.5))):
    render(label, direction, center, span * 1.14)

def section_center(names):
    vertices = [obj.matrix_world @ vertex.co
                for obj in bpy.data.collections["Authored"].objects if obj.name in names
                for vertex in obj.data.vertices]
    return sum(vertices, Vector()) / len(vertices)

crest = ["Turquoise crown", "Crescent", "Brow and gaze", "Throat and head"]
left_panel = ["Left riding skirt", "Left jacket vent", "Joined legs and scaled ankles", "Left coverts", "Tail fan 0"]
right_panel = ["Right riding skirt", "Right jacket vent", "Joined legs and scaled ankles", "Right coverts", "Tail fan 0"]
drops = ["Left ruby drop", "Right ruby drop", "Turquoise crown", "Throat and head", "Left standing collar", "Right standing collar"]
render("crest-close", (2.5, -5, 1.0), section_center(crest), span * 0.31)
render("left-panel-close", (2.5, -5, 0.5), section_center(left_panel), span * 0.54)
render("right-panel-close", (-2.5, -5, 0.5), section_center(right_panel), span * 0.54)
render("drops-close", (0, -6, 0.2), section_center(drops), span * 0.34)

(out / "V206_visual_pose.json").write_text(json.dumps({
    "id": "V206",
    "source_sha256": d["sha"],
    "sample": d["samples"][selected],
    "same_pose_authored_live": True,
    "peak_owned_vertex_delta_mm": max(peaks) * 1000.0,
    "camera": "Shared orthographic framing per authored/live pair.",
    "views": ["front", "quarter", "rear", "crest-close", "left-panel-close", "right-panel-close", "drops-close"],
    "material_note": "Blender proxy uses captured source vertex colour plus source metallic/roughness. No Godot GPU, alpha-sorting, continuous-collision, physical-cloth, or hardware-performance claim."
}, indent=2) + "\n")
