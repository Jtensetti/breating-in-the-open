"""Rebind a source-hash-pinned 512 candidate in an isolated root.
Stale distance cuts are deliberately omitted; official assets remain untouched.
"""
import argparse,copy,json,shutil
from pathlib import Path
from refine_nape_342 import decode,digest
from refine_beard_512 import EXPECTED
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_root',type=Path);p.add_argument('candidate',type=Path);p.add_argument('stage',type=Path);a=p.parse_args()
 src=a.source_root.resolve();stage=a.stage.resolve();candidate=a.candidate.resolve()
 assert not stage.exists() and digest((src/'rigged/512.glb').read_bytes())==EXPECTED
 old,ob=decode((src/'rigged/512.glb').read_bytes());new,nb=decode(candidate.read_bytes())
 comp=copy.deepcopy(new)
 for key in ('min','max'):comp['accessors'][29][key]=old['accessors'][29][key]
 assert old==comp and len(ob)==len(nb),'unapproved document change'
 changed_bytes=0
 for i in [29,30]:
  v=old['bufferViews'][old['accessors'][i]['bufferView']];o=v['byteOffset'];l=v['byteLength']
  changed_bytes+=sum(x!=y for x,y in zip(ob[o:o+l],nb[o:o+l]));nb[o:o+l]=ob[o:o+l]
 assert ob==nb,'unexpected buffer change outside beard'
 stage.mkdir();(stage/'catalog.json').symlink_to(src/'catalog.json')
 for folder in ('rigged','lod/40m','lod/120m'):
  out=stage/folder;out.mkdir(parents=True)
  for asset in (src/folder).glob('*.glb'):
   if asset.stem=='512':
    if folder=='rigged':(out/asset.name).symlink_to(candidate)
   else:(out/asset.name).symlink_to(asset.resolve())
 shutil.copytree(src/'materials',stage/'materials')
 reg=json.loads((src/'production/quality-status.json').read_text())
 row=reg['models']['512'];assert row['close']['sha256']==EXPECTED and row['distance']
 row['close'].update(sha256=digest(candidate.read_bytes()),bytes=candidate.stat().st_size)
 row['distance']={};reg['distance_pair_count']-=1
 reg['pending']['distance_missing_or_unaccepted'].insert(0,'512')
 row['one_chain_calibration']=None;row['additive_calibration']=None
 (stage/'production').mkdir()
 (stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
 override=stage/'materials/overrides.json';data=json.loads(override.read_text());migrated=[]
 if '512' in data['overrides']:
  row_override=data['overrides']['512'];assert row_override['sha256']==EXPECTED
  # The exact-byte comparison above proved all non-beard slots unchanged.
  assert not any(key.startswith('Forks of grey beard|') for key in row_override['surfaces'])
  migrated=list(row_override['surfaces']);row_override['sha256']=row['close']['sha256']
  override.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 proof={'source_sha256':EXPECTED,'candidate_sha256':row['close']['sha256'],'changed_binary_bytes':changed_bytes,'allowed_accessors':[29,30],'unchanged_all_other_glb_document_fields_except_position_bounds':True,'unchanged_other_buffers':True,'excluded_distance_pair':'512','migrated_override_keys':migrated,'test_only':True}
 (stage/'stage-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
if __name__=='__main__':main()
