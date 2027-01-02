"""Numerical cross-check of captured Godot poses using Blender triangle BVHs."""
import json,sys,collections
from pathlib import Path
import numpy as np

def worldskin(m, ids, tf):
    bins=np.array(m['binds'],dtype=np.float32).reshape(-1,3,4)
    joint=np.array([ids.get(i,-1) for i in m['bones']])
    verts,faces=[],[]; offset=0
    for s in m['surfaces']:
        v=np.array(s['vertices'],dtype=np.float32).reshape(-1,3)
        idx=np.array(s['index'],dtype=np.int32).reshape(-1,3)
        assert idx.min()>=0 and idx.max()<len(v)
        w=np.array(s['weight'],dtype=np.float32).reshape(len(v),-1)
        j=np.array(s['joint'],dtype=np.int32).reshape(w.shape)
        assert (joint[j[w>0]]>=0).all() and np.abs(w.sum(1)-1).max()<.001
        out=np.zeros((len(tf),len(v),3),dtype=np.float32)
        for k in np.unique(j[w>0]):
            rows,cols=np.nonzero((j==k)&(w>0))
            b=bins[k]
            pos=(v[rows]@b[:,:3].T)+b[:,3]
            poses=tf[:,joint[k]]
            out[:,rows]+=(poses[:,:,:3]@pos.T+poses[:,:,3:]).transpose(0,2,1)*w[rows,cols,None]
        verts.append(out)
        faces.extend((idx+offset).tolist())
        offset+=len(v)
    output=np.concatenate(verts,axis=1)
    assert np.isfinite(output).all()
    return output,faces

def tree(v,f):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
def audit(path):
    d=json.loads(path.read_text())
    samples=d['samples']
    ids={b['index']:i for i,b in enumerate(d['bones'])}
    tf=np.fromfile(path.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
    parts=d['parts']; clipframes=collections.Counter(); flags=collections.Counter()
    seen=set()
    for c,i,f,_,_ in samples:
        assert (c,i) not in seen and clipframes[c]==i
        seen.add((c,i));clipframes[c]+=1;flags[f]+=1
    assert len(clipframes)==6 and clipframes['crossfade']==360 and set(flags)==({0} if d['scenario']=='still' else {0,2,6})
    hair,hf=worldskin(d['meshes'][parts[0]],ids,tf)
    movement=np.max(np.linalg.norm(hair[::2]-hair[1::2],axis=2),axis=1)*1000
    trees=[tree(v,hf) for v in hair]
    report={}
    for name in parts[1:]:
        obstacle,of=worldskin(d['meshes'][name],ids,tf)
        assert np.array_equal(obstacle[::2],obstacle[1::2]), name
        base=live=new=worse=0;worst=0;bad=[]
        potential=(obstacle[::2].max(1)>=hair[::2].min(1)-.05).all(1)&(obstacle[::2].min(1)<=hair[::2].max(1)+.05).all(1)
        assert movement.max()<50
        for i in np.flatnonzero(potential):
            other=tree(obstacle[i*2],of)
            a=set(trees[2*i].overlap(other)); b=set(trees[2*i+1].overlap(other))
            base+=bool(a);live+=bool(b);new+=bool(b and not a);worse+=bool(b-a)
            if b-a and len(b-a)>worst:
                worst=len(b-a)
                bad=[samples[i][:3],list(next(iter(b-a)))]
        report[name]={'authored':base,'candidate':live,'introduced':new,'changed_triangle_pairs':worse,'worst_example':bad}
    result=dict(scenario=d['scenario'],sha256=d['sha'],hz=d['hz'],profile=d['profile'],poses=len(samples),clip_frames=clipframes,
        flags=flags,backoffs=sum(r[3] for r in samples),unsafe_base=sum(r[4] for r in samples),
        peak_mm=round(float(movement.max()),3),moving_over_0_1mm=int((movement>.1).sum()),
        hair=parts[0],pairs=report)
    print(path.stem, json.dumps(result),flush=True)
    return result
def main():
    src,dst=map(Path,sys.argv[sys.argv.index('--')+1:][:2])
    results={}
    for file in sorted(src.glob('*.json')):
        results[file.stem]=audit(file)
    if not results or len({v['scenario'] for v in results.values()})!=1: raise ValueError('Missing or mixed scenarios')
    scenario=next(iter(results.values()))['scenario']
    expected={'still':{'112'}, 'unguarded':{'111','112'}}.get(scenario,{'111','112','131','132','141','142'})
    if set(results)!=expected or any(v['poses']!=809 for v in results.values()):
        raise ValueError('Incomplete roster or frame count')
    dst.write_text(json.dumps(results,indent=2)+'\n')
    if next(iter(results.values()))['scenario']=='unguarded':
        if results['112']['pairs']['Woven Y']['introduced']<=0: raise ValueError('Negative control failed to reproduce defect')
    else:
        for code,r in results.items():
            if r['unsafe_base'] or any(p['candidate'] for p in r['pairs'].values()): raise ValueError(f'{code}: unsafe pose')
            if r['scenario']!='still' and r['moving_over_0_1mm']==0: raise ValueError(f'{code}: no response')

if __name__=="__main__": main()
