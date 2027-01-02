"""Set UV bounds and ground contact after Blender decimation.

Run on the four finished motion copies after a rebuild. No retargeting,
vertex welding, reordering or edits to the packed wing texture.
"""
import json
import struct
import sys
from pathlib import Path

from validate_rig import Glb


def seat_sole(glb, body, plate):
    # Residual gaps from the full, imported boot mesh after fitting. Apply
    # one constant correction to every clip, preserving stride and lift.
    lifts = {'V103': .000214, 'V403': .001063}
    if plate not in lifts:
        return
    edited = set()
    for anim in glb.get('animations'):
        for channel in anim['channels']:
            target = channel['target']
            if target['path'] != 'translation' or glb.get('nodes')[target['node']]['name'] != 'hips':
                continue
            idx = anim['samplers'][channel['sampler']]['output']
            if idx in edited:
                continue
            edited.add(idx)
            acc = glb.get('accessors')[idx]
            view = glb.get('bufferViews')[acc['bufferView']]
            if (acc['componentType'], acc['type']) != (5126, 'VEC3') or 'max' in acc or 'min' in acc:
                raise ValueError('Expected Blender translation track')
            start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
            for i, (_, y, _) in enumerate(glb.accessor(idx)):
                struct.pack_into('<f', body, start + i * view.get('byteStride', 12) + 4, y + lifts[plate])
    if not edited:
        raise ValueError('Missing pelvis track')


def repair(path):
    glb = Glb(path)
    body = bytearray(glb.bin)
    old = path.read_bytes()
    pieces = 0
    removed = 0
    for mesh in glb.get('meshes'):
        for primitive in mesh['primitives']:
            attrs = primitive['attributes']
            uv_index = attrs['TEXCOORD_0']
            uv = glb.accessor(uv_index)
            if any(not 0 <= t <= 1 for pair in uv for t in pair):
                mat = glb.get('materials')[primitive['material']]
                if mat['name'] != 'Dyed surfaces' or 'Texture' in repr(mat):
                    raise ValueError(f'Inspect UVs on {mesh["name"]} manually')
                acc = glb.get('accessors')[uv_index]
                view = glb.get('bufferViews')[acc['bufferView']]
                if (acc['componentType'], acc['type']) != (5126, 'VEC2') or 'max' in acc or 'min' in acc:
                    raise ValueError('Expected Blender float UV coordinates')
                start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
                for i, (u, v) in enumerate(uv):
                    # Inset the whole primitive to keep the UV triangles similar.
                    a, b = .00025 + .9995 * u, .00025 + .9995 * v
                    if not (0 <= a <= 1 and 0 <= b <= 1):
                        raise ValueError('UV excursion too large')
                    struct.pack_into('<ff', body, start + i * view.get('byteStride', 8), a, b)
                pieces += 1
            if mesh['name'] != 'Left crescent hand':
                continue
            # A normal split left a sliver with two coincident corners.
            # Only discard faces whose corners coincide in every skinned pose.
            keys = list(zip(*(glb.accessor(attrs[k]) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0'))))
            idx = primitive['indices']
            tri = [j for j, in glb.accessor(idx)]
            keep = []
            for i in range(0, len(tri), 3):
                face = tri[i:i+3]
                if len({keys[j] for j in face}) == 3:
                    keep.extend(face)
            if keep != tri:
                acc = glb.get('accessors')[idx]
                view = glb.get('bufferViews')[acc['bufferView']]
                if ('targets' in primitive or acc['componentType'] != 5123 or 'byteStride' in view
                        or len(tri) - len(keep) != 3 or set(tri) != set(keep)):
                    raise ValueError('Unexpected hand topology')
                start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
                struct.pack_into('<%dH' % len(keep), body, start, *keep)
                acc['count'] = len(keep)
                removed += 1

    # Blender may also rebuild with compliant UVs. Record the correction
    # explicitly, so a second invocation can never accumulate an offset.
    shifted = False
    if path.stem in ('V103', 'V403'):
        extra = glb.json['asset'].setdefault('extras', {})
        if not extra.get('trimSoleFitted'):
            seat_sole(glb, body, path.stem)
            extra['trimSoleFitted'] = True
            shifted = True
    if pieces or removed or shifted:
        meta = json.dumps(glb.json, ensure_ascii=False, separators=(',', ':')).encode()
        meta += b' ' * (-len(meta) % 4)
        buf = struct.pack('<4sII', b'glTF', 2, 28 + len(meta) + len(body))
        buf += struct.pack('<I4s', len(meta), b'JSON') + meta
        buf += struct.pack('<I4s', len(body), b'BIN\0') + body
        if not removed and not shifted:
            # Leave the original header, JSON formatting and padding untouched.
            buf = old[:-len(body)] + body
        path.write_bytes(buf)
    print(path.stem, pieces, 'UV insets,', removed, 'zero-area faces removed')


if __name__ == '__main__':
    for plate in sys.argv[1:] or ('V103', 'V221', 'V403', 'V412'):
        if plate not in ('V103', 'V221', 'V403', 'V412'):
            raise SystemExit('Only for the four fitted motion exports')
        repair(Path(__file__).resolve().parents[1]/'rigged'/(plate+'.glb'))
