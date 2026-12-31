"""Matched front quarter portraits of the actual source and skin/textile split.
The isolated diagnostic colors identify the two surfaces, not new final dyes."""
from pathlib import Path
import math,sys
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_421 import load
TARGET='Joined shoulders sleeves wrists and palms'
def main():
 id=sys.argv[sys.argv.index('--')+1];out=ROOT/'production/refinement/other-child-material'
 for kind,path in [('source',ROOT/f'rigged/{id}.glb'),('candidate',out/f'candidates/{id}.glb')]:
  scene,rig,parts=load(path)
  a=bpy.data.actions.get('idle-loop');rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
  scene.frame_set(18);bpy.context.view_layer.update()
  deps=bpy.context.evaluated_depsgraph_get()
  xyz=np.array([list(ev.matrix_world@v.co) for ob in parts for ev in [ob.evaluated_get(deps)] for v in ev.data.vertices])
  center=(xyz.max(0)+xyz.min(0))/2;span=(xyz[:,2].max()-xyz[:,2].min())*1.10
  setup(420,540,span,center[2],0,8)
  scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
  target=Vector((0,0,float(center[2])));yaw=math.radians(-18)
  scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.04));look(scene.camera,target)
  render(out/f'evidence/{id}-{kind}.jpg')
  if kind=='candidate':
   part=next(o for o in parts if o.name==TARGET)
   for ob in parts:
    if ob!=part:ob.hide_render=True
   for m in part.data.materials:
    p=m.node_tree.nodes.get('Principled BSDF');base=p.inputs['Base Color']
    for link in list(base.links):m.node_tree.links.remove(link)
    base.default_value=(.85,.33,.13,1) if 'skin' in m.name or 'leather' in m.name else (.07,.32,.6,1)
   render(out/f'evidence/{id}-partition.jpg')
if __name__=='__main__':main()
