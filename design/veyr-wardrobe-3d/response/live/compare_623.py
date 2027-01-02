"""Recheck the expanded 623 feather patch without changing the paired-trial baseline."""
from pathlib import Path
import argparse,subprocess,sys,os,json,hashlib
H=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('trial',type=Path)
ap.add_argument('--root',type=Path,default=H.parents[1])
ap.add_argument('--blender',default='blender')
ap.add_argument('--godot',default='godot')
args=ap.parse_args()
w=args.trial.resolve()
def blender(name,*params):
 subprocess.run([args.blender,'-b','-t','1','--python-exit-code','1','-P',H/name,'--',*params],check=True)
os.environ['OPENBLAS_NUM_THREADS']='1'
blender('fit_623_feathers.py',w)
fit=w/'feathers';report={'patch_sha256':hashlib.sha256((fit/'623.json').read_bytes()).hexdigest(),'results':{}}
for mode in ('fit','challenge','crosswind'):
 subprocess.run([args.godot,'--headless','--script',H/'capture_chain_contacts.gd','--',args.root.resolve(),fit/mode,mode,fit,'623'],check=True)
 log=fit/(mode+'-results')
 blender('audit_chain_contacts.py',fit/mode,log,'623')
 r=json.loads((log/'623.json').read_text())
 assert r['id']=='623' and r['samples']==100 and r['paired_checks']==4300 and r['peak_mm']
 report['results'][mode]=r
(fit/'comparison.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
