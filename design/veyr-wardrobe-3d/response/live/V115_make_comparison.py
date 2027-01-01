"""Build V115 exact-plate comparison and same-pose authored/live montage."""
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
for view in ["front", "quarter", "rear", "ear-close", "hood-goggle-close", "brush-jacket-close"]:
    left = framed(visual / f"{view}-Authored.jpg", f"{view} · authored")
    right = framed(visual / f"{view}-Live.jpg", f"{view} · live")
    row = Image.new("RGB", (1120, 560))
    row.paste(left, (0, 0)); row.paste(right, (560, 0))
    rows.append(row)
montage = Image.new("RGB", (1120, 560 * len(rows)))
for i, row in enumerate(rows): montage.paste(row, (0, 560 * i))
montage.save(out / "V115_authored_live_montage.jpg", quality=94)

concept = framed(plate, "exact concept plate", (720, 720))
authored = framed(visual / "front-Authored.jpg", "exact-GLB authored proxy", (560, 720))
live = framed(visual / "front-Live.jpg", "exact-GLB live proxy", (560, 720))
comparison = Image.new("RGB", (1840, 720))
comparison.paste(concept, (0, 0)); comparison.paste(authored, (720, 0)); comparison.paste(live, (1280, 0))
comparison.save(out / "V115_concept_comparison.jpg", quality=94)

plate_sha = hashlib.sha256(plate.read_bytes()).hexdigest()
(out / "V115_visual_review.json").write_text(json.dumps({
    "id": "V115",
    "concept_sha256": plate_sha,
    "comparison": "Exact concept plate beside exact rigged-GLB authored/live offline proxy at one selected drive-action pose; authored/live use identical cameras.",
    "approval": "Response-only inspection evidence, not visual approval of the source model.",
    "observed_deviations": [
        "The source model is substantially more compact, faceted and toy-like than the tall, naturalistic fox anatomy on the concept plate.",
        "The lime jacket retains the faction colour and split short hem, but the concept's fabric bulk, diagonal closure, seam work, pocket construction and pink/black panel tailoring are simplified.",
        "Goggles, knee guards, boots, paw shapes and hood padding are present but use coarse geometry and reduced material/fabric detail.",
        "The brush preserves the orange/white division but lacks the concept's dense tapered fur volume and fibre direction.",
        "The offline proxy does not reproduce groomed fur, snow/wetness shading, translucent lenses or engine shader effects."
    ],
    "review_targets": [
        "ear-tip motion against guard hair and goggles",
        "deep hood and goggle envelope during shoulder glance",
        "split jacket hem above the animator-owned brush",
        "seated silhouette and rear brush clearance"
    ],
    "headrest_limit": "The GLB contains a Seat control but no headrest mesh, so hood-to-headrest clearance is not measurable from these bytes."
}, indent=2) + "\n")
