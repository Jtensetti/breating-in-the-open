"""Render matched, unretouched V417 material proofs in Blender 4.3 Cycles."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

source, candidate, out=map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(exist_ok=True,parents=True)
for label,model in [('motion',source),('cinder',candidate)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model.resolve()))
    scene=bpy.context.scene
    for armature in bpy.data.armatures:
        armature.pose_position="REST"
    scene.render.engine='CYCLES'
    scene.cycles.samples=5
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Khronos PBR Neutral'
    scene.view_settings.look='None'
    scene.view_settings.exposure=-1.24
    scene.world=bpy.data.worlds.new('Slate')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.085,.108,.13,1)
    scene.render.resolution_x=512
    scene.render.resolution_y=512
    scene.render.resolution_percentage=100
    cam=bpy.data.cameras.new('Close')
    cam.type='ORTHO'
    camera=bpy.data.objects.new('Close',cam)
    scene.collection.objects.link(camera)
    scene.camera=camera
    for where,power,size,rgb in [((-1.4,-1.7,2.7),150,1.3,(1,.86,.68)),
                                 ((1.2,-1.2,1.1),85,1.1,(.78,.91,1)),
                                 ((.5,1.1,2.5),170,1.2,(1,.87,.61))]:
        lamp=bpy.data.lights.new('Softbox','AREA')
        lamp.energy=power
        lamp.shape='DISK'
        lamp.size=size
        lamp.color=rgb
        light=bpy.data.objects.new('Studio',lamp)
        scene.collection.objects.link(light)
        light.location=where
        light.rotation_euler=(Vector((0,0,1.15))-light.location).to_track_quat('-Z','Y').to_euler()
    for region,point,offset,span in [('front',(0,-.045,1.665),(.16,-1,.18),.442),
                                     ('back',(0,.05,1.65),(-.54,1,.32),.47),
                                     ('spine',(0,.13,1.19),(.17,1,.16),.534)]:
        cam.ortho_scale=span
        camera.location=Vector(point)+Vector(offset)
        camera.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str((out/(label+'-'+region+'.png')).resolve())
        bpy.ops.render.render(write_still=True)
