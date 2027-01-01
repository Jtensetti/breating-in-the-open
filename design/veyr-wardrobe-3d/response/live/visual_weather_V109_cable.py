"""Pose-matched Blender proxy renders from exact V109 Godot CPU-skinned data.

An explicitly analytic cable cylinder is added to the claw close-up; it is not
part of the source GLB. These are inspection images, not Godot GPU or
hardware-performance evidence.
"""
from pathlib import Path
import json,sys
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin
src,out=map(Path,sys.argv[sys.argv.index("--")+1:]);out.mkdir(parents=True,exist_ok=True)
d=json.loads(src.read_text());ids={b["index"]:i for i,b in enumerate(d["bones"])}
tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
action=[i for i,r in enumerate(d["samples"]) if r[0]=="action_V109_cable_step" and r[1]>=8]
peak=[]
for i in action:
    value=0
    for name in d["parts"][:d["moving_count"]]:
        v,_=worldskin(d["meshes"][name],ids,tf[i*2:i*2+2]);value=max(value,float(np.linalg.norm(v[0]-v[1],axis=1).max()))
    peak.append(value)
n=action[int(np.argmax(peak))];print("Visual pose",d["samples"][n],"peak m",max(peak),flush=True)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def material(name,props):
    x=bpy.data.materials.new(name);x.use_nodes=True;p=x.node_tree.nodes.get("Principled BSDF");a=x.node_tree.nodes.new("ShaderNodeVertexColor");a.layer_name="Color";x.node_tree.links.new(a.outputs["Color"],p.inputs["Base Color"]);p.inputs["Roughness"].default_value=props.get("roughness",.65);p.inputs["Metallic"].default_value=props.get("metallic",0.);return x
for candidate,label in enumerate(("Authored","Live")):
    coll=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(coll)
    for name,m in d["meshes"].items():
        xyz,faces=worldskin(m,ids,tf[n*2+candidate:n*2+candidate+1]);v=xyz[0][:,[0,2,1]]*np.array([1,-1,1])
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);coll.objects.link(obj)
        colors=mesh.color_attributes.new(name="Color",type="FLOAT_COLOR",domain="POINT");off=0;faceoff=0
        for j,s in enumerate(m["surfaces"]):
            count=len(s["vertices"])//3;fc=len(s["index"])//3;rgba=np.asarray(s["colors"]).reshape(count,4) if len(s["colors"])==count*4 else np.tile(s["material"].get("albedo",[.4,.4,.4,1]),(count,1))
            for k,c in enumerate(rgba):colors.data[off+k].color=c.tolist()
            mesh.materials.append(material(name+str(j),s["material"]))
            for poly in list(mesh.polygons)[faceoff:faceoff+fc]:poly.material_index=j;poly.use_smooth=True
            off+=count;faceoff+=fc
    # Checked cable support from action-check.json: +X in Godot maps to +X in
    # this Blender proxy; Godot (x,y,z) maps to Blender (x,-z,y).
    segments=32;radius=.012312459759414196;axis_y=-.01641050130367279;axis_z=.220
    verts=[]
    for x in (-.65,.65):
        for i in range(segments):
            a=2*np.pi*i/segments;verts.append((x,-axis_z-radius*np.sin(a),axis_y+radius*np.cos(a)))
    faces=[]
    for i in range(segments):faces.append((i,(i+1)%segments,segments+(i+1)%segments,segments+i))
    cable_mesh=bpy.data.meshes.new("Analytic cable");cable_mesh.from_pydata(verts,[],faces);cable_mesh.update();cable=bpy.data.objects.new("Analytic cable",cable_mesh);coll.objects.link(cable)
    cable_material=bpy.data.materials.new("Analytic cable "+label);cable_material.diffuse_color=(.42,.45,.48,1);cable_material.metallic=.6;cable_material.roughness=.32;cable_mesh.materials.append(cable_material)
scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE_NEXT";scene.render.resolution_x=520;scene.render.resolution_y=520;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG";scene.view_settings.look="AgX - Medium High Contrast"
scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.16,.17,.19,1);scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.55
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type="ORTHO"
for loc,power,size in [((3,-4,5),700,4),((-4,-1,3),450,3),((2,4,5),850,3)]:
    bpy.ops.object.light_add(type="AREA",location=loc);light=bpy.context.object;light.data.energy=power;light.data.shape="DISK";light.data.size=size;light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()
allv=[o.matrix_world@v.co for c in (bpy.data.collections["Authored"],bpy.data.collections["Live"]) for o in c.objects for v in o.data.vertices];mi=Vector(tuple(min(v[i] for v in allv) for i in range(3)));ma=Vector(tuple(max(v[i] for v in allv) for i in range(3)));center=(mi+ma)*.5;span=max(ma-mi)
def render(label,direction,target,scale):
    cam.location=target+Vector(direction).normalized()*6;cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.ortho_scale=scale
    for take in ("Authored","Live"):
        for c in ("Authored","Live"):bpy.data.collections[c].hide_render=take!=c
        scene.render.filepath=str(out/(label+"-"+take+".jpg"));bpy.ops.render.render(write_still=True)
for label,direction in (("front",(0,-6,.4)),("quarter",(3,-5,1.3)),("rear",(0,6,.4))):render(label,direction,center,span*1.14)
def section_center(names):
    v=[o.matrix_world@x.co for o in bpy.data.collections["Authored"].objects if o.name in names for x in o.data.vertices];return sum(v,Vector())/len(v)
tattoo=["Reed tattoos","Harness","Jacket body","Riser","Shoulder shell"];claws=["Left claws","Right claws","Left shoe","Right shoe","Left shoe straps","Right shoe straps","Analytic cable"]
render("tattoo-harness-close",(3,5,1.0),section_center(tattoo),span*.42);render("claw-cable-close",(3,-5,.5),section_center(claws),span*.30)
(out/"pose.json").write_text(json.dumps({"id":"V109","source_sha256":d["sha"],"sample":d["samples"][n],"same_pose":True,"camera":"shared orthographic framing per authored/live pair","views":["front","quarter","rear","tattoo-harness-close","claw-cable-close"],"analytic_cable":{"axis":"Godot +X","axis_y_m":axis_y,"axis_z_m":axis_z,"radius_m":radius,"source":"V109 cable close-up plus action-check derivation; not source GLB geometry"},"material_note":"Blender proxy uses captured source vertex colour plus source metallic/roughness. No Godot shader, GPU renderer, alpha sorting, or hardware-performance claim."},indent=2)+"\n")
