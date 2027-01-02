"""Actual Blender reimport at every authored integer-frame pose; compare
world triangle geometry and named contact counts for two split regions."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
from audit_material_V406 import canonical
UP='Joined chest and wing roots';LOW='Joined legs and scaled ankles'
CHECKS={
'611':(['Cream Y harness','Snow line','Standing collar','Left quilt skirt','Right quilt skirt'],['Left knee plate','Right knee plate','Left wool gaiter','Right wool gaiter','Left quilt skirt','Right quilt skirt']),
'612':(['Front and rear harness','Left inner fleece','Right inner fleece','Left upper latch','Right upper latch','Left lower latch','Right lower latch'],['Left coat hem','Right coat hem','Left ankle down','Right ankle down']),
'621':(['Gold frog closures','Left poppy coat','Right poppy coat','Standing collar'],['Left poppy coat','Right poppy coat','Left scout buttons','Right scout buttons']),
'622':(['Diagonal overlap','Storm collar','Tether ring','Sash ribbons','Bound waist'],['Left leg wraps','Right leg wraps','Left coat hem','Right coat hem','Sash ribbons','Tether ring']),
}
def pairs(id):
 u,l=CHECKS[id];return [(UP,LOW)]+[(UP,n) for n in u+['Left coverts','Right coverts','Left fan 0','Right fan 0']]+[(LOW,n) for n in l+['Tail fan -1','Tail fan 0','Tail fan 1','Left toe','Right toe']]
def snapshot(id,path):
 scene,rig,parts=load(path);lookup={o.name:o for o in parts};checks=pairs(id);names=set(sum((list(p) for p in checks),[]));assert names<=lookup.keys()
 topology={n:np.array([tuple(t.vertices) for t in lookup[n].data.loop_triangles]) for n in names}
 assert len(topology[UP])==1480
 poses={};contacts={}
 for a in bpy.data.actions:
  rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];poses[a.name]=[];contacts[a.name]=[]
  for f in range(round(a.frame_range[1])+1):
   scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get();P={}
   for n in sorted(names):
    ev=lookup[n].evaluated_get(graph);P[n]=np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
   poses[a.name].append([hashlib.sha256(canonical(P[n],topology[n]).tobytes()).hexdigest() for n in (UP,LOW)])
   trees={};bounds={n:(v.min(0),v.max(0)) for n,v in P.items()};row=[]
   for n,m in checks:
    hit=0;lo,hi=bounds[n];lo2,hi2=bounds[m]
    if ((lo<=hi2)&(lo2<=hi)).all():
     for k in (n,m):
      if k not in trees:trees[k]=BVHTree.FromPolygons(P[k].tolist(),topology[k],all_triangles=True)
     hit=len(trees[n].overlap(trees[m]))
    row.append(hit)
   contacts[a.name].append(row)
  print(id,path.parent.name,a.name,len(poses[a.name]),flush=True)
 return poses,contacts
def main():
 id=sys.argv[sys.argv.index('--')+1];out=ROOT/'production/refinement/birdfolk-surface-material';source=ROOT/f'rigged/{id}.glb';cand=out/f'candidates/{id}.glb'
 a,x=snapshot(id,source);b,y=snapshot(id,cand);assert a.keys()==b.keys()
 same=sum(i==j for k in a for p,q in zip(a[k],b[k]) for i,j in zip(p,q));total=sum(map(len,a.values()))
 equal=sum(i==j for k in x for p,q in zip(x[k],y[k]) for i,j in zip(p,q));wanted=total*len(pairs(id));contacts={}
 for k in x:
  contacts[k]={}
  for j,(n,m) in enumerate(pairs(id)):
   p=np.array(x[k])[:,j];q=np.array(y[k])[:,j]
   contacts[k][n+' / '+m]={'source_contact_frames':np.flatnonzero(p).tolist(),'candidate_contact_frames':np.flatnonzero(q).tolist(),'source_peak_pairs':int(p.max()),'candidate_peak_pairs':int(q.max()),'new_contact_frames':np.flatnonzero((p==0)&(q>0)).tolist()}
 result={'id':id,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(cand.read_bytes()).hexdigest(),'poses':{k:len(v) for k,v in a.items()},'matching_world_triangle_multisets':same,'total_section_poses':total*2,'poses_per_rig':total,'quantization_m':1e-6,'equal_contact_pair_pose_counts':equal,'total_contact_pair_pose_counts':wanted,'existing_contacts':contacts,'scope':'Blender actual imported authored clips; source contacts may represent intentional seams or clipping. Not continuous contact, weather or final player approval.'}
 (out/f'evidence/{id}-motion.json').write_text(json.dumps(result,indent=2)+'\n');print(id,same,total*2,equal,wanted,flush=True)
 assert same==total*2 and equal==wanted
if __name__=='__main__':main()
