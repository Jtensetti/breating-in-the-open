#!/usr/bin/env python3
"""Build labelled concept and authored-motion review sheets for V116."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw


if len(sys.argv) != 4:
    raise SystemExit("usage: V116_make_comparison.py concept.png visual-dir evidence-dir")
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
    ("kneel-front.jpg", "Authored kneel · front"),
    ("kneel-quarter.jpg", "Authored kneel · quarter"),
    ("kneel-lamella-close.jpg", "Authored kneel · lamella close"),
]
tiles = [labelled(visual_dir / name, label) for name, label in names]
row_height = max(tile.height for tile in tiles)
sheet = Image.new("RGB", (480 * 3, row_height * 2), (25, 26, 29))
for index, tile in enumerate(tiles):
    sheet.paste(tile, ((index % 3) * 480, (index // 3) * row_height))
sheet.save(evidence_dir / "V116_authored_motion_montage.jpg", quality=94)

concept = Image.open(concept_path).convert("RGB")
concept.thumbnail((1440, 820))
comparison = Image.new("RGB", (1440, concept.height + row_height), (24, 25, 28))
comparison.paste(concept, ((1440 - concept.width) // 2, 0))
for index, tile in enumerate(tiles[:3]):
    comparison.paste(tile, (index * 480, concept.height))
comparison.save(evidence_dir / "V116_concept_comparison.jpg", quality=94)

result = {
    "id": "V116",
    "concept": str(concept_path),
    "concept_comparison": "V116_concept_comparison.jpg",
    "authored_motion_montage": "V116_authored_motion_montage.jpg",
    "live_pose": False,
    "review": [
        "The exact model preserves the white Bearfolk silhouette, amber visor, black high collar, faceted ivory breastplate, asymmetric shoulder armour, layered thigh plates, broad trousers, boots, and round tail.",
        "Compared with the concept, the model is substantially more faceted and simplified in face, fur direction, collar folds, plate wear, seams, fasteners, glove articulation, and layered armour thickness.",
        "The authored kneel keeps the bottom lamellar rows clear of boot geometry in all 129 sampled frames, but this sheet is not a live-response comparison because no legitimate live-owned chain exists.",
    ],
    "limits": "Offline Blender Eevee proxy only; no Godot GPU, continuous collision, hardware performance, or live-response acceptance claim.",
}
(evidence_dir / "V116_visual_review.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, separators=(",", ":")))
