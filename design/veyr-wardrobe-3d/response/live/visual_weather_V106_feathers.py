"""Blender proxy of actual Godot CPU-skinned V106 authored/live geometry at
one identical thermal-scan pose. This is not a Godot GPU image."""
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
indices=[i for i,row in enumerate(d['samples']) if row[0]=='action_V106_thermal_scan']
tail,_=worldskin(d['meshes']['Tail fan 0'],ids,tf[np.ravel([[i*2,i*2+1] for i in indices])])
sample=indices[int(np.linalg.norm(tail[::2]-tail[1::2],axis=2).max(1).argmax())]
print('Visual pose',d['samples'][sample],flush=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def material(name,take):
    n=name.lower(); mat=bpy.data.materials.new(name+take); mat.diffuse_color=(.42,.34,.30,1); mat.roughness=.55
    if 'fan' in n or 'coverts' in n or 'crest' in n or 'nape' in n: mat.diffuse_color=(.055,.065,.075,1); mat.metallic=.08; mat.roughness=.4
    elif 'camera' in n or 'beak rim' in n or 'armour' in n or 'harness' in n: mat.diffuse_color=(.64,.32,.11,1); mat.metallic=.72; mat.roughness=.25
    elif 'bill' in n or 'throat' in n: mat.diffuse_color=(.78,.71,.58,1); mat.roughness=.58
    elif 'collar' in n: mat.diffuse_color=(.28,.055,.17,1); mat.roughness=.62
    elif 'vest' in n: mat.diffuse_color=(.22,.16,.17,1); mat.roughness=.67
    elif 'cargo' in n: mat.diffuse_color=(.27,.23,.18,1); mat.roughness=.78
    return mat

for pose_index,take in enumerate(('Authored','Live')):
    collection=bpy.data.collections.new(take); bpy.context.scene.collection.children.link(collection)
    for name,mesh_data in d['meshes'].items():
        xyz,faces=worldskin(mesh_data,ids,tf[2*sample+pose_index:2*sample+pose_index+1])
        vertices=xyz[0][:,[0,2,1]]*np.array([1,-1,1])
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(vertices.tolist(),[],faces); mesh.update()
        obj=bpy.data.objects.new(name,mesh); collection.objects.link(obj); obj.data.materials.append(material(name,take))
        for polygon in mesh.polygons: polygon.use_smooth=True

scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'; scene.render.resolution_x=560; scene.render.resolution_y=560; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=94
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.025,.04,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
scene.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.camera_add(); camera=bpy.context.object; camera.data.type='ORTHO'; scene.camera=camera
for location,power,size in [((4,-5,6),1100,4),((-4,-1,3),650,3),((2,5,5),900,3)]:
    bpy.ops.object.light_add(type='AREA',location=location); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat('-Z','Y').to_euler()
all_vertices=[obj.matrix_world@v.co for collection in (bpy.data.collections['Authored'],bpy.data.collections['Live']) for obj in collection.objects for v in obj.data.vertices]
minimum=Vector(tuple(min(v[i] for v in all_vertices) for i in range(3))); maximum=Vector(tuple(max(v[i] for v in all_vertices) for i in range(3))); center=(minimum+maximum)*.5; span=max(maximum-minimum)
cam_obj=bpy.data.collections['Authored'].objects['Thermal camera']; crest_obj=bpy.data.collections['Authored'].objects['Swept copper crest']
close_vertices=[obj.matrix_world@v.co for obj in (cam_obj,crest_obj) for v in obj.data.vertices]
close_center=sum(close_vertices,Vector())/len(close_vertices)
views=[('front',(0,-6,.25),center,span*1.10),('quarter',(4,-5,.55),center,span*1.10),('rear',(0,6,.25),center,span*1.10),('camera-feather-close',(3,-5,.4),close_center,span*.30)]
for label,direction,target,scale in views:
    camera.location=target+Vector(direction).normalized()*6; camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.ortho_scale=scale
    for take in ('Authored','Live'):
        for collection in ('Authored','Live'): bpy.data.collections[collection].hide_render=take!=collection
        scene.render.filepath=str(out/(label+'-'+take+'.jpg')); bpy.ops.render.render(write_still=True)
(out/'pose.json').write_text(json.dumps({'id':'V106','source_sha256':d['sha'],'sample':d['samples'][sample],'camera':'shared orthographic pose-matched framing','views':['front','quarter','rear','camera-feather-close'],'layout':'Authored and live use identical geometry sample and camera for each view.','material_note':'Blender review proxy colors by named section; no original shader, weather shader or Godot GPU claim.'},indent=2)+'\n')
