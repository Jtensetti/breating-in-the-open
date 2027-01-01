from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];OUT=BASE/"V204_manifest.json"
def main():
 files=sorted([p for p in BASE.glob("V204*") if p.is_file() and p!=OUT]+[p for p in (BASE/"V204-evidence").rglob("*") if p.is_file()])
 rows=[{"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
 assert len({r["path"] for r in rows})==len(rows) and not any(r["path"].endswith((".f32",".glb",".blend")) for r in rows)
 d={"schema":1,"id":"V204","title":"Under a Black Sun","source_branch":"design/veyr-kit-1.5.1","source_head":"6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa","close_glb_sha256":"1037b8738b601c1aebe640803ca57303a0f11a2d49bb7a8c1558aac2c93439ba","manifest_self_excluded":True,"file_count":len(rows),"total_bytes":sum(r["bytes"] for r in rows),"files":rows,"scope":"V204-prefixed measured-partial response and compact evidence only."}
 assert d["total_bytes"]<8*1024*1024;OUT.write_text(json.dumps(d,indent=2)+"\n");print(json.dumps({"files":d["file_count"],"bytes":d["total_bytes"]}))
if __name__=="__main__":main()
