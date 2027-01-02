"""Verify every byte declared by V203-manifest.json."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent;d=json.loads((root/"V203-manifest.json").read_text())
assert d["id"]=="V203" and d["decision"]=="partial"
for row in d["files"]:
    p=root/row["path"];b=p.read_bytes();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"],row["path"]
assert sum(x["bytes"] for x in d["files"])==d["total_bytes"] and d["total_bytes"]<8*1024*1024
print(json.dumps({"verified_files":len(d["files"]),"verified_bytes":d["total_bytes"],"decision":d["decision"]}))
