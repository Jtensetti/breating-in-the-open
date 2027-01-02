"""Stage candidate rig hashes, excluding stale dependent accepted LOD hashes."""
from pathlib import Path
import sys,json,shutil
from refine_mixed_tailoring import ROOT,OUT,SPECS,label
from refine_nape_342 import digest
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
    for id in SPECS:
        row=reg['models'][id];r=json.loads((OUT/f'evidence/{id}-partition.json').read_text());old=r['source_sha256']
        assert row['close']['sha256']==old and digest((src/f'rigged/{id}.glb').read_bytes())==old
        p=inspect(stage/f'rigged/{id}.glb');p['within_budget']=p['triangles']<=reg['budgets_triangles']['close'];assert p['within_budget']
        inc=sum(len(s['groups'])-1 for s in r['sections'].values())
        assert p['triangles']==row['close']['triangles'] and p['vertices']==row['close']['vertices'] and p['surfaces']==row['close']['surfaces']+inc
        row['close']=p
        if row['distance']:row['distance']={};reg['distance_pair_count']-=1;reg['pending']['distance_missing_or_unaccepted'].append(id)
        row['one_chain_calibration']=None;row['additive_calibration']=None
        prev=data['overrides'].get(id,{}).get('surfaces',{})
        for n,s in r['sections'].items():
            for g in s['groups']:
                prev[n+'|'+str(g['slot'])]={'source':label(id,g['name']),'family':g['family'],'evidence':s['provenance']+' Exact source pigment: '+', '.join(g['dyes'])}
        data['overrides'][id]={'sha256':p['sha256'],'surfaces':prev}
    ov.write_text(json.dumps(data,indent=2)+'\n')
    (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n');(stage/'empty-tailored').mkdir()
if __name__=='__main__':main()
