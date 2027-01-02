#!/usr/bin/env python3
"""Build a deterministic SHA-256 manifest for V119-prefixed trial artifacts."""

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
        raise SystemExit("usage: V119_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    live = root / "design/veyr-wardrobe-3d/response/live"
    candidates = sorted(
        path for path in live.glob("V119*")
        if path.is_file() and path.resolve() != output
    )
    evidence = live / "V119-evidence"
    candidates.extend(sorted(path for path in evidence.rglob("*") if path.is_file()))
    entries = [
        {
            "path": path.relative_to(root).as_posix(),
            "sha256": digest(path),
            "size_bytes": path.stat().st_size,
        }
        for path in sorted(set(candidates))
    ]
    manifest = {
        "id": "V119",
        "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
        "source_glb": {
            "path": "design/veyr-wardrobe-3d/rigged/V119.glb",
            "sha256": "93ba4e767a4924a0a116f919ce04b02cbcc9ae6e8a47985bd90a17e0b443ae50",
        },
        "source_concept": {
            "path": "design/veyr-wardrobe/images/skeld-watch/V119.png",
            "sha256": "2b3ee0bd0ed357f8633f6128622273be9fdb7332a22d3cee9fd9beebb29d5b9a",
        },
        "decision": "no live ownership accepted",
        "count_advanced": False,
        "manifest_self_excluded": True,
        "file_count": len(entries),
        "total_size_bytes": sum(entry["size_bytes"] for entry in entries),
        "files": entries,
    }
    output.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({key: manifest[key] for key in ("id", "file_count", "total_size_bytes", "decision")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
