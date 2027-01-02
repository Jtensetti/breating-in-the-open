"""Render the face without changing the imported rest pose, using exactly the same camera and light for each source/candidate run."""
from pathlib import Path
import math,sys,bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import setup,render,look
p=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(p))
rig,=[o for o in s.objects if o.type=='ARMATURE']
for t in rig.animation_data.nla_tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update()
for ob in s.objects:
 if ob.type=='MESH' and ob.name in ('Bill','Brow and gaze','Throat and head'):
  v=[ob.matrix_world@v.co for v in ob.data.vertices];print(ob.name,[(min(x[i] for x in v),max(x[i] for x in v)) for i in range(3)])
setup(600,680,.57,1.77,0,20);s.render.image_settings.file_format='JPEG'
for key,angle in [('front',0),('threequarter',-40),('side',-90)]:
 target=Vector((0,-.04,1.79));yaw=math.radians(angle)
 s.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.015));look(s.camera,target)
 render(out/f'{key}.jpg')
