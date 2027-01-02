"""Measure nearest vertex distances in the actual Godot CPU-skinned plate
action, at identical timestamps. These are vertex distances, not signed
surface distances; the accompanying Blender BVH audit detects intersections."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin
PAIRS={'711':[('Winter brush','Diamond tail flap'),('Winter brush','Left channel quilt and split skirt'),('Winter brush','Right channel quilt and split skirt')],
       '712':[('Left climbing coil','Joined seat and folded trousers'),('White tipped brush','Left jacket point'),('White tipped brush','Right jacket point')]}
def main():
 src,dst=map(Path,sys.argv[1:]);d=json.loads(src.read_text());id=d['id'];ids={b['index']:i for i,b in enumerate(d['bones'])}
 selected=[i for i,r in enumerate(d['samples']) if r[0].startswith('action_')];tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[np.ravel([[i*2,i*2+1] for i in selected])]
 g={n:worldskin(d['meshes'][n],ids,tf)[0] for n in {n for a,b in PAIRS[id] for n in (a,b)}}
 rows={}
 for a,b in PAIRS[id]:
  # exact nearest vertex/vertex metric over sampled pairs, separate from BVH triangle intersections.
  v=np.array([cKDTree(y).query(x)[0].min()*1000 for x,y in zip(g[a],g[b])]).reshape(-1,2)
  rows[a+' / '+b]={'authored_min_mm':float(v[:,0].min()),'live_min_mm':float(v[:,1].min()),'authored_max_mm':float(v[:,0].max()),'live_max_mm':float(v[:,1].max()),'minimum_live_frame':int(v[:,1].argmin()),'samples_mm':v.tolist()}
 dst.write_text(json.dumps({'id':id,'source_sha256':d['sha'],'scenario':d['scenario'],'action':d['samples'][selected[0]][0],'poses':len(selected),'metric':'Euclidean nearest vertex distance per pair; no signed gap or continuous collision claim','pairs':rows},indent=2)+'\n')
if __name__=='__main__':main()
