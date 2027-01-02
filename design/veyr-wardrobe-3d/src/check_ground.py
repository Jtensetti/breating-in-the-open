"""Measure the lowest deformed vertex across whole GLBs including shoes, fur and trim."""
import hashlib
import json
import sys
from pathlib import Path
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def measure(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig, = [o for o in scene.objects if o.type == 'ARMATURE']
    objects = [o for o in scene.objects if o.type == 'MESH' and o.find_armature() == rig]
    assert objects
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    buffers = {o.name: np.empty(len(o.data.vertices)*3, np.float32) for o in objects}
    report = {}
    for a in sorted(bpy.data.actions, key=lambda a:a.name):
        rig.animation_data.action = a
        rig.animation_data.action_slot = a.slots[0]
        end = round(a.frame_range[1])
        lowest = (float('inf'), '', 0)
        for frame in sorted(set(range(0, end+1, 2)) | {end}):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            for original in objects:
                o = original.evaluated_get(graph)
                buffer = buffers[original.name]
                o.data.vertices.foreach_get('co', buffer)
                m = o.matrix_world[2]
                z = buffer[0::3]*m[0] + buffer[1::3]*m[1] + buffer[2::3]*m[2] + m[3]
                assert np.isfinite(z).all()
                lowest = min(lowest, (float(z.min()), original.name, frame))
        report[a.name] = dict(min_mm=round(lowest[0]*1000, 3), part=lowest[1], frame=lowest[2])
    assert len(report) == 5
    return report


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('codes', nargs='*')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    output = {}
    codes = args.codes or sorted(p.stem for p in (ROOT/'rigged').glob('*.glb'))
    if not codes:
        raise ValueError('No rigs found')
    for code in codes:
        source = ROOT/'rigged'/(code+'.glb')
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        result = dict(id=code, clips=measure(code), sha256=digest)
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise RuntimeError('Rig changed during the ground check for '+code)
        output[code] = result
        print('GROUND', json.dumps(result), flush=True)
    if args.json:
        args.json.write_text(json.dumps(output, sort_keys=True, indent=2)+'\n')
