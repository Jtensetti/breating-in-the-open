"""Matched front quarter and side renders at authored neutral idle frame 18.
Diagnostic colors identify actual split surfaces, not final dyed materials."""
from pathlib import Path
import math,sys
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_421 import load
UP='Joined chest and wing roots';LOW='Joined legs and scaled ankles'
def main():
 id=sys.argv[sys.argv.index('--')+1];out=ROOT/'production/refinement/birdfolk-surface-material/evidence'
 for kind,path in [('source',ROOT/f'rigged/{id}.glb'),('candidate',out.parent/f'candidates/{id}.glb')]:
  scene,rig,parts=load(path)
  a=bpy.data.actions.get('idle-loop');rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];scene.frame_set(18);bpy.context.view_layer.update()
  deps=bpy.context.evaluated_depsgraph_get();xyz=np.array([list(ev.matrix_world@v.co) for ob in parts for ev in [ob.evaluated_get(deps)] for v in ev.data.vertices])
  center=(xyz.max(0)+xyz.min(0))/2;span=(xyz[:,2].max()-xyz[:,2].min())*1.1
  setup(420,540,span,center[2],0,8);scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
  target=Vector((0,0,float(center[2])))
  for view,angle in [('front',-18),('side',-92)]:
   yaw=math.radians(angle);scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.04));look(scene.camera,target)
   render(out/f'{id}-{kind}-{view}.jpg')
  if kind=='candidate':
   for ob in parts:
    if ob.name not in (UP,LOW):ob.hide_render=True
    else:
     for m in ob.data.materials:
      p=m.node_tree.nodes.get('Principled BSDF');base=p.inputs['Base Color']
      for link in list(base.links):m.node_tree.links.remove(link)
      col=(.07,.32,.6,1) if 'textile' in m.name else (.95,.72,.07,1) if 'binding' in m.name else (.16,.64,.27,1) if 'plumage' in m.name else (.52,.15,.65,1) if 'leather bands' in m.name else (1,.57,.45,1) if 'exposed shoulder' in m.name else (.85,.33,.13,1)
      base.default_value=col
   yaw=math.radians(-18);scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.04));look(scene.camera,target)
   render(out/f'{id}-partition.jpg')
if __name__=='__main__':main()
