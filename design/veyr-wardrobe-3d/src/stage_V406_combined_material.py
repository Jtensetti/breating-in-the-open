"""Rebind combined V406 candidate without replacing approved files."""
from pathlib import Path
import sys,json,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
from refine_nape_342 import digest
def main():
 src,stage=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert not stage.exists()
 c=ROOT/'production/refinement/V406-combined-material';p=c/'candidates/V406.glb'
 prior=json.loads((ROOT/'production/refinement/V406-wing-material/partition.json').read_text())
 proof=json.loads((c/'evidence/V406-partition.json').read_text());assert proof['source_sha256']==prior['source_sha256'] and digest(p.read_bytes())==proof['candidate_sha256']
 stage.mkdir();(stage/'catalog.json').symlink_to((src/'catalog.json').resolve())
 for folder in ('rigged','lod/40m','lod/120m'):
  out=stage/folder;out.mkdir(parents=True)
  for asset in (src/folder).glob('*.glb'):
   if asset.stem=='V406':
    if folder=='rigged':(out/asset.name).symlink_to(p)
   else:(out/asset.name).symlink_to(asset.resolve())
 shutil.copytree(src/'materials',stage/'materials')
 reg=json.loads((src/'production/quality-status.json').read_text());row=reg['models']['V406'];assert digest((src/'rigged/V406.glb').read_bytes())==row['close']['sha256']==proof['source_sha256']
 new=inspect(p);new['within_budget']=new['triangles']<=reg['budgets_triangles']['close'];assert new['within_budget'] and new['triangles']==row['close']['triangles'] and new['surfaces']==row['close']['surfaces']+3
 row['close']=new
 if row['distance']:row['distance']={};reg['distance_pair_count']-=1;reg['pending']['distance_missing_or_unaccepted'].append('V406')
 row['one_chain_calibration']=None;row['additive_calibration']=None
 (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n');(stage/'empty-tailored').mkdir()
 ov=stage/'materials/overrides.json';data=json.loads(ov.read_text());prev=data['overrides'].get('V406',{}).get('surfaces',{})
 binding=json.loads((ROOT/'production/refinement/V406-wing-material/binding.json').read_text())
 for i,v in enumerate(binding['meshes']['Joined chest and wing roots']):
  prev['Joined chest and wing roots|'+str(i)]={'source':v[0],'family':v[1],'evidence':'Previously verified exact source face partition, unchanged in combined candidate.'}
 for n,s in proof['sections'].items():
  for g in s['groups']:prev[n+'|'+str(g['slot'])]={'source':'V406 source '+g['name'],'family':g['family'],'evidence':s['provenance']}
 data['overrides']['V406']={'sha256':new['sha256'],'surfaces':prev};ov.write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
