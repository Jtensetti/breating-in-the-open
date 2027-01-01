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
idx=[i for i,r in enumerate(d['samples']) if r[0]=='action_S101_line_change']
# Select the authored frame with maximum left/right split-sole height transfer.
# Both columns use that same authored pose; only the guarded additive result differs.
moving=('Ear drops','Left gathered cuff','Left yellow tabs','Nape drop','Right gathered cuff','Right yellow tabs')
score=np.zeros(len(idx))
pair_indices=np.ravel([[i*2,i*2+1] for i in idx])
for name in moving:
    v,_=worldskin(d['meshes'][name],ids,tf[pair_indices])
    score=np.maximum(score,np.linalg.norm(v[::2]-v[1::2],axis=2).max(1))
authored_tf=tf[np.asarray(idx)*2]
floors={}
for side in ('Left','Right'):
 inner,_=worldskin(d['meshes'][side+' inner pad'],ids,authored_tf)
 outer,_=worldskin(d['meshes'][side+' outer pad'],ids,authored_tf)
 floors[side]=np.minimum(inner[:,:,1].min(1),outer[:,:,1].min(1))*1000
transfer=floors['Left']-floors['Right']
n=idx[int(np.argmax(np.abs(transfer)))]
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
def focus_for(names):
 pts=[]
 for name in names:
  xyz,_=worldskin(d['meshes'][name],ids,tf[2*n:2*n+1])
  pts.extend((xyz[0][:,[0,2,1]]*np.array([1,-1,1])).tolist())
 return Vector(np.asarray(pts).mean(0).tolist())
elbow_focus=focus_for(['Left gathered cuff','Forearm casing','Hinge','Upper casing'])
sole_focus=focus_for(['Left inner pad','Left outer pad','Right inner pad','Right outer pad'])
views=[('front-quarter',(3,-5,1.3),center,span*1.14),('rear-quarter',(3,5,1.3),center,span*1.14),('elbow-detail',(-5,-3,1.2),elbow_focus,.66),('sole-detail',(3,-4,2),sole_focus,.58)]
for label,dir,focus,scale in views:
 cam.location=focus+Vector(dir).normalized()*6
 cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=scale
 for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'S101','source_sha256':d['sha'],'sample':d['samples'][n],'selection':'maximum absolute authored left-vs-right lowest split-pad height during action_S101_line_change','left_minus_right_lowest_pad_mm':float(transfer[idx.index(n)]),'selected_live_displacement_mm':float(score[idx.index(n)]*1000),'moving_sections':list(moving),'authored_only_systems':['Inner/Outer split-sole bones','Sole/foot/shin/thigh bones','shell and prosthetic arm bones'],'camera':'shared orthographic pose-matched framing','material_note':'Blender approximated source albedo/metallic/roughness with vertex color; no Godot render or weather shader claim'},indent=2)+'\n')

