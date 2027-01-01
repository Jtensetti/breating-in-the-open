"""Render reimported, textured GLB geometry on a paper-toned stage."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
model,out=map(Path,argv[:2]); W=int(argv[2]);samples=int(argv[3])
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model.resolve()))
sc=bpy.context.scene
for ar in bpy.data.armatures:ar.pose_position="REST"
sc.render.engine='CYCLES'
sc.cycles.samples=samples
sc.cycles.max_bounces=4
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.cycles.sample_clamp_indirect=4
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.view_settings.look='None'
sc.view_settings.exposure=-.25
sc.world=bpy.data.worlds.new('Paper')
sc.world.use_nodes=True
w=sc.world.node_tree
w.nodes['Background'].inputs[0].default_value=(.33,.289,.264,1)
bg=w.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value=(1.93,1.66,1.28,1)
mix=w.nodes.new('ShaderNodeMixShader')
w.links.new(w.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
w.links.new(w.nodes['Background'].outputs[0],mix.inputs[1]);w.links.new(bg.outputs[0],mix.inputs[2])
w.links.new(mix.outputs[0],w.nodes['World Output'].inputs[0])
cam=bpy.data.cameras.new('Plate')
cam.type='ORTHO'
camera=bpy.data.objects.new('Plate',cam)
sc.collection.objects.link(camera)
sc.camera=camera
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
lights=[]
for where,power,size,rgb in [((-1.7,-2.4,3.8),232,1.6,(1,.89,.76)),((1.7,-1.7,1.3),80,2,(.8,.87,1)),((1.2,1.6,2.4),212,1.3,(1,.82,.59)),((-1,1.6,1.8),95,1.3,(1,.88,.76))]:
    lamp=bpy.data.lights.new('Softbox','AREA')
    lamp.energy=power
    lamp.shape='DISK'
    lamp.size=size
    lamp.color=rgb
    light=bpy.data.objects.new('Studio',lamp)
    sc.collection.objects.link(light)
    light.location=where
    lights.append((light,where))
    aim(light,(0,0,1.2))
for name in argv[4:]:
    az,el,focus,span,ratio={'face':(16,6,1.67,.391,1.10),'front':(0,-2,.92,1.936,.51),'turn':(22,-1,.92,1.936,.51),'back':(178,-1,.92,1.936,.51),'side':(90,-1,.92,1.936,.51),'bust':(16,2,1.508,.74,.85),'tree':(181,3,1.218,.796,.85)}[name]
    az=math.radians(az);el=math.radians(el)
    for ob,(x,y,z) in lights:
        ob.location=(x*math.cos(az)-y*math.sin(az),x*math.sin(az)+y*math.cos(az),z)
        aim(ob,(0,0,1.2))
    center=Vector((0,-.015 if name=='face' else 0,focus))
    offset=Vector((math.sin(az),-math.cos(az),math.sin(el)))
    camera.location=center+offset*4
    aim(camera,center)
    cam.ortho_scale=span
    sc.render.resolution_y=W
    sc.render.resolution_x=round(W*ratio)
    sc.render.resolution_percentage=100
    sc.render.filepath=str((out/(name+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
