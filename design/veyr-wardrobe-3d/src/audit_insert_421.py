"""Re-import exact source and insert trial. Exhaustively test sampled
insert/other named section contacts through all five authored clips."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
SECTION='Cream saddle breeches'
def snapshot(path):
    scene,rig,parts=load(path)
    parts=sorted(parts,key=lambda o:o.name);target=next(o for o in parts if o.name==SECTION);others=[o for o in parts if o!=target]
    topology={o.name:[tuple(t.vertices) for t in o.data.loop_triangles] for o in parts}
    rest={o.name:np.array([list(o.matrix_world@v.co) for v in o.data.vertices]) for o in parts}
    rows={};motion={}
    for act in bpy.data.actions:
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        rows[act.name]={o.name:[] for o in others}
        for f in range(round(act.frame_range[1])+1):
            scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get()
            def pose(o):
                ev=o.evaluated_get(graph);return np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
            P=pose(target);t=BVHTree.FromPolygons(P.tolist(),topology[SECTION],all_triangles=True);lo=P.min(0);hi=P.max(0)
            for o in others:
                Q=pose(o);n=0
                if ((lo<=Q.max(0))&(hi>=Q.min(0))).all():
                    b=BVHTree.FromPolygons(Q.tolist(),topology[o.name],all_triangles=True);n=len(t.overlap(b))
                rows[act.name][o.name].append(n)
        motion[act.name]=len(rows[act.name][others[0].name])
    return rows,topology,rest,motion
def audit(source,candidate,out):
    old,a,P,m=snapshot(source);new,b,Q,n=snapshot(candidate);assert a==b and m==n
    assert all(np.array_equal(P[k],Q[k]) for k in P if k!=SECTION)
    dp=np.linalg.norm(P[SECTION]-Q[SECTION],axis=1)
    def area(x):
        t=x[np.array(a[SECTION])];return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
    A=area(P[SECTION]);B=area(Q[SECTION])
    assert np.all(B>1e-10) and np.min(B/A)>.1
    summary={};introduced=[];relief=[]
    for clip in old:
        summary[clip]={}
        for section in old[clip]:
            x=np.array(old[clip][section]);y=np.array(new[clip][section]);ix=np.flatnonzero((x==0)&(y>0));rx=np.flatnonzero((x>0)&(y==0))
            if len(ix): introduced.append([clip,section,ix.tolist()])
            if len(rx): relief.append([clip,section,rx.tolist()])
            if x.any() or y.any():summary[clip][section]={'before':np.flatnonzero(x).tolist(),'after':np.flatnonzero(y).tolist(),'before_triangle_pairs_max':int(x.max()),'after_triangle_pairs_max':int(y.max()),'delta_pair_total':int(y.sum()-x.sum())}
    result={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'poses':m,'other_sections':len(P)-1,'tested_pairs_times_pose':sum(m.values())*(len(P)-1),'changed_vertex_count':int(np.sum(dp>1e-6)),'peak_displacement_mm':float(dp.max()*1000),'min_triangle_area_ratio':float(np.min(B/A)),'contacts':summary,'newly_intersecting_pair_poses':introduced,'relieved_pair_poses':relief}
    out.write_text(json.dumps(result,indent=2)+'\n');print('CONTACTS',json.dumps(result),flush=True)
if __name__=='__main__':
    audit(*map(Path,sys.argv[sys.argv.index('--')+1:]))
