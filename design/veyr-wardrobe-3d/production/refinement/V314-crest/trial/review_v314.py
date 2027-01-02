"""Render V314 from a fixed camera and the exported active poses."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
root, model, out = map(Path, sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
sys.path.insert(0,str(root/'src'))
from build import setup, render, look
from check_lod_421 import load
out.mkdir(parents=True,exist_ok=True)
scene,rig,parts=load(model)
setup(540,444,.713,1.838,0,16)
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
for clip,frame,views in [('idle-loop',18,[('profile',-90),('quarter',-42),('front',0)]),('action_V314_hitch_lining',20,[('action',-53)])]:
    action=bpy.data.actions[clip]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    ev=next(o for o in parts if o.name=='Throat and head').evaluated_get(deps)
    center=ev.matrix_world @ (sum((v.co for v in ev.data.vertices),Vector())/len(ev.data.vertices))
    target=center+Vector((0,-.015,.026))
    for label,angle in views:
        if len(sys.argv)>sys.argv.index('--')+4 and label!=sys.argv[-1]:continue
        yaw=math.radians(angle)
        scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.035))
        scene.camera.data.ortho_scale=.735 if label in ('profile','action') else .62 if label=='quarter' else .595
        look(scene.camera,target)
        render(out/(label+'.jpg'))
