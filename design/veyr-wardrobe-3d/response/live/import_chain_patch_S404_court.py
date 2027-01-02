"""Convert the already published, hash-bound S404 chain contact fit into the
isolated court-response controller's local guard document.

The source patch is not copied into a second public chain-patches path. Each
published triangle remains exact. Tiny point probes are only a finite-value
backstop; Blender BVH over all named moving surfaces is the sampled collision
authority for this package.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    source, target = map(Path, sys.argv[1:3])
    patch = json.loads(source.read_text())
    assert patch["id"] == "S404"
    assert patch["sha256"] == "90acda37e6acf44a127ea431a54d36bfaa311e75c6c99dbb3dbe5fa772ec5418"
    points = patch["points"]
    probes = []
    triangles = []
    for index, row in enumerate(patch["pairs"]):
        assert len(row) == 6 and all(0 <= i < len(points) for i in row)
        a = row[:3]
        b = row[3:]
        section = patch["sections"][index] if index < len(patch["sections"]) else ["fitted contact", "fitted contact", 1]
        probes.append([section[0], section[1], a[0], b[0], 1e-7, points[a[0]], points[b[0]], None])
        triangles.append({
            "source_pair": index,
            "source_sections": section[:2],
            "triangles_a": [{"vertices": [points[i] for i in a]}],
            "triangles_b": [{"vertices": [points[i] for i in b]}],
        })
    document = {
        "id": "S404",
        "sha": patch["sha256"],
        "source": "response/live/chain-patches/S404.json (existing branch baseline; consumed, not overwritten)",
        "source_chain": patch["chain"],
        "source_pair_count": len(patch["pairs"]),
        "probe_policy": "One 0.0001 mm finite-value backstop per fitted triangle pair. These are not clearance claims; exact fitted triangles plus full Blender BVH are authoritative.",
        "probes": probes,
        "patches": triangles,
    }
    target.write_text(json.dumps(document, indent=2) + "\n")
    print(f"Imported {len(triangles)} exact triangle pairs and {len(probes)} finite-value backstops")


if __name__ == "__main__":
    main()
