"""Pack edited opaque sections on one UV sheet and preserve their colours per corner."""
from math import radians
import bpy


def prepare(parts):
    """Call after modelling, before export. Does not reduce or join the editable meshes."""
    materials = {}
    palette = set()
    for part in parts:
        data = part.data
        original = list(data.materials)
        palette.update(original)
        if any(m.diffuse_color[3] < .999 for m in original):
            raise ValueError(f"{part.name}: keep translucent panels on a separate pass")
        tones = data.color_attributes.new(name="Dye", type="BYTE_COLOR", domain="CORNER")
        slots = {}
        assignments = []
        for face in data.polygons:
            material = original[face.material_index]
            hardware = material.metallic >= .35
            if hardware not in materials:
                name = "Hardware" if hardware else "Dyed surfaces"
                mat = bpy.data.materials.new(name)
                mat.use_nodes = True
                nodes = mat.node_tree.nodes
                shader = nodes.get("Principled BSDF")
                shader.inputs["Metallic"].default_value = .7 if hardware else 0
                shader.inputs["Roughness"].default_value = .34 if hardware else .66
                dye = nodes.new("ShaderNodeVertexColor")
                dye.layer_name = tones.name
                dye.location = (-400, 180)
                mat.node_tree.links.new(dye.outputs["Color"], shader.inputs["Base Color"])
                materials[hardware] = mat
            for index in face.loop_indices:
                tones.data[index].color = material.diffuse_color
            assignments.append(slots.setdefault(hardware, len(slots)))
        data.materials.clear()
        for key in slots:
            data.materials.append(materials[key])
        for face, index in zip(data.polygons, assignments):
            face.material_index = index
        data.update()
    for mat in palette:
        if not mat.users:
            bpy.data.materials.remove(mat)
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=radians(62), island_margin=.0014,
                                 margin_method="ADD", scale_to_bounds=True)
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")
    for part in parts:
        if not part.data.uv_layers.active:
            raise RuntimeError(f"No UV layer on {part.name}")
    return len(materials)
