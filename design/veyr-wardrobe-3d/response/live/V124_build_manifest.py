"""Build deterministic hash/byte manifest for V124-only deliverables."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
OUT = BASE / "V124_manifest.json"


def main():
    files = sorted(
        [p for p in BASE.glob("V124*") if p.is_file() and p != OUT]
        + [p for p in (BASE / "V124-evidence").glob("V124*") if p.is_file()]
    )
    rows = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        rows.append({"path": rel, "bytes": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    paths = [r["path"] for r in rows]
    assert len(paths) == len(set(paths)) and all("/V124" in p for p in paths)
    doc = {
        "schema":1, "id":"V124", "title":"After Closing",
        "source_branch":"design/veyr-kit-1.5.1",
        "source_head":"ab1c10284d62625e7b0269adbfca33ebc8e1c482",
        "close_glb_sha256":"58f6cee72272f9d9d324ac72ef9a3b71b89b57aef32989fd8fce6ea0f8d20175",
        "package_root":"design/veyr-wardrobe-3d/response/live",
        "manifest_self_excluded":True,
        "file_count":len(rows), "total_bytes":sum(r["bytes"] for r in rows), "files":rows,
        "scope":"V124-specific isolated response/evidence only; no model, rig, material, LOD, portrait, status, registry, client, shared-helper, Git or GitHub mutation."
    }
    OUT.write_text(json.dumps(doc, indent=2) + "\n")
    print(OUT, len(rows))


if __name__ == "__main__": main()

