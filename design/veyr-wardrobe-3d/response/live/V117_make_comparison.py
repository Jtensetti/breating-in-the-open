#!/usr/bin/env python3
"""Build labelled concept and exact authored-motion sheets for V117."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

if len(sys.argv) != 4:
    raise SystemExit("usage: V117_make_comparison.py concept.png visual-dir evidence-dir")
concept_path, visual_dir, evidence_dir = map(Path, sys.argv[1:])
evidence_dir.mkdir(parents=True, exist_ok=True)


def labelled(path: Path, label: str, width: int = 430) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image.thumbnail((width, 460))
    canvas = Image.new("RGB", (width, image.height + 38), (28, 29, 32))
    canvas.paste(image, ((width - image.width) // 2, 38))
    ImageDraw.Draw(canvas).text((12, 12), label, fill=(245, 245, 245))
    return canvas


names = [
    ("rest-front.jpg", "Exact GLB · rest front"),
    ("rest-quarter.jpg", "Exact GLB · rest quarter"),
    ("rest-rear.jpg", "Exact GLB · rest rear"),
    ("scan-front.jpg", "Authored scan · front"),
    ("scan-quarter.jpg", "Authored scan · quarter"),
    ("scan-bracer-antler-close.jpg", "Authored scan · bracer / antlers"),
]
tiles = [labelled(visual_dir / name, label) for name, label in names]
row_height = max(tile.height for tile in tiles)
sheet = Image.new("RGB", (430 * 3, row_height * 2), (25, 26, 29))
for index, tile in enumerate(tiles):
    sheet.paste(tile, ((index % 3) * 430, (index // 3) * row_height))
sheet.save(evidence_dir / "V117_authored_motion_montage.jpg", quality=90)

concept = Image.open(concept_path).convert("RGB")
concept.thumbnail((1290, 760))
comparison = Image.new("RGB", (1290, concept.height + row_height), (24, 25, 28))
comparison.paste(concept, ((1290 - concept.width) // 2, 0))
for index, tile in enumerate(tiles[:3]):
    comparison.paste(tile, (index * 430, concept.height))
comparison.save(evidence_dir / "V117_concept_comparison.jpg", quality=90)

for name, _ in names:
    shutil.copy2(visual_dir / name, evidence_dir / name)
shutil.copy2(visual_dir / "V117_visual.json", evidence_dir / "V117_visual.json")

result = {
    "id": "V117",
    "concept": str(concept_path),
    "concept_comparison": "V117_concept_comparison.jpg",
    "authored_motion_montage": "V117_authored_motion_montage.jpg",
    "same_camera_pairs": [["rest-front.jpg", "scan-front.jpg"], ["rest-quarter.jpg", "scan-quarter.jpg"]],
    "live_pose": False,
    "review": [
        "The exact model retains the dark gathered locks, slender paired antlers and orange leaves, white branching face marks, grey waistcoat, crossed belts, cobalt trousers, silver right bracer, boots, and pale back panels.",
        "Against the concept, anatomy and face are much rounder and more cartoon-like; dreadlocks, antler branching, leaf layering, eyes, facial and mycelium marks, waistcoat tailoring, belt hardware, bracer relief, trouser folds, seams, and boots are materially simpler.",
        "The authored overhead scan is reviewable at identical rest/action cameras, but it is not a live-response comparison: every visible hair, leaf, ornament, and antler joint is animator-keyed in every clip.",
    ],
    "limits": "Offline Blender Eevee proxy only; no Godot GPU, continuous collision, hardware performance, source repair, or live-response acceptance claim.",
}
(evidence_dir / "V117_visual_review.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, separators=(",", ":")))
