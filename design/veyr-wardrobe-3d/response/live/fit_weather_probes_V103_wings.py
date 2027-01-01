"""Fit conservative skin-weighted V103 point guards from the actual authored
Godot capture. Full Blender BVH remains authoritative for sampled triangles."""
from pathlib import Path
import itertools,json,sys
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin

def weighted_point(mesh,index,names):
    for surface in mesh['surfaces']:
        count=len(surface['vertices'])//3
        if index>=count:
            index-=count; continue
        joints=np.array(surface['joint']).reshape(count,-1)
        weights=np.array(surface['weight']).reshape(count,-1)
        xyz=np.array(surface['vertices']).reshape(count,3)[index]
        result=[]
        for joint,weight in zip(joints[index],weights[index]):
            if weight>0:
                bind=np.array(mesh['binds'][joint]).reshape(3,4)
                point=bind[:,:3]@xyz+bind[:,3]
                result.append([names[mesh['bones'][joint]],round(float(weight),8),*np.round(point,8).tolist()])
        return result
    raise IndexError(index)

def main():
    source,target=map(Path,sys.argv[1:3])
    document=json.loads(source.read_text())
    ids={b['index']:i for i,b in enumerate(document['bones'])}
    names={b['index']:b['name'] for b in document['bones']}
    transforms=np.fromfile(source.with_suffix('.f32'),dtype='<f4').reshape(len(document['samples'])*2,len(ids),3,4)[::2]
    parts=document['parts']; moving=parts[:document['moving_count']]
    geometry={p:worldskin(document['meshes'][p],ids,transforms)[0] for p in parts}
    pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    output={'id':'V103','sha':document['sha'],'sample_count':len(transforms),
            'probe_policy':'Up to three spatially separated pairs per nearby named surface pair; candidates sampled every eighth authored pose, thresholds are 60% of the measured minimum over all 809 authored poses. Pairs beyond 40 mm are excluded from point guards but remain in full BVH audit.',
            'probes':[],'patches':[]}
    covered=set()
    for a,b in pairs:
        A,B=geometry[a],geometry[b]; candidates=[]
        for frame in range(0,len(transforms),8):
            if (A[frame].max(0)+.04<B[frame].min(0)).any() or (B[frame].max(0)+.04<A[frame].min(0)).any(): continue
            dist,index=cKDTree(B[frame]).query(A[frame])
            for j in np.argsort(dist)[:24]:
                if dist[j]<.04: candidates.append((float(dist[j]),int(j),int(index[j])))
        chosen=[]
        for _,j,k in sorted(candidates):
            if any(np.linalg.norm(A[0,j]-A[0,old])<.018 for old in chosen): continue
            minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            if minimum<.0002: continue
            chosen.append(j); covered.add((a,b))
            output['probes'].append([a,b,j,k,round(minimum*.60,7),weighted_point(document['meshes'][a],j,names),weighted_point(document['meshes'][b],k,names),minimum])
            if len(chosen)==3: break
    assert output['probes'] and all(any(p[0]==wing for p in output['probes']) for wing in moving)
    output['point_guard_pairs']=len(covered)
    output['all_bvh_pairs']=len(pairs)
    target.write_text(json.dumps(output,indent=2)+'\n')
    print(f"Fitted {len(output['probes'])} probes across {len(covered)}/{len(pairs)} section pairs")

if __name__=='__main__': main()
