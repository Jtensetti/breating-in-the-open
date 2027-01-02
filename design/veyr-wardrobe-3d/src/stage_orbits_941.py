"""Rebind exact orbit candidate against the 42-candidate material trial.
Preserve all other trial assets; approved source stays untouched.
"""
from pathlib import Path
import shutil,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
def main(src,out):
    assert not out.exists();shutil.copytree(src,out,symlinks=True,ignore=shutil.ignore_patterns('portrait'))
    p=out/'rigged/941.glb';old=inspect(p);candidate=ROOT/'production/refinement/941-orbits/candidates/941.glb'
    p.unlink();p.symlink_to(candidate.resolve());new=inspect(p)
    assert new['triangles']<=18000 and new['triangles']-old['triangles']==651
    reg=out/'production/quality-status.json';q=json.loads(reg.read_text());row=q['models']['941'];assert row['close']['sha256']==old['sha256'] and not row['distance']
    new['within_budget']=True;row['close']=new;reg.write_text(json.dumps(q,indent=2)+'\n')
    ov=out/'materials/overrides.json';doc=json.loads(ov.read_text());entry=doc['overrides']['941'];assert entry['sha256']==old['sha256']
    entry['sha256']=new['sha256'];entry['surfaces']['Portrait|3']['evidence']+=' One rebuilt connected optical aperture per side; all materials remain assigned to the eye profile.'
    ov.write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
