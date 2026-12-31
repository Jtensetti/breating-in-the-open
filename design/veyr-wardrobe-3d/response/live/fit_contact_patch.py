"""Fit skin-space contact triangles to the failed named pairs in a chain audit.
Only the calibration take is used for fitting. The alternate take stays unseen.
"""
import json,sys,collections
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def terms(mesh,idx,names):
 for s in mesh['surfaces']:
  count=len(s['vertices'])//3
  if idx>=count:
   idx-=count
   continue
  stride=len(s['weight'])//count
  v=np.asarray(s['vertices'][idx*3:idx*3+3])
  row=[]
  for j in range(idx*stride,(idx+1)*stride):
   k=s['joint'][j];w=s['weight'][j]
   if w>0:
    b=np.asarray(mesh['binds'][k]).reshape(3,4)
    row.append([names[mesh['bones'][k]],w,*np.round(b[:,:3]@v+b[:,3],9).tolist()])
  assert row and abs(sum(a[1] for a in row)-1)<.001
  return row
 raise IndexError(idx)

def fit(folder,logs,dst,k):
 rec=json.loads((logs/(k+'.json')).read_text())
 if not rec['introduced']:return
 p=folder/(k+'.json');d=json.loads(p.read_text())
 assert d['sha']==rec['sha256'] and k==rec['id'] and d['id']==k
 ids={b['index']:i for i,b in enumerate(d['bones'])};names={b['index']:b['name'] for b in d['bones']}
 tf=np.fromfile(p.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
 subset={a for f in rec['findings'] for a in f['parts']}
 geo={n:worldskin(d['meshes'][n],ids,tf) for n in subset}
 points=[];index={};pairs=[];sections=[]
 def line(part,i):
  key=(part,i)
  if key not in index:
   index[key]=len(points);points.append(terms(d['meshes'][part],i,names))
  return index[key]
 for finding in rec['findings']:
  a,b=finding['parts'];A,fa=geo[a];B,fb=geo[b]
  hits=collections.defaultdict(set);samples=set()
  for i in range(len(d['samples'])):
   j=2*i+1
   if (A[j].max(0)<B[j].min(0)).any() or (B[j].max(0)<A[j].min(0)).any():continue
   cand=tree(A[j],fa).overlap(tree(B[j],fb))
   if cand and not tree(A[j-1],fa).overlap(tree(B[j-1],fb)):
    samples.add(i)
    for pair in cand:hits[pair].add(i)
  assert len(samples)==finding['introduced'],(k,a,b,len(samples),finding['introduced'])
  used=0
  # Cover every failing pose with an intersecting triangle pair. Keep the
  # subset small enough for repeated runtime skinning and separation tests.
  while samples:
   t=min(hits,key=lambda p:(-len(hits[p]&samples),p))
   assert hits[t]&samples
   samples-=hits[t]
   pairs.append([line(a,m) for m in fa[t[0]]]+[line(b,m) for m in fb[t[1]]]);used+=1
  sections.append([a,b,used])
 assert pairs and points
 doc=dict(id=k,sha256=d['sha'],chain=d['chain'],pairs=pairs,points=points,sections=sections)
 (dst/(k+'.json')).write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
 print(k,len(points),len(pairs),flush=True)

if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];folder,logs,dst=map(Path,args[:3]);dst.mkdir(exist_ok=True,parents=True)
 for k in args[3:] or sorted(p.stem for p in logs.glob('*.json')):fit(folder,logs,dst,k)
