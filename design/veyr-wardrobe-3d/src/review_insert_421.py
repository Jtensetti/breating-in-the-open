"""Render exact source and experimental saddle insert candidate at the same close poses."""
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
        setup(560,640,.74,1.10,0,18)
        scene.cycles.max_bounces=3
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=93
        for key,clip,f,angle in [('idle-front','idle-loop',18,0),('mount-front','action_421_mount',32,0),('mount-quarter','action_421_mount',32,-35),('mount-side','action_421_mount',32,-80)]:
            a=acts[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
            scene.frame_set(f);bpy.context.view_layer.update()
            hip=rig.matrix_world@rig.pose.bones['hips'].head
            target=hip+Vector((0,0,.055))
            yaw=math.radians(angle)
            scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.08))
            look(scene.camera,target)
            render(out/f'{key}-{label}.jpg')
        print(label,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':main()
