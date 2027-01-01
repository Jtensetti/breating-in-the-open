"""Re-import Orrek.glb and render uncluttered Cycles turntable photographs."""
import sys,os,math
from pathlib import Path
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv('SPP','6'))
sc.cycles.max_bounces=1
sc.cycles.sample_clamp_indirect=.68
sc.cycles.blur_glossy=1.3
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.15
sc.world=bpy.data.worlds.new('Foundry')
sc.world.use_nodes=True
sc.world.cycles.sampling_method='NONE'
nodes=sc.world.node_tree.nodes
links=sc.world.node_tree.links
nodes.clear()
def node(label):
    return nodes.new('ShaderNode'+label)
def wire(a,b):
    links.new(a,b)
sky=node('Background')
sky.inputs['Color'].default_value=(.19,.25,.42,1)
visible=node('Background')
coord=node('TexCoord')
clouds=node('TexNoise')
clouds.inputs['Scale'].default_value=3.1
clouds.inputs['Detail'].default_value=4.
clouds.inputs['Roughness'].default_value=.67
wire(coord.outputs['Generated'],clouds.inputs['Vector'])
ramp=node('ValToRGB')
r=ramp.color_ramp
r.elements[0].position=.16
r.elements[0].color=(.043,.044,.061,1)
r.elements[1].position=.94
r.elements[1].color=(.64,.426,.318,1)
r.elements.new(.38).color=(.106,.117,.161,1)
r.elements.new(.56).color=(.232,.215,.23,1)
r.elements.new(.74).color=(.51,.35,.30,1)
wire(clouds.outputs['Fac'],ramp.inputs['Fac'])
wire(ramp.outputs['Color'],visible.inputs['Color'])
mix=node('MixShader')
wire(node('LightPath').outputs['Is Camera Ray'],mix.inputs[0])
wire(sky.outputs[0],mix.inputs[1])
wire(visible.outputs[0],mix.inputs[2])
wire(mix.outputs[0],node('OutputWorld').inputs['Surface'])
glb=Path(os.getenv('BINARY','Orrek.glb')).resolve()
bpy.ops.import_scene.gltf(filepath=str(glb),bone_heuristic='BLENDER')
for mat in bpy.data.materials:
    mat.cycles.emission_sampling="NONE"
rig=next(o for o in sc.objects if o.type=='ARMATURE')
anim=rig.animation_data
anim.use_nla=False
anim.action=None
bpy.context.view_layer.update()
def target(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
def panel(at,aim,power,c,size):
    bpy.ops.object.light_add(type='AREA',location=at)
    l=bpy.context.object
    l.data.energy=power
    l.data.color=c
    l.data.shape='DISK'
    l.data.size=size
    target(l,aim)
panel((-3,-4,9),(0,-.8,4.7),830,(.80,.84,1),2.7)
panel((3,1,7.2),(0,-1,4.8),1030,(.59,.66,1),2.6)
panel((-4,1,3.8),(0,0,4),1240,(1,.234,.032),2.6)
panel((2,-4,.5),(0,-.75,4.5),362,(1,.265,.051),3.8)
panel((1,-6,5),(0,-1,5.6),145,(1,.74,.535),4.3)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
floor=bpy.context.object
mat=bpy.data.materials.new('Cooled basalt stage')
mat.use_nodes=True
p=mat.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.059,.054,.072,1.)
p.inputs['Roughness'].default_value=.67
nodes=mat.node_tree.nodes
links=mat.node_tree.links
geo=node('NewGeometry')
dist=node('VectorMath')
dist.operation='LENGTH'
wire(geo.outputs['Position'],dist.inputs[0])
fog=node('MapRange')
fog.inputs['From Min'].default_value=2.8
fog.inputs['From Max'].default_value=13.
fog.interpolation_type='SMOOTHERSTEP'
wire(dist.outputs['Value'],fog.inputs['Value'])
ground=node('MixShader')
wire(fog.outputs['Result'],ground.inputs[0])
wire(p.outputs['BSDF'],ground.inputs[1])
wire(node('BsdfTransparent').outputs[0],ground.inputs[2])
wire(ground.outputs[0],nodes.get('Material Output').inputs['Surface'])
floor.data.materials.append(mat)
def pose(action,phase):
    anim.action=next(a for a in bpy.data.actions if a.name.startswith(action))
    f=anim.action.frame_range[1]*phase
    sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
def frame(tag,aim,yaw,elev,dist,lens=63,aspect=1.,action=None,phase=0.):
    if action:pose(action,phase)
    else:
        anim.action=None
        for bone in rig.pose.bones:bone.matrix_basis.identity()
        bpy.context.view_layer.update()
    a=math.radians(yaw)
    b=math.radians(elev)
    cam.location=Vector(aim)+dist*Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    cam.data.lens=lens
    target(cam,aim)
    sc.render.resolution_x=int(os.getenv('SIZE',600))
    sc.render.resolution_y=round(sc.render.resolution_x/aspect)
    sc.render.filepath=str(Path(tag+'.png').resolve())
    bpy.ops.render.render(write_still=True)
frames={'face':((0,-.8,5.563),27,-8,2.7,70),
        'match':((-1.164,-1.206,3.876),-44,-18.7,6.41,53.35,1.54545,'Draw',.251),
        'front':((0,-.8,5.547),0,-3,2.87,70),
        'plate':((0,-.5,4.81),-33,-15,9.3,60,1.44,'Idle',.33),
        'full':((0,-.2,3.014),16,-2,13.7,65,1.,'Idle',.43),
        'draw':((0,-.55,4.82),-34,-16,10.2,62,1.4,'Draw',.69),
        'pour':((0,-.2,3.05),26,-2,14.2,66,1.0,'Pour',.5),
        'back':((0,0,3.042),159,4,13.7,65,1.0,'Idle',.14)}
for which in sys.argv[sys.argv.index('--')+1:]:frame(which,*frames[which])
if os.getenv('SAVE_BLEND'):
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('Orrek.blend').resolve()))
