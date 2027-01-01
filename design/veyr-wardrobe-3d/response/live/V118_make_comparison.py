#!/usr/bin/env python3
"""Build labelled concept and exact authored/fail-closed review sheets for V118."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw


if len(sys.argv) != 4:
    raise SystemExit("usage: V118_make_comparison.py concept.png visual-dir evidence-dir")
concept_path, visual_dir, evidence_dir = map(Path, sys.argv[1:])
evidence_dir.mkdir(parents=True, exist_ok=True)


def labelled(path: Path, label: str, width: int = 480) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image.thumbnail((width, 500))
    canvas = Image.new("RGB", (width, image.height + 38), (28, 29, 32))
    canvas.paste(image, ((width - image.width) // 2, 38))
    ImageDraw.Draw(canvas).text((12, 12), label, fill=(245, 245, 245))
    return canvas


names = [
    ("neutral-front.jpg", "Exact GLB · rest front"),
    ("neutral-quarter.jpg", "Exact GLB · rest quarter"),
    ("neutral-rear.jpg", "Exact GLB · rest rear"),
    ("turn-front-authored.jpg", "Authored zip turn · front"),
    ("turn-front-failclosed.jpg", "Fail-closed no-op · same camera"),
    ("turn-quarter.jpg", "Authored zip turn · quarter"),
    ("turn-point-boot-close.jpg", "Patent point / tall boot close"),
    ("turn-zip-close.jpg", "Zip teeth / mechanical arm close"),
]
tiles = [labelled(visual_dir / name, label) for name, label in names]
row_height = max(tile.height for tile in tiles)
sheet = Image.new("RGB", (480 * 4, row_height * 2), (25, 26, 29))
for index, tile in enumerate(tiles):
    sheet.paste(tile, ((index % 4) * 480, (index // 4) * row_height))
sheet.save(evidence_dir / "V118_authored_motion_montage.jpg", quality=92)

concept = Image.open(concept_path).convert("RGB")
concept.thumbnail((1440, 820))
comparison = Image.new("RGB", (1440, concept.height + row_height), (24, 25, 28))
comparison.paste(concept, ((1440 - concept.width) // 2, 0))
for index, tile in enumerate(tiles[:3]):
    comparison.paste(tile, (index * 480, concept.height))
comparison.save(evidence_dir / "V118_concept_comparison.jpg", quality=92)

result = {
    "id": "V118",
    "concept": str(concept_path),
    "concept_comparison": "V118_concept_comparison.jpg",
    "authored_motion_montage": "V118_authored_motion_montage.jpg",
    "live_pose": False,
    "identical_camera_pair": ["turn-front-authored.jpg", "turn-front-failclosed.jpg"],
    "review": [
        "The exact model retains the elf, black patent mini-dress, vertical silver zip, pale mechanical left arm, long ears, platinum bob, asymmetrical patent point, and tall platform boots.",
        "Compared with the concept, anatomy and body silhouette are substantially slimmer and more cartoon-like; face, hair and ears are simplified; patent dress folds, seams, zip hardware, mechanical-arm detail, platform-boot construction and materials are reduced.",
        "The second front view is an identical-camera fail-closed no-op, not accepted live response: all 46 skin joints are keyed in every embedded clip, so the existing ear-chain proposal cannot safely own visible geometry.",
    ],
    "limits": "Offline Blender Eevee proxy only; no accepted live response, Godot GPU, continuous collision, hardware performance, crowd, global, distance, portrait, or material-registry claim.",
}
(evidence_dir / "V118_visual_review.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, separators=(",", ":")))
