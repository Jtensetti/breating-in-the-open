"""Same-camera close comparisons of the original and beard trial at the authored scan poses."""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_512 import load
if __name__=='__main__':
    source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
    for label,path in [('source',source),('candidate',candidate)]:
        scene,rig,parts=load(path)
        acts={a.name:a for a in bpy.data.actions};setup(480,480,.65,1.66,0,14)
        scene.cycles.max_bounces=3;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
        for key,clip,f,angle in [('idle-front','idle-loop',18,0),('scan-left','action_512_collar',23,-40),('scan-right','action_512_collar',44,40),('neutral-side','idle-loop',18,85)]:
            a=acts[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];scene.frame_set(f);bpy.context.view_layer.update()
            head=rig.matrix_world@rig.pose.bones['head'].head;target=head+Vector((0,0,.03));yaw=math.radians(angle)
            scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.06));look(scene.camera,target)
            render(out/f'{key}-{label}.jpg')
        print(label,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
