"""Actual Blender reimport comparison across all five complete authored clips.
No new named gaze/other section intersection and same joint matrices and all
untouched sections. Existing anatomical attachments are not zero-contact claims.
"""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
from refine_nape_342 import decode
TARGET='Nape feathers'
def digest(x):return hashlib.sha256(x).hexdigest()
def snapshot(path):
    scene,rig,parts=load(path)
    lookup={o.name:o for o in parts}
    assert TARGET in lookup
    others=sorted(set(lookup)-{TARGET})
    topology={n:[tuple(t.vertices) for t in lookup[n].data.loop_triangles] for n in lookup}
    pose_hash={};rows={};matrices={}
    for act in sorted(bpy.data.actions,key=lambda a:a.name):
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        rows[act.name]=[];pose_hash[act.name]=[];matrices[act.name]=[]
        for f in range(round(act.frame_range[1])+1):
            scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get();P={}
            for n in lookup:
                ev=lookup[n].evaluated_get(graph);P[n]=np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
            matrices[act.name].append(np.array([list(row) for bone in rig.pose.bones for row in bone.matrix],dtype=np.float64))
            h=hashlib.sha256()
            for n in others:h.update(P[n].tobytes());h.update(np.asarray(topology[n],dtype=np.int32).tobytes())
            pose_hash[act.name].append(h.hexdigest())
            A=P[TARGET];lo,hi=A.min(0),A.max(0);t=BVHTree.FromPolygons(A.tolist(),topology[TARGET],all_triangles=True);row=[]
            for n in others:
                B=P[n];c=0
                if ((lo<=B.max(0))&(B.min(0)<=hi)).all():
                    t2=BVHTree.FromPolygons(B.tolist(),topology[n],all_triangles=True)
                    c=len(t.overlap(t2))
                row.append(c)
            rows[act.name].append(row)
        print(path.name,act.name,len(rows[act.name]),flush=True)
    return others,pose_hash,rows,matrices
def main():
    source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    a,ab=decode(source.read_bytes());b,bb=decode(candidate.read_bytes())
    node,=[n for n in a['nodes'] if n['name']==TARGET]
    pr,=a['meshes'][node['mesh']]['primitives']
    ids={pr['attributes'][k] for k in ('POSITION','NORMAL','COLOR_0')}
    excluded=set()
    for i in ids:
        v=a['bufferViews'][a['accessors'][i]['bufferView']];excluded.update(range(v.get('byteOffset',0),v.get('byteOffset',0)+v['byteLength']))
    assert len(ab)==len(bb)
    assert all(x==y or i in excluded for i,(x,y) in enumerate(zip(ab,bb))),'unexpected buffer differences'
    for i,v in enumerate(a['accessors']):
        if i not in ids:assert b['accessors'][i]==v
    for k in a:
        if k!='accessors':assert a[k]==b[k],k
    names,hash1,r1,m1=snapshot(source);names2,hash2,r2,m2=snapshot(candidate);assert names==names2 and r1.keys()==r2.keys()
    poses=sum(len(x) for x in r1.values());changed=[];observed={};eq=0;worst=0.
    for clip in r1:
        A=np.array(r1[clip]);B=np.array(r2[clip]);eq+=int((A==B).sum());worst=max(worst,float(np.max(np.abs(np.array(m1[clip])-np.array(m2[clip])))))
        for j,n in enumerate(names):
            introduced=np.flatnonzero((A[:,j]==0)&(B[:,j]>0)).tolist()
            if introduced:changed.append([clip,n,introduced])
            if A[:,j].any() or B[:,j].any():observed[clip+' / '+n]={'source_frames':int(np.count_nonzero(A[:,j])),'candidate_frames':int(np.count_nonzero(B[:,j])),'source_peak':int(A[:,j].max()),'candidate_peak':int(B[:,j].max())}
    result={'source_sha256':digest(source.read_bytes()),'candidate_sha256':digest(candidate.read_bytes()),'exact_unchanged_sections_per_pose':len(names),'poses':{k:len(v) for k,v in r1.items()},'unchanged_section_pose_matches':sum(i==j for k in hash1 for i,j in zip(hash1[k],hash2[k])),'joint_matrix_max_abs_delta':worst,'named_pair_pose_comparisons':poses*len(names),'equal_named_pair_counts':eq,'new_named_pair_poses':changed,'observed_contacts':observed}
    out.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='observed_contacts'})
    assert hash1==hash2 and worst<1e-8 and not changed
if __name__=='__main__':main()
