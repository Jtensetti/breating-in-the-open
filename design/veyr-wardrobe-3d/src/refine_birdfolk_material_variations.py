"""Lossless individual semantic surface partitions for six variation plates and S106.
The authored shell colours specify exact face ownership; preserve every corner
attribute, skin, original buffer byte, animation and untouched material.
"""
import json,sys
import refine_birdfolk_material as split

# The source palettes and exact triangle counts are deliberately explicit,
# including V106's two leather bands and V306/V114's small hidden pants yoke.
SPECS={
'V106':('cc26a23eaff10f9eb0844c7f64937ca78ebc4167e4d2ecd94a5c796c8f267db6',{'43383c':364,'30272d':192,'935d31':64,'1f1923':860},{'d2c1ae':1110,'754b31':128,'b46327':348,'e49340':320},'canvas','leather'),
'V206':('82ebecce7bd648a6bd1d1ac17a3dc852f9864e97053b6cf67ab14a2312626e88',{'232337':556,'e2ab52':64,'844121':860},{'794634':1046,'94623d':348,'c58b58':320},'wool','embroidery'),
'V306':('e92976b50cc960783341fe962076899662e978378d7e694d2839c80f6d8a32e9',{'183465':556,'c79677':64,'766b6c':860},{'373139':214,'65402b':1052,'915d43':1024},'linen','linen'),
'V114':('dbeb271880e96c82a26ee61a39ea4b2ac713aca944eb7e2c3ae4120e4d02d80d',{'48393b':556,'77594b':64,'1c1c2b':860},{'4c3938':214,'553b32':732,'7e5948':768},'wool','leather'),
'V314':('1d91712c2209df4e4c56c3f3e72597e48838a990fe6e71ec49c1f326bee961e9',{'392628':188,'bb9d80':368,'ceb095':64,'b65629':860},{'5d6272':918,'94623d':476,'c58b58':448},'linen','linen'),
'V414':('d40287ebf5f0fb3fa106fd58051d3c02cab3aca91d010cb3f15daacacf5a4927',{'212645':556,'e2ab52':64,'21313b':860},{'f6e5c7':918,'40312f':412,'715349':384},'wool','embroidery'),
'S106':('01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3',{'373139':556,'dc9275':64,'f8e6d3':860},{'443235':918,'745549':604,'907769':576},'canvas','skin'),
}
def groups(id,name):
    _,u,l,coat,edge=SPECS[id]
    if name==split.UP:
        return [('vest or coat textile',coat,[c for c,n in u.items() if n not in (64,860)]),
                ('armhole transition binding' if id!='S106' else 'exposed shoulder transition',edge,[c for c,n in u.items() if n==64]),
                ('wing root plumage','feather',[c for c,n in u.items() if n==860])]
    result=[('trouser textile','linen',[next(iter(l))])]
    if id=='V106': result.append(('cargo leather bands','leather',['754b31']))
    result.append(('scaled tarsus','scale',[c for c in l if c!=next(iter(l)) and c!='754b31']))
    return result
def configure():
    split.SPECS=SPECS;split.groups=groups
if __name__=='__main__':
    configure()
    for id in sys.argv[1:] or SPECS:
        split.run(id)
        p=split.OUT/f'evidence/{id}-partition.json';r=json.loads(p.read_text())
        r['source_provenance']=('S106 uses bird_first.start(0), including the exact recoloured shoulder ring and trousers.' if id=='S106' else ('bird_women.body/lower: separate original jacket dye, first wing-root ring, remaining plumage, pants yoke or legs, alternating scales. V106 additionally has two explicitly leather-dyed cargo bands.' if id in ('V106','V206','V306') else 'bird_men.body/lower: the first ring is contrasting binding, remaining rings plumage, trouser shell versus alternating scales. V314 uses two authored torso dyes.'))+' Material profile names are conservative artistic proxies; not laboratory measurements.'
        p.write_text(json.dumps(r,indent=2)+'\n')
