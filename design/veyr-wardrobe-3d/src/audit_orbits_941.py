"""Every authored integer frame, eye-vs-skin/adjacent sections and unchanged mesh proof."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
from audit_material_V406 import canonical
from refine_nape_342 import digest
def snapshot(path):
    scene,rig,parts=load(path);lookup={o.name:o for o in parts};target=lookup['Portrait']
    topology={};eye=None
    for n,o in lookup.items():
        o.data.calc_loop_triangles()
        topology[n]=np.array([tuple(t.vertices) for t in o.data.loop_triangles])
        if n=='Portrait':
            slot=next(i for i,m in enumerate(o.data.materials) if 'sclera amber iris pupil catchlight' in m.name)
            eye=np.array([t.material_index==slot for t in o.data.loop_triangles])
    assert eye is not None and eye.any()
    names=['Portrait non-optical regions']+sorted(set(lookup)-{'Portrait'})
    pose_hash={};rows={};matrices={}
    for act in sorted(bpy.data.actions,key=lambda a:a.name):
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        rows[act.name]=[];pose_hash[act.name]=[];matrices[act.name]=[]
        for frame in range(round(act.frame_range[1])+1):
            scene.frame_set(frame);graph=bpy.context.evaluated_depsgraph_get()
            P={n:np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices]) for n,o in lookup.items() for ev in [o.evaluated_get(graph)]}
            matrices[act.name].append(np.array([list(row) for bone in rig.pose.bones for row in bone.matrix],dtype=np.float64))
            h=hashlib.sha256()
            for n in sorted(lookup):
                t=topology[n] if n!='Portrait' else topology[n][~eye]
                h.update(canonical(P[n],t).tobytes())
            pose_hash[act.name].append(h.hexdigest())
            A=P['Portrait'];Te=topology['Portrait'][eye];ap=A[Te].reshape(-1,3)
            tree=BVHTree.FromPolygons(A.tolist(),Te.tolist(),all_triangles=True);lo,hi=ap.min(0),ap.max(0)
            row=[]
            for n in names:
                if n=='Portrait non-optical regions':B=A;T=topology['Portrait'][~eye]
                else:B=P[n];T=topology[n]
                c=0
                if ((lo<=B.max(0))&(B.min(0)<=hi)).all():
                    c=len(tree.overlap(BVHTree.FromPolygons(B.tolist(),T.tolist(),all_triangles=True)))
                row.append(c)
            rows[act.name].append(row)
        print(path,act.name,len(rows[act.name]),flush=True)
    return names,pose_hash,rows,matrices
def main():
    source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    names,a,ra,ma=snapshot(source);ns,b,rb,mb=snapshot(candidate);assert ns==names and a.keys()==b.keys()
    observations={};new=[];worst=0;total=0
    for act in ra:
        A=np.array(ra[act]);B=np.array(rb[act]);total+=len(A);worst=max(worst,float(np.max(np.abs(np.array(ma[act])-np.array(mb[act])))))
        for i,n in enumerate(names):
            old=A[:,i];newv=B[:,i]
            if np.any(old)|np.any(newv):
                observations[act+' / '+n]={'source_contact_frames':int(np.count_nonzero(old)),'candidate_contact_frames':int(np.count_nonzero(newv)),'source_peak_pairs':int(old.max()),'candidate_peak_pairs':int(newv.max())}
            if ((old==0)&(newv>0)).any():new.append({'clip':act,'section':n,'frames':np.flatnonzero((old==0)&(newv>0)).tolist()})
    result={'source_sha256':digest(source.read_bytes()),'candidate_sha256':digest(candidate.read_bytes()),'frames':total,'pose_matches_other_geometry':sum(x==y for k in a for x,y in zip(a[k],b[k])),'joint_matrix_max_abs_delta':worst,'named_pair_comparisons':total*len(names),'new_contact_sections':new,'observations':observations,'scope':'Intersecting BVH triangle pairs at integer skeletal animation frames; not a continuous collision or weather claim.'}
    out.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
    assert a==b and worst<1e-8 and not new
if __name__=='__main__':main()
