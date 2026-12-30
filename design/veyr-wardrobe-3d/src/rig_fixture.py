"""Export a crudely rigged copy of a static study, to test the exporter, validate_rig.py and rig_smoke.gd.

    blender -b --factory-startup --python-exit-code 1 -P src/rig_fixture.py -- blend/V108.blend /tmp/rigged [fault]

The source .blend is never saved. This is a test fixture, not finished weighting or animation.
Optional fault: "unweighted" leaves ten vertices without weights, "still" exports a walk with constant keys.
"""
from math import radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import intersect_point_line

# name, parent, head and tail as fractions of figure height (Z up, facing -Y, character's left is +X)
BONES = [("hips", None, (0, 0, .48), (0, 0, .58)), ("chest", "hips", (0, 0, .58), (0, 0, .80)),
         ("head", "chest", (0, 0, .80), (0, 0, 1))]
for side, x in (("L", 1), ("R", -1)):
    BONES += [("arm." + side, "chest", (x * .11, 0, .76), (x * .16, 0, .60)),
              ("forearm." + side, "arm." + side, (x * .16, 0, .60), (x * .18, 0, .42)),
              ("thigh." + side, "hips", (x * .06, 0, .47), (x * .07, 0, .26)),
              ("shin." + side, "thigh." + side, (x * .07, 0, .26), (x * .07, 0, .02))]
TURN = 1  # local Y runs along the bone, so this is yaw on the vertical hips bone


def gait(leg, knee, arm):
    clip = {}
    for side, phase in (("L", 0), ("R", .5)):
        wave = lambda size, lead=0, floor=None: [
            max(size * sin(tau * (i / 8 + phase + lead)), -999 if floor is None else floor) for i in range(9)]
        clip["thigh." + side], clip["shin." + side] = (0, wave(leg)), (0, wave(-knee, .25, -knee))
        clip["arm." + side] = 0, wave(-arm)
    return clip


def clips(plate, still):
    return {"idle-loop": {"chest": (0, [0, 2, 0]), "head": (0, [0, -2, 0])},
            "walk-loop": {"chest": (0, [3, 3, 3])} if still else gait(24, 20, 16), "run-loop": gait(42, 55, 38),
            "turn": {"hips": (TURN, [0, 45, 90]), "thigh.L": (0, [0, 20, 0]), "thigh.R": (0, [0, -20, 0])},
            f"action_{plate.lower()}_reach": {"arm.R": (0, [0, 70, 0]), "forearm.R": (0, [0, 60, 0])}}


def armature(root, parts, height):
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    root.users_collection[0].objects.link(rig)
    rig.parent = root
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, parent, head, tail in BONES:
        bone = rig.data.edit_bones.new(name)
        bone.head, bone.tail = Vector(head) * height, Vector(tail) * height
        bone.parent = rig.data.edit_bones.get(parent) if parent else None
    bpy.ops.object.mode_set(mode="OBJECT")
    spans = [(name, Vector(h) * height, Vector(t) * height) for name, _, h, t in BONES]
    for part in parts:
        groups = {name: part.vertex_groups.new(name=name) for name, _, _ in spans}
        for v in part.data.vertices:
            p, near = part.matrix_world @ v.co, []
            for name, a, b in spans:
                foot, f = intersect_point_line(p, a, b)
                near.append(((p - (a if f < 0 else b if f > 1 else foot)).length + 1e-4, name))
            near = sorted(near)[:2]
            total = sum(d ** -4 for d, _ in near)
            for d, name in near:
                groups[name].add([v.index], d ** -4 / total, "REPLACE")
        world = part.matrix_world.copy()
        part.parent = rig
        part.matrix_world = world
        part.modifiers.new("Rig", "ARMATURE").object = rig
    return rig


def animate(rig, plate, still):
    for bone in rig.pose.bones:
        bone.rotation_mode = "XYZ"
    rig.animation_data_create()
    for name, motion in clips(plate, still).items():
        rig.animation_data.action = bpy.data.actions.new(name)
        rig.animation_data.action.use_fake_user = True
        for bone, (axis, angles) in motion.items():
            for i, angle in enumerate(angles):
                turn = [0, 0, 0]
                turn[axis] = radians(angle)
                rig.pose.bones[bone].rotation_euler = turn
                rig.pose.bones[bone].keyframe_insert("rotation_euler", frame=i * 24 // (len(angles) - 1))
            rig.pose.bones[bone].rotation_euler = 0, 0, 0


def main(source, folder, fault=""):
    if fault not in ("", "unweighted", "still"):
        raise SystemExit(f"Unknown fault {fault}")
    bpy.ops.wm.open_mainfile(filepath=str(Path(source).resolve()), load_ui=False, use_scripts=False)
    root = next(o for o in bpy.data.objects if "plate" in o)
    parts = [o for o in root.children if o.type == "MESH"]
    height = max((o.matrix_world @ v.co).z for o in parts for v in o.data.vertices)
    rig = armature(root, parts, height)
    if fault == "unweighted":
        for group in parts[0].vertex_groups:
            group.remove(range(10))
    animate(rig, root["plate"], fault == "still")
    for o in bpy.context.view_layer.objects:
        o.select_set(o in [root, rig] + parts)
    Path(folder).mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(Path(folder).resolve() / f"{root['plate']}.glb"), export_format="GLB", use_selection=True,
        export_yup=True, export_extras=True, export_cameras=False, export_lights=False, export_skins=True,
        export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1:])
