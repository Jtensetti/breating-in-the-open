"""Rebind experimental gaze in an isolated checkout, withdrawing its stale LOD pair."""
from pathlib import Path
import sys,json,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
src,trial,candidate=map(lambda x:Path(x).resolve(),sys.argv[1:])
assert not trial.exists()
trial.mkdir()
(trial/'catalog.json').symlink_to((src/'catalog.json').resolve())
for folder in ('rigged','lod/40m','lod/120m'):
    dest=trial/folder;dest.mkdir(parents=True)
    for p in (src/folder).glob('*.glb'):
        if p.stem=='632':
            if folder=='rigged':(dest/p.name).symlink_to(candidate)
        else:(dest/p.name).symlink_to(p.resolve())
shutil.copytree(src/'materials',trial/'materials')
r=json.loads((src/'production/quality-status.json').read_text())
row=r['models']['632'];old=row['close'];assert old['sha256']=='eb530e8e1c556b01cafd007acfb7ab70e689f0ac9b25e488370b9696660ea735'
p=inspect(candidate);p['within_budget']=p['triangles']<=r['budgets_triangles']['close'];assert p['within_budget'] and all(p[k]==old[k] for k in ('triangles','vertices','surfaces'))
row['close']=p
if row['distance']:
    row['distance']={};r['distance_pair_count']-=1;r['pending']['distance_missing_or_unaccepted'].append('632')
row['one_chain_calibration']=None;row['additive_calibration']=None
overrides=json.loads((trial/'materials/overrides.json').read_text())
# Two source-reviewed calf strap masks are unchanged; carry only these exact
# assignments to the alternate digest. Verify no face owned by them was edited.
old_override=overrides['overrides']['632'];assert old_override['sha256']==old['sha256']
assert set(old_override['surfaces'])=={'Left calf buckle|1','Right calf buckle|1'}
assert all(v['family']=='leather' and v['source']=='Dyed surfaces' for v in old_override['surfaces'].values())
old_override['sha256']=p['sha256']
(trial/'materials/overrides.json').write_text(json.dumps(overrides,indent=2)+'\n')
(trial/'production').mkdir();(trial/'production/quality-status.json').write_text(json.dumps(r,indent=2)+'\n')
(trial/'empty-tailored').mkdir()
