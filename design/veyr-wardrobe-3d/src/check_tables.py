"""Measure seat and service clearance on the exported Salt Hoof actions, in metres.

The volumes are dressing guides for the studio. They are excluded from the GLBs.
"""
import json
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import setup, render, look
from form import _material

ROOT = HERE.parent
OUTPUT = ROOT / 'production' / 'poses'
PROPS = {
    'V115': [('Headrest', (0, .35, 1.27), (.42, .06, .30)),
             ('Seat', (0, -.01, .38), (.46, .32, .06))],
    'V315': [('Bench left', (.25, .025, .38), (.15, .23, .06)),
             ('Bench right', (-.25, .025, .38), (.15, .23, .06)),
             ('Bench front', (0, -.054, .38), (.35, .072, .06)),
             ('West platter', (-.42, -.55, .66), (.265, .265, .024)),
             ('East platter', (.42, -.55, .66), (.265, .265, .024))],
    'V415': [('Chair seat', (-.54, -.52, .435), (.43, .40, .05)),
             ('Chair back', (-.54, -.73, .73), (.43, .05, .59))]}


def volume(o):
    vertices = [o.matrix_world @ v.co for v in o.data.vertices]
    faces = [t.vertices[:] for t in o.data.loop_triangles]
    return BVHTree.FromPolygons(vertices, faces, all_triangles=True), vertices


def inspect(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig, = [o for o in scene.objects if o.type == 'ARMATURE']
    objects = [o for o in scene.objects if o.type == 'MESH' and o.find_armature() == rig]
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    anim, = [a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action = anim
    rig.animation_data.action_slot = anim.slots[0]
    props = {}
    geometry = {}
    for name, pos, size in PROPS[code]:
        if 'platter' in name:
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=size[0]/2, depth=size[2], location=pos)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
            bpy.context.object.dimensions = size
        item = bpy.context.object
        item.name = name
        item.data.materials.append(_material('dfba73' if 'platter' in name else '67372d'))
        bpy.context.view_layer.update()
        props[name] = volume(item)[0]
        geometry[name] = dict(centre=pos, dimensions=size)
    last = round(anim.frame_range[1])
    hits = {name: {} for name in props}
    margins = {}
    for frame in range(last+1):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        for o in objects:
            mesh, verts = volume(o.evaluated_get(graph))
            for name, target in props.items():
                overlaps = target.overlap(mesh)
                if overlaps:
                    hits[name].setdefault(o.name, []).append([frame, len(overlaps)])
                if name == 'Headrest' and o.name == 'Padded hood':
                    gap = min(.32-v.y for v in verts)
                elif 'platter' in name and ('paw' in o.name or 'sleeves' in o.name):
                    x, y, _ = geometry[name]['centre']
                    above = [v.z-.672 for v in verts if (v.x-x)**2+(v.y-y)**2 < .1325**2]
                    if not above:
                        continue
                    gap = min(above)
                else:
                    continue
                key = o.name+' over '+name
                margins[key] = min(margins.get(key, (1e6, None)), (round(gap*1000, 2), frame))
    print('FIT', code, {k: {o: len(f) for o, f in v.items()} for k, v in hits.items()}, margins, flush=True)
    if code == 'V315' and '--measure' not in sys.argv:
        scene.frame_set(32)
        setup(900, 1080, 2.12, .87, .1, 24)
        scene.camera.location = (3.4, -10, 3.6)
        look(scene.camera, (0, -.1, .84))
        for light in bpy.data.lights:
            light.energy *= .075
        scene.world.node_tree.nodes.get('Background').inputs[1].default_value = .035
        for sign in (-1, 1):
            bpy.ops.object.light_add(type='POINT', location=(sign*.26, -.64, 1.06))
            light = bpy.context.object.data
            light.energy = 9
            light.color = (1, .48, .16)
            light.shadow_soft_size = .037
        render(OUTPUT/'V315-candle.png')
    return dict(action=anim.name, frames=last+1, props_m=geometry, intersections=hits,
                vertex_gap_mm_and_frame=margins)


if __name__ == '__main__':
    data = {code: inspect(code) for code in PROPS}
    (OUTPUT/'tables.json').write_text(json.dumps(data, indent=2)+'\n')
    if any(v for r in data.values() for v in r['intersections'].values()):
        raise RuntimeError('Contact with studio props')
