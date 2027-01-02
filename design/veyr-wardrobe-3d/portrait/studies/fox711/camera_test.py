"""Render three versions side by side from a 10 m camera in neutral light."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
src,trial,portrait,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=16;s.cycles.diffuse_bounces=2
s.render.resolution_x=1620;s.render.resolution_y=900;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for slot,model in enumerate([src,trial,portrait]):
    before=set(s.objects);actions=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(model))
    rig=next(o for o in s.objects if o.type=='ARMATURE' and o not in before)
    for t in rig.animation_data.nla_tracks:t.mute=True
    idle=next(a for a in bpy.data.actions if "idle" in a.name.lower() and a not in actions)
    rig.animation_data.action=idle;rig.animation_data.action_slot=idle.slots[0]
    s.frame_set(int(idle.frame_range[0]+.33*(idle.frame_range[1]-idle.frame_range[0])))
    # Anchor all imported roots. Do not shift the armature away from its meshes.
    pivot=bpy.data.objects.new('Camera trial '+str(slot),None);s.collection.objects.link(pivot)
    for o in list(s.objects):
        if o!=pivot and o not in before and o.parent is None:o.parent=pivot
    pivot.location.x=(slot-1)*1.23
for m in bpy.data.materials:
    if m.name.startswith('Combed fibres'):
        bs=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if bs:bs.inputs['Specular IOR Level'].default_value=.22
world=bpy.data.worlds.new('Nordic skylight');s.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.24,.32,.49,1);bg.inputs['Strength'].default_value=.64
target=Vector((0,0,.91))
def area(name,pt,color,watts,size):
    light=bpy.data.lights.new(name,'AREA');light.energy=watts;light.color=color;light.shape='DISK';light.size=size
    ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=target+Vector(pt)
    ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
area('Sun through veil',(-2.3,-4.6,4.7),(1,.78,.57),605,3.8)
area('Snow fill',(3.45,-3.1,.42),(.55,.79,1),214,3.8)
area('Amber rim',(1.52,1.1,2.52),(1,.55,.29),255,2.2)
area('Edge',(-2.4,.74,.5),(.58,.8,1),95,2.)
cam=bpy.data.objects.new('10m',bpy.data.cameras.new('10m'));s.collection.objects.link(cam);s.camera=cam
cam.location=target+Vector((0,-10,0));cam.data.lens=93
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
mat=bpy.data.materials.new('Slate backdrop');mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.046,.072,.097,1);bs.inputs['Roughness'].default_value=.91
bpy.ops.mesh.primitive_plane_add(size=32)
bpy.context.object.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=32,location=(0,5,0),rotation=(math.pi/2,0,0))
bpy.context.object.data.materials.append(mat)
s.render.filepath=str(out);s.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
