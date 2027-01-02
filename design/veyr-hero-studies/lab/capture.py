"""Re-import a GLB in a neutral studio. Do not edit the mesh, its materials or textures."""
from pathlib import Path
import math, os, sys
import bpy
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
path=Path(argv[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
bpy.context.view_layer.update()
for arm in bpy.data.armatures: arm.pose_position='REST'
pts=[ob.matrix_world @ Vector(x) for ob in sc.objects if ob.type=='MESH' and ob.name!='Icosphere' and len(ob.data.materials) and not ob.hide_render and not ob.name.startswith('Icosphere') and len(ob.data.polygons)>0 for x in (v.co for v in ob.data.vertices)]
lo,hi=[Vector([op(p[k] for p in pts) for k in range(3)]) for op in (min,max)]
center=(hi+lo)/2
h=(hi-lo)[2]
print('Study extents',lo,hi)
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv("SPP",12))
sc.cycles.use_denoising=False
sc.cycles.max_bounces=4
sc.cycles.sample_clamp_indirect=3
sc.render.use_persistent_data=True
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.view_settings.look='None'
sc.world=bpy.data.worlds.new("Gallery")
sc.world.use_nodes=True
ns=sc.world.node_tree
ns.nodes["Background"].inputs[0].default_value=(.31,.31,.32,1)
bg=ns.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value=(1.34,1.20,.99,1) if "V417" in path.name else (.082,.095,.135,1)
mix=ns.nodes.new("ShaderNodeMixShader")
ns.links.new(ns.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"],mix.inputs[0])
ns.links.new(ns.nodes["Background"].outputs[0],mix.inputs[1]);ns.links.new(bg.outputs[0],mix.inputs[2])
ns.links.new(mix.outputs[0],ns.nodes["World Output"].inputs[0])
def aim(o):
    o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
for xyz,power,tint,diam in [((-.95,-1.2,1.18),91,(1,.86,.72),.86),((.9,-1.1,.3),35,(.78,.87,1),1.2),((.77,.6,1),110,(1,.87,.7),.67),((-.92,.25,.3),55,(.64,.8,1),.85)]:
    lamp=bpy.data.lights.new('Softbox','AREA')
    lamp.shape='DISK'
    lamp.energy=power*h*h
    lamp.size=diam*h
    lamp.color=tint
    ob=bpy.data.objects.new('Panel',lamp)
    sc.collection.objects.link(ob)
    ob.location=center+Vector(xyz)*h
    aim(ob)
cam=bpy.data.cameras.new("Portrait")
ob=bpy.data.objects.new('Portrait',cam)
sc.collection.objects.link(ob)
sc.camera=ob
cam.type="ORTHO"
w=int(os.getenv('H',850))
ratio=.60 if 'V417' in path.name else 1.08
sc.render.resolution_y=w
sc.render.resolution_x=round(w*ratio)
sc.render.resolution_percentage=100
cam.ortho_scale=max(h*1.065*max(1,ratio),1.06*(hi-lo)[0])
for s in argv[1:]:
    a=math.radians(float(s))
    ob.location=center+Vector((math.sin(a),-math.cos(a),0))*h*4
    aim(ob)
    sc.render.filepath=str(path.with_name(path.stem+'-'+s+'.png').resolve())
    bpy.ops.render.render(write_still=True)
