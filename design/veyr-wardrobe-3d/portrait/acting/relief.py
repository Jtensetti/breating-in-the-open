"""Seat the projecting lids of the tall elf family on the brow ridge."""
import numpy as np
from build import arr
from eyes import pigment_runs, zones

CODES=frozenset('V409 V424'.split())


def apply(d,b,code):
    if code not in CODES:
        return
    for side,name in ((1,'Left expression'),(-1,'Right expression')):
        m=next(n['mesh'] for n in d['nodes'] if n.get('name')==name)
        p,=d['meshes'][m]['primitives']
        a=p['attributes']
        runs=pigment_runs(arr(d,b,a['COLOR_0']))
        pos=a['POSITION']
        v=arr(d,b,pos)
        eye=np.concatenate(list(zones(code,side,runs,v).values()))
        # Compared with the six other variants, this pair projects
        # 4–5 mm too far from the face. Keep all eye layers together.
        v[eye,2]-=.0046
        if code=='V424':
            # V409 wears a fringe; moving that brow would hide its tails.
            brow=np.setdiff1d(runs[4][1],eye)
            tri=arr(d,b,p['indices']).reshape(-1,3)
            count=np.isin(tri,brow).sum(1)
            if len(brow) not in (65,66) or np.any((count>0)&(count<3)):
                raise ValueError('V424 brow is not an isolated component')
            v[brow,2]-=.0080
        d['accessors'][pos].update(min=v.min(0).tolist(),max=v.max(0).tolist())
