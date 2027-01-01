#!/usr/bin/env python3
"""Build compact review sheets from hash-bound existing V119 source evidence."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from PIL import Image, ImageDraw

if len(sys.argv) != 3:
    raise SystemExit("usage: V119_make_comparison.py REPO_ROOT EVIDENCE_DIR")
root, evidence = map(Path, sys.argv[1:])
evidence.mkdir(parents=True, exist_ok=True)
concept = root / "design/veyr-wardrobe/images/skeld-watch/V119.png"
render = root / "design/veyr-wardrobe-3d/renders/V119.png"
pose = root / "design/veyr-wardrobe-3d/production/poses/V119.png"

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def tile(path, label, size=(640, 640)):
    image = Image.open(path).convert("RGB")
    image.thumbnail((size[0], size[1] - 42))
    canvas = Image.new("RGB", size, (25, 26, 29))
    canvas.paste(image, ((size[0] - image.width)//2, 42 + (size[1] - 42 - image.height)//2))
    ImageDraw.Draw(canvas).text((12, 14), label, fill=(245, 245, 245))
    return canvas

comparison = Image.new("RGB", (1280, 640), (24, 25, 28))
comparison.paste(tile(concept, "Concept plate · V119"), (0, 0))
comparison.paste(tile(render, "Exact source render · V119"), (640, 0))
comparison.save(evidence / "V119_concept_comparison.jpg", quality=88, optimize=True)

montage = Image.new("RGB", (1280, 640), (24, 25, 28))
montage.paste(tile(render, "Exact source model sheet"), (0, 0))
montage.paste(tile(pose, "Exact authored spread-to-tuck sheet"), (640, 0))
montage.save(evidence / "V119_authored_motion_montage.jpg", quality=88, optimize=True)

record = {
    "id": "V119", "live_pose": False, "same_source_glb": True,
    "inputs": {"concept": {"path": concept.relative_to(root).as_posix(), "sha256": sha(concept)}, "render": {"path": render.relative_to(root).as_posix(), "sha256": sha(render)}, "authored_pose": {"path": pose.relative_to(root).as_posix(), "sha256": sha(pose)}},
    "outputs": ["V119_concept_comparison.jpg", "V119_authored_motion_montage.jpg"],
    "review": [
        "The exact model preserves the Wingfolk woman's dark hair and long plait, antennae, translucent amber wings, black halter with orange ties, paired red pouches, white shorts, thigh straps, knee brace, and shoes.",
        "Compared with the concept, the source is substantially more cartoon-like and simplified in anatomy, face, hair and plait, antennae, wing membrane and vein detail, halter construction, pouches, shorts, straps, brace, shoes, and material wear.",
        "The existing authored sheet is retained as the exact-source motion reference. No authored/live identical-camera pair is produced because no legitimate live-owned chain exists; fabricating one would mislabel animator-owned motion as live response.",
    ],
    "limits": "Existing offline source evidence only; no new live pose, Godot GPU, continuous collision, hardware performance, or global acceptance claim."
}
(evidence / "V119_visual_review.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, separators=(",", ":")))
