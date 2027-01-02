#!/usr/bin/env python3
"""Build a deterministic SHA-256 manifest for V116-prefixed trial artifacts."""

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
        raise SystemExit("usage: V116_build_manifest.py REPO_ROOT OUTPUT_JSON")
    root = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    live = root / "design/veyr-wardrobe-3d/response/live"
    candidates = sorted(
        path for path in live.glob("V116*")
        if path.is_file() and path.resolve() != output
    )
    evidence = live / "V116-evidence"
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
        "id": "V116",
        "source_head": "a349a8bae863f961dd6313e99aa0a9bb261db8bf",
        "source_glb": {
            "path": "design/veyr-wardrobe-3d/rigged/V116.glb",
            "sha256": "cfb8b49639f8970c2deffd26ef7773d96473c2e32b79526d17a28cd048c29d5c",
        },
        "source_concept": {
            "path": "design/veyr-wardrobe/images/skeld-watch/V116.png",
            "sha256": "a37fd286718f1ab7a95bee3256af6bf5bfb5bbe823b873a5eb7b9fcd7ff18a4a",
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
