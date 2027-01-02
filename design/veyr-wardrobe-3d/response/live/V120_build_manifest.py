#!/usr/bin/env python3
"""Build deterministic self-excluded SHA-256 manifest for V120 artifacts."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
def digest(path):
    value=hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda:handle.read(1024*1024),b""): value.update(chunk)
    return value.hexdigest()
def main():
    if len(sys.argv)!=3: raise SystemExit("usage: V120_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root,output=map(lambda value:Path(value).resolve(),sys.argv[1:]); live=root/"design/veyr-wardrobe-3d/response/live"
    candidates=[path for path in live.glob("V120*") if path.is_file() and path.resolve()!=output]
    candidates.extend(path for path in (live/"V120-evidence").rglob("*") if path.is_file())
    entries=[{"path":path.relative_to(root).as_posix(),"sha256":digest(path),"bytes":path.stat().st_size} for path in sorted(set(candidates))]
    manifest={"id":"V120","source_head":"4f632245ca5c8b34b76c283f2a8523125fcec7a1",
              "source_glb":{"path":"design/veyr-wardrobe-3d/rigged/V120.glb","sha256":"f16d746e7d05b8d2ca303214a6fd0ed6b411eabe491ab8c2d2a2eac007384287"},
              "source_concept":{"path":"design/veyr-wardrobe/images/skeld-watch/V120.png","sha256":"c654f38b733be9c7f55677e601af58b874c1898acf2b34941b5157fd5aa2b7ee"},
              "decision":"no live ownership accepted","count_advanced":False,"manifest_self_excluded":True,"file_count":len(entries),"total_size_bytes":sum(item["bytes"] for item in entries),"files":entries}
    output.write_text(json.dumps(manifest,indent=2)+"\n"); print(json.dumps({key:manifest[key] for key in ("id","file_count","total_size_bytes","decision")},indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
