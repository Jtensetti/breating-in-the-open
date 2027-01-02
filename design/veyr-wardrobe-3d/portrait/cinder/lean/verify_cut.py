"""Reproduce the rigid triangle cut with multiple pixel grids and spherical views."""
import ctypes as ct
from pathlib import Path
import sys
import json
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import numpy as np

def verify(root,source,lib):
    sys.path.insert(0,str(root/'portrait/motion'))
    from rig import Rig
    r=Rig(source.read_bytes())
    project=ct.CDLL(str(lib.resolve())).project
    project.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p]
    project.restype=None
    pool=defaultdict(list)
    for i,m in enumerate(r.d['meshes']):
        for k,p in enumerate(m['primitives']):
            if i in (28,30,46,48) or 5<=i<=15:continue
            s=r.slices[i,k]
            t=r.get(p['indices']).reshape(-1,3)
            static=(r.weights[s][:,0]==1)
            for target in p.get('targets',[]):
                static &= np.all(r.get(target['POSITION'])==0,axis=1)
            for j in np.unique(r.primary[s]):
                choose=np.where(np.all((static&(r.primary[s]==j))[t],axis=1))[0]
                if len(choose):pool[j].append((i,k,choose,t[choose]+s.start))
    def cull(arg):
        j,items=arg
        tri=np.vstack([g[3] for g in items]).astype('u4');v=r.vertices
        lo=v[tri].min(axis=(0,1));hi=v[tri].max(axis=(0,1))
        pts=((v-(lo+hi)*.5)/np.linalg.norm(hi-lo)).astype('f4')
        seen=np.zeros(len(tri),'u1')
        for rays,wide,narrow in [(293,1333,768),(467,1536,900),(151,1840,1000)]:
            project(len(pts),pts.ctypes.data,len(tri),tri.ctypes.data,rays,wide if j=='head' else narrow,seen.ctypes.data)
        ret={}
        start=0
        for i,k,choose,_ in items:
            hidden=choose[seen[start:start+len(choose)]==0].tolist()
            if hidden:ret[f'{i}.{k}']=hidden
            start+=len(choose)
        print(j,np.sum(seen==0),flush=True)
        return ret
    alltrim=defaultdict(list)
    with ThreadPoolExecutor(4) as threads:
        for row in threads.map(cull,[(j,g) for j,g in pool.items() if j in ('head','tress.L','tress.R','hips','spine','chest','rear')]):
            for key,ids in row.items():
                alltrim[key].extend(ids)
    cut=json.loads(Path(__file__).with_name('cut.json').read_text())
    for key,ids in cut.items():
        assert set(ids)<=set(alltrim[key]),key
    print(sum(map(len,cut.values())),'removed triangles absent from all tested views')

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
