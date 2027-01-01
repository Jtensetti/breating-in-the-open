"""Build deterministic hash/byte manifest for V206-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V206_manifest.json"

def main():
    files = sorted(
        [p for p in BASE.glob("V206*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V206-evidence").rglob("*") if p.is_file()]
    )
    rows = []
    for path in files:
        rows.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        })
    paths = [row["path"] for row in rows]
    assert len(paths) == len(set(paths)) and all("/V206" in path for path in paths)
    assert not any(path.endswith((".f32", ".glb", ".blend")) for path in paths)
    assert sum(row["bytes"] for row in rows) < 8 * 1024 * 1024
    document = {
        "schema":1, "id":"V206", "title":"The Standard Bearer",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa",
        "close_glb_sha256":"82ebecce7bd648a6bd1d1ac17a3dc852f9864e97053b6cf67ab14a2312626e88",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "total_bytes":sum(row["bytes"] for row in rows),
        "files":rows,
        "scope":"V206-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or remote mutation."
    }
    OUT.write_text(json.dumps(document, indent=2) + "\n")
    print(OUT, len(rows), document["total_bytes"])

if __name__ == "__main__":
    main()
