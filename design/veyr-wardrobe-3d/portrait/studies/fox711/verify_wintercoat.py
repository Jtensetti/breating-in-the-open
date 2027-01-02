"""Audit the replacement head against the prior 711 portrait."""
from pathlib import Path
import numpy as np
import sys,json
from audit import open_model, cross
from build import arr
from wintercoat import SOURCE

def check(ok,label):
    if not ok: raise ValueError(label)
def audit(src,out):
    d,b,source=open_model(Path(src)); check(source==SOURCE,'Unexpected source')
    e,c,digest=open_model(Path(out)/'711.glb')
    record=json.loads((Path(out)/'portrait.json').read_text())['models'][0]
    check(record['sha256']==digest,'Stale GLB')
    def equal(i,j,which):
        check(np.array_equal(arr(d,b,i),arr(e,c,j)),which)
    check(d['nodes']==e['nodes'],'Nodes')
    check(d['animations']==e['animations'],'Animation sampler layout')
    check(len(e['animations'])==5,'Clip count')
    channels=0
    for an in e['animations']:
        for samp in an['samplers']:
            for key in ('input','output'):
                equal(samp[key],samp[key],an['name'])
        channels+=len(an['channels'])
    check(d['skins']==e['skins'],'Skeleton')
    for skin in d['skins']:
        k=skin['inverseBindMatrices']
        equal(k,k,'Inverse bind matrices')
    changed={'Gaze','Mask and ruff','Tufted ears','Portrait fibres','Throat wrap'}
    untouched=0; faces=0; lowest=float('inf')
    for nd in d['nodes']:
        if 'mesh' not in nd: continue
        name=nd['name']
        srcs=d['meshes'][nd['mesh']]['primitives']
        tests=e['meshes'][nd['mesh']]['primitives']
        check(len(srcs)==len(tests),name)
        for s,t in zip(srcs,tests):
            check(t['material']==s['material'],name+' material')
            tri=arr(e,c,t['indices']).reshape(-1,3)
            faces+=len(tri)
            a={k:arr(e,c,j) for k,j in t['attributes'].items()}
            check(tri.max()<len(a['POSITION']),name+' index')
            if name in changed:
                check(np.all(np.abs(a['WEIGHTS_0'].sum(1)-1)<1.e-5),name+' weight')
                check(np.max(a['JOINTS_0'])<len(e['skins'][nd['skin']]['joints']),name+' joint')
                check(np.all(np.abs(np.linalg.norm(a['NORMAL'],axis=1)-1)<.001),name+' normals')
                minarea=np.linalg.norm(cross(a['POSITION'],tri),axis=1).min()/2
                check(minarea>1.e-14,name+' triangle area')
                lowest=min(lowest,minarea)
                if name=='Portrait fibres':
                    check(len(tri)==record['cards']*4,'Card count')
                    check(len(a['POSITION'])==record['cards']*6,'Card vertices')
            else:
                equal(s['indices'],t['indices'],name)
                for k,v in s['attributes'].items():equal(v,t['attributes'][k],name+' '+k)
                untouched+=1
    check(faces==record['portrait_triangles'],'Manifest triangle count')
    print(json.dumps(dict(parent=source,prototype=digest,unchanged_slots=untouched,
          triangles=faces,minimum_changed_area_m2=float(lowest),clips=5,channels=channels,
          joints=len(e['skins'][0]['joints']),cards=record['cards']),indent=2))
if __name__=='__main__':audit(sys.argv[1],sys.argv[2])
