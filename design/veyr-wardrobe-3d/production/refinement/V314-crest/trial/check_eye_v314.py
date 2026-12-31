"""Verify component contacts of the nested eye pieces on both bind meshes."""
from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
root,out=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(root/'src'))
from refine_nape_342 import decode,array,digest
from refine_gaze_631 import read_scalar,islands
base,srcbuf=decode((root/"rigged/V314.glb").read_bytes())
def check(path):
 d,b=decode(path.read_bytes())
 def parts(name):
  node,=[u for u in d['nodes'] if u['name']==name]
  p,=d['meshes'][node['mesh']]['primitives']
  P=array(d,b,p['attributes']['POSITION'])
  faces=read_scalar(d,b,p['indices']).reshape(-1,3)
  return [BVHTree.FromPolygons(P.tolist(),faces[m[faces[:,0]]].tolist(),all_triangles=True) for m in islands(array(base,srcbuf,p['attributes']['POSITION']),faces)]
 eyes=parts('Brow and gaze')
 head=parts('Throat and head')
 result={}
 for label,seq in [('left', [4,1,2,3,5]),('right',[13,15,16,14,12])]:
  for key,i,j in zip(['glint_pupil','pupil_iris','iris_rim','rim_socket'],seq,seq[1:]):
   result[label+'_'+key]=len(eyes[i].overlap(eyes[j]))
  result[label+'_socket_head']=sum(len(eyes[seq[-1]].overlap(h)) for h in head)
 return result
report={'scope':'Counts of intersecting triangle pairs in bind pose only, glTF object coordinates. Left and right refer to the sign of X.','source':check(root/'rigged/V314.glb'),'candidate':check(out/'V314.glb')}
print(report)
(out/'eyes.json').write_text(json.dumps(report,indent=2)+'\n')
