#!/usr/bin/env python3
"""Generate original, tileable PBR microstructure maps and semantic bindings.
No network, no modification to input GLBs. NumPy/Pillow required for maps.
Bindings use GLTF node+primitive order, review gates, and content hashes.
"""
from pathlib import Path
import argparse, collections, hashlib, json, math, re, struct
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
# Values are artistic/engineering initial calibration parameters, not measured physical constants.
# map, roughness, metallic, relief, dye variation, wet absorption, water film, frost adhesion,
# char susceptibility, corrosion susceptibility, flexibility, relative damping, foley, tile size (m)
SPECS={
 "neutral": ("neutral",.66,0,.0,.0,0,0,0,0,0,.0,.5,"muted",.12),
 "skin": ("skin",.62,0,.20,.10,.12,.65,.16,.12,0,.0,.5,"soft",.10),
 "fur_fox": ("fur",.88,0,.72,.29,.72,.24,.8,.77,0,.78,.62,"fur",.075),
 "fur_bear": ("fur",.92,0,.78,.32,.82,.18,.9,.82,0,.57,.72,"fur",.12),
 "hair": ("hair",.59,0,.62,.25,.58,.48,.72,.76,0,.86,.48,"hair",.10),
 "feather": ("feather",.71,0,.56,.25,.25,.57,.57,.75,0,.65,.47,"feather",.11),
 "scale": ("scale",.48,0,.52,.21,.08,.7,.41,.13,0,.05,.62,"soft",.07),
 "wool": ("wool",.89,0,.66,.29,.88,.18,.93,.8,0,.72,.75,"cloth",.075),
 "linen": ("weave",.84,0,.52,.24,.7,.27,.68,.85,0,.78,.56,"cloth",.08),
 "canvas": ("weave",.83,0,.64,.29,.72,.22,.74,.87,0,.37,.8,"cloth",.10),
 "silk": ("silk",.42,0,.30,.13,.42,.55,.42,.71,0,.93,.33,"cloth",.10),
 "leather": ("leather",.65,0,.63,.28,.32,.6,.48,.63,0,.34,.78,"leather",.12),
 "metal": ("metal",.36,.70,.38,.19,0,.82,.53,0,.7,.0,.12,"metal",.16),
 "ceramic": ("ceramic",.45,0,.26,.13,.02,.72,.48,0,0,.0,.38,"hard",.15),
 "wood": ("wood",.78,0,.48,.28,.5,.25,.63,.95,0,.06,.65,"wood",.16),
 "rubber": ("leather",.74,0,.33,.13,.04,.57,.38,.6,0,.25,.85,"soft",.12),
 "eye": ("neutral",.28,0,0,0,0,.55,.05,0,0,0,.5,"soft",.05),
 "membrane": ("neutral",.41,0,0,0,.05,.68,.46,.31,0,.8,.36,"membrane",.10),
 "glass": ("neutral",.22,0,0,0,0,.7,.65,0,0,0,.25,"hard",.1),
 "emissive": ("neutral",.48,0,0,0,0,.1,.1,0,0,0,.5,"hard",.1),
 "composite": ("neutral",.66,0,0,0,0,0,0,0,0,0,.5,"unresolved",.12)
}
from wardrobe_semantics import EXTRA_SPECS, refine
SPECS.update(EXTRA_SPECS)
FIELDS=("map","roughness","metallic","normal_strength","dye_variation","absorbency","water_film","frost_affinity","char_affinity","corrosion_affinity","flexibility","damping","contact_cue","tile_m")
def dump(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n')
def profiles():
 return {k:dict(zip(FIELDS,v)) for k,v in SPECS.items()}
def periodic_noise(rng,n,shape):
 a=rng.standard_normal((n,n)); fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.fftfreq(n)[None,:]
 sx,sy=shape
 f=np.exp(-.5*((fx/sx)**2+(fy/sy)**2))
 z=np.fft.ifft2(np.fft.fft2(a)*f).real
 return z / max(z.std(),1e-8)
def maps():
 n=256; yy,xx=np.mgrid[:n,:n]/n*2*np.pi
 for i,name in enumerate(sorted(set(v[0] for v in SPECS.values()))):
  rng=np.random.default_rng(20261230+i)
  p=periodic_noise(rng,n,(.11,.11)); q=periodic_noise(rng,n,(.025,.025)); fine=periodic_noise(rng,n,(.24,.24))
  streak=periodic_noise(rng,n,(.21,.016)); macro=periodic_noise(rng,n,(.012,.012))
  bands=periodic_noise(rng,n,(.055,.009))
  if name=="neutral": h=np.zeros_like(p)
  elif name=="fur": h=.47*streak+.17*p+.10*fine+.24*np.sin(xx*43+q*.5)+.46*bands+.28*np.sin(xx*11+.45*q)
  elif name=="hair": h=.58*streak+.18*np.sin(xx*68+q*.3)+.09*fine+.36*bands
  elif name=="feather": h=.44*np.sin(xx*40+yy*6+q*.5)+.28*np.sin(xx*40-yy*6)+.14*streak+.38*bands
  elif name=="weave": h=.55*np.sin(xx*24)*np.cos(yy*24)+.28*np.sin(xx*24+yy*24)+.14*fine+.35*q
  elif name=="wool": h=.62*np.sin(xx*17+q*.3)*np.cos(yy*17)+.42*p+.22*fine+.33*q
  elif name=="silk": h=.21*np.sin(xx*55+yy*12)+.12*streak+.06*fine
  elif name=="scale": h=.55*np.cos(xx*13+1.6*np.cos(yy*10))+.4*np.cos(yy*20)+.13*p
  elif name=="leather": h=.58*np.tanh(1.7*p)+.30*q+.16*fine+.26*macro
  elif name=="metal": h=.45*periodic_noise(rng,n,(.12,.009))+.10*fine+.12*q
  elif name=="wood": h=.48*np.sin(xx*9+1.6*q+.3*np.sin(yy*3))+.28*streak+.11*fine
  elif name=="skin": h=.21*p+.10*fine+.12*q
  elif name=="ceramic": h=.14*p+.18*q+.12*fine
  else: raise ValueError(name)
  dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.42; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.42
  norm=np.sqrt(1+dx*dx+dy*dy)
  # Linear data: RG tangent normal, B roughness perturbation, A dye modulation.
  arr=np.stack([.5-.5*dx/norm,.5+.5*dy/norm,np.clip(.5+.23*h+.07*q,0,1),np.clip(.5+.20*h+.12*q+.09*macro,0,1)],-1)
  if name=="neutral": arr[:]=.5
  Image.fromarray(np.uint8(np.round(arr*255)),"RGBA").save(HERE/"maps"/(name+".png"),optimize=True)
def load_glb(path):
 raw=path.read_bytes()
 magic,version,length,jlen,jtype=struct.unpack_from("<4sIIII",raw)
 if magic!=b'glTF' or version!=2 or length!=len(raw) or jtype!=0x4e4f534a: raise ValueError(path)
 return json.loads(raw[20:20+jlen]),raw[28+jlen:],hashlib.sha256(raw).hexdigest()
def accessor(d,binbuf,i):
 a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
 types={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
 typ=np.dtype(types[a['componentType']]); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 assert not a.get('sparse')
 return np.ndarray((a['count'],k),dtype=typ,buffer=binbuf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*typ.itemsize),typ.itemsize))
