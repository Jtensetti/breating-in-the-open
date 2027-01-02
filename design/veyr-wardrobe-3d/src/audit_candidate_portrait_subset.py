"""Use the published packed-portrait audit function on an explicit trial subset."""
import sys,json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    hero,stage,master,out,report=map(Path,sys.argv[1:]);sys.path.insert(0,str(hero.resolve()))
    import audit
    manifest=(out/'portrait.json').read_bytes();records=json.loads(manifest)['models'];ids={r['code'] for r in records};assert len(ids)==len(records) and ids=={p.stem for p in out.glob('*.glb')}
    tasks=[(stage/'rigged'/f"{r['code']}.glb",out/f"{r['code']}.glb",r,master,stage/'empty-tailored') for r in records]
    with ProcessPoolExecutor(3) as pool:results=list(pool.map(audit.one,tasks,chunksize=1))
    assert manifest==(out/'portrait.json').read_bytes()
    result={'scope':'candidate subset, published packed portrait checker; no visual acceptance','manifest_sha256':hashlib.sha256(manifest).hexdigest(),'models':len(results),'failed':sum(bool(r['errors']) for r in results),'results':results}
    report.write_text(json.dumps(result,indent=2)+'\n');print(result['models'],result['failed']);assert not result['failed']
