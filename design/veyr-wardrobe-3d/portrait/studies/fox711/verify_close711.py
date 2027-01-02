"""Compare the packed 18k trial against the rigged game file and the coat study."""
import sys,json
from pathlib import Path
import numpy as np
from audit import open_model,cross
from close711 import check,BASE,COAT,tris

def audit(src,out,coat):
    d,b,source=open_model(Path(src));check(source==BASE,'Unexpected source')
    e,c,digest=open_model(Path(out)/'711.glb')
    hero,_,key=open_model(Path(coat));check(key==COAT,'Unexpected coat')
    from build import arr
    record=json.loads((Path(out)/'portrait.json').read_text())['models'][0]
    check(record['sha256']==digest and record['source_sha256']==source and record['coat_parent_sha256']==key,'Stale GLB')
    def equal(i,j,which):
        check(np.array_equal(arr(d,b,i),arr(e,c,j)),which)
    def without(v,*fields):return {k:t for k,t in v.items() if k not in fields}
    check(len(d['animations'])==len(e['animations'])==5,'Clips')
    channels=0
    for an,bn in zip(d['animations'],e['animations']):
        check(without(an,'samplers')==without(bn,'samplers'),'Channel mapping')
        check(len(an['samplers'])==len(bn['samplers']),'Sampler count')
        for aa,bb in zip(an['samplers'],bn['samplers']):
            check(without(aa,'input','output')==without(bb,'input','output'),'Interpolation')
            for key in ('input','output'): equal(aa[key],bb[key],an['name'])
        channels+=len(an['channels'])
    check(len(d['skins'])==len(e['skins']),'Skins')
    for aa,bb in zip(d['skins'],e['skins']):
        check(without(aa,'inverseBindMatrices')==without(bb,'inverseBindMatrices'),'Joint order')
        equal(aa['inverseBindMatrices'],bb['inverseBindMatrices'],'Inverse bind matrices')
    check(len(e['nodes'])==len(d['nodes'])+1 and e['nodes'][-1]['name']=='Portrait fibres','Node count')
    for a,h in zip(d['nodes'],e['nodes']):
        t=h.copy()
        if 'children' in t:
            t['children']=[k for k in t['children'] if k!=len(d['nodes'])]
        check(t==a,'Source nodes changed')
    changed={'Mask and ruff','Tufted ears','Gaze','Portrait fibres','Throat wrap'}
    untouched=0; faces=0; lowest=float('inf'); revised={}
    for nd in e['nodes']:
        if 'mesh' not in nd: continue
        name=nd['name']
        srcs=d['meshes'][nd['mesh']]['primitives'] if name!='Portrait fibres' else []
        tests=e['meshes'][nd['mesh']]['primitives']
        check(len(tests)==(1 if name=='Portrait fibres' else len(srcs)),name)
        for j,t in enumerate(tests):
            tri=arr(e,c,t['indices']).reshape(-1,3)
            faces+=len(tri)
            a={k:arr(e,c,v) for k,v in t['attributes'].items()}
            check(tri.max()<len(a['POSITION']),name+' index')
            if name in changed:
                check(np.all(np.abs(a['WEIGHTS_0'].sum(1)-1)<1.e-5),name+' weight')
                check(np.max(a['JOINTS_0'])<len(e['skins'][nd['skin']]['joints']),name+' joint')
                check(np.all(np.abs(np.linalg.norm(a['NORMAL'],axis=1)-1)<.001),name+' normals')
                minarea=np.linalg.norm(cross(a['POSITION'],tri),axis=1).min()/2
                check(minarea>1.e-14,name+' triangle area')
                lowest=min(lowest,minarea)
                revised[name]=len(tri)
                if name=='Portrait fibres':
                    check(len(tri)==record['cards']*4,'Card count')
                    check(len(a['POSITION'])==record['cards']*6,'Card vertices')
            else:
                s=srcs[j]
                equal(s['indices'],t['indices'],name)
                for k,v in s['attributes'].items():equal(v,t['attributes'][k],name+' '+k)
                untouched+=1
    check(faces==record['portrait_triangles'] and faces<=18000,'Triangle count')
    print(json.dumps(dict(parent=source,prototype=digest,unchanged_slots=untouched,
          triangles=faces,base=tris(d),portrait=tris(hero),updated=revised,minimum_changed_area_m2=float(lowest),
          clips=5,channels=channels,joints=len(e['skins'][0]['joints']),cards=record['cards']),indent=2))
if __name__=='__main__':audit(*sys.argv[1:])
