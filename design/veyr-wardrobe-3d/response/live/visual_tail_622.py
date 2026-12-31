"""Blender visual proxy of actual Godot CPU-skinned authored and live geometry
at an identical headwind-fold pose. Not a Godot GPU image or material shader test."""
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
idx=[i for i,r in enumerate(d['samples']) if r[0]=='action_622_fold_headwind' and r[1]>4]
# Choose actual headwind-fold pose with greatest tail deflection.
v,_=worldskin(d['meshes']['Tail fan 0'],ids,tf[np.ravel([[i*2,i*2+1] for i in idx])])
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
        palette={'Tail fan -1':(.8,.33,.13,1),'Tail fan 0':(.9,.65,.15,1),'Tail fan 1':(.6,.22,.11,1)}
        color=palette.get(name,(.08,.35,.17,1) if 'coat' in name else (.32,.35,.4,1))
        rgba=np.tile(color,(count,1))
        for k,r in enumerate(rgba):colors.data[off+k].color=r.tolist()
        mesh.materials.append(mat(name+str(j),{}))
        for p in list(mesh.polygons)[faceoff:faceoff+fc]:p.material_index=j;p.use_smooth=True
        off+=count;faceoff+=fc
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True;scene.cycles.max_bounces=4;scene.render.resolution_x=520;scene.render.resolution_y=520;scene.render.resolution_percentage=100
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
for label,dir in [('rear-quarter',(3,5,1.3)),('side',(6,0,.7))]:
 cam.location=center+Vector(dir).normalized()*6;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span*1.14
 for take in ('Authored','Live'):
    for c in ('Authored','Live'):bpy.data.collections[c].hide_render=(take!=c)
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out/(label+'-'+take+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'622','source_sha256':d['sha'],'sample':d['samples'][n],'camera':'shared orthographic pose-matched framing of captured contact sections, excludes unsampled mesh sections','material_note':'Diagnostic colors only: three tail fans individually orange/gold/rust, coat green, other named contacts grey; no weather shader'},indent=2)+'\n')
