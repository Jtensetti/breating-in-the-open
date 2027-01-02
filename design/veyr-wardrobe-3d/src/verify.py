"""Reopen the original models and check the saved data without changing any files.

Run from the studio directory with Blender 4.3:
    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/verify.py
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy


STUDIO = Path(__file__).resolve().parents[1]
CODES = {r["id"] for r in json.loads((STUDIO/"production"/"plates.json").read_text(encoding="utf-8"))}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(record):
    code = record["code"]
    path = STUDIO / "blend" / (code + ".blend")
    require(path.is_file(), f"Missing {path.name}")
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    require("FINISHED" in result and Path(bpy.data.filepath).resolve() == path,
            f"Could not open {path.name}")
    bpy.context.view_layer.update()
    scene = bpy.context.scene

    # Check data blocks even if they are hidden or unused in the active view.
    images = [im.name for im in bpy.data.images if im.type not in {"RENDER_RESULT", "COMPOSITING"}]
    if code in {'S103','S303'}:
        # The four membranes share exactly one generated RGBA vein atlas.
        # The hash binds it to the packed PNG produced by finish_v303.membranes.
        require(images == ['Amber tracery'], f"Missing atlas or unexpected images {images}")
        image = bpy.data.images[images[0]]
        require(image.packed_file and not image.filepath and tuple(image.size) == (256, 1024),
                "Vein atlas must be packed with no external path")
        require(hashlib.sha256(image.packed_file.data).hexdigest() ==
                "4c184137bb02c89e8490f5c9cbe59cb8a7109533ab2f81257137e80739e06e29",
                "Amber vein atlas content changed")
    else:
        require(not images, f"Unexpected images {images}")
    require(not bpy.data.libraries, "The model uses linked libraries")
    paths = [p for p in bpy.utils.blend_paths(absolute=True, packed=True) if p]
    require(not paths, f"External dependencies {paths}")

    roots = [o for o in bpy.data.objects if o.type == "EMPTY" or "plate" in o]
    require(len(roots) == 1, f"Expected one asset root, found {[o.name for o in roots]}")
    root = roots[0]
    require(root.name == code and root.get("plate") == code and root.get("title") == record["title"],
            "Root name, plate ID or title disagrees with catalogue")
    require(root.type == "EMPTY" and root.parent is None and root.name in scene.objects,
            "The asset root must be a top-level empty in the active scene")
    parts = list(root.children)
    actual = sorted(o.name for o in parts)
    expected = sorted(record["sections"])
    require(actual and actual == expected,
            f"Section mismatch, missing {sorted(set(expected)-set(actual))}, "
            f"unexpected {sorted(set(actual)-set(expected))}")
    extras = [o.name for o in bpy.data.objects if o.type == "MESH" and
              o.parent != root and o.name != "Seamless stone"]
    require(not extras, f"Meshes outside the asset {extras}")
    require(len({o.data for o in parts}) == len(parts), "Some sections share mesh data")

    cam = scene.camera
    require(cam and cam.type == "CAMERA" and cam.name in scene.objects and not cam.hide_render,
            "The scene has no active render camera")
    render = scene.render
    projection = cam.calc_matrix_camera(
        bpy.context.evaluated_depsgraph_get(),
        x=render.resolution_x, y=render.resolution_y,
        scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y)
    view = projection @ cam.matrix_world.inverted()
    lo, hi = math.inf, -math.inf
    triangles = 0
    for part in parts:
        name = part.name
        require(part.type == "MESH" and part.is_editable and part.data.is_editable,
                f"{name} must be an editable mesh")
        require(name in scene.objects and part.visible_get() and not part.hide_render,
                f"{name} is missing from the scene or hidden")
        mesh = part.data
        mesh.calc_loop_triangles()
        require(len(mesh.loop_triangles) > 0, f"{name} has no faces")
        triangles += len(mesh.loop_triangles)
        # World-space vertices account for section origins and transforms.
        world = part.matrix_world
        for vertex in mesh.vertices:
            p = world @ vertex.co
            lo, hi = min(lo, p.z), max(hi, p.z)
            x, y, z, w = view @ p.to_4d()
            if not (w > 0 and abs(x) <= w and abs(y) <= w and abs(z) <= w):
                raise ValueError(f"{name} has geometry outside the camera frame or clip planes")
    require(triangles == record["triangles"],
            f"Found {triangles} triangles, expected {record['triangles']}")
    scale = scene.unit_settings.scale_length
    height = (hi - lo) * scale
    require(abs(lo * scale) <= 1e-5, f"Lowest point is at {lo * scale:.7f} m")
    # Catalogue heights are rounded to the nearest 0.0001 m.
    require(abs(height - record["height_m"]) <= 0.000051,
            f"Height is {height:.6f} m, expected {record['height_m']} m")
    print(f"PASS {code} | {len(parts)} meshes | {triangles} triangles | {height:.4f} m", flush=True)


def main():
    records = json.loads((STUDIO / "catalog.json").read_text(encoding="utf-8"))
    available={r["code"] for r in records}
    require(available and available<=CODES and len(records)==len(available), "Invalid catalogue IDs")
    if "--" in sys.argv:
        selected=set(sys.argv[sys.argv.index("--")+1:])
        require(selected and selected<=available, "Unregistered selection")
        records=[r for r in records if r["code"] in selected]
    failures = []
    for record in records:
        try:
            verify(record)
        except Exception as exc:
            failures.append(record["code"])
            print(f"FAIL {record['code']} | {exc}", file=sys.stderr, flush=True)
    require(not failures, f"Failed models {failures}")
    print(f"Verified {len(records)} Blender files.", flush=True)


if __name__ == "__main__":
    main()
