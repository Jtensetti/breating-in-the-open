"""Re-import candidates and compare deformed joined-upper triangles and contact
counts against the accepted rigs on every authored integer-frame pose."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
from audit_material_V406 import canonical
TARGET='Joined shoulders sleeves wrists and palms'
CHECKS={'313': ['Hood braid', 'Left cuff piping', 'Left fingers', 'Left flaring coat panel', 'Left keeper cord', 'Left lesser wing', 'Left long wing', 'Left snowflake mitten', 'Right cuff piping', 'Right fingers', 'Right flaring coat panel', 'Right keeper cord', 'Right lesser wing', 'Right long wing', 'Right snowflake mitten'], '323': ['Hat band and trailing ribbons', 'Left chin tie', 'Left fingers', 'Left lesser wing', 'Left long wing', 'Left saddle skirt', 'Left waist straps', 'Right chin tie', 'Right fingers', 'Right lesser wing', 'Right long wing', 'Right saddle skirt', 'Right waist straps'], '343': ['Left bound slot', 'Left fingers', 'Left lesser wing', 'Left long wing', 'Left storm cuff', 'Right bound slot', 'Right fingers', 'Right lesser wing', 'Right long wing', 'Right storm cuff', 'Sash knot and tails', 'Split rain skirt', 'Storm flap'], '423': ['Folding hood', 'Left cuff braid', 'Left fingers', 'Left galloping foal', 'Left glove binding', 'Left riding skirt', 'Riding cowl', 'Right cuff braid', 'Right fingers', 'Right galloping foal', 'Right glove binding', 'Right riding skirt'], '443': ['Cross wound sash', 'Left crescent', 'Left fingers', 'Left lapped panel', 'Left open sleeve', 'Oiled half cape', 'Pier knot', 'Right crescent', 'Right fingers', 'Right lapped panel', 'Right open sleeve'], '523': ['Left crossed laces', 'Left fingers', 'Left flared sleeve', 'Left horn', 'Left vent panel', 'Right crossed laces', 'Right fingers', 'Right flared sleeve', 'Right horn', 'Right vent panel', 'Standing cross collar'], '533': ['Double bow and tails', 'Left fingers', 'Left gathered undersleeve', 'Left knit ribs and leather keeper', 'Left plait', 'Left short bell sleeve', 'Open bread pouch', 'Right fingers', 'Right gathered undersleeve', 'Right knit ribs and leather keeper', 'Right plait', 'Right short bell sleeve', 'Round loaf'], '543': ['Fringed tails', 'Knotted jacket', 'Left fingers', 'Left horn', 'Left jacket skirt', 'Lift cape', 'Low shell clasp', 'Right fingers', 'Right horn', 'Right jacket skirt']}
def snapshot(id,path):
 scene,rig,parts=load(path);lookup={o.name:o for o in parts};names=[TARGET]+CHECKS[id];assert set(names)<=lookup.keys()
 topology={n:np.array([tuple(t.vertices) for t in lookup[n].data.loop_triangles]) for n in names}
 assert len(topology[TARGET])==2120
 poses={};contacts={}
 for a in bpy.data.actions:
  rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
  poses[a.name]=[];contacts[a.name]=[]
  for f in range(round(a.frame_range[1])+1):
   scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get();P={}
   for n in names:
    ev=lookup[n].evaluated_get(graph);P[n]=np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
   tri=canonical(P[TARGET],topology[TARGET]);poses[a.name].append(hashlib.sha256(tri.tobytes()).hexdigest())
   tree=BVHTree.FromPolygons(P[TARGET].tolist(),topology[TARGET],all_triangles=True);lo=P[TARGET].min(0);hi=P[TARGET].max(0);row=[]
   for n in CHECKS[id]:
    hit=0
    if ((lo<=P[n].max(0))&(P[n].min(0)<=hi)).all():
     t=BVHTree.FromPolygons(P[n].tolist(),topology[n],all_triangles=True);hit=len(tree.overlap(t))
    row.append(hit)
   contacts[a.name].append(row)
  print(id,path.parent.name,a.name,len(poses[a.name]),flush=True)
 return poses,contacts
def main():
 id=sys.argv[sys.argv.index('--')+1];out=ROOT/'production/refinement/other-child-material'
 source=ROOT/f'rigged/{id}.glb';cand=out/f'candidates/{id}.glb'
 a,x=snapshot(id,source);b,y=snapshot(id,cand);assert a.keys()==b.keys()
 same=sum(i==j for k in a for i,j in zip(a[k],b[k]));total=sum(map(len,a.values()))
 equal=sum(i==j for k in x for p,q in zip(x[k],y[k]) for i,j in zip(p,q));wanted=total*len(CHECKS[id]);contacts={}
 for k in x:
  contacts[k]={}
  for j,n in enumerate(CHECKS[id]):
   p=np.array(x[k])[:,j];q=np.array(y[k])[:,j]
   contacts[k][n]={'source_contact_frames':np.flatnonzero(p).tolist(),'candidate_contact_frames':np.flatnonzero(q).tolist(),'source_peak_pairs':int(p.max()),'candidate_peak_pairs':int(q.max()),'new_contact_frames':np.flatnonzero((p==0)&(q>0)).tolist()}
 result={'id':id,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(cand.read_bytes()).hexdigest(),'poses':{k:len(v) for k,v in a.items()},'matching_world_triangle_multisets':same,'total_poses':total,'quantization_m':1e-6,'equal_contact_pair_pose_counts':equal,'total_contact_pair_pose_counts':wanted,'existing_contacts':contacts,'scope':'Blender actual imported authored clips; existing source contacts may represent intentional seams or clipping. Not continuous contact, weather or final player approval.'}
 (out/f'evidence/{id}-motion.json').write_text(json.dumps(result,indent=2)+'\n');print(id,same,total,equal,wanted,flush=True)
 assert same==total and equal==wanted
if __name__=='__main__':main()
