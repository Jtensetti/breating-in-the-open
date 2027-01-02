"""Re-import 313 at all distances and measure the fitted mitten action and
wing/garment clearance using the original close review's contact pairs.
A whole-body collision or live cloth/weather claim is not made."""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from review_glade_young import TESTS,WINGS
PAIRS=TESTS['313']
def examine(path,tier):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(path))
 rig,=[o for o in sc.objects if o.type=='ARMATURE']
 parts=[o for o in sc.objects if o.type=='MESH' and o.find_armature()==rig]
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 sections={}
 for ob in parts:
  ob.data.calc_loop_triangles()
  tags=ob.data.attributes.get('_SECTION')
  lookup=json.loads(ob['source_sections']) if tags else {}
  for f in ob.data.loop_triangles:
   idx=tuple(f.vertices)
   if tags:
    ids={round(tags.data[i].value) for i in idx};assert len(ids)==1
    name=lookup[str(ids.pop())]
   else:name=ob.name
   sections.setdefault(name,{}).setdefault(ob.name,[]).append(idx)
 def targets(name):
  if name in sections:return [name]
  names=['Left '+name,'Right '+name];assert all(n in sections for n in names),(tier,name,list(sections))
  return names
 result={}
 for action in bpy.data.actions:
  rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
  contacts={a+' / '+b:[] for a,b in PAIRS};floor=[];pose=[]
  for frame in range(round(action.frame_range[1])+1):
   sc.frame_set(frame)
   dg=bpy.context.evaluated_depsgraph_get();cache={};v_cache={}
   for ob in parts:
    ev=ob.evaluated_get(dg);v_cache[ob.name]=[ev.matrix_world@v.co for v in ev.data.vertices]
   floor.append(min(p.z for vv in v_cache.values() for p in vv))
   def tree(name):
    if name not in cache:
     verts=[];tris=[]
     for part in targets(name):
      for ob,faces in sections[part].items():
       vv=v_cache[ob];inds=sorted({i for f in faces for i in f});offset={i:len(verts)+j for j,i in enumerate(inds)}
       verts.extend(vv[i] for i in inds);tris.extend(tuple(offset[i] for i in f) for f in faces)
     cache[name]=(BVHTree.FromPolygons(verts,tris,all_triangles=True),verts)
    return cache[name]
   for a,b in PAIRS:
    overlap=tree(a)[0].overlap(tree(b)[0])
    if overlap:contacts[a+' / '+b].append([frame,len(overlap)])
   if action.name=='action_313_wear_mittens':
    def pos(n):return rig.matrix_world@rig.pose.bones[n].head
    row={'frame':frame}
    for side,d in [('Left ','.L'),('Right ','.R')]:
     pts=tree(side+'fingers')[1];mitten=tree(side+'snowflake mitten')[0]
     row[side+'finger_to_mitten_mm']=1000*min(mitten.find_nearest(p)[-1] for p in pts)
     row[side+'cuff_joint_to_wrist_mm']=1000*(pos('hand'+d)-pos('glove'+d)).length
     row[side+'cuff_surface_to_wrist_mm']=1000*mitten.find_nearest(pos('hand'+d))[-1]
    rt=[pos(b+d) for d,b in [('.L','hand'),('.L','forearm'),('.L','upper_arm'),('.R','upper_arm'),('.R','forearm'),('.R','hand')]]
    row['whole_route_mm']=1000*sum((a-b).length for a,b in zip(rt,rt[1:]));pose.append(row)
  data={'frames':len(floor),'min_floor_mm':1000*min(floor),'crossings':contacts}
  if pose:data['action_frames']=pose
  result[action.name]=data
  print(tier,action.name,'floor',round(data['min_floor_mm'],4),'crossings',{k:(len(v),v[0],v[-1]) for k,v in contacts.items() if v},flush=True)
  if pose:print('At 59',pose[59],flush=True)
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':{n:sum(len(f) for f in gr.values()) for n,gr in sections.items()},'clips':result}
if __name__=='__main__':
 data={tier:examine(ROOT/p,tier) for tier,p in [('10m','rigged/313.glb'),('40m','lod/40m/313.glb'),('120m','lod/120m/313.glb')]}
 (ROOT/'lod/evidence/313-motion.json').write_text(json.dumps(data,indent=2)+'\n')
 for tier,value in data.items():
  assert sum(v['frames'] for v in value['clips'].values())==227
  assert min(v['min_floor_mm'] for v in value['clips'].values())>-.01
  assert not any(h for v in value['clips'].values() for h in v['crossings'].values())
  peak=value['clips']['action_313_wear_mittens']['action_frames'][59]
  for side in ('Left ','Right '):
   assert 0<peak[side+'finger_to_mitten_mm']<12
   assert peak[side+'cuff_joint_to_wrist_mm']<12
  assert 950<peak['whole_route_mm']<954
