"""Blender BVH audit of V106's three independently rigged tail feathers and
crest against every other named section at 809 matched authored/live poses."""
from pathlib import Path
import collections,itertools,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def main():
    source,target=map(Path,sys.argv[sys.argv.index('--')+1:])
    d=json.loads(source.read_text()); samples=d['samples']
    ids={b['index']:i for i,b in enumerate(d['bones'])}
    transforms=np.fromfile(source.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
    parts=d['parts']; moving=parts[:d['moving_count']]
    frames=collections.Counter(); flags=collections.Counter()
    for clip,index,flag,_,_ in samples:
        assert frames[clip]==index; frames[clip]+=1; flags[flag]+=1
    assert len(frames)==6 and frames['crossfade']==360 and sum(frames.values())==809
    assert set(flags)==({0} if d['scenario']=='still' else {0,2,6})
    geometry={p:worldskin(d['meshes'][p],ids,transforms) for p in parts}
    pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    assert len(parts)==40 and len(moving)==4 and len(pairs)==150
    records={a+' / '+b:{'authored':0,'candidate':0,'introduced':0,'changed_triangle_pairs':0,'introduced_samples':[]} for a,b in pairs}
    movement={}; bounds={p:(v.min(1),v.max(1)) for p,(v,_) in geometry.items()}
    for name,(xyz,_) in geometry.items():
        delta=np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max(1)*1000
        if name in moving:
            movement[name]={'peak_mm':float(delta.max()),'over_0_1mm':int((delta>.1).sum()),'phase_peak_mm':{str(f):float(delta[np.array([r[2]==f for r in samples])].max()) for f in flags}}
        else: assert np.array_equal(xyz[::2],xyz[1::2]),name
    for sample_index in range(len(samples)):
        trees={}
        for a,b in pairs:
            record=records[a+' / '+b]; results=[]
            for pose_index in (sample_index*2,sample_index*2+1):
                if (bounds[a][1][pose_index]<bounds[b][0][pose_index]).any() or (bounds[b][1][pose_index]<bounds[a][0][pose_index]).any():
                    results.append(set()); continue
                for part in (a,b):
                    if (part,pose_index) not in trees: trees[part,pose_index]=tree(geometry[part][0][pose_index],geometry[part][1])
                results.append(set(trees[a,pose_index].overlap(trees[b,pose_index])))
            authored,candidate=results
            record['authored']+=bool(authored); record['candidate']+=bool(candidate)
            record['introduced']+=bool(candidate and not authored); record['changed_triangle_pairs']+=bool(candidate-authored)
            if candidate and not authored and len(record['introduced_samples'])<12:
                record['introduced_samples'].append({'sample':samples[sample_index][:3],'triangle_pairs':[list(p) for p in sorted(candidate)]})
        if sample_index%100==0: print('Audited',sample_index,flush=True)
    report={'id':'V106','scenario':d['scenario'],'sha256':d['sha'],'hz':d['hz'],'profile':d['profile'],'poses':len(samples),'clip_frames':frames,'flags':flags,
        'backoffs':sum(r[3] for r in samples),'unsafe_base':sum(r[4] for r in samples),'moving_sections':movement,'pairs':records,'local_guard':d.get('patch',{}),'section_pairs':len(pairs),'pair_pose_count':len(pairs)*len(samples)}
    target.write_text(json.dumps(report,indent=2)+'\n')
    introduced=sum(r['introduced'] for r in records.values())
    print('V106',d['scenario'],'introduced',introduced,'movement',movement,flush=True)
    if not d['scenario'].startswith('unguarded'):
        assert report['unsafe_base']==0 and introduced==0
        if d['scenario']!='still': assert all(v['over_0_1mm']>0 for v in movement.values())

if __name__=='__main__': main()
