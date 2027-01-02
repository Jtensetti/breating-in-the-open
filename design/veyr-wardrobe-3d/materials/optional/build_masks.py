"""Generate optional two- or three-profile masks for reviewed, flat-dyed close slots only."""
from pathlib import Path
import sys, json, re
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_library import load_glb, accessor, tile_repeats, dump
ROOT = Path(sys.argv[1])
assets = {k:v for p in (HERE.parent/'bindings').glob('close-*.json')
          for k,v in json.loads(p.read_text())['assets'].items()}
masks = {}
def mask(code,name,main,accent,tones,evidence,third=None,third_tones=""):
    asset=assets[code]
    d,b,sha=load_glb(ROOT/'rigged'/(code+'.glb'))
    if sha!=asset['sha256']:raise ValueError(code+' stale binding')
    if asset['meshes'][name][0][3]!='mixed-review': raise ValueError((code,name))
    node=next(i for i in d['nodes'] if i.get('name')==name)
    p=d['meshes'][node['mesh']]['primitives'][0]
    assert d['materials'][p['material']]['name']=='Dyed surfaces'
    a=accessor(d,b,p['attributes']['COLOR_0'])[:,:3]
    rgb=a.astype(float)/(np.iinfo(a.dtype).max if a.dtype.kind=='u' else 1)
    srgb=np.rint(np.where(rgb<.0031308,12.92*rgb,1.055*np.maximum(0,rgb)**(1/2.4)-.055)*255).astype(int)
    names=np.array([''.join('%02x'%i for i in q) for q in srgb])
    bases=sorted(set(names)-set(tones.split())-set(third_tones.split()))
    if not bases or not set(tones.split())<=set(names): raise ValueError((code,name))
    colors=np.unique(rgb[np.isin(names,tones.split())],axis=0)
    if len(colors)>2: raise ValueError((code,name,len(colors)))
    select=np.min(np.max(np.abs(rgb[:,None,:]-colors[None,:,:]),axis=2),axis=1)<.008
    assert np.array_equal(select,np.isin(names,tones.split())), (code,name,'too close')
    other=rgb[~select]
    assert np.min(np.max(np.abs(other[:,None,:]-colors[None,:,:]),axis=2))>.014,(code,name)
    third_colors=[];third_select=np.zeros(len(rgb),dtype=bool)
    if third:
        assert set(third_tones.split())<=set(names) and not set(third_tones.split())&set(tones.split())
        third_colors=np.unique(rgb[np.isin(names,third_tones.split())],axis=0)
        assert 0<len(third_colors)<=2
        third_select=np.min(np.max(np.abs(rgb[:,None,:]-third_colors[None,:,:]),axis=2),axis=1)<.008
        assert np.array_equal(third_select,np.isin(names,third_tones.split())) and not (select&third_select).any()
        assert np.min(np.max(np.abs(rgb[~third_select,None,:]-third_colors[None,:,:]),axis=2))>.014
    ids=accessor(d,b,p['indices']).reshape(-1,3)
    idx=select[ids]
    idx3=third_select[ids]
    assert np.all(idx3==idx3[:,0:1]),(code,name,'mixed third triangle')
    if not np.all(idx==idx[:,0:1]): raise ValueError((code,name,'mixed triangle'))
    def tiles(f):
        r,ok=tile_repeats(d,b,p,f)
        return r if ok else 0
    data=masks.setdefault(code,{'sha256':sha,'slots':{}})
    data['slots'][name]={'main':main,'accent':accent,'main_tiles':tiles(main),'accent_tiles':tiles(accent),
                       'main_srgb':bases,'accent_srgb':tones.split(),'test_linear':colors.tolist(),
                       'triangles':len(idx),'accent_triangles':int(idx[:,0].sum()),'evidence':evidence}
    if third:
        data['slots'][name].update(third=third,third_tiles=tiles(third),third_srgb=third_tones.split(),
                                  third_linear=third_colors.tolist(),third_triangles=int(idx3[:,0].sum()))
def both(c,n,*args):
    for side in ('Left ','Right '):mask(c,side+n,*args)
for code,shade in zip('113 123 133 143 313 323 343 423 443 523 533 543'.split(),
                 'c27a50 ce815c be754b 985033 de9366 9c502d b9673d 4f2c20 28203c 995333 cd875e d47e48'.split()):
    # m423 replaces the cuffs and palms with HIDE. m443 extends bare wrists.
    mask(code,'Joined shoulders sleeves wrists and palms','linen','leather' if code=='423' else 'skin',shade,
         'elf_children.py:132-183 upper() wrist and palm palette. See m'+code+'.py for the cut.')
