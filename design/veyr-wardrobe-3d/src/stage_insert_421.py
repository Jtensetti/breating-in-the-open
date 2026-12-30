"""Create an isolated candidate-only wardrobe root for dependency rechecks.
No source files or official registry are changed; stale 421 distance cuts are
omitted. Run build_library.py and verify_registry.py inside the new root."""
from pathlib import Path
import argparse,copy,hashlib,json,shutil
from refine_nape_342 import decode,digest
from refine_insert_421 import EXPECTED

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_root',type=Path);p.add_argument('candidate',type=Path);p.add_argument('stage',type=Path);p.add_argument('--materials',type=Path);a=p.parse_args()
 src=a.source_root.resolve();stage=a.stage.resolve();candidate=a.candidate.resolve()
 assert not stage.exists() and digest((src/'rigged/421.glb').read_bytes())==EXPECTED
 old,ob=decode((src/'rigged/421.glb').read_bytes());new,nb=decode(candidate.read_bytes())
 comp=copy.deepcopy(new)
 for key in ('min','max'):comp['accessors'][22][key]=old['accessors'][22][key]
 assert old==comp and len(ob)==len(nb),'unapproved document change'
 changed_bytes=0
 for i in [22,23]:
  v=old['bufferViews'][old['accessors'][i]['bufferView']];o=v['byteOffset'];l=v['byteLength']
  changed_bytes+=sum(x!=y for x,y in zip(ob[o:o+l],nb[o:o+l]));nb[o:o+l]=ob[o:o+l]
 assert ob==nb,'unexpected buffer change outside insert'
 stage.mkdir();(stage/'catalog.json').symlink_to(src/'catalog.json')
 for folder in ('rigged','lod/40m','lod/120m'):
  out=stage/folder;out.mkdir(parents=True)
  for asset in (src/folder).glob('*.glb'):
   if asset.stem=='421':
    if folder=='rigged':(out/asset.name).symlink_to(candidate)
   else:(out/asset.name).symlink_to(asset.resolve())
 (stage/'glb').symlink_to((src/'glb').resolve()) if (src/'glb').exists() else None
 shutil.copytree(a.materials or src/'materials',stage/'materials')
 reg=json.loads((src/'production/quality-status.json').read_text())
 row=reg['models']['421'];assert row['close']['sha256']==EXPECTED and row['distance']
 row['close'].update(sha256=digest(candidate.read_bytes()),bytes=candidate.stat().st_size)
 row['distance']={};reg['distance_pair_count']-=1
 reg['pending']['distance_missing_or_unaccepted'].insert(0,'421')
 row['one_chain_calibration']=None;row['additive_calibration']=None
 (stage/'production').mkdir()
 (stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
 overrides=stage/'materials/overrides.json';data=json.loads(overrides.read_text())
 x=data['overrides']['421'];assert x['sha256']==EXPECTED
 # All non-insert bytes and all other primitive documents proven unchanged.
 assert not any(key.startswith('Cream saddle breeches|') for key in x['surfaces'])
 x['sha256']=row['close']['sha256'];overrides.write_text(json.dumps(data,indent=2)+'\n')
 proof={'source_sha256':EXPECTED,'candidate_sha256':x['sha256'],'changed_binary_bytes':changed_bytes,'allowed_accessors':[22,23],'unchanged_all_other_glb_document_fields_except_position_bounds':True,'unchanged_other_buffers':True,'migrated_override_keys':list(x['surfaces']),'excluded_distance_pair':'421','test_only':True}
 (stage/'stage-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
if __name__=='__main__':main()
