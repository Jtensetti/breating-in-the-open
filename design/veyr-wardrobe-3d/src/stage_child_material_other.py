"""Rebuild bindings on isolated trial rig hashes, excluding stale dependent LODs.
No accepted file is changed; candidates require separate promotion."""
from pathlib import Path
import sys,json,shutil
from refine_child_material_other import ROOT,OUT,SPECS,NAME,label,digest
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
def main():
 src,stage=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert not stage.exists()
 stage.mkdir();(stage/'catalog.json').symlink_to((src/'catalog.json').resolve())
 for folder in ('rigged','lod/40m','lod/120m'):
  out=stage/folder;out.mkdir(parents=True)
  for asset in (src/folder).glob('*.glb'):
   if asset.stem in SPECS:
    if folder=='rigged':(out/asset.name).symlink_to((OUT/'candidates'/asset.name).resolve())
   else:(out/asset.name).symlink_to(asset.resolve())
 shutil.copytree(src/'materials',stage/'materials')
 reg=json.loads((src/'production/quality-status.json').read_text())
 ov=stage/'materials/overrides.json';data=json.loads(ov.read_text())
 for id,(old,skin,_) in SPECS.items():
  row=reg['models'][id];assert row['close']['sha256']==old
  assert digest((src/f'rigged/{id}.glb').read_bytes())==old
  candidate=stage/f'rigged/{id}.glb';p=inspect(candidate)
  p['within_budget']=p['triangles']<=reg['budgets_triangles']['close'];assert p['within_budget']
  assert p['triangles']==row['close']['triangles'] and p['surfaces']==row['close']['surfaces']+1
  row['close']=p
  if row['distance']:row['distance']={};reg['distance_pair_count']-=1;reg['pending']['distance_missing_or_unaccepted'].append(id)
  row['one_chain_calibration']=None;row['additive_calibration']=None
  # The old overrides (if any) remain in accepted registry; update only the trial.
  prev=data['overrides'].get(id,{}).get('surfaces',{});prev.pop(NAME+'|0',None)
  prev[NAME+'|0']={'source':label(id,0),'family':'linen','evidence':'Source shirt/jacket/cuff textile; exact authored dyes. Linen is a conservative proxy for mixed garment weaves, not new fibre identification.'}
  prev[NAME+'|1']={'source':label(id,1),'family':'leather' if id=='423' else 'skin','evidence':f'Exact {SPECS[id][2][skin]} triangles; authored dye provenance from model constructor, not spatial inference.'}
  data['overrides'][id]={'sha256':p['sha256'],'surfaces':prev}
 ov.write_text(json.dumps(data,indent=2)+'\n')
 (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
 (stage/'empty-tailored').mkdir()
if __name__=='__main__':main()
