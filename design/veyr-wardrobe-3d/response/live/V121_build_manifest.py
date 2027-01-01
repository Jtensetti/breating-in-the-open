#!/usr/bin/env python3
"""Build a self-excluded SHA-256 manifest for V121-prefixed artifacts."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


if len(sys.argv) != 3:
    raise SystemExit("usage: V121_build_manifest.py REPO_ROOT OUTPUT_JSON")
root, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
live = root / "design/veyr-wardrobe-3d/response/live"
files = sorted(path for path in live.glob("V121*") if path.is_file() and path.resolve() != output)
files.extend(sorted(path for path in (live / "V121-evidence").rglob("*") if path.is_file()))
entries = [
    {"path": path.relative_to(root).as_posix(), "sha256": digest(path), "size_bytes": path.stat().st_size}
    for path in sorted(set(files))
]
manifest = {
    "id": "V121",
    "source_head": "4f632245ca5c8b34b76c283f2a8523125fcec7a1",
    "source_glb": {"path": "design/veyr-wardrobe-3d/rigged/V121.glb", "sha256": "f9f1c9f839a1cc9fcae50c0e43916c383847135e501c69ac4e0ba272371d5d37"},
    "source_concept": {"path": "design/veyr-wardrobe/images/skeld-watch/V121.png", "sha256": "969015bc48962fb3251aab1745bf38a45611268635d33d600ba3b4e9b3344621"},
    "decision": "no live ownership accepted",
    "count_advanced": False,
    "manifest_self_excluded": True,
    "file_count": len(entries),
    "total_size_bytes": sum(item["size_bytes"] for item in entries),
    "files": entries,
}
output.write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({key: manifest[key] for key in ("id", "file_count", "total_size_bytes", "decision")}, indent=2))