def tile_repeats(d,b,p,f):
 a=p['attributes']
 if 'TEXCOORD_0' not in a or f in ('neutral','composite','eye','emissive','glass','membrane'): return 1,False
 pos=accessor(d,b,a['POSITION']); uv=accessor(d,b,a['TEXCOORD_0'])
 if not np.isfinite(pos).all() or not np.isfinite(uv).all(): return 1,False
 ids=accessor(d,b,p['indices']).reshape(-1,3) if 'indices' in p else np.arange(len(pos)).reshape(-1,3)
 xyz=pos[ids]; u=uv[ids]
 w=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
 v1=u[:,1]-u[:,0]; v2=u[:,2]-u[:,0]; ar=np.abs(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0])*.5
 good=(ar>1e-10)&(w>1e-10)
 if good.sum()<1 or w[good].sum()<.85*w.sum(): return 1,False
 ratio=math.sqrt(float(w[good].sum()/ar[good].sum()))/SPECS[f][-1]
 # Quantisation bounds the cache: 7 tile choices, never per actor material copies.
 return min([1,2,4,8,16,32,64],key=lambda q:abs(math.log(max(ratio,.5)/q))),True
def classify(name,mat,people):
 m=mat.get('name',''); n=name.lower()
 def has(p): return re.search(p,n,re.I) is not None
 # Preserve complicated authored rendering rather than substituting approximate transparency or atlas semantics.
 if m=='Hardware': return 'metal','standard-metal'
 if m!='Dyed surfaces':
  if mat.get('alphaMode','OPAQUE')!='OPAQUE' or re.search('membrane|tulle|voile|organza|shell|rain skin|vinyl|ice hose|double ply',m,re.I): return ('membrane' if 'membrane' in m.lower() else 'glass'),'preserve-authored'
  if mat.get('emissiveFactor') or re.search('light|charge|guidance',m,re.I): return 'emissive','preserve-authored'
  return 'composite','preserve-authored'
 # Mixed body/garment objects cannot be semantically certified without mask authoring.
 if has(r'\b(?:mixed|body and|joined .*wrists and palms|joined .*hands|head and.*hood|head and.*hat|_body)\b') or '_body' in n: return 'composite','mixed-review'
 if has(r'\b(membrane|transparent|translucent|glass|lens|visor)\b'): return 'glass','semantic'
 if has(r'\b(light|lights|luminous|glow|charge)\b'): return 'neutral','review-emissive-intent'
 if has(r'\b(horn|antler|claw|talon|bill|beak|ivory|porcelain|bone|ceramic)\b'): return 'ceramic','semantic'
 if has(r'\b(boot|shoe|belt|pouch|harness|strap|satchel|leather|holster|scabbard|saddle|glove|gauntlet|welt|lace|goggle|bracer)\w*\b'): return 'leather','semantic'
 if has(r'\b(wool|knit|ribbed|fleece|felt|quilt|insulat|padded|fur lined|mitt|warmers|gaiter)\w*\b'): return 'wool','semantic'
 if has(r'\b(silk|satin|velvet|voile|organza|brocade|chiffon)\w*\b'): return 'silk','semantic'
 if has(r'\b(canvas|pack|webbing|tent|tool case|pocket|apron|utility|work jacket)\w*\b'): return 'canvas','semantic'
 if has(r'\b(wood|maple|oak|pine|clog|staff|wicker|basket|cane)\w*\b'): return 'wood','semantic'
 if has(r'\b(rubber|gasket|seal|tread|hose)\w*\b'): return 'rubber','semantic'
 if has(r'\b(jacket|coat|cloak|cape|collar|cowl|hood|scarf|wrap|dress|skirt|trouser|culotte|leggings|sleeve|sash|tie|shirt|vest|waistcoat|doublet|bodice|cuff|uniform|drape|lapel|placket|hem|flap|yoke|linen|tunic|shawl|robe|mantle|tabard|pennant|flag|hat|bonnet|beret|veil|seam|stitch|train|overalls|cap)\w*\b'): return 'linen','semantic'
 if has(r'\b(eye|eyes|gaze|pupil|iris|sclera|brows and mouth|smile|lips|nose|cheek paint|freckles)\b') and not has(r'\b(head|cheeks|bridge|muzzle|throat|hair|fur|ruff)\b'): return 'eye','semantic'
 if has(r'\b(hair|braid|plait|fringe|locks|ponytail|bun|beard|moustache|mustache|sideburn|temple wave|curls|comb(ed)?|chignon)\w*\b') and not has(r'\b(guard hair|fur|ruff)\b'): return 'hair','semantic'
 if has(r'\b(breeches|stocking|girdle|waistband|waist binding|bound waist|halter|puttees|embroidery|ribbon|lining)\w*\b') or n in ('seat','gathered seat'): return 'linen','semantic'
 if has(r'\b(sandal|footwear|heel|lacing)\w*\b'): return 'leather','semantic'
 if has(r'\b(topknot|coiled knot|temple curl|chin tuft|parted waves|scalp flecks)\b'): return 'hair','semantic'
 if has(r'\b(lower lip|mouth|brow ridges|expression|eyes and bridge)\b'): return 'eye','semantic'
 if people=='Birdfolk' and has(r'\b(wing|flight)\b'): return 'feather','semantic'
 if people=='Knytlings' and has(r'\bskull\b'): return 'scale','semantic'
 anatomy=has(r'\b(head|face|cheek|muzzle|jaw|throat|neck|nape|skin|hand|paw|ear|tail|crest|crown|body|bare|forearm|finger|digit|toe|hallux|ankle|arm|leg|chest|feelers|scales|scutes|ruff|brush|feathers|fan|coverts|wing roots|wing sockets)\w*\b')
 if people in ('Foxfolk','Bearfolk') and anatomy: return ('fur_fox' if people=='Foxfolk' else 'fur_bear'),'semantic'
 if people=='Birdfolk' and anatomy:
  return ('scale' if has(r'\b(toe|hallux|ankle|scaled|talon|scutes)\w*\b') else 'feather'),'semantic'
 if people=='Knytlings' and anatomy: return 'scale','semantic'
 # Elf/horn/wing anatomy, distinguish hair caps and wing membranes where identified.
 if people=='Wingfolk' and has(r'\bwing\b'): return 'membrane','review-wing'
 if anatomy: return 'skin','semantic'
 return 'neutral','unresolved-review'
