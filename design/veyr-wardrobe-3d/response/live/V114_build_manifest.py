"""Build deterministic hash/byte manifest for V114-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V114_manifest.json"


def main():
    files = sorted(
        [p for p in BASE.glob("V114*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V114-evidence").glob("V114*") if p.is_file()]
    )
    rows = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        rows.append({"path": rel, "bytes": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    paths = [r["path"] for r in rows]
    assert len(paths) == len(set(paths)) and all("/V114" in p for p in paths)
    doc = {
        "schema":1, "id":"V114", "title":"The Lookout",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"a349a8bae863f961dd6313e99aa0a9bb261db8bf",
        "close_glb_sha256":"dbeb271880e96c82a26ee61a39ea4b2ac713aca944eb7e2c3ae4120e4d02d80d",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "files":rows,
        "scope":"V114-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or GitHub mutation."
    }
    OUT.write_text(json.dumps(doc, indent=2) + "\n")
    print(OUT, len(rows))


if __name__ == "__main__": main()