for c in ('V111','V211','V311'):
    mask(c,'Profile','skin','hair','d5c6b7','wing_men.py:16-23. SILVER moustache, skin nose loft.')
for c,col in zip(('V125','V225','V325'),('995434','ae7554','c58659')):
    mask(c,'Fitted torso','linen','skin',col,'horn_women.py:108-122. Exposed SKIN through the torso opening.')
both('V109','leg','linen','skin','c27f5d','v109.py:113-122. SKIN below the trouser hem.')
both('V302','leg','linen','scale','778f36','v302.py:115-125. GREEN ankle under patterned trousers.')
mask('V116','Amber visor','leather','glass','cc6d16','v116.py:18-27. Amber glass patch inside leather surround.')
both('V116','vambrace','ceramic','leather','93683d','v116.py:64-70. Welt backing and five ivory pigments.')
for k in range(1,4):
    mask('V116','Right lamellar row '+str(k),'composite','ceramic','ead0a7',
         'v116.py:10,75-86: right central lamellar panel explicitly uses ivory[0], the first panel uses leather. Dark panel and welt stay neutral pending material/edge review.',
         third='leather',third_tones='52362b')
    mask('V116','Left lamellar row '+str(k),'composite','leather','52362b',
         'v116.py:10,75-86: the first panel explicitly uses leather. Red/dark panels and welt stay neutral pending material/edge review.')

mask('V110','Twin inspection lenses','leather','glass','e1f3ea fbe4b7','v110.py:180-193. Painted catchlights over remaining hide. Hardware is unchanged.')
for group, file in [
    ('S106 f8e6d3 745549 907769;611 bb9171 ce7820 ffc559;621 ceb095 af7951 d4a47f;631 fbdfad 875538 b48c69;641 f8e6d3 56403a 81675a','bird_first.py:55-134'),
    ('612 fff5e3 8a705e ddc0a3;622 733e26 e29a2e edb843;632 303451 514a53 866f73;642 deccc1 8d654c bf9166','bird_original_men.py:46-61'),
    ('V114 1c1c2b 553b32 7e5948;V314 b65629 94623d c58b58;V414 21313b 40312f 715349','bird_men.py:50-147'),
    ('V106 1f1923 b46327 e49340;V206 844121 94623d c58b58;V306 766b6c 65402b 915d43;V406 f8e6d3 987254 b58764','bird_women.py:94-198')]:
    for row in group.split(';'):
        c,cover,a,b=row.split()
        # Ivory is reused on the V406 coat. V106 lower requires distinct leather bands.
        if c!='V406':
            mask(c,'Joined chest and wing roots','linen','feather',cover,file+' Wing coverts use FLIGHT[k][4], distinct from coat dye.')
        if c!='V106':
            mask(c,'Joined legs and scaled ankles','linen','scale',a+' '+b,file+' Ankle scale and shade are distinct from pants.')
        else:
            mask(c,'Joined legs and scaled ankles','linen','scale',a+' '+b,
                 'bird_women.py:40-44,149-192 lower(k=0): CHALK linen, alternating scale/shade, LEATHER bands at z=324 and z=376.',
                 third='leather',third_tones='754b31')
# Exact author-defined skin and sclera/highlight pigments, leave remaining makeup,
# iris, lashes and other ambiguous shades as neutral composite.
for code,skin,eye,source in (
 ('321','bb6d49','f9d8b7 fff8df','m321.py:70-144 portrait: skin, painted sclera and catchlight'),
 ('541','c76c49','f9d8b7','m541.py:7 and court.py:36-108: court portrait skin and sclera'),
 ('941','8f4931','f9d8b7 fff8df','m941.py:29-47 remaps court skin to warm umber; court.py:36-108 sclera and catchlight'),
 ('V303','bc7049','fff0cc ffffff','finish_v303.py:29,68-92 exact portrait skin, sclera and highlight')):
    mask(code,'Portrait','composite','skin',skin,source,third='eye',third_tones=eye)
# Only OCEAN has unambiguous linen ownership; ivory spans coat AND wing roots.
mask('V406','Joined chest and wing roots','composite','linen','103f54','bird_women.py:32-49,94-126 body(k=3): OCEAN coat; shared IVORY remains neutral composite.')
out=HERE/'palettes.json'
if out.exists():
    old=json.loads(out.read_text())
    for c,doc in masks.items():
        if c in old and old[c]['sha256']!=doc['sha256']:
            raise ValueError(c+' source changed. Re-review before replacing palettes.json.')
dump(out,masks)
print(len(masks),'plates',sum(len(v['slots']) for v in masks.values()),'slots')
