"""Build V125 exact-plate comparison and same-pose authored/live montage."""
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
for view in ["front", "quarter", "rear", "sleeve-close", "spring-close", "horn-vest-close"]:
    left = framed(visual / f"{view}-Authored.jpg", f"{view} · authored")
    right = framed(visual / f"{view}-Live.jpg", f"{view} · live")
    row = Image.new("RGB", (1120, 560))
    row.paste(left, (0, 0)); row.paste(right, (560, 0))
    rows.append(row)
montage = Image.new("RGB", (1120, 560 * len(rows)))
for i, row in enumerate(rows): montage.paste(row, (0, 560 * i))
montage.save(out / "V125_authored_live_montage.jpg", quality=94)

concept = framed(plate, "exact concept plate", (720, 720))
authored = framed(visual / "front-Authored.jpg", "exact-GLB authored proxy", (560, 720))
live = framed(visual / "front-Live.jpg", "exact-GLB live proxy", (560, 720))
comparison = Image.new("RGB", (1840, 720))
comparison.paste(concept, (0, 0)); comparison.paste(authored, (720, 0)); comparison.paste(live, (1280, 0))
comparison.save(out / "V125_concept_comparison.jpg", quality=94)

plate_sha = hashlib.sha256(plate.read_bytes()).hexdigest()
(out / "V125_visual_review.json").write_text(json.dumps({
    "id": "V125",
    "concept_sha256": plate_sha,
    "comparison": "Exact concept plate beside exact rigged-GLB authored/live offline proxy at one selected launch-action pose; authored/live use identical cameras.",
    "approval": "Response-only inspection evidence, not visual approval of the source model.",
    "observed_deviations": [
        "The rig keeps the concept's left saffron sleeve, black running suit, split long vest, silver horn plates and asymmetric spring-steel lower leg.",
        "The source silhouette is more compact and faceted than the concept, with simplified voile folds, vest seam work, facial modelling and horn-plate detail.",
        "The concept's rear view contradicts the front by switching the sleeve; the rig correctly follows the front and keeps saffron on the wearer's left.",
        "The offline proxy does not reproduce engine alpha sorting, fabric translucency, wetness, frozen-state shading or target-renderer effects."
    ],
    "review_targets": [
        "saffron sleeve against left inner arm, fitted torso and vest panels",
        "sleeve sweep relative to both horns and raised collar",
        "animator-owned spring leaves, socket, axle and left shoe",
        "right ankle extension during the first two launch strides"
    ],
    "scope_limit": "Response-only offline evidence; no Godot GPU, continuous collision, physical spring load, client or hardware-performance claim."
}, indent=2) + "\n")
