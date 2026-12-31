"""Pose-matched Blender review of actual captured plate-812 geometry.

Authored and live meshes come from the same Godot CPU-skin capture at the
worst measured runoff/AABB-clearance action frame.  Small colored markers and
vertical lines are derived annotations for the two lowest cape points; they are
not model geometry or a fluid simulation.
"""
from pathlib import Path
import json, sys
import numpy as np
import bpy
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
    if row[0] == "action_812_runoff" and row[1] == 128
)
print("Visual pose", data["samples"][sample_index], flush=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, source=None, color=None, emission=0.0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get("Principled BSDF")
    if color is None:
        attr = result.node_tree.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Color"
        result.node_tree.links.new(attr.outputs["Color"], shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value = source.get("roughness", 0.65)
        shader.inputs["Metallic"].default_value = source.get("metallic", 0.0)
    else:
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = 0.35
        shader.inputs["Emission Color"].default_value = color
        shader.inputs["Emission Strength"].default_value = emission
    return result


def dominant(mesh, global_bones, threshold=0.5):
    selected = []
    for surface in mesh["surfaces"]:
        weight = np.asarray(surface["weight"]).reshape(-1, 4)
        joint = np.asarray(surface["joint"]).reshape(-1, 4)
        mapped = np.asarray(mesh["bones"])[joint]
        selected.extend(((weight * np.isin(mapped, list(global_bones))).sum(1) > threshold).tolist())
    return np.asarray(selected, dtype=bool)


def bone(name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)


cape_mesh = data["meshes"]["Waxed cape and rain points"]
side_masks = {
    side: dominant(cape_mesh, {bone(f"panel.{side}"), bone(f"vent.{side}")})
    for side in ("L", "R")
}
marker_materials = {
    "L": material("Left runoff annotation", color=(0.12, 0.65, 1.0, 1.0), emission=0.35),
    "R": material("Right runoff annotation", color=(1.0, 0.42, 0.10, 1.0), emission=0.35),
}


def add_marker(collection, point_source, side):
    # Captured coordinates (x,y,z) map to Blender (x,-z,y).
    point = Vector((point_source[0], -point_source[2], point_source[1]))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.018, location=point)
    sphere = bpy.context.object
    for owner in list(sphere.users_collection): owner.objects.unlink(sphere)
    collection.objects.link(sphere)
    sphere.name = f"{side} lowest actual cape point"
    sphere.data.materials.append(marker_materials[side])
    end = Vector((point.x, point.y, 0.46))
    direction = end - point
    midpoint = (point + end) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0045, depth=direction.length, location=midpoint)
    line = bpy.context.object
    for owner in list(line.users_collection): owner.objects.unlink(line)
    collection.objects.link(line)
    line.name = f"{side} gravity runoff ray"
    line.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    line.data.materials.append(marker_materials[side])


points = {}
for state_offset, state_name in ((0, "Authored"), (1, "Live")):
    collection = bpy.data.collections.new(state_name)
    bpy.context.scene.collection.children.link(collection)
    for mesh_name, mesh_data in data["meshes"].items():
        xyz, faces = worldskin(mesh_data, ids, transforms[2 * sample_index + state_offset : 2 * sample_index + state_offset + 1])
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
            mesh.materials.append(material(f"{state_name} {mesh_name} {surface_index}", surface["material"]))
            for polygon in list(mesh.polygons)[polygon_offset : polygon_offset + face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            vertex_offset += count
            polygon_offset += face_count
    cape, _ = worldskin(cape_mesh, ids, transforms[2 * sample_index + state_offset : 2 * sample_index + state_offset + 1])
    points[state_name] = {}
    for side, mask in side_masks.items():
        eligible = cape[0, mask]
        point = eligible[np.isclose(eligible[:, 1], eligible[:, 1].min(), atol=1e-7)].mean(0)
        points[state_name][side] = [float(x) for x in point]
        add_marker(collection, point, side)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 4
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 3
scene.render.resolution_x = 420
scene.render.resolution_y = 420
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.18, 0.19, 0.20, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.65
scene.view_settings.look = "AgX - Medium High Contrast"

bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = "ORTHO"
for location, power, size in [((3, -4, 5), 750, 4), ((-4, -1, 3), 500, 3), ((2, 4, 5), 900, 3)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1.1)) - light.location).to_track_quat("-Z", "Y").to_euler()

all_vertices = [
    obj.matrix_world @ vertex.co
    for collection_name in ("Authored", "Live")
    for obj in bpy.data.collections[collection_name].objects
    if hasattr(obj.data, "vertices")
    for vertex in obj.data.vertices
]
minimum = Vector(tuple(min(v[i] for v in all_vertices) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in all_vertices) for i in range(3)))
center = (minimum + maximum) * 0.5
span = max(maximum - minimum)

views = [
    ("front-quarter", (3, -5, 1.3), center, span * 1.14),
    ("rear-quarter", (3, 5, 1.3), center, span * 1.14),
    ("side", (6, 0, 0.7), center, span * 1.14),
    ("runoff-close", (1.2, 5, 0.35), Vector((0.0, -0.37, 0.78)), 0.92),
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
    "id": "812",
    "source_sha256": data["sha"],
    "sample": data["samples"][sample_index],
    "reason": "worst measured authored/live runoff-point horizontal clearance to a map-case XZ AABB",
    "camera": "shared orthographic pose-matched framing",
    "actual_lowest_cape_points_m": points,
    "annotation_note": "Colored spheres and vertical lines are derived lowest-point/gravity-ray annotations, not model geometry or simulated water.",
    "material_note": "Blender approximated source albedo/metallic/roughness with vertex color; no Godot weather shader.",
}, indent=2) + "\n")
