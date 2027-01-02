"""Exact corner-preserving material separation of eight original non-elf children; source dyes and source constructors establish coverage."""
from pathlib import Path
import copy, hashlib, json, struct, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'materials'))
from build_library import accessor
from refine_nape_342 import decode,digest
NAME='Joined shoulders sleeves wrists and palms'
SPECS={'313': ('7ce3ea54f88374daca2db885bcb42f372dd0f9c7761a13548334f5d6c4a1349b', 'de9366', {'a34227': 1324, 'e9c9a0': 320, 'de9366': 284, '742d1d': 192}), '323': ('3094e6411c71be7c7b28c754a82eadba95d88bfda0574a330da64f8ef0ccbc33', '9c502d', {'be5440': 1324, 'e9c9a0': 320, '9c502d': 284, 'a84134': 192}), '343': ('ad48c62ff250c5a76f033ffa8815ed816db7d6d117cd2ee321b9036bcdd21ca4', 'b9673d', {'cc8027': 1324, 'e9c9a0': 320, 'b9673d': 284, '955126': 192}), '423': ('71dd412087a40c5a7e6cd03b650408fbadcc7cf707630b425da206ec64d9d0d7', '4f2c20', {'626036': 1324, '4f2c20': 604, '393924': 192}), '443': ('bed14ef0c12dc600e2434a7ce835b9fe2d7809cc16225a3684d326d78d36b411', '28203c', {'556847': 1324, '28203c': 604, 'c5a664': 192}), '523': ('76e4ad2b7e387f8fe199801a8798be709e38919f4ce3468121045752aa9eecf2', '995333', {'374b78': 1324, 'e9c9a0': 320, '995333': 284, '1d2948': 192}), '533': ('c6125315437fd4124c4673482a0a18bb446bbf0a9be039c87b1a031027f49562', 'cd875e', {'eac899': 970, 'e9c9a0': 320, '354126': 296, 'cd875e': 284, '66412c': 250}), '543': ('e1d374133544e8f3aedd9b06fddc17fc4899da2883f9e9de1b81f130a0801a9f', 'd47e48', {'364f75': 1324, 'e9c9a0': 320, 'd47e48': 284, '22344d': 192})}
OUT=ROOT/'production/refinement/other-child-material'
def label(id,g):return f'{id} source '+('shirt jacket and cuffs' if g==0 else ('forearm and glove leather' if id=='423' else 'forearm wrist and palm skin' if id=='443' else 'wrist and palm skin'))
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
 row={'id':id,'source_sha256':expected,'candidate_sha256':digest(payload),'section':NAME,'source_triangle_dyes':counts,'triangle_counts':groups,'source_vertices':len(vals['POSITION']),'compacted_surface_vertices':verts,'total_candidate_section_vertices':sum(verts.values()),'source_attributes':sorted(a),'exact_triangle_corner_attributes':True,'exact_triangle_partition':True,'other_fields_unchanged':True,'unchanged_original_bin_bytes':len(oldbin),'animation_and_skin_data_unchanged':True,'material_provenance':('m423.build: LINEN remapped to HIDE and digits use HIDE; exposed-looking surface is leather gloves, not skin.' if id=='423' else 'm443.build: LINEN remapped to skin on exposed forearm and palm; outer clothing unchanged.' if id=='443' else 'Source constructors use elf_children.upper with unique skin dye on distal arm rings and palms; other dyes remain garment.')+' No change to age-appropriate coverage.'}
 (OUT/f'evidence/{id}-partition.json').write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':
 for id in sys.argv[1:] or SPECS:run(id)
