from pathlib import Path
import hashlib,json,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];MAN=BASE/"V201_manifest.json"
def main():
 d=json.loads(MAN.read_text());current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 assert subprocess.run(["git","merge-base","--is-ancestor",d["source_head"],current],cwd=ROOT).returncode==0
 actual=sorted([p for p in BASE.glob("V201*") if p.is_file() and p!=MAN]+[p for p in (BASE/"V201-evidence").rglob("*") if p.is_file()]);rows={r["path"]:r for r in d["files"]};assert set(rows)=={p.relative_to(ROOT).as_posix() for p in actual}
 for rel,r in rows.items():
  p=ROOT/rel;assert p.stat().st_size==r["bytes"] and hashlib.sha256(p.read_bytes()).hexdigest()==r["sha256"]
 assert d["total_bytes"]==sum(r["bytes"] for r in rows.values()) and d["total_bytes"]<8*1024*1024;print(json.dumps({"id":"V201","manifest_verified":True,"files":len(rows),"bytes":d["total_bytes"]},indent=2))
if __name__=="__main__":main()
