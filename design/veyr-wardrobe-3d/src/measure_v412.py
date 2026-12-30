from pathlib import Path
import bpy,sys,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[1]/'rigged/V412.glb'))
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
for track in rig.animation_data.nla_tracks:track.mute=True
a=bpy.data.actions['action_V412_memorial'];rig.animation_data.action=a
if len(a.slots):rig.animation_data.action_slot=a.slots[0]
result=[]
for f in range(0,65,4):
 scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();v=[];t=[];lily={};hand={}
 for o in scene.objects:
  if o.type!='MESH':continue
  ob=o.evaluated_get(dg);vs=[ob.matrix_world@x.co for x in ob.data.vertices]
  if o.name.endswith('lilies'):lily[o.name]=vs
  elif o.name.endswith('crescent hand'):hand[o.name]=vs
  else:
   n=len(v);v.extend(vs);t.extend(tuple(n+i for i in x.vertices) for x in ob.data.loop_triangles)
 tree=BVHTree.FromPolygons(v,t,all_triangles=True);row={'frame':f}
 for name,vs in lily.items():
  visible=sum(tree.ray_cast(V((p.x,-3,p.z)),V((0,1,0)),p.y+3-.0005)[0] is None for p in vs)
  row[name]=round(visible/len(vs),4)
 # nearest actual vertex distance, both hands; not surface gap.
 from mathutils.kdtree import KDTree
 left=hand['Left crescent hand'];right=hand['Right crescent hand'];kd=KDTree(len(right))
 for j,p in enumerate(right):kd.insert(p,j)
 kd.balance();row['hand_vertex_gap_mm']=round(min(kd.find(p)[2] for p in left)*1000,3)
 result.append(row)
print('MEMORIAL',json.dumps(result))
(Path(__file__).resolve().parents[1]/'production/poses/V412-action.json').write_text(json.dumps(result,indent=2)+'\n')

