"""Refine the failed 623 feather guard on the second trace, reserving crosswind for comparison."""
from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree
from fit_contact_patch import terms
w=Path(sys.argv[sys.argv.index('--')+1])
base=json.loads((w/'fit/623.json').read_text())
a,b='Left flight 4','Left flight 3'
assert base['sections']==[[a,b,1]]
seen=set()
for folder in ['eb-raw','gb-raw']:
 path=w/folder/'623.json';d=json.loads(path.read_text())
 assert d['sha']==base['sha256'] and d['id']=='623' and d['challenge']
 ids={v['index']:i for i,v in enumerate(d['bones'])};names={v['index']:v['name'] for v in d['bones']}
 tf=np.fromfile(path.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
 A,fa=worldskin(d['meshes'][a],ids,tf);B,fb=worldskin(d['meshes'][b],ids,tf)
 assert len(fa)==len(fb)==112
 for i in range(0,len(tf),2):
  if not tree(A[i],fa).overlap(tree(B[i],fb)):
   seen.update(tree(A[i+1],fa).overlap(tree(B[i+1],fb)))
def point(part,i):
 p=terms(d['meshes'][part],i,names)
 if p not in base['points']:base['points'].append(p)
 return base['points'].index(p)
for j,k in sorted(seen):
 pair=[point(a,v) for v in fa[j]]+[point(b,v) for v in fb[k]]
 if pair not in base['pairs']:base['pairs'].append(pair)
base['sections'][0][2]=len(base['pairs'])
assert len(base['pairs'])>1
print(len(seen),len(base['pairs']),len(base['points']))
(w/'feathers').mkdir(exist_ok=True)
(w/'feathers/623.json').write_text(json.dumps(base,separators=(',',':'))+'\n')