def bindings(root):
 catalog={r['code']:r for r in json.loads((root/'catalog.json').read_text())}
 assert len(catalog)==213
 override_doc=json.loads((HERE/'overrides.json').read_text()); assert override_doc['schema']==1
 overrides=override_doc['overrides']; used=set(); queue=[]
 stats=collections.Counter(); family_count=collections.Counter(); review=collections.Counter(); groups=collections.defaultdict(dict); tiers=collections.Counter()
 for tier,folder in [('close',root/'rigged'),('40m',root/'lod'/'40m'),('120m',root/'lod'/'120m')]:
  for path in sorted(folder.glob('*.glb')):
   code=path.stem; entry=catalog[code]; d,b,digest=load_glb(path)
   meshes={}; names=set()
   for node in d['nodes']:
    if 'mesh' not in node: continue
    name=node.get('name'); assert name and name not in names,(code,name); names.add(name)
    # Godot 4.8 sanitises dots in imported Node names (e.g. Blender's .001).
    # Retain exact glTF names for classification/overrides; use the tested
    # runtime name for bindings, and reject collisions rather than guessing.
    runtime_name=name.replace('.', '_')
    assert runtime_name not in meshes,(code,tier,name,runtime_name)
    rows=[]
    for slot,p in enumerate(d['meshes'][node['mesh']]['primitives']):
     mat=d['materials'][p['material']]
     f,status=classify(name,mat,entry['people'])
     if tier=='close': f,status=refine(code,name,mat,entry['people'],f,status)
     override=overrides.get(code,{}) if tier=='close' else {}
     if override and override['sha256']!=digest: raise ValueError(f"{code}: stale artist overrides")
     key=name+'|'+str(slot)
     if key in override.get('surfaces',{}):
      ov=override['surfaces'][key]
      assert ov['source']==mat['name'] and ov['family'] in SPECS and ov['evidence']
      f,status=ov['family'],'source-reviewed'; used.add((code,key))
     # Only replace verified simple opaque glTF vertex-colour shaders.
     preserve=(status=='preserve-authored' or mat.get('alphaMode','OPAQUE')!='OPAQUE' or 'COLOR_0' not in p['attributes'] or any(k in mat for k in ('normalTexture','extensions','emissiveTexture','emissiveFactor','occlusionTexture')) or 'baseColorTexture' in mat.get('pbrMetallicRoughness',{}) or not mat.get('doubleSided',False))
     if preserve and status!='preserve-authored': status='preserve-authored'
     repeats,detail=tile_repeats(d,b,p,f) if not preserve else (1,False)
     if not detail and not preserve and SPECS[f][3]>0: review['no-valid-detail-uv']+=1
     # Rows: material name, family, UV repeats (0 = disable detail), policy/status.
     rows.append([mat['name'],f,repeats if detail else 0,status])
     stats[status]+=1;family_count[f]+=1
     if status not in ('semantic','standard-metal','source-reviewed'):
      review[f'{tier}:{status}']+=1
      queue.append({'tier':tier,'plate':code,'node':name,'surface':slot,'source':mat['name'],'family':f,'policy':status})
    meshes[runtime_name]=rows
   groups[tier+'-'+code[0]][code]={'sha256':digest,'people':entry['people'],'faction':entry['faction'],'meshes':meshes}
   tiers[tier]+=1
 assert tiers['close']==213
 assert used=={(k,key) for k,v in overrides.items() for key in v['surfaces']}, 'Unused or stale source-reviewed overrides'
 for stale in (HERE/'bindings').glob('*.json'):
  if re.fullmatch(r'(?:close|40m|120m)-[0-9SV]',stale.stem) and stale.stem not in groups: stale.unlink()
 for k,entries in groups.items(): dump(HERE/'bindings'/f'{k}.json',{'schema':1,'tier':k.split('-')[0],'assets':entries})
 dump(HERE/'evidence'/'review-queue.json',queue)
 dump(HERE/'evidence'/'binding-audit.json',{'tiers':dict(tiers),'surface_policies':dict(stats),'families':dict(family_count),'review':dict(review),'source':'actual GLB byte hashes; name/primitive semantic heuristic; not individually art approved'})
 print('tiers',tiers,'surfaces',sum(stats.values()), 'policies',stats,'review',review)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=HERE.parent);ap.add_argument('--skip-maps',action='store_true'); a=ap.parse_args()
 dump(HERE/'profiles.json',{'schema':1,'calibration':'artistic normalized initial values; not lab measurements','profiles':profiles()})
 if not a.skip_maps: maps()
 bindings(a.root)
if __name__=='__main__':main()
