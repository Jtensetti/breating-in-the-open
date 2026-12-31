import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_nape_342 import decode
def accessor(d,b,i):
 a=d["accessors"][i]; v=d["bufferViews"][a["bufferView"]]; dt={5126:"<f4",5125:"<u4",5123:"<u2",5121:"u1"}[a["componentType"]]; n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; return np.frombuffer(b,dtype=dt,count=a["count"]*n,offset=v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,n)
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import Counter
import json
rows=[]
for p in sys.argv[sys.argv.index('--')+1:]:
 d,b=decode(Path(p).read_bytes());node=next(n for n in d['nodes'] if n['name']=='Portrait');ps=d['meshes'][node['mesh']]['primitives']
 eye=ps[3];skin=ps[0];E=accessor(d,b,eye['attributes']['POSITION']);ET=accessor(d,b,eye['indices']).reshape(-1,3)
 P=accessor(d,b,skin['attributes']['POSITION']);T=accessor(d,b,skin['indices']).reshape(-1,3);C=accessor(d,b,skin['attributes']['COLOR_0'])[:,:3]
 srgb=np.rint(np.where(C<.0031308,12.92*C,1.055*np.maximum(0,C)**(1/2.4)-.055)*255).astype(int);D=np.array([''.join('%02x'%i for i in v) for v in srgb])
 e=BVHTree.FromPolygons(E.tolist(),ET.tolist(),all_triangles=True);s=BVHTree.FromPolygons(P.tolist(),T.tolist(),all_triangles=True)
 pair=e.overlap(s); counts=Counter(D[T[j,0]] for i,j in pair); rows.append({'file':str(p),'contacts_by_authored_dye':dict(counts),'total':len(pair)});print(p,len(pair),counts)
# Source and candidate are supplied in that order. Existing lid/rim contacts
# are distinguished from intersections with the actual facial skin.
assert rows[0]['contacts_by_authored_dye']['8f4931']>0 and '8f4931' not in rows[1]['contacts_by_authored_dye']
print('ORBIT_CONTACT '+json.dumps(rows))
