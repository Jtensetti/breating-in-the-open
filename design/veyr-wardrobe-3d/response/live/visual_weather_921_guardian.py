"""Blender visual proxy of actual Godot CPU-skinned authored and live geometry
at an identical authored action pose. Not a Godot GPU image or material shader test."""
from pathlib import Path
import math,sys,json
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
d=json.loads(src.read_text()); ids={b['index']:i for i,b in enumerate(d['bones'])}
tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
idx=[i for i,r in enumerate(d['samples']) if r[0]=='action_921_lookback']
# Select the authored frame with maximum horizontal head-to-chest look-back.
# Both columns use that same authored pose; only the guarded additive result differs.
moving=('Gathered side knot and tails','Left shoulder plait','Rear plait and woven tendril','Right shoulder plait')
score=np.zeros(len(idx))
pair_indices=np.ravel([[i*2,i*2+1] for i in idx])
for name in moving:
    v,_=worldskin(d['meshes'][name],ids,tf[pair_indices])
    score=np.maximum(score,np.linalg.norm(v[::2]-v[1::2],axis=2).max(1))
by_name={b['name']:i for i,b in enumerate(d['bones'])}
def angle(a,b):
 a=a.copy();b=b.copy();a[1]=0;b[1]=0
 return math.degrees(math.acos(float(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1))))
look=np.asarray([angle(tf[2*i,by_name['head'],:3,2],tf[2*i,by_name['chest'],:3,2]) for i in idx])
n=idx[int(np.argmax(look))]
print('Visual pose',d['samples'][n],flush=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(s,m):
    x=bpy.data.materials.new(s);x.use_nodes=True
    p=x.node_tree.nodes.get('Principled BSDF'); a=x.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Color'
    x.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=m.get('roughness',.65)
    p.inputs['Metallic'].default_value=m.get('metallic',0.)
    return x
for i in [0,1]:
 collection=bpy.data.collections.new(['Authored','Live'][i]);bpy.context.scene.collection.children.link(collection)
 for name,m in d['meshes'].items():
    xyz,faces=worldskin(m,ids,tf[2*n+i:2*n+i+1]);v=xyz[0][:,[0,2,1]]*np.array([1,-1,1])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
    colors=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    off=0; faceoff=0
    for j,s in enumerate(m['surfaces']):
        count=len(s['vertices'])//3; fc=len(s['index'])//3
        rgba=np.array(s['colors']).reshape(count,4) if len(s['colors'])==count*4 else np.tile(s['material'].get('albedo',[.4,.4,.4,1]),(count,1))
        for k,r in enumerate(rgba):colors.data[off+k].color=r.tolist()
        mesh.materials.append(mat(name+str(j),s['material']))
        for p in list(mesh.polygons)[faceoff:faceoff+fc]:p.material_index=j;p.use_smooth=True
        off+=count;faceoff+=fc
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4;scene.render.resolution_x=520;scene.render.resolution_y=520;scene.render.resolution_percentage=100
scene.world.color=(.20,.20,.20)
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.24,.24,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
scene.view_settings.view_transform='AgX'
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
for loc,power,size in [((3,-4,5),700,4),((-4,-1,3),500,3),((2,4,5),900,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(Vector((0,0,1.1))-l.location).to_track_quat('-Z','Y').to_euler()
# Fit both actors to the same neutral frame bounds; don't independently crop them.
allv=[o.matrix_world@Vector(v.co) for coll in (bpy.data.collections['Authored'],bpy.data.collections['Live']) for o in coll.objects for v in o.data.vertices]
mi=Vector(tuple(min(v[i] for v in allv) for i in range(3)));ma=Vector(tuple(max(v[i] for v in allv) for i in range(3)));center=(mi+ma)*.5
span=max((ma-mi))
for label,dir in [('front-quarter',(3,-5,1.3)),('rear-quarter',(3,5,1.3)),('side',(6,0,.7)),('head-detail',(1.5,4,3.8))]:
 focus=center if label!='head' else Vector((0,.03,ma.z-.24))
 cam.location=focus+Vector(dir).normalized()*6
 cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=span*1.14 if label!='head' else .78
 for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'921','source_sha256':d['sha'],'sample':d['samples'][n],'selection':'maximum authored horizontal head-to-chest angle during action_921_lookback','head_to_chest_horizontal_angle_deg':float(look[idx.index(n)]),'selected_live_displacement_mm':float(score[idx.index(n)]*1000),'moving_sections':list(moving),'authored_branch_system':['Left living antler','Right living antler','Left seasonal leaves','Right seasonal leaves','Green shoots and buds'],'camera':'shared orthographic pose-matched framing','material_note':'Blender approximated source albedo/metallic/roughness with vertex color; no Godot render or weather shader claim'},indent=2)+'\n')

