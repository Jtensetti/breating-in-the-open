"""Blender visual proxy of actual V104 Godot CPU-skinned authored and live
geometry at an identical action pose. Not a Godot GPU image or alpha-sort test."""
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
idx=[i for i,r in enumerate(d['samples']) if r[0]=='action_V104_signal' and r[1]>=10]
# Choose the greatest translucent shell deflection during the signal action.
v,_=worldskin(d['meshes']['Left translucent shell'],ids,tf[np.ravel([[i*2,i*2+1] for i in idx])])
n=idx[int(np.linalg.norm(v[::2]-v[1::2],axis=2).max(1).argmax())]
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
for label,dir in [('front',(0,-6,.4)),('quarter',(3,-5,1.3)),('rear',(0,6,.4))]:
 cam.location=center+Vector(dir).normalized()*6;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span*1.14
 for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
rosette=bpy.data.collections['Authored'].objects.get('Left translucent shell')
rv=[rosette.matrix_world@v.co for v in rosette.data.vertices]
target=sum(rv,Vector())/len(rv);cam.location=target+Vector((5,-3,.5)).normalized()*6;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span*.38
for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/('shell-close-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'V104','source_sha256':d['sha'],'sample':d['samples'][n],'camera':'shared orthographic pose-matched framing','material_note':'Blender approximated source albedo/metallic/roughness with vertex color. The shell is rendered as opaque here: no weather shader, alpha transmission, sorting, Godot GPU renderer, or hardware-performance claim.'},indent=2)+'\n')
