"""Write the isolated V111 package manifest with content hashes and byte counts."""
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[sys.argv.index("--")+1]).resolve();live=root/"design/veyr-wardrobe-3d/response/live";out=Path(sys.argv[sys.argv.index("--")+2]).resolve()
files=[];evidence=live/"V111-air-surveyor-evidence"
paths=set(live.glob("V111*"))|set(evidence.rglob("*"))
for path in sorted(paths):
    if path.is_file():
        data=path.read_bytes();files.append({"path":path.relative_to(root).as_posix(),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})
doc={"id":"V111","source_head":"ec781b6cf148a1a5f0625707515ba97013403bf9","scope":"isolated response/live package only","file_count":len(files),"files":files,"claims":{"hardware_performance":False,"continuous_collision":False,"global_live_acceptance":False}}
out.write_text(json.dumps(doc,indent=2)+"\n");print(out,len(files))
