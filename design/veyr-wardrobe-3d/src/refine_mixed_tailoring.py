"""Lossless material sections from the authored triangle dyes, including optical
and hair boundaries. Do not edit the accepted rig or adjust age/coverage."""
from pathlib import Path
import copy,json,struct,sys
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'materials'))
OUT=ROOT/'production/refinement/mixed-tailoring'
# Each entry is (surface index, {triangle dye:count}, [(label, profile, dyes)], construction evidence).
def group(name,family,colors):return (name,family,colors.split())
def split(counts,body,accent,main,name,why):
    return (0,counts,[group(body[0],body[1],main),group(accent[0],accent[1],name)],why)
SPECS={}
for id,skin,fam,counts,cloth,why in [
 ('V109','c27f5d','skin',{'976875':574,'c27f5d':214,'6b4751':72},'976875 6b4751','v109.py: leg shape assigns SKIN below the gathering and MULBERRY at trouser hem.'),
 ('V302','778f36','scale',{'2f2322':350,'3f3026':132,'778f36':108,'9a6b3f':88,'db9a3a':22},'2f2322 3f3026 9a6b3f db9a3a','v302.py: GREEN on first two ankle rings; BRONZE/HONEY and alternating dark trouser pigments above.')]:
    SPECS[id]={s+' leg':split(counts,('trouser weave','linen'),('exposed ankle',fam),cloth,skin,why) for s in ('Left','Right')}
for id,skin,tri,cloth in [('V125','995434',230,'221a1e'),('V225','ae7554',426,'221a1e'),('V325','c58659',110,'25213b')]:
    SPECS[id]={'Fitted torso':split({cloth:1020-tri,skin:tri},('fitted textile','linen'),('exposed skin','skin'),cloth,skin,'horn_women.trunk: cut-specific front and ring-based SKIN selector; preserve neckline position and coverage.')}
for id,skin in [('V111','ac613d'),('V211','87432a'),('V311','b77043')]:
    SPECS[id]={'Profile':split({'d5c6b7':132,skin:96},('nose and skin profile','skin'),('silver moustache','hair'),skin,'d5c6b7','wing_men.portrait: nasal loft uses skin; both tapered moustache stripes use SILVER hair.')}
SPECS['V110']={'Twin inspection lenses':split({'4e362a':92,'73543a':56,'e1f3ea':16,'fbe4b7':2},('leather surrounds','leather'),('painted optical catchlights','glass'),'4e362a 73543a','e1f3ea fbe4b7','v110.py: hide and worn-rim discs versus two surface catchlight shapes; leave actual original lens and metal primitive unchanged. Catchlights are authored geometry, glass is a rendering proxy.')}
SPECS['V116']={'Amber visor':split({'52362b':400,'cc6d16':84},('leather visor surround','leather'),('amber lens patch','glass'),'52362b','cc6d16','v116.py: amber patch inside leather surround; buckles remain in original hardware slot.')}
for side in ('Left','Right'):
    SPECS['V116'][side+' vambrace']=split({'93683d':72,'ead0a7':2,'f5dfbd':1,'c8ac89':1,'eee1c8':1,'d6bea0':1},('welt backing','leather'),('ivory guard','ceramic'),'93683d','ead0a7 f5dfbd c8ac89 eee1c8 d6bea0','v116.py: round leather welt strips and five ivory pigments in plate; original bronze retained.')
    for j in range(1,4):
        if side=='Left':
            # Red and dark plate pigments are painted panels; retain leather-trim and composite guard separately.
            count={'714832':108,'52362b':36,'b44f2c':36,'382d2a':36}
            groups=[group('leather seam and first panel','leather','714832 52362b'),group('red and charcoal guard panels','composite','b44f2c 382d2a')]
        else:
            count={'714832':72,'52362b':36,'ead0a7':36,'a58265':36,'382d2a':36}
            groups=[group('leather seams and first panel','leather','714832 52362b a58265'),group('ivory guard panel','ceramic','ead0a7'),group('charcoal guard panel','composite','382d2a')]
        SPECS['V116'][side+' lamellar row '+str(j)]=(0,count,groups,'v116.py: each row contains three unequal overlapping plate pigments and rolled edge piping; bronze orbs retain hardware primitive. Composite and ceramic are conservative mechanical proxies, not known material chemistry.')
# Independent face sections: separate eyelids/skin, eyebrow hair, and authored eye components.
SPECS['321']={'Portrait':(0,{'bb6d49':775,'8a4028':132,'f6bc83':88,'321d20':62,'29181b':60,'311f19':48,'626033':42,'231519':40,'f9d8b7':39,'4a201c':24,'8c372b':21,'522a25':20,'fff8df':16},
 [group('skin freckles lids and lips','skin','bb6d49 8a4028 f6bc83 321d20 4a201c 8c372b 522a25'),group('brow hair','hair','29181b'),group('sclera iris pupil catchlight','eye','311f19 626033 231519 f9d8b7 fff8df')],'m321.portrait: explicitly different brow curve, eye patch and three iris/pupil balls, lip patch and pollen freckles. Upper eyelid kept skin.')}
SPECS['541']={'Portrait':(0,{'c76c49':1320,'a44831':136,'321d20':88,'f9d8b7':84,'311b1b':72,'522a25':48,'311f19':48,'854322':48,'231519':48,'9d372b':42},
 [group('skin lids and lips','skin','c76c49 a44831 321d20 522a25 9d372b'),group('brow hair','hair','311b1b'),group('sclera iris pupil','eye','f9d8b7 311f19 854322 231519')],'m541 calls court.portrait(non-elf); actual retained eye dyes and brow curve; rose-gold ear hardware unchanged. Fine geometric catchlights omitted in source game reduction.')}
