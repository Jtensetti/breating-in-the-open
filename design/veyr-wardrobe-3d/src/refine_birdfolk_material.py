"""Lossless compact surface split of four original adult Birdfolk rigs.
Source dye sets are unique across torso, armhole edge, wing root, trousers and
scaled tarsus in bird_first.body/lower and bird_original_men.anatomy.
Preserve all original triangle corner attributes, pose data and source files.
"""
from pathlib import Path
import copy,json,struct,sys
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'materials'))
from build_library import accessor
from refine_nape_342 import decode,digest
UP='Joined chest and wing roots';LOW='Joined legs and scaled ankles'
OUT=ROOT/'production/refinement/birdfolk-surface-material'
SPECS={
'611':('5afdca6b006969eb7485d5ecfefc908915198ae7b6eb2259be1cd6c01febfcaf',
 {'b4201e':296,'9e241c':260,'ceb095':64,'bb9171':860},{'493831':982,'ce7820':348,'ffc559':320},'wool','linen'),
'612':('41af2df4016ccd96db6b01fb33a2ddaa80c11426a28231626799583c75132051',
 {'b77424':556,'f6dbaa':64,'fff5e3':860},{'30304e':918,'8a705e':476,'ddc0a3':448},'linen','wool'),
'621':('c5c6db0ead337c138c9c0c2edbb906e021df23a11cd28d50484ef708751e38a9',
 {'315544':556,'e2ab52':64,'ceb095':860},{'70462e':854,'af7951':540,'d4a47f':512},'linen','linen'),
'622':('625c4e4c6cc384accc9cf92ffda310b17c2140c2b9d0f91959937762c7079da8',
 {'22213a':556,'c59760':64,'733e26':860},{'c3965f':918,'e29a2e':476,'edb843':448},'wool','linen')
}
def groups(id,name):
 _,u,l,coat,edge=SPECS[id]
 if name==UP:
  return [('vest or coat textile',coat,[c for c,n in u.items() if n not in (64,860)]),
          ('armhole transition binding',edge,[c for c,n in u.items() if n==64]),
          ('wing root plumage','feather',[c for c,n in u.items() if n==860])]
 return [('trouser textile','linen',[next(iter(l))]),('scaled tarsus','scale',list(l)[1:])]
def label(id,g):return id+' source '+g
def run(id):
 source=ROOT/f'rigged/{id}.glb';out=OUT/f'candidates/{id}.glb';expected,u,l,_,_=SPECS[id]
 raw=source.read_bytes();assert digest(raw)==expected
 d,b=decode(raw);old=copy.deepcopy(d);oldbin=bytes(b);records={};targets=[]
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
 for name,counts in ((UP,u),(LOW,l)):
  node,=[n for n in d['nodes'] if n['name']==name];mi=node['mesh'];targets.append(mi);p,=d['meshes'][mi]['primitives']
  assert p.get('mode',4)==4 and 'targets' not in p
  a=p['attributes'];ix=accessor(d,b,p['indices']).copy().reshape(-1,3)
  vals={k:accessor(d,b,v).copy() for k,v in a.items()}
  rgb=vals['COLOR_0'][:,:3];lin=rgb.astype(float)/(np.iinfo(rgb.dtype).max if rgb.dtype.kind=='u' else 1)
  srgb=np.rint(np.where(lin<.0031308,12.92*lin,1.055*np.maximum(0,lin)**(1/2.4)-.055)*255).astype(int);dyes=np.array([''.join('%02x'%i for i in c) for c in srgb])
  assert np.all(dyes[ix]==dyes[ix[:,0]][:,None]) and Counter(dyes[ix[:,0]])==counts
  new=[];verts={};result=[];sourceids=[]
  for group,family,palette in groups(id,name):
   mask=np.isin(dyes[ix[:,0]],palette);subset=ix[mask];unique,inv=np.unique(subset,return_inverse=True)
   q=copy.deepcopy(p);indices=inv.reshape(-1,1).astype(ix.dtype);q['indices']=append(p['indices'],indices,34963)
   q['attributes']={k:append(a[k],v[unique],34962) for k,v in vals.items()}
   for k,v in vals.items():assert np.array_equal(accessor(d,b,q['attributes'][k])[indices.reshape(-1)],v[subset.reshape(-1)])
   mat=copy.deepcopy(old['materials'][p['material']]);mat['name']=label(id,group);q['material']=len(d['materials']);d['materials'].append(mat)
   new.append(q);sourceids.extend(np.flatnonzero(mask).tolist());result.append({'name':group,'family':family,'dyes':palette,'triangles':int(mask.sum()),'vertices':len(unique)})
  assert sorted(sourceids)==list(range(len(ix)))
  d['meshes'][mi]['primitives']=new
  records[name]={'triangle_dyes':counts,'source_triangles':len(ix),'source_vertices':len(vals['POSITION']),'groups':result,'compact_vertices':sum(g['vertices'] for g in result),'exact_corner_attributes':sorted(a)}
 while len(b)%4:b.append(0)
 d['buffers'][0]['byteLength']=len(b)
 comp=copy.deepcopy(d)
 for mi in targets:comp['meshes'][mi]=old['meshes'][mi]
 for k in ('materials','accessors','bufferViews'):comp[k]=comp[k][:len(old[k])]
 comp['buffers']=old['buffers']
 assert comp==old and b[:len(oldbin)]==oldbin
 j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
 payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 out.write_bytes(payload);record={'id':id,'source_sha256':expected,'candidate_sha256':digest(payload),'sections':records,'exact_triangle_partition':True,'other_fields_unchanged':True,'unchanged_original_bin_bytes':len(oldbin),'animation_and_skin_data_unchanged':True,'source_provenance':'bird_first.body/lower for women (from bird_women.body), bird_original_men.anatomy for men (from bird_men.body/lower): torso dye, first wing root ring (edge), remaining 13 rings and cap plumage, pants dye and paired alternating scale dyes. Material profiles are visual/mechanical proxies, not measured fibre composition.'}
 (OUT/f'evidence/{id}-partition.json').write_text(json.dumps(record,indent=2)+'\n');print(id,[(n,r['source_vertices'],r['compact_vertices'],[(g['family'],g['triangles']) for g in r['groups']]) for n,r in records.items()])
if __name__=='__main__':
 for id in sys.argv[1:] or SPECS:run(id)
