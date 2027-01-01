#!/usr/bin/env python3
"""Build deterministic self-excluded SHA-256 manifest for V122 artifacts."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: V122_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
    live = root / "design/veyr-wardrobe-3d/response/live"
    candidates = [path for path in live.glob("V122*") if path.is_file() and path.resolve() != output]
    candidates.extend(path for path in (live / "V122-evidence").rglob("*") if path.is_file())
    entries = [{"path": path.relative_to(root).as_posix(), "sha256": digest(path), "size_bytes": path.stat().st_size} for path in sorted(set(candidates))]
    manifest = {
        "id": "V122", "source_head": "4f632245ca5c8b34b76c283f2a8523125fcec7a1",
        "source_glb": {"path": "design/veyr-wardrobe-3d/rigged/V122.glb", "sha256": "2d23e0691426b4ef7b314fd439b2f82be5ee7cba69eff1b49bdcb863da9e2d08"},
        "source_concept": {"path": "design/veyr-wardrobe/images/skeld-watch/V122.png", "sha256": "cef1e8e9f5dbc14f93c871edb828991bb3a02a68dd1d140eb932962c16c1fde1"},
        "decision": "no live ownership accepted", "count_advanced": False, "manifest_self_excluded": True,
        "file_count": len(entries), "total_size_bytes": sum(item["size_bytes"] for item in entries), "files": entries,
    }
    output.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({key: manifest[key] for key in ("file_count", "total_size_bytes", "decision")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