SPECS['941']={'Portrait':(0,{'8f4931':368,'653725':52,'311b1b':30,'321d20':20,'311f19':18,'b48136':18,'f9d8b7':17,'231519':14,'4a201c':14,'813527':13,'f5ba7a':8,'522a25':5,'fff8df':2},
 [group('skin freckles lids and lips','skin','8f4931 653725 321d20 4a201c 813527 f5ba7a 522a25'),group('brow hair','hair','311b1b'),group('sclera amber iris pupil catchlight','eye','311f19 b48136 f9d8b7 231519 fff8df')],'m941 remaps court.portrait skin, lower lid and iris dyes, preserves non-elf brow and eye construction, separately authored temple filaments unchanged.')}
# Coffee is reused for brow and top eyelid: split just eye and skin/face trim rather than incorrectly mark all coffee as hair.
SPECS['V303']={'Portrait':(0,{'bc7049':1264,'3e2118':144,'542815':144,'ffdfa8':120,'fff0cc':96,'1d1112':84,'ffffff':40,'a33c27':24,'ca5834':24},
 [group('skin freckles lid brow and lips','skin','bc7049 3e2118 ffdfa8 a33c27 ca5834'),group('sclera hazel iris pupil catchlight','eye','542815 fff0cc 1d1112 ffffff')],'finish_v303.portrait: eye patch and three balls use unique colors; coffee shared between brow and eyelid so no guess at a finer split.')}
def label(id,g):return id+' source '+g
def run(id,expected):
    from build_library import accessor
    from refine_nape_342 import decode,digest
    source=ROOT/f'rigged/{id}.glb';out=OUT/f'candidates/{id}.glb';raw=source.read_bytes();assert digest(raw)==expected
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
    for name,(slot,counts,groups,why) in SPECS[id].items():
        node,=[n for n in d['nodes'] if n['name']==name];mi=node['mesh'];targets.append(mi);ps=d['meshes'][mi]['primitives'];p=ps[slot]
        assert p.get('mode',4)==4 and 'targets' not in p
        a=p['attributes'];ix=accessor(d,b,p['indices']).copy().reshape(-1,3)
        vals={k:accessor(d,b,v).copy() for k,v in a.items()}
        rgb=vals['COLOR_0'][:,:3];lin=rgb.astype(float)/(np.iinfo(rgb.dtype).max if rgb.dtype.kind=='u' else 1)
        srgb=np.rint(np.where(lin<.0031308,12.92*lin,1.055*np.maximum(0,lin)**(1/2.4)-.055)*255).astype(int);dyes=np.array([''.join('%02x'%i for i in c) for c in srgb])
        assert np.all(dyes[ix]==dyes[ix[:,0]][:,None]) and Counter(dyes[ix[:,0]])==counts
        result=[];sourceids=[]
        for j,(g,family,palette) in enumerate(groups):
            mask=np.isin(dyes[ix[:,0]],palette);subset=ix[mask];unique,inv=np.unique(subset,return_inverse=True)
            q=copy.deepcopy(p);indices=inv.reshape(-1,1).astype(ix.dtype);q['indices']=append(p['indices'],indices,34963)
            q['attributes']={k:append(a[k],v[unique],34962) for k,v in vals.items()}
            for k,v in vals.items():assert np.array_equal(accessor(d,b,q['attributes'][k])[indices.reshape(-1)],v[subset.reshape(-1)])
            mat=copy.deepcopy(old['materials'][p['material']]);mat['name']=label(id,g);q['material']=len(d['materials']);d['materials'].append(mat)
            if j==0:ps[slot]=q;newslot=slot
            else:newslot=len(ps);ps.append(q)
            sourceids.extend(np.flatnonzero(mask).tolist());result.append({'slot':newslot,'name':g,'family':family,'dyes':palette,'triangles':int(mask.sum()),'vertices':len(unique)})
        assert sorted(sourceids)==list(range(len(ix)))
        records[name]={'triangle_dyes':counts,'source_triangles':len(ix),'source_vertices':len(vals['POSITION']),'groups':result,'compact_vertices':sum(g['vertices'] for g in result),'exact_corner_attributes':sorted(a),'provenance':why}
    while len(b)%4:b.append(0)
    d['buffers'][0]['byteLength']=len(b)
    comp=copy.deepcopy(d)
    for mi in targets:comp['meshes'][mi]=old['meshes'][mi]
    for k in ('materials','accessors','bufferViews'):comp[k]=comp[k][:len(old[k])]
    comp['buffers']=old['buffers']
    assert comp==old and b[:len(oldbin)]==oldbin
    j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
    out.write_bytes(payload);record={'id':id,'source_sha256':expected,'candidate_sha256':digest(payload),'sections':records,'exact_triangle_partition':True,'other_fields_unchanged':True,'unchanged_original_bin_bytes':len(oldbin),'animation_and_skin_data_unchanged':True,'scope':'New independently bindable surfaces with original appearance/geometry. Model and atlas approval remain separate; no laboratory material identification.'}
    (OUT/f'evidence/{id}-partition.json').write_text(json.dumps(record,indent=2)+'\n')
    print(id,[(n,r['source_vertices'],r['compact_vertices'],[(g['family'],g['triangles']) for g in r['groups']]) for n,r in records.items()])
if __name__=='__main__':
    registry=json.loads(Path(sys.argv[1]).read_text())
    for id in sys.argv[2:] or SPECS:run(id,registry['models'][id]['close']['sha256'])
