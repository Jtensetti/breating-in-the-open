"""Reproduce the combined independent material candidates without promoting them.
Candidate source and overrides are pinned by the manifest. Remove dependent
accepted distance entries in the trial only; keep approved source untouched.
"""
from pathlib import Path
import json,shutil,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stage(approved,stage,manifest):
    approved=approved.resolve();stage=stage.resolve();assert not stage.exists()
    doc=json.loads(manifest.read_text());entries=doc['models'];stage.mkdir()
    (stage/'catalog.json').symlink_to((approved/'catalog.json').resolve())
    reg=json.loads((approved/'production/quality-status.json').read_text())
    for folder in ('rigged','lod/40m','lod/120m'):
        out=stage/folder;out.mkdir(parents=True)
        for asset in (approved/folder).glob('*.glb'):
            if asset.stem in entries:
                if folder=='rigged':
                    p=(ROOT/entries[asset.stem]['candidate_path']).resolve()
                    assert sha(p)==entries[asset.stem]['candidate_sha256']
                    (out/asset.name).symlink_to(p)
            else:(out/asset.name).symlink_to(asset.resolve())
    shutil.copytree(approved/'materials',stage/'materials')
    ov=stage/'materials/overrides.json';data=json.loads(ov.read_text())
    for id,r in entries.items():
        row=reg['models'][id];assert sha(approved/f'rigged/{id}.glb')==r['source_sha256']==row['close']['sha256']
        p=inspect(stage/f'rigged/{id}.glb');p['within_budget']=p['triangles']<=reg['budgets_triangles']['close'];assert p['within_budget']
        assert p['sha256']==r['candidate_sha256'] and p['triangles']==row['close']['triangles']
        row['close']=p
        if row['distance']:row['distance']={};reg['distance_pair_count']-=1;reg['pending']['distance_missing_or_unaccepted'].append(id)
        row['one_chain_calibration']=None;row['additive_calibration']=None
        assert r['override']['sha256']==r['candidate_sha256']
        data['overrides'][id]=r['override']
    ov.write_text(json.dumps(data,indent=2)+'\n')
    (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
    (stage/'empty-tailored').mkdir()
if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
