"""Audit actual imported CPU-skinned 911 foliage/plait/cloak/pack/tabard geometry in Blender BVH from a
Godot 60 Hz capture. Compare authored and layer-driven poses at identical time.
No claims about continuous collision, simulated cloth or rendered performance."""
from pathlib import Path
import json,sys,itertools,collections
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def main():
 src,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);d=json.loads(src.read_text());samples=d['samples'];ids={b['index']:i for i,b in enumerate(d['bones'])}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
 parts=d['parts'];moving=parts[:11]
 assert d['id']=='911' and len(parts)==36 and d['sha']=='e535b38eea05e588363b1550aed72967aa68a1854b129414cadcef0161571f42'
 counts=collections.Counter();flags=collections.Counter()
 for clip,i,f,_,_ in samples:
  assert counts[clip]==i;counts[clip]+=1;flags[f]+=1
 assert len(counts)==6 and counts['crossfade']==360 and set(flags)==({0} if d['scenario']=='still' else {0,2,6})
 geo={p:worldskin(d['meshes'][p],ids,tf) for p in parts}
 pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[11:]))
 records={a+' / '+b:{'authored':0,'candidate':0,'introduced':0,'changed_triangle_pairs':0,'peaks':[],'introduced_samples':[]} for a,b in pairs}
 movement={}
 bounds={p:(v.min(1),v.max(1)) for p,(v,_) in geo.items()}
 for name,(xyz,fs) in geo.items():
  delta=np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max(1)*1000
  if name in moving:movement[name]={'peak_mm':float(delta.max()),'over_0_1mm':int((delta>.1).sum()),'phase_peak_mm':{str(f):float(delta[np.array([r[2]==f for r in samples])].max()) for f in flags}}
  else:assert np.array_equal(xyz[::2],xyz[1::2]),name
 for idx in range(len(samples)):
  trees={}
  for a,b in pairs:
   rec=records[a+' / '+b];x,y=geo[a][0],geo[b][0];results=[]
   for i in (idx*2,idx*2+1):
    if (bounds[a][1][i]<bounds[b][0][i]).any() or (bounds[b][1][i]<bounds[a][0][i]).any():results.append(set());continue
    for p in (a,b):
     if (p,i) not in trees:trees[p,i]=tree(geo[p][0][i],geo[p][1])
    results.append(set(trees[a,i].overlap(trees[b,i])))
   first,second=results
   rec['authored']+=bool(first);rec['candidate']+=bool(second);rec['introduced']+=bool(second and not first);rec['changed_triangle_pairs']+=bool(second-first)
   if second and not first:rec['introduced_samples'].append({'sample':samples[idx][:3],'triangle_pairs':[list(p) for p in sorted(second)]})
   if second and len(rec['peaks'])<4:rec['peaks'].append({'sample':samples[idx][:3],'triangle_pair_count':len(second)})
  if idx%100==0:print('Audited',idx,flush=True)
 report={'id':'911','scenario':d['scenario'],'sha256':d['sha'],'hz':d['hz'],'profile':d['profile'],'poses':len(samples),'clip_frames':counts,'flags':flags,
         'backoffs':sum(r[3] for r in samples),'unsafe_base':sum(r[4] for r in samples),'moving_sections':movement,'pairs':records,'local_patch':d.get('patch',{}),'pair_pose_count':len(pairs)*len(samples)}
 dst.write_text(json.dumps(report,indent=2)+'\n')
 print('LIVE',d['scenario'],{k:v for k,v in records.items() if v['authored'] or v['candidate']},movement,flush=True)
 if d['scenario'] not in ('unguarded','point-only'):
  assert not report['unsafe_base'] and not any(r['introduced'] for r in records.values())
  if d['scenario']!='still':assert all(v['over_0_1mm']>0 for v in movement.values())
if __name__=='__main__':main()
