"""Audit the V112–V425 continuation (88 plates). Run from the 3D wardrobe root."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import numpy as np


def read(path):
    return json.loads(path.read_text())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect(path, tier, entry, queue, counts):
    code = path.stem
    doc, buf, sha = load_glb(path)
    assert sha == entry['sha256'], (code, tier, 'stale material binding')
    selected, stats, wings = {}, {}, {}
    labels = set()
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        name = node['name'].replace('.', '_')
        slots = doc['meshes'][node['mesh']]['primitives']
        bound = entry['meshes'][name]
        assert len(bound) == len(slots)
        for i, p in enumerate(slots):
            mat = doc['materials'][p['material']]
            label = mat['name']
            labels.add(label)
            assert label == bound[i][0]
            key = (tier, code, node['name'], i)
            status = bound[i][-1]
            if status in ('preserve-authored', 'unresolved-review', 'mixed-review'):
                item = queue.pop(key)
                assert item['source'] == label and item['policy'] == status
                counts[tier][status] += 1
            if label in ('Hardware', 'Dyed surfaces'):
                assert not mat.get('extensions') and mat.get('alphaMode', 'OPAQUE') == 'OPAQUE'
                assert 'baseColorTexture' not in mat['pbrMetallicRoughness']
                continue
            assert status == 'preserve-authored'
            assert selected.setdefault(label, mat) == mat
            a = p['attributes']
            tri = accessor(doc, buf, p['indices']).reshape(-1, 3)
            xyz = accessor(doc, buf, a['POSITION'])[tri].astype(float)
            areas = .5 * np.linalg.norm(np.cross(xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0]), axis=1)
            assert len(tri) and areas.sum() > 0
            stats.setdefault(label, [0, 0.])
            stats[label][0] += len(tri)
            stats[label][1] += float(areas.sum())
            if 'COLOR_0' in a:
                color = accessor(doc, buf, a['COLOR_0'])
                full = 1 if color.dtype.kind == 'f' else np.iinfo(color.dtype).max
                if color.shape[1] == 4:
                    assert np.all(color[:, 3] == full)
                if label == 'Amber membrane':
                    assert np.all(color == full)
            pbr = mat['pbrMetallicRoughness']
            if 'baseColorTexture' not in pbr:
                continue
            assert label == 'Amber membrane'
            texture = doc['textures'][pbr['baseColorTexture']['index']]
            image = doc['images'][texture['source']]
            view = doc['bufferViews'][image['bufferView']]
            start = view.get('byteOffset', 0)
            image_hash = digest(buf[start:start+view['byteLength']])
            assert image_hash == AMBER
            section = a.get('_SECTION')
            if section is None:
                regions = [(name, np.ones(len(tri), bool))]
            else:
                ids = accessor(doc, buf, section)[tri, 0]
                assert np.all(ids == ids[:, :1])
                names = json.loads(node['extras']['source_sections'])
                regions = [(names[str(int(j))], ids[:, 0] == j) for j in np.unique(ids)]
            uv = accessor(doc, buf, a['TEXCOORD_0'])[tri].astype(float)
            assert uv.min() >= -1e-6 and uv.max() <= 1.+1e-6
            u, v = uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0]
            det = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]
            for wing, keep in regions:
                signed = det[keep] * (-1 if wing.startswith('Left') else 1)
                assert signed.min() > 1e-6 and wing not in wings, (code, tier, wing)
                wings[wing] = round(float(signed.sum()) / 2, 6)
    if wings:
        assert len(wings) == 4
    for value in stats.values():
        value[1] = round(value[1], 6)
    return dict(sha=sha, labels=labels, selected=selected, stats=stats, wings=wings)


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('out', type=Path)
    p.add_argument('--root', type=Path, default=Path.cwd())
    args = p.parse_args()
    root = args.root
    sys.path.insert(0, str(root / 'materials'))
    global accessor, load_glb
    from build_library import accessor, load_glb
    selected = [f'V{group}{n:02d}' for group in range(1, 5) for n in range(1,26)
                if group > 1 or (n >= 12 and n != 21)]
    assert len(selected) == 88
    tiers = dict(close='rigged', **{'40m':'lod/40m','120m':'lod/120m'})
    bindings = {t: read(root / f'materials/bindings/{t}-V.json')['assets'] for t in tiers}
    queue = {(q['tier'],q['plate'],q['node'],q['surface']): q
             for q in read(root / 'materials/evidence/review-queue.json') if q['plate'] in selected}
    counts = {t:Counter() for t in tiers}
    hardware = {'40m':[], '120m':[]}
    details, hashes = {}, []
    for code in selected:
        rows = {t: inspect(root / folder / (code+'.glb'), t, bindings[t][code], queue, counts)
                for t, folder in tiers.items()}
        close = rows['close']
        for tier, row in rows.items():
            hashes.append([code, tier, row['sha']])
            assert row['selected'] == close['selected'], (code, tier, 'material definition')
            assert row['wings'].keys() == close['wings'].keys()
            if tier != 'close' and 'Hardware' in close['labels'] - row['labels']:
                hardware[tier].append(code)
        if close['selected']:
            details[code] = {t:dict(materials=r['stats'], wing_uv_area=r['wings']) for t,r in rows.items()}
    assert not queue
    report = dict(plates=len(selected), cuts=len(selected)*2,
                  source_digest=digest(json.dumps(hashes,separators=(',',':')).encode()),
                  counts=counts, preserved_actors=len(details), amber_png=AMBER, materials=details,
                  standard_hardware_absent=hardware,
                  method='Each materials entry gives triangle count and area in squared GLB units. Grouped geometry may differ. The exact authored material definitions, referenced membrane image bytes, wing sections, UV orientation, binding digests and queue entries are checked. Plain hardware can disappear during simplification. No renderer or animated appearance claim.')
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(counts, len(details), {t:len(v) for t,v in hardware.items()})


AMBER = '4c184137bb02c89e8490f5c9cbe59cb8a7109533ab2f81257137e80739e06e29'
if __name__ == '__main__':
    main()
