#!/usr/bin/env python3
"""Build compact, honestly labelled review sheets from existing V122 evidence."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

if len(sys.argv) != 3:
    raise SystemExit("usage: V122_make_comparison.py REPO_ROOT EVIDENCE_DIR")
root, evidence = map(Path, sys.argv[1:])
evidence.mkdir(parents=True, exist_ok=True)
concept = root / "design/veyr-wardrobe/images/skeld-watch/V122.png"
render = root / "design/veyr-wardrobe-3d/renders/V122.png"
pose = root / "design/veyr-wardrobe-3d/production/poses/V122.png"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tile(path: Path, label: str, size: tuple[int, int] = (640, 640)) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image.thumbnail((size[0], size[1] - 42))
    canvas = Image.new("RGB", size, (25, 26, 29))
    canvas.paste(image, ((size[0] - image.width) // 2, 42 + (size[1] - 42 - image.height) // 2))
    ImageDraw.Draw(canvas).text((12, 14), label, fill=(245, 245, 245))
    return canvas


comparison = Image.new("RGB", (1280, 640), (24, 25, 28))
comparison.paste(tile(concept, "Concept plate · V122"), (0, 0))
comparison.paste(tile(render, "Exact source render · V122"), (640, 0))
comparison.save(evidence / "V122_concept_comparison.jpg", quality=88, optimize=True)

montage = Image.new("RGB", (1280, 640), (24, 25, 28))
montage.paste(tile(render, "Exact source model sheet"), (0, 0))
montage.paste(tile(pose, "Exact authored high-step sheet · not live"), (640, 0))
montage.save(evidence / "V122_authored_motion_montage.jpg", quality=88, optimize=True)

record = {
    "id": "V122",
    "live_pose": False,
    "same_source_glb": True,
    "inputs": {
        "concept": {"path": concept.relative_to(root).as_posix(), "sha256": sha(concept)},
        "render": {"path": render.relative_to(root).as_posix(), "sha256": sha(render)},
        "authored_pose": {"path": pose.relative_to(root).as_posix(), "sha256": sha(pose)},
    },
    "outputs": ["V122_concept_comparison.jpg", "V122_authored_motion_montage.jpg"],
    "review": [
        "The exact model preserves the Hornfolk woman's small antlers, orange leaves, seed goggles, dark locks with greenery, ivory coat, green scarf, paired amber vials, dark trousers, and split rear coat panels.",
        "Compared with the concept, the source is substantially more cartoon-like and simplified in anatomy and face, goggles, antlers and leaf clusters, hair mass and greenery, coat tailoring and folds, vial construction, trouser folds, footwear, seams, surface breakup, and material wear.",
        "The existing authored high-step sheet is retained as exact-source motion evidence. It is not labelled live: every visible weighted joint is animator-owned in all five clips, so a live comparison would be fabricated.",
    ],
    "limits": "Existing offline source evidence only; no new live pose, Godot GPU, continuous collision, hardware performance, or global acceptance claim.",
}
(evidence / "V122_visual_review.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")))
