"""Rebuild bindings against exact orbit candidate in isolated complete wardrobe."""
import argparse,copy,json,shutil
from pathlib import Path
from refine_eye_V406 import EXPECTED
from refine_nape_342 import decode,digest
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ('root','candidate','report','stage'):a.add_argument(name,type=Path)
 p=a.parse_args();src=p.root.resolve();stage=p.stage.resolve();candidate=p.candidate.resolve()
 assert not stage.exists() and digest((src/'rigged/V406.glb').read_bytes())==EXPECTED
 proof=json.loads(p.report.read_text());assert proof['source_sha256']==EXPECTED and digest(candidate.read_bytes())==proof['candidate_sha256']
 old,ob=decode((src/'rigged/V406.glb').read_bytes());new,nb=decode(candidate.read_bytes())
 comp=copy.deepcopy(new);comp['accessors'][8]=old['accessors'][8];assert old==comp and len(ob)==len(nb)
 changed=0
 for i in [8,9]:
  v=old['bufferViews'][old['accessors'][i]['bufferView']];o=v['byteOffset'];l=v['byteLength']
  changed+=sum(x!=y for x,y in zip(ob[o:o+l],nb[o:o+l]));nb[o:o+l]=ob[o:o+l]
 assert ob==nb
 stage.mkdir();(stage/'catalog.json').symlink_to((src/'catalog.json').resolve())
 for folder in ('rigged','lod/40m','lod/120m'):
  out=stage/folder;out.mkdir(parents=True)
  for asset in (src/folder).glob('*.glb'):
   if asset.stem=='V406':
    assert folder=='rigged';(out/asset.name).symlink_to(candidate)
   else:(out/asset.name).symlink_to(asset.resolve())
 shutil.copytree(src/'materials',stage/'materials')
 reg=json.loads((src/'production/quality-status.json').read_text())
 row=reg['models']['V406'];assert row['close']['sha256']==EXPECTED and not row['distance']
 row['close'].update(sha256=proof['candidate_sha256'],bytes=candidate.stat().st_size)
 row['one_chain_calibration']=None;row['additive_calibration']=None
 (stage/'production').mkdir();(stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
 assert 'V406' not in json.loads((stage/'materials/overrides.json').read_text())['overrides']
 (stage/'stage-proof.json').write_text(json.dumps({'test_only':True,'source_sha256':EXPECTED,'candidate_sha256':proof['candidate_sha256'],'position_normal_accessor_binary_changes':changed,'other_fields_exact':True,'no_override_migration_needed':True,'distance_pairs':reg['distance_pair_count']},indent=2)+'\n')
if __name__=='__main__':main()
