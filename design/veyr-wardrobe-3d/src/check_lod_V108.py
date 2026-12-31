"""Re-imported 337 sampled frames per V108 tier: sleeve fold, belt-case contacts and overall clearances.
The close source has pre-existing seam contacts. BVH overlap counts describe sampled triangle pairs, not continuous collision.
Convex upper sleeve envelopes estimate local volume retention, not exact enclosed garment volume.
"""
from pathlib import Path
import bpy,bmesh,sys,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import lod_V108 as draft
PAIRS=draft.a.pairs();GROUPS=set(sum((list(p)for p in PAIRS),[]))|{'sleeve_upper.R','sleeve_upper.L','bellows.R','bellows.L'}
FOCUS=[('sleeve_fore.R','case_front'),('cuff.R','case_front'),('paw.R','case_front'),('sleeve_fore.R','case_side.L'),('paw.R','case_side.L'),('sleeve_fore.R','torso'),('paw.R','torso'),('paw.R','belt'),('jaw','collar'),('muzzle','collar'),('head','collar'),('leg.L','leg.R'),('boot.L','boot.R')]

def load(p):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(p));rig,=[o for o in scene.objects if o.type=='ARMATURE'];ob,=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();return scene,rig,ob

def hull_volume(verts):
 bm=bmesh.new();vs=[bm.verts.new(v) for v in verts];ret=bmesh.ops.convex_hull(bm,input=vs,use_existing_faces=False);gone=set(ret['geom_interior'])|set(ret['geom_unused']);bmesh.ops.delete(bm,geom=[v for v in gone if isinstance(v,bmesh.types.BMVert) and v.is_valid and not v.link_faces],context='VERTS');bm.normal_update();volume=abs(bm.calc_volume(signed=True));bm.free();return volume

