"""Measure actual imported/deformed source vs the material split across five clips.
Target surface triangle multiset in world space at each 30 fps pose; selected
opera action contacts (cape vs tail and coat, pin, wings). No weather sign-off."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
TARGET='Joined chest and wing roots'
SILK='Right copper silk';PIN='Right sunburst pin'
PAIRS=[(SILK,n) for n in ('Tail fan -1','Tail fan 0','Tail fan 1','Sea blue train','Right coverts','Right fan 0','Right fan 1','Right fan 2','Right fan 3','Right fan 4',TARGET,PIN)]+[(TARGET,'Golden bodice scrolls'),(TARGET,'Left coverts'),(TARGET,'Right coverts')]
def canonical(P,T):
    x=np.rint(P[T]*1e6).astype(np.int64)
    order=np.lexsort((x[:,:,2],x[:,:,1],x[:,:,0]),axis=1)
    x=np.take_along_axis(x,order[:,:,None],axis=1).reshape(-1,9)
    return x[np.lexsort(tuple(x[:,i] for i in reversed(range(9))))]
def snapshot(path):
    scene,rig,parts=load(path)
    lookup={o.name:o for o in parts}
    names=set(n for pair in PAIRS for n in pair)
    assert names<=lookup.keys()
    topology={n:np.array([tuple(t.vertices) for t in lookup[n].data.loop_triangles]) for n in names}
    rows={};motion={}
    for act in bpy.data.actions:
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        rows[act.name]=[];motion[act.name]=[]
        for f in range(round(act.frame_range[1])+1):
            scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get()
            P={}
            for n in names:
                ev=lookup[n].evaluated_get(graph);P[n]=np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
            tris=canonical(P[TARGET],topology[TARGET])
            motion[act.name].append(hashlib.sha256(tris.tobytes()).hexdigest())
            trees={};bounds={n:(p.min(0),p.max(0)) for n,p in P.items()}
            row=[]
            for a,b in PAIRS:
                alo,ahi=bounds[a];blo,bhi=bounds[b]
                c=0
                if ((alo<=bhi)&(blo<=ahi)).all():
                    for n in (a,b):
                        if n not in trees:trees[n]=BVHTree.FromPolygons(P[n].tolist(),topology[n],all_triangles=True)
                    c=len(trees[a].overlap(trees[b]))
                row.append(c)
            rows[act.name].append(row)
        print(path.name,act.name,len(rows[act.name]),flush=True)
    return rows,motion
def main():
    source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    a,x=snapshot(source);b,y=snapshot(candidate);assert a.keys()==b.keys()
    same=sum(h==k for clip in x for h,k in zip(x[clip],y[clip]))
    total=sum(map(len,x.values()))
    unchanged_pairs=sum(i==j for clip in a for p,q in zip(a[clip],b[clip]) for i,j in zip(p,q))
    introduced=[];contacts={}
    for clip in a:
        contacts[clip]={}
        for c,pair in enumerate(PAIRS):
            before=np.array(a[clip])[:,c];after=np.array(b[clip])[:,c]
            new=np.flatnonzero((before==0)&(after>0)).tolist()
            if new:introduced.append([clip,pair,new])
            if before.any() or after.any():
                contacts[clip][' / '.join(pair)]={'source_frames':np.flatnonzero(before).tolist(),'trial_frames':np.flatnonzero(after).tolist(),'source_max_triangle_pairs':int(before.max()),'trial_max_triangle_pairs':int(after.max())}
    result={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),
      'poses':{k:len(v) for k,v in x.items()},'target_quantized_world_triangle_matches':same,'target_sampled_poses':total,
      'target_triangles':1480,'position_quantization_m':1e-6,'pairs_per_pose':len(PAIRS),'equal_pair_counts':unchanged_pairs,'total_pair_pose_comparisons':total*len(PAIRS),
      'newly_intersecting_pair_poses':introduced,'observed_contacts':contacts,'scope':'Blender actual imported authored clips only; existing source intersections noted, not live cloth or GPU tests.'}
    out.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='observed_contacts'})
    assert same==total and unchanged_pairs==total*len(PAIRS) and not introduced
if __name__=='__main__':main()
