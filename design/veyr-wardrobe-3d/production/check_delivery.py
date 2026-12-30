"""Cross-check the exported close meshes and recorded reviews after rig validation and Godot playback."""
import json
import math
from collections import Counter
from pathlib import Path

from run import HERE, ROOT, STATUS, PHASES, digest, read
from validate_rig import Glb, clip_kind


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_uv(code, uv, indices):
    # A border excursion below 1e-5 allows for float32 roundoff.
    require(all(-.00001 <= x <= 1.00001 for point in uv for x in point), code+' invalid UVs')
    for i in range(0, len(indices), 3):
        (u, v), (x, y), (a, b) = [uv[j] for j, in indices[i:i+3]]
        if abs((x-u)*(b-v) - (y-v)*(a-u)) < 1e-12:
            raise ValueError(f'{code} collapsed UV triangle {i // 3}')


def inspect(code, records, floor, wind):
    asset = ROOT/'rigged'/(code+'.glb')
    sha = digest(asset)
    rig = read(HERE/'rigs'/(code+'.json'))
    require(rig['sha256']['rigged/'+asset.name] == sha, code+' changed after validation')
    outcome = rig['validator']
    require(outcome['plate'] == code and not (outcome['errors'] or outcome['warnings']), code+' needs review')
    require(rig['godot'].startswith(asset.name+'  '), code+' missing Godot replay')
    require(set(records) == set(PHASES), code+' incomplete review')
    evidence = {}
    for stage, name in records.items():
        report = read(HERE/name)
        require(report['id'] == code and report['stage'] == stage and report['passed'] is True
                and report['asset_sha256'] == sha, code+' stale '+stage+' review')
        evidence[stage] = report['evidence']
    for name, checksum in rig['sha256'].items():
        require(digest(ROOT/name) == checksum, code+' stale evidence '+name)
    require(any(name.endswith('.png') for name in rig['sha256']), code+' missing pose sheet')

    g = Glb(asset)
    joints = {g.get('nodes')[i]['name'] for skin in g.get('skins') for i in skin['joints']}
    core = {'root', 'hips', 'spine', 'chest', 'neck', 'head'}
    core.update(name+d for name in ('shoulder','upper_arm','forearm','hand','thigh','shin','foot','toe')
                for d in ('.L','.R'))
    require(core <= joints, f'{code} missing joints {sorted(core-joints)}')
    clips = [a['name'] for a in g.get('animations')]
    require(len(clips) == 5 and set(clips) == set(outcome['clips'])
            and {clip_kind(n,code) for n in clips} == {'idle','walk','run','turn','action'},
            code+' clip mismatch')
    triangles = 0
    for mesh in g.get('meshes'):
        for primitive in mesh['primitives']:
            attrs = primitive['attributes']
            require(primitive.get('mode',4) == 4 and {'TEXCOORD_0','NORMAL','WEIGHTS_0','JOINTS_0'} <= set(attrs),
                    code+' missing skinned triangles, UVs or normals')
            count = g.get('accessors')[primitive['indices']]['count']
            require(count % 3 == 0, code+' invalid index count')
            triangles += count//3
            uv = g.accessor(attrs['TEXCOORD_0'])
            require(len(uv) == g.get('accessors')[attrs['POSITION']]['count'], code+' incomplete UVs')
            check_uv(code, uv, g.accessor(primitive['indices']))
    geometry = evidence['geometry']
    require(triangles == geometry['triangles'] and 0 < triangles <= 18000,
            f'{code} has {triangles} triangles')
    require(len(g.get('materials')) == geometry['materials'] and asset.stat().st_size == geometry['bytes'],
            code+' geometry report mismatch')
    require(floor['sha256'] == sha and set(floor['clips']) == set(clips), code+' stale ground samples')
    for name, sample in floor['clips'].items():
        if clip_kind(name,code) == 'action' and code in ('V107','V109','V309'):
            # These clips use a bank, a cable or a rope. Their own support checks apply.
            continue
        # Quarter-millimetre studio tolerance. Keep the actual readings in ground.json.
        require(math.isfinite(sample['min_mm']) and sample['min_mm'] >= -.25,
                f"{code} {name} below the floor at frame {sample['frame']}")
    require(wind['chain'] and set(wind['chain']) <= joints and wind['clip_samples'] == len(clips)
            and 0 < wind['wet_deg'] < wind['dry_deg'], code+' incomplete response test')
    return triangles, len(g.get('materials')), sha


def main():
    status = read(STATUS)
    atlas = read(ROOT.parent/'veyr-wardrobe/catalog.json')['plates']
    codes = {entry['id'] for entry in atlas}
    require(len(codes) == len(atlas) == 213 and all(p['motion_check'].strip() for p in atlas), 'Invalid atlas')
    floor = read(HERE/'ground.json')
    samples = read(HERE/'wind.json')
    wind = {r['id']:r for r in samples}
    calibration = read(ROOT/'response/live/calibration-roster.json')
    exports = {item['id']:item for item in calibration['exports']}
    require(not calibration['failures'] and len(exports) == len(calibration['exports'])
            and codes == set(exports), 'Calibration roster mismatch')
    for code, sample in exports.items():
        require(sample['glb_sha256'] == floor[code]['sha256'] and sample['clips'] == 5
                and sample['samples'] == 60 and sample['min_clip_peak_deg'] > 0,
                code+' stale or incomplete live calibration')
    require(len(wind) == len(samples) and codes == set(status['verified_bases']) == set(status['finishing'])
            == set(status['plate_status']) == set(floor) == set(wind)
            == {p.stem for p in (ROOT/'rigged').glob('*.glb')}, 'Roster mismatch')
    require(set(status['plate_status'].values()) == {'verified'}, 'Open reviews')
    counts, materials, hashes = zip(*(inspect(k,status['finishing'][k],floor[k],wind[k]) for k in sorted(codes)))
    require(len(set(hashes)) == len(codes), 'Duplicate GLB')
    minima = [(c['min_mm'], code, name) for code, record in floor.items()
              for name, c in record['clips'].items()
              if not (code in ('V107', 'V109', 'V309') and clip_kind(name, code) == 'action')]
    print(json.dumps(dict(lowest_flat_sample_mm=min(minima), characters=len(codes), clips=len(codes)*5,
                          triangles=[min(counts),max(counts)], materials=Counter(materials)),sort_keys=True))


if __name__ == '__main__':
    main()
