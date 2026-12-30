"""Rebuild V406's binding in an isolated complete inventory; never promote the trial."""
import argparse,copy,hashlib,json,shutil
from pathlib import Path
from refine_material_V406 import EXPECTED,NAME
from refine_nape_342 import decode,digest
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ('root','candidate','partition','stage'):a.add_argument(name,type=Path)
 p=a.parse_args();src=p.root.resolve();stage=p.stage.resolve();candidate=p.candidate.resolve()
 assert not stage.exists() and digest((src/'rigged/V406.glb').read_bytes())==EXPECTED
 proof=json.loads(p.partition.read_text())
 assert proof['source_sha256']==EXPECTED and digest(candidate.read_bytes())==proof['candidate_sha256']
 old,ob=decode((src/'rigged/V406.glb').read_bytes());new,nb=decode(candidate.read_bytes())
 comp=copy.deepcopy(new);node,=[n for n in old['nodes'] if n['name']==NAME]
 comp['meshes'][node['mesh']]=old['meshes'][node['mesh']]
 for key in ('materials','accessors','bufferViews'):comp[key]=comp[key][:len(old[key])]
 comp['buffers']=old['buffers']
 assert old==comp and ob==nb[:len(ob)]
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
 row['close'].update(sha256=proof['candidate_sha256'],bytes=candidate.stat().st_size,
                     surfaces=row['close']['surfaces']+2,vertices=row['close']['vertices']+2190,materials=row['close']['materials']+3)
 row['one_chain_calibration']=None;row['additive_calibration']=None
 (stage/'production').mkdir()
 (stage/'production/quality-status.json').write_text(json.dumps(reg,indent=2)+'\n')
 overrides=stage/'materials/overrides.json';data=json.loads(overrides.read_text())
 assert 'V406' not in data['overrides']
 data['overrides']['V406']={'sha256':proof['candidate_sha256'],'surfaces':{
   NAME+'|0':{'source':'V406 coat linen','family':'linen','evidence':'Exact 428 ocean-blue torso triangles via bird_women.body(3) source polygon identity; blue corset in four-view concept.'},
   NAME+'|1':{'source':'V406 breast feather','family':'feather','evidence':'Exact 128 ivory torso triangles via bird_women.body(3); concept shows exposed white breast plumage above the blue corset. Separate authored region, distinct UV scale.'},
   NAME+'|2':{'source':'V406 wing-root feather','family':'feather','evidence':'Exact 924 wing-root triangles via bird_women.body(3) source polygon identity; same ivory dye as breast.'}}}
 overrides.write_text(json.dumps(data,indent=2)+'\n')
 (stage/'stage-proof.json').write_text(json.dumps({'test_only':True,'source_sha256':EXPECTED,'candidate_sha256':proof['candidate_sha256'],'original_bin_prefix_exact':True,'other_fields_exact':True,'trial_override':data['overrides']['V406']},indent=2)+'\n')
if __name__=='__main__':main()
