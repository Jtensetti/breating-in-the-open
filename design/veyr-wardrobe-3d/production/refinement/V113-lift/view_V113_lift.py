"""Render the existing and proposed V113 crouch in two views at frames 17 and 24."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Matrix
sys.dont_write_bytecode=True
root,out=[Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
sys.path[:0]=[str(Path(__file__).resolve().parent),str(root/'src')]
from V113_lift_preview import correct_lift
from check_lod_V113 import load
from build import setup,render
scene,rig,parts=load(root/'rigged/V113.glb')
action=bpy.data.actions['action_V113_rail_lift']
rig.animation_data.action=action
rig.animation_data.action_slot=action.slots[0]
for row,frame in enumerate([17,24]):
    for change in (False,True):
        scene.frame_set(frame)
        if change:
            correct_lift(rig,frame)
            bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        for n,yaw in enumerate((32,-92)):
            x=(2*n+int(change)-1.5)*1.13
            matrix=Matrix.Translation((x,0,(1-row)*1.85))@Matrix.Rotation(math.radians(yaw),4,'Z')
            for ob in parts:
                ev=ob.evaluated_get(graph)
                mesh=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
                copy=bpy.data.objects.new('V113 preview',mesh)
                scene.collection.objects.link(copy)
                copy.matrix_world=matrix@ev.matrix_world
for ob in parts:ob.hide_render=True
setup(1440,1120,4.75,1.805,0.,20)
scene.cycles.max_bounces=2
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=93
render(out)
