"""Build deterministic hash/byte manifest for V113-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V113_manifest.json"


def main():
    files = sorted(
        [p for p in BASE.glob("V113*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V113-evidence").glob("V113*") if p.is_file()]
    )
    rows = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        rows.append({"path": rel, "bytes": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    paths = [r["path"] for r in rows]
    assert len(paths) == len(set(paths)) and all("/V113" in p for p in paths)
    doc = {
        "schema":1, "id":"V113", "title":"The Rail Breaker",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"ec781b6cf148a1a5f0625707515ba97013403bf9",
        "close_glb_sha256":"321d8bb7c3402d9fe0f375b06df11f49831b3b00e738ca2f1bb189c059314e9d",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "files":rows,
        "scope":"V113-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or GitHub mutation."
    }
    OUT.write_text(json.dumps(doc, indent=2) + "\n")
    print(OUT, len(rows))


if __name__ == "__main__": main()