def probe(tier,path):
 scene,rig,ob=load(path);map_={s:[] for s in GROUPS};me=ob.data;me.calc_loop_triangles();name={v:k for k,v in draft.LABELS.items()}
 if tier=='10m': labels=draft.check_source_geometry(ob)
 else:
  attr=me.attributes['_SECTION'];assert attr.domain=='POINT',attr.domain
  labels=[]
  for t in me.loop_triangles:
   one={round(attr.data[i].value)for i in t.vertices};assert len(one)==1;labels.append(one.pop())
 for t,n in zip(me.loop_triangles,labels):
  p=name[n]
  if p in GROUPS:map_[p].append(tuple(t.vertices))
 compact={}
 for key,tri in map_.items():
  ids=sorted({i for t in tri for i in t});remap={v:i for i,v in enumerate(ids)};compact[key]=(ids,[tuple(remap[i]for i in t)for t in tri])
 # The specific action measures the upper sleeve envelopes, bellows and all held tools/cases. Some tiny optional flap surfaces may be absent only if declared.
 assert all(len(tr)>0 for key,(ids,tr) in compact.items()),[(k,len(v[1]))for k,v in compact.items()if not v[1]]
 counts={k:len(tr)for k,(ids,tr) in compact.items()};
 def evaluate():
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());vs=[ev.matrix_world@v.co for v in ev.data.vertices];ps={k:[vs[i]for i in ids]for k,(ids,tr) in compact.items()};trees={k:BVHTree.FromPolygons(ps[k],tr,all_triangles=True)for k,(ids,tr) in compact.items()};return vs,ps,trees
 def depth(ps,trees,a,b,count):
  if not count:return 0.
  d=0.
  # The nearest-face normal penetration proxy is the same convention used by the close author, and may be unreliable on open surfaces.
  for one,two in ((a,b),(b,a)):
   for p in ps[one]:
    n,normal,_,dist=trees[two].find_nearest(p)
    if n is not None and (p-n).dot(normal)<-.5*dist:d=max(d,dist)
  return d*1000
 vs,ps,trees=evaluate();rest={};rest_volume={s:hull_volume(ps['sleeve_upper.'+s]) for s in ('L','R')}
 for a,b in PAIRS:
  n=len(trees[a].overlap(trees[b]));rest[a+'/'+b]={'overlap_pairs':n,'depth_mm':round(depth(ps,trees,a,b,n),5) if (a,b) in FOCUS else None}
 result={}
 for action in bpy.data.actions:
  rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0];records={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0,'depth_max_mm':0.,'depth_max_frame':None,'non_seam_overlap_frames':[],'non_seam_overlap_max_pairs':0}for a,b in PAIRS};rows=[]
  for frame in range(round(action.frame_range[1])+1):
   scene.frame_set(frame);vs,ps,trees=evaluate()
   for a,b in PAIRS:
    pairs=trees[a].overlap(trees[b]);n=len(pairs);row=records[a+'/'+b];row['overlap_max_pairs']=max(row['overlap_max_pairs'],n)
    if n and (a,b)==('leg.L','leg.R'):
     af,bf=compact[a][1],compact[b][1]
     non_seam=sum(not any((ps[a][i]-ps[b][j]).length<.00002 for i in af[i0] for j in bf[j0]) for i0,j0 in pairs)
     if non_seam:row['non_seam_overlap_frames'].append(frame)
     row['non_seam_overlap_max_pairs']=max(row['non_seam_overlap_max_pairs'],non_seam)
    if n:row['overlap_frames'].append(frame)
    if n and (a,b) in FOCUS and (a,b)!=('leg.L','leg.R'):
     q=depth(ps,trees,a,b,n)
     if q>row['depth_max_mm']:row['depth_max_mm']=round(q,5);row['depth_max_frame']=frame
   def pos(k):return rig.matrix_world@rig.pose.bones[k].head
   row={'frame':frame,'floor_mm':1000*min(v.z for v in vs),'sole_mm':1000*min(v.z for s in ('L','R') for v in ps['boot.'+s])}
   for s in ('L','R'):
    q=pos('forearm.'+s)-pos('upper_arm.'+s);p=pos('hand.'+s)-pos('forearm.'+s);row['elbow_flex_deg_'+s]=math.degrees(q.angle(p));
   if action.name=='action_v108_reach':
    row['right_upper_sleeve_hull_volume_m3']=hull_volume(ps['sleeve_upper.R']);row['right_upper_sleeve_hull_ratio']=row['right_upper_sleeve_hull_volume_m3']/rest_volume['R']
    for case in ('case_front','case_side.L','case_rear.R'):
     row['right_paw_'+case+'_vertex_gap_mm']=1000*min(trees[case].find_nearest(v)[-1]for v in ps['paw.R'])
   rows.append(row)
  keys=[k for k in set().union(*(r.keys()for r in rows))if k!='frame'];result[action.name]={'frames':len(rows),'contact':records,'controls':{k:[round(min(r[k]for r in rows),6),round(max(r[k]for r in rows),6)]for k in keys}}
  if action.name=='action_v108_reach':result[action.name]['frame_samples']=rows
  print('CLIP',tier,action.name,len(rows),'floor min',result[action.name]['controls']['floor_mm'][0], 'focus new overlaps',[(k,len(v['overlap_frames']))for k,v in records.items()if v['overlap_frames'] and rest[k]['overlap_pairs']==0 and tuple(k.split('/')) in FOCUS],flush=True)
 assert sum(v['frames']for v in result.values())==337
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,'rest':rest,'rest_upper_sleeve_envelope_m3':rest_volume,'clips':result,'method':'exact authored source face labels / exported _SECTION; actual evaluated skinned integer frames; named BVH overlap, thigh pairs additionally excluding shared vertices within 0.02 mm, focus nearest-face-normal vertex depth except continuous thighs; upper sleeve convex envelope ratio; no continuous simulation'}
if __name__=='__main__':
 draft.author();args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m'];out={}
 for tier in args:out[tier]=probe(tier,ROOT/('rigged/V108.glb' if tier=='10m' else f'lod/{tier}/V108.glb'))
 (ROOT/'lod/evidence/V108-motion.json').write_text(json.dumps(out,indent=2)+'\n')
