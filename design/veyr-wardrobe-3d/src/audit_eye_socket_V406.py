"""Rest-space component attachment check of outer eye rims and head. All
rim vertices are explicitly rigid to the same head joint. Not eyelid dynamics."""
from pathlib import Path
import sys,json
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from refine_nape_342 import decode,digest
def accessor(d,binbuf,i):
 a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
 types={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
 typ=np.dtype(types[a['componentType']]); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 assert not a.get('sparse')
 return np.ndarray((a['count'],k),dtype=typ,buffer=binbuf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*typ.itemsize),typ.itemsize))

def sample(path):
 d,b=decode(path.read_bytes())
 def get(name):
  node,=[n for n in d['nodes'] if n['name']==name];p,=d['meshes'][node['mesh']]['primitives']
  a=p['attributes'];pos=accessor(d,b,a['POSITION']);tri=accessor(d,b,p['indices']).reshape(-1,3)
  c=accessor(d,b,a['COLOR_0'])[:,:3];rgb=np.rint(np.where(c<.0031308,12.92*c,1.055*np.maximum(0,c)**(1/2.4)-.055)*255).astype(int);dye=np.array([''.join('%02x'%i for i in v) for v in rgb])
  joints=accessor(d,b,a['JOINTS_0']);weights=accessor(d,b,a['WEIGHTS_0'])
  head=[i for i,n in enumerate(d['skins'][node['skin']]['joints']) if d['nodes'][n]['name']=='head'];assert len(head)==1
  head_weights=np.sum(weights*(joints==head[0]),axis=1)
  return pos,tri,dye,head_weights
 P,T,C,W=get('Brow and gaze');H,I,HC,HW=get('Throat and head')
 head_bvh=BVHTree.FromPolygons(H.tolist(),I.tolist(),all_triangles=True);r=[]
 for side in (-1,1):
  mask=(side*P[:,0]>0)&(C=='9e4023')
  faces=T[np.all(mask[T],axis=1)];assert len(faces)>0 and np.all(W[mask]>.99999)
  hits=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True).overlap(head_bvh)
  used=np.unique(I[np.array([h[1] for h in hits])])
  assert len(hits)>0 and np.all(HW[used]>.99999)
  r.append({'side':side,'rust_rim_triangles':len(faces),'head_rim_intersecting_triangle_pairs':len(hits),'all_contact_vertices_rigid_on_head':True,
            'rigid_rim_vertex_count':int(mask.sum())})
 return {'sha256':digest(path.read_bytes()),'sockets':r}
if __name__=='__main__':
 source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:]);rec={'source':sample(source),'candidate':sample(candidate)}
 out.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
