#!/usr/bin/env python3
"""Build deterministic self-excluded SHA-256 manifest for V117 artifacts."""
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


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: V117_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
    live = root / "design/veyr-wardrobe-3d/response/live"
    candidates = [path for path in live.glob("V117*") if path.is_file() and path.resolve() != output]
    candidates.extend(path for path in (live / "V117-evidence").rglob("*") if path.is_file())
    entries = [
        {"path": path.relative_to(root).as_posix(), "sha256": digest(path), "bytes": path.stat().st_size}
        for path in sorted(set(candidates))
    ]
    manifest = {
        "id": "V117", "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
        "source_glb": {"path": "design/veyr-wardrobe-3d/rigged/V117.glb", "sha256": "dcd7ab47647b955d1d64ca6f0e1a5ab2e530e46abd08d3c53cfabf06581f3e81"},
        "source_concept": {"path": "design/veyr-wardrobe/images/skeld-watch/V117.png", "sha256": "24665dd38548499d8e22ccf3520faa2ce82db8f113f32704713f78072ae8f513"},
        "decision": "no live ownership accepted", "count_advanced": False,
        "manifest_self_excluded": True, "file_count": len(entries),
        "total_size_bytes": sum(entry["bytes"] for entry in entries), "files": entries,
    }
    output.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({key: manifest[key] for key in ("id", "file_count", "total_size_bytes", "decision")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
