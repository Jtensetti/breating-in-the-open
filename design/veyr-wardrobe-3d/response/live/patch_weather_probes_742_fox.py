"""Add observed candidate contact triangles and one-ring neighbours
to the measured point guards. The report comes from the identical imported rig.
"""
from pathlib import Path
import sys,json
import numpy as np
from fit_weather_probes_742_fox import weighted_point
from audit_hair_stress import worldskin
def main():
 capture,audit,probes=map(Path,sys.argv[1:]);d=json.loads(capture.read_text());r=json.loads(audit.read_text());doc=json.loads(probes.read_text())
 assert d['sha']==r['sha256']==doc['sha']
 ids={b['index']:i for i,b in enumerate(d['bones'])};names={b['index']:b['name'] for b in d['bones']}
 tf=np.fromfile(capture.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[:1]
 patches=doc.setdefault('patches',[])
 label='reverse' if 'reverse' in audit.stem else 'gust'
 assert d['id']==r['id']==doc['id']=='742' and d['scenario']=='unguarded' and r['scenario']=='point-only'
 assert all(p['source_trace']!=label for p in patches), 'Trace already applied'
 for key,record in r['pairs'].items():
  if not record['introduced']:continue
  a,b=key.split(' / ');pairs=[pair for s in record['introduced_samples'] for pair in s['triangle_pairs']]
  patch={'a':a,'b':b,'triangles_a':[],'triangles_b':[],'reason':f"{record['introduced']} newly intersecting pair poses"}
  for axis,name,arr in [(0,a,'triangles_a'),(1,b,'triangles_b')]:
   indices=sorted({p[axis] for p in pairs});xyz,faces=worldskin(d['meshes'][name],ids,tf);faces=np.array(faces)
   rounded=np.round(xyz[0,faces]*20000).astype(int);seeds={tuple(v) for i in indices for v in rounded[i]}
   chosen=sorted(set(indices)|{i for i,t in enumerate(rounded) if sum(tuple(v) in seeds for v in t)>=2})
   for i in chosen:patch[arr].append({'index':i,'vertices':[weighted_point(d['meshes'][name],int(k),names) for k in faces[i]]})
   print(name,len(indices),len(chosen),chosen)
  patch['source_trace']=label
  patches.append(patch)
 doc['patches']=patches;probes.write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main()
