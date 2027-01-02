"""Render exact source and trial at the same idle/action pose and orthographic view."""
from pathlib import Path
import math,sys
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_421 import load
source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
for label,p in [('source',source),('candidate',candidate)]:
    scene,rig,parts=load(p)
    for clip,frame,views in [('idle-loop',18,[('front',0),('quarter',-55),('side',-92)]),('action_632_bend_mould',18,[('action-quarter',-55)])]:
        a=bpy.data.actions.get(clip)
        if a is None:
            a=next(x for x in bpy.data.actions if x.name.startswith('action_632'))
        rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];scene.frame_set(frame)
        deps=bpy.context.evaluated_depsgraph_get()
        xyz=np.array([list(ev.matrix_world@v.co) for ob in parts if ob.name in ('Bill','Swept crest','Nape feathers','Throat and head') for ev in [ob.evaluated_get(deps)] for v in ev.data.vertices])
        center=(xyz.max(0)+xyz.min(0))/2;span=max(xyz.max(0)-xyz.min(0))*1.18
        setup(500,500,span,center[2],0,18);scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
        target=Vector(tuple(center))
        for view,angle in views:
            yaw=math.radians(angle);scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.04));look(scene.camera,target)
            render(out/f'{label}-{view}.jpg')
