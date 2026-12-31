"""Find new contacts in Godot calibration traces. Blender runs the mesh BVH.
This diagnostic does not use or approve any production garment guards.
"""
import json,sys,itertools,collections
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def audit(src,dst):
 d=json.loads(src.read_text());samples=d['samples']
 assert len(samples)==len({tuple(s) for s in samples})==100
 counts=collections.Counter(tuple((s[0],s[2])) for s in samples)
 assert len(counts)==10 and set(counts.values())=={10}
 assert set(r[3] for r in samples)=={0,2,6}
 ids={b['index']:i for i,b in enumerate(d['bones'])}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
 geo={p:worldskin(m,ids,tf) for p,m in d['meshes'].items()}
 moving={};others=[]
 for p,(x, _) in geo.items():
  travel=np.linalg.norm(x[::2]-x[1::2],axis=2).max(1)*1000
  if travel.max()>=.01:
   moving[p]=round(float(travel.max()),4)
  else:others.append(p)
 pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,others))
 bounds={p:(v.min(1),v.max(1)) for p,(v,_) in geo.items()}
 tests=collections.defaultdict(list)
 for a,b in pairs:
  lo,hi=bounds[a];lo2,hi2=bounds[b]
  for i in np.flatnonzero(((lo<=hi2)&(lo2<=hi)).all(axis=1)):tests[int(i)].append((a,b))
 hits=collections.defaultdict(lambda:[set(),set()])
 for i,pairlist in tests.items():
  trees={}
  for a,b in pairlist:
   for p in (a,b):
    if p not in trees:trees[p]=tree(geo[p][0][i],geo[p][1])
   if trees[a].overlap(trees[b]):hits[(a,b)][i%2].add(i//2)
 records=[]
 for (a,b),(first,second) in sorted(hits.items()):
  new=sorted(second-first)
  if new:
   records.append(dict(parts=[a,b],authored=len(first),driven=len(second),introduced=len(new),first=samples[new[0]],
    dry=sum(samples[i][3]==0 for i in new),wet=sum(samples[i][3]==2 for i in new),frozen=sum(samples[i][3]==6 for i in new)))
 row=dict(id=d['id'],sha256=d['sha'],chain=d['chain'],samples=len(samples),shape_keys_excluded=d['shape_keys'],
  parts=len(geo),peak_mm=moving,paired_checks=len(samples)*len(pairs),
  authored=sum(len(a) for a,b in hits.values()),driven=sum(len(b) for a,b in hits.values()),
  removed=sum(len(a-b) for a,b in hits.values()),introduced=sum(len(b-a) for a,b in hits.values()),findings=records)
 assert row['driven']==row['authored']-row['removed']+row['introduced']
 assert sum(r['introduced'] for r in records)==row['introduced']
 dst.write_text(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')
 print(row['id'],len(moving),row['paired_checks'],row['introduced'],flush=True)

if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];src,dst=map(Path,args[:2]);dst.mkdir(exist_ok=True,parents=True)
 ids=args[2:] or sorted(p.stem for p in src.glob('*.json'))
 for k in ids:audit(src/(k+'.json'),dst/(k+'.json'))
