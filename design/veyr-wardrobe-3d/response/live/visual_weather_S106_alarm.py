"""Render pose-matched Blender proxies of captured Godot CPU-skinned geometry.

These compare authored and guarded geometry at maximum authored wing span. They
are neither Godot GPU captures nor runtime material-shader tests.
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
assert d["id"] == "S106" and d["sha"] == "01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3"
ids = {b["index"]:i for i,b in enumerate(d["bones"])}
tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(d["samples"])*2, len(ids), 3, 4)
action = [i for i,row in enumerate(d["samples"]) if row[0] == "action_S106_braking_stroke"]
moving = tuple(d["parts"][:d["moving_count"]])
pair_indices = np.ravel([[i*2,i*2+1] for i in action])
score = np.zeros(len(action))
for name in moving:
    xyz,_ = worldskin(d["meshes"][name], ids, tf[pair_indices])
    score = np.maximum(score, np.linalg.norm(xyz[::2]-xyz[1::2], axis=2).max(1))
wing_names=[f"Left fan {i}" for i in range(5)]+[f"Right fan {i}" for i in range(5)]+["Left coverts","Right coverts"]
wing_xyz=[worldskin(d["meshes"][name],ids,tf[np.asarray(action)*2])[0] for name in wing_names]
wings=np.concatenate(wing_xyz,axis=1)
span=wings[:,:,0].max(1)-wings[:,:,0].min(1)
n = action[int(np.argmax(span))]
print("Visual pose", d["samples"][n], flush=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, source):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    c = m.node_tree.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Color"
    m.node_tree.links.new(c.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = source.get("roughness", .65)
    p.inputs["Metallic"].default_value = source.get("metallic", 0.)
    if source.get("emission_enabled"):
        p.inputs["Emission Color"].default_value = (*source.get("emission",[0,0,0]),1)
        p.inputs["Emission Strength"].default_value = source.get("emission_energy",1.)
    return m

for take_index,take in enumerate(("Authored","Live")):
    collection = bpy.data.collections.new(take)
    bpy.context.scene.collection.children.link(collection)
    for name,source in d["meshes"].items():
        xyz,faces = worldskin(source,ids,tf[2*n+take_index:2*n+take_index+1])
        vertices = xyz[0][:,[0,2,1]]*np.array([1,-1,1])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(),[],faces)
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        collection.objects.link(obj)
        colors = mesh.color_attributes.new(name="Color",type="FLOAT_COLOR",domain="POINT")
        offset = face_offset = 0
        for surface_index,surface in enumerate(source["surfaces"]):
            count,face_count = len(surface["vertices"])//3,len(surface["index"])//3
            rgba = np.array(surface["colors"]).reshape(count,4) if len(surface["colors"]) == count*4 else np.tile(surface["material"].get("albedo",[.4,.4,.4,1]),(count,1))
            for j,value in enumerate(rgba):
                colors.data[offset+j].color = value.tolist()
            mesh.materials.append(material(name+str(surface_index),surface["material"]))
            for polygon in list(mesh.polygons)[face_offset:face_offset+face_count]:
                polygon.material_index = surface_index
                polygon.use_smooth = True
            offset += count
            face_offset += face_count

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.24,.24,.24,1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .7
scene.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
scene.camera = camera
for location,power,size in [((3,-4,5),700,4),((-4,-1,3),500,3),((2,4,5),900,3)]:
    bpy.ops.object.light_add(type="AREA",location=location)
    light = bpy.context.object
    light.data.energy,light.data.shape,light.data.size = power,"DISK",size
    light.rotation_euler = (Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()
all_vertices = [obj.matrix_world@Vector(vertex.co) for coll in (bpy.data.collections["Authored"],bpy.data.collections["Live"]) for obj in coll.objects for vertex in obj.data.vertices]
minimum = Vector(tuple(min(v[i] for v in all_vertices) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in all_vertices) for i in range(3)))
center = (minimum+maximum)*.5
span = max(maximum-minimum)
views = [
    ("front",(0,-6,.5),center,span*1.14),
    ("rear",(0,6,.5),center,span*1.14),
    ("top",(0,0,6),center,span*1.14),
    ("case-tail",(0,6,.25),Vector((0,center.y,center.z-.22)),.86),
]
for label,direction,focus,scale in views:
    camera.location = focus+Vector(direction).normalized()*6
    camera.rotation_euler = (focus-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale = scale
    for take in ("Authored","Live"):
        for coll in ("Authored","Live"):
            bpy.data.collections[coll].hide_render = take != coll
        scene.render.image_settings.file_format = "JPEG"
        scene.render.filepath = str(out/(label+"-"+take+".jpg"))
        bpy.ops.render.render(write_still=True)
(out/"pose.json").write_text(json.dumps({
    "id":"S106","source_sha256":d["sha"],"sample":d["samples"][n],
    "selection":"maximum authored left-to-right wing span during action_S106_braking_stroke",
    "selected_live_displacement_mm":float(score[action.index(n)]*1000),"moving_sections":list(moving),
    "camera":"shared orthographic pose-matched framing; front, rear, top and rear case/tail detail",
    "material_note":"Blender approximation of source albedo, metallic, roughness, emission and vertex colour; no Godot GPU brightness/bloom claim",
},indent=2)+"\n")
