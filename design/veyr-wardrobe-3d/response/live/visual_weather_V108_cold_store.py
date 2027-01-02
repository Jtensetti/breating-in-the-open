"""Matched Blender proxy renders from exact V108 Godot CPU-skinned data."""
from pathlib import Path
import json,sys
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from audit_hair_stress import worldskin
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True);d=json.loads(src.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])};tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
action=[i for i,r in enumerate(d['samples']) if r[0]=='action_v108_reach'];peak=[]
for i in action:
 v,_=worldskin(d['meshes']['cape'],ids,tf[i*2:i*2+2]);peak.append(float(np.linalg.norm(v[0]-v[1],axis=1).max()))
n=action[int(np.argmax(peak))];bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,props):
 x=bpy.data.materials.new(name);x.use_nodes=True;p=x.node_tree.nodes.get('Principled BSDF');a=x.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Color';x.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=props.get('roughness',.65);p.inputs['Metallic'].default_value=props.get('metallic',0.);return x
for candidate,label in enumerate(('Authored','Live')):
 coll=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(coll)
 for name,m in d['meshes'].items():
  xyz,faces=worldskin(m,ids,tf[n*2+candidate:n*2+candidate+1]);v=xyz[0][:,[0,2,1]]*np.array([1,-1,1]);mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);coll.objects.link(obj);colors=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT');off=0;faceoff=0
  for j,s in enumerate(m['surfaces']):
   count=len(s['vertices'])//3;fc=len(s['index'])//3;props=s.get('material',{});rgba=np.asarray(s.get('colors',[])).reshape(count,4) if len(s.get('colors',[]))==count*4 else np.tile(props.get('albedo',[.42,.48,.40,1]),(count,1))
   for k,c in enumerate(rgba):colors.data[off+k].color=c.tolist()
   mesh.materials.append(material(name+str(j),props))
   for poly in list(mesh.polygons)[faceoff:faceoff+fc]:poly.material_index=j;poly.use_smooth=True
   off+=count;faceoff+=fc
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=500;scene.render.resolution_y=500;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.view_settings.look='AgX - Medium High Contrast';scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.17,.19,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
for loc,power,size in [((3,-4,5),700,4),((-4,-1,3),450,3),((2,4,5),850,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=power;light.data.shape='DISK';light.data.size=size;light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat('-Z','Y').to_euler()
allv=[o.matrix_world@v.co for c in (bpy.data.collections['Authored'],bpy.data.collections['Live']) for o in c.objects for v in o.data.vertices];mi=Vector(tuple(min(v[i] for v in allv) for i in range(3)));ma=Vector(tuple(max(v[i] for v in allv) for i in range(3)));center=(mi+ma)*.5;span=max(ma-mi)
def render(label,direction,target,scale):
 cam.location=target+Vector(direction).normalized()*6;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 for take in ('Authored','Live'):
  for c in ('Authored','Live'):bpy.data.collections[c].hide_render=take!=c
  scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
for label,direction in (('front',(0,-6,.4)),('quarter',(3,-5,1.3)),('rear',(0,6,.4))):render(label,direction,center,span*1.14)
def section_center(names):
 v=[o.matrix_world@x.co for o in bpy.data.collections['Authored'].objects if o.name in names for x in o.data.vertices];return sum(v,Vector())/len(v)
render('sleeve-close',(3,-5,.5),section_center(['sleeve_upper.R','bellows.R','sleeve_fore.R','paw.R','case_front','case_side.L','case_side.R']),span*.42);render('flap-close',(2,6,.8),section_center(['cape']),span*.28)
(out/'pose.json').write_text(json.dumps({'id':'V108','source_sha256':d['sha'],'sample':d['samples'][n],'same_pose':True,'camera':'shared orthographic framing per authored/live pair','views':['front','quarter','rear','sleeve-close','flap-close'],'material_note':'Blender proxy uses captured source vertex colour plus source metallic/roughness. No Godot shader, GPU renderer or hardware-performance claim.'},indent=2)+'\n')
