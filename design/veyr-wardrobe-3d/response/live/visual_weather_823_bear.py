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
idx=[i for i,r in enumerate(d['samples']) if r[0]=='action_823_lean']
# Use the actual minimum front/back depth of the authored girdle in the riding
# lean. The side knot and toggles remain authored while eleven affected sections
# show the guarded additive response at the identical pose.
moving=('Short tawny tail','Left cup ear','Right cup ear','Left riding skirt','Right riding skirt','Left red horse','Right red horse','Long tie','Short tie','Dark coat underlap','Riding pocket')
score=np.zeros(len(idx))
pair_indices=np.ravel([[i*2,i*2+1] for i in idx])
for name in moving:
    v,_=worldskin(d['meshes'][name],ids,tf[pair_indices])
    score=np.maximum(score,np.linalg.norm(v[::2]-v[1::2],axis=2).max(1))
girdle_mesh=d['meshes']['Cloth girdle']
girdle,_=worldskin(girdle_mesh,ids,tf[pair_indices])
waist_bone=next(b['index'] for b in d['bones'] if b['name']=='WaistFold')
mask=[]
for surface in girdle_mesh['surfaces']:
    count=len(surface['vertices'])//3
    joints=np.asarray(surface['joint']).reshape(count,-1)
    weights=np.asarray(surface['weight']).reshape(count,-1)
    bound=np.asarray([girdle_mesh['bones'][j] for j in joints.flat]).reshape(joints.shape)
    mask.extend(np.where(bound==waist_bone,weights,0).sum(1)>.2)
mask=np.asarray(mask)
hips_bone=next(b['index'] for b in d['bones'] if b['name']=='hips')
hips_tf=tf[pair_indices[::2],ids[hips_bone]]
authored=girdle[::2]
local=np.asarray([np.linalg.solve(t[:,:3],(v-t[:,3]).T).T for v,t in zip(authored,hips_tf)])
weighted=local[:,mask]
compression=(weighted.max(1)-weighted.min(1))[:,1]
n=idx[int(np.argmin(compression))]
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
for label,dir in [('quarter',(3,-5,1.3)),('rear-quarter',(3,5,1.3)),('side',(6,0,.7)),('head',(1.5,4,3.8))]:
 focus=center if label!='head' else Vector((0,.03,ma.z-.24))
 cam.location=focus+Vector(dir).normalized()*6
 cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=span*1.14 if label!='head' else .78
 for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'823','source_sha256':d['sha'],'sample':d['samples'][n],'selection':'minimum local axis-1 extent of Cloth girdle vertices weighted above 0.2 to WaistFold in action_823_lean','waistfold_weighted_vertices':int(mask.sum()),'compression_axis_extent_mm':float(compression[idx.index(n)]*1000),'selected_live_displacement_mm':float(score[idx.index(n)]*1000),'moving_sections':list(moving),'camera':'shared orthographic pose-matched framing','material_note':'Blender approximated source albedo/metallic/roughness with vertex color; no weather shader'},indent=2)+'\n')

