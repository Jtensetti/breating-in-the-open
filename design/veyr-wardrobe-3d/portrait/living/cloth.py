"""Measure and bake a bounded textile response on the Veyr close wardrobe.

Run from the wardrobe directory with PYTHONPATH=portrait/hero. The preview
uses relative air in bind coordinates, one sample shared by each garment.
It cannot know live wind, suit collisions, chemistry or combat state.
Use the Godot response/live controller for a guarded runtime layer. Account
for this baked motion in the base pose if adding that controller.
"""
from functools import lru_cache
import argparse
import json
import math
from pathlib import Path
import re
import numpy as np
from build import arr, extra_view, glb_read, pad

HZ = 120
TEXTILES = frozenset(('linen', 'wool', 'silk', 'canvas'))
TRIM = TEXTILES | {'leather', 'cordage', 'metal', 'glass', 'embroidery',
                    'ceramic', 'jewel', 'emissive', 'fur_trim'}
# Deliberate allowlist. "tail", "tip", "front_leg" and other anatomical
# lookalikes must never be driven just because a cloth surface touches them.
FREE = re.compile(
    r'(?:panel|jacket|vent|hem|edge_hem|sidehem|skirt|skirt_front|skirt_rear|'
    r'front|back|rear|bank|lap|fringe|apron|train|sash|mantle|flap|ribbon|'
    r'tassel|fall|flag|edge|cape|cape_back|cape_front|gather|coat|silk|silk_rear|'
    r'opening|wrap|border|tie|scarf|drape|veil|shawl|robe|cuff|kilt|tunic|'
    r'placket|tabard|ruffle|coattail|trailing|sleeve|pleat|streamer|lower)'
    r'(?:_?\d+)*(?:\.[LR])?$'
)


# Unambiguous plates where a generic name means a garment detail, as
# inspected on the bound surfaces. Do not globalize "point" or "leaf".
DETAILS = {
    '221': ('point.L', 'point.R'),
    '242': ('hood',),
    '332': ('ties', 'knot_tail'),
    '533': ('bell.L', 'bell.R', 'bow'),
    '733': ('pleats',),
    '921': ('knot',),
    'V101': ('cross',),
    'V119': ('lace',),
    'V124': ('lapel.L', 'lapel.R'),
    'V217': ('ribbon_end.L', 'ribbon_end.R'),
    'V302': ('flounce', 'lace'),
    'V304': ('fold.L', 'fold.R'),
    'V312': ('lapel.L', 'lapel.R', 'hood'),
    'V321': ('bow', 'front_tip.L', 'front_tip.R'),
    'V404': ('layer0', 'layer1', 'layer2'),
    'V412': ('fall_tip.L', 'fall_tip.R'),
    'V424': ('leaf.L', 'leaf.R'),
}


def resolve(root=None):
    if root is not None:
        return Path(root).resolve()
    for path in [Path.cwd(), Path.cwd()/'studio', *Path(__file__).resolve().parents]:
        if (path/'materials/profiles.json').is_file():
            return path
    raise FileNotFoundError('Provide the 3D wardrobe root containing materials/profiles.json')


@lru_cache(maxsize=24)
def bindings(root, first):
    path = root/'materials/bindings'/('close-'+first+'.json')
    return json.loads(path.read_text())['assets']


@lru_cache(maxsize=2)
def profiles(root):
    return json.loads((root/'materials/profiles.json').read_text())['profiles']


