"""Pose-matched Blender proxy renders from exact V111 Godot CPU-skinned data."""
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
action=[i for i,r in enumerate(d["samples"]) if r[0]=="action_V111_sample_current" and r[1]>=8]
peak=[]
for i in action:
    value=0
    for name in d["parts"][:d["moving_count"]]:
        v,_=worldskin(d["meshes"][name],ids,tf[i*2:i*2+2]);value=max(value,float(np.linalg.norm(v[0]-v[1],axis=1).max()))
    peak.append(value)
n=action[int(np.argmax(peak))];neutral=next(i for i,r in enumerate(d["samples"]) if r[0]=="idle-loop" and r[1]==0)
print("V111 visual action pose",d["samples"][n],"peak m",max(peak),"neutral",d["samples"][neutral],flush=True)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def material(name,props):
    x=bpy.data.materials.new(name);x.use_nodes=True;p=x.node_tree.nodes.get("Principled BSDF");a=x.node_tree.nodes.new("ShaderNodeVertexColor");a.layer_name="Color";x.node_tree.links.new(a.outputs["Color"],p.inputs["Base Color"]);x.node_tree.links.new(a.outputs["Alpha"],p.inputs["Alpha"]);p.inputs["Roughness"].default_value=props.get("roughness",.65);p.inputs["Metallic"].default_value=props.get("metallic",0.);x.surface_render_method="DITHERED";x.use_transparency_overlap=False;return x
def build(label,sample,candidate):
    coll=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(coll)
    for name,m in d["meshes"].items():
        xyz,faces=worldskin(m,ids,tf[sample*2+candidate:sample*2+candidate+1]);v=xyz[0][:,[0,2,1]]*np.array([1,-1,1])
        mesh=bpy.data.meshes.new(label+name);mesh.from_pydata(v.tolist(),[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);coll.objects.link(obj)
        colors=mesh.color_attributes.new(name="Color",type="FLOAT_COLOR",domain="POINT");off=0;faceoff=0
        for j,s in enumerate(m["surfaces"]):
            count=len(s["vertices"])//3;fc=len(s["index"])//3;rgba=np.asarray(s["colors"]).reshape(count,4) if len(s["colors"])==count*4 else np.tile(s["material"].get("albedo",[.4,.4,.4,1]),(count,1))
            for k,c in enumerate(rgba):colors.data[off+k].color=c.tolist()
            mesh.materials.append(material(label+name+str(j),s["material"]))
            for poly in list(mesh.polygons)[faceoff:faceoff+fc]:poly.material_index=j;poly.use_smooth=True
            off+=count;faceoff+=fc
for candidate,label in enumerate(("Authored","Live")):build(label,n,candidate)
build("Neutral",neutral,0)
scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE_NEXT";scene.eevee.taa_render_samples=4;scene.render.resolution_x=400;scene.render.resolution_y=400;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="JPEG";scene.view_settings.look="AgX - Medium High Contrast"
scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.13,.15,.18,1);scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.55
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type="ORTHO"
for loc,power,size in [((3,-4,5),700,4),((-4,-1,3),450,3),((2,4,5),850,3)]:
    bpy.ops.object.light_add(type="AREA",location=loc);light=bpy.context.object;light.data.energy=power;light.data.shape="DISK";light.data.size=size;light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()
allv=[o.matrix_world@v.co for c in (bpy.data.collections["Authored"],bpy.data.collections["Live"]) for o in c.objects for v in o.data.vertices];mi=Vector(tuple(min(v[i] for v in allv) for i in range(3)));ma=Vector(tuple(max(v[i] for v in allv) for i in range(3)));center=(mi+ma)*.5;span=max(ma-mi)
def render(label,direction,target,scale,takes=("Authored","Live")):
    cam.location=target+Vector(direction).normalized()*6;cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.ortho_scale=scale
    for take in takes:
        for c in ("Authored","Live","Neutral"):bpy.data.collections[c].hide_render=take!=c
        scene.render.filepath=str(out/(label+"-"+take+".jpg"));bpy.ops.render.render(write_still=True)
def section_center(names):
    v=[o.matrix_world@x.co for o in bpy.data.collections["Authored"].objects if o.name in names for x in o.data.vertices];return sum(v,Vector())/len(v)
for label,direction in (("action-front",(0,-6,.4)),("action-quarter",(3,-5,1.3)),("action-rear",(0,6,.4))):render(label,direction,center,span*1.14)
render("feeler-close",(-2,-5,.5),section_center(["Topknot","Left feelers","Right feelers","Altimeter","Combed hair","Crown"]),span*.34)
render("wing-root-close",(3,5,.7),section_center(["Left long wing","Left lesser wing","Right long wing","Right lesser wing","Wing sockets","Vented stock"]),span*.48)
render("neutral-front",(0,-6,.3),center,span*1.14,("Neutral",));render("neutral-rear",(0,6,.3),center,span*1.14,("Neutral",))
(out/"V111-visual-pose.json").write_text(json.dumps({"id":"V111","source_sha256":d["sha"],"action_sample":d["samples"][n],"neutral_sample":d["samples"][neutral],"same_pose_authored_live":True,"camera":"shared orthographic framing per authored/live pair","views":["action-front","action-quarter","action-rear","feeler-close","wing-root-close","neutral-front","neutral-rear"],"material_note":"Blender proxy uses captured source vertex colour/alpha plus source metallic/roughness. It is not a Godot GPU, alpha-sorting, or hardware-performance result."},indent=2)+"\n")
