"""Audit the atlas actions in the actual 60 Hz Godot capture. This complements
secondary motion tests with the original authored anatomy/contact checks."""
from pathlib import Path
import sys,json
import numpy as np
from mathutils.kdtree import KDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def run(src,out):
 d=json.loads(src.read_text());id=d['id'];assert id in ('641','642')
 ids={b['index']:i for i,b in enumerate(d['bones'])}
 names={b['name']:i for i,b in enumerate(d['bones'])}
 samples=d['samples'];selected=[i for i,r in enumerate(samples) if r[0].startswith('action_')]
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
 frames=tf[np.ravel([[i*2,i*2+1] for i in selected])]
 if id=='641':
  pairs=[('Crown feathers',n) for n in ['Left coverts']+[f'Left fan {k}' for k in range(5)]]+[('Left split wrap','Tail fan '+str(k)) for k in (-1,0,1)]+[('Right split wrap','Tail fan '+str(k)) for k in (-1,0,1)]
 else:
  pairs=[('Throat and head','Crossed silk lapels'),('Throat and head','Five gold clasps'),('Singing mandible','Bill')]+[('Reversible blue vine',side+' '+part) for side in ('Left','Right') for part in ['coverts']+[f'fan {k}' for k in range(5)]]
 geo={p:worldskin(d['meshes'][p],ids,frames) for p in set(sum(([a,b] for a,b in pairs),[]))}
 results={}
 for a,b in pairs:
  A,fa=geo[a];B,fb=geo[b];counts=[];dist=[]
  for x,y in zip(A,B):
   first=tree(x,fa);second=tree(y,fb);counts.append(len(first.overlap(second)))
   # Sampled vertex-to-vertex separation only, never a triangle gap guarantee.
   kd=KDTree(len(y))
   for i,p in enumerate(y):kd.insert(p,i)
   kd.balance();dist.append(min(kd.find(p)[2] for p in x)*1000)
  counts=np.array(counts).reshape(-1,2);dist=np.array(dist).reshape(-1,2)
  results[a+' / '+b]={'authored_intersection_frames':int(np.count_nonzero(counts[:,0])),'live_intersection_frames':int(np.count_nonzero(counts[:,1])),'authored_peak_triangle_pairs':int(counts[:,0].max()),'live_peak_triangle_pairs':int(counts[:,1].max()),'new_pair_frames':np.flatnonzero((counts[:,0]==0)&(counts[:,1]>0)).tolist(),'sampled_vertex_gap_mm_min':dist.min(0).tolist()}
 # Measure action-specific joint displacement in parent local space, not root motion.
 def relative(child,parent):
  A=frames[::2,names[parent]];B=frames[::2,names[child]]
  p=np.einsum('fij,fj->fi',np.linalg.inv(A[:,:,:3]),B[:,:,3]-A[:,:,3])
  return p
 if id=='641':
  p=relative('hand.L','chest')
  motion={'left_hand_chest_local_displacement_mm':float(np.linalg.norm(p-p[0],axis=1).max()*1000),'left_hand_height_vs_chest_mm_bounds':[float(p[:,1].min()*1000),float(p[:,1].max()*1000)]}
 else:
  p=relative('breath.L','neck');q=relative('breath.R','neck')
  A=frames[::2,names['head']];B=frames[::2,names['jaw']]
  R=np.einsum('fij,fjk->fik',np.linalg.inv(A[:,:,:3]),B[:,:,:3]);V=np.einsum('ij,fjk->fik',np.linalg.inv(R[0]),R)
  ang=np.rad2deg(np.arccos(np.clip((np.trace(V,axis1=1,axis2=2)-1)/2,-1,1)))
  gap=np.linalg.norm(p-q,axis=1)*1000
  rel_angles={}
  for n in ('breath.L','breath.R'):
   A=frames[::2,names['neck']];B=frames[::2,names[n]]
   R=np.einsum('fij,fjk->fik',np.linalg.inv(A[:,:,:3]),B[:,:,:3]);V=np.einsum('ij,fjk->fik',np.linalg.inv(R[0]),R)
   ang2=np.rad2deg(np.arccos(np.clip((np.trace(V,axis1=1,axis2=2)-1)/2,-1,1)))
   rel_angles[n]=float(ang2.max())
  # Measure the actual weighted throat surface centroid separation, not the
  # coincident joint pivots. A geometry-width proxy, not enclosed volume.
  mesh=d['meshes']['Throat and head'];weights=[]
  for surf in mesh['surfaces']:
   j=np.array(surf['joint']).reshape(-1,4);w=np.array(surf['weight']).reshape(-1,4)
   assigned=np.array(mesh['bones'])[j]
   weights.append(np.stack([np.sum(w*(assigned==d['bones'][names[k]]['index']),axis=1) for k in ('breath.L','breath.R')],axis=1))
  W=np.concatenate(weights);xyz=geo['Throat and head'][0][::2]
  C=np.einsum('fvi,vs->fsi',xyz,W)/W.sum(0)[None,:,None]
  surface_gap=np.linalg.norm(C[:,0]-C[:,1],axis=1)*1000
  motion={'breath_bone_separation_mm_min_max':[float(gap.min()),float(gap.max())],'breath_left_parent_local_max_translation_mm':float(np.linalg.norm(p-p[0],axis=1).max()*1000),'jaw_head_relative_max_rotation_deg':float(ang.max()),'breath_joint_parent_local_peak_rotation_deg':rel_angles,'weighted_throat_centroid_separation_mm_min_max':[float(surface_gap.min()),float(surface_gap.max())],'weighted_throat_centroid_separation_delta_mm':float(np.ptp(surface_gap)),'scope':'Bone motion and area-unweighted skin-influence centroid separation proxy; not physical enclosed throat volume, airflow or audio.'}
 report={'id':id,'source_sha256':d['sha'],'action':samples[selected[0]][0],'hz':d['hz'],'paired_action_samples':len(selected),'measurement':motion,'pairs':results,'scope':'Blender BVH on actual Godot CPU-skinned paired action samples. Sampled vertex gaps are upper bounds for mesh distance; existing attachments not classified as collision-free.'}
 out.write_text(json.dumps(report,indent=2)+'\n');print(id,motion,results)
 assert not any(v['new_pair_frames'] for v in results.values())
if __name__=='__main__':run(*map(Path,sys.argv[sys.argv.index('--')+1:]))
