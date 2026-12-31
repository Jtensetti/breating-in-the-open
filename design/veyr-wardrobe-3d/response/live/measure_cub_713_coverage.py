"""Actual Godot captured skin at every kneeling sample. Axial boot overlap
is not watertight coverage or signed penetration; include both live/control."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin
src,out=map(Path,sys.argv[1:]);d=json.loads(src.read_text());assert d['id']=='713'
ids={b['index']:i for i,b in enumerate(d['bones'])};named={b['name']:i for i,b in enumerate(d['bones'])}
sel=[i for i,r in enumerate(d['samples']) if r[0]=='action_713_kneel'];tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[np.ravel([[i*2,i*2+1] for i in sel])]
P={n:worldskin(d['meshes'][n],ids,tf)[0] for n in ('Left snow boot','Right snow boot','Left leg and cargo pocket','Right leg and cargo pocket','Left patterned mitten','Right patterned mitten','Left stitched knee','Right stitched knee','White-tipped brush','Tail vent button tab')}
rows={};pairs={}
for side,s in [('Left','L'),('Right','R')]:
    foot=tf[:,named['foot.'+s],:,3];shin=tf[:,named['shin.'+s],:,3];axis=shin-foot;axis/=np.linalg.norm(axis,axis=1)[:,None]
    proj=lambda n:np.sum((P[n]-foot[:,None,:])*axis[:,None,:],axis=2)
    coverage=(proj(side+' snow boot').max(1)-proj(side+' leg and cargo pocket').min(1)).reshape(-1,2)*1000
    assert (coverage>0).all() and np.array_equal(coverage[:,0],coverage[:,1])
    rows[side]={'min_authored_mm':float(coverage[:,0].min()),'min_live_mm':float(coverage[:,1].min()),'max_live_mm':float(coverage[:,1].max()),'samples_mm':coverage.tolist()}
    for a,b in [(side+' patterned mitten',side+' stitched knee'),('White-tipped brush',side+' snow boot')]:
        v=np.array([cKDTree(y).query(x)[0].min()*1000 for x,y in zip(P[a],P[b])]).reshape(-1,2)
        pairs[a+' / '+b]={'authored_min_mm':float(v[:,0].min()),'live_min_mm':float(v[:,1].min()),'samples_mm':v.tolist()}
a,b='White-tipped brush','Tail vent button tab';v=np.array([cKDTree(y).query(x)[0].min()*1000 for x,y in zip(P[a],P[b])]).reshape(-1,2)
pairs[a+' / '+b]={'authored_min_mm':float(v[:,0].min()),'live_min_mm':float(v[:,1].min()),'samples_mm':v.tolist()}
out.write_text(json.dumps({'id':'713','source_sha256':d['sha'],'action':'action_713_kneel','scenario':d['scenario'],'poses':len(sel),'scope':'Projected axial height coverage and nearest vertex distances, not full surface signed collision','coverage':rows,'clearances':pairs},indent=2)+'\n')
print({s:r['min_live_mm'] for s,r in rows.items()},[(k,v['live_min_mm']) for k,v in pairs.items()])
