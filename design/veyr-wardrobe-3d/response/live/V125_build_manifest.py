"""Build deterministic hash/byte manifest for V125-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V125_manifest.json"

def main():
    files = sorted(
        [p for p in BASE.glob("V125*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V125-evidence").rglob("*") if p.is_file()]
    )
    rows = []
    for path in files:
        rows.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        })
    paths = [row["path"] for row in rows]
    assert len(paths) == len(set(paths)) and all("/V125" in path for path in paths)
    assert not any(path.endswith((".f32", ".glb", ".blend")) for path in paths)
    assert sum(row["bytes"] for row in rows) < 8 * 1024 * 1024
    document = {
        "schema":1, "id":"V125", "title":"The Starting Signal",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"ab1c10284d62625e7b0269adbfca33ebc8e1c482",
        "close_glb_sha256":"911c5b79b2016d0c7ac14c3a8f80f870bf38cc6d1eba7e4201b39b591c938456",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "total_bytes":sum(row["bytes"] for row in rows),
        "files":rows,
        "scope":"V125-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or remote mutation."
    }
    OUT.write_text(json.dumps(document, indent=2) + "\n")
    print(OUT, len(rows), document["total_bytes"])

if __name__ == "__main__":
    main()
