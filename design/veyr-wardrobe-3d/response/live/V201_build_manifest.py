from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];OUT=BASE/"V201_manifest.json"
def main():
 files=sorted([p for p in BASE.glob("V201*") if p.is_file() and p!=OUT]+[p for p in (BASE/"V201-evidence").rglob("*") if p.is_file()])
 rows=[{"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
 assert len({r["path"] for r in rows})==len(rows) and not any(r["path"].endswith((".f32",".glb",".blend")) for r in rows)
 d={"schema":1,"id":"V201","title":"The Race in Oruun","source_branch":"design/veyr-kit-1.5.1","source_head":"45d9d1cbc2be0ac5f582470efc6a73c7a92ac849","close_glb_sha256":"30b1661620963890721179f429e2124362ebaa8abe201de0cea55db8f53dd74c","manifest_self_excluded":True,"file_count":len(rows),"total_bytes":sum(r["bytes"] for r in rows),"files":rows,"scope":"V201-prefixed response and compact evidence only."}
 assert d["total_bytes"]<8*1024*1024;OUT.write_text(json.dumps(d,indent=2)+"\n");print(json.dumps({"files":d["file_count"],"bytes":d["total_bytes"]}))
if __name__=="__main__":main()
