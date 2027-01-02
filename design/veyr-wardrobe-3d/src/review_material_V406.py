"""Render source/trial in identical poses, plus diagnostic source-identity colours."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
def main():
 source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
 for label,path in [('source',source),('candidate',candidate)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for track in rig.animation_data.nla_tracks:track.mute=True
    acts={a.name.split('.')[0]:a for a in bpy.data.actions}
    setup(500,620,1.17,1.36,0,12)
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=93
    for key,clip,f,angle in [('idle-front','idle-loop',18,0),('final-quarter','action_V406_final_note',43,-42)]:
      a=acts[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
      scene.frame_set(f);bpy.context.view_layer.update()
      target=Vector((0,0,1.43));yaw=math.radians(angle)
      scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.08));look(scene.camera,target)
      render(out/f'{key}-{label}.jpg')
    if label=='candidate':
      # Debug only: isolate the precise authored shell. No change to the candidate file.
      obj=next(o for o in scene.objects if o.type=='MESH' and o.name=='Joined chest and wing roots')
      for o in scene.objects:
       if o.type=='MESH' and o!=obj:o.hide_render=True
      for m in obj.data.materials:
       m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
       base=p.inputs['Base Color']
       for link in list(base.links):m.node_tree.links.remove(link)
       base.default_value=(.06,.25,.68,1) if 'linen' in m.name else (.18,.78,.45,1) if 'breast' in m.name else (.95,.44,.07,1)
      for key,clip,f,angle in [('partition-front','idle-loop',18,0),('partition-final','action_V406_final_note',43,-42)]:
       a=acts[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
       scene.frame_set(f);bpy.context.view_layer.update()
       target=Vector((0,0,1.38));yaw=math.radians(angle)
       scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.08));look(scene.camera,target)
       render(out/f'{key}.jpg')
if __name__=='__main__':main()
