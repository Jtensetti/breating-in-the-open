"""Rebind reviewed material boundaries to Motion 03 without dropping morphs.
Use an empty output directory outside the design checkout. Run with assertions enabled.
"""
import argparse
from collections import Counter, defaultdict, deque
from copy import deepcopy
import json
from pathlib import Path
import shutil
import struct
import sys

import numpy as np


def write_json(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + '\n')


def packed(doc, buf):
    buf += b'\0' * (-len(buf) % 4)
    doc['buffers'][0]['byteLength'] = len(buf)
    blob = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
    blob += b' ' * (-len(blob) % 4)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28 + len(blob) + len(buf), len(blob), b'JSON')
            + blob + struct.pack('<I4s', len(buf), b'BIN\0') + buf)


def append(doc, buf, source, values, target):
    values = np.ascontiguousarray(values)
    buf += b'\0' * (-len(buf) % 4)
    vi = len(doc['bufferViews'])
    doc['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=values.nbytes, target=target))
    buf.extend(values.tobytes())
    ac = dict(doc['accessors'][source], count=len(values), byteOffset=0, bufferView=vi)
    if 'min' in ac:
        ac['min'] = values.min(0).tolist()
    if 'max' in ac:
        ac['max'] = values.max(0).tolist()
    result = len(doc['accessors'])
    doc['accessors'].append(ac)
    return result


def mesh_map(doc):
    return {n['name']: doc['meshes'][n['mesh']]['primitives'] for n in doc['nodes'] if 'mesh' in n}


def indices(doc, buf, primitive):
    return accessor(doc, buf, primitive['indices']).reshape(-1, 3)


def triangles(doc, buf, primitive, include_shapes=False):
    """Use exact ordered corner bytes. Never infer identity from a nearest point."""
    tri = indices(doc, buf, primitive)
    sets = [primitive['attributes']]
    if include_shapes:
        sets.extend(primitive.get('targets', []))
    columns = []
    for group in sets:
        for _, ai in sorted(group.items()):
            arr = accessor(doc, buf, ai)
            assert np.isfinite(arr).all() and int(tri.max()) < len(arr)
            columns.append(np.ascontiguousarray(arr[tri]).view('u1').reshape(len(tri), -1))
    return [row.tobytes() for row in np.concatenate(columns, axis=1)]


def partition(doc, buf, p, source_ids, material):
    """Compact each material slot, applying the identical gather to every shape."""
    old = indices(doc, buf, p).copy()
    unique, remap = np.unique(old[source_ids], return_inverse=True)
    fresh = deepcopy(p)
    fresh['material'] = material
    fresh['indices'] = append(doc, buf, p['indices'], remap.reshape(-1, 1).astype(old.dtype), 34963)
    for group in [fresh['attributes']] + fresh.get('targets', []):
        for key, ai in group.items():
            group[key] = append(doc, buf, ai, accessor(doc, buf, ai)[unique], 34962)
    return fresh


def rebuild(code, root, motion, out, record, motion_hash, profiles):
    original, raw, original_hash = load_glb(root / 'rigged' / (code + '.glb'))
    trial, raw_trial, trial_hash = load_glb(root / record['candidate_path'])
    before, raw_before, input_hash = load_glb(motion / 'rigged' / (code + '.glb'))
    assert original_hash == record['source_sha256']
    assert trial_hash == record['candidate_sha256'] == record['override']['sha256']
    assert input_hash == motion_hash and len(before['animations']) == 10
    doc, buf = deepcopy(before), bytearray(raw_before)
    base, guide, active = map(mesh_map, (original, trial, doc))
    assert set(base) == set(guide) == set(active)
    reviewed = record['override']['surfaces']
    edits = {}
    families = Counter()
    bindings = {}
    for name, slots in active.items():
        ref = guide[name]
        assert len(slots) == len(base[name])
        selected = {}
        if len(ref) > len(slots):
            # All 68 approved partitions split slot 0, appending groups after hardware.
            src = slots[0]
            mat = doc['materials'][src['material']]
            assert mat['name'] == 'Dyed surfaces' and mat['doubleSided']
            assert triangles(doc, buf, src) == triangles(original, raw, base[name][0])
            pending = defaultdict(deque)
            for i, key in enumerate(triangles(doc, buf, src)):
                pending[key].append(i)
            owners = {}
            for slot in [0] + list(range(len(slots), len(ref))):
                info = reviewed[f'{name}|{slot}']
                family = info['family']
                assert info['source'] == trial['materials'][ref[slot]['material']]['name']
                assert src['attributes'].keys() == ref[slot]['attributes'].keys()
                ids = []
                for key in triangles(trial, raw_trial, ref[slot]):
                    assert owners.setdefault(key, slot) == slot and pending[key]
                    ids.append(pending[key].popleft())
                profile = profiles[family]
                material = deepcopy(mat)
                material['name'] = info['source']
                material['pbrMetallicRoughness'].update(
                    metallicFactor=profile['metallic'], roughnessFactor=profile['roughness'])
                doc['materials'].append(material)
                q = partition(doc, buf, src, ids, len(doc['materials']) - 1)
                if slot == 0:
                    slots[slot] = q
                else:
                    assert slot == len(slots)
                    slots.append(q)
                selected[slot] = family
                families[family] += 1
            assert not any(pending.values())
            edits[name] = dict(slots=list(selected), shapes=len(src.get('targets', [])),
                               triangles=len(indices(doc, buf, src)))
        rows = []
        for slot, p in enumerate(slots):
            label = doc['materials'][p['material']]['name']
            if slot in selected:
                family = selected[slot]
                repeat, valid = tile_repeats(doc, buf, p, family)
                rows.append([label, family, repeat if valid else 0, 'source-reviewed'])
            else:
                rows.append([label, 'neutral', 0, 'preserve-authored'])
        runtime_name = name.replace('.', '_')
        assert runtime_name not in bindings
        bindings[runtime_name] = rows

    assert edits
    assert all('.' not in name for name in edits)
    path = out / 'rigged' / (code + '.glb')
    path.write_bytes(packed(doc, buf))
    after, raw_after, digest = load_glb(path)
    # Check all original bytes and declarations, including animation, skin and custom resources.
    assert raw_after[:len(raw_before)] == raw_before
    restored = deepcopy(after)
    for key in ['accessors', 'bufferViews', 'materials']:
        restored[key] = restored[key][:len(before[key])]
    restored['buffers'] = before['buffers']
    old_slots = mesh_map(before)
    for name, row in edits.items():
        arr = mesh_map(restored)[name]
        assert arr[1:len(old_slots[name])] == old_slots[name][1:]
        actual = Counter()
        for i in row['slots']:
            assert len(arr[i].get('targets', [])) == row['shapes']
            actual.update(triangles(after, raw_after, arr[i], True))
        assert actual == Counter(triangles(before, raw_before, old_slots[name][0], True))
        arr[:] = old_slots[name]
    assert restored == before
    result = dict(motion_sha256=input_hash, candidate_sha256=trial_hash, output_sha256=digest,
                  faces_with_shapes=sum(v['shapes'] > 0 for v in edits.values()),
                  sections=edits, families=dict(families), added_bytes=path.stat().st_size -
                  (motion / 'rigged' / path.name).stat().st_size)
    print(code, len(edits), 'boundaries,', sum(families.values()), 'assigned surfaces')
    return result, dict(sha256=digest, meshes=bindings)


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--motion', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out.resolve()
    motion = args.motion or root / 'portrait/motion'
    if out == root or root in out.parents or out.exists():
        raise ValueError('Provide a fresh output directory outside the wardrobe')
    sys.path.insert(0, str(root / 'materials'))
    global accessor, load_glb, tile_repeats
    from build_library import accessor, load_glb, tile_repeats
    patterns = root / 'production/refinement/combined-material-trials/evidence/candidate-manifest.json'
    records = json.loads(patterns.read_text())['models']
    profiles = json.loads((root / 'materials/profiles.json').read_text())['profiles']
    motion_build = json.loads((motion / 'build.json').read_text())
    assert len(records) == 42 and len(motion_build) == 213
    (out / 'rigged').mkdir(parents=True)
    materials = out / 'materials'
    (materials / 'bindings').mkdir(parents=True)
    for item in ['library.gd', 'profiles.json', 'wardrobe_material.gdshader']:
        shutil.copy2(root / 'materials' / item, materials / item)
    shutil.copytree(root / 'materials/maps', materials / 'maps')
    report = {}
    buckets = defaultdict(dict)
    for code, record in sorted(records.items()):
        report[code], buckets[code[0]][code] = rebuild(
            code, root, motion, out, record, motion_build[code]['sha256'], profiles)
    for key, assets in buckets.items():
        write_json(materials / 'bindings' / f'close-{key}.json', dict(schema=1, tier='close', assets=assets))
    bounds = [section for row in report.values() for section in row['sections'].values()]
    totals = dict(actors=len(report), sections=len(bounds), surfaces=sum(len(r['slots']) for r in bounds),
                  triangles=sum(r['triangles'] for r in bounds), shape_sections=sum(bool(r['shapes']) for r in bounds),
                  added_bytes=sum(row['added_bytes'] for row in report.values()))
    assert totals['sections'] == 68 and totals['surfaces'] == 159 and totals['shape_sections'] == 4
    write_json(out / 'build.json', dict(totals=totals, actors=report))
    print(totals)


if __name__ == '__main__':
    main()
