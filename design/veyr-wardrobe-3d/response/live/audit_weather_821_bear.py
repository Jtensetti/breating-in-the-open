"""Memory-bounded BVH audit of actual 821 Godot CPU-skinned captures.

Moving meshes remain resident; each authored-only mesh is skinned and audited
one at a time. This keeps all 809 poses of the unusually detailed close rig.
The audit is discrete sampling, not continuous collision proof.
"""
from pathlib import Path
import json,sys,itertools,collections,gc
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

SHA='f70f2488b7323f4542d1169ccd0cbad4f271402a219b6919580a96d90e7268ac'

def audit_pair(a,b,ga,gb,samples):
    rec={'authored':0,'candidate':0,'introduced':0,'changed_triangle_pairs':0,'peaks':[],'introduced_samples':[]}
    ax,af=ga; bx,bf=gb
    amin,amax=ax.min(1),ax.max(1); bmin,bmax=bx.min(1),bx.max(1)
    for idx in range(len(samples)):
        results=[]
        for i in (idx*2,idx*2+1):
            if (amax[i]<bmin[i]).any() or (bmax[i]<amin[i]).any():
                results.append(set()); continue
            results.append(set(tree(ax[i],af).overlap(tree(bx[i],bf))))
        first,second=results
        rec['authored']+=bool(first); rec['candidate']+=bool(second)
        rec['introduced']+=bool(second and not first)
        rec['changed_triangle_pairs']+=bool(second-first)
        if second and not first:
            rec['introduced_samples'].append({'sample':samples[idx][:3],'triangle_pairs':[list(p) for p in sorted(second)]})
        if second and len(rec['peaks'])<4:
            rec['peaks'].append({'sample':samples[idx][:3],'triangle_pair_count':len(second)})
    return rec

def main():
    args=sys.argv[sys.argv.index('--')+1:]
    src,dst=map(Path,args[:2])
    d=json.loads(src.read_text()); samples=d['samples']; ids={b['index']:i for i,b in enumerate(d['bones'])}
    tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
    parts=d['parts']; moving=parts[:11]; other=parts[11:]
    assert d['id']=='821' and len(parts)==34 and d['sha']==SHA
    counts=collections.Counter(); flags=collections.Counter()
    for clip,i,f,_,_ in samples:
        assert counts[clip]==i; counts[clip]+=1; flags[f]+=1
    assert len(counts)==6 and counts['crossfade']==360 and set(flags)==({0} if d['scenario']=='still' else {0,2,6})
    movement={}
    records={}
    pair_total=sum(len(moving)-i-1+len(other) for i in range(len(moving)))
    pair_done=0
    # Keep only one moving mesh and one comparison mesh resident.  The 821
    # torso has much denser source detail than earlier trials.
    moving_indices=[int(args[2])] if len(args)>2 else list(range(len(moving)))
    for ai in moving_indices:
        a=moving[ai]
        ga=worldskin(d['meshes'][a],ids,tf)
        delta=np.linalg.norm(ga[0][::2]-ga[0][1::2],axis=2).max(1)*1000
        movement[a]={'peak_mm':float(delta.max()),'over_0_1mm':int((delta>.1).sum()),
            'phase_peak_mm':{str(f):float(delta[np.array([r[2]==f for r in samples])].max()) for f in flags}}
        for b in moving[ai+1:]+other:
            gb=worldskin(d['meshes'][b],ids,tf)
            if b in other: assert np.array_equal(gb[0][::2],gb[0][1::2]),b
            records[a+' / '+b]=audit_pair(a,b,ga,gb,samples)
            del gb; gc.collect(); pair_done+=1
            print('Audited pair',pair_done,'/',pair_total,a,'/',b,flush=True)
        del ga; gc.collect()
    report={'id':'821','scenario':d['scenario'],'sha256':d['sha'],'hz':d['hz'],'profile':d['profile'],
        'poses':len(samples),'clip_frames':counts,'flags':flags,'backoffs':sum(r[3] for r in samples),
        'unsafe_base':sum(r[4] for r in samples),'moving_sections':movement,'pairs':records,
        'local_patch':d.get('patch',{}),'pair_pose_count':len(records)*len(samples),
        'partial_moving_indices':moving_indices}
    dst.write_text(json.dumps(report,indent=2)+'\n')
    introduced={k:v['introduced'] for k,v in records.items() if v['introduced']}
    print('LIVE',d['scenario'],'pairs',len(records),'introduced',introduced,'movement',movement,flush=True)
    if d['scenario'] not in ('unguarded','point-only'):
        assert not report['unsafe_base'] and not introduced
        if d['scenario']!='still':assert all(v['over_0_1mm']>0 for v in movement.values())
if __name__=='__main__':main()
