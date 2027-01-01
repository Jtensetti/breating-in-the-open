"""Build V202 exact-plate comparison and same-pose authored/live montage."""
from pathlib import Path
import hashlib, json, sys
from PIL import Image, ImageDraw

visual, plate, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)

def framed(path, label, size=(560, 560)):
    image = Image.open(path).convert("RGB")
    image.thumbnail((size[0], size[1] - 42))
    canvas = Image.new("RGB", size, (27, 29, 34))
    canvas.paste(image, ((size[0] - image.width) // 2, 38 + (size[1] - 38 - image.height) // 2))
    ImageDraw.Draw(canvas).text((14, 12), label, fill=(240, 240, 240))
    return canvas

rows = []
for view in ["front", "quarter", "rear", "left-pearl-close", "right-pearl-close", "tail-arch-close"]:
    left = framed(visual / f"{view}-Authored.jpg", f"{view} · authored")
    right = framed(visual / f"{view}-Live.jpg", f"{view} · live")
    row = Image.new("RGB", (1120, 560))
    row.paste(left, (0, 0)); row.paste(right, (560, 0))
    rows.append(row)
montage = Image.new("RGB", (1120, 560 * len(rows)))
for i, row in enumerate(rows): montage.paste(row, (0, 560 * i))
montage.save(out / "V202_authored_live_montage.jpg", quality=94)

concept = framed(plate, "exact concept plate", (720, 720))
authored = framed(visual / "front-Authored.jpg", "exact-GLB authored proxy", (560, 720))
live = framed(visual / "front-Live.jpg", "exact-GLB live proxy", (560, 720))
comparison = Image.new("RGB", (1840, 720))
comparison.paste(concept, (0, 0)); comparison.paste(authored, (720, 0)); comparison.paste(live, (1280, 0))
comparison.save(out / "V202_concept_comparison.jpg", quality=94)

plate_sha = hashlib.sha256(plate.read_bytes()).hexdigest()
(out / "V202_visual_review.json").write_text(json.dumps({
    "id": "V202",
    "concept_sha256": plate_sha,
    "comparison": "Exact concept plate beside exact rigged-GLB authored/live offline proxy at one selected wedding-curl pose; authored/live use identical cameras.",
    "approval": "Response-only inspection evidence, not visual approval of the source model.",
    "observed_deviations": [
        "The rig keeps the paired gold cap spirals, hanging pearls, deep blue coat, cream breeches, floral side panels and scalloped tail arch from the concept.",
        "The source face, floral embroidery, pearl spacing and coat folds are more compact and faceted than the painted concept plate.",
        "The response changes only the hanging pearls; the gold cap spirals, head carrier, scalloped arch and authored tail curl remain unchanged.",
        "The offline proxy does not reproduce engine alpha sorting, fabric translucency, wetness, frozen-state shading or target-renderer effects."
    ],
    "review_targets": [
        "left and right pearl clearance against cheek, eye, cap and gold spiral",
        "paired gold spiral rigidity at the shared authored/live pose",
        "animator-owned tail curl under the scalloped back arch",
        "pearl response under wet, frozen, thaw and signed carrier motion"
    ],
    "scope_limit": "Response-only offline evidence; no Godot GPU, continuous collision, physical spring load, client or hardware-performance claim."
}, indent=2) + "\n")
