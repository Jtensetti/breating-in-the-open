"""Build deterministic hash/byte manifest for V115-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V115_manifest.json"

def main():
    files = sorted(
        [p for p in BASE.glob("V115*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V115-evidence").glob("V115*") if p.is_file()]
    )
    rows = []
    for path in files:
        rows.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        })
    paths = [row["path"] for row in rows]
    assert len(paths) == len(set(paths)) and all("/V115" in path for path in paths)
    document = {
        "schema":1, "id":"V115", "title":"The Snowdrift Driver",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"a349a8bae863f961dd6313e99aa0a9bb261db8bf",
        "close_glb_sha256":"4a399f44fa1f6cf222160840c37ecdddc31ee7aa19707fcad54f0b7dcae33650",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "total_bytes":sum(row["bytes"] for row in rows),
        "files":rows,
        "scope":"V115-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or remote mutation."
    }
    OUT.write_text(json.dumps(document, indent=2) + "\n")
    print(OUT, len(rows), document["total_bytes"])

if __name__ == "__main__":
    main()
