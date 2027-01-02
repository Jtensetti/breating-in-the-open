"""Build the compact V203 package manifest."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
files=[]
for p in sorted(root.glob("V203*")):
    if p.name == "V203-manifest.json" or p.is_dir():continue
    b=p.read_bytes();files.append({"path":p.name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
for p in sorted((root/"V203-evidence").glob("V203*")):
    b=p.read_bytes();files.append({"path":str(p.relative_to(root)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
doc={"id":"V203","decision":"partial","source_rig_sha256":"0f2fc7af48306280296225c859f2d543ce2d8d0a7159258de98f8487facb7986","files":files,"total_bytes":sum(x["bytes"] for x in files)}
(root/"V203-manifest.json").write_text(json.dumps(doc,indent=2)+"\n")
print(json.dumps({"files":len(files),"bytes":doc["total_bytes"]}))
