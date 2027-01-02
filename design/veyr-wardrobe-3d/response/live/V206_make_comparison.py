"""Build V206 exact-plate comparison and same-pose authored/live montage."""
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
for view in ["front", "quarter", "rear", "crest-close", "left-panel-close", "right-panel-close", "drops-close"]:
    left = framed(visual / f"{view}-Authored.jpg", f"{view} · authored")
    right = framed(visual / f"{view}-Live.jpg", f"{view} · live")
    row = Image.new("RGB", (1120, 560))
    row.paste(left, (0, 0)); row.paste(right, (560, 0))
    rows.append(row)
montage = Image.new("RGB", (1120, 560 * len(rows)))
for i, row in enumerate(rows): montage.paste(row, (0, 560 * i))
montage.save(out / "V206_authored_live_montage.jpg", quality=94)

concept = framed(plate, "exact concept plate", (720, 720))
authored = framed(visual / "front-Authored.jpg", "exact-GLB authored proxy", (560, 720))
live = framed(visual / "front-Live.jpg", "exact-GLB live proxy", (560, 720))
comparison = Image.new("RGB", (1840, 720))
comparison.paste(concept, (0, 0)); comparison.paste(authored, (720, 0)); comparison.paste(live, (1280, 0))
comparison.save(out / "V206_concept_comparison.jpg", quality=94)

plate_sha = hashlib.sha256(plate.read_bytes()).hexdigest()
(out / "V206_visual_review.json").write_text(json.dumps({
    "id": "V206",
    "concept_sha256": plate_sha,
    "comparison": "Exact concept plate beside exact rigged-GLB authored/live offline proxy at one selected rider-turn pose; authored/live use identical cameras.",
    "approval": "Response-only inspection evidence, not visual approval of the source model.",
    "observed_deviations": [
        "The rig keeps the tiered turquoise crown and crescent, long bill, red ruby drops, signal-yellow chest, stiff shoulders, copper-blue wings, split teal riding panels, layered tail and talons from the concept.",
        "The source crown lattice, face plumage, embroidery, individual feather edges and cloth folds are simplified and more faceted than the painted concept plate.",
        "The high crown and crescent sway together as one rigid crest unit; the two riding panels and ruby drops respond independently below the rigid shoulders.",
        "Wings, tail fans, rigid shoulder pieces, signal-yellow chest carrier and authored 180-degree rider turn remain animator-owned.",
        "The offline proxy does not reproduce engine alpha sorting, fabric translucency, wetness, frozen-state shading or target-renderer effects."
    ],
    "review_targets": [
        "high crest clearance against the head, bill, drops and nape feathers",
        "left and right riding-panel clearance against legs, wings, tail fans and opposite panel",
        "rigid shoulder, wing and tail ownership during the 180-degree rider turn",
        "ruby-drop and brocade response under wet, frozen, thaw and signed carrier motion"
    ],
    "scope_limit": "Response-only offline evidence; no Godot GPU, continuous collision, physical spring load, client or hardware-performance claim."
}, indent=2) + "\n")
