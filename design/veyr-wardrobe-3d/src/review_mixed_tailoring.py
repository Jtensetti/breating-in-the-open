"""Matched front quarter and side close views, plus isolated profile diagnostic
at authored neutral idle frame 18. Colors in diagnostics are assignment keys."""
from pathlib import Path
import math,sys
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_421 import load
from refine_mixed_tailoring import SPECS,OUT
COL={'skin':(.86,.43,.20,1),'hair':(.15,.55,.69,1),'eye':(.10,.60,.25,1),'linen':(.15,.23,.70,1),'scale':(.14,.66,.28,1),'glass':(.48,.75,.91,1),'leather':(.80,.35,.08,1),'ceramic':(.92,.89,.53,1),'composite':(.67,.14,.45,1)}
def main():
    id=sys.argv[sys.argv.index('--')+1];out=OUT/'evidence'
    r=__import__('json').loads((out/f'{id}-partition.json').read_text());lookup={id+' source '+g['name']:g['family'] for s in r['sections'].values() for g in s['groups']}
    for kind,path in [('source',ROOT/f'rigged/{id}.glb'),('candidate',OUT/f'candidates/{id}.glb')]:
        scene,rig,parts=load(path)
        a=bpy.data.actions.get('idle-loop');rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];scene.frame_set(18);bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get();xyz=np.array([list(ev.matrix_world@v.co) for ob in parts if ob.name in SPECS[id] for ev in [ob.evaluated_get(deps)] for v in ev.data.vertices])
        center=(xyz.max(0)+xyz.min(0))/2;span=max(np.ptp(xyz[:,2]),np.ptp(xyz[:,0])*1.25,np.ptp(xyz[:,1])*1.3)*1.25
        setup(500,530,span,center[2],0,8);scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
        target=Vector(center)
        for view,angle in [('front',-12),('side',-82)]:
            yaw=math.radians(angle);scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.015));look(scene.camera,target)
            render(out/f'{id}-{kind}-{view}.jpg')
        if kind=='candidate':
            for ob in parts:
                if ob.name not in SPECS[id]:ob.hide_render=True
                else:
                    for m in ob.data.materials:
                        base=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
                        for link in list(base.links):m.node_tree.links.remove(link)
                        base.default_value=COL.get(lookup.get(m.name,lookup.get(m.name.rsplit('.',1)[0])),(.35,.35,.35,1))
            yaw=math.radians(-12);scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.015));look(scene.camera,target)
            render(out/f'{id}-partition.jpg')
if __name__=='__main__':main()
