"""Render exact source and experimental nape candidate at the same close poses."""
from pathlib import Path
import math,sys,hashlib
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
        for t in rig.animation_data.nla_tracks:t.mute=True
        acts={a.name.split('.')[0]:a for a in bpy.data.actions}
        setup(640,640,.60,1.68,0,20)
        scene.cycles.max_bounces=3
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=93
        for key,clip,f,angle in [('idle-left','idle-loop',18,90),('launch-left','action_342_dock_launch',22,105),('launch-rear','action_342_dock_launch',22,155),('idle-front','idle-loop',18,0)]:
            a=acts[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
            scene.frame_set(f);bpy.context.view_layer.update()
            head=rig.matrix_world@rig.pose.bones['head'].head
            target=head+Vector((0,0,.020))
            yaw=math.radians(angle)
            scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.08))
            look(scene.camera,target)
            render(out/f'{key}-{label}.jpg')
        print(label,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':main()
