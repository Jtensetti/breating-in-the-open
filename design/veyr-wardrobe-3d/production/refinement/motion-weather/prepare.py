"""Generate the surface roster from verified Motion 03 GLBs. No mesh edits."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import numpy as np


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('out', type=Path)
    p.add_argument('--root', type=Path, default=Path.cwd())
    p.add_argument('--motion', type=Path)
    p.add_argument('--partitions', type=Path, help='optional sibling motion-materials output')
    args = p.parse_args()
    root = args.root
    motion = args.motion or root / 'portrait/motion'
    sys.path.insert(0, str(root / 'materials'))
    from build_library import load_glb, accessor
    profiles = json.loads((root / 'materials/profiles.json').read_text())['profiles']
    builds = json.loads((motion / 'build.json').read_text())
    assert len(builds) == 213
    parts = {}
    if args.partitions:
        parts = json.loads((args.partitions / 'build.json').read_text())['actors']
        assert len(parts) == 42 and set(parts) <= set(builds)
    rows, pigments, sources = {}, {}, Counter()
    for code, build in builds.items():
        mixed = code in parts
        directory = args.partitions if mixed else motion
        doc, buf, digest = load_glb(directory / 'rigged' / (code + '.glb'))
        if mixed:
            assert parts[code]['motion_sha256'] == build['sha256']
            assert parts[code]['output_sha256'] == digest
        else:
            assert digest == build['sha256']
        assert len(doc['animations']) == 10
        nodes = {}
        for node in doc['nodes']:
            if 'mesh' not in node:
                continue
            name = node['name'].replace('.', '_')
            assert name not in nodes
            surfaces = []
            for part in doc['meshes'][node['mesh']]['primitives']:
                mat = doc['materials'][part['material']]
                label = mat['name']
                family = None
                if label.startswith('Veyr painted '):
                    family = label[len('Veyr painted '):]
                    assert set(mat) == {'doubleSided', 'name', 'pbrMetallicRoughness'}
                    assert mat['pbrMetallicRoughness']['roughnessFactor'] == profiles[family]['roughness']
                    assert mat['pbrMetallicRoughness']['metallicFactor'] == profiles[family]['metallic']
                elif code == 'V115':
                    if label in ('Sable and chalk', 'Winter brush') and 'gaze' not in name:
                        family = 'fur_fox'
                        assert mat['alphaMode'] == 'MASK' and mat['alphaCutoff'] == .45
                    elif label == 'Sulphur, carmine and leather':
                        family = ('leather' if 'boot' in name or 'working paw' in name else
                                  'hard_shell' if 'knee shield' in name else 'linen')
                elif code == 'V108' and label == 'V108 cold store':
                    family = 'fur_bear'
                    # Preserve the authored ORM atlas and limit the effect to the fur mask.
                    uv2 = accessor(doc, buf, part['attributes']['TEXCOORD_1'])
                    uv = accessor(doc, buf, part['attributes']['TEXCOORD_0'])
                    cell = np.floor(4*uv[:, 0]) + 4*np.floor(4*(1-uv[:, 1]))
                    assert np.count_nonzero(uv2[:, 1]) == 1409
                    assert np.all(cell[uv2[:, 1] > 0] == 5)
                    assert 'normalTexture' in mat and 'metallicRoughnessTexture' in mat['pbrMetallicRoughness']
                if family is None:
                    surfaces.append(None)
                    continue
                assert mat['doubleSided'] and {'COLOR_0', 'TEXCOORD_0'} <= part['attributes'].keys()
                pbr = mat['pbrMetallicRoughness']
                assert 'baseColorFactor' not in pbr
                tex = doc['textures'][pbr['baseColorTexture']['index']]
                image = doc['images'][tex['source']]
                v = doc['bufferViews'][image['bufferView']]
                start = v.get('byteOffset', 0)
                image_key = hashlib.sha256(buf[start:start+v['byteLength']]).hexdigest()
                # Authoring uses one identical pigment image per material name. This
                # is what makes sharing materials across independent actors safe.
                assert pigments.setdefault(label, image_key) == image_key
                surfaces.append([label, family, pbr.get('roughnessFactor', 1),
                                 pbr.get('metallicFactor', 1), mat.get('alphaCutoff', 0)])
                sources[family] += 1
            nodes[name] = surfaces
        assert any(row for slots in nodes.values() for row in slots), code
        rows[code] = dict(sha256=digest, meshes=nodes, mixed=mixed)
    document = dict(actors=rows, profiles=profiles, pigments=pigments)
    with args.out.open('x') as out:
        json.dump(document, out, sort_keys=True, separators=(',', ':'))
    print(len(rows), 'actors,', sum(sources.values()), 'selected surfaces', dict(sources))


if __name__ == '__main__':
    main()
