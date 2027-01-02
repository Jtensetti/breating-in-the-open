"""Blender visual proxy of actual Godot CPU-skinned V103 authored/live geometry
at one identical overhead-inspection pose. This is not a Godot GPU image."""
from pathlib import Path
import json,sys
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

source,out=map(Path,sys.argv[sys.argv.index('--')+1:]); out.mkdir(parents=True,exist_ok=True)
d=json.loads(source.read_text()); ids={b['index']:i for i,b in enumerate(d['bones'])}
tf=np.fromfile(source.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
indices=[i for i,row in enumerate(d['samples']) if row[0]=='action_V103_overhead_inspect']
wing,_=worldskin(d['meshes']['Right fore wing'],ids,tf[np.ravel([[i*2,i*2+1] for i in indices])])
sample=indices[int(np.linalg.norm(wing[::2]-wing[1::2],axis=2).max(1).argmax())]
print('Visual pose',d['samples'][sample],flush=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def material(name,take):
    mat=bpy.data.materials.new(name+take); mat.diffuse_color=(.76,.18,.035,1)
    if 'wing' in name.lower(): mat.diffuse_color=(.88,.42,.09,.58); mat.metallic=.1; mat.roughness=.28
    elif 'hair' in name.lower() or 'bun' in name.lower() or 'locks' in name.lower(): mat.diffuse_color=(.24,.035,.02,1); mat.roughness=.45
    elif any(x in name.lower() for x in ('hand','nape','cheeks','ear','feelers','tail')): mat.diffuse_color=(.52,.20,.09,1); mat.roughness=.58
    elif 'glass' in name.lower(): mat.diffuse_color=(.08,.06,.05,1); mat.metallic=.35; mat.roughness=.2
    elif 'socket' in name.lower() or 'slider' in name.lower(): mat.diffuse_color=(.18,.08,.03,1); mat.metallic=.7; mat.roughness=.3
    return mat

for pose_index,take in enumerate(('Authored','Live')):
    collection=bpy.data.collections.new(take); bpy.context.scene.collection.children.link(collection)
    for name,mesh_data in d['meshes'].items():
        xyz,faces=worldskin(mesh_data,ids,tf[2*sample+pose_index:2*sample+pose_index+1])
        vertices=xyz[0][:,[0,2,1]]*np.array([1,-1,1])
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(vertices.tolist(),[],faces); mesh.update()
        obj=bpy.data.objects.new(name,mesh); collection.objects.link(obj); obj.data.materials.append(material(name,take))
        for polygon in mesh.polygons: polygon.use_smooth=True

scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'; scene.render.resolution_x=480; scene.render.resolution_y=480; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=93
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.025,.035,.055,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
scene.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.camera_add(); camera=bpy.context.object; camera.data.type='ORTHO'; scene.camera=camera
for location,power,size in [((4,-5,6),1000,4),((-4,-1,3),700,3),((2,5,5),900,3)]:
    bpy.ops.object.light_add(type='AREA',location=location); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat('-Z','Y').to_euler()
all_vertices=[obj.matrix_world@v.co for collection in (bpy.data.collections['Authored'],bpy.data.collections['Live']) for obj in collection.objects for v in obj.data.vertices]
minimum=Vector(tuple(min(v[i] for v in all_vertices) for i in range(3))); maximum=Vector(tuple(max(v[i] for v in all_vertices) for i in range(3))); center=(minimum+maximum)*.5; span=max(maximum-minimum)
views=[('front',(0,-6,.3),center,span*1.12),('rear',(0,6,.3),center,span*1.12),('left-profile',(6,0,.4),center,span*1.12)]
wing_object=bpy.data.collections['Authored'].objects['Left fore wing']; wing_center=sum((wing_object.matrix_world@v.co for v in wing_object.data.vertices),Vector())/len(wing_object.data.vertices)
views.append(('wing-opening',(5,-4,.8),wing_center,span*.52))
for label,direction,target,scale in views:
    camera.location=target+Vector(direction).normalized()*6; camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.ortho_scale=scale
    for take in ('Authored','Live'):
        for collection in ('Authored','Live'): bpy.data.collections[collection].hide_render=take!=collection
        scene.render.filepath=str(out/(label+'-'+take+'.jpg')); bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'V103','source_sha256':d['sha'],'sample':d['samples'][sample],'camera':'shared orthographic pose-matched framing','views':['front','rear','left-profile','wing-opening'],'material_note':'Blender review proxy colors by named section; no original shader, weather shader, transparency, or Godot GPU claim.'},indent=2)+'\n')
