"""Audit the insert trial against the actual imported source and Godot transforms.

The candidate is imported independently by Godot in the review-only capture.
Use the exact original/candidate mesh arrays from those imports. Verify the
candidate's five clip and crossfade matrices before replaying the separately
captured signed-wind poses into unchanged bone weights. Blender triangle BVHs
count every insert mesh pair against all other mesh sections.
"""
import json,sys,collections,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'response/live'))
from audit_hair_stress import worldskin,tree

def load(p):
    d=json.loads(p.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])}
    tf=np.fromfile(p.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
    return d,ids,tf
def audit(root,out):
    orig,ids,still=load(root/'final-still/421.json')
    cand,cids,ctf=load(root/'candidate-capture/421.json')
    assert orig['sha']=='f4d45bec612c457214586664f6e5eb40a09212b3f90af33e58951e1acc2f9c73'
    assert orig['sha']!=cand['sha'] and orig['bones']==cand['bones'] and orig['parts']==cand['parts']
    assert [r[:2] for r in orig['samples']]==[r[:2] for r in cand['samples']]
    delta=np.abs(still[::2]-ctf[::2]);assert delta.max()<1e-6
    name='Cream saddle breeches'; a=orig['meshes'][name]; b=cand['meshes'][name]
    assert a.keys()==b.keys()
    assert a['binds']==b['binds'] and a['bones']==b['bones']
    changed=0
    for A,B in zip(a['surfaces'],b['surfaces']):
        for k in ('index','joint','weight'):assert A[k]==B[k],k
        changed+=int(np.sum(np.linalg.norm(np.array(A['vertices']).reshape(-1,3)-np.array(B['vertices']).reshape(-1,3),axis=1)>1e-6))
    assert changed==36,changed
    for n in orig['parts']:
        if n!=name:assert orig['meshes'][n]==cand['meshes'][n],n
    result={'source_sha256':orig['sha'],'candidate_sha256':cand['sha'],
        'imported_candidate_changed_vertices':changed,'unchanged_other_meshes':len(orig['parts'])-1,
        'max_authored_matrix_component_difference':float(delta.max()),'motion':{}}
    for scenario in ['still','gust','reverse']:
        d,di,tf=load(root/('final-'+scenario)/'421.json');assert di==ids and d['sha']==orig['sha']
        A,fa=worldskin(a,ids,tf);B,fb=worldskin(b,ids,tf);assert fa==fb
        others={n:worldskin(orig['meshes'][n],ids,tf) for n in orig['parts'] if n!=name}
        rows={}
        for n,(other,of) in others.items():
            r={'old_authored':0,'new_authored':0,'old_live':0,'new_live':0,'introduced_authored':0,'introduced_live':0,'introduced_samples':[]}
            bounds=[(x.min(1),x.max(1)) for x in (A,B,other)]
            possible=np.any([((bounds[x][1]>=bounds[2][0])&(bounds[x][0]<=bounds[2][1])).all(1) for x in (0,1)],axis=0)
            for i in np.flatnonzero(possible):
                t=tree(other[i],of)
                old=tree(A[i],fa).overlap(t);new=tree(B[i],fb).overlap(t)
                suffix='live' if i%2 else 'authored'
                r['old_'+suffix]+=bool(old);r['new_'+suffix]+=bool(new);r['introduced_'+suffix]+=bool(new and not old)
                if new and not old:r['introduced_samples'].append([suffix,d['samples'][i//2][:3]])
            rows[n]=r
        result['motion'][scenario]={'poses':len(d['samples']),'pair_pose_count':len(others)*len(d['samples']),'insert_peak_displacement_mm':float(np.linalg.norm(A-B,axis=2).max()*1000),'pairs':rows}
        print(scenario,{n:r for n,r in rows.items() if r['new_authored'] or r['old_authored'] or r['old_live'] or r['new_live']},flush=True)
    out.write_text(json.dumps(result,indent=2)+'\n')
    assert all(not r['introduced_authored'] and not r['introduced_live'] for m in result['motion'].values() for r in m['pairs'].values())
    assert all(not m['pairs']['Right split coat skirt']['new_authored'] and not m['pairs']['Right split coat skirt']['new_live'] for m in result['motion'].values())
if __name__=='__main__':
    root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);audit(root,out)
