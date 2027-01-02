#!/usr/bin/env python3
"""Build a deterministic SHA-256 manifest for V118-prefixed trial artifacts."""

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
        raise SystemExit("usage: V118_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    live = root / "design/veyr-wardrobe-3d/response/live"
    candidates = sorted(
        path for path in live.glob("V118*")
        if path.is_file() and path.resolve() != output
    )
    evidence = live / "V118-evidence"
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
        "id": "V118",
        "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
        "source_glb": {
            "path": "design/veyr-wardrobe-3d/rigged/V118.glb",
            "sha256": "ed6798914af44dd7c76b5416a92cc39a6c564e494a007b065a79313ac91edfcd",
        },
        "source_concept": {
            "path": "design/veyr-wardrobe/images/skeld-watch/V118.png",
            "sha256": "be05830df50c96229650fa5ac22044596806e3f06cacb64b34140b8b2ad8edd3",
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
