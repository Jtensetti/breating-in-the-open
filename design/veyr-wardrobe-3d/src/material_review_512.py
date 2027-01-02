"""Source-reviewed rain leather bindings for 512 (no GLB restyle).
All slot-0 dye vertices must match the source leather/edge palette exactly.
"""
from pathlib import Path
import argparse,collections,json
import numpy as np
from refine_nape_342 import decode,digest
from refine_beard_512 import EXPECTED
SLOTS={n+'|0':('374–422',{'#744324','#915939','#44291f'}) for n in ('Left long storm flap','Right long storm flap','Left pointed rain cape','Right pointed rain cape','Left shoulder piece','Right shoulder piece')}
SLOTS['Upturned collar|0']=('465–476',{'#744324','#915939','#44291f'})
SLOTS['Yoke and back ring|0']=('442–463',{'#682d1c','#a24629','#44291f'})
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('model',type=Path);ap.add_argument('overrides',type=Path);ap.add_argument('report',type=Path);a=ap.parse_args()
 raw=a.model.read_bytes();sha=digest(raw);assert sha==EXPECTED or sha=='07d98c6fe14cec1fb4d96d4febfa5be88a2089cec01c6c9d88befd2d74e7bd0f'
 d,b=decode(raw);slots={};report={}
 for key,(lines,palette) in SLOTS.items():
  name=key.split('|')[0];node,=[n for n in d['nodes'] if n['name']==name];p=d['meshes'][node['mesh']]['primitives'][0];mat=d['materials'][p['material']]['name'];assert mat=='Dyed surfaces'
  c=d['accessors'][p['attributes']['COLOR_0']];v=d['bufferViews'][c['bufferView']];n={'VEC3':3,'VEC4':4}[c['type']];dtype={5126:'<f4',5123:'<u2',5121:'u1'}[c['componentType']];stride=n*np.dtype(dtype).itemsize;assert v.get('byteStride',stride)==stride
  scale={5126:1,5123:65535,5121:255}[c['componentType']];assert scale==1 or c.get('normalized')
  col=np.frombuffer(b,dtype=dtype,count=c['count']*n,offset=v.get('byteOffset',0)+c.get('byteOffset',0)).reshape(-1,n)[:,:3]/scale
  srgb=np.where(col<=.0031308,12.92*col,1.055*np.maximum(col,0)**(1/2.4)-.055);srgb=np.round(srgb*255).astype('u1')
  count=collections.Counter('#%02x%02x%02x'%tuple(row) for row in srgb);assert set(count)<=palette and len(count)>1
  report[key]={'source':'Dyed surfaces','color_vertex_counts':dict(count),'total':sum(count.values()),'prior_family':'linen','corrected_family':'leather'}
  slots[key]={'source':mat,'family':'leather','evidence':f'src/m512.py:92,99,{lines}: Oiled storm leather or oxblood harness, with leather edge treatment. Exact slot-0 vertex palette '+', '.join(k+' ('+str(n)+')' for k,n in count.most_common())+'. Separate Hardware slot unchanged.'}
 data=json.loads(a.overrides.read_text())
 # Explicit source-reviewed, not a blanket reassignment of unknown composite.
 if '512' in data['overrides']:assert data['overrides']['512']=={'sha256':sha,'surfaces':slots}
 data['overrides']['512']={'sha256':sha,'surfaces':slots}
 a.overrides.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 a.report.write_text(json.dumps({'source_sha256':sha,'slots':report},indent=2)+'\n')
 print('Reviewed',len(slots),'leather slots',sha)
if __name__=='__main__':main()
