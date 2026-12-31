"""Reproduce the close calibration study without touching the source assets."""
from pathlib import Path
import argparse,concurrent.futures,subprocess,sys,json,os

HERE=Path(__file__).resolve().parent
def run():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('out',type=Path,help='Fresh directory for intermediate geometry and reports')
 ap.add_argument('--root',type=Path,default=HERE.parents[1])
 ap.add_argument('--godot',default='godot')
 ap.add_argument('--blender',default='blender')
 ap.add_argument('--jobs',type=int,default=2)
 a=ap.parse_args()
 if not 1<=a.jobs<=12:ap.error('Use 1 to 12 concurrent processes')
 w=a.out.resolve();root=a.root.resolve()
 w.mkdir(parents=True,exist_ok=False)
 os.environ['OPENBLAS_NUM_THREADS']='1'
 os.environ['OMP_NUM_THREADS']='1'
 for folder in ('data','audit','fit','ga','eb','gb','ga-raw','eb-raw','gb-raw','ec','gc','ec-raw','gc-raw','guard-tests'):
  (w/folder).mkdir()
 roster=json.loads((root/'response/live/calibration-roster.json').read_text())
 all_ids=sorted(t['id'] for t in roster['exports'])
 if len(set(all_ids))!=213 or not __debug__:raise ValueError('Need the full roster with assertions enabled')
 def godot(name,*args):
  return [a.godot,'--headless','--script',HERE/name,'--',*args]
 def blender(name,*args):
  return [a.blender,'-b','-t','1','--python-exit-code','1','-P',HERE/name,'--',*args]
 def parallel(items,job):
  with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
   list(ex.map(job,[items[i:i+5] for i in range(0,len(items),5)]))
 def trial(ids,raw,log,mode,fit):
  def batch(group):
   with (w/(log+'-'+group[0]+'.log')).open('w') as stream:
    cmds=[godot('capture_chain_contacts.gd',root,w/raw,mode,fit,*group)]
    if 'V108' in group:cmds.append(blender('split_v108_capture.py',root,w/raw/'V108.json'))
    cmds.append(blender('audit_chain_contacts.py',w/raw,w/log,*group))
    for cmd in cmds:
     subprocess.run(cmd,check=True,stdout=stream,stderr=subprocess.STDOUT)
  parallel(ids,batch)
  assert sorted(p.stem for p in (w/log).glob('*.json'))==ids
  print(log,len(ids),'actors',flush=True)
 trial(all_ids,'data','audit','fit','-')
 affected=[k for k in all_ids if json.loads((w/'audit'/(k+'.json')).read_text())['introduced']]
 if not affected:raise RuntimeError('No failed calibration pairs to fit. Inspect the capture.')
 subprocess.run(blender('fit_contact_patch.py',w/'data',w/'audit',w/'fit',*affected),check=True)
 def fixture(group):
  with (w/'guard-tests'/(group[0]+'.log')).open('w') as stream:
   subprocess.run(godot('test_contact_patch.gd',root/'rigged',w/'fit',*group),check=True,stdout=stream,stderr=subprocess.STDOUT)
 parallel(affected,fixture)
 trial(affected,'ga-raw','ga','fit',w/'fit')
 trial(affected,'eb-raw','eb','challenge','-')
 trial(affected,'gb-raw','gb','challenge',w/'fit')
 trial(affected,'ec-raw','ec','crosswind','-')
 trial(affected,'gc-raw','gc','crosswind',w/'fit')
 subprocess.run([sys.executable,HERE/'chain_report.py',w,root],check=True)
if __name__=='__main__':run()