def anchors(d, b, binding, code):
    """Match material slots on original mesh nodes. Build one lever per free end."""
    skin, = d['skins']
    joints = skin['joints']
    nodes = d['nodes']
    inverse = arr(d, b, skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
    origins = np.linalg.inv(inverse)[:,:3,3]
    leaves = {i for i, j in enumerate(joints)
              if not nodes[j].get('children') and (FREE.fullmatch(nodes[j]['name'])
              or nodes[j]['name'] in DETAILS.get(code, ()))}
    excluded, selected, radii = set(), {}, {}
    fabric = None
    for node in nodes:
        if 'mesh' not in node:
            continue
        name = node['name']
        slots = binding['meshes'].get(name, [])
        for slot, p in enumerate(d['meshes'][node['mesh']]['primitives']):
            at = p['attributes']
            if 'WEIGHTS_0' not in at or 'JOINTS_0' not in at:
                continue
            material = slots[slot][1] if slot < len(slots) else 'unknown'
            pos, js, weights = [arr(d,b,at[k]) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0')]
            # A probe on real textile geometry is still useful if there is no
            # free-end bone. It measures the envelope without moving the carrier.
            if material in TEXTILES:
                eligible = (int(bool(re.search('sleeve|skirt|jacket|coat|mantle|cape', name, re.I))),
                            float(np.ptp(pos,axis=0).sum()))
                if fabric is None or eligible > fabric[0]:
                    link = int(np.bincount(js.ravel(), weights=weights.ravel()).argmax())
                    offset = pos - origins[link]
                    weight = np.sum(weights*(js==link),axis=1)
                    lever = offset[np.argmax(weight*np.linalg.norm(offset,axis=1))]
                    fabric = (eligible, link, name, material, lever)
            used = set(np.unique(js[weights>0]).tolist()) & leaves
            for i in sorted(used):
                if material not in TRIM:
                    excluded.add(i)
                    continue
                mix = np.sum((js == i)*weights, axis=1)
                delta = pos - origins[i]
                length = np.linalg.norm(delta,axis=1)
                # Account for the furthest bound trim as well as textile vertices.
                radii[i] = max(radii.get(i,0.), float(length[mix > 0].max()))
                if material not in TEXTILES or mix.max() < .20:
                    continue
                score = mix * length
                k = int(score.argmax())
                if score[k] >= .008 and (i not in selected or score[k] > selected[i][0]):
                    selected[i] = (float(score[k]), name, material, delta[k])
    def info(i, name, material, lever, bound, anchored):
        axis = np.cross(lever, [1., .18, -.32])
        local = inverse[i,:3,:3] @ axis
        axis_size = float(np.linalg.norm(local))
        if not math.isfinite(axis_size) or axis_size < 1e-8:
            raise ValueError('Ill-conditioned garment anchor '+name)
        return dict(node=joints[i], joint=nodes[joints[i]]['name'], mesh=name,
                    material=material, length=float(np.linalg.norm(lever)), radius=bound,
                    axis=local/axis_size, exposed=min(1.,axis_size/np.linalg.norm(lever)),
                    anchored=anchored)
    result = []
    for i, (_, name, material, lever) in sorted(selected.items()):
        if i not in excluded:
            result.append(info(i, name, material, lever, radii[i], True))
    if not result and fabric is not None:
        _, i, name, material, lever = fabric
        result.append(info(i,name,material,lever,float(np.linalg.norm(lever)),False))
    return result


@lru_cache(maxsize=16)
def air(ticks):
    # Signed relative speed in m/s. Smooth, periodic test gust with a small
    # vertical component and a reversal. Every anchor sees the same field.
    t = np.arange(ticks) * (2*math.pi/ticks)
    speed = 3.8*np.sin(t)+1.2*np.sin(2*t+.45)+.73*np.sin(5*t-.3)
    return (speed*np.abs(speed)/(9.+speed*speed)).tolist()


def integrate(anchor, material, duration, wet=0., reverse=False, freeze_at=None):
    """120 Hz semi-implicit damped angular spring. Outputs radians over one loop."""
    ticks = round(duration*HZ)
    if ticks < 4 or abs(duration*HZ-ticks) > .001:
        raise ValueError('Clip must cover a whole number of 120 Hz ticks')
    if not 0 <= wet <= 1:
        raise ValueError('Wetness must be in [0,1]')
    water = wet*material['absorbency']
    flex = material['flexibility']
    length = max(.035, min(.65, anchor['length']))
    # Normalized wardrobe coefficients are art controls, not measured constants.
    omega = (10.5 + 2.8/math.sqrt(length) + 4*(1-flex)) / math.sqrt(1+.85*water)
    friction = 2*omega*(.50 + .45*material['damping'] + .55*water)
    limit = min(math.radians(3.2), .0028 / max(.001, anchor['radius']))
    scale = limit*flex*anchor['exposed']*(1-.63*water)*(-1 if reverse else 1)
    bend = rate = 0.
    path = []
    for loop in range(3):
        for k, gust in enumerate(air(ticks)):
            if loop == 2:
                path.append(bend)
            if loop == 2 and freeze_at is not None and k >= freeze_at:
                rate = 0.
                continue
            rate += (omega*omega*(scale*gust-bend)-friction*rate)/HZ
            bend += rate/HZ
            if abs(bend) > limit:
                bend, rate = math.copysign(limit,bend), 0.
    if freeze_at is None:
        if abs(bend-path[0]) > 1e-6:
            raise ValueError('Textile did not converge to a loop')
        bend = path[0]
    return np.array(path+[bend])


def add_rotation(d, b, sampler, anchor, motion):
    """Postmultiply the authored local rotation and isolate this sampler's data."""
    if sampler.get('interpolation', 'LINEAR') != 'LINEAR':
        return None
    times = arr(d,b,sampler['input'])[:,0].astype(float)
    raw = arr(d,b,sampler['output']).astype(float)
    if len(times)<4 or abs(times[0])>1e-6 or abs(times[-1]*HZ+1-len(motion))>.001:
        return None
    if np.linalg.norm(raw[0]-raw[-1]) > 1e-4:
        return None
    half = .5*np.interp(times*HZ,np.arange(len(motion)),motion)
    delta = anchor['axis']*np.sin(half[:,None])
    c = np.cos(half[:,None])
    xyz, w = raw[:,:3], raw[:,3:]
    updated = np.hstack((xyz*c+w*delta+np.cross(xyz,delta),
                         w*c-np.sum(xyz*delta,axis=1,keepdims=True)))
    updated /= np.linalg.norm(updated,axis=1,keepdims=True)
    updated[-1] = updated[0]
    if not np.isfinite(updated).all():
        raise ValueError('Invalid textile rotation')
    if np.max(abs(half)) < 1e-7:
        return None
    view = extra_view(d,b,updated.astype('<f4').tobytes())
    sampler['output'] = len(d['accessors'])
    d['accessors'].append(dict(bufferView=view,componentType=5126,count=len(times),type='VEC4'))
    return round(float(np.max(abs(half)))*360/math.pi,6)


def apply(d,b,code,root=None,detail=False):
    """Modify only idle-loop rotations on eligible weighted clothing leaf joints."""
    root = resolve(root)
    binding = bindings(root,code[0])[code]
    table = profiles(root)
    chosen = anchors(d,b,binding,code)
    if not chosen:
        return dict(mode='no-textile-binding', bakes=0, probes=0)
    idle, = [a for a in d['animations'] if a['name']=='idle-loop']
    duration = max(float(arr(d,b,s['input'])[-1,0]) for s in idle['samplers'])
    rotations = {c['target']['node']:c['sampler'] for c in idle['channels']
                 if c['target']['path']=='rotation'}
    use = [c['sampler'] for c in idle['channels']]
    records = []
    for a in chosen:
        mat = table[a['material']]
        dry = integrate(a,mat,duration)
        wet = integrate(a,mat,duration,wet=1.)
        reverse = integrate(a,mat,duration,reverse=True)
        hold_at = len(dry)//4
        frozen = integrate(a,mat,duration,freeze_at=hold_at)
        if not (np.isfinite(dry).all() and np.max(abs(dry)) > np.max(abs(wet)) > 0
                and np.array_equal(dry,-reverse) and dry.min()<0<dry.max()
                and np.ptp(frozen[hold_at:]) == 0 and frozen[hold_at]==dry[hold_at]
                and np.max(abs(dry))*a['radius'] <= .002801):
            raise ValueError('Failed textile response on '+code+' '+a['joint'])
        changed = None
        index = rotations.get(a['node'])
        if a['anchored'] and index is not None and use.count(index)==1:
            changed = add_rotation(d,b,idle['samplers'][index],a,dry)
        records.append(dict(joint=a['joint'], mesh=a['mesh'], material=a['material'],
                            lever_mm=round(a['length']*1000,3),
                            dry_deg=round(math.degrees(float(np.max(abs(dry)))),6),
                            wet_deg=round(math.degrees(float(np.max(abs(wet)))),6),
                            baked_deg=changed))
    active = [r for r in records if r['baked_deg'] is not None]
    summary = dict(mode='idle' if active else 'probe-only',
                   bakes=len(active),probes=len(records),
                   max_dry_deg=max(r['dry_deg'] for r in records),
                   max_wet_deg=max(r['wet_deg'] for r in records))
    if detail:
        summary['measurements'] = records
    return summary


def main():
    parser = argparse.ArgumentParser(description='Validate secondary cloth response on the original close rigs')
    parser.add_argument('--root',type=Path,help='Wardrobe 3D directory containing materials and rigged')
    parser.add_argument('--source',type=Path,help='Alternative directory with matching source GLBs')
    parser.add_argument('--report',type=Path,required=True)
    parser.add_argument('ids',nargs='*')
    args=parser.parse_args()
    root=resolve(args.root)
    source=args.source or root/'rigged'
    ids=args.ids or sorted(k for p in (root/'materials/bindings').glob('close-*.json')
                           for k in json.loads(p.read_text())['assets'])
    if len(set(ids))!=len(ids) or (not args.ids and len(ids)!=213):
        raise ValueError('Unexpected roster')
    records={}
    for code in ids:
        binding = bindings(root,code[0])[code]
        d,original,digest=glb_read(source/(code+'.glb'))
        if binding['sha256']!=digest:
            raise ValueError('Source hash mismatch '+code)
        b=bytearray(pad(original))
        info=apply(d,b,code,root,True)
        info['source_sha256']=digest
        records[code]=info
    counts={mode:sum(v['mode']==mode for v in records.values())
            for mode in ('idle','probe-only','no-textile-binding')}
    result=dict(hz=HZ,scope='Offline additive idle study. No collision clearance or runtime wind verified.',
                counts=counts, models=records)
    args.report.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(counts,'weighted rotations',sum(v['bakes'] for v in records.values()))


if __name__=='__main__':
    main()
