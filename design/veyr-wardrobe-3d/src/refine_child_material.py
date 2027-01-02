"""Lossless compact surface split of the four original elf children's joined upper meshes.

Authentic dye provenance: elf_children.upper() assigns the unique skin dye only
to four distal arm rings and their palm caps. No geometry, weight, UV, age or
clothing design change; original accepted GLBs remain untouched.
"""
from pathlib import Path
import copy, hashlib, json, struct, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'materials'))
from build_library import accessor
from refine_nape_342 import decode,digest
NAME='Joined shoulders sleeves wrists and palms'
SPECS={
 '113':('84751a88b0c2d0ccc5a9b638803e1cdcaad3d3138f6fca864d654e93491b7949','c27a50',{'e9c9a0':1644,'c27a50':284,'a03926':192}),
 '123':('467415a8dab271d9bb41a8b656e293e11c9c8559e903c6d5bb41c69b0518fdd6','ce815c',{'27625f':1324,'e9c9a0':320,'ce815c':284,'ecb65c':192}),
 '133':('e817b5fbaf6f849974d5819938cd346cc9a34a5bd0b5706af7a2daf5777672c8','be754b',{'513529':1180,'e9c9a0':338,'be754b':284,'a36a38':192,'ce8123':108,'a03926':18}),
 '143':('5ec0c322b8189668695f1b0503c522a3b302db7e7390bc14a07c71e7c6534b62','985033',{'303953':1324,'e9c9a0':320,'985033':284,'ccac74':192}),
}
OUT=ROOT/'production/refinement/elf-child-material'
def label(id,g):return f'{id} source '+('shirt jacket and cuffs' if g==0 else 'wrist and palm skin')
def run(id):
 source=ROOT/f'rigged/{id}.glb';out=OUT/f'candidates/{id}.glb';expected,skin,counts=SPECS[id]
 assert digest(source.read_bytes())==expected
 d,b=decode(source.read_bytes());old=copy.deepcopy(d);oldbin=bytes(b)
 node,=[n for n in d['nodes'] if n['name']==NAME];mi=node['mesh'];p,=d['meshes'][mi]['primitives']
 assert p.get('mode',4)==4 and 'targets' not in p
 a=p['attributes'];ix=accessor(d,b,p['indices']).copy().reshape(-1,3)
 vals={k:accessor(d,b,v).copy() for k,v in a.items()}
 rgb=vals['COLOR_0'][:,:3]
 linear=rgb.astype(float)/(np.iinfo(rgb.dtype).max if rgb.dtype.kind=='u' else 1)
 srgb=np.rint(np.where(linear<.0031308,12.92*linear,1.055*np.maximum(0,linear)**(1/2.4)-.055)*255).astype(int)
 dyes=np.array([''.join('%02x'%i for i in c) for c in srgb])
 assert np.all(dyes[ix]==dyes[ix[:,0]][:,None])
 from collections import Counter
 assert Counter(dyes[ix[:,0]])==counts
 def append(accid,arr,target):
  arr=np.ascontiguousarray(arr)
  while len(b)%4:b.append(0)
  vid=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':arr.nbytes,'target':target});b.extend(arr.tobytes())
  ac=copy.deepcopy(old['accessors'][accid]);ac.update(bufferView=vid,byteOffset=0,count=len(arr))
  if 'min' in ac:ac['min']=arr.reshape(len(arr),-1).min(0).tolist()
  if 'max' in ac:ac['max']=arr.reshape(len(arr),-1).max(0).tolist()
  new=len(d['accessors']);d['accessors'].append(ac)
  assert np.array_equal(accessor(d,b,new).reshape(arr.shape),arr)
  return new
 new=[];verts={};groups={};sourceids=[]
 for g,mask in enumerate([dyes[ix[:,0]]!=skin,dyes[ix[:,0]]==skin]):
  q=copy.deepcopy(p);subset=ix[mask];unique,inv=np.unique(subset,return_inverse=True)
  indices=inv.reshape(-1,1).astype(ix.dtype);q['indices']=append(p['indices'],indices,34963)
  q['attributes']={k:append(a[k],v[unique],34962) for k,v in vals.items()}
  for k,v in vals.items():
   assert np.array_equal(accessor(d,b,q['attributes'][k])[indices.reshape(-1)],v[subset.reshape(-1)])
  m=copy.deepcopy(old['materials'][p['material']]);m['name']=label(id,g);q['material']=len(d['materials']);d['materials'].append(m)
  new.append(q);verts[str(g)]=len(unique);groups[str(g)]=int(mask.sum());sourceids.extend(np.flatnonzero(mask).tolist())
 assert sorted(sourceids)==list(range(len(ix)))
 d['meshes'][mi]['primitives']=new
 while len(b)%4:b.append(0)
 d['buffers'][0]['byteLength']=len(b)
 comp=copy.deepcopy(d);comp['meshes'][mi]=old['meshes'][mi]
 for k in ('materials','accessors','bufferViews'):comp[k]=comp[k][:len(old[k])]
 comp['buffers']=old['buffers']
 assert comp==old and b[:len(oldbin)]==oldbin
 j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
 payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 out.write_bytes(payload)
 row={'id':id,'source_sha256':expected,'candidate_sha256':digest(payload),'section':NAME,'source_triangle_dyes':counts,'triangle_counts':groups,'source_vertices':len(vals['POSITION']),'compacted_surface_vertices':verts,'total_candidate_section_vertices':sum(verts.values()),'source_attributes':sorted(a),'exact_triangle_corner_attributes':True,'exact_triangle_partition':True,'other_fields_unchanged':True,'unchanged_original_bin_bytes':len(oldbin),'animation_and_skin_data_unchanged':True,'material_provenance':'elf_children.upper(): 4 distal skin-dyed arm rings and palm caps; all other dyes garment, not inferred from proximity. No alteration to age-appropriate coverage.'}
 (OUT/f'evidence/{id}-partition.json').write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':
 for id in sys.argv[1:] or SPECS:run(id)
