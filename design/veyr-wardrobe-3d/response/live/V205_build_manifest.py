"""Build deterministic hash/byte manifest for V205-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V205_manifest.json"

def main():
    files = sorted(
        [p for p in BASE.glob("V205*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V205-evidence").rglob("*") if p.is_file()]
    )
    rows = []
    for path in files:
        rows.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        })
    paths = [row["path"] for row in rows]
    assert len(paths) == len(set(paths)) and all("/V205" in path for path in paths)
    assert not any(path.endswith((".f32", ".glb", ".blend")) for path in paths)
    assert sum(row["bytes"] for row in rows) < 8 * 1024 * 1024
    document = {
        "schema":1, "id":"V205", "title":"The Lasso Thrower",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa",
        "close_glb_sha256":"432e63951b8042f702e05b141c74373dae1c0eb6512f9b3b7944c4b21a2aa424",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "total_bytes":sum(row["bytes"] for row in rows),
        "files":rows,
        "scope":"V205-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or remote mutation."
    }
    OUT.write_text(json.dumps(document, indent=2) + "\n")
    print(OUT, len(rows), document["total_bytes"])

if __name__ == "__main__":
    main()
