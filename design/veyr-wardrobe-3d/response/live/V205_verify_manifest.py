"""Read back every byte/hash in the V205-only manifest."""
from pathlib import Path
import hashlib, json, subprocess

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
MANIFEST=BASE/"V205_manifest.json"

def main():
    d=json.loads(MANIFEST.read_text())
    assert d["id"]=="V205" and d["source_head"]=="6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa"
    current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    assert subprocess.run(["git","merge-base","--is-ancestor",d["source_head"],current],cwd=ROOT).returncode==0
    rows={row["path"]:row for row in d["files"]}
    actual=sorted([p for p in BASE.glob("V205*") if p.is_file() and p!=MANIFEST]+[p for p in (BASE/"V205-evidence").rglob("*") if p.is_file()])
    assert set(rows)=={p.relative_to(ROOT).as_posix() for p in actual}
    for rel,row in rows.items():
        path=ROOT/rel
        assert path.stat().st_size==row["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row["sha256"]
    assert d["file_count"]==len(rows) and d["total_bytes"]==sum(row["bytes"] for row in rows.values())
    assert d["total_bytes"]<8*1024*1024 and not any(rel.endswith((".f32",".glb",".blend")) for rel in rows)
    print(json.dumps({"id":"V205","manifest_verified":True,"files":len(rows),"bytes":d["total_bytes"],"source_head":d["source_head"],"close_glb_sha256":d["close_glb_sha256"]},indent=2))
if __name__=="__main__":main()
