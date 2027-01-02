"""Stage variant candidates with independently bound source-specific materials.
No approved close or distance source is changed."""
from pathlib import Path
import sys,json,shutil
import refine_birdfolk_material as split
from refine_birdfolk_material_variations import SPECS,groups,configure
sys.path.insert(0,str(split.ROOT/'production'))
from quality_gate import inspect
def main():
    configure()
    src,stage=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert not stage.exists()
    stage.mkdir();(stage/'catalog.json').symlink_to((src/'catalog.json').resolve())
    for folder in ('rigged','lod/40m','lod/120m'):
        out=stage/folder;out.mkdir(parents=True)
        for asset in (src/folder).glob('*.glb'):
            if asset.stem in SPECS:
                if folder=='rigged':(out/asset.name).symlink_to((split.OUT/'candidates'/asset.name).resolve())
            else:(out/asset.name).symlink_to(asset.resolve())
    shutil.copytree(src/'materials',stage/'materials')
    reg=json.loads((src/'production/quality-status.json').read_text())
    ov=stage/'materials/overrides.json';data=json.loads(ov.read_text())
    for id,(old,*_) in SPECS.items():
        row=reg['models'][id];assert row['close']['sha256']==old
        assert split.digest((src/f'rigged/{id}.glb').read_bytes())==old
        p=inspect(stage/f'rigged/{id}.glb');p['within_budget']=p['triangles']<=reg['budgets_triangles']['close'];assert p['within_budget']
        inc=sum(len(groups(id,n))-1 for n in (split.UP,split.LOW))
        assert p['triangles']==row['close']['triangles'] and p['vertices']==row['close']['vertices'] and p['surfaces']==row['close']['surfaces']+inc
        row['close']=p
        if row['distance']:row['distance']={};reg['distance_pair_count']-=1;reg['pending']['distance_missing_or_unaccepted'].append(id)
        row['one_chain_calibration']=None;row['additive_calibration']=None
        prev=data['overrides'].get(id,{}).get('surfaces',{});prev.pop(split.UP+'|0',None);prev.pop(split.LOW+'|0',None)
        for n in (split.UP,split.LOW):
            for j,(g,family,dyes) in enumerate(groups(id,n)):
                prev[n+'|'+str(j)]={'source':split.label(id,g),'family':family,'evidence':'Exact authored region, unique original dyes '+', '.join(dyes)+'. Artistic material proxy; no optical physics certification.'}
        data['overrides'][id]={'sha256':p['sha256'],'surfaces':prev}
    ov.write_text(json.dumps(data,indent=2)+'\n')
    (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n');(stage/'empty-tailored').mkdir()
if __name__=='__main__':main()
