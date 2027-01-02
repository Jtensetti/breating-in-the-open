"""Rebind three dense patterns to the exact accepted motion rig.

Check the dense Blender rig against an unmodified same-process-version control.
Measure worst change in per-bone local coordinates across all weighted vertices
against the release rig. Abort on any structural or material remap or significant
drift. Assemble only dense primitive data onto the verified motion source.
"""
import argparse
from pathlib import Path
import numpy as np
from build import arr, glb_read, pack, writer, pad

def rebind(close, raw, control, out):
    d,b,source_hash = glb_read(close)
    t,v,raw_hash = glb_read(raw)
    c,e,control_hash = glb_read(control)
    def topology(doc):
        return [(n['name'], n.get('children'), n.get('mesh'), n.get('skin')) for n in doc['nodes']]
    def slots(doc):
        return [[doc['materials'][p['material']]['name'] for p in mesh['primitives']] for mesh in doc['meshes']]
    if topology(d)!=topology(t) or topology(c)!=topology(t) or slots(d)!=slots(c):
        raise ValueError(f'Unmatched node, skin or material layout for {close.stem}')
    def bind(doc, buf):
        if len(doc['skins'])!=1 or doc['skins'][0]['joints']!=d['skins'][0]['joints']:
            raise ValueError('Joint order')
        return arr(doc,buf,doc['skins'][0]['inverseBindMatrices']).astype('f8').reshape(-1,4,4)
    source = bind(d,b)
    dense = bind(t,v)
    if not np.array_equal(dense,bind(c,e)):
        raise ValueError('Dense rig does not reproduce current original rigging')
    drift = np.max(np.abs(source-dense))
    if not drift<2e-5:
        raise ValueError(f'Unexpected transform difference for {close.stem}')
    merged = bytearray(pad(b))
    worst = 0.
    kept=[]
    for original, tailored, orig_slots, new_slots in zip(d['meshes'],t['meshes'],slots(d),slots(t)):
        if orig_slots!=new_slots:
            # The dense 713 overalls and two trouser panels add separate fittings.
            # Keep their complete original close attributes and geometry.
            if close.stem!='713' or original['name'] not in (
                    'Left leg and cargo pocket','Right leg and cargo pocket','Snow overalls'):
                raise ValueError('Unexpected material layout')
            kept.append(original['name'])
            continue
        for p,q in zip(original['primitives'],tailored['primitives']):
            if set(p['attributes'])!=set(q['attributes']) or 'targets' in p or 'targets' in q:
                raise ValueError('Unsupported attributes')
            raw_data={k:arr(t,v,i) for k,i in q['attributes'].items()}
            vertices=raw_data['POSITION']
            points=np.column_stack([vertices,np.ones(len(vertices))])
            for j in range(4):
                active=raw_data['WEIGHTS_0'][:,j]>0
                if not active.any():
                    continue
                bones=raw_data['JOINTS_0'][active,j]
                delta=np.einsum('ij,ijk->ik',points[active],(source-dense)[bones])
                worst=max(worst,float(np.linalg.norm(delta[:,:3],axis=1).max()))
            writer(d,merged,p,raw_data,arr(t,v,q['indices']))
    if not worst<1.e-5:
        raise ValueError(f'Local joint-space drift reaches {worst} metres for {close.stem}')
    d['asset'].setdefault('extras',{})['denseBinding']=dict(source=source_hash,raw=raw_hash,control=control_hash,
        max_joint_space_drift_m=worst,max_matrix_delta=float(drift),kept_close=kept)
    out.parent.mkdir(parents=True,exist_ok=True)
    digest=pack(d,merged,out)
    print(close.stem, digest, 'max bone-local displacement (m)',worst)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path,help='Wardrobe rigged directory')
    ap.add_argument('work',type=Path,help='Separate output directory with raw and controls subdirectories')
    options=ap.parse_args()
    base=options.work.resolve()
    target=base/'rigged'
    if target.resolve()==options.source.resolve():
        ap.error('Output directory must differ from source')
    for plate in ('713','743','831'):
        name=plate+'.glb'
        rebind(options.source/name,base/'raw'/'rigged'/name,base/'controls'/'rigged'/name,target/name)
