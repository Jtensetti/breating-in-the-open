#!/usr/bin/env python3
"""Build compact review sheets from hash-bound existing V121 evidence."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw


if len(sys.argv) != 3:
    raise SystemExit("usage: V121_make_comparison.py REPO_ROOT EVIDENCE_DIR")
root, evidence = map(Path, sys.argv[1:])
evidence.mkdir(parents=True, exist_ok=True)
concept = root / "design/veyr-wardrobe/images/skeld-watch/V121.png"
render = root / "design/veyr-wardrobe-3d/renders/V121.png"
pose = root / "design/veyr-wardrobe-3d/production/poses/V121.png"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tile(path: Path, label: str, size: tuple[int, int] = (640, 640)) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image.thumbnail((size[0], size[1] - 48))
    canvas = Image.new("RGB", size, (25, 26, 29))
    canvas.paste(image, ((size[0] - image.width) // 2, 48 + (size[1] - 48 - image.height) // 2))
    ImageDraw.Draw(canvas).text((12, 16), label, fill=(245, 245, 245))
    return canvas


comparison = Image.new("RGB", (1280, 640), (24, 25, 28))
comparison.paste(tile(concept, "Concept plate · V121"), (0, 0))
comparison.paste(tile(render, "Exact source model sheet · V121"), (640, 0))
comparison.save(evidence / "V121_concept_comparison.jpg", quality=88, optimize=True)

montage = Image.new("RGB", (1280, 640), (24, 25, 28))
montage.paste(tile(pose, "Exact authored switch-lead sheet · not live"), (0, 0))
montage.paste(tile(render, "Fail-closed result · zero response pose writes"), (640, 0))
draw = ImageDraw.Draw(montage)
draw.rectangle((640, 590, 1280, 640), fill=(18, 19, 22))
draw.text((654, 606), "No safe weighted unkeyed joint exists; a live pose is intentionally absent.", fill=(240, 190, 96))
montage.save(evidence / "V121_authored_failclosed_montage.jpg", quality=88, optimize=True)

record = {
    "id": "V121",
    "live_pose": False,
    "same_source_glb": True,
    "inputs": {
        "concept": {"path": concept.relative_to(root).as_posix(), "sha256": sha(concept)},
        "render": {"path": render.relative_to(root).as_posix(), "sha256": sha(render)},
        "authored_pose": {"path": pose.relative_to(root).as_posix(), "sha256": sha(pose)},
    },
    "outputs": ["V121_concept_comparison.jpg", "V121_authored_failclosed_montage.jpg"],
    "review": [
        "The exact model preserves the Shadowfolk man's bright blue eyes behind an ivory slit mask, folded grey cowl, dark ribbed vest, thick waist lead, jointed silver arm, orange pocketed culottes, dark stockings, and boots.",
        "Compared with the concept, the production source is substantially more cartoon-like and simplified in anatomy, face and mask construction, cowl folds, ribbing, cable routing, pocket structure, metal-arm segmentation, boot construction, surface wear, and material response.",
        "The existing authored switch-lead sheet is retained as motion evidence. No authored/live matching-camera pair is produced because every visibly weighted candidate is animator-owned; fabricating one would mislabel authored motion as live response.",
    ],
    "limits": "Existing offline source evidence only; no new live pose, Godot GPU render, continuous collision, hardware performance, or global acceptance claim.",
}
(evidence / "V121_visual_review.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")))
