"""Aggregate independent matched mesh audits and retain failures per character."""
import json,re,sys,hashlib
from pathlib import Path
w=Path(sys.argv[1])
root=Path(sys.argv[2])
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(key):return {p.stem:read(p) for p in sorted((w/key).glob('*.json'))}
registry=read(root/'production/quality-status.json')['models']
trace=load('audit')
patch=load('fit')
trial={'fit_unguarded':trace,'fit_guarded':load('ga'),'challenge_unguarded':load('eb'),'challenge_guarded':load('gb'),'crosswind_unguarded':load('ec'),'crosswind_guarded':load('gc')}
assert len(registry)==213 and trace.keys()==registry.keys()
assert set(patch)=={k for k in trace if trace[k]['introduced']}
records={}
for p in sorted((w/'guard-tests').glob('*.log')):
 s=p.read_text()
 assert 'Contact patch fixture passed' in s and 'ERROR' not in s and 'failed' not in s,p
 for k,n,b,c,r in re.findall(r'([VS]?\d{3}) frames=(\d+) blocked=(\d+) checked=(\d+) rejected=(\d+)',s):
  assert k not in records
  records[k]=dict(frames=int(n),blocked=int(b),checked=int(c),rejected=int(r))
assert records.keys()==patch.keys(),records.keys()^patch.keys()
for name,rows in trial.items():
 if rows is not trace:assert rows.keys()==patch.keys(),(name,rows.keys()^patch.keys())
 for k,r in rows.items():
  assert r['sha256']==registry[k]['close']['sha256'] and r['id']==k and r['chain']==trace[k]['chain']
  assert r['samples']==100 and r['peak_mm'] and r['paired_checks']>0,k
  assert r['paired_checks']==trace[k]['paired_checks'] and r['authored']==trace[k]['authored'],(name,k)
for k,x in patch.items():
 assert x['sha256']==trace[k]['sha256'] and x['id']==k and x['chain']==trace[k]['chain']
 records[k]['patch_sha256']=digest(w/'fit'/(k+'.json'))
 records[k]['pairs']=len(x['pairs'])
 for take,mode in [('ec',False),('gc',True)]:
  raw=read(w/(take+'-raw')/(k+'.json'))
  assert raw['sha']==x['sha256'] and raw['chain']==x['chain'] and raw['guarded']==mode
  assert raw['limit_deg'] in [1,1.25,3]
  if mode:
   assert raw['limit_deg']==records[k]['limit_deg']
   records[k]['crosswind_blocked_steps']=raw['blocked_steps']
  else:
   records[k]['limit_deg']=raw['limit_deg']
summary={}
for name,rows in [('roster',trace),*trial.items()]:
 subset=rows.values() if name=='roster' else [rows[k] for k in patch]
 summary[name]=dict(actors=len(subset),with_new_contacts=sum(r['introduced']>0 for r in subset),
  **{q:sum(r[q] for r in subset) for q in ['samples','paired_checks','authored','driven','introduced','removed']})
summary['runtime']={f:sum(r[f] for r in records.values()) for f in ('frames','blocked','checked','rejected','pairs')}
for mode in ('fit','challenge','crosswind'):
 a=trial[mode+'_unguarded'];b=trial[mode+'_guarded']
 summary[mode+'_regressions']=[k for k in patch if a[k]['introduced']<b[k]['introduced']]
summary['no_new_contacts_both_traces']=[k for k in patch if not any(trial[t+'_guarded'][k]['introduced'] for t in ['fit','challenge'])]
summary['no_new_contacts_all_three']=[k for k in summary['no_new_contacts_both_traces'] if not trial['crosswind_guarded'][k]['introduced']]
summary['first_for_review']=sorted(patch,key=lambda k:-(trial['fit_guarded'][k]['introduced']+trial['challenge_guarded'][k]['introduced']))[:12]
print(json.dumps(summary,indent=2))
for name,payload in [('wind-coverage',trace),('patch-trials',dict(runtime=records,**{n:v for n,v in trial.items() if v is not trace})),('wind-summary',summary)]:
 (w/(name+'.json')).write_text(json.dumps(payload,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
