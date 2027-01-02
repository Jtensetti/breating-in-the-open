"""Full named-section Blender BVH audit of exact Godot V108 paired poses.

The live-moving central storm-flap section is tested against every other named
section at every authored/live sample. This is discrete 60 Hz evidence, not
continuous collision or hardware-render evidence.
"""
from pathlib import Path
import collections,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree
EXPECTED={"action_v108_reach":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
def main():
 src,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);d=json.loads(src.read_text());samples=d['samples'];ids={b['index']:i for i,b in enumerate(d['bones'])}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4);parts=d['parts'];moving=parts[:d['moving_count']]
 counts=collections.Counter();flags=collections.Counter()
 for clip,frame,flag,_,_ in samples:assert counts[clip]==frame;counts[clip]+=1;flags[flag]+=1
 assert dict(counts)==EXPECTED and len(samples)==809 and moving==['cape'];assert set(flags)==({0} if d['scenario']=='still' else {0,2,6})
 geo={p:worldskin(d['meshes'][p],ids,tf) for p in parts};bounds={p:(v.min(1),v.max(1)) for p,(v,_) in geo.items()}
 records={"cape / "+b:{'authored':0,'candidate':0,'introduced':0,'changed_triangle_pairs':0,'examples':[]} for b in parts[1:]};movement={}
 for name,(xyz,_) in geo.items():
  delta=np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max(1)*1000
  if name=='cape':movement[name]={'peak_mm':float(delta.max()),'over_0_1mm':int((delta>.1).sum()),'over_1mm':int((delta>1).sum()),'phase_peak_mm':{str(f):float(delta[np.asarray([r[2]==f for r in samples])].max()) for f in flags}}
  else:assert np.array_equal(xyz[::2],xyz[1::2]),name
 for frame in range(len(samples)):
  for b in parts[1:]:
   rec=records['cape / '+b];results=[]
   for pose in (frame*2,frame*2+1):
    if (bounds['cape'][1][pose]<bounds[b][0][pose]).any() or (bounds[b][1][pose]<bounds['cape'][0][pose]).any():results.append(set());continue
    results.append(set(tree(geo['cape'][0][pose],geo['cape'][1]).overlap(tree(geo[b][0][pose],geo[b][1]))))
   authored,candidate=results;new=candidate-authored
   rec['authored']+=bool(authored);rec['candidate']+=bool(candidate);rec['introduced']+=bool(candidate and not authored);rec['changed_triangle_pairs']+=bool(new)
   if new and len(rec['examples'])<5:rec['examples'].append({'sample':samples[frame][:3],'triangle_pairs':[list(x) for x in sorted(new)[:12]]})
  if frame%100==0:print('Audited',frame,flush=True)
 report={'id':'V108','scenario':d['scenario'],'source_head':d['source_head'],'sha256':d['sha'],'hz':d['hz'],'poses':len(samples),'clip_frames':counts,'flags':flags,'backoffs':sum(r[3] for r in samples),'unsafe_base':sum(r[4] for r in samples),'moving_sections':movement,'pairs':records,'moving_named_sections':1,'all_named_sections':len(parts),'section_pairs':len(records),'pair_pose_count':len(records)*len(samples),'scope':'Discrete Blender BVH of the live-moving central storm flap against all 43 other named source sections at each authored/live pair.'}
 dst.write_text(json.dumps(report,indent=2)+'\n');introduced=sum(r['introduced'] for r in records.values());changed=sum(r['changed_triangle_pairs'] for r in records.values())
 print(json.dumps({'scenario':d['scenario'],'poses':len(samples),'pairs':len(records),'pair_pose_count':report['pair_pose_count'],'introduced_pose_pairs':introduced,'changed_triangle_pose_pairs':changed,'backoffs':report['backoffs'],'unsafe_base':report['unsafe_base'],'peak_mm':movement['cape']['peak_mm']},indent=2),flush=True)
 if d['scenario']!='unguarded':
  assert report['unsafe_base']==0 and introduced==0
  if d['scenario']!='still':assert movement['cape']['over_0_1mm']>0
if __name__=='__main__':main()
